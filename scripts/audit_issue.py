#!/usr/bin/env python3
"""
audit_issue.py - checks a staged (or published) issue and says in plain words what to fix.

Why it exists: on 2026-12-01 a run reported SUCCESS while its draft had a generic title, a summary line
about a story that had been dropped, and a garbled FAQ answer. Nothing flagged them in one place. This
file is that place. generate-blog.py runs it after every generation and saves blog/staging/issue-audit.json,
which is committed with the draft. The preview page shows the verdict, diagnose.py prints it, and a chat
with little context can read this one small file instead of an Actions log.

Usage:
    python3 scripts/audit_issue.py                 # newest staged issue
    python3 scripts/audit_issue.py path/to/post.html
Exit code is always 0: it advises, it never blocks a run.
"""
import json
import os
import re
import sys
import html as _html
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STAGING = os.path.join("blog", "staging")
AUDIT_PATH = os.path.join(STAGING, "issue-audit.json")

# Log lines worth keeping from a generation run (the rest is noise for a troubleshooting chat).
FLAG_PATTERN = re.compile(
    r"(WARNING|NOTE:|SPOTLIGHT BRANDS|TITLE NOT REPORTED|TITLE MISMATCH|ALL FIRST-PARTY|WEAK SOURCING|"
    r"UNRECOGNISED SOURCES|source-quality|attribution:|future-date|DUPLICATE ISSUE|PROMPT ECHO|EMPTY HEADLINE|"
    r"HEADLINE RECOVERED|headline missing|summary-consistency|BELL CHECK|LEADER REFUSED|LEADER UNUSABLE|"
    r"QUOTA|UNGROUNDED|FAILED|PLAN RESEARCH RESULT|SOURCING:|Parsed:)")

# code: (level, what happened, what to do). level: BLOCK = do not approve as is, REVIEW = look first.
RULES = {
    "GENERIC_TITLE": ("BLOCK", "The title has no topic (it is just the issue name and month).",
                      "FIRST read the first 10 lines of blog/staging/last-raw-output.json (field content). If the model DID write a headline line "
                      "(with or without the word HEADLINE), the fault is OUR code: fix scripts/parser.py (parse_sections / _clean_headline), run "
                      "python3 -W ignore scripts/test_headline_recovery.py, then Actions > Replay draft (no quota). Only if the answer has no headline "
                      "at all, press Regenerate once after 3 am Eastern."),
    "BRAND_CASING": ("BLOCK", "The old lowercase brand 'AI with Robert for Business' is in the draft.",
                     "Regenerate. The brand is BRAND in scripts/utils.py (capital W)."),
    "FEW_DEVELOPMENTS": ("REVIEW", "Fewer than 4 'New in Your AI Subscription' items survived the source filters.",
                         "Regenerate (research is cached, so it is cheap) or accept a thin issue. Do not lower the source rules."),
    "FEW_SPOTLIGHT": ("REVIEW", "Fewer than 3 Canadian Spotlight items.",
                      "Regenerate with a comment such as: add one household-name Canadian business example."),
    "SUMMARY_MISMATCH": ("REVIEW", "A 'This Month in Three Lines' line names a company that has no item below it.",
                         "Regenerate, or check summary_points handling in renderer.drop_summary_for_removed_stories."),
    "FAQ_GARBLED": ("REVIEW", "An FAQ answer has a cut-off number or word (for example '24% m').",
                    "Check parser.parse_adoption_stats number regex and renderer.faq_join."),
    "RAW_HEADER": ("BLOCK", "A raw ALL-CAPS section header appears inside the page text.",
                   "The model wrote the issue twice or ran a header into text. Regenerate; see 'The model sometimes writes the issue twice' in docs/blog-pipeline.md."),
    "EMOJI": ("BLOCK", "An emoji is on a visitor-facing page.",
              "Visitor pages use the inline SVG sprite only. Find the emoji in the draft and in renderer.py."),
    "NEGATIVE_BELL": ("BLOCK", "A sentence mentions Bell next to a negative word. Policy: no negative Bell stories.",
                      "Regenerate, or redraft the section containing it. Rule lives in _EDITORIAL_PREAMBLE in gemini.py."),
    "NO_CTA": ("REVIEW", "The feasibility-check call to action is missing.",
               "Check utils.feasibility_cta_html and that renderer still appends it."),
    "EMPTY_DESK": ("REVIEW", "From Robert's Desk is empty or very short.",
                   "Use the redraft box on the preview page for that section."),
    "LONG_HEADLINE": ("REVIEW", "The headline is over 90 characters, so search results and LinkedIn cut it off.",
                      "Optional: Regenerate with a comment asking for a shorter headline (under 80 characters)."),
    "NO_QUESTION": ("REVIEW", "The closing question is missing.",
                    "Regenerate; check parse_question."),
    "PLAN_NAME_UNCHECKED": ("REVIEW", "A plan name that may not exist is mentioned (for example 'ChatGPT Ultra').",
                            "Open the vendor's release note and confirm the plan name before approving; edit by redraft or regenerate."),
}

# Plan names to double check by hand. Not proof of an error, only a prompt to look.
# Claude Ultra is REAL (Max 20x was renamed Ultra on 2026-10-30), so it is not listed. Add a name here only when it is unverified.
SUSPECT_PLANS = ["chatgpt ultra", "gemini ultra plan"]


def _text_of(page):
    page = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    page = re.sub(r"<(br|/p|/h\d|/li|/div)[^>]*>", "\n", page)
    return _html.unescape(re.sub(r"<[^>]+>", " ", page))


