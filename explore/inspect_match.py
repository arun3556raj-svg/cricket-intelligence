import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

info = data["info"]
print(f"{info['dates'][0]}: {info['teams'][0]} vs {info['teams'][1]} at {info['venue']}")

toss_winner = info["toss"]["winner"]
toss_decision = info["toss"]["decision"]
print(f"{toss_winner} won the toss and chose to {toss_decision}.")

outcome = info["outcome"]
print(f"{outcome['winner']} won by {outcome['by']['runs']} runs.")

#total runs per innings
print()
for innings in data["innings"]:
    total = 0
    for over in innings["overs"]:
        for ball in over["deliveries"]:
            total = total + ball["runs"]["total"]
    print(innings["team"], total)

#total wickets lost per innings
print()
for innings in data["innings"]:
    wickets = 0
    for over in innings["overs"]:
        for ball in over["deliveries"]:
            if "wickets" in ball:
                wickets = wickets + len(ball["wickets"])
    print(innings["team"], wickets)