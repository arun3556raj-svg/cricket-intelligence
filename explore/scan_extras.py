import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

kinds = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for innings in data["innings"]:
        for over in innings["overs"]:
            for delivery in over["deliveries"]:
                if "extras" in delivery:
                    for kind in delivery["extras"]:
                        kinds[kind] += 1

print(kinds)