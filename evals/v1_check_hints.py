import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

checks = {"A042": ("1082624_summary", "LH Ferguson"),
          "A043": ("1216533_summary", "JC Buttler"),
          "A052": ("419122_innings_1", "SR Tendulkar"),
          "A054": ("501208_innings_1", "DW Steyn")}

with open((ROOT / "data/processed/chunks.jsonl"), encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]

for qid, (chunk_id, name) in checks.items():
    found = any(name in c["text"] for c in chunks if c["chunk_id"] == chunk_id)
    print(qid, name, found)