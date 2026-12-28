import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

shapes = set()
decisions = set()

for path in (ROOT / "data/raw").glob("*.json"):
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