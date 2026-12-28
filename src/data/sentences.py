import json
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.config import ROOT
from src.data.facts_innings import (wickets_lost, split_innings, top_scorers, top_bowlers, total_runs,
                           top_dot_bowlers, powerplay_score, reached_over_six, boundary_counts, 
                           extras_breakdown, total_dot_balls)

def plural(n, word):
    if n == 1:
        return f"{n} {word}"
    return f"{n} {word}s"


def result_sentence(info):
    outcome = info['outcome']
    if 'winner' in outcome:
        by = outcome['by']
        if 'runs' in by:
            margin = plural(by['runs'], "run")
        else:
            margin = plural(by['wickets'], "wicket")
        if 'method' in outcome:
            margin = margin + f" ({outcome['method']} method)"
        return f"{outcome['winner']} won by {margin}."
    if 'eliminator' in outcome:
        return f"The match was tied. {outcome['eliminator']} won the super over."
    return f"The match ended with {outcome['result']}."


def toss_sentence(info):
    toss = info['toss']
    if toss['decision'] == 'field':
        choice = 'bowl'
    else:
        choice = 'bat'
    return f"{toss['winner']} won the toss and chose to {choice} first."


def player_of_match_sentence(info):
    if 'player_of_match' in info:
        return f"{info['player_of_match'][0]} was the player of the match."
    return None


def officials_sentence(info):
    officials = info['officials']
    umpires = officials['umpires']
    referee = officials['match_referees'][0]
    return f"The umpires were {umpires[0]} and {umpires[1]}, and the match referee was {referee}."

def top_dot_sentence(innings):
    names, dots = top_dot_bowlers(innings)
    team = innings['team']
    if len(names) == 1:
        return f"{names[0]} bowled the most dot balls against {team} with {plural(dots, 'dot ball')}."
    return f"{join_names(names)} bowled the most dot balls against {team} with {plural(dots, 'dot ball')} each."

def innings_score_sentence(innings):
    team = innings['team']
    runs = total_runs(innings)
    wickets = wickets_lost(innings)
    if wickets == 10:
        return f"{team} were all out for {runs}."
    return f"{team} scored {runs} for {wickets}."

def join_names(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def top_scorer_sentence(innings):
    names, runs = top_scorers(innings)
    if len(names) == 1:
        return f"{names[0]} top-scored with {plural(runs, 'run')}."
    return f"{join_names(names)} were the joint top scorers with {plural(runs, 'run')} each."


def top_bowler_sentence(innings):
    names, wickets = top_bowlers(innings)
    if len(names) == 0:
        return None
    team = innings['team']
    if len(names) == 1:
        return f"{names[0]} was the top wicket-taker against {team} with {plural(wickets, 'wicket')}."
    return f"{join_names(names)} were the joint top wicket-takers against {team} with {plural(wickets, 'wicket')} each."

def powerplay_sentence(innings):
    if not reached_over_six(innings):
        return None
    runs, wickets = powerplay_score(innings)
    team = innings['team']
    return f"{team} scored {runs} for {wickets} in the powerplay (the first 6 overs)."

def boundaries_sentence(innings):
    fours, sixes = boundary_counts(innings)
    team = innings['team']
    four_text = plural(fours, 'four')
    if sixes == 1:
        six_text = "1 six"
    else:
        six_text = f"{sixes} sixes"
    return f"{team} hit {four_text} and {six_text}."

def extras_sentence(innings):
    kinds = extras_breakdown(innings)
    total = sum(kinds.values())
    team = innings['team']
    detail = f"wides {kinds['wides']}, no-balls {kinds['noballs']}, byes {kinds['byes']}, leg-byes {kinds['legbyes']}"
    if kinds['penalty'] > 0:
        detail += f", penalty {kinds['penalty']}"
    return f"{team} received {plural(total, 'extra')} ({detail})."


def total_dots_sentence(innings):
    total = total_dot_balls(innings)
    team = innings['team']
    return f"{plural(total, 'dot ball')} were bowled against {team} in total."

def match_intro_sentence(info):
    played_on = date.fromisoformat(info['dates'][0])
    readable = f"{played_on.day} {played_on.strftime('%B %Y')}"
    teams = info['teams']
    text = f"This was an Indian Premier League match of the {info['season']} season between {teams[0]} and {teams[1]}, played on {readable} at {info['venue']}."
    if info['overs'] != 20:
        text += f" The match was limited to {info['overs']} overs per side."
    return text

def match_header(info):
    teams = info['teams']
    played_on = date.fromisoformat(info['dates'][0])
    readable = f"{played_on.day} {played_on.strftime('%B %Y')}"
    return f"{teams[0]} vs {teams[1]}, {readable}, IPL {info['season']}."

def innings_paragraph(innings):
    parts = [innings_score_sentence(innings)]
    powerplay_line = powerplay_sentence(innings)
    if powerplay_line:
        parts.append(powerplay_line)
    parts.append(boundaries_sentence(innings))
    parts.append(extras_sentence(innings))
    parts.append(top_scorer_sentence(innings))
    bowler_line = top_bowler_sentence(innings)
    if bowler_line:
        parts.append(bowler_line)
    parts.append(top_dot_sentence(innings))
    parts.append(total_dots_sentence(innings))
    return " ".join(parts)

def match_text(data):
    info = data["info"]
    lines = [match_intro_sentence(info), toss_sentence(info)]
    main, supers = split_innings(data["innings"])
    for innings in main:
        lines.append(innings_paragraph(innings))
    lines.append(result_sentence(info))
    pom = player_of_match_sentence(info)
    if pom:
        lines.append(pom)
    lines.append(officials_sentence(info))
    return "\n".join(lines)

def match_chunks(data):
    info = data["info"]
    header = match_header(info)
    main, supers = split_innings(data["innings"])

    summary = [match_intro_sentence(info), toss_sentence(info)]
    for innings in main:
        summary.append(innings_score_sentence(innings))
    summary.append(result_sentence(info))
    pom = player_of_match_sentence(info)
    if pom:
        summary.append(pom)
    summary.append(officials_sentence(info))

    chunks = [("summary", " ".join(summary))]
    for number, innings in enumerate(main, start=1):
        chunks.append((f"innings_{number}", header + " " + innings_paragraph(innings)))
    return chunks


if __name__ == "__main__":
    for name in ["335982", "1082625", "1082648", "1178424"]:
        with open(ROOT / "data" / "raw" / f"{name}.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        print(result_sentence(data["info"]))
        print(toss_sentence(data["info"]))

        pom = player_of_match_sentence(data["info"])
        if pom:
            print(pom)

        print(officials_sentence(data["info"]))

        main, supers = split_innings(data["innings"])
        for innings in main:
            print(innings_paragraph(innings))