def page_findings(page):
    """Checks that need only the finished HTML. Returns a list of {code, level, what, fix, detail}."""
    out = []

    def add(code, detail=""):
        level, what, fix = RULES[code]
        out.append({"code": code, "level": level, "what": what, "fix": fix, "detail": detail[:200]})

    text = _text_of(page)
    m = re.search(r"<h1[^>]*>(.*?)</h1>", page, flags=re.S)
    h1 = _html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
    if re.search(r"The Briefing\s*[—-]\s*\w+ \d{4}\s*$", h1) or not h1:
        add("GENERIC_TITLE", h1)
    if len(h1) > 90:
        add("LONG_HEADLINE", f"{len(h1)} characters")
    if re.search(r"AI with Robert for Business", page):
        add("BRAND_CASING")
    # dev-body / spot-body exist for every item; dev-company / spot-org are missing when the model gave no name.
    n_dev = len(re.findall(r'class="dev-body"', page))
    if n_dev < 4:
        add("FEW_DEVELOPMENTS", f"{n_dev} developments")
    n_spot = len(re.findall(r'class="spot-body"', page))
    if "spot-list" in page and n_spot < 3:
        add("FEW_SPOTLIGHT", f"{n_spot} spotlight items")
    # Summary lines should not name a company the issue never covers.
    summ = re.search(r"This Month (?:in Three Lines|at a Glance)(.*?)New in Your AI Subscription", text, flags=re.S)
    if summ:
        body = text.split("New in Your AI Subscription", 1)[1].lower()
        for line in [l for l in summ.group(1).split("\n") if len(l.strip()) > 25]:
            for name in re.findall(r"\b(Shopify|OpenAI|ChatGPT|Anthropic|Claude|Google|Gemini|Microsoft|Copilot|Meta|Amazon|Apple|Salesforce|Canva|Zoom|Slack|Notion)\b", line):
                if name.lower() not in body:
                    add("SUMMARY_MISMATCH", f"{name}: {line.strip()[:120]}")
                    break
    if re.search(r"\b\d+(?:\.\d+)?%\s+[a-zA-Z]\s", text):
        add("FAQ_GARBLED", re.search(r"\b\d+(?:\.\d+)?%\s+[a-zA-Z]\s.{0,40}", text).group(0))
    if re.search(r"\b(KEY AI DEVELOPMENTS|CANADIAN SPOTLIGHT|FROM ROBERTS DESK|ONE QUESTION FOR YOUR|EXECUTIVE SUMMARY|ADOPTION SNAPSHOT)\b", text):
        add("RAW_HEADER")
    if re.search("[\U0001F300-\U0001FAFF☀-➿]", re.sub(r"<script.*?</script>", "", page, flags=re.S)):
        add("EMOJI")
    try:
        from utils import negative_bell_sentences
        bad = negative_bell_sentences(text)
        if bad:
            add("NEGATIVE_BELL", bad[0])
    except Exception:
        pass
    if "feasibility" not in page.lower():
        add("NO_CTA")
    desk = text.split("From Robert's Desk", 1)
    if len(desk) < 2 or len(desk[1].split("Worth Trying")[0].split()) < 80:
        add("EMPTY_DESK")
    if "One question for your business" not in text:
        add("NO_QUESTION")
    low = text.lower()
    for plan in SUSPECT_PLANS:
        if plan in low:
            add("PLAN_NAME_UNCHECKED", plan)
    return out


def flag_lines(log_lines):
    seen, keep = set(), []
    for line in log_lines:
        line = line.rstrip()
        if FLAG_PATTERN.search(line) and line not in seen:
            seen.add(line)
            keep.append(line[:300])
    return keep[-40:]


def verdict(findings):
    if any(f["level"] == "BLOCK" for f in findings):
        return "BLOCK"
    return "REVIEW" if findings else "OK"


def newest_staged():
    if not os.path.isdir(STAGING):
        return None
    files = [os.path.join(STAGING, f) for f in os.listdir(STAGING)
             if f.endswith(".html") and f[:2] == "20" and not f.startswith("preview")]
    return max(files, key=os.path.getmtime) if files else None


def audit(path, run_lines=None, write=None):
    page = open(path, encoding="utf-8").read()
    if write is None:   # only a draft in blog/staging/ updates the saved audit (tests audit temporary copies)
        write = os.path.abspath(os.path.dirname(path)) == os.path.abspath(STAGING)
    findings = page_findings(page)
    if run_lines is None:      # e.g. after a redraft: keep the generation flags already saved for this file
        try:
            old = json.load(open(AUDIT_PATH, encoding="utf-8"))
            run_lines = old.get("run_flags", []) if old.get("file") == os.path.basename(path) else []
        except Exception:
            run_lines = []
    result = {
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "file": os.path.basename(path),
        "verdict": verdict(findings),
        "findings": findings,
        "run_flags": flag_lines(run_lines or []),
    }
    if write:
        os.makedirs(STAGING, exist_ok=True)
        with open(AUDIT_PATH, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
    return result


def render(result):
    lines = [f"ISSUE AUDIT: {result['verdict']}  ({result['file']})"]
    for f in result["findings"]:
        lines.append(f"  [{f['level']}] {f['code']}: {f['what']}")
        if f.get("detail"):
            lines.append(f"      seen: {f['detail']}")
        lines.append(f"      fix: {f['fix']}")
    if not result["findings"]:
        lines.append("  No problems found by the page checks.")
    if result.get("run_flags"):
        lines.append("  Flags from the generation run:")
        lines += [f"    {l}" for l in result["run_flags"]]
    return "\n".join(lines)


def main(argv):
    path = argv[1] if len(argv) > 1 else newest_staged()
    if not path or not os.path.exists(path):
        print("ISSUE AUDIT: nothing staged to check.")
        return 0
    print(render(audit(path, write=len(argv) <= 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
