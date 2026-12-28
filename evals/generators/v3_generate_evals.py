"""Create the v3 cricket evaluation data and corpus audit."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import (  # noqa: E402
    batter_runs, boundary_counts, bowler_wickets, extras_breakdown,
    powerplay_score, split_innings, total_runs,
)

EVALS = ROOT / "evals" / "questions"
RAW = ROOT / "data" / "raw"
CHUNKS = ROOT / "data" / "processed" / "chunks.jsonl"

GROUND_ALIASES = {
    "M Chinnaswamy Stadium": {
        "M Chinnaswamy Stadium, Bangalore", "M Chinnaswamy Stadium, Bengaluru",
    },
    "Arun Jaitley Stadium (formerly Feroz Shah Kotla)": {
        "Feroz Shah Kotla, Delhi", "Arun Jaitley Stadium",
    },
    "Punjab Cricket Association Stadium (Mohali)": {
        "Punjab Cricket Association Stadium, Mohali, Chandigarh",
        "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh",
    },
    "Narendra Modi Stadium (formerly Sardar Patel Stadium)": {
        "Sardar Patel Stadium, Motera, Ahmedabad", "Narendra Modi Stadium, Ahmedabad",
    },
}

FAN_NAMES = {
    "V Kohli": "Virat Kohli", "RG Sharma": "Rohit Sharma", "DA Warner": "David Warner",
    "S Dhawan": "Shikhar Dhawan", "MS Dhoni": "MS Dhoni", "SK Raina": "Suresh Raina",
    "AB de Villiers": "AB de Villiers", "CH Gayle": "Chris Gayle", "KL Rahul": "KL Rahul",
    "AM Rahane": "Ajinkya Rahane", "KS Williamson": "Kane Williamson", "JC Buttler": "Jos Buttler",
    "YS Chahal": "Yuzvendra Chahal", "B Kumar": "Bhuvneshwar Kumar", "AJ Tye": "Andrew Tye",
    "Imran Tahir": "Imran Tahir", "K Rabada": "Kagiso Rabada", "HV Patel": "Harshal Patel",
    "Shubman Gill": "Shubman Gill", "Mohammed Shami": "Mohammed Shami",
    "RD Gaikwad": "Ruturaj Gaikwad", "B Sai Sudharsan": "Sai Sudharsan",
    "M Prasidh Krishna": "Prasidh Krishna", "V Suryavanshi": "Vaibhav Suryavanshi",
    "SE Marsh": "Shaun Marsh", "Sohail Tanvir": "Sohail Tanvir", "ML Hayden": "Matthew Hayden",
    "RP Singh": "Rudra Pratap Singh", "SR Tendulkar": "Sachin Tendulkar", "PP Ojha": "Pragyan Ojha",
    "SL Malinga": "Lasith Malinga", "M Morkel": "Morne Morkel", "MEK Hussey": "Michael Hussey",
    "DJ Bravo": "Dwayne Bravo", "RV Uthappa": "Robin Uthappa", "MM Sharma": "Mohit Sharma",
    "SR Watson": "Shane Watson", "R Ashwin": "Ravichandran Ashwin", "AD Russell": "Andre Russell",
    "JJ Bumrah": "Jasprit Bumrah", "F du Plessis": "Faf du Plessis", "Q de Kock": "Quinton de Kock",
}


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_matches():
    found = []
    for path in sorted(RAW.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        item["_file"] = path.name
        found.append(item)
    return found


def sentences(text, pattern):
    for value in re.split(r"(?<=\.)\s+", text):
        if re.search(pattern, value):
            return value.strip()
    return None


def fix_easy_questions(rows, chunks, matches):
    for row in rows:
        question = row["question"]
        question = question.replace(". on ", " on ")
        if row["id"] == "A004":
            question = "What was the toss call when Delhi Daredevils played Rajasthan Royals in IPL 2009/10 at Feroz Shah Kotla, Delhi on 31 March 2010?"
        elif row["id"] == "A018":
            question = "How many fours and sixes did Kolkata Knight Riders hit against Delhi Capitals at Narendra Modi Stadium, Ahmedabad in IPL 2021 on 29 April 2021?"
        elif row["id"] == "A027":
            question = "How many extras did Royal Challengers Bangalore receive in their innings against Rajasthan Royals at Maharashtra Cricket Association Stadium, Pune in IPL 2015 on 20 May 2015?"
        elif row["id"] == "A021":
            question = "How many dot balls were bowled in Rajasthan Royals' innings against Pune Warriors at Maharashtra Cricket Association Stadium, Pune in IPL 2013 on 11 April 2013?"
        elif row["id"] == "A022":
            question = "How many dot balls were bowled in Chennai Super Kings' innings against Sunrisers Hyderabad at Rajiv Gandhi International Stadium, Uppal in IPL 2024 on 5 April 2024?"
        elif row["id"] == "A023":
            question = "How many dot balls were bowled in Deccan Chargers' innings against Kings XI Punjab at Punjab Cricket Association Stadium, Mohali, Chandigarh in IPL 2007/08 on 23 May 2008?"
        elif row["id"] == "A024":
            question = "How many dot balls were bowled in Royal Challengers Bangalore's innings against Chennai Super Kings at Maharashtra Cricket Association Stadium, Pune in IPL 2022 on 4 May 2022?"
        elif row["id"] == "A031":
            question = "Who took the most wickets in Mumbai Indians' innings against Lucknow Super Giants at Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow in IPL 2024 on 30 April 2024?"
        row["question"] = question
        row["difficulty"] = "easy"
        row["gold_chunk_ids"] = [c["chunk_id"] for c in chunks
                                 if c["match_id"] == row["match_id"] and row["gold_answer"] in c["text"]]
        if not row["gold_chunk_ids"]:
            raise ValueError(f"No chunk contains the answer for {row['id']}")
    glitches = []
    for row in rows:
        q = row["question"]
        if re.search(r"\?\s*\?|\.\s+on\b|I mean|\b(?:oops|note to self)\b", q, re.I):
            glitches.append((row["id"], q))
    if glitches:
        raise ValueError(f"Question wording checks failed: {glitches}")
    for row in rows:
        source = next(m for m in matches if Path(m["_file"]).stem == row["match_id"])
        info = source["info"]
        played = date.fromisoformat(info["dates"][0])
        exact_date = f"{played.day} {played.strftime('%B %Y')}"
        venue = info.get("venue", "")
        if (str(info["season"]) not in row["question"] or
                not all(team in row["question"] for team in info["teams"]) or
                exact_date not in row["question"] or venue not in row["question"]):
            raise ValueError(f"Easy question lost its teams, season, exact date, or venue: {row['id']}")
        if not any(venue in c["text"] for c in chunks if c["match_id"] == row["match_id"]):
            raise ValueError(f"Venue is not preserved from that match's chunk: {row['id']}")
        fitting = [m for m in matches if str(m["info"]["season"]) == str(info["season"])
                   and set(m["info"]["teams"]) == set(info["teams"])
                   and m["info"].get("venue", "") == venue
                   and m["info"]["dates"][0] == info["dates"][0]]
        if len(fitting) != 1 or Path(fitting[0]["_file"]).stem != row["match_id"]:
            raise ValueError(f"Easy question does not identify exactly one match: {row['id']}")
    # Check that match-specific inning answers name the team/innings in the question.
    for row in rows:
        if row["field_type"] in {"dot_balls", "top_bowler"}:
            match_chunks = [c for c in chunks if c["match_id"] == row["match_id"]]
            answer = row["gold_answer"]
            against = re.search(r"against ([\w '&-]+?)(?: with| in total|\.)", answer)
            needs_explicit_innings = row["field_type"] == "dot_balls" or row["id"] == "A031"
            if against and (against.group(1) not in row["question"] or
                            (needs_explicit_innings and "innings" not in row["question"].lower())):
                raise ValueError(f"Innings target missing from question {row['id']}")
        elif row["field_type"] in {"powerplay", "boundaries", "extras", "top_scorer", "innings_score"}:
            match_chunks = [c for c in chunks if c["match_id"] == row["match_id"]]
            source = next((c["text"] for c in match_chunks if row["gold_answer"] in c["text"]), "")
            if row["field_type"] == "top_scorer":
                score = re.search(r"\.\s+([\w .&'-]+?) (?:scored \d+ for|were all out for) \d+", source)
                if not score:
                    score = re.search(r"\.\s+([\w .&'-]+?) scored \d+ for \d+", source)
                team_name = score.group(1).strip() if score else None
            else:
                start = re.match(r"([\w .&'-]+?) (?:scored \d+ for|were all out for|hit \d+ fours?|received \d+ extras?)", row["gold_answer"])
                team_name = start.group(1).strip() if start else None
            if team_name and team_name not in row["question"]:
                raise ValueError(f"Innings team missing from question {row['id']}: {team_name}")
    return rows


def fan_season_labels(matches):
    dates = defaultdict(list)
    for match in matches:
        dates[str(match["info"]["season"])].extend(match["info"]["dates"])
    return {season: min(values)[:4] for season, values in dates.items()}


def canonical_ground(venue):
    for group, spellings in GROUND_ALIASES.items():
        if venue in spellings:
            return group
    return venue


def aggregate_stats(matches):
    data = {
        "seasons": sorted({str(m["info"]["season"]) for m in matches}, key=lambda x: min(m["info"]["dates"][0] for m in matches if str(m["info"]["season"]) == x)),
        "runs": defaultdict(Counter), "wickets": defaultdict(Counter), "sixes": Counter(),
        "batter_appearances": Counter(), "bowler_balls": Counter(), "player_sixes": Counter(),
        "team_runs": defaultdict(Counter), "team_bowling_wickets": defaultdict(Counter),
        "wins": Counter(), "team_high": Counter(), "all_runs": Counter(), "all_wickets": Counter(),
        "team_total_max": None, "venue_matches": Counter(), "venue_high": {}, "match_counts": Counter(),
    }
    for match in matches:
        info = match["info"]; season = str(info["season"])
        data["match_counts"][season] += 1
        data["venue_matches"][canonical_ground(info.get("venue", "Unknown"))] += 1
        outcome = info.get("outcome", {})
        if "winner" in outcome:
            data["wins"][(season, outcome["winner"])] += 1
        main, _ = split_innings(match["innings"])
        for innings in main:
            runs = batter_runs(innings)
            wkts = bowler_wickets(innings)
            fours, sixes = boundary_counts(innings)
            data["runs"][season].update(runs)
            data["team_runs"][(season, innings["team"])].update(runs)
            data["wickets"][season].update(wkts)
            data["sixes"][season] += sixes
            data["all_runs"].update(runs)
            data["all_wickets"].update(wkts)
            value = total_runs(innings)
            team = innings["team"]
            data["team_high"][team] = max(data["team_high"].get(team, 0), value)
            if data["team_total_max"] is None or value > data["team_total_max"][0]:
                data["team_total_max"] = (value, team, season)
            ground = canonical_ground(info.get("venue", "Unknown"))
            if ground not in data["venue_high"] or value > data["venue_high"][ground][0]:
                data["venue_high"][ground] = (value, team, season)
            for over in innings["overs"]:
                for delivery in over["deliveries"]:
                    data["batter_appearances"][(season, delivery["batter"])] += 1
                    data["bowler_balls"][(season, delivery["bowler"])] += 1
                    if delivery["runs"]["batter"] == 6 and "non_boundary" not in delivery["runs"]:
                        data["player_sixes"][delivery["batter"]] += 1
        # Attribute wickets to the bowling team's players, as opposed to the batting team.
        player_teams = info.get("players", {})
        for team in info["teams"]:
            bowlers = set(player_teams.get(team, []))
            for innings in main:
                if innings["team"] == team:
                    continue
                for bowler, count in bowler_wickets(innings).items():
                    if bowler in bowlers:
                        data["team_bowling_wickets"][(season, team)][bowler] += count
    return data


def top_answer(counter):
    if not counter:
        return [], 0
    high = max(counter.values())
    return sorted(name for name, value in counter.items() if value == high), high


def make_stats_v3(matches):
    data = aggregate_stats(matches)
    fan_years = fan_season_labels(matches)
    rows = []

    def add(fan_question, source_question, answer, kind, computation, method,
            season=None, confidence=None, gold_note=None, players=None):
        row = {
            "id": f"B{len(rows)+1:03d}", "question_fan_name": fan_question,
            "question_cricsheet_name": source_question, "gold_answer": str(answer),
            "question_type": kind, "underlying_computation": computation,
            "how_computed": method, "name_confidence": confidence,
            "cricsheet_season": season,
            "gold_note": gold_note,
        }
        if players:
            row["player_source_names"] = players
        rows.append(row)

    seasons_recent = [s for s in data["seasons"] if int(fan_years[s]) >= 2022]
    for season in seasons_recent[-5:]:
        player, runs = data["runs"][season].most_common(1)[0]
        appearances = data["batter_appearances"][(season, player)]
        if appearances < 1:
            continue
        fan = FAN_NAMES.get(player, player)
        conf = "high" if player in FAN_NAMES else "low"
        add(f"How many runs did {fan} score in IPL {fan_years[season]}?",
            f"How many runs did {player} score in IPL {fan_years[season]}?", runs,
            "player_season_runs", "sum batter runs by player and season",
            "Sum batter_runs() across all non-super-over innings in the season.", season, conf, players=[player])

    for season in seasons_recent[-5:]:
        eligible = [(p, n) for p, n in data["wickets"][season].items()
                    if data["bowler_balls"][(season, p)] > 0]
        player, wickets = max(eligible, key=lambda pair: pair[1])
        fan = FAN_NAMES.get(player, player)
        conf = "high" if player in FAN_NAMES else "low"
        add(f"How many wickets did {fan} take in IPL {fan_years[season]}?",
            f"How many wickets did {player} take in IPL {fan_years[season]}?", wickets,
            "player_season_wickets", "sum bowler wickets by player and season",
            "Sum bowler_wickets() across all non-super-over innings in the season.", season, conf, players=[player])

    for season in data["seasons"][:5]:
        add(f"How many sixes were hit in IPL {fan_years[season]}?",
            f"How many sixes were hit in IPL {fan_years[season]}?", data["sixes"][season],
            "season_sixes", "sum innings six counts by season",
            "Sum boundary_counts() sixes across all non-super-over innings.", season)

    # All-time leaders and records.
    for counter_key, noun, kind, computation, method in [
        ("all_runs", "runs", "all_time_runs_leader", "all-time runs by batter", "Sum batter_runs() over all main innings."),
        ("all_wickets", "wickets", "all_time_wickets_leader", "all-time wickets by bowler", "Sum bowler_wickets() over all main innings."),
        ("player_sixes", "sixes", "all_time_sixes_leader", "all-time sixes by batter", "Count batter-scored sixes excluding non-boundaries across all main innings."),
    ]:
        leaders, amount = top_answer(data[counter_key])
        name = leaders[0]
        fan = FAN_NAMES.get(name, name)
        conf = "high" if name in FAN_NAMES else "low"
        add(f"Who has hit the most {noun} in IPL history, and how many?",
            f"Who has hit the most {noun} in IPL history, and how many?",
            f"{fan}: {amount}", kind, computation, method, confidence=conf)
        rows[-1]["leader_cricsheet_name"] = name
        rows[-1]["player_source_names"] = leaders
    value, team, season = data["team_total_max"]
    add("What is the highest team innings total in IPL history?",
        "What is the highest team innings total in IPL history?", f"{team}: {value} (IPL {fan_years[season]})",
        "all_time_highest_total", "maximum innings total across all teams and seasons",
        "Take the maximum total_runs() across non-super-over innings.")
    team_total_wins = Counter()
    for (_season, team), wins in data["wins"].items():
        team_total_wins[team] += wins
    win_leaders, win_total = top_answer(team_total_wins)
    add("Which team has won the most IPL matches, and how many?",
        "Which team has won the most IPL matches, and how many?",
        f"{', '.join(win_leaders)}: {win_total}", "all_time_team_wins",
        "total match wins by team across all seasons",
        "Count info.outcome.winner by team across the raw match JSON records.")

    # Team questions: two season win counts and two team-high totals.
    for team, season in [("Mumbai Indians", next(s for s in reversed(data["seasons"]) if (s, "Mumbai Indians") in data["wins"])),
                         ("Kolkata Knight Riders", next(s for s in reversed(data["seasons"]) if (s, "Kolkata Knight Riders") in data["wins"]))]:
        add(f"How many matches did {team} win in IPL {fan_years[season]}?",
            f"How many matches did {team} win in IPL season {season}?", data["wins"][(season, team)],
            "team_season_wins", "match wins by team and season",
            "Count outcome winners for the named team and Cricsheet season.", season)
    for team in ["Mumbai Indians", "Chennai Super Kings"]:
        add(f"What is {team}'s highest innings total in IPL?",
            f"What is {team}'s highest innings total in IPL?", data["team_high"][team],
            "team_highest_total", "maximum innings total for a team across seasons",
            "Take the maximum total_runs() for the named team in main innings.")

    # Three ground-wide questions. Names and counts are normalized across aliases.
    wankhede = "Wankhede Stadium, Mumbai"
    add("How many matches have been played at Wankhede Stadium?",
        "How many matches have been played at Wankhede Stadium?", data["venue_matches"][wankhede],
        "venue_match_count", "match count by canonical venue", "Count each raw match record once by canonical ground.")
    ground = "M Chinnaswamy Stadium"
    best, best_team, best_season = data["venue_high"][ground]
    add("What is the highest innings total at M Chinnaswamy Stadium in Bangalore or Bengaluru?",
        "What is the highest innings total at M Chinnaswamy Stadium in Bangalore or Bengaluru?",
        f"{best_team}: {best} (IPL {fan_years[best_season]})", "venue_highest_total",
        "maximum innings total across all spellings of a ground",
        "Take the maximum total_runs() for both Bangalore and Bengaluru Chinnaswamy venue strings.")
    add("How many matches have been played at M Chinnaswamy Stadium in Bangalore or Bengaluru?",
        "How many matches have been played at M Chinnaswamy Stadium in Bangalore or Bengaluru?",
        data["venue_matches"][ground], "venue_match_count", "match count by canonical venue",
        "Sum match counts for Bangalore and Bengaluru Chinnaswamy venue strings.")

    comparisons = [("V Kohli", "RG Sharma"), ("DA Warner", "S Dhawan"),
                   ("MS Dhoni", "SK Raina"), ("AB de Villiers", "CH Gayle"),
                   ("KL Rahul", "AM Rahane")]
    comparison_seasons = [s for s in data["seasons"] if int(fan_years[s]) >= 2016]
    made_comp = 0
    for season in comparison_seasons:
        pair = comparisons[made_comp]
        p1, p2 = pair
        if not all(data["batter_appearances"][(season, p)] > 0 for p in pair):
            continue
        f1, f2 = FAN_NAMES[p1], FAN_NAMES[p2]
        r1, r2 = data["runs"][season][p1], data["runs"][season][p2]
        leader = f1 if r1 > r2 else f2 if r2 > r1 else "tie"
        answer = f"{f1}: {r1}; {f2}: {r2}; {leader} scored more" if leader != "tie" else f"{f1}: {r1}; {f2}: {r2}; tie"
        add(f"In IPL {fan_years[season]}, who scored more, {f1} or {f2}?",
            f"In Cricsheet season {season}, who scored more, {p1} or {p2}?", answer,
            "player_runs_comparison", "compare two players' season run totals",
            "Compare the two players' batter_runs() totals in this season.", season, "high")
        rows[-1]["player_source_names"] = [p1, p2]
        made_comp += 1
        if made_comp == len(comparisons):
            break
    if made_comp != 5:
        raise ValueError(f"Could build only {made_comp} player comparisons with both players present")

    # New team-season leaders: three batting leaders and two bowling leaders.
    scorer_requests = [("Sunrisers Hyderabad", "2017"), ("Mumbai Indians", "2019"), ("Gujarat Titans", "2023")]
    for team, season in scorer_requests:
        counter = data["team_runs"][(season, team)]
        names, score = top_answer(counter)
        add(f"Who was the top scorer for {team} in IPL {fan_years[season]}?",
            f"Who was the top scorer for {team} in Cricsheet season {season}?",
            f"{', '.join(FAN_NAMES.get(n, n) for n in names)}: {score}",
            "team_season_top_scorer", "top batter for a team in one season",
            "Aggregate batter_runs() in that team's innings across the season.", season,
            "high" if all(n in FAN_NAMES for n in names) else "low", players=names)
    bowler_requests = [("Chennai Super Kings", "2024"), ("Rajasthan Royals", "2022")]
    for team, season in bowler_requests:
        counter = data["team_bowling_wickets"][(season, team)]
        names, wkts = top_answer(counter)
        add(f"Who was the top wicket-taker for {team} in IPL {fan_years[season]}?",
            f"Who was the top wicket-taker for {team} in Cricsheet season {season}?",
            f"{', '.join(FAN_NAMES.get(n, n) for n in names)}: {wkts}",
            "team_season_top_bowler", "top bowler for a team in one season",
            "Sum bowler_wickets() in opponents' innings, counting bowlers on the named team.", season,
            "high" if all(n in FAN_NAMES for n in names) else "low", players=names)

    # Natural season match counts; gold_note defines the record-count convention.
    for season in [data["seasons"][0], data["seasons"][2], next(s for s in data["seasons"] if int(fan_years[s]) == 2016)]:
        add(f"How many matches were played in IPL {fan_years[season]}?",
            f"How many matches were played in Cricsheet season {season}?", data["match_counts"][season],
            "season_match_count", "count matches by season", "Count one local raw JSON record once per season, including no-results and matches with super overs.", season,
            gold_note="A match is counted once per raw match JSON record; outcomes do not affect the count, and super-over innings are not separate matches.")

    # Skip any named player query whose player did not appear or bowl in that season.
    valid_rows = []
    skipped = []
    for row in rows:
        season = row["cricsheet_season"]
        if not season:
            valid_rows.append(row)
            continue
        names = row.get("player_source_names", [])
        kind = row["question_type"]
        if kind in {"player_season_runs", "player_runs_comparison", "team_season_top_scorer"}:
            appeared = all(data["batter_appearances"][(season, name)] > 0 for name in names)
        elif kind in {"player_season_wickets", "team_season_top_bowler"}:
            appeared = all(data["bowler_balls"][(season, name)] > 0 for name in names)
        else:
            appeared = True
        if appeared:
            valid_rows.append(row)
        else:
            skipped.append(f"{row['id']} ({', '.join(names)}; {season})")
    return valid_rows, data, fan_years, skipped


def audit_v2_player_appearances(matches, data, fan_years):
    old_rows = load_jsonl(ROOT / "evals" / "archive" / "v2" / "set_b_stats_v2.jsonl")
    findings = []
    source_seasons = {fan_years[season]: season for season in fan_years}
    for row in old_rows:
        kind = row["question_type"]
        if kind not in {"player_season_runs", "bowler_season_wickets", "player_runs_comparison"}:
            continue
        question = row["question_cricsheet_name"]
        season_match = re.findall(r"(?:IPL |season )(\d{4}(?:/\d{2})?)", question)
        if not season_match:
            continue
        season_label = season_match[-1]
        season = season_label if season_label in data["seasons"] else source_seasons.get(season_label)
        if not season:
            continue
        if kind == "player_season_runs":
            match = re.search(r"(?:runs did |was )(.+?)(?: score|\'s run tally)", question)
            names = [match.group(1)] if match else []
            active = [data["batter_appearances"][(season, name)] > 0 for name in names]
        elif kind == "bowler_season_wickets":
            match = re.search(r"(?:wickets did |was )(.+?)(?: take|\'s wicket tally)", question)
            names = [match.group(1)] if match else []
            active = [data["bowler_balls"][(season, name)] > 0 for name in names]
        else:
            pair = re.search(r"scored more(?: runs)?,\s*(.+?)\s+or\s+(.+?)(?:\?|$)", question)
            names = [pair.group(1).strip(), pair.group(2).strip()] if pair else []
            active = [data["batter_appearances"][(season, name)] > 0 for name in names]
        if not all(active):
            findings.append(f"{row['id']}: {', '.join(name for name, is_active in zip(names, active) if not is_active)} had no qualifying appearance in {season}.")
    return findings


def raw_loop_checks(matches, rows, data, fan_years):
    """Recalculate twelve representative answers with delivery-level loops."""
    by_type = defaultdict(list)
    for row in rows:
        by_type[row["question_type"]].append(row)
    run_row = by_type["player_season_runs"][0]
    run_player = run_row["question_cricsheet_name"].split(" did ", 1)[1].split(" score", 1)[0]
    run_season = run_row["cricsheet_season"]
    wicket_row = by_type["player_season_wickets"][0]
    wicket_player = wicket_row["question_cricsheet_name"].split(" did ", 1)[1].split(" take", 1)[0]
    wicket_season = wicket_row["cricsheet_season"]
    six_row = by_type["season_sixes"][0]
    six_season = six_row["cricsheet_season"]
    comparisons = []
    legal = {"caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"}
    for row in rows:
        if row["question_type"] == "player_runs_comparison":
            piece = row["question_cricsheet_name"].split(" scored more, ", 1)[1].rstrip("?")
            comparisons = [n.strip() for n in piece.split(" or ")]
            comparison_season = row["cricsheet_season"]
            break
    direct_run = direct_wickets = direct_season_sixes = 0
    direct_all_runs = Counter(); direct_all_wickets = Counter(); direct_all_sixes = Counter()
    direct_high = None
    direct_team_wins = 0; direct_team_high = 0; direct_team_bat = Counter()
    team_wins_row = by_type["team_season_wins"][0]
    team_name = next(name for name in ["Mumbai Indians", "Kolkata Knight Riders"] if name in team_wins_row["question_fan_name"])
    win_season = team_wins_row["cricsheet_season"]
    team_high_row = by_type["team_highest_total"][0]
    high_team = team_high_row["question_fan_name"].split("'s", 1)[0].replace("What is ", "")
    batter_team_row = by_type["team_season_top_scorer"][0]
    batter_team = next(team for team in ["Sunrisers Hyderabad", "Mumbai Indians", "Gujarat Titans"] if team in batter_team_row["question_fan_name"])
    batter_team_season = batter_team_row["cricsheet_season"]
    venue_count_row = by_type["venue_match_count"][-1]
    chinnaswamy_strings = GROUND_ALIASES["M Chinnaswamy Stadium"]
    venue_high_row = by_type["venue_highest_total"][0]
    venue_high = None
    total_sixes_player = Counter()
    alltime_runs_row = by_type["all_time_runs_leader"][0]
    alltime_run_player = alltime_runs_row["leader_cricsheet_name"]
    alltime_wicket_row = by_type["all_time_wickets_leader"][0]
    alltime_wicket_player = alltime_wicket_row["leader_cricsheet_name"]
    alltime_six_row = by_type["all_time_sixes_leader"][0]
    alltime_six_player = alltime_six_row["leader_cricsheet_name"]
    alltime_total = None
    for match in matches:
        info = match["info"]; season = str(info["season"])
        if season == win_season and info.get("outcome", {}).get("winner") == team_name:
            direct_team_wins += 1
        if info.get("venue") in chinnaswamy_strings:
            pass  # Counted once below, independent of innings.
        for innings in match["innings"]:
            if innings.get("super_over"):
                continue
            inning_total = 0
            for over in innings["overs"]:
                for delivery in over["deliveries"]:
                    inning_total += delivery["runs"]["total"]
                    batter = delivery["batter"]
                    bowler = delivery["bowler"]
                    bat_runs = delivery["runs"]["batter"]
                    if batter == run_player and season == run_season:
                        direct_run += bat_runs
                    if batter == alltime_run_player:
                        direct_all_runs[batter] += bat_runs
                    if bat_runs == 6 and "non_boundary" not in delivery["runs"]:
                        total_sixes_player[batter] += 1
                        if season == six_season:
                            direct_season_sixes += 1
                    for wicket in delivery.get("wickets", []):
                        if wicket["kind"] in legal:
                            direct_all_wickets[bowler] += 1
                            if bowler == wicket_player and season == wicket_season:
                                direct_wickets += 1
                            if bowler == alltime_wicket_player:
                                pass
                    if season == batter_team_season and innings["team"] == batter_team:
                        direct_team_bat[batter] += bat_runs
                    if high_team == innings["team"]:
                        direct_team_high = max(direct_team_high, inning_total)
            if alltime_total is None or inning_total > alltime_total[0]:
                alltime_total = (inning_total, innings["team"], season)
            if canonical_ground(info.get("venue", "Unknown")) == "M Chinnaswamy Stadium":
                if venue_high is None or inning_total > venue_high[0]:
                    venue_high = (inning_total, innings["team"], season)
    # Compare a pair directly in raw deliveries.
    pair_totals = Counter()
    for match in matches:
        if str(match["info"]["season"]) != comparison_season:
            continue
        for innings in match["innings"]:
            if innings.get("super_over"):
                continue
            for over in innings["overs"]:
                for delivery in over["deliveries"]:
                    if delivery["batter"] in comparisons:
                        pair_totals[delivery["batter"]] += delivery["runs"]["batter"]
    # Raw-loop venue match count; count each match once regardless of innings.
    venue_match_count = sum(1 for match in matches if match["info"].get("venue") in chinnaswamy_strings)
    # The stadium maximum recomputed above is a separate direct delivery-level total.
    direct_checks = [
        ("player season runs", run_row["gold_answer"], str(direct_run)),
        ("player season wickets", wicket_row["gold_answer"], str(direct_wickets)),
        ("season sixes", six_row["gold_answer"], str(direct_season_sixes)),
        ("all-time player runs", f"{FAN_NAMES.get(alltime_run_player, alltime_run_player)}: {direct_all_runs[alltime_run_player]}", alltime_runs_row["gold_answer"]),
        ("all-time player wickets", alltime_wicket_row["gold_answer"], f"{FAN_NAMES.get(alltime_wicket_player, alltime_wicket_player)}: {direct_all_wickets[alltime_wicket_player]}"),
        ("all-time player sixes", alltime_six_row["gold_answer"], f"{FAN_NAMES.get(alltime_six_player, alltime_six_player)}: {total_sixes_player[alltime_six_player]}"),
        ("all-time highest innings", by_type["all_time_highest_total"][0]["gold_answer"], f"{alltime_total[1]}: {alltime_total[0]} (IPL {fan_years[alltime_total[2]]})"),
        ("team season wins", team_wins_row["gold_answer"], str(direct_team_wins)),
        ("team highest innings", team_high_row["gold_answer"], str(direct_team_high)),
        ("team season top scorer", batter_team_row["gold_answer"], f"{', '.join(FAN_NAMES.get(n, n) for n in top_answer(direct_team_bat)[0])}: {top_answer(direct_team_bat)[1]}"),
        ("venue match count, Chinnaswamy", venue_count_row["gold_answer"], str(venue_match_count)),
        ("venue highest innings, Chinnaswamy", venue_high_row["gold_answer"], f"{venue_high[1]}: {venue_high[0]} (IPL {fan_years[venue_high[2]]})"),
    ]
    return [{"check": label, "gold_answer": str(expected), "direct_loop_answer": str(actual),
             "match": str(expected) == str(actual)} for label, expected, actual in direct_checks]


def hard_question_templates():
    return {
        "toss": ["Who won the toss and chose what in the {a} vs {b} IPL {s} meeting featuring {hint}?", "What was the toss call for {a} and {b} in IPL {s}, in the match featuring {hint}?", "In the {a}–{b} IPL {s} game featuring {hint}, who won the toss and what did they pick?"],
        "player_of_match": ["Who took player of the match in the {a} vs {b} IPL {s} match featuring {hint}?", "For {a} and {b} in IPL {s}, who got the award in the game featuring {hint}?", "Who was player of the match in the {a}–{b} game featuring {hint} during IPL {s}?"],
        "powerplay": ["What did {team} score in the powerplay in the {a} vs {b} IPL {s} match featuring {hint}?", "How did {team}'s first six overs go in the {a}–{b} game featuring {hint} in {s}?", "In the {a} and {b} IPL {s} match featuring {hint}, what was {team}'s powerplay score?"] ,
        "boundaries": ["How many fours and sixes did {team} hit in the {a} vs {b} IPL {s} match featuring {hint}?", "What was {team}'s boundary count in the {a}–{b} game featuring {hint} during {s}?", "In the IPL {s} match between {a} and {b} featuring {hint}, how many fours and sixes did {team} hit?"],
        "dot_balls": ["How many dot balls were bowled in {team}'s innings against {opp} in the {a} vs {b} IPL {s} match featuring {hint}?", "In the {a}–{b} game featuring {hint}, what was the dot-ball count in {team}'s innings against {opp}?", "How many scoreless balls were bowled in {team}'s innings against {opp} when {a} played {b} in {s}, in the match featuring {hint}?"],
        "extras": ["How many extras did {team} receive in their innings against {opp} in the {a} vs {b} IPL {s} match featuring {hint}?", "What was the extras breakdown in {team}'s innings against {opp} in the {a}–{b} game featuring {hint}?", "In the IPL {s} meeting featuring {hint}, how many extras did {team} get against {opp}?"],
        "top_bowler": ["Who took the most wickets in {team}'s innings against {opp} in the {a} vs {b} IPL {s} match featuring {hint}?", "Who had the best wicket haul in {team}'s innings against {opp} in the {a}–{b} game featuring {hint}?", "In the {a} and {b} match featuring {hint}, who led the wicket-takers in {team}'s innings against {opp}?"],
        "top_scorer": ["Who top-scored for {team} in the {a} vs {b} IPL {s} game featuring {hint}?", "In the {a}–{b} match featuring {hint}, who made the biggest score for {team}?", "Who led the batting for {team} when {a} played {b} in IPL {s}, in the game featuring {hint}?"],
        "result": ["Who won the {a} vs {b} IPL {s} match featuring {hint}, and by what margin?", "What was the result of the {a}–{b} game featuring {hint} in IPL {s}?", "How did the {a} and {b} match featuring {hint} finish in {s}?"],
        "innings_score": ["What total did {team} make against {opp} in the {a} vs {b} IPL {s} match featuring {hint}?", "What was {team}'s innings score against {opp} in the {a}–{b} game featuring {hint}?", "In IPL {s}, how many did {team} score against {opp} in the {a} and {b} match featuring {hint}?"],
    }


def chunk_gold(chunk, field):
    text = chunk["text"]
    patterns = {
        "toss": r" won the toss and chose to ", "player_of_match": r" was the player of the match\.",
        "officials": r"The umpires were ", "powerplay": r" scored \d+ for \d+ in the powerplay",
        "boundaries": r" hit \d+ fours? and \d+ sixes?\.", "dot_balls": r"dot balls were bowled against",
        "extras": r" received \d+ extras? \(", "top_bowler": r"(?:was the top wicket-taker|were the joint top wicket-takers) against",
        "top_scorer": r"(?:top-scored with|were the joint top scorers with)",
        "result": r"(?: won by |The match was tied|The match ended)",
        "innings_score": r"(?: scored \d+ for \d+\.| were all out for \d+\.)",
    }
    return sentences(text, patterns[field])


def roster_names(match):
    return {name for names in match["info"].get("players", {}).values() for name in names}


def make_hard(matches, chunks):
    fields = ["toss", "player_of_match", "powerplay", "boundaries", "dot_balls",
              "extras", "top_bowler", "top_scorer", "result", "innings_score"]
    rng = random.Random(42)
    shuffled = list(matches)
    rng.shuffle(shuffled)
    chunk_map = defaultdict(list)
    for c in chunks:
        chunk_map[c["match_id"]].append(c)
    prompts = hard_question_templates()
    output = []
    used = set()
    rejected = 0
    sequence = 41
    for field in fields:
        made = 0
        for match in shuffled:
            mid = Path(match["_file"]).stem
            if mid in used or mid not in chunk_map:
                continue
            info = match["info"]
            main, _ = split_innings(match["innings"])
            if not main:
                continue
            innings_chunks = [c for c in chunk_map[mid] if c["kind"].startswith("innings_")]
            summary = next((c for c in chunk_map[mid] if c["kind"] == "summary"), None)
            needs_summary = field in {"toss", "player_of_match", "result"}
            chunk = summary if needs_summary else (innings_chunks[0] if innings_chunks else summary)
            if not chunk:
                continue
            answer = chunk_gold(chunk, field)
            if not answer:
                continue
            teams = info["teams"]
            season = str(info["season"])
            pool = [m for m in matches if str(m["info"]["season"]) == season and set(m["info"]["teams"]) == set(teams)]
            present = roster_names(match)
            answer_names = []
            if field == "player_of_match":
                answer_names = list(info.get("player_of_match", []))
            elif field == "top_scorer":
                prefix = re.search(r"(.+?) (?:top-scored with|were the joint top scorers with)", answer)
                if prefix:
                    answer_names = re.split(r", | and ", prefix.group(1))
            elif field == "top_bowler":
                prefix = re.search(r"(.+?) (?:was the top wicket-taker|were the joint top wicket-takers) against", answer)
                if prefix:
                    answer_names = re.split(r", | and ", prefix.group(1))
            available_hints = [p for p in sorted(present) if p not in answer_names]
            pom_hint = next((p for p in (info.get("player_of_match", []) or []) if p in available_hints), None)
            # Try one natural clue per candidate; ambiguous candidates are rejected and skipped.
            hint = pom_hint or (available_hints[0] if available_hints else None)
            if hint is None:
                rejected += 1
                continue
            fitting = [other for other in pool if hint in roster_names(other)]
            if len(fitting) != 1 or Path(fitting[0]["_file"]).stem != mid:
                rejected += 1
                continue
            if field in {"toss", "player_of_match", "result"}:
                team = main[0]["team"]
            else:
                team_match = re.match(r"([\w .&'-]+?) (?:scored \d+ for|were all out for|hit \d+ fours|received \d+ extras|\d+ dot balls)", answer)
                team = team_match.group(1).strip() if team_match else main[0]["team"]
                if field in {"dot_balls", "top_bowler"}:
                    against = re.search(r"against ([\w .&'-]+?)(?: with| in total|\.)", answer)
                    if against:
                        team = against.group(1).strip()
            opponent = next((t for t in teams if t != team), next((i["team"] for i in main if i["team"] != team), teams[0]))
            template = prompts[field][made % len(prompts[field])]
            question = template.format(a=teams[0], b=teams[1], s=season, hint=hint, team=team, opp=opponent)
            all_gold_chunks = [c["chunk_id"] for c in chunk_map[mid] if answer in c["text"]]
            if not all_gold_chunks:
                continue
            output.append({"id": f"A{sequence:03d}", "question": question, "gold_answer": answer,
                           "gold_chunk_ids": all_gold_chunks, "match_id": mid,
                           "field_type": field, "difficulty": "hard"})
            sequence += 1
            used.add(mid)
            made += 1
            if made == 3:
                break
        if made < 3:
            raise ValueError(f"Could not make 3 unique-match hard questions for {field}; got {made}")
    # Verify hard questions use only teams, season, and one roster-player hint.
    for row in output:
        source = next(m for m in matches if Path(m["_file"]).stem == row["match_id"])
        info = source["info"]
        present = roster_names(source)
        hints = [p for p in present if p in row["question"]]
        if len(hints) != 1:
            raise ValueError(f"Hard question needs exactly one player-name hint: {row['id']}")
        hint = hints[0]
        if row["field_type"] in {"player_of_match", "top_scorer", "top_bowler"} and hint in row["gold_answer"]:
            raise ValueError(f"Hard question leaks its answer through the hint: {row['id']}")
        fit = [m for m in matches if str(m["info"]["season"]) == str(info["season"])
               and set(m["info"]["teams"]) == set(info["teams"]) and hint in roster_names(m)]
        if len(fit) != 1 or Path(fit[0]["_file"]).stem != row["match_id"]:
            raise ValueError(f"Hard question is ambiguous: {row['question']}")
        for m in matches:
            if m["info"].get("venue") and m["info"]["venue"] in row["question"]:
                raise ValueError(f"Hard question unexpectedly names a venue: {row['id']}")
        if re.search(r"\b\d{1,2} [A-Z][a-z]+ 20\d{2}\b", row["question"]):
            raise ValueError(f"Hard question unexpectedly names an exact date: {row['id']}")
    return output, rejected


def make_ground_groups(matches):
    counts = Counter(m["info"].get("venue", "Unknown") for m in matches)
    used = set()
    groups = []
    reasons = {
        "M Chinnaswamy Stadium": "Bangalore and Bengaluru are alternate spellings for the city in the same stadium name.",
        "Arun Jaitley Stadium (formerly Feroz Shah Kotla)": "Arun Jaitley Stadium is the renamed Feroz Shah Kotla ground in Delhi.",
        "Punjab Cricket Association Stadium (Mohali)": "Both labels identify the Punjab Cricket Association ground in Mohali; IS Bindra is the later naming form.",
        "Narendra Modi Stadium (formerly Sardar Patel Stadium)": "Both names identify the Motera stadium in Ahmedabad; Narendra Modi Stadium is the renamed ground.",
    }
    for ground, spellings in GROUND_ALIASES.items():
        actual = sorted(v for v in spellings if v in counts)
        if actual:
            groups.append((ground, [(v, counts[v]) for v in actual], reasons[ground]))
            used.update(actual)
    for venue, count in sorted(counts.items()):
        if venue not in used:
            groups.append((venue, [(venue, count)], "Only this exact venue string occurs in the raw files; it is kept as its own ground group."))
    return counts, groups


def venue_recomputations(matches):
    counts, _ = make_ground_groups(matches)
    _counts, groups = make_ground_groups(matches)
    alias_to_group = {spelling: ground for ground, spellings, _ in groups for spelling, _n in spellings}
    raw_v2 = {"B029": 132, "B030": "Sunrisers Hyderabad: 287 (2024)", "B040": 62}
    result = []
    for qid, venue, what in [("B029", "Wankhede Stadium, Mumbai", "count"),
                             ("B030", "M Chinnaswamy Stadium, Bengaluru", "highest"),
                             ("B040", "M Chinnaswamy Stadium, Bengaluru", "count")]:
        group = alias_to_group.get(venue, venue)
        names = next(spellings for ground, spellings, _ in groups if ground == group)
        spelling_set = {name for name, _ in names}
        if what == "count":
            answer = sum(value for name, value in names)
        else:
            best = None
            for match in matches:
                if match["info"].get("venue") not in spelling_set:
                    continue
                main, _ = split_innings(match["innings"])
                for inn in main:
                    from src.data.facts_innings import total_runs
                    value = total_runs(inn)
                    if best is None or value > best[0]: best = (value, inn["team"], match["info"]["season"])
            answer = f"{best[1]}: {best[0]} ({best[2]})"
        result.append((qid, venue, raw_v2[qid], answer, ", ".join(f"{n} ({c})" for n, c in names)))
    return result


def season_audit(matches):
    by = defaultdict(list)
    for match in matches:
        by[str(match["info"]["season"])].append(match["info"])
    rows = []
    for season in sorted(by, key=lambda x: int(x[:4])):
        infos = by[season]
        nums = [i.get("event", {}).get("match_number") for i in infos]
        nums = [int(n) for n in nums if isinstance(n, int) or (isinstance(n, str) and n.isdigit())]
        gaps = sorted(set(range(min(nums), max(nums) + 1)) - set(nums)) if nums else []
        dates = sorted(i["dates"][0] for i in infos)
        rows.append((season, len(infos), min(nums) if nums else None, max(nums) if nums else None,
                     ", ".join(map(str, gaps)) if gaps else "none", dates[0], dates[-1]))
    return rows


def main():
    EVALS.mkdir(exist_ok=True)
    matches = load_matches(); chunks = load_jsonl(CHUNKS)
    easy = fix_easy_questions(load_jsonl(ROOT / "evals" / "archive" / "v2" / "set_a_lookup_v2.jsonl"), chunks, matches)
    hard, rejected = make_hard(matches, chunks)
    set_a = easy + hard
    write_jsonl(EVALS / "set_a_lookup_v3.jsonl", set_a)
    set_b, data, fan_years, skipped_player_rows = make_stats_v3(matches)
    if len(set_b) != 40:
        raise ValueError(f"Set B has {len(set_b)} questions, expected 40")
    old_zero_player_rows = audit_v2_player_appearances(matches, data, fan_years)
    underlying = Counter(row["underlying_computation"] for row in set_b)
    if max(underlying.values()) > 5:
        raise ValueError("More than five questions share an underlying computation")
    seasons_used = {row["cricsheet_season"] for row in set_b if row["cricsheet_season"]}
    if len(seasons_used) < 10:
        raise ValueError(f"Only {len(seasons_used)} distinct seasons used")
    recent_count = sum(1 for row in set_b if row["cricsheet_season"] and int(fan_years[row["cricsheet_season"]]) >= 2016)
    if recent_count < 12:
        raise ValueError(f"Only {recent_count} questions use IPL 2016 or later seasons")
    for row in set_b:
        if any(word in row["question_fan_name"].lower() for word in ["match files", "raw folder", "in these files"]):
            raise ValueError(f"Unnatural file-count wording in {row['id']}")
    crosschecks = raw_loop_checks(matches, set_b, data, fan_years)
    if len(crosschecks) != 12 or any(not row["match"] for row in crosschecks):
        raise ValueError("A raw JSON cross-check failed")
    write_jsonl(EVALS / "set_b_stats_v3.jsonl", set_b)
    venue_counts, groups = make_ground_groups(matches)
    venue_rows = venue_recomputations(matches)
    seasons = season_audit(matches)
    venue_text = "\n".join(f"- **{ground}**: " + "; ".join(f"{name}: {count}" for name, count in spellings) + f". {why}" for ground, spellings, why in groups)
    season_text = "\n".join(f"| {season} | {count} | {low if low is not None else 'none'} | {high if high is not None else 'none'} | {gaps} | {first} | {last} |" for season, count, low, high, gaps, first, last in seasons)
    venue_fix_text = "\n".join(f"- {qid} {venue}: v2 `{old}`; v3 all-spellings `{new}` (spellings: {spellings})." for qid, venue, old, new, spellings in venue_rows)
    fields = Counter(r["field_type"] for r in hard)
    hard_fields = "\n".join(f"- {name}: {count}" for name, count in sorted(fields.items()))
    v3_venue_lines = "\n".join(f"- {row['id']} [{row['question_type']}] {row['question_fan_name']} — {row['gold_answer']}" for row in set_b if row["question_type"].startswith("venue_"))
    venue_fix_text += "\nV3 venue questions:\n" + v3_venue_lines
    season_mapping = "\n".join(f"| {season} | IPL {fan_years[season]} |" for season in sorted(fan_years, key=lambda s: min(m["info"]["dates"][0] for m in matches if str(m["info"]["season"]) == s)))
    underlying_text = "\n".join(f"- `{name}`: {count}" for name, count in sorted(underlying.items()))
    crosscheck_text = "\n".join(f"- {'PASS' if row['match'] else 'MISMATCH'}: {row['check']} — gold {row['gold_answer']}; raw loop {row['direct_loop_answer']}." for row in crosschecks)
    low_names = sorted({name for row in set_b if row.get("name_confidence") == "low" for name in row.get("player_source_names", []) if name not in FAN_NAMES})
    player_rows = [row for row in set_b if row.get("player_source_names")]
    high_player_rows = sum(1 for row in player_rows if row["name_confidence"] == "high")
    all_question_lines = "\n".join([
        "### Set A (easy and hard)",
        *[f"- {row['id']} [{row['difficulty']}; {row['field_type']}] {row['question']} — {row['gold_answer']} (chunks: {', '.join(row['gold_chunk_ids'])})" for row in set_a],
        "### Set B",
        *[f"- {row['id']} [{row['question_type']}] {row['question_fan_name']} — {row['gold_answer']}" for row in set_b],
    ])
    old_zero_text = "\n".join(f"- {item}" for item in old_zero_player_rows) or "- None found."
    report = f"""# Cricket RAG evaluation v3 report

