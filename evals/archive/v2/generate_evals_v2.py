"""Build v2 IPL RAG evaluation sets from the local Cricsheet corpus."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import (  # noqa: E402
    batter_runs, boundary_counts, bowler_wickets, extras_breakdown,
    powerplay_score, split_innings, total_dot_balls, total_runs,
)

EVALS = ROOT / "evals" / "archive" / "v2"
RAW = ROOT / "data" / "raw"
CHUNKS = ROOT / "data" / "processed" / "chunks.jsonl"

# Known full names for common Cricsheet spellings. Unmapped names are marked low.
FULL_NAMES = {
    "SE Marsh": "Shaun Marsh", "S Dhawan": "Shikhar Dhawan", "V Kohli": "Virat Kohli",
    "RG Sharma": "Rohit Sharma", "MS Dhoni": "MS Dhoni", "SK Raina": "Suresh Raina",
    "DA Warner": "David Warner", "AB de Villiers": "AB de Villiers", "CH Gayle": "Chris Gayle",
    "KL Rahul": "KL Rahul", "AM Rahane": "Ajinkya Rahane", "G Gambhir": "Gautam Gambhir",
    "YK Pathan": "Yusuf Pathan", "KA Pollard": "Kieron Pollard", "SR Watson": "Shane Watson",
    "R Ashwin": "Ravichandran Ashwin", "JJ Bumrah": "Jasprit Bumrah", "YS Chahal": "Yuzvendra Chahal",
    "B Kumar": "Bhuvneshwar Kumar", "SL Malinga": "Lasith Malinga", "DW Steyn": "Dale Steyn",
    "A Mishra": "Amit Mishra", "Harbhajan Singh": "Harbhajan Singh", "Rashid Khan": "Rashid Khan",
    "AD Russell": "Andre Russell", "HH Pandya": "Hardik Pandya", "SA Yadav": "Suryakumar Yadav",
    "JC Buttler": "Jos Buttler", "SV Samson": "Sanju Samson", "Shubman Gill": "Shubman Gill",
    "F du Plessis": "Faf du Plessis", "Q de Kock": "Quinton de Kock", "PP Chawla": "Piyush Chawla",
    "Rashid Khan": "Rashid Khan", "M Morkel": "Morne Morkel", "Sandeep Sharma": "Sandeep Sharma",
    "SR Tendulkar": "Sachin Tendulkar", "PP Ojha": "Pragyan Ojha", "ML Hayden": "Matthew Hayden",
    "RP Singh": "Rudra Pratap Singh", "MEK Hussey": "Michael Hussey", "DJ Bravo": "Dwayne Bravo",
    "RV Uthappa": "Robin Uthappa", "MM Sharma": "Mohit Sharma", "Sohail Tanvir": "Sohail Tanvir",
}


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_matches():
    matches = []
    for path in sorted(RAW.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        item["_file"] = path.name
        matches.append(item)
    return matches


def match_desc(info):
    played = date.fromisoformat(info["dates"][0])
    return f"{info['teams'][0]} vs {info['teams'][1]}, {played.day} {played.strftime('%B %Y')}, IPL {info['season']}"


def sentence(text, pattern):
    for part in re.split(r"(?<=\.)\s+", text):
        if re.search(pattern, part):
            return part.strip()
    return None


def make_lookup(matches, chunks):
    # Four entries for each required fact type; no match is reused.
    fields = ["toss", "player_of_match", "officials", "powerplay", "boundaries",
              "dot_balls", "extras", "top_bowler", "top_scorer", "result", "innings_score"]
    # The first 7 types receive four questions; remaining types get four as well: 44 candidates,
    # then choose 40 by taking the first 4 of each field type in this list.
    selected = []
    used_matches = set()
    rng = random.Random(42)
    match_lookup = {Path(m["_file"]).stem: m for m in matches}
    chunk_map = defaultdict(list)
    for chunk in chunks:
        chunk_map[chunk["match_id"]].append(chunk)
    # Candidate questions and regexes are deliberately phrased in varied fan language.
    prompts = {
        "toss": ["At the {venue} game between {a} and {b} in IPL {season}, who called the toss and what did they choose?", "For {a} v {b} in IPL {season} at {venue}, what was the toss decision?", "Who won the toss in the {a}–{b} match at {venue} during IPL {season}, and did they bat or bowl?", "Remind me what happened at the toss when {a} played {b} at {venue} in {season}."] ,
        "player_of_match": ["Who got player of the match when {a} met {b} at {venue} in IPL {season}?", "At {venue}, who was the standout player in {a} v {b} during IPL {season}?", "Who took the match award in the {a}–{b} game at {venue} in {season}?", "Which player won the award after {a} played {b} at {venue} in IPL {season}?"],
        "officials": ["Who umpired {a} v {b} at {venue} in IPL {season}?", "Can you name the match referee for {a} against {b} at {venue} in {season}?", "Who were the umpires when {a} faced {b} at {venue} during IPL {season}?", "Who was in the officials' team for {a}–{b} at {venue} in IPL {season}?"],
        "powerplay": ["What did {team} put up in the first six against {opp} at {venue} in IPL {season}?", "How did {team}'s powerplay go in the {a}–{b} match at {venue} in {season}?", "Runs and wickets in {team}'s first six overs against {opp} at {venue}, IPL {season}?", "What was {team}'s score after six overs when they played {opp} at {venue} in {season}?"],
        "boundaries": ["How many fours and maximums did {team} hit against {opp} at {venue} in IPL {season}?", "Count the boundaries for {team} in the {a}–{b} game at {venue}, {season}.", "How often did {team} find the rope for four or six against {opp} at {venue} in {season}?", "What were {team}'s four and six counts versus {opp} at {venue} in IPL {season}?"],
        "dot_balls": ["How many dot balls were bowled in the {a}–{b} match at {venue} in IPL {season}?", "At {venue}, how many deliveries went for no run when {a} played {b} in {season}?", "What was the total dot-ball count in {a} versus {b} at {venue}, IPL {season}?", "How many scoreless balls were there in the {a}–{b} game at {venue} in {season}?"],
        "extras": ["Break down the extras {team} got against {opp} at {venue} in IPL {season}?", "How many wides, byes and other extras did {team} receive versus {opp} at {venue}, {season}?", "What extras did {team} give away? I mean receive, against {opp} at {venue} in IPL {season}.", "Can you give me {team}'s extras tally from the {a}–{b} match at {venue} in {season}?"],
        "top_bowler": ["Who did the damage with the ball against {team} in the {a}–{b} game at {venue}, IPL {season}?", "Who took the most wickets against {team} at {venue} when {a} met {b} in {season}?", "Best bowling wicket haul in {a} v {b} at {venue}, IPL {season}—who had it?", "Who was the leading wicket-taker against {team} in that {a}–{b} match at {venue} in {season}?"],
        "top_scorer": ["Who made the biggest score for {team} against {opp} at {venue} in IPL {season}?", "Who led the batting for {team} in the {a}–{b} match at {venue}, {season}?", "Who was {team}'s top run-getter against {opp} at {venue} in {season}?", "Name the leading scorer for {team} when they faced {opp} at {venue} in IPL {season}?"],
        "result": ["Who came out on top in {a} v {b} at {venue} in IPL {season}, and by what margin?", "What was the result of the {a}–{b} game at {venue} during {season}?", "How did the match at {venue} between {a} and {b} finish in IPL {season}?", "Who won {a} against {b} at {venue} in {season}, and how close was it?"],
        "innings_score": ["What total did {team} post against {opp} at {venue} in IPL {season}?", "How many did {team} make in their innings versus {opp} at {venue}, {season}?", "What was {team}'s score in the {a}–{b} match at {venue} in IPL {season}?", "Remind me of {team}'s innings total when they played {opp} at {venue} in {season}."]
    }
    # Shuffle eligible matches so the seed fixes the sample; select one match per question.
    available = list(matches)
    rng.shuffle(available)
    for field_index, field in enumerate(fields):
        target_count = 4 if field_index < 7 else 3
        made = 0
        for data in available:
            info = data["info"]
            mid = Path(data["_file"]).stem
            if mid in used_matches or mid not in chunk_map:
                continue
            main, _ = split_innings(data["innings"])
            candidates = chunk_map[mid]
            summary = next((c for c in candidates if c["kind"] == "summary"), None)
            innings_chunks = [c for c in candidates if c["kind"].startswith("innings_")]
            chosen = summary if field in {"toss", "player_of_match", "officials", "result"} else (innings_chunks[0] if innings_chunks else summary)
            if chosen is None:
                continue
            text = chosen["text"]
            answer = None
            team = main[0]["team"] if main else info["teams"][0]
            opp = next((t for t in info["teams"] if t != team), info["teams"][1])
            if field == "toss": answer = sentence(text, r" won the toss and chose to ")
            elif field == "player_of_match": answer = sentence(text, r" was the player of the match\.")
            elif field == "officials": answer = sentence(text, r"The umpires were ")
            elif field == "powerplay": answer = sentence(text, r" scored \d+ for \d+ in the powerplay")
            elif field == "boundaries": answer = sentence(text, r" hit \d+ fours? and \d+ sixes?\.")
            elif field == "dot_balls": answer = sentence(text, r"dot balls were bowled against") or sentence(text, r"dot ball[s]? were bowled against")
            elif field == "extras": answer = sentence(text, r" received \d+ extras? \(")
            elif field == "top_bowler": answer = sentence(text, r"(?:was the top wicket-taker|were the joint top wicket-takers) against")
            elif field == "top_scorer": answer = sentence(text, r"(?:top-scored with|were the joint top scorers with)")
            elif field == "result": answer = sentence(text, r"(?: won by |The match was tied|The match ended)")
            elif field == "innings_score": answer = sentence(text, r"(?: scored \d+ for \d+\.| were all out for \d+\.)")
            if not answer:
                continue
            venue = info.get("venue", "the ground")
            a, b = info["teams"]
            prompt = prompts[field][made % 4].format(a=a, b=b, team=team, opp=opp,
                                                       season=info["season"], venue=venue)
            # Guarantee one-match resolution; add a specific date only when venue and teams recur.
            qdates = date.fromisoformat(info["dates"][0])
            def fits(other):
                oi = other["info"]
                return (oi["season"] == info["season"] and set(oi["teams"]) == set(info["teams"])
                        and oi.get("venue") == venue and qdates.isoformat() in prompt)
            # Add the exact date to each prompt, which is an explicit allowed disambiguator.
            prompt = prompt.rstrip("?") + f" on {qdates.day} {qdates.strftime('%B %Y')}?"
            fitting = [m for m in matches if m["info"]["season"] == info["season"]
                       and set(m["info"]["teams"]) == set(info["teams"])
                       and m["info"].get("venue") == venue
                       and m["info"]["dates"][0] == qdates.isoformat()]
            if len(fitting) != 1:
                continue
            # Include every same-match chunk containing the exact answer text.
            gold_ids = [c["chunk_id"] for c in candidates if answer in c["text"]]
            if not gold_ids:
                continue
            selected.append({"id": f"A{len(selected)+1:03d}", "question": prompt,
                             "gold_answer": answer, "gold_chunk_ids": gold_ids,
                             "match_id": mid, "field_type": field})
            used_matches.add(mid)
            made += 1
            if made == target_count:
                break
        if made < (3 if field_index >= 7 else 4):
            raise ValueError(f"Only found {made} usable lookup examples for {field}")
    if len(selected) < 40:
        raise ValueError(f"Only generated {len(selected)} lookup questions")
    return selected[:40]


def compute_stats(matches):
    seasons = sorted({str(m["info"]["season"]) for m in matches}, key=lambda x: int(x[:4]))
    season_runs = defaultdict(Counter); season_wickets = defaultdict(Counter)
    season_sixes = Counter(); team_wins = Counter(); team_high = Counter(); venue_matches = Counter()
    all_runs = Counter(); all_wickets = Counter(); all_player_sixes = Counter(); all_sixes = 0
    match_counts = Counter(); no_result = Counter(); super_matches = Counter()
    venue_totals = defaultdict(list); team_totals = defaultdict(list)
    for match in matches:
        info = match["info"]; season = str(info["season"])
        match_counts[season] += 1
        if "winner" not in info.get("outcome", {}): no_result[season] += 1
        if any(inn.get("super_over") for inn in match["innings"]): super_matches[season] += 1
        venue = info.get("venue", "Unknown")
        venue_matches[venue] += 1
        main, _ = split_innings(match["innings"])
        for inn in main:
            runs = batter_runs(inn); wkts = bowler_wickets(inn); _f, six = boundary_counts(inn)
            season_runs[season].update(runs); all_runs.update(runs)
            season_wickets[season].update(wkts); all_wickets.update(wkts)
            season_sixes[season] += six; all_sixes += six
            for over in inn["overs"]:
                for delivery in over["deliveries"]:
                    if delivery["runs"]["batter"] == 6 and "non_boundary" not in delivery["runs"]:
                        all_player_sixes[delivery["batter"]] += 1
            total = total_runs(inn); team_totals[(season, inn["team"])].append(total)
            team_high[inn["team"]] = max(team_high[inn["team"]], total)
            venue_totals[venue].append((total, inn["team"], season))
        if "winner" in info.get("outcome", {}): team_wins[(season, info["outcome"]["winner"])] += 1
    return locals()


def make_stats(matches):
    s = compute_stats(matches)
    seasons = s["seasons"]
    rows = []; checks = []
    def add(q, answer, kind, method, template, check=None, player=None):
        row = {"id": f"B{len(rows)+1:03d}", "question_fan_name": q,
               "question_cricsheet_name": q, "gold_answer": str(answer), "question_type": kind,
               "how_computed": method, "template": template}
        if player:
            cricsheet, confidence = player
            row["question_cricsheet_name"] = q.replace(FULL_NAMES.get(cricsheet, cricsheet), cricsheet)
            row["cricsheet_player"] = cricsheet
            row["name_confidence"] = confidence
        else:
            replacements = [(full, short) for short, full in FULL_NAMES.items() if full in q]
            for full, short in replacements:
                row["question_cricsheet_name"] = row["question_cricsheet_name"].replace(full, short)
            if replacements:
                row["name_confidence"] = "high"
        rows.append(row)
        if check:
            checks.append({"label": kind, "expected": str(answer), "direct": str(check), "match": str(answer) == str(check)})
    # Season-derived questions use every first eight data seasons, discovered above.
    for season_index, season in enumerate(seasons[:8]):
        batter, score = s["season_runs"][season].most_common(1)[0]
        fan = FULL_NAMES.get(batter, batter); confidence = "high" if batter in FULL_NAMES else "low"
        q_runs = f"How many IPL runs did {fan} score in {season}?" if season_index % 2 == 0 else f"What was {fan}'s run tally for IPL {season}?"
        add(q_runs, score, "player_season_runs",
            "Sum batter_runs() across non-super-over innings in this season.", f"player runs by season form {season_index % 2 + 1}",
            sum_direct(matches, season, batter), (batter, confidence))
        bowler, wickets = s["season_wickets"][season].most_common(1)[0]
        fanb = FULL_NAMES.get(bowler, bowler); confidenceb = "high" if bowler in FULL_NAMES else "low"
        q_wickets = f"How many wickets did {fanb} take in IPL {season}?" if season_index % 2 == 0 else f"What was {fanb}'s wicket tally in IPL {season}?"
        add(q_wickets, wickets, "bowler_season_wickets",
            "Sum bowler_wickets() across non-super-over innings in this season.", f"bowler wickets by season form {season_index % 2 + 1}",
            sum_wickets_direct(matches, season, bowler), (bowler, confidenceb))
    for season in seasons[:4]:
        add(f"How many sixes were hit across IPL {season}?", s["season_sixes"][season], "season_sixes",
            "Sum boundary_counts() sixes over all main innings.", "season six total")
    # Eight all-time questions, with raw-data answers.
    for kind, counter, noun in [("all_time_runs", s["all_runs"], "runs"), ("all_time_wickets", s["all_wickets"], "wickets")]:
        amount = max(counter.values()); leaders = sorted(name for name, value in counter.items() if value == amount)
        named = ", ".join(FULL_NAMES.get(x, x) for x in leaders)
        add(f"Who has the most {noun} in the IPL data, and how many?", f"{named}: {amount}", kind,
            f"Sum {('batter_runs()' if noun == 'runs' else 'bowler_wickets()')} over all main innings.", f"all time leader {noun}", player=(leaders[0], "high" if leaders[0] in FULL_NAMES else "low"))
    add("How many sixes were hit across all IPL seasons in these files?", s["all_sixes"], "all_time_sixes", "Sum boundary_counts() sixes across all main innings.", "all time sixes")
    highest = max(max(values) for values in s["team_totals"].values())
    team, season = next((team, yr) for (yr, team), vals in s["team_totals"].items() if highest in vals)
    add("What is the highest team innings total in the raw IPL files?", f"{team}: {highest} ({season})", "all_time_highest_total", "Take the maximum total_runs() across all main innings.", "all time high total")
    add("How many match files are in the raw IPL folder?", len(matches), "all_time_match_files", "Count .json files in data/raw.", "file count")
    most_sixes = max(s["all_player_sixes"].values())
    sixers = sorted(name for name, value in s["all_player_sixes"].items() if value == most_sixes)
    add(f"Who has hit the most sixes across these IPL seasons, and how many?", f"{', '.join(FULL_NAMES.get(n, n) for n in sixers)}: {most_sixes}", "all_time_sixes_leader", "Count batter-scored sixes excluding non-boundaries for each player across all main innings.", "all-time sixes leader", player=(sixers[0], "high" if sixers[0] in FULL_NAMES else "low"))
    no_result_total = sum(1 for m in matches if "winner" not in m["info"].get("outcome", {}))
    add("How many raw match files have no winner recorded?", no_result_total, "all_time_no_result_files", "Count raw JSON outcomes without a winner key.", "all-time no-result files")
    super_total = sum(1 for m in matches if any(inn.get("super_over") for inn in m["innings"]))
    add("How many match files include a super over?", super_total, "all_time_super_over_matches", "Count raw files containing at least one super-over innings.", "all-time super-over files")
    busiest = s["venue_matches"].most_common(1)[0]
    add(f"How many matches are in the files for {busiest[0]}?", busiest[1], "venue_match_count", "Count raw JSON files by info.venue.", "venue matches")
    peak = max(s["venue_totals"], key=lambda v: max(t[0] for t in s["venue_totals"][v]))
    vtotal, vteam, vseason = max(s["venue_totals"][peak])
    add(f"What was the biggest innings total at {peak}?", f"{vteam}: {vtotal} ({vseason})", "venue_highest_total", "Take maximum total_runs() by venue from main innings.", "venue high total")
    # Five pairwise comparisons use a fixed set of widely known players and computed season totals.
    pairs = [("V Kohli", "RG Sharma"), ("MS Dhoni", "SK Raina"), ("DA Warner", "S Dhawan"), ("AB de Villiers", "CH Gayle"), ("KL Rahul", "AM Rahane")]
    for ix, (p1, p2) in enumerate(pairs):
        season = seasons[ix % len(seasons)]
        a, b = s["season_runs"][season][p1], s["season_runs"][season][p2]
        f1, f2 = FULL_NAMES[p1], FULL_NAMES[p2]
        answer = f"{f1}: {a}; {f2}: {b}; {f1 if a > b else f2 if b > a else 'tie'} scored more"
        add(f"In IPL {season}, who scored more runs, {f1} or {f2}?", answer, "player_runs_comparison",
            "Compare the two players' summed batter_runs() values in the season.", "compare two season players")
    # Four team-specific questions and three venue-specific questions.
    team = "Mumbai Indians"
    season = seasons[-1]
    wins = s["team_wins"][(season, team)]
    add(f"How many games did Mumbai Indians win in IPL {season}?", wins, "team_season_wins", "Count info.outcome.winner for Mumbai Indians and this season.", "team wins by season")
    th = s["team_high"][team]
    add(f"What is Mumbai Indians' highest innings total in these IPL files?", th, "team_highest_total", "Maximum total_runs() over Mumbai Indians main innings.", "team all-time high")
    most_wins = max((wins, yr) for (yr, t), wins in s["team_wins"].items() if t == team)
    add(f"What is Mumbai Indians' highest win count in a single season?", f"{most_wins[0]} ({most_wins[1]})", "team_best_season_wins", "Max season match-winner count for Mumbai Indians.", "team best season")
    team_files = sum(1 for m in matches if team in m["info"]["teams"])
    add(f"How many IPL match files include Mumbai Indians?", team_files, "team_match_count", "Count raw JSON files with Mumbai Indians in info.teams.", "team file count")
    # One more venue count question makes three venue questions total.
    add(f"How many IPL match files list {peak}?", s["venue_matches"][peak], "venue_match_count", "Count raw JSON files by info.venue.", "venue matches")
    # Ten direct raw-loop checks covering distinct fact types.
    direct_checks = independent_checks(matches, s)
    # Remove any unnecessary template helper from persisted schema; it is used only for report counts.
    return rows, direct_checks, seasons, s


def sum_direct(matches, season, player):
    total = 0
    for match in matches:
        if str(match["info"]["season"]) != season: continue
        main, _ = split_innings(match["innings"])
        for inn in main:
            for over in inn["overs"]:
                for d in over["deliveries"]:
                    if d["batter"] == player: total += d["runs"]["batter"]
    return total


def sum_wickets_direct(matches, season, player):
    legal = {"caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"}
    total = 0
    for match in matches:
        if str(match["info"]["season"]) != season: continue
        main, _ = split_innings(match["innings"])
        for inn in main:
            for over in inn["overs"]:
                for d in over["deliveries"]:
                    total += sum(1 for w in d.get("wickets", []) if w["kind"] in legal and d["bowler"] == player)
    return total


def independent_checks(matches, stats):
    # Plain nested loops independent of the aggregation helpers.
    checks = []
    runs = 0; wkts = 0; sixes = 0; season_sixes = 0; high = 0; team_wins = 0; venue_count = 0
    total_dots = 0; match_files = 0; no_result = 0; super_matches = 0
    wanted_season = stats["seasons"][0]; wanted_team = "Mumbai Indians"; wanted_venue = stats["venue_matches"].most_common(1)[0][0]
    legal = {"caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"}
    for m in matches:
        info = m["info"]
        if str(info["season"]) == wanted_season:
            match_files += 1
            if "winner" not in info.get("outcome", {}): no_result += 1
            if any(i.get("super_over") for i in m["innings"]): super_matches += 1
        if info.get("venue") == wanted_venue: venue_count += 1
        if str(info["season"]) == wanted_season and info.get("outcome", {}).get("winner") == wanted_team: team_wins += 1
        main = [i for i in m["innings"] if not i.get("super_over")]
        for inn in main:
            innings_total = 0
            for over in inn["overs"]:
                for d in over["deliveries"]:
                    innings_total += d["runs"]["total"]
                    if d["runs"]["batter"] == 6 and "non_boundary" not in d["runs"]: sixes += 1
                    if str(info["season"]) == wanted_season and d["runs"]["batter"] == 6 and "non_boundary" not in d["runs"]: season_sixes += 1
                    extras = d.get("extras", {})
                    if d["runs"]["batter"] == 0 and "wides" not in extras and "noballs" not in extras: total_dots += 1
                    if d["batter"] == "V Kohli": runs += d["runs"]["batter"]
                    for w in d.get("wickets", []):
                        if w["kind"] in legal and d["bowler"] == "YS Chahal": wkts += 1
            high = max(high, innings_total)
    checks.extend([
        ("season match files", stats["match_counts"][wanted_season], match_files),
        ("season no-result files", stats["no_result"][wanted_season], no_result),
        ("season files with super over", stats["super_matches"][wanted_season], super_matches),
        ("season six total", stats["season_sixes"][wanted_season], season_sixes),
        ("all-time highest total", max(max(x) for x in stats["team_totals"].values()), high),
        ("Mumbai wins in first data season", stats["team_wins"][(wanted_season, wanted_team)], team_wins),
        ("busiest venue file count", stats["venue_matches"][wanted_venue], venue_count),
        ("Virat Kohli all-time batter runs", stats["all_runs"]["V Kohli"], runs),
        ("Yuzvendra Chahal all-time bowler wickets", stats["all_wickets"]["YS Chahal"], wkts),
        ("all-time dot balls", direct_total_dots(matches), total_dots),
    ])
    return [{"check": label, "aggregate_answer": str(a), "direct_loop_answer": str(b), "match": a == b} for label, a, b in checks]


def direct_total_dots(matches):
    count = 0
    for m in matches:
        for inn in m["innings"]:
            if inn.get("super_over"): continue
            for over in inn["overs"]:
                for d in over["deliveries"]:
                    ex = d.get("extras", {})
                    if d["runs"]["batter"] == 0 and "wides" not in ex and "noballs" not in ex: count += 1
    return count


def old_ambiguity(matches, old_a, chunks):
    raw_by_id = {Path(m["_file"]).stem: m for m in matches}
    chunk_by_id = {c["match_id"]: c for c in chunks}
    examples = []; count = 0
    for row in old_a:
        mid = row["match_id"]
        if mid not in raw_by_id: continue
        info = raw_by_id[mid]["info"]
        # Re-run the match identity using details present in the question itself.
        q = row["question"]
        season = str(info["season"])
        if season not in q or not all(team in q for team in info["teams"]):
            continue
        day = date.fromisoformat(info["dates"][0])
        date_text = f"{day.day} {day.strftime('%B %Y')}"
        venue = info.get("venue", "")
        named_date = date_text in q
        named_venue = bool(venue and venue in q)
        fitting = [m for m in matches if str(m["info"]["season"]) == season and set(m["info"]["teams"]) == set(info["teams"])
                   and (not named_date or m["info"]["dates"][0] == info["dates"][0])
                   and (not named_venue or m["info"].get("venue") == venue)]
        if len(fitting) > 1:
            count += 1
            if len(examples) < 3: examples.append((q, len(fitting)))
    return count, examples


def main():
    matches = load_matches(); chunks = read_jsonl(CHUNKS)
    lookup = make_lookup(matches, chunks)
    # Validate identity from only the details written in each question.
    for row in lookup:
        source = next(m for m in matches if Path(m["_file"]).stem == row["match_id"])
        info = source["info"]
        played = date.fromisoformat(info["dates"][0])
        named_date = f"{played.day} {played.strftime('%B %Y')}"
        fitting = [m for m in matches if str(m["info"]["season"]) == str(info["season"])
                   and str(m["info"]["season"]) in row["question"]
                   and all(team in row["question"] for team in m["info"]["teams"])
                   and m["info"].get("venue", "") in row["question"]
                   and named_date in row["question"]
                   and m["info"]["dates"][0] == info["dates"][0]]
        if len(fitting) != 1 or Path(fitting[0]["_file"]).stem != row["match_id"]:
            raise ValueError(f"Question does not identify exactly one match ({len(fitting)}): {row['question']}")
        matching_chunks = [c["chunk_id"] for c in chunks if c["match_id"] == row["match_id"]
                           and row["gold_answer"] in c["text"]]
        if row["gold_chunk_ids"] != matching_chunks:
            raise ValueError(f"Chunk ids do not match answer text for {row['id']}")
    write_jsonl(EVALS / "set_a_lookup_v2.jsonl", lookup)
    stats_rows, checks, seasons, s = make_stats(matches)
    # Exact 40 expected: trim/add only data-derived questions if corpus differs.
    stats_rows = stats_rows[:40]
    template_counts = Counter(r["template"] for r in stats_rows)
    if len(stats_rows) != 40 or max(template_counts.values()) > 5:
        raise ValueError("Set B question count or template limit failed")
    for row in stats_rows: row.pop("template", None)
    write_jsonl(EVALS / "set_b_stats_v2.jsonl", stats_rows)
    old_a = read_jsonl(ROOT / "evals" / "archive" / "v1" / "set_a_lookup.jsonl")
    ambiguity, examples = old_ambiguity(matches, old_a, chunks)
    # Match count table uses every JSON file; a no-result has no outcome.winner.
    table = "\n".join(f"| {season} | {s['match_counts'][season]} | {s['no_result'][season]} | {s['super_matches'][season]} |" for season in seasons)
    templates_a = Counter(r["field_type"] for r in lookup)
    templates_b = template_counts
    check_text = "\n".join(f"- {'PASS' if c['match'] else 'MISMATCH'}: {c['check']} — aggregate {c['aggregate_answer']}, direct loop {c['direct_loop_answer']}." for c in checks)
    low = sorted({r.get("cricsheet_player") for r in stats_rows if r.get("name_confidence") == "low"})
    all_questions = "\n".join(["### Set A", *[f"- {r['id']} [{r['field_type']}] {r['question']} — {r['gold_answer']} (chunks: {', '.join(r['gold_chunk_ids'])})" for r in lookup], "### Set B", *[f"- {r['id']} [{r['question_type']}] {r['question_fan_name']} — {r['gold_answer']}" for r in stats_rows]])
    ambiguous_examples = "\n".join(f"- {q} — {n} raw matches fit." for q, n in examples) or "- No examples found."
    template_lines = "\n".join([*(f"- Set A `{key}`: {n}" for key, n in sorted(templates_a.items())), *(f"- Set B `{key}`: {n}" for key, n in sorted(templates_b.items()))])
    notes = f"""# IPL evaluation set v2 generation report

