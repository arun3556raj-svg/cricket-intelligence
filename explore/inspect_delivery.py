import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

innings = data["innings"][0]
over = innings["overs"][0]
print(over.keys())
print(over["deliveries"][0])
print(over["deliveries"][1])