import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

missing = []
umpire_counts = Counter()
referee_counts = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    info = data["info"]

    if "player_of_match" not in info:
        missing.append((path.stem, info["outcome"]))

    umpire_counts[len(info["officials"]["umpires"])] += 1
    referee_counts[len(info["officials"]["match_referees"])] += 1

for item in missing:
    print(item)
print(umpire_counts)
print(referee_counts)