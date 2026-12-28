import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

keys = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for key in data["info"]:
        keys[key] += 1

print(keys)

with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    info = json.load(f)["info"]

for key in info:
    if key not in ("players", "registry"):
        print(key, "=", info[key])