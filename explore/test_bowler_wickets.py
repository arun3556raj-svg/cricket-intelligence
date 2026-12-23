import json
from src.facts_innings import top_scorers, top_bowlers, split_innings
with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
for innings in main:
    print(top_scorers(innings), top_bowlers(innings))