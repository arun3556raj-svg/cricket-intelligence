import json
from pathlib import Path

shapes = set()
decisions = set()

for path in Path("data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    toss = data["info"].get("toss")
    if toss is None:
        shapes.add("no toss key")
    else:
        shapes.add(tuple(sorted(toss.keys())))
        decisions.add(toss.get("decision"))

print(shapes)
print(decisions)