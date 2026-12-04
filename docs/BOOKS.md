# Books on imetrobert.com

Robert's picture books (public and crawlable since 2026-12-04). Each is ONE self-contained HTML file in `books/` (pictures, animation and
text all inside the file; nothing else on the site links to it), served at
`https://www.imetrobert.com/books/<name>.html`. Search engines may list it.

## Current books
<!-- One line per book. -->
- `latkes-in-gatkes` | Latkes in Gatkes | animated Hanukkah picture book in rhyme by Robert Simon (16 story pages, cover, title, dedication, closing message, "Behind the book" page) | https://www.imetrobert.com/books/latkes-in-gatkes.html
- `latkes-in-gatkes-yiddish` | לאַטקעס אין גאַטקעס (Yiddish edition) | the same book with all text in Yiddish; see "Yiddish edition" below | https://www.imetrobert.com/books/latkes-in-gatkes-yiddish.html

## Latkes in Gatkes pages
Cover, title page (with copyright line), dedication, 16 story pages (page 16 ends with "The End"), closing Hanukkah message, then three reader pages with no narration: Words to know (Yiddish glossary with pronunciations), For the family (talk-about questions and Bubbie's latke recipe) and About the book (author, credits, ElevenLabs credit line added automatically when narration exists). Creative notes for artists: docs/books/latkes-in-gatkes-notes.md.

## Narration (Listen button)
A book can have recorded narration in `books/audio/<book-name>/` (for Latkes in Gatkes: cover.mp3, title.mp3, dedication.mp3, p01.mp3 ... p16.mp3, end.mp3; README in that folder).
Nothing shows until cover.mp3 exists. Then sound is ON by default (Robert's choice): the cover shows "Tap to begin the story" because browsers need one tap before sound can play; after that each page plays and the pages turn by themselves. "Sound off" in the bottom bar stops it and is remembered on that device (localStorage lig_sound). Recordings come from Robert's free ElevenLabs account (a designed "Zaidie" voice); the script uses respellings so the Yiddish words sound right (gott-kess, lot-kuss, Zaydee, Khanukah, bubba-leh, shtettle, shahmus). Device text-to-speech was tried and removed on 2026-12-03 because it sounded robotic: do not bring it back.

## Promo clip (Reel)
`books/latkes-in-gatkes-reel.mp4`: 56-second vertical (1080 x 1920) clip for Instagram/Facebook Reels: cover, page 6 (the latke flip) and page 7 (the hopping) with the recorded Zaidie narration, then a "Read the whole story" end card. Address: https://www.imetrobert.com/books/latkes-in-gatkes-reel.mp4 . Made 2026-12-04 by filming the book page frame by frame and adding p06/p07 narration.

## Visitor counter (GoatCounter, since 2026-12-04)
The book page has NO Google Analytics (Robert's choice; the homepage and blog keep GA4). It counts visits with GoatCounter (site code `imetrobert`, https://imetrobert.goatcounter.com, Robert's free account): no cookies, nothing personal, no pop-ups. The snippet sits between `<!-- book-counter:start` and `<!-- book-counter:end -->` in the book's <head>.
- Link tagging (how Robert and Instinct share the link): `https://www.imetrobert.com/books/latkes-in-gatkes.html?utm_source=SOURCE&utm_medium=MEDIUM&utm_campaign=latkes-hanukkah`. SOURCE = one short lowercase name per recipient (suburban, cjn, pj-library, csl-library, facebook, instagram, meta, whatsapp...); MEDIUM = email, social or message (not counted, only for Robert's records).
- Each visit sends one GoatCounter event: `latkes-src-<SOURCE>` when utm_campaign=latkes-hanukkah (SOURCE lowercased, letters/digits/hyphens only; `unknown` if missing), otherwise `latkes-src-untagged`. Also `latkes-story-start` (tapped to begin) and `latkes-story-finished` (reached page 16). GoatCounter's own Campaigns view also works.
- Private dashboard: https://www.imetrobert.com/stats/latkes-hanukkah.html (noindex, /stats/ disallowed in robots.txt, never link it). It reads `stats/latkes-hanukkah.json`, written hourly by the **Book visitor counter (refresh stats page)** workflow (`.github/workflows/book-counter.yml`, `scripts/book_counter_fetch.py`) using the repo secret `GOATCOUNTER_KEY` (a GoatCounter API key with "Read statistics"). The JSON holds counts only; the repo is public, so anyone with the exact address could see the counts. The page says "Not counting yet" until the secret exists.
- Revert (if anything breaks): Actions > **Turn off book counter** > Run workflow > type OFF. It removes only the snippet block (`scripts/book_counter_revert.py`); to turn it back on, revert that commit. To stop the hourly refresh too, disable the Book visitor counter workflow (Actions > it > ... > Disable workflow).

## Link previews (cover and name when shared)
Each book has Open Graph and Twitter tags in its <head> (og:title, og:description, og:image and the twitter:* versions) pointing to a 1200 x 630 cover picture next to it: `books/latkes-in-gatkes-cover.jpg`. robots.txt lets every crawler into /books/ (link-preview bots and, since 2026-12-04, search engines too). If the cover picture is replaced under the same name, add ?v=2 (then ?v=3...) to the end of both og:image and twitter:image addresses, because LinkedIn, Facebook and iMessage cache previews.

## Icon
Pages in `books/` show their own book icon in browser tabs, bookmarks and link previews (`books/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`), not the site's AI icon. Each page's <head> links them; the **Keep games and books out of search** workflow adds the three icon links to any new file that lacks them. The rest of the site keeps the AI icon.

## Yiddish edition (since 2026-12-04)
`books/latkes-in-gatkes-yiddish.html` (https://www.imetrobert.com/books/latkes-in-gatkes-yiddish.html) is an exact copy of the English book (same pictures, animation and page turning) with every word in Yiddish (YIVO spelling, Hebrew letters, right to left, font Noto Serif Hebrew). The Yiddish text was written by AI and still needs a check by a native Yiddish speaker; the credits page says the translation was made with AI help. "Words to know" stays as an English glossary for grandchildren learning Yiddish. The About page links to the English book; both pages carry hreflang links to each other.
- The Yiddish text lives directly in the Yiddish file: the 16 verses are the `story(\`...\`` blocks; labels like "זײַט 1 פֿון 16" are in the page templates. A change in the English book does NOT carry over: edit both files.
- Counter: same GoatCounter snippet, but events are named `latkes-yi-src-<SOURCE>` / `latkes-yi-src-untagged` and `latkes-yi-story-start` / `-finished`, so Yiddish visits show separately in GoatCounter and are not in the English stats page.
- No voiceover (Robert decided 2026-12-04): ElevenLabs has no Yiddish voice. The cover shows an English note "Yiddish edition · no voiceover, read it aloud together" (`.nv` under the byline). The page still looks for `books/audio/latkes-in-gatkes-yiddish/cover.mp3`, so if recordings are ever added (same 20 names as the English set) sound would turn on by itself; then remove the note.
- Page turning runs right to left like a Yiddish book: `.track{direction:rtl}`, page 1 is on the right, swipe right (or the left arrow) for the next page; the arrows are small drawn SVG chevrons (text arrows flip in right-to-left text), and the keyboard Left key goes forward.

## Search engines (books are public since 2026-12-04)
Robert decided books may be crawled and indexed (games may not). So: no `Disallow: /books/` in robots.txt, no noindex tag in book files, and `scripts/regenerate_sitemap.py` lists every `books/*.html` in sitemap.xml (it skips a book only if that file has a noindex tag, which is how to hide one again). The **Keep games and books out of search** workflow (`scripts/games_noindex.py`) adds noindex to games only; for books it only adds the book icon links.

## Add or replace a book
Put the single HTML file at `books/<short-name>.html` (lowercase letters, digits, hyphens). To update a book, upload the new version under the SAME name. Add or edit its line above.

## Remove a book
Delete `books/<short-name>.html` in GitHub (open the file, ... menu, Delete file, Commit) and remove its line above. The page is gone from the site within a few minutes.
