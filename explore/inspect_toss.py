import json

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

info = data["info"]
print(info.keys())
print(info["toss"])