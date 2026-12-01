"""Offline check that the human-first editorial rule reaches every prompt that writes in Robert's voice.
Run: python3 scripts/test_prompt_rules.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["GEMINI_API_KEY"] = "test-key"
os.chdir(os.path.dirname(HERE))
import gemini  # noqa: E402

RULE = "write for the business owner, not for the ai industry"


class HumanFirst(unittest.TestCase):
    def test_in_the_preamble(self):
        self.assertIn(RULE, gemini._EDITORIAL_PREAMBLE.lower())
        self.assertIn("HUMAN-FIRST WRITING", gemini._EDITORIAL_PREAMBLE)

    def test_in_the_monthly_and_custom_prompts(self):
        self.assertIn(RULE, gemini._build_monthly_prompt("December 2026", "November 2026").lower())
        self.assertIn(RULE, gemini._build_custom_prompt("a topic", "December 2026", "November 2026").lower())

    def test_still_forbids_invented_anecdotes(self):
        self.assertIn("never invent a specific anecdote", gemini._EDITORIAL_PREAMBLE)


if __name__ == "__main__":
    unittest.main(verbosity=1)
