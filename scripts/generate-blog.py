"""
generate-blog.py
Entry point for the monthly blog generator.
Imports from modular scripts: gemini, parser, renderer, blog_index, utils.
"""

import argparse
import os
import sys
import time
from datetime import datetime

# Ensure the scripts/ directory is on the path so sibling modules resolve
# correctly whether this file is run directly or via GitHub Actions.
_here = os.path.dirname(os.path.abspath(__file__))
_scripts = os.path.join(os.getcwd(), 'scripts')
sys.path.insert(0, _here)
sys.path.insert(0, _scripts)

from utils import clean_filename, get_issue_labels
from gemini import generate_blog_with_gemini
from parser import extract_title_and_excerpt, log_model_outline
from renderer import create_html_blog_post
from blog_index import update_blog_index


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic",  help="Custom topic / focus directive (optional)")
    parser.add_argument("--output", default="posts", choices=["staging", "posts"])
    parser.add_argument(
        "--coverage-month",
        help=(
            "Override which month this report is ABOUT, format 'Month YYYY' "
            "e.g. 'June 2026'. Use this when re-running a previous month's "
            "report after the calendar has rolled over (e.g. regenerating a "
            "June report on July 2nd) so it stays locked to June's news, "
            "labels, and issue number instead of drifting to today's month. "
            "Omit for a normal run — defaults to the current month."
        ),
    )
    args = parser.parse_args()

    print("=== Blog Generator ===")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not set.")
        import runlog
        runlog.fail("monthly" if args.output == "posts" else "regenerate", "NO_API_KEY", "GEMINI_API_KEY not set")
        sys.exit(1)

    coverage_date = None
    if args.coverage_month:
        try:
            coverage_date = datetime.strptime(args.coverage_month, "%B %Y")
            print(f"Coverage month override: {args.coverage_month} (regenerating a past report)")
        except ValueError:
            print(f"WARNING: Could not parse --coverage-month '{args.coverage_month}' "
                  f"(expected format 'Month YYYY', e.g. 'June 2026'). Using current month instead.")

    # Keep every printed line so audit_issue can save the important flags next to the draft.
    class _Tee:
        def __init__(self, stream):
            self.stream, self.lines = stream, []
        def write(self, text):
            self.lines.extend(text.splitlines())
            return self.stream.write(text)
        def flush(self):
            return self.stream.flush()
        def __getattr__(self, name):
            return getattr(self.stream, name)
    _tee = _Tee(sys.stdout)
    sys.stdout = _tee

    try:
        result = generate_blog_with_gemini(api_key, args.topic, coverage_date=coverage_date)
        try:   # keep the raw answer so a code fix can be replayed with no Gemini request (scripts/replay_raw.py)
            import replay_raw
            replay_raw.save_raw(result["content"], args.coverage_month or "", args.topic or "", args.output)
        except Exception as _e:
            print(f"  (could not save the raw answer: {_e})")
        log_model_outline(result["content"])
        from utils import negative_bell_sentences
        _bell = negative_bell_sentences(result["content"])
        if _bell:
            print("  BELL CHECK: the issue still mentions Bell next to a negative word. Policy is no "
                  "negative Bell stories. Review before approving; these sentences:")
            for _s in _bell:
                print(f"    - {_s}")
        labels = get_issue_labels(coverage_date)
        title, excerpt = extract_title_and_excerpt(
            result["content"], labels["issue_month_year"], labels["coverage_month_name"]
        )

        print(f"Title:   {title}")
        print(f"Excerpt: {excerpt[:80]}...")

        html_content = create_html_blog_post(
            result["content"], title, excerpt,
            coverage_date=coverage_date, is_draft=(args.output != "posts")
        )

        iso_date   = datetime.now().strftime("%Y-%m-%d")
        filename   = f"{iso_date}-{clean_filename(title)}.html"
        output_dir = os.path.join("blog", args.output)
        os.makedirs(output_dir, exist_ok=True)

        out_path = os.path.join(output_dir, filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            f.flush()
            os.fsync(f.fileno())
        print(f"Saved: {out_path}")

        if args.output == "posts":
            latest_path = os.path.join("blog", "posts", "latest.html")
            os.makedirs(os.path.dirname(latest_path), exist_ok=True)
            with open(latest_path, "w", encoding="utf-8") as f:
                f.write(html_content)
                f.flush()
                os.fsync(f.fileno())
            print("Updated latest.html")
        else:
            print("Staging mode — latest.html NOT updated (production unchanged)")

        time.sleep(0.2)

        if args.output == "posts":
            update_blog_index()
            print("Blog index updated.")
        else:
            print("Staging mode — blog/index.html NOT updated (production unchanged)")

        try:
            import audit_issue
            print(audit_issue.render(audit_issue.audit(out_path, run_lines=_tee.lines)))
        except Exception as _e:  # advice only: never fail a run because the audit failed
            print(f"  (issue audit could not run: {_e})")
        print("SUCCESS.")
        import runlog
        runlog.ok("monthly" if args.output == "posts" else "regenerate",
                  f"generated {args.output} for {args.coverage_month or 'current month'}",
                  month=args.coverage_month or "")

    except Exception as e:
        print(f"FAILED: {e}")
        import traceback
        traceback.print_exc()
        import runlog
        runlog.fail("monthly" if args.output == "posts" else "regenerate", runlog.classify(e), str(e),
                    month=args.coverage_month or "")
        sys.exit(1)


if __name__ == "__main__":
    main()
