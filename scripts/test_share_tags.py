"""Offline test: share links get attribution tags, internal links do not, and tagging is idempotent."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import tag_share_links
U = "https://www.imetrobert.com/blog/posts/2026-12-01-x.html"
E = "https%3A%2F%2Fwww.imetrobert.com%2Fblog%2Fposts%2F2026-12-01-x.html"
page = (f'<a href="https://www.linkedin.com/sharing/share-offsite/?url={E}">L</a>'
        f'<a href="mailto:?subject=T&body=Hi%0A%0AT%0A{E}%0A">M</a>'
        f'<button type="button" class="share-btn share-copy" data-share-url="{U}">C</button>'
        f'<button type="button" class="share-btn share-native" hidden data-share-url="{U}" data-share-title="T">S</button>'
        f'<a href="/blog/posts/2026-12-01-x.html">internal</a>')
out = tag_share_links(page)
for need in ("utm_source%3Dlinkedin%26utm_medium%3Dshare%26utm_campaign%3Dissue-2026-12",
             "utm_source%3Demail%26utm_medium%3Dshare",
             "utm_source=copy-link&amp;utm_medium=share&amp;utm_campaign=issue-2026-12",
             "utm_source=share-sheet&amp;utm_medium=share",
             'href="/blog/posts/2026-12-01-x.html"'):
    assert need in out, need
assert tag_share_links(out) == out, "not idempotent"
print("OK")
