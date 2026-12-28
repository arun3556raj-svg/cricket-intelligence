import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

with open((ROOT / "data/raw/1082625.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

for innings in data["innings"]:
    print(innings["team"], list(innings.keys()))