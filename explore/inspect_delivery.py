import json

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

innings = data["innings"][0]
over = innings["overs"][0]
print(over.keys())
print(over["deliveries"][0])
print(over["deliveries"][1])