import io
import json
import urllib.request
import zipfile
from pathlib import Path

from src.config import MATCHES_PATH, RAW_DIR

URL = "https://cricsheet.org/downloads/ipl_json.zip"


def main():
    existing = list(RAW_DIR.glob("*.json"))
    if existing:
        print(f"Found {len(existing)} existing files in data/raw. I'm using those.")
        return
    request = urllib.request.Request(URL, headers={"User-Agent": "cricket-intelligence/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        content = response.read()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        for name in archive.namelist():
            path = Path(name)
            if len(path.parts) == 1 and path.suffix in {".json", ".txt"}:
                (RAW_DIR / path.name).write_bytes(archive.read(name))
    downloaded = {p.stem for p in RAW_DIR.glob("*.json")}
    print(f"Downloaded {len(downloaded)} matches from Cricsheet.")
    if MATCHES_PATH.exists():
        with open(MATCHES_PATH, encoding="utf-8") as f:
            saved = {json.loads(line)["match_id"] for line in f}
        print("New match IDs:", len(downloaded - saved))
        print("Missing match IDs:", len(saved - downloaded))


if __name__ == "__main__":
    main()
