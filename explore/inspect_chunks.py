import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

target_ids = [
    "548355_summary",
    "548355_innings_1"
]

with open((ROOT / "data/processed/chunks.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        chunk = json.loads(line)

        if chunk["chunk_id"] in target_ids:
            print(f"\n--- {chunk['chunk_id']} ---")
            print(chunk["text"])