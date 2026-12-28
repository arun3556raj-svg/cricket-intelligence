import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from src.answers import CricketAssistant
from src.api.app import RateLimiter, create_app
from src.llm import GroqClient
from src.retrieval.search import SearchEngine


class FakeLLM:
    available = True

    def __init__(self, responses):
        self.responses = list(responses)

    def json(self, messages, max_tokens=700):
        response = self.responses.pop(0)
        if callable(response):
            return response(messages)
        return response


class AssistantAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assistant = CricketAssistant(engine=SearchEngine(), llm=GroqClient(enabled=False))
        cls.client_context = TestClient(create_app(cls.assistant))
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_context.__exit__(None, None, None)

    def setUp(self):
        self.assistant.llm = GroqClient(enabled=False)

    def ask(self, question, **kwargs):
        return self.client.post("/api/ask", json={"question": question, **kwargs})

    def test_health_and_page(self):
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["matches"], 1243)
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Cricket Intelligence", page.text)

    def test_stats_answer_has_sources(self):
        response = self.ask("How many sixes did KL Rahul hit in 2018?")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["route"], "stats")
        self.assertEqual(data["value"], 32)
        self.assertTrue(data["sources"])
        match = self.client.get(data["sources"][0]["url"])
        self.assertEqual(match.status_code, 200)
        self.assertIn("text", match.json())

    def test_lookup_answer(self):
        data = self.ask("Who won CSK vs MI on 21 May 2013?").json()
        self.assertEqual(data["status"], "answered")
        self.assertIn("Chennai Super Kings won by 48 runs.", data["answer"])

    def test_unanswerable(self):
        for question in [
            "Who won the IPL 2035 final?",
            "Who won the toss in the IPL match on Mars in 2018?",
            "How many runs did Zyx Qwerty score in IPL 2019?",
        ]:
            with self.subTest(question=question):
                data = self.ask(question).json()
                self.assertEqual(data["status"], "not_found")
                self.assertEqual(data["sources"], [])

    def test_ambiguous_match_asks_for_details(self):
        data = self.ask("Who won the toss when Mumbai Indians played Chennai Super Kings in 2018?").json()
        self.assertIn(data["status"], ["clarify", "not_found"])

    def test_follow_up(self):
        data = self.ask(
            "And in 2020?",
            history=[{"role": "user", "content": "How many runs did KL Rahul score in 2018?"}],
        ).json()
        self.assertEqual(data["status"], "answered")
        self.assertEqual(data["value"], 670)

    def test_agent_without_llm(self):
        data = self.ask("Compare KL Rahul's runs in 2018 and 2020.", mode="agent").json()
        self.assertEqual(data["route"], "agent")
        self.assertEqual(len(data["trace"]), 2)
        self.assertIn("659", data["answer"])
        self.assertIn("670", data["answer"])

    def test_agent_with_llm(self):
        self.assistant.llm = FakeLLM([
            {"tool": "stats", "question": "How many sixes did KL Rahul hit in 2018?"},
            {"final": "KL Rahul hit 32 sixes in 2018.", "used_steps": [1]},
        ])
        data = self.ask("Tell me about KL Rahul's 2018 sixes", mode="agent").json()
        self.assertEqual(data["method"], "llm_agent")
        self.assertEqual(data["answer"], "KL Rahul hit 32 sixes in 2018.")

    def test_generated_answer_requires_valid_evidence(self):
        chunk = next(c for c in self.assistant.engine.chunks if c["chunk_id"] == "419122_innings_1")
        self.assistant.llm = FakeLLM([{
            "found": True,
            "answer": "Kolkata Knight Riders hit 15 fours and 2 sixes.",
            "citations": [chunk["chunk_id"]],
            "evidence": ["Kolkata Knight Riders hit 15 fours and 2 sixes."],
        }])
        good = self.assistant.generate("How many fours and sixes?", [chunk])
        self.assertEqual(good["method"], "llm")

        self.assistant.llm = FakeLLM([{
            "found": True,
            "answer": "Kolkata Knight Riders hit 99 sixes.",
            "citations": [chunk["chunk_id"]],
            "evidence": ["Kolkata Knight Riders hit 15 fours and 2 sixes."],
        }])
        self.assertIsNone(self.assistant.generate("How many sixes?", [chunk]))

    def test_invalid_requests(self):
        self.assertEqual(self.ask("   ").status_code, 422)
        self.assertEqual(self.ask("x" * 501).status_code, 422)
        self.assertEqual(self.client.get("/api/matches/unknown").status_code, 404)

    def test_rate_limit(self):
        limiter = RateLimiter(limit=2)
        self.assertTrue(limiter.allow("a"))
        self.assertTrue(limiter.allow("a"))
        self.assertFalse(limiter.allow("a"))
        self.assertTrue(limiter.allow("b"))


if __name__ == "__main__":
    unittest.main()
