# Books on imetrobert.com

Robert's private books. Each is ONE self-contained HTML file in `books/` (pictures, animation and
text all inside the file; nothing else on the site links to it), served at
`https://www.imetrobert.com/books/<name>.html`. Only people Robert sends the link to will find it.

## Current books
<!-- One line per book. -->
- `latkes-in-gatkes` | Latkes in Gatkes | animated Hanukkah picture book in rhyme by Robert Simon (16 story pages, cover, title, dedication, closing message, "Behind the book" page) | https://www.imetrobert.com/books/latkes-in-gatkes.html

## Read to me (narration)
The book has a "Read to me" button. It reads each page aloud and turns the pages by itself.
- By default it uses the reader's own device voice (a warm English male voice when one exists, slowed down), with Yiddish words respelled so they sound right (gatkes, Zaidie, bubbeleh, shtetl, shamash...). The respellings are the `PR` list in the book's script.
- To use a real recorded voice instead (Robert, a grandparent, or an ElevenLabs voice), upload MP3 files to `books/audio/latkes-in-gatkes/` named `cover.mp3`, `title.mp3`, `dedication.mp3`, `p01.mp3` ... `p16.mp3`, `end.mp3` (one per page). If the files exist they play automatically; if not, the device voice reads. No code change needed.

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
