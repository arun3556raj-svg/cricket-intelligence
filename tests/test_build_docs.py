import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import build_docs


class BuildDocsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.raw = self.root / "data/raw"
        self.out = self.root / "data/processed"
        self.out.mkdir(parents=True)
        self.chunks = self.out / "chunks.jsonl"
        self.matches = self.out / "matches.jsonl"
        self.chunks.write_text("existing chunks\n", encoding="utf-8")
        self.matches.write_text("existing matches\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def assert_existing_files(self):
        self.assertEqual(self.chunks.read_text(encoding="utf-8"), "existing chunks\n")
        self.assertEqual(self.matches.read_text(encoding="utf-8"), "existing matches\n")
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["chunks.jsonl", "matches.jsonl"])

    def test_missing_raw_folder_keeps_existing_files(self):
        with patch.object(build_docs, "ROOT", self.root):
            with self.assertRaises(SystemExit):
                build_docs.main()
        self.assert_existing_files()

    def test_empty_raw_folder_keeps_existing_files(self):
        self.raw.mkdir(parents=True)
        with patch.object(build_docs, "ROOT", self.root):
            with self.assertRaises(SystemExit):
                build_docs.main()
        self.assert_existing_files()

    def test_bad_raw_file_keeps_existing_files(self):
        self.raw.mkdir(parents=True)
        (self.raw / "1.json").write_text("{bad json", encoding="utf-8")
        with patch.object(build_docs, "ROOT", self.root):
            with self.assertRaises(json.JSONDecodeError):
                build_docs.main()
        self.assert_existing_files()

    def test_builds_both_files(self):
        self.raw.mkdir(parents=True)
        match = {
            "info": {
                "dates": ["2018-04-07"],
                "teams": ["Kings XI Punjab", "Mumbai Indians"],
                "season": 2018,
                "venue": "Wankhede Stadium, Mumbai",
                "overs": 20,
                "toss": {"winner": "Mumbai Indians", "decision": "field"},
                "outcome": {"winner": "Mumbai Indians", "by": {"runs": 1}},
                "officials": {"umpires": ["Umpire One", "Umpire Two"], "match_referees": ["Referee"]},
            },
            "innings": [{
                "team": "Kings XI Punjab",
                "overs": [{"over": 0, "deliveries": [
                    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 1, "total": 1}, "extras": {"noballs": 1}},
                    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 0, "total": 0}},
                ]}],
            }],
        }
        (self.raw / "1.json").write_text(json.dumps(match), encoding="utf-8")
        with patch.object(build_docs, "ROOT", self.root):
            build_docs.main()
        chunks = [json.loads(line) for line in self.chunks.read_text(encoding="utf-8").splitlines()]
        matches = [json.loads(line) for line in self.matches.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(chunks), 2)
        self.assertEqual(len(matches), 1)
        sentence = "1 dot ball were bowled against Kings XI Punjab in total."
        self.assertIn(sentence, chunks[1]["text"])
        self.assertIn(sentence, matches[0]["text"])


if __name__ == "__main__":
    unittest.main()
