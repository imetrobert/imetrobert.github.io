"""Last checks on a just-published post, run by approve-blog.yml right after the staged file is copied.

Usage (repo root): python3 scripts/finalize_publish.py <post file name>

1. Share image: if the post's og:image file is missing (a Regenerate or Replay run once committed only
   blog/staging/, so the December 2026 card never reached the repo and LinkedIn showed a grey box),
   draw it now with scripts/og_image.py.
2. Share links: add attribution tags (utils.tag_share_links) in case the draft was made before tagging existed.
3. latest.html is made identical to the post again.
Idempotent; safe to run twice. Exits 1 only if the post file itself is missing.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import tag_share_links


def issue_label(page):
    m = re.search(r'og:image:alt" content="[^"]*?(\w+ \d{4}) issue', page) or \
        re.search(r"Issue #\d+\s*(?:&bull;|•|·)\s*(\w+ \d{4})", page)
    return m.group(1).upper() if m else "MONTHLY BRIEFING"


def main(name):
    post = os.path.join("blog", "posts", name)
    if not os.path.exists(post):
        print(f"FINALIZE: {post} not found")
        return 1
    page = open(post, encoding="utf-8").read()

    m = re.search(r'og:image" content="https://www\.imetrobert\.com/([^"?]+)', page)
    if m and not os.path.exists(m.group(1)):
        try:
            from og_image import build_og_image
            build_og_image(m.group(1), issue_label(page))
            print(f"FINALIZE: share image was missing, drew {m.group(1)} ({issue_label(page)})")
        except Exception as e:  # never block a publish on a picture; rehearsal and audit report it
            print(f"FINALIZE WARNING: share image {m.group(1)} missing and could not be drawn: {e}")
    else:
        print("FINALIZE: share image present")

    tagged = tag_share_links(page)
    if tagged != page:
        open(post, "w", encoding="utf-8").write(tagged)
        print("FINALIZE: share links tagged")
    open(os.path.join("blog", "posts", "latest.html"), "w", encoding="utf-8").write(tagged)
    print("FINALIZE: latest.html matches the post")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) > 1 else 1)
