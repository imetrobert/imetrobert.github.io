#!/usr/bin/env python3
"""Make sure every game in games/ and every book in books/ carries a noindex tag, so none ever shows up in search.

Idempotent: files that already have a robots meta tag are left alone.
Run from the repo root: python3 scripts/games_noindex.py   (exit code 0 always; prints what changed)
Used by .github/workflows/games-noindex.yml. Rule: docs/GAMES.md "Keep games out of search".
"""
import glob
import re

TAG = '<meta name="robots" content="noindex, nofollow, noarchive">'

changed = []
for path in sorted(glob.glob('games/**/*.htm*', recursive=True) + glob.glob('books/**/*.htm*', recursive=True)):
    with open(path, encoding='utf-8', errors='replace') as f:
        html = f.read()
    if re.search(r'<meta[^>]+name=["\']robots["\']', html, re.I):
        continue
    m = re.search(r'<meta[^>]+charset[^>]*>', html, re.I) or re.search(r'<head[^>]*>', html, re.I)
    if m:
        html = html[:m.end()] + '\n' + TAG + html[m.end():]
    else:  # no <head> at all: put the tag first
        html = TAG + '\n' + html
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    changed.append(path)

print('Added noindex to: ' + ', '.join(changed) if changed else 'All games and books already have noindex.')
