import json

with open("data/raw/335982.json", "r", encoding='utf-8') as f:
    data = json.load(f)

info = data["info"]

print(type(info["player_of_match"]), info["player_of_match"])
print(type(info["officials"]), info["officials"])