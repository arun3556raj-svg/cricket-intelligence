import json
import os
import tempfile
from pathlib import Path
from sentences import match_chunks


def main():
    paths = sorted(Path("data/raw").glob("*.json"))
    print("JSON files found:", len(paths))
    if not paths:
        raise SystemExit("No raw match files found in data/raw. I kept the existing chunks.")

    out_dir = Path("data/processed")
    out_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    total_words = 0
    longest = 0

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=out_dir, delete=False
        ) as out:
            temp_path = Path(out.name)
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

                    out.write(json.dumps(record, ensure_ascii=False) + "\n")

                    words = len(text.split())
                    count += 1
                    total_words += words

                    if words > longest:
                        longest = words

        if count == 0:
            raise SystemExit("No chunks were built. I kept the existing chunks.")

        os.replace(temp_path, out_dir / "chunks.jsonl")
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

    print(count, "chunks written")
    print("average words:", round(total_words / count), "| longest:", longest)


if __name__ == "__main__":
    main()
