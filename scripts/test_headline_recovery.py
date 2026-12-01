"""Headline recovery: a headline written without the HEADLINE header is still used."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import parser as P

BODY = "INTRODUCTION\nSentence one.\nEXECUTIVE SUMMARY\nSummary text.\n"


class HeadlineRecovery(unittest.TestCase):
    def test_bare_headline_line_is_recovered(self):
        s = P.parse_sections("Claude Pro can now work inside Excel files for small firms\n\n" + BODY)
        self.assertIn("Excel", s["HEADLINE"])
        self.assertEqual(s["INTRODUCTION"], "Sentence one.")

    def test_normal_headline_untouched(self):
        s = P.parse_sections("HEADLINE\nChatGPT adds shared projects for small teams\n" + BODY)
        self.assertIn("shared projects", s["HEADLINE"])

    def test_paragraph_preamble_is_not_a_headline(self):
        s = P.parse_sections("Here is the issue.\nIt covers many things.\n" + BODY)
        self.assertEqual(s["HEADLINE"], "")

    def test_no_preamble_means_no_headline(self):
        self.assertEqual(P.parse_sections(BODY)["HEADLINE"], "")


if __name__ == "__main__":
    unittest.main()
