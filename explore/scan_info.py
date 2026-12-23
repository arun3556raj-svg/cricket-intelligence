import json
from pathlib import Path
from collections import Counter

keys = Counter()

for path in Path("data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for key in data["info"]:
        keys[key] += 1

print(keys)

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    info = json.load(f)["info"]

for key in info:
    if key not in ("players", "registry"):
        print(key, "=", info[key])