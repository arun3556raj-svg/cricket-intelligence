import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

pom_sizes = Counter()
official_keys = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    info = data["info"]

    if "player_of_match" in info:
        pom_sizes[len(info["player_of_match"])] += 1
    else:
        pom_sizes["missing"] += 1

    if "officials" in info:
        for key in info["officials"]:
            official_keys[key] += 1
    else:
        official_keys["officials missing"] += 1

print(pom_sizes)
print(official_keys)