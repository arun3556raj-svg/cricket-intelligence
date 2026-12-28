import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import total_runs, wickets_lost, split_innings

with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

main, supers = split_innings(data["innings"])
for innings in main:
    print(innings["team"], total_runs(innings), wickets_lost(innings))