## Set A counts and hard-field coverage
- Easy v2 questions, with scope and wording fixes: {len(easy)}.
- New hard questions: {len(hard)}.
- Set B v3 statistics questions: {len(set_b)}.
- Difficulty counts: easy {sum(r['difficulty'] == 'easy' for r in set_a)}, hard {sum(r['difficulty'] == 'hard' for r in set_a)}.
- Hard candidates rejected because no single player-name hint uniquely identified a match: {rejected}.
- Hard questions per field (maximum permitted: four):
{hard_fields}

## Set A fixes
- Rewritten to name the specific innings: A021, A022, A023, A024, A031.
- Wording cleaned: A004, A018, A027, plus stray “. on” punctuation wherever found.
- A021–A024 now name the batting side whose innings the dot-ball sentence describes. A031 now names Mumbai Indians' batting innings, where the wickets against them were counted.
- A004/A018 lost the stray period before “on”; A027 removes the self-correction “I mean receive.” The script rejects doubled question marks, stray “. on”, and notes-to-self phrasing.
- Every hard question was checked against raw match files for exactly one match using teams, season, and its single player-name hint. Every gold answer was checked against all chunk texts for that match.

## Venue strings and ground groups
Every distinct `info.venue` string is listed below with its raw file count. Multi-spelling groups are grouped by the same physical ground; counts are summed only for the v3 venue recalculations.
Distinct venue strings: {len(venue_counts)}.
{venue_text}

