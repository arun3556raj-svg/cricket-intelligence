import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.entities import EntityResolver
from src.llm import GroqClient, LLMUnavailable
from src.routing.router import rule_route
from src.stats.query import StatsEngine


class StatsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resolver = EntityResolver()
        cls.stats = StatsEngine(cls.resolver)

    def test_kl_rahul_sixes(self):
        result = self.stats.answer("How many sixes did KL Rahul hit in 2018?")
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["value"], 32)

    def test_player_alias(self):
        a = self.resolver.resolve("How many runs did Virat Kohli score in 2016?")
        b = self.resolver.resolve("How many runs did V Kohli score in 2016?")
        self.assertEqual(a.players[0]["id"], b.players[0]["id"])

    def test_team_and_season_aliases(self):
        info = self.resolver.resolve("Who won RCB vs CSK in IPL 2008?")
        self.assertEqual(info.teams, ["Royal Challengers Bengaluru", "Chennai Super Kings"])
        self.assertIn("Royal Challengers Bangalore", info.team_filters[0])
        self.assertEqual(self.resolver.resolve("IPL 2007/08").years, [2008])

    def test_venue_city_is_not_a_team(self):
        info = self.resolver.resolve("How many matches have been played at M Chinnaswamy Stadium in Bangalore or Bengaluru?")
        self.assertEqual(info.teams, [])
        self.assertEqual(self.stats.answer(info.question, info)["value"], 104)

    def test_misspelled_team(self):
        info = self.resolver.resolve("How many matches did Koilkata Knight Riders win in 2016?")
        self.assertEqual(info.teams, ["Kolkata Knight Riders"])

    def test_missing_season(self):
        result = self.stats.answer("How many sixes did KL Rahul hit in 2030?")
        self.assertEqual(result["status"], "not_found")

    def test_routing(self):
        cases = {
            "How many sixes did KL Rahul hit in 2018?": "stats",
            "Who won CSK vs MI on 21 May 2013?": "lookup",
            "Which team won the most IPL matches?": "stats",
        }
        for question, expected in cases.items():
            self.assertEqual(rule_route(question, self.resolver.resolve(question)), expected)


class FakeResponse:
    def __init__(self, content):
        self.content = content

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps({
            "choices": [{"message": {"content": self.content}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        }).encode("utf-8")


class LLMCacheTests(unittest.TestCase):
    def test_second_call_uses_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            client = GroqClient(cache_dir=temp)
            messages = [{"role": "user", "content": "KL Rahul"}]
            with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
                with patch("urllib.request.urlopen", return_value=FakeResponse('{"ok": true}')) as call:
                    self.assertEqual(client.json(messages), {"ok": True})
                    self.assertEqual(client.json(messages), {"ok": True})
                    self.assertEqual(call.call_count, 1)

    def test_missing_key(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.dict(os.environ, {}, clear=True):
                client = GroqClient(cache_dir=temp)
                with self.assertRaises(LLMUnavailable):
                    client.complete([{"role": "user", "content": "hello"}])


if __name__ == "__main__":
    unittest.main()
