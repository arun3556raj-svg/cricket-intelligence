import json
from src.facts_innings import total_runs, wickets_lost, split_innings

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
for innings in main:
    print(innings["team"], total_runs(innings), wickets_lost(innings))