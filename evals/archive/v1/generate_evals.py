"""Generate small, reproducible evaluation sets from the IPL corpus."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import (  # noqa: E402
    batter_runs, boundary_counts, bowler_wickets, split_innings, total_runs,
)

EVALS = ROOT / "evals" / "archive" / "v1"
CHUNKS = ROOT / "data" / "processed" / "chunks.jsonl"
RAW = ROOT / "data" / "raw"


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def make_lookup_set():
    chunks = [json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines()]
    # Balance the sample across summaries and innings, then shuffle reproducibly.
    summaries = [chunk for chunk in chunks if chunk["kind"] == "summary"]
    innings = [chunk for chunk in chunks if chunk["kind"].startswith("innings_")]
    rng = random.Random(42)
    selected = rng.sample(summaries, 15) + rng.sample(innings, 15)
    rng.shuffle(selected)
    rows = []
    for number, chunk in enumerate(selected, start=1):
        text = chunk["text"]
        teams = re.search(r"between (.+?) and (.+?), played on", text)
        if teams:
            home, away = teams.groups()
        else:
            header = re.match(r"(.+?) vs (.+?), .*?, IPL [^.]+\.", text)
            if not header:
                raise ValueError(f"Could not identify teams in {chunk['chunk_id']}")
            home, away = header.group(1), header.group(2)
        match_date = date.fromisoformat(chunk["date"])
        date_words = f"{match_date.day} {match_date.strftime('%B %Y')}"
        if chunk["kind"] == "summary":
            sentences = text.split(". ")
            result = next((sentence for sentence in sentences if " won by " in sentence or sentence.startswith("The match was tied") or sentence.startswith("The match ended")), None)
            if result and not result.endswith("."):
                result += "."
            pom = next((sentence for sentence in sentences if " was the player of the match." in sentence), None)
            candidates = []
            if result:
                candidates.append((f"Who won the {home} vs {away} IPL {chunk['season']} match on {date_words}, and how?", result))
            if pom:
                candidates.append((f"Who was player of the match when {home} played {away} in IPL {chunk['season']}?", pom))
            scores = [sentence for sentence in sentences if re.match(r"^[\w &'-]+ (?:scored \d+ for \d+|were all out for \d+)\.?$", sentence)]
            if scores:
                candidates.append((f"What was {home}'s innings score against {away} in IPL {chunk['season']}?", scores[0] + ("." if not scores[0].endswith(".") else "")))
        else:
            sentences = text.split(". ")
            scoring = next((sentence for sentence in sentences if re.match(r"^[\w &'-]+ (?:scored \d+ for \d+|were all out for \d+)\.?$", sentence)), None)
            top = next((sentence for sentence in sentences if " top-scored with " in sentence), None)
            boundary = next((sentence for sentence in sentences if re.match(r"^[\w &'-]+ hit \d+ fours? and \d+ sixes?\.?$", sentence)), None)
            candidates = []
            if scoring:
                scored_team = scoring.split(" scored ")[0].split(" were all out")[0]
                opponent = away if scored_team == home else home
                candidates.append((f"How many runs did {scored_team} make against {opponent} on {date_words}?", scoring + ("." if not scoring.endswith(".") else "")))
            if top:
                candidates.append((f"Who was the top scorer for {home} vs {away} in IPL {chunk['season']}?", top + ("." if not top.endswith(".") else "")))
            if boundary:
                candidates.append((f"How many fours and sixes did {home} hit against {away} in IPL {chunk['season']}?", boundary + ("." if not boundary.endswith(".") else "")))
        if not candidates:
            raise ValueError(f"No answer sentence found in {chunk['chunk_id']}")
        question, answer = candidates[(number - 1) % len(candidates)]
        rows.append({"id": f"A{number:03d}", "question": question, "gold_answer": answer,
                     "gold_chunk_id": chunk["chunk_id"], "match_id": chunk["match_id"]})
    write_jsonl(EVALS / "set_a_lookup.jsonl", rows)
    return rows


def get_data():
    matches = []
    for path in sorted(RAW.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        matches.append(data)
    return matches


def stats(matches):
    season_runs = defaultdict(Counter)
    season_sixes = defaultdict(Counter)
    season_wickets = defaultdict(Counter)
    season_team_innings = defaultdict(list)
    match_counts = Counter()
    team_wins = Counter()
    total_wickets = Counter()
    independent = defaultdict(Counter)
    for data in matches:
        info = data["info"]
        season = str(info["season"])
        match_counts[season] += 1
        outcome = info.get("outcome", {})
        if "winner" in outcome:
            team_wins[(season, outcome["winner"])] += 1
        main, _supers = split_innings(data["innings"])
        for innings in main:
            team = innings["team"]
            runs = batter_runs(innings)
            _fours, sixes = boundary_counts(innings)
            wickets = bowler_wickets(innings)
            season_runs[season].update(runs)
            season_sixes[season].update({"__sixes__": sixes})
            season_wickets[season].update(wickets)
            score = total_runs(innings)
            season_team_innings[(season, team)].append(score)
            total_wickets.update(wickets)
            # Independent, direct delivery-by-delivery tally for cross-checks.
            raw_runs = Counter()
            raw_sixes = 0
            raw_wickets = Counter()
            for over in innings["overs"]:
                for delivery in over["deliveries"]:
                    raw_runs[delivery["batter"]] += delivery["runs"]["batter"]
                    if delivery["runs"]["batter"] == 6 and "non_boundary" not in delivery["runs"]:
                        raw_sixes += 1
                    for wicket in delivery.get("wickets", []):
                        if wicket["kind"] in ("caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"):
                            raw_wickets[delivery["bowler"]] += 1
            independent[(season, "runs")].update(raw_runs)
            independent[(season, "sixes")]["__sixes__"] += raw_sixes
            independent[(season, "wickets")].update(raw_wickets)
    return season_runs, season_sixes, season_wickets, season_team_innings, match_counts, team_wins, total_wickets, independent


def make_stats_set(matches):
    (runs, sixes, wickets, team_innings, match_counts, team_wins,
     total_wickets, independent) = stats(matches)
    seasons = sorted(match_counts, key=lambda value: int(value[:4]))
    rows = []
    crosschecks = []

    def add(question, answer, kind, method, check=None):
        rows.append({"id": f"B{len(rows)+1:03d}", "question": question,
                     "gold_answer": str(answer), "question_type": kind, "how_computed": method})
        if check and len(crosschecks) < 5:
            actual, direct, desc = check
            crosschecks.append({"question": question, "fact_answer": str(actual),
                                "direct_json_answer": str(direct), "match": actual == direct,
                                "description": desc})

    # Ten varied season/player aggregation questions, with five independent checks.
    for index, season in enumerate(seasons[:4]):
        player, score = runs[season].most_common(1)[0]
        direct = independent[(season, "runs")][player]
        add(f"How many runs did {player} score in IPL {season}?", score, "player_season_runs",
            "Sum batter_runs() over each non-super-over innings in the season.", (score, direct, "Top batter's season runs"))
        bowler, wkts = wickets[season].most_common(1)[0]
        direct_w = independent[(season, "wickets")][bowler]
        add(f"How many wickets did {bowler} take in IPL {season}?", wkts, "bowler_season_wickets",
            "Sum bowler_wickets() over each non-super-over innings in the season.", (wkts, direct_w, "Top bowler's season wickets"))
        add(f"How many sixes were hit in IPL {season}?", sixes[season]["__sixes__"], "season_sixes",
            "Sum boundary_counts() sixes over all non-super-over innings.",
            (sixes[season]["__sixes__"], independent[(season, "sixes")]["__sixes__"], "Season six total"))
        add(f"How many matches were played in IPL {season}?", match_counts[season], "season_match_count",
            "Count raw match JSON files by info.season.")
        best_team, best_total = max(((team, max(scores)) for (yr, team), scores in team_innings.items() if yr == season), key=lambda pair: pair[1])
        add(f"What was the highest innings total in IPL {season}, and who scored it?", f"{best_team}: {best_total}", "team_highest_innings",
            "Use total_runs() for each non-super-over innings and take the season maximum.")
        winner = max(((team, wins) for (yr, team), wins in team_wins.items() if yr == season), key=lambda pair: pair[1])
        add(f"How many matches did {winner[0]} win in IPL {season}?", winner[1], "team_season_wins",
            "Count info.outcome.winner for matches in the requested season.")
    # Six overall leaders spread over all seasons and their computed values.
    for label, counter, kind, method in [
        ("runs", Counter({p: sum(c[p] for c in runs.values()) for p in set().union(*(c.keys() for c in runs.values()))}), "player_overall_runs", "Sum batter_runs() across all main innings."),
        ("wickets", total_wickets, "bowler_overall_wickets", "Sum bowler_wickets() across all main innings."),
    ]:
        names, amount = max(counter.values()), max(counter.values())
        leaders = sorted(name for name, value in counter.items() if value == amount)
        add(f"Who scored the most runs overall, and how many?" if label == "runs" else "Who took the most wickets overall, and how many?",
            f"{', '.join(leaders)}: {amount}", kind, method)
    # Fill remaining slots with distinct season winners and highest scores.
    for season in seasons:
        if len(rows) >= 30:
            break
        top_team, wins = max(((team, count) for (yr, team), count in team_wins.items() if yr == season), key=lambda pair: pair[1])
        add(f"Which team won the most matches in IPL {season}, and how many?", f"{top_team}: {wins}", "season_most_wins",
            "Count raw match outcomes by winner within the season.")
    write_jsonl(EVALS / "set_b_stats.jsonl", rows[:30])
    return rows[:30], crosschecks


def main():
    EVALS.mkdir(exist_ok=True)
    lookup = make_lookup_set()
    matches = get_data()
    stats_rows, checks = make_stats_set(matches)
    chunks_time = CHUNKS.stat().st_mtime
    facts_time = (ROOT / "src" / "data" / "facts_innings.py").stat().st_mtime
    time_note = ("chunks.jsonl is older than facts_innings.py" if chunks_time < facts_time
                 else "chunks.jsonl is newer than or the same age as facts_innings.py")
    sample_a = "\n".join(f"- {r['question']} — {r['gold_answer']} (`{r['gold_chunk_id']}`)" for r in lookup[:10])
    sample_b = "\n".join(f"- {r['question']} — {r['gold_answer']}" for r in stats_rows[:10])
    check_lines = "\n".join(f"- {'PASS' if c['match'] else 'MISMATCH'}: {c['description']}: facts answer {c['fact_answer']}, direct answer {c['direct_json_answer']}." for c in checks)
    chunks_stamp = datetime.fromtimestamp(chunks_time).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    facts_stamp = datetime.fromtimestamp(facts_time).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    notes = f"""# Evaluation set generation notes

## Counts
- Set A lookup: {len(lookup)} questions (15 summary chunks and 15 innings chunks).
- Set B stats: {len(stats_rows)} questions.

## Set A samples
{sample_a}

## Set B samples
{sample_b}

## Independent raw JSON cross-checks
{check_lines}

## Uncertainties and skips
- Season sixes means batter-scored sixes that are not marked `non_boundary`.
- Bowler wickets use the `BOWLER_KINDS` definition in `facts_innings.py`; run-outs and retired hurt do not count.
- Questions with tied leaders report every tied name where applicable. Match counts include all IPL raw match files and exclude no matches; only innings super overs are excluded from innings statistics.

## Input freshness
- `data/processed/chunks.jsonl`: {chunks_stamp} (filesystem timestamp).
- `src/data/facts_innings.py`: {facts_stamp} (filesystem timestamp).
- Conclusion: {time_note}. Rerun `src/data/build_docs.py` only if you intend to refresh chunks from the current source/data.
"""
    (EVALS / "generation_notes.md").write_text(notes, encoding="utf-8")
    print(notes)


if __name__ == "__main__":
    main()
