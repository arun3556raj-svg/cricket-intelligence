import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import top_scorers, top_bowlers, split_innings
with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
for innings in main:
    print(top_scorers(innings), top_bowlers(innings))