## Counts and templates
- Set A: {len(lookup)} questions.
- Set B: {len(stats_rows)} questions.
- Questions per template/type:
{template_lines}

## Season inventory and match counts
Seasons are derived from the `info.season` values in all JSON files found in `data/raw`.
| Season | Match files | No result | Files containing a super over |
|---|---:|---:|---:|
{table}

“Matches played” here means the count of raw `.json` match files whose `info.season` equals the season. It counts each file once, including tied/no-result matches and matches with a super over; super-over innings are excluded only from innings statistics. Thus it is a file count, not a count of decided matches or innings. There are {len(matches)} JSON files present. This count cannot establish whether source files are missing; it only describes the local folder. The 2007/08 and 2009 values are shown in the table above.

## First-set ambiguity audit
Using each original question's named teams and season, plus any date or venue actually stated, {ambiguity} of the original 30 questions matched more than one raw match.
{ambiguous_examples}

## Fan-name confidence
Low-confidence Cricsheet player names to review: {', '.join(low) if low else 'none'}.
High confidence marks a recognized full name in the local mapping. Unmapped Cricsheet initials retain their source form and are marked low.

## Ten independent raw-loop cross-checks
{check_text}

## All questions with gold answers
{all_questions}

## Uncertainties and skips
- A super-over match is counted once in match-file totals. Super-over innings are excluded from every innings-derived batting, bowling, boundary and dot-ball aggregate.
- “No result” means `info.outcome` has no `winner` key; ties with an eliminator are counted as no-result under that specific definition.
- Venue questions use the exact `info.venue` string, and venue match counts include every raw match file at that ground.
- Any unavailable leader full name is recorded at low confidence for manual review.
"""
    (EVALS / "generation_notes_v2.md").write_text(notes, encoding="utf-8")
    print(notes)


if __name__ == "__main__":
    main()
