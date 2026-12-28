import json
import os
import sys
import tempfile
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.config import ROOT
from src.data.sentences import match_chunks, match_text


def write_temp(out_dir, records):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=out_dir, delete=False
        ) as out:
            temp_path = Path(out.name)
            for record in records:
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
        os.chmod(temp_path, 0o644)
    except BaseException:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
        raise
    return temp_path


def main():
    paths = sorted((ROOT / "data/raw").glob("*.json"))
    print("JSON files found:", len(paths))
    if not paths:
        raise SystemExit("No raw match files found in data/raw. I kept the existing files.")

    chunks = []
    matches = []
    total_words = 0
    longest = 0

    for path in paths:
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
            chunks.append(record)

            words = len(text.split())
            total_words += words
            if words > longest:
                longest = words

        matches.append({
            "match_id": path.stem,
            "season": data["info"]["season"],
            "date": data["info"]["dates"][0],
            "text": match_text(data),
        })

    count = len(chunks)
    if count == 0:
        raise SystemExit("No chunks were built. I kept the existing files.")

    out_dir = ROOT / "data/processed"
    out_dir.mkdir(parents=True, exist_ok=True)
    temps = {}
    try:
        temps["chunks.jsonl"] = write_temp(out_dir, chunks)
        temps["matches.jsonl"] = write_temp(out_dir, matches)
        for name, temp_path in temps.items():
            os.replace(temp_path, out_dir / name)
    finally:
        for temp_path in temps.values():
            if temp_path.exists():
                temp_path.unlink()

    print(count, "chunks written")
    print(len(matches), "matches written")
    print("average words:", round(total_words / count), "| longest:", longest)


if __name__ == "__main__":
    main()
