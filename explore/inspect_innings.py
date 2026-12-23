import json

with open("data/raw/1082625.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for innings in data["innings"]:
    print(innings["team"], list(innings.keys()))