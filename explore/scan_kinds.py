import json
from pathlib import Path
from collections import Counter

kinds = Counter()
for path in Path("data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for innings in data["innings"]:
        for over in innings["overs"]:
            for ball in over["deliveries"]:
                if "wickets" in ball:
                    for wicket in ball["wickets"]:
                        kinds[wicket["kind"]] += 1

for kind, n in kinds.most_common():
    print(kind, n)