from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
CHUNKS_PATH = PROCESSED_DIR / "chunks.jsonl"
MATCHES_PATH = PROCESSED_DIR / "matches.jsonl"
DB_PATH = PROCESSED_DIR / "cricket.sqlite"
DB_ARCHIVE = PROCESSED_DIR / "cricket.sqlite.gz"
