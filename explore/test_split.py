from src.facts_innings import split_innings
import json

with open("data/raw/1082625.json", "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
print(len(main), len(supers))