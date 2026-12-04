# Books on imetrobert.com

Robert's private books. Each is ONE self-contained HTML file in `books/` (pictures, animation and
text all inside the file; nothing else on the site links to it), served at
`https://www.imetrobert.com/books/<name>.html`. Only people Robert sends the link to will find it.

## Current books
<!-- One line per book. -->
- `latkes-in-gatkes` | Latkes in Gatkes | animated Hanukkah picture book in rhyme by Robert Simon (16 story pages, cover, title, dedication, closing message, "Behind the book" page) | https://www.imetrobert.com/books/latkes-in-gatkes.html

## Keep books out of search (required)
Same two guards as games, keep both:
- `robots.txt` has `Disallow: /books/` under every user agent (stops crawling).
- Every book file has `<meta name="robots" content="noindex, nofollow, noarchive">` in its `<head>` (stops indexing even if someone shares the link publicly).
Never add a book to `sitemap.xml`, `llms.txt` or any page link.
- Safety net: the **Keep games and books out of search** workflow (`.github/workflows/games-noindex.yml`, script `scripts/games_noindex.py`) adds the tag to any file in `books/` or `games/` that lacks it, on every push, daily, and by hand.

## Add or replace a book
Put the single HTML file at `books/<short-name>.html` (lowercase letters, digits, hyphens). To update a book, upload the new version under the SAME name. Add or edit its line above.

## Remove a book
Delete `books/<short-name>.html` in GitHub (open the file, ... menu, Delete file, Commit) and remove its line above. The page is gone from the site within a few minutes.
