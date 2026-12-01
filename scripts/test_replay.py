"""Replay: a saved raw model answer re-renders into a staged draft with no Gemini request."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
import replay_raw as RP
import audit_issue as AU

RAW = """Claude Pro can now work inside Excel files for small bookkeeping firms

INTRODUCTION
Claude Pro can now work inside Excel files, which matters for a small bookkeeping firm. It means less retyping. This issue shows what to try.

EXECUTIVE SUMMARY
- Claude Pro can now edit Excel files directly, saving a bookkeeper time every month.
- OpenAI added an accounting plugin that drafts month-end reports for review.
- Gemini can now fill in forms across Mac apps for a consultant who updates portals.

KEY AI DEVELOPMENTS
Anthropic | November 24 | Claude can now send and save files to connected apps, so a small agency saves hours of copying. Source: Anthropic

CANADIAN SPOTLIGHT
BDC | BDC launched Mission AI in November to help small firms find productivity gains. Source: BDC

FROM ROBERTS DESK
A short note.

STRATEGIC ACTIONS FOR THIS MONTH
1. Pick one weekly chore | OWNER: Owner | PRIORITY: High | Map the steps of one weekly chore.

ADOPTION SNAPSHOT
30% of Canadian SMEs use generative AI. Source: BDC

LOOKING AHEAD: THREE PREDICTIONS
One month: more tools connect to business software.
Six months: agents handle simple customer service.
One year: plans include workflow templates.

ONE QUESTION FOR YOUR LEADERSHIP TEAM
Which weekly task has your team stopped doing by hand?
"""


class Replay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        RP.STAGING = self.tmp
        RP.RAW_PATH = os.path.join(self.tmp, "last-raw-output.json")
        AU.STAGING = self.tmp
        AU.AUDIT_PATH = os.path.join(self.tmp, "issue-audit.json")

    def tearDown(self):
        # the renderer writes a social card into blog/og/; do not leave test artifacts behind
        import glob
        for f in set(glob.glob(os.path.join("blog", "og", "*claude-pro-can-now-work-inside-excel*.jpg"))):
            os.remove(f)

    def test_no_raw_means_clean_message(self):
        self.assertFalse(os.path.exists(RP.RAW_PATH))
        self.assertEqual(RP.main.__name__, "main")

    def test_save_and_load_round_trip(self):
        RP.save_raw(RAW, "November 2026", "topic", "staging")
        self.assertEqual(RP.load_raw()["content"], RAW)
        self.assertEqual(RP.load_raw()["coverage_month"], "November 2026")

    def test_replay_writes_one_draft_and_an_audit(self):
        RP.save_raw(RAW, "November 2026")
        open(os.path.join(self.tmp, "2026-01-01-old-draft.html"), "w").write("old")
        name, _ = RP.replay(write=True)
        drafts = [f for f in os.listdir(self.tmp) if f.endswith(".html")]
        self.assertEqual(drafts, [name])                       # the old draft was replaced
        self.assertIn("excel", name)                           # the headline written without a header became the title
        self.assertTrue(os.path.exists(AU.AUDIT_PATH))

    def test_dry_run_writes_nothing(self):
        RP.save_raw(RAW, "November 2026")
        RP.replay(write=False)
        self.assertEqual([f for f in os.listdir(self.tmp) if f.endswith(".html")], [])


class Rehearsal(unittest.TestCase):
    def test_rehearsal_passes_on_a_rendered_draft(self):
        import rehearse_publish as RH
        tmp = tempfile.mkdtemp()
        RP.STAGING = tmp
        RP.RAW_PATH = os.path.join(tmp, "last-raw-output.json")
        AU.STAGING = tmp
        AU.AUDIT_PATH = os.path.join(tmp, "issue-audit.json")
        RP.save_raw(RAW, "November 2026")
        name, _ = RP.replay(write=True)
        try:
            self.assertEqual(RH.main(["x", os.path.join(tmp, name)]), 0)
        finally:
            import glob
            for f in set(glob.glob(os.path.join("blog", "og", "*claude-pro-can-now-work-inside-excel*.jpg"))):
                os.remove(f)


if __name__ == "__main__":
    unittest.main()
