#!/usr/bin/env python3
"""Make sure every game in games/ carries a noindex tag, so none ever shows up in search (books/ are public since
2026-12-04 and get no noindex), and every game and book page carries its folder's own icon (games/ = game controller, books/ = book; the rest of the site keeps the AI icon).

Idempotent: files that already have a robots meta tag are left alone.
Run from the repo root: python3 scripts/games_noindex.py   (exit code 0 always; prints what changed)
Used by .github/workflows/games-noindex.yml. Rule: docs/GAMES.md "Keep games out of search".
"""
import glob
import re

TAG = '<meta name="robots" content="noindex, nofollow, noarchive">'

def icons(folder):
    return ('<link rel="icon" type="image/svg+xml" href="/%s/favicon.svg">\n'
            '<link rel="icon" type="image/png" sizes="32x32" href="/%s/favicon-32.png">\n'
            '<link rel="apple-touch-icon" href="/%s/apple-touch-icon.png">' % (folder, folder, folder))

changed = []
for path in sorted(glob.glob('games/**/*.htm*', recursive=True) + glob.glob('books/**/*.htm*', recursive=True)):
    with open(path, encoding='utf-8', errors='replace') as f:
        html = f.read()
    before = html
    if not re.search(r'<link[^>]+rel=["\'](?:shortcut )?icon["\']', html, re.I):
        folder = path.replace('\\', '/').split('/')[0]
        m = re.search(r'<meta[^>]+charset[^>]*>', html, re.I) or re.search(r'<head[^>]*>', html, re.I)
        if m:
            html = html[:m.end()] + '\n' + icons(folder) + html[m.end():]
    is_book = path.replace('\\', '/').startswith('books/')
    if is_book or re.search(r'<meta[^>]+name=["\']robots["\']', html, re.I):
        if html != before:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(html)
            changed.append(path)
        continue
    m = re.search(r'<meta[^>]+charset[^>]*>', html, re.I) or re.search(r'<head[^>]*>', html, re.I)
    if m:
        html = html[:m.end()] + '\n' + TAG + html[m.end():]
    else:  # no <head> at all: put the tag first
        html = TAG + '\n' + html
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    changed.append(path)

print('Added noindex or icons to: ' + ', '.join(changed) if changed else 'All games have noindex and all games and books have their icons.')
