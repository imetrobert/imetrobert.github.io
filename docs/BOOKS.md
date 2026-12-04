# Books on imetrobert.com

Robert's private books. Each is ONE self-contained HTML file in `books/` (pictures, animation and
text all inside the file; nothing else on the site links to it), served at
`https://www.imetrobert.com/books/<name>.html`. Only people Robert sends the link to will find it.

## Current books
<!-- One line per book. -->
- `latkes-in-gatkes` | Latkes in Gatkes | animated Hanukkah picture book in rhyme by Robert Simon (16 story pages, cover, title, dedication, closing message, "Behind the book" page) | https://www.imetrobert.com/books/latkes-in-gatkes.html

## Latkes in Gatkes pages
Cover, title page (with copyright line), dedication, 16 story pages (page 16 ends with "The End"), closing Hanukkah message, then three reader pages with no narration: Words to know (Yiddish glossary with pronunciations), For the family (talk-about questions and Bubbie's latke recipe) and About the book (author, credits, ElevenLabs credit line added automatically when narration exists). Creative notes for artists: docs/books/latkes-in-gatkes-notes.md.

## Narration (Listen button)
A book can have recorded narration in `books/audio/<book-name>/` (for Latkes in Gatkes: cover.mp3, title.mp3, dedication.mp3, p01.mp3 ... p16.mp3, end.mp3; README in that folder).
Nothing shows until cover.mp3 exists. Then sound is ON by default (Robert's choice): the cover shows "Tap to begin the story" because browsers need one tap before sound can play; after that each page plays and the pages turn by themselves. "Sound off" in the bottom bar stops it and is remembered on that device (localStorage lig_sound). Recordings come from Robert's free ElevenLabs account (a designed "Zaidie" voice); the script uses respellings so the Yiddish words sound right (gott-kess, lot-kuss, Zaydee, Khanukah, bubba-leh, shtettle, shahmus). Device text-to-speech was tried and removed on 2026-12-03 because it sounded robotic: do not bring it back.

## Promo clip (Reel)
`books/latkes-in-gatkes-reel.mp4`: 56-second vertical (1080 x 1920) clip for Instagram/Facebook Reels: cover, page 6 (the latke flip) and page 7 (the hopping) with the recorded Zaidie narration, then a "Read the whole story" end card. Address: https://www.imetrobert.com/books/latkes-in-gatkes-reel.mp4 (stays out of search: /books/ is disallowed in robots.txt). Made 2026-12-04 by filming the book page frame by frame and adding p06/p07 narration.

## Visitor tracking (Google Analytics)
Books carry the site's GA4 tag (G-Y0FZTVVLBS, same property as the blog). Latkes in Gatkes also sends events: `story_start` (tapped to begin with sound), `book_page` (first view of each page, parameter `page` = its label, e.g. "Page 7 of 16") and `story_finished` (reached page 16). Share links carry `?utm_source=<place>&utm_medium=social&utm_campaign=latkes-hanukkah` (facebook, instagram, whatsapp, email, library...) so GA4 > Reports > Acquisition > Traffic acquisition shows where readers came from. GA does not affect the never-index rules.

## Link previews (cover and name when shared)
Each book has Open Graph and Twitter tags in its <head> (og:title, og:description, og:image and the twitter:* versions) pointing to a 1200 x 630 cover picture next to it: `books/latkes-in-gatkes-cover.jpg`. robots.txt lets only the link-preview bots (facebookexternalhit, Facebot, Twitterbot, LinkedInBot, Slackbot, WhatsApp, TelegramBot, Discordbot) into /books/; search engines stay blocked. If the cover picture is replaced under the same name, add ?v=2 (then ?v=3...) to the end of both og:image and twitter:image addresses, because LinkedIn, Facebook and iMessage cache previews.

## Icon
Pages in `books/` show their own book icon in browser tabs, bookmarks and link previews (`books/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`), not the site's AI icon. Each page's <head> links them; the **Keep games and books out of search** workflow adds the three icon links to any new file that lacks them. The rest of the site keeps the AI icon.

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
