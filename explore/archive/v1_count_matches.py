from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

total = 0

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding='utf-8') as f:
        data = json.load(f)
        total += 1
print(total)