import json
from pathlib import Path
from sentences import match_chunks

out_dir = Path("data/processed")
out_dir.mkdir(parents=True, exist_ok=True)

count = 0
total_words = 0
longest = 0

print("JSON files found:", len(list(Path("data/raw").glob("*.json"))))

with open(out_dir / "chunks.jsonl", "w", encoding="utf-8") as out:
    for path in sorted(Path("data/raw").glob("*.json")):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for kind, text in match_chunks(data):
            record = {
                "chunk_id": f"{path.stem}_{kind}",
                "match_id": path.stem,
                "kind": kind,
                "season": data["info"]["season"],
                "date": data["info"]["dates"][0],
                "venue": data["info"].get("venue", ""),
                "city": data["info"].get("city", ""),
                "teams": data["info"]["teams"],
                "text": (
                    f"{data['info']['teams'][0]} vs {data['info']['teams'][1]}, "
                    f"{data['info'].get('venue', '')}, "
                    f"IPL {data['info']['season']}. {text}"
                ),
            }

            out.write(json.dumps(record, ensure_ascii=False) + "\n")

            words = len(text.split())
            count += 1
            total_words += words

            if words > longest:
                longest = words

print(count, "chunks written")

if count > 0:
    print("average words:", round(total_words / count), "| longest:", longest)
else:
    print("No chunks were written.")