import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

first_over = Counter()
last_over = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding='utf-8') as f:
        data = json.load(f)

    for innings in data["innings"]:
        if innings.get("super_over"):
            continue
        numbers = [over["over"] for over in innings["overs"]]
        first_over[min(numbers)] += 1
        last_over[max(numbers)] += 1

print("first over number:", first_over)
print("last over number:", last_over)
