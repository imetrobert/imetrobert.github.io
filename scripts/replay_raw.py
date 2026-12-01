#!/usr/bin/env python3
"""
replay_raw.py - re-render the staged draft from the model's SAVED raw answer, with zero Gemini requests.

Why it exists: Gemini's free tier allows only about 20 requests a day per model. When the draft has a
bug that lives in OUR code (parsing, filters, rendering, wording of a section title), asking Gemini for a
new issue wastes quota and gives a different issue. Every generation now saves the model's raw answer in
blog/staging/last-raw-output.json. After a code fix, replay it: same content, new code, no quota used.

    python3 scripts/replay_raw.py --dry-run     # parse + render + audit, write nothing
    python3 scripts/replay_raw.py               # replace the staged draft with the re-rendered one
    python3 scripts/replay_raw.py --github-output "$GITHUB_OUTPUT"   # used by replay-draft.yml

It cannot fix a bad ANSWER (wrong facts, too few stories): that needs a regenerate.
NOTE: the render sequence below mirrors scripts/generate-blog.py main(); change both together.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)

RAW_PATH = os.path.join("blog", "staging", "last-raw-output.json")
STAGING = os.path.join("blog", "staging")


def save_raw(content, coverage_month="", topic="", output="staging"):
    """Called by generate-blog.py right after Gemini answers, before any parsing can fail."""
    os.makedirs(STAGING, exist_ok=True)
    with open(RAW_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "coverage_month": coverage_month or "",
            "topic": (topic or "")[:500],
            "output": output,
            "content": content,
        }, f, indent=1)
        f.write("\n")


def load_raw():
    with open(RAW_PATH, encoding="utf-8") as f:
        return json.load(f)


def replay(write=True):
    from utils import clean_filename, get_issue_labels
    from parser import extract_title_and_excerpt, log_model_outline
    from renderer import create_html_blog_post
    import audit_issue

    raw = load_raw()
    content = raw["content"]
    coverage_date = None
    if raw.get("coverage_month"):
        coverage_date = datetime.strptime(raw["coverage_month"], "%B %Y")

    log_model_outline(content)
    labels = get_issue_labels(coverage_date)
    title, excerpt = extract_title_and_excerpt(content, labels["issue_month_year"], labels["coverage_month_name"])
    print(f"Title:   {title}")
    html = create_html_blog_post(content, title, excerpt, coverage_date=coverage_date, is_draft=True)

    iso_date = raw["saved_at"][:10]
    filename = f"{iso_date}-{clean_filename(title)}.html"
    out_path = os.path.join(STAGING, filename)
    if not write:
        tmp = os.path.join(STAGING, "_replay_dryrun.html")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(html)
        try:
            print(audit_issue.render(audit_issue.audit(tmp, write=False)))
        finally:
            os.remove(tmp)
        print(f"DRY RUN: would write {filename}")
        return filename, raw

    for name in os.listdir(STAGING):           # one draft at a time: the old one is replaced
        if name.endswith(".html") and name[:2] == "20" and name != filename:
            os.remove(os.path.join(STAGING, name))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    note = f"REPLAYED from the saved raw answer of {raw['saved_at']} (no Gemini request)"
    prev = []
    try:
        prev = json.load(open(os.path.join(STAGING, "issue-audit.json"), encoding="utf-8")).get("run_flags", [])
    except Exception:
        pass
    print(audit_issue.render(audit_issue.audit(out_path, run_lines=prev + [note])))
    print(f"Saved: {out_path}")
    return filename, raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--github-output")
    args = ap.parse_args()
    if not os.path.exists(RAW_PATH):
        print("REPLAY: no saved raw answer yet. It is saved by the next generation (monthly run or Regenerate).")
        return 1
    import runlog
    try:
        filename, raw = replay(write=not args.dry_run)
    except Exception as e:
        import traceback
        traceback.print_exc()
        runlog.fail("replay", runlog.classify(e), str(e))
        return 1
    if not args.dry_run:
        runlog.ok("replay", f"re-rendered {filename} from saved raw answer", month=raw.get("coverage_month", ""))
        if args.github_output:
            with open(args.github_output, "a") as f:
                f.write(f"staging_filename={filename}\ncoverage_month={raw.get('coverage_month') or datetime.now().strftime('%B %Y')}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
