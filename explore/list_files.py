from pathlib import Path
import json

files = list(Path("data/raw").glob("*.json"))

count = 0
for path in files:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    count += 1

print(count)