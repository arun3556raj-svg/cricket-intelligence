import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.facts_innings import bowler_dot_balls, split_innings, total_dot_balls


def delivery(batter_runs=0, extras=None):
    extras = extras or {}
    ball = {
        "batter": "KL Rahul",
        "bowler": "Bumrah",
        "runs": {
            "batter": batter_runs,
            "extras": sum(extras.values()),
            "total": batter_runs + sum(extras.values()),
        },
    }
    if extras:
        ball["extras"] = extras
    return ball


def innings(deliveries):
    return {"overs": [{"over": 0, "deliveries": deliveries}]}


class DotBallTests(unittest.TestCase):
    def test_original_dot_ball_example(self):
        data = innings([delivery(), delivery(extras={"noballs": 1}), delivery(extras={"wides": 1})])
        self.assertEqual(bowler_dot_balls(data), {"Bumrah": 1})

    def test_no_ball_is_not_a_dot_ball(self):
        data = innings([
            delivery(extras={"noballs": 1}),
            delivery(batter_runs=4, extras={"noballs": 1}),
        ])
        self.assertEqual(bowler_dot_balls(data), {"Bumrah": 0})
        self.assertEqual(total_dot_balls(data), 0)

    def test_byes_and_legbyes_count_as_bowler_dot_balls(self):
        data = innings([
            delivery(),
            delivery(extras={"byes": 2}),
            delivery(extras={"legbyes": 1}),
            delivery(batter_runs=1),
        ])
        self.assertEqual(total_dot_balls(data), 3)

    def test_processed_files_have_the_same_dot_balls(self):
        chunks = read_jsonl(ROOT / "data/processed/chunks.jsonl")
        matches = {m["match_id"]: m for m in read_jsonl(ROOT / "data/processed/matches.jsonl")}
        for chunk in chunks:
            if chunk["kind"].startswith("innings_"):
                for sentence in dot_sentences(chunk["text"]):
                    self.assertIn(sentence, matches[chunk["match_id"]]["text"], chunk["chunk_id"])

    @unittest.skipUnless(any((ROOT / "data/raw").glob("*.json")), "raw match files are not here")
    def test_processed_dot_balls_match_raw_data(self):
        chunks = {c["chunk_id"]: c for c in read_jsonl(ROOT / "data/processed/chunks.jsonl")}
        for path in sorted((ROOT / "data/raw").glob("*.json")):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            main, _ = split_innings(data["innings"])
            for number, inn in enumerate(main, start=1):
                expected = 0
                for over in inn["overs"]:
                    for ball in over["deliveries"]:
                        extras = ball.get("extras", {})
                        if ball["runs"]["batter"] == 0 and not extras.get("wides") and not extras.get("noballs"):
                            expected += 1
                chunk_id = f"{path.stem}_innings_{number}"
                found = re.findall(r"(\d+) dot balls? were bowled against .+? in total\.", chunks[chunk_id]["text"])
                self.assertEqual([int(n) for n in found], [expected], chunk_id)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def dot_sentences(text):
    return re.findall(r"[^.]*?dot balls?[^.]*\.", text)


if __name__ == "__main__":
    unittest.main()
