from pathlib import Path
import json

total = 0

for path in Path("data/raw").glob("*.json"):
    with open(path, "r", encoding='utf-8') as f:
        data = json.load(f)
        total += 1
print(total)