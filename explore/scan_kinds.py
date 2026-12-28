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
            for ball in over["deliveries"]:
                if "wickets" in ball:
                    for wicket in ball["wickets"]:
                        kinds[wicket["kind"]] += 1

for kind, n in kinds.most_common():
    print(kind, n)