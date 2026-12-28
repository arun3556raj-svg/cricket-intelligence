import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evals.v4_evaluate_heldout import answer_correct
from src.answers import CricketAssistant
from src.entities import EntityResolver
from src.llm import GroqClient
from src.question_text import clean_question, correct_cricket_words
from src.retrieval.search import SearchEngine, read_jsonl


class FakeLLM:
    available = True

    def __init__(self, response):
        self.response = response

    def json(self, messages, max_tokens=700):
        return self.response


class QuestionTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resolver = EntityResolver()

    def test_corrects_cricket_typos(self):
        self.assertEqual(correct_cricket_words("man of the macth"), "man of the match")
        self.assertEqual(correct_cricket_words("how many sixs"), "how many sixes")
        self.assertEqual(correct_cricket_words("who won the tos"), "who won the toss")
        self.assertEqual(correct_cricket_words("agianst CSK"), "against CSK")

    def test_keeps_correct_words(self):
        question = "Who decided to bowl first when CSK played MI in March 2025, and who umpired again?"
        self.assertEqual(correct_cricket_words(question), question)

    def test_corrects_names_without_repeating_them(self):
        question = "how many extras did Kolkatta Knight Riders get against Delhi Daredevils?"
        self.assertEqual(
            clean_question(question, self.resolver),
            "how many extras did Kolkata Knight Riders get against Delhi Daredevils?",
        )

    def test_team_nicknames(self):
        info = self.resolver.resolve("How many sixes did Sunrisers hit against Royals?")
        self.assertEqual(info.teams, ["Sunrisers Hyderabad", "Rajasthan Royals"])
        self.assertEqual(info.players, [])


class DevelopmentAnswerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assistant = CricketAssistant(engine=SearchEngine(), llm=GroqClient(enabled=False))

    def test_development_questions(self):
        questions = read_jsonl(ROOT / "evals/questions/set_h_heldout_v1.jsonl")
        for q in questions:
            with self.subTest(id=q["id"], question=q["question"]):
                result = self.assistant.ask(q["question"], use_llm=False)
                self.assertTrue(answer_correct(q, result), result["answer"])

    def test_opponent_after_against(self):
        question = (
            "How often did Kolkata Knight Riders find the rope for four or six "
            "against Gujarat Lions at Green Park, Kanpur in 2016 on 19 May 2016?"
        )
        result = self.assistant.ask(question, use_llm=False)
        self.assertEqual(result["answer"], "Kolkata Knight Riders hit 10 fours and 4 sixes.")

    def test_generated_evidence_ignores_case_and_punctuation(self):
        chunk = next(c for c in self.assistant.engine.chunks if c["chunk_id"] == "392220_summary")
        original = self.assistant.llm
        try:
            self.assistant.llm = FakeLLM({
                "found": True,
                "answer": "J Srinath",
                "citations": [chunk["chunk_id"]],
                "evidence": ["The match referee was J Srinath."],
            })
            result = self.assistant.generate("Who was the match referee?", [chunk])
            self.assertEqual(result["answer"], "J Srinath")

            self.assistant.llm = FakeLLM({
                "found": True,
                "answer": "J Srinath",
                "citations": [chunk["chunk_id"]],
                "evidence": ["KL Rahul was the match referee."],
            })
            self.assertIsNone(self.assistant.generate("Who was the match referee?", [chunk]))
        finally:
            self.assistant.llm = original


if __name__ == "__main__":
    unittest.main()
