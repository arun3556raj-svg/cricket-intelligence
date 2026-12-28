from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

files = list((ROOT / "data/raw").glob("*.json"))

count = 0
for path in files:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    count += 1

print(count)