## Venue question recalculations
{venue_fix_text}

## Season completeness
Match-number gaps are missing integers between the smallest and largest `info.event.match_number` values present in that season. They do not establish whether a match file is missing. The table reports only what is in the local files.
| Season | Files | Lowest match number | Highest match number | Gaps | Earliest date | Latest date |
|---|---:|---:|---:|---|---|---|
{season_text}

## Cricsheet to fan season labels
The fan year is derived from the first calendar year in the earliest match date for that Cricsheet season.
| Cricsheet label | Fan wording |
|---|---|
{season_mapping}

## Set B v3 counts and computations
- Questions: {len(set_b)}.
- Questions tied to seasons with fan-year 2016 or later: {recent_count}.
- Distinct Cricsheet seasons used: {len(seasons_used)} ({', '.join(sorted(seasons_used, key=lambda s: min(m['info']['dates'][0] for m in matches if str(m['info']['season']) == s))) }).
- Computation counts (underlying calculations, not prompt wording):
{underlying_text}
- Player questions with named player data: {len(player_rows)}; high-confidence fan names: {high_player_rows}. Low-confidence source names: {', '.join(low_names) if low_names else 'none'}.
- Named-player questions rejected by the v3 appearance check: {', '.join(skipped_player_rows) if skipped_player_rows else 'none; all 40 included questions passed'}.
- V2 player questions that failed the new appearance check:
{old_zero_text}

## Twelve independent raw JSON cross-checks
{crosscheck_text}

## Scope check and limitations
- Easy questions retain the venue wording from their v2 question/chunk, while fixing only specified scope and wording issues.
- Hard questions use no venue or exact date.
- A match-number gap is a gap in the values observed in the current files; this data alone does not explain why a value is absent or prove source-file completeness.
- Venue groupings use ground names/cities and known renaming context. Unlisted venue spellings remain separate because this audit has no evidence that they refer to the same ground.

## All questions and gold answers
{all_question_lines}

## Uncertainties and skips
- V2 B035 (KL Rahul in IPL 2012) was excluded because he has no batting appearance in that Cricsheet season. Code skips any season player query or comparison whose named batter has no batting delivery or whose named bowler bowled no delivery.
- The local match files do not tell us why match numbers are missing or whether the source corpus is complete.
- Low-confidence player names are listed above for manual review; the Cricsheet spelling remains available in `player_source_names` and `question_cricsheet_name`.
"""
    (ROOT / "docs" / "generation_notes_v3.md").write_text(report, encoding="utf-8")
    write_jsonl(EVALS / "set_a_lookup_v3.jsonl", set_a)
    print(report)


if __name__ == "__main__":
    main()
