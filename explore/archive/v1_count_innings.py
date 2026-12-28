import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import split_innings
import json
from pathlib import Path

total_main = 0
total_supers = 0
total_matches = 0

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    main, supers = split_innings(data["innings"])

    total_main += len(main)
    total_supers += len(supers)
    total_matches += 1

print("\n--- TOTALS ---")
print(f"Total matches processed: {total_matches}")
print(f"Main innings: {total_main}")
print(f"Super innings: {total_supers}")