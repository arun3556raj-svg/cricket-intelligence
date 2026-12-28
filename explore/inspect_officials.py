import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

with open((ROOT / "data/raw/335982.json"), "r", encoding='utf-8') as f:
    data = json.load(f)

info = data["info"]

print(type(info["player_of_match"]), info["player_of_match"])
print(type(info["officials"]), info["officials"])