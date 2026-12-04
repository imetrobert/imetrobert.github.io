#!/usr/bin/env python3
"""Turn the book visitor counter off: removes the <!-- book-counter:start --> ... <!-- book-counter:end -->
block from every page in books/. The book itself is untouched otherwise (story_start/finished calls do nothing
without the counter). Used by the "Turn off book counter" workflow. To turn it back on, revert that commit.
"""
import glob, re
changed = []
for p in sorted(glob.glob("books/*.html")):
    s = open(p, encoding="utf-8").read()
    t = re.sub(r"<!-- book-counter:start.*?<!-- book-counter:end -->\n?", "", s, flags=re.S)
    if t != s:
        open(p, "w", encoding="utf-8").write(t); changed.append(p)
print("Counter removed from: " + ", ".join(changed) if changed else "No counter found; nothing to do.")
