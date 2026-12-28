import json
from pathlib import Path
from collections import Counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

fours = 0
sixes = 0
non_boundary = Counter()
run_keys = Counter()

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding='utf-8') as f:
        data = json.load(f)
    for innings in data["innings"]:
        for over in innings["overs"]:
            for delivery in over["deliveries"]:
                for key in delivery["runs"]:
                    run_keys[key] += 1
                batter_runs = delivery["runs"]["batter"]
                if batter_runs == 4:
                    fours += 1
                    if "non_boundary" in delivery["runs"]:
                        non_boundary[4] += 1
                if batter_runs == 6:
                    sixes += 1
                    if "non_boundary" in delivery["runs"]:
                        non_boundary[6] += 1

print("batter-run 4s:", fours, "| batter-run 6s:", sixes)
print("flagged non_boundary:", non_boundary)
print("keys inside runs", run_keys)

