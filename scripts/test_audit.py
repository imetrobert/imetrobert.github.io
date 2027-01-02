"""Issue audit: each real defect from the 2026-12-01 draft must be caught, a good page must pass."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import audit_issue as A
import renderer as R
import parser as P
import utils as U


def page(title="Claude Pro can now work inside Excel files", summary="OpenAI adds an accounting plugin for bookkeepers today",
         faq="30% of firms use AI", brand="AI With Robert for Business", extra="", spot=3, dev=4):
    devs = "".join('<div class="dev-body">X</div>' for _ in range(dev))
    spots = "".join('<div class="spot-body">Y</div>' for _ in range(spot))
    desk = "word " * 120
    return (f"<html><body><h1>{title}</h1><p>{brand}</p>"
            f"<h2>This Month in Three Lines</h2><ul><li>{summary}</li></ul>"
            f"<h2>New in Your AI Subscription</h2><p>OpenAI plugin Top change</p>{devs}"
            f"<h2>The Canadian Angle</h2><div class=\"spot-list\">{spots}</div>"
            f"<h2>From Robert's Desk</h2><p>{desk}</p><h2>Worth Trying This Month</h2>"
            f"<p>{faq}</p><p>One question for your business</p><a>feasibility check</a>{extra}</body></html>")


def codes(p):
    return {f["code"] for f in A.page_findings(p)}


class Audit(unittest.TestCase):
    def test_good_page_is_clean(self):
        self.assertEqual(codes(page()), set())

    def test_generic_title(self):
        self.assertIn("GENERIC_TITLE", codes(page(title="AI With Robert for Business: The Briefing — December 2026")))

    def test_old_brand_casing(self):
        self.assertIn("BRAND_CASING", codes(page(brand="AI with Robert for Business")))

    def test_summary_names_company_with_no_item(self):
        self.assertIn("SUMMARY_MISMATCH", codes(page(summary="Agentic shopping on Shopify means stores must adapt now")))

    def test_garbled_faq_number(self):
        self.assertIn("FAQ_GARBLED", codes(page(faq="24% m ore productive than those that don't")))

    def test_thin_sections(self):
        c = codes(page(spot=2, dev=3))
        self.assertIn("FEW_SPOTLIGHT", c)
        self.assertIn("FEW_DEVELOPMENTS", c)

    def test_suspect_plan_and_raw_header(self):
        c = codes(page(extra="<p>ChatGPT Ultra</p><p>ONE QUESTION FOR YOUR LEADERSHIP TEAM</p>"))
        self.assertIn("PLAN_NAME_UNCHECKED", c)
        self.assertIn("RAW_HEADER", c)

    def test_verdict_and_flags(self):
        self.assertEqual(A.verdict([]), "OK")
        self.assertEqual(A.verdict([{"level": "REVIEW"}]), "REVIEW")
        self.assertEqual(A.verdict([{"level": "REVIEW"}, {"level": "BLOCK"}]), "BLOCK")
        flags = A.flag_lines(["noise", "  source-quality: dropping 'Shopify'", "  source-quality: dropping 'Shopify'", "TITLE NOT REPORTED: x"])
        self.assertEqual(len(flags), 2)


class Fixes(unittest.TestCase):
    def test_adoption_number_does_not_swallow_word(self):
        r = P.parse_adoption_stats("SMEs using generative AI are 24% more productive than those that dont. Source: BDC.")
        self.assertEqual(r[0]["stat_number"], "24%")

    def test_adoption_million_still_works(self):
        r = P.parse_adoption_stats("40 million Canadians used a chatbot in 2026. Source: StatCan.")
        self.assertIn("million", r[0]["stat_number"])

    def test_summary_line_for_dropped_story_removed(self):
        pts = ["Agentic shopping on Shopify means stores must adapt", "OpenAI accounting plugin saves bookkeepers hours"]
        out = R.drop_summary_for_removed_stories(pts, [{"company": "OpenAI"}], ["Shopify"])
        self.assertEqual(out, [pts[1]])

    def test_summary_untouched_when_nothing_dropped(self):
        pts = ["a long enough summary line number one here"]
        self.assertEqual(R.drop_summary_for_removed_stories(pts, [], []), pts)


class BankNames(unittest.TestCase):
    """A commercial bank carrying the central bank's name is not the Bank of Canada (2027-01-01).

    "Royal Bank of Canada" and "National Bank of Canada" contain "bank of canada", so the
    official-body tests used to classify them as the central bank and the attribution rules
    dropped their stories. The December 2026 issue lost its Royal Bank Spotlight item that way.
    """

    def test_commercial_banks_are_not_official(self):
        for name in ("Royal Bank of Canada", "National Bank of Canada", "RBC", "National Bank",
                     "Laurentian Bank of Canada", "Canadian Western Bank"):
            self.assertFalse(U.is_government_entity(name), name)
            self.assertFalse(U.is_official_body(name), name)
            self.assertFalse(U.is_official_publisher(name), name)
            self.assertFalse(U.is_recognised_publication(name), name)

    def test_the_central_bank_still_counts(self):
        for name in ("Bank of Canada", "the Bank of Canada held rates today"):
            self.assertTrue(U.is_government_entity(name), name)
            self.assertTrue(U.is_official_body(name), name)
        self.assertTrue(U.is_official_publisher("bankofcanada.ca"))
        self.assertTrue(U.is_recognised_publication("Bank of Canada"))


if __name__ == "__main__":
    unittest.main()
