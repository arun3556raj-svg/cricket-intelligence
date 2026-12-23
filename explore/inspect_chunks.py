import json

target_ids = [
    "548355_summary",
    "548355_innings_1"
]

with open("data/processed/chunks.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        chunk = json.loads(line)

        if chunk["chunk_id"] in target_ids:
            print(f"\n--- {chunk['chunk_id']} ---")
            print(chunk["text"])