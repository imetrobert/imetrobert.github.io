"""Offline tests for the model scout. Run: python3 scripts/test_model_scout.py
No network and no API key: every Gemini call is replaced."""
import os, sys, unittest
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_scout as ms
import utils

ms.record_gemini_request = lambda *a, **k: None   # tests must not touch the real usage ledger
NOW = datetime(2026, 11, 11, tzinfo=timezone.utc)

def cfg(**kw):
    c = utils.load_model_config("/nonexistent")
    c.update(kw)
    return c

class Resp:
    def __init__(self, status, data=None): self.status_code, self._d = status, data or {}
    def json(self): return self._d

def ok_resp(grounded=True, text="Canada funds a thing for AI this week, says the ministry."):
    cand = {"content": {"parts": [{"text": text}]}}
    if grounded: cand["groundingMetadata"] = {"webSearchQueries": ["q"]}
    return Resp(200, {"candidates": [cand]})

class Candidates(unittest.TestCase):
    def test_filters(self):
        found = ["gemini-3.7-flash", "gemini-3.5-flash-lite", "gemini-3.6-pro", "gemini-3.5-transcribe",
                 "gemini-3.8-flash-image", "gemini-2.0-flash", "gemini-3.9-flash"]
        got = ms.pick_candidates(found, cfg(), NOW)
        self.assertEqual(got, ["gemini-3.9-flash", "gemini-3.7-flash"])
    def test_version_order_uses_tuples(self):
        got = ms.pick_candidates(["gemini-3.9-flash", "gemini-3.10-flash"], cfg(), NOW)
        self.assertEqual(got[0], "gemini-3.10-flash")
    def test_skips_recent_rejection_but_retries_after_cooldown(self):
        rej = {"gemini-3.7-flash": {"retry_after": (NOW + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")}}
        self.assertEqual(ms.pick_candidates(["gemini-3.7-flash"], cfg(rejected=rej), NOW), [])
        later = NOW + timedelta(days=5)
        self.assertEqual(ms.pick_candidates(["gemini-3.7-flash"], cfg(rejected=rej), later), ["gemini-3.7-flash"])
    def test_dismissed_and_tiny_limit_never_lead(self):
        c = cfg(dismissed=["gemini-3.7-flash"]); c["limits"]["gemini-3.8-flash"] = 20
        self.assertEqual(ms.pick_candidates(["gemini-3.7-flash", "gemini-3.8-flash"], c, NOW), [])
    def test_not_newer_than_leader_skipped(self):
        c = cfg(qualified={"gemini-3.7-flash": {}})
        self.assertEqual(ms.pick_candidates(["gemini-3.6-flash"], c, NOW), [])

class Probe(unittest.TestCase):
    def run_probe(self, *resps):
        it = iter(resps)
        return ms.probe("k", "m", post=lambda *a, **k: next(it), sleep=lambda s: None)
    def test_ok(self): self.assertTrue(self.run_probe(ok_resp())["ok"])
    def test_ungrounded(self):
        r = self.run_probe(ok_resp(grounded=False)); self.assertFalse(r["ok"]); self.assertIn("without", r["reason"])
    def test_429_after_retry(self):
        r = self.run_probe(Resp(429), Resp(429)); self.assertFalse(r["ok"]); self.assertIn("429", r["reason"])
    def test_transient_then_ok(self): self.assertTrue(self.run_probe(Resp(503), ok_resp())["ok"])
    def test_404(self): self.assertIn("404", self.run_probe(Resp(404))["reason"])
    def test_network_error(self):
        def boom(*a, **k): raise OSError("x")
        self.assertFalse(ms.probe("k", "m", post=boom, sleep=lambda s: None)["ok"])

class Standby(unittest.TestCase):
    ok = staticmethod(lambda k, m: {"ok": True, "reason": "ok"})
    trial = staticmethod(lambda k, m: {"ok": True, "reason": "ok", "checks": {"desk_words": 400}})

    def test_picks_gemini_4_only_and_respects_dismissed_and_cooldown(self):
        found = ["gemini-4-hydrogen", "gemini-4-neon", "gemini-4-argon", "gemini-3.8-flash", "gemini-4-pro", "gemini-4-flash-lite"]
        c = cfg(dismissed=["gemini-4-argon"])
        got = ms.pick_standby_candidates(found, c, NOW)
        self.assertEqual(sorted(got), ["gemini-4-hydrogen", "gemini-4-neon"])
        rej = {"gemini-4-neon": {"retry_after": (NOW + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")}}
        self.assertEqual(ms.pick_standby_candidates(found, cfg(dismissed=["gemini-4-argon"], rejected=rej), NOW), ["gemini-4-hydrogen"])

    def test_full_trial_makes_it_standby_right_after_the_leader_never_the_leader(self):
        c = cfg()
        ms.run_scout("k", c, ["gemini-4-hydrogen"], probe_fn=self.ok, trial_fn=self.trial, now=NOW, full_trial=True)
        self.assertEqual(c["qualified"]["gemini-4-hydrogen"]["role"], "standby")
        order = utils.resolve_model_order(c)
        self.assertEqual(order[0], "gemini-3.5-flash")
        self.assertEqual(order[1], "gemini-4-hydrogen")
        self.assertIn("gemini-2.5-flash-lite", order)

    def test_probe_only_never_adds_it(self):
        c = cfg()
        def no_trial(k, m): raise AssertionError("no trial on a probe-only run")
        ms.run_scout("k", c, ["gemini-4-hydrogen"], probe_fn=self.ok, trial_fn=no_trial, now=NOW, full_trial=False)
        self.assertNotIn("gemini-4-hydrogen", c["qualified"])

    def test_failed_probe_is_rejected_with_a_cooldown(self):
        c = cfg()
        ms.run_scout("k", c, ["gemini-4-neon"], probe_fn=lambda k, m: {"ok": False, "reason": "429: no free-tier quota"},
                     trial_fn=self.trial, now=NOW, full_trial=True)
        self.assertIn("gemini-4-neon", c["rejected"])
        self.assertNotIn("gemini-4-neon", c["qualified"])

    def test_standby_is_demoted_when_it_stops_working(self):
        c = cfg()
        ms.run_scout("k", c, ["gemini-4-hydrogen"], probe_fn=self.ok, trial_fn=self.trial, now=NOW, full_trial=True)
        ms.run_scout("k", c, [], probe_fn=lambda k, m: {"ok": False, "reason": "404"}, trial_fn=self.trial, now=NOW, full_trial=False)
        self.assertNotIn("gemini-4-hydrogen", utils.resolve_model_order(c))


class Scout(unittest.TestCase):
    def passing_trial(self, k, m): return {"ok": True, "reason": "ok", "checks": {"desk_words": 400}}
    def test_probe_only_run_never_runs_the_expensive_trial(self):
        c = cfg()
        def no_trial(k, m): raise AssertionError("the full trial must not run on a probe-only scout")
        ms.run_scout("k", c, ["gemini-3.7-flash"], probe_fn=lambda k, m: {"ok": True, "reason": "ok"},
                     trial_fn=no_trial, now=NOW, full_trial=False)
        self.assertNotIn("gemini-3.7-flash", c["qualified"])
    def test_qualifies_and_leads(self):
        c = cfg()
        changed = ms.run_scout("k", c, ["gemini-3.7-flash", "gemini-3.5-flash"],
                               probe_fn=lambda k, m: {"ok": True, "reason": "ok"},
                               trial_fn=self.passing_trial, now=NOW)
        self.assertTrue(changed)
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-3.7-flash")
        self.assertEqual(c["order"][-1], "gemini-2.5-flash-lite")  # baseline stays as the safety net
        self.assertNotIn("gemini-3.5-flash", c["qualified"])         # older than the winner: not tested after it
        self.assertEqual(c["available"], [])
    def test_probe_failure_rejects_and_next_candidate_tried(self):
        c = cfg()
        seen = []
        def probe_fn(k, m):
            seen.append(m); return {"ok": m != "gemini-3.8-flash", "reason": "429: no free-tier quota"}
        ms.run_scout("k", c, ["gemini-3.8-flash", "gemini-3.7-flash"], probe_fn=probe_fn,
                     trial_fn=self.passing_trial, now=NOW)
        self.assertIn("gemini-3.8-flash", c["rejected"])
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-3.7-flash")
    def test_quality_failure_rejects_with_long_cooldown(self):
        c = cfg()
        ms.run_scout("k", c, ["gemini-3.7-flash"], probe_fn=lambda k, m: {"ok": True, "reason": "ok"},
                     trial_fn=lambda k, m: {"ok": False, "reason": "quality: desk_words 90 < 250", "checks": {}}, now=NOW)
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-3.5-flash")
        self.assertIn("quality", c["rejected"]["gemini-3.7-flash"]["reason"])
        self.assertEqual(c["rejected"]["gemini-3.7-flash"]["retry_after"], "2026-12-11T00:00:00Z")
    def test_leader_demoted_when_it_stops_working(self):
        c = cfg(qualified={"gemini-3.7-flash": {"at": "x"}})
        ms.run_scout("k", c, [], probe_fn=lambda k, m: {"ok": False, "reason": "429"}, trial_fn=self.passing_trial, now=NOW)
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-3.5-flash")
        self.assertIn("gemini-3.7-flash", c["rejected"])
    def test_no_candidates_no_calls(self):
        c = cfg(); calls = []
        ms.run_scout("k", c, ["gemini-2.5-flash"], probe_fn=lambda k, m: calls.append(m), trial_fn=self.passing_trial, now=NOW)
        self.assertEqual(calls, [])
    def test_pinned_overrides_but_only_proven(self):
        c = cfg(qualified={"gemini-3.7-flash": {}}, mode="pinned", pinned="gemini-2.5-flash-lite")
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-2.5-flash-lite")
        c["pinned"] = "gemini-9-unproven"
        self.assertEqual(utils.resolve_model_order(c)[0], "gemini-3.7-flash")


DESK = " ".join(["Most executives will read this as a procurement question, and that is the first mistake."] * 4 +
                ["The people who should be in the room are legal counsel and the chief risk officer, because the exposure is contractual."] * 8 +
                ["A practical test for this month is to ask who signs off when a vendor changes its model under you."] * 6)
GOOD_ISSUE = f"""HEADLINE
Canadian Firms Face New AI Contract Questions This Month

INTRODUCTION
Three things happened in October that change how Canadian leaders buy AI. Vendors moved faster than procurement. Regulators started asking harder questions.

EXECUTIVE SUMMARY
1. Vendor model changes now carry contract risk for Canadian firms.
2. Ottawa money is flowing to domestic compute, with strings attached.
3. Adoption is rising faster in mid-market firms than in large banks.

KEY AI DEVELOPMENTS
October 3: Google — Released a new enterprise model tier for Workspace customers. Canadian financial firms can deploy it inside existing contracts. STRATEGIC READ: Most firms route this to IT, yet it is a data residency question for Legal and Risk to own. The firms that act first get leverage in renewals. IMPORTANCE: High. HORIZON: Now. ATTENTION: Yes. Source: Reuters | Google adds enterprise model tier for Workspace
October 9: Microsoft — Announced agent controls inside its copilot admin console. Canadian retailers gain audit logs for agent actions. STRATEGIC READ: Governance teams finally get a lever, but only if someone is told it exists. Expect most firms to miss it for a quarter. IMPORTANCE: Medium. HORIZON: 3 Months. ATTENTION: Yes. Source: The Verge | Microsoft ships agent controls for copilot
October 14: OpenAI — Cut API pricing for its mid-tier model by thirty percent. Canadian startups see lower inference costs immediately. STRATEGIC READ: Cheaper calls tempt teams to scale pilots without governance. The cost saving is real; the control gap is the risk. IMPORTANCE: Medium. HORIZON: Now. ATTENTION: Monitor. Source: Bloomberg | OpenAI lowers API prices again
October 18: Anthropic — Opened a Toronto office for enterprise support teams.
October 22: Cohere — Released a private deployment option for regulated industries.
October 27: Mistral — Published an open-weight model aimed at European banks.

CANADIAN SPOTLIGHT
Government of Canada: Announced a new fund for sovereign compute access for small firms. Mid-market manufacturers can apply from January. Source: ISED | Sovereign compute access fund opens
Royal Bank of Canada: Expanded its internal assistant to all branch staff. Frontline advisers get faster answers on policy questions. Source: Globe and Mail | RBC expands AI assistant to branches
Shopify: Released new merchant tools built on agent workflows. Canadian retailers can automate returns handling. Source: Shopify | Shopify launches agent workflow tools

FROM ROBERTS DESK
{DESK}

STRATEGIC ACTIONS FOR THIS MONTH
1. Audit every vendor contract for model change clauses before renewal. OWNER: General Counsel — because the risk is contractual, not technical, and the CIO will not read the fine print. PRIORITY: High. EFFORT: Medium. IMPACT: High.
2. Ask procurement for a list of AI features switched on by default across all suites. OWNER: Chief Risk Officer — because exposure sits in risk registers, not in IT tickets. PRIORITY: High. EFFORT: Small. IMPACT: Medium.
3. Brief the board audit committee on the sovereign compute fund deadline. OWNER: CFO — because the money has an application window and a matching cost. PRIORITY: Medium. EFFORT: Small. IMPACT: Medium.
4. Pilot agent audit logs with one governed workflow before expanding. OWNER: Head of Data Governance — because logging only matters if someone reads it. PRIORITY: Medium. EFFORT: Medium. IMPACT: Medium.
5. Set a price review trigger for the OpenAI pricing change. OWNER: VP Operations — because the saving lands in operating budgets. PRIORITY: Low. EFFORT: Small. IMPACT: Low.

ADOPTION SNAPSHOT
30% of Canadian businesses have adopted AI in at least one function. Source: BDC, 2025.
46% of employed Canadians say AI has impacted their career trajectory. Source: Borderless AI, 2026.
Global: 70% of organizations have an AI strategy in place. Source: McKinsey, 2025.
12% of small firms report a formal AI policy. Source: CIRA, 2025.
21% of Canadian firms plan to raise AI spending next year. Source: Deloitte Canada, 2025.

LOOKING AHEAD: THREE PREDICTIONS
One month: Expect at least one large vendor to announce a contract term change tied to model updates.
Six months: Mid-market firms will outpace banks in agent deployments because their approval paths are shorter.
One year: A Canadian regulator will publish expectations for vendor model change notices.

ONE QUESTION FOR YOUR LEADERSHIP TEAM
Who in your organization is told, in writing, when a vendor changes the model behind a tool you rely on?
"""

class Quality(unittest.TestCase):
    def test_well_formed_issue_passes(self):
        passed, checks, failures = ms.score_issue(GOOD_ISSUE)
        self.assertTrue(passed, (checks, failures))
    def test_thin_desk_and_truncation_fail(self):
        thin = GOOD_ISSUE.replace(DESK, 'Too short.')
        passed, checks, failures = ms.score_issue(thin)
        self.assertFalse(passed); self.assertTrue(any('desk_words' in f for f in failures))
        truncated = GOOD_ISSUE.split('STRATEGIC ACTIONS FOR THIS MONTH')[0]
        self.assertFalse(ms.score_issue(truncated)[0])

    def test_empty_issue_fails(self):
        passed, checks, failures = ms.score_issue("just some text without sections")
        self.assertFalse(passed); self.assertTrue(failures)
class FullTrialGap(unittest.TestCase):
    """A full trial costs about one issue: never twice inside the gap (run 53240137937 was a duplicate)."""

    def test_recent_trial_blocks(self):
        c = cfg(scout={"last_full_trial": "2026-11-10T23:00:00Z"})
        blocked, when = ms.full_trial_too_soon(c, NOW)
        self.assertTrue(blocked)
        self.assertEqual(ms.iso(when), "2026-11-10T23:00:00Z")

    def test_old_trial_does_not_block(self):
        c = cfg(scout={"last_full_trial": "2026-11-10T00:00:00Z"})
        self.assertFalse(ms.full_trial_too_soon(c, NOW)[0])

    def test_probe_only_run_never_blocks(self):
        c = cfg(scout={"last_run": "2026-11-10T23:00:00Z"})
        self.assertFalse(ms.full_trial_too_soon(c, NOW)[0])

    def test_guard_stops_before_any_request(self):
        calls = []
        def probe_fn(*a, **k):
            calls.append(a); return {"ok": True}
        c = cfg(scout={"last_full_trial": "2026-11-10T23:30:00Z"})
        changed = ms.run_scout("k", c, discovered=[], probe_fn=probe_fn, full_trial=True, now=NOW)
        self.assertFalse(changed)
        self.assertEqual(calls, [])

    def test_full_trial_is_recorded(self):
        c = cfg()
        def probe_fn(*a, **k): return {"ok": True}
        def trial_fn(*a, **k): return {"ok": True, "checks": {}}
        ms.run_scout("k", c, discovered=["gemini-3.9-flash"], probe_fn=probe_fn, trial_fn=trial_fn,
                     full_trial=True, now=NOW)
        self.assertEqual(c["scout"]["last_full_trial"], ms.iso(NOW))


class ScoutMerge(unittest.TestCase):
    """A trial that finishes while main moved must still be recorded, without touching the leader."""

    def test_leader_comes_from_main_and_findings_are_added(self):
        import merge_json_conflict as smp
        remote = {"mode": "pinned", "pinned": "gemini-3.5-flash", "order": ["gemini-3.5-flash"],
                  "qualified": {}, "rejected": {}, "limits": {"gemini-3.5-flash": 200},
                  "scout": {"log": ["a"], "last_run": "2026-11-11T00:00:00Z"}}
        local = {"mode": "auto", "pinned": "", "order": ["gemini-4-x"],
                 "qualified": {"gemini-4-x": {"at": "2026-11-11T01:00:00Z"}},
                 "rejected": {"gemini-3.9-flash": {"reason": "429"}},
                 "scout": {"log": ["a", "b"], "last_run": "2026-11-11T01:00:00Z",
                           "last_full_trial": "2026-11-11T01:00:00Z"}}
        merged = smp.merge_config(remote, local)
        self.assertEqual(merged["mode"], "pinned")
        self.assertEqual(merged["pinned"], "gemini-3.5-flash")
        self.assertEqual(merged["order"], ["gemini-3.5-flash"])
        self.assertIn("gemini-4-x", merged["qualified"])
        self.assertIn("gemini-3.9-flash", merged["rejected"])
        self.assertEqual(merged["scout"]["log"], ["a", "b"])
        self.assertEqual(merged["scout"]["last_run"], "2026-11-11T01:00:00Z")
        self.assertEqual(merged["scout"]["last_full_trial"], "2026-11-11T01:00:00Z")
        self.assertEqual(merged["limits"]["gemini-3.5-flash"], 200)

    def test_main_verdict_on_a_model_is_not_overwritten(self):
        import merge_json_conflict as smp
        remote = {"qualified": {}, "rejected": {"gemini-3.8-flash": {"reason": "quality"}}}
        local = {"qualified": {"gemini-3.8-flash": {"at": "2026-11-11T01:00:00Z"}}, "rejected": {}}
        merged = smp.merge_config(remote, local)
        self.assertIn("gemini-3.8-flash", merged["rejected"])
        self.assertNotIn("gemini-3.8-flash", merged["qualified"])

    def test_usage_keeps_the_larger_count(self):
        import merge_json_conflict as smp
        merged = smp.merge_usage({"2026-11-11": {"requests": 5, "tokens": 100}},
                                 {"2026-11-11": {"requests": 3, "tokens": 200}})
        self.assertEqual(merged["2026-11-11"]["requests"], 5)
        self.assertEqual(merged["2026-11-11"]["tokens"], 200)



if __name__ == "__main__":
    unittest.main(verbosity=1)
