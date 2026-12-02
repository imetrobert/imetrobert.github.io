"""Add attribution (utm) tags to the share controls of every published blog page.

New pages are tagged when they are built (renderer.py, blog_index.py); this
script patches pages built before that, and is safe to run again (idempotent).
Run from the repo root: python3 scripts/tag_share_links.py
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import tag_share_links

changed = 0
for path in sorted(glob.glob("blog/posts/*.html")) + ["blog/index.html", "blog/canadian-ai-adoption.html", "blog/ai-plan-changes.html"]:
    if not os.path.exists(path):
        continue
    s = open(path, encoding="utf-8").read()
    t = tag_share_links(s)
    if t != s:
        open(path, "w", encoding="utf-8").write(t)
        changed += 1
print(f"Share links tagged in {changed} page(s).")
