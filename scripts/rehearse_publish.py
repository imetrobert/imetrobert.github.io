#!/usr/bin/env python3
"""
rehearse_publish.py - dress rehearsal of "Approve & Publish" on a COPY of the repo.

Why it exists: approving an issue runs about ten scripts at once (promote, index, sitemap, feed, llms.txt,
pillar pages, placeholder...). Several have never run on the newest issue format until the day it is
approved. This tool runs the same steps on a temporary copy, so a failure shows up BEFORE approval,
costs no Gemini requests, and changes nothing in the real repo.

    python3 scripts/rehearse_publish.py                 # newest staged draft
    python3 scripts/rehearse_publish.py path/to/draft   # any staged-format html
    python3 scripts/rehearse_publish.py --save          # also write blog/staging/rehearsal.json (used by the workflow)

Prints PASS/FAIL per step and per check, then a one-line verdict. Exit code 1 when something failed.
The 'Rehearse publish' workflow runs it and shows the result in the run summary.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def newest_staged():
    files = [f for f in glob.glob(os.path.join(ROOT, "blog", "staging", "20*.html"))]
    return max(files, key=os.path.getmtime) if files else None


def run(cmd, cwd, env=None, shell=False):
    e = dict(os.environ, PYTHONPATH=os.path.join(cwd, "scripts"), PYTHONIOENCODING="utf-8")
    e.pop("GEMINI_API_KEY", None)           # a rehearsal must never spend quota
    e.update(env or {})
    p = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, shell=shell, timeout=300)
    return p.returncode, (p.stdout + p.stderr).strip()


def main(argv):
    save = "--save" in argv
    argv = [a for a in argv if a != "--save"]
    draft = argv[1] if len(argv) > 1 else newest_staged()
    if not draft or not os.path.exists(draft):
        print("REHEARSAL: nothing staged to rehearse.")
        return 0
    name = os.path.basename(draft)
    results = []

    def record(label, ok, detail=""):
        results.append((label, ok, detail))
        print(f"  {'PASS' if ok else 'FAIL'}  {label}" + (f"\n        {detail[:400]}" if (detail and not ok) else ""))

    tmp = tempfile.mkdtemp(prefix="rehearsal-")
    work = os.path.join(tmp, "repo")
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
    staged = os.path.join(work, "blog", "staging", name)
    os.makedirs(os.path.dirname(staged), exist_ok=True)
    if os.path.abspath(draft) != os.path.abspath(os.path.join(ROOT, "blog", "staging", name)):
        shutil.copy(draft, staged)
    print(f"REHEARSAL of approving {name} (on a copy; the real repo is not touched)")

    sample_desk = " ".join(["Rehearsal text for the desk section."] * 60)
    rc, out = run([sys.executable, "scripts/inject_take.py", staged, sample_desk], work)
    record("inject_take (From Robert's Desk text)", rc == 0, out)
    page = open(staged, encoding="utf-8").read()
    record("desk text was applied", "Rehearsal text for the desk section." in page,
           "inject_take did not find the Desk block: renderer block classes changed?")

    prod = os.path.join(work, "blog", "posts", name)
    shutil.copy(staged, prod)
    shutil.copy(staged, os.path.join(work, "blog", "posts", "latest.html"))
    for f in (prod, os.path.join(work, "blog", "posts", "latest.html")):
        t = open(f, encoding="utf-8").read().replace(
            '<meta name="robots" content="noindex, nofollow">',
            '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">')
        open(f, "w", encoding="utf-8").write(t)
    rc, out = run([sys.executable, "scripts/finalize_publish.py", name], work)
    record("finalize_publish (share image, share tags, latest.html)", rc == 0, out[-300:])
    record("published copy is indexable (no noindex)", 'name="robots" content="noindex' not in open(prod, encoding="utf-8").read())
    os.remove(staged)

    for label, cmd in [
        ("write_nothing_pending_placeholder", [sys.executable, "scripts/write_nothing_pending_placeholder.py"]),
        ("add_survey_wave with no wave (as when the form is empty)", [sys.executable, "scripts/add_survey_wave.py", ""]),
        ("regenerate_sitemap", [sys.executable, "scripts/regenerate_sitemap.py"]),
        ("update_blog_index (index, feed, llms.txt, pillar pages)",
         [sys.executable, "-c", "import sys,os;sys.path.insert(0,'scripts');from blog_index import update_blog_index;print(len(update_blog_index()))"]),
    ]:
        rc, out = run(cmd, work)
        record(label, rc == 0, out[-400:])

    # The Gemini steps are continue-on-error in the workflow; here they must simply not crash without a key.
    for label, script in [("linkedin_post without a key (must not crash the publish)", "linkedin_post.py"),
                          ("promo_kit without a key (must not crash the publish)", "promo_kit.py")]:
        rc, out = run([sys.executable, f"scripts/{script}", name], work)
        record(label, rc in (0, 1), out[-300:] if rc not in (0, 1) else "")

    def read(rel):
        p = os.path.join(work, rel)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    idx, sm, feed, llms = read("blog/index.html"), read("sitemap.xml"), read("blog/feed.xml") or read("feed.xml"), read("llms.txt") or read("blog/llms.txt")
    record("blog/index.html lists the new issue", name.replace(".html", "") in idx or name in idx)
    record("sitemap.xml lists the new post", name in sm)
    record("RSS feed lists the new post", name in feed)
    record("llms.txt lists the new post", name in llms or name.split("-", 3)[-1][:20] in llms)
    record("no old lowercase brand in the index or published post", "AI with Robert for Business" not in idx + read(f"blog/posts/{name}"),
           "blog/index.html or the post still has lowercase 'AI with Robert for Business' (expected for ARCHIVED posts only: see docs)")
    m_og = re.search(r'og:image" content="https://www\.imetrobert\.com/([^"?]+)', read(f"blog/posts/{name}"))
    record("the post's share image (og:image) exists as a file",
           bool(m_og) and os.path.exists(os.path.join(work, m_og.group(1))),
           "og:image points at a file that is not in the repo, so LinkedIn shows a grey placeholder: build it with scripts/og_image.py")
    plans = read("blog/ai-plan-changes.html")
    needs_plans = "New in Your AI Subscription" in page and 'class="dev-body"' in page
    record("pillar page ai-plan-changes.html exists and is filled (when the issue has plan items)",
           (not needs_plans) or len(plans) > 2000,
           "the plans pillar page was not built from this issue's 'New in Your AI Subscription' items: check scripts/pillar_plans.py")
    record("share links carry attribution tags", "utm_medium%3Dshare" in read(f"blog/posts/{name}") or "share-offsite" not in read(f"blog/posts/{name}"),
           "LinkedIn share link has no utm tags: check utils.tag_share_links / finalize_publish.py")
    record("latest.html equals the new post", read("blog/posts/latest.html") == read(f"blog/posts/{name}"))

    shutil.rmtree(tmp, ignore_errors=True)
    failed = [r for r in results if not r[1]]
    if save:   # read by the health page and the review page (blog/staging/rehearsal.json)
        import json
        from datetime import datetime, timezone
        with open(os.path.join(ROOT, "blog", "staging", "rehearsal.json"), "w", encoding="utf-8") as f:
            json.dump({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "file": name,
                       "result": "FAIL" if failed else "PASS", "passed": len(results) - len(failed), "total": len(results),
                       "failed": [{"check": r[0], "detail": r[2][:300]} for r in failed]}, f, indent=1)
            f.write("\n")
    print(f"REHEARSAL RESULT: {'PASS' if not failed else 'FAIL'} ({len(results) - len(failed)} of {len(results)} checks passed)")
    if failed:
        print("  Failed: " + "; ".join(r[0] for r in failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
