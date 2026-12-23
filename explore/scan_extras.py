import json
from pathlib import Path
from collections import Counter

kinds = Counter()

for path in Path("data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for innings in data["innings"]:
        for over in innings["overs"]:
            for delivery in over["deliveries"]:
                if "extras" in delivery:
                    for kind in delivery["extras"]:
                        kinds[kind] += 1

print(kinds)