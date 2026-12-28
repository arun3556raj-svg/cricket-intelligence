import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import split_innings
import json

with open((ROOT / "data/raw/1082625.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
print(len(main), len(supers))