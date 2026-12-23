import json
from src.facts_innings import batter_runs, split_innings, top_scorers

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
print(top_scorers(main[0]))