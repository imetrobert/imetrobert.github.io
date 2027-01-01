"""Offline tests for the quota guard. Run: python3 scripts/test_quota_guard.py
No network, no API key. Proves: a model Google refused is skipped (no request, no wait) by every
later call in the same run; the refusal is remembered only for a few minutes; the verified plan
research is reused for a few days, never when empty, never for another month; and the day's refusal
is recorded in the usage ledger so the preview page can warn before Regenerate."""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["GEMINI_API_KEY"] = "test-key"
os.chdir(os.path.dirname(HERE))

import utils      # noqa: E402
import gemini     # noqa: E402


class Resp:
    def __init__(self, status, body=None):
        self.status_code = status
        self._body = body or {}
        self.text = json.dumps(self._body)

    def json(self):
        return self._body


def grounded_ok():
    return Resp(200, {"candidates": [{"finishReason": "STOP",
                                      "content": {"parts": [{"text": "CHANGE: a verified line"}]},
                                      "groundingMetadata": {"webSearchQueries": ["q"]}}],
                      "usageMetadata": {"totalTokenCount": 10}})


class Guard(unittest.TestCase):
    def setUp(self):
        utils.reset_unavailable()
        self.tmp = tempfile.mkdtemp()
        self.sent = []
        self.slept = []
        self._post, self._sleep = gemini.requests.post, gemini.time.sleep
        self._rec = gemini.record_gemini_request
        gemini.record_gemini_request = lambda *a, **k: None
        gemini.time.sleep = lambda s: self.slept.append(s)
        self._refusal = gemini.record_gemini_refusal
        gemini.record_gemini_refusal = lambda *a, **k: None

    def tearDown(self):
        gemini.requests.post, gemini.time.sleep = self._post, self._sleep
        gemini.record_gemini_request = self._rec
        gemini.record_gemini_refusal = self._refusal
        utils.reset_unavailable()

    def fake_post(self, refused_models):
        def post(url, json=None, timeout=0, headers=None):
            model = json.get("model") or url.split("/models/")[-1].split(":")[0]
            self.sent.append(model)
            return Resp(429) if model in refused_models else grounded_ok()
        gemini.requests.post = post

    def call(self, models):
        return gemini._call_gemini("k", "p", 100, min_chars=4, require_grounding=True, models=models)

    def test_refused_model_is_skipped_by_later_calls(self):
        self.fake_post({"a"})
        self.assertEqual(self.call(["a", "b"])["model"], "b")
        first = list(self.sent)
        self.assertEqual(first.count("a"), 2)          # one try plus the single transient retry
        self.sent.clear(); self.slept.clear()
        self.assertEqual(self.call(["a", "b"])["model"], "b")
        self.assertEqual(self.sent, ["b"])             # a was not asked again
        self.assertNotIn(30, self.slept)               # and nobody waited for it

    def test_all_refused_fails_fast_second_time(self):
        self.fake_post({"a", "b"})
        with self.assertRaises(Exception):
            self.call(["a", "b"])
        self.sent.clear(); self.slept.clear()
        with self.assertRaises(Exception):
            self.call(["a", "b"])
        self.assertEqual(self.sent, [])
        self.assertEqual(self.slept, [])

    def test_refusal_expires(self):
        utils.mark_model_unavailable("a", "429", seconds=240, now=1000.0)
        self.assertTrue(utils.model_unavailable("a", now=1100.0))
        self.assertFalse(utils.model_unavailable("a", now=1300.0))

    def test_404_is_remembered_for_the_run(self):
        utils.mark_model_unavailable("old", "404")
        self.assertTrue(utils.model_unavailable("old"))


class Cache(unittest.TestCase):
    def test_round_trip_age_month_and_empty(self):
        path = os.path.join(tempfile.mkdtemp(), "c.json")
        now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        utils.save_plan_research_cache("December 2026", "BLOCK", now=now, path=path)
        self.assertEqual(utils.load_plan_research_cache("December 2026", now=now + timedelta(hours=10), path=path), "BLOCK")
        self.assertEqual(utils.load_plan_research_cache("December 2026", now=now + timedelta(hours=80), path=path), "")
        self.assertEqual(utils.load_plan_research_cache("January 2027", now=now, path=path), "")
        utils.save_plan_research_cache("December 2026", "", now=now, path=path)   # empty never overwrites
        self.assertEqual(utils.load_plan_research_cache("December 2026", now=now, path=path), "BLOCK")

    def test_missing_file_is_empty(self):
        self.assertEqual(utils.load_plan_research_cache("X", path="/nonexistent/c.json"), "")


class Drafts(unittest.TestCase):
    def test_no_search_drafts_start_on_lite_and_keep_the_usual_chain_as_fallback(self):
        order = utils.draft_model_order()
        self.assertTrue(order[0].endswith("flash-lite"))
        self.assertEqual(order[:len(utils.LITE_DRAFT_MODELS)], utils.LITE_DRAFT_MODELS)
        self.assertIn("gemini-2.5-flash", order)          # still reachable if every Lite is refused
        self.assertEqual(len(order), len(set(order)))      # no model listed twice


class Wording(unittest.TestCase):
    def test_default_limit_is_small_not_1500(self):
        self.assertLessEqual(utils.MODEL_DAILY_LIMITS["gemini-2.5-flash"], 50)
        self.assertLessEqual(utils.load_model_config()["limits"]["gemini-2.5-flash"], 50)

    def test_model_requests_today(self):
        path = os.path.join(tempfile.mkdtemp(), "u.json")
        for _ in range(7):
            utils.record_gemini_request("m", 1, path=path)
        self.assertEqual(utils.model_requests_today("m", path=path), 7)
        self.assertEqual(utils.model_requests_today("other", path=path), 0)


class Ledger(unittest.TestCase):
    def test_refusal_is_recorded_once_per_day_with_served_count(self):
        path = os.path.join(tempfile.mkdtemp(), "u.json")
        for _ in range(5):
            utils.record_gemini_request("m", 1, path=path)
        utils.record_gemini_refusal("m", path=path)
        utils.record_gemini_request("m", 0, path=path)
        utils.record_gemini_refusal("m", path=path)    # a second refusal must not move the number
        entry = json.load(open(path))[utils.quota_day()]
        self.assertEqual(entry["refused"], {"m": 4})


if __name__ == "__main__":
    unittest.main(verbosity=1)
