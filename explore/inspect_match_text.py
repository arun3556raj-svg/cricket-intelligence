import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))



from src.data.sentences import match_chunks

with open((ROOT / "data/raw/335982.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

for kind, text in match_chunks(data):
    print(kind, "|", text)
    print()