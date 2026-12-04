# Games on imetrobert.com

Small browser games Robert asked for. Each is ONE self-contained file in `games/`
(no other files, nothing else on the site links to them), served at
`https://www.imetrobert.com/games/<name>.html`.

## Current games
<!-- One line per game. The "Delete a game" workflow removes the matching line automatically. -->
- `fruit-mania` | Fruit Mania | shoot waves of fruit, Atari Megamania style | https://www.imetrobert.com/games/fruit-mania.html
- `cheesy-melon` | Cheesy Melon | catch watermelon slices in blue cheese dressing, Atari Kaboom! style, with music and prize scenes between waves | https://www.imetrobert.com/games/cheesy-melon.html
- `freshens-frozen-yogurt` | Freshens Frozen Yogurt | serve rowdy 80s mall teens on 4 yogurt counters, with a shell-game bonus round and 4 difficulty levels | https://www.imetrobert.com/games/freshens-frozen-yogurt.html
- `lauderdale-oaks-adventure` | Lauderdale Oaks Adventure | Atari Adventure-style hunt for 5 Hand Marks around a condo complex, starring Robbie (a boy in glasses) | https://www.imetrobert.com/games/lauderdale-oaks-adventure.html

## Delete a game (no code, about 1 minute)
1. In the GitHub app or github.com, open the repo `imetrobert/imetrobert.github.io`.
2. Actions > **Delete a game** > Run workflow.
3. In "game", type the short name from the list above (for example `cheesy-melon`), and type `DELETE` in "confirm".
4. Run. The workflow deletes `games/<name>.html`, removes its line here, and commits. The page is gone from the site within a few minutes.

If the run fails, open the failed run: the last line says why (name not found, or confirm not typed).
Never delete anything outside `games/` this way.

## Icon
Pages in `games/` show their own game controller icon in browser tabs, bookmarks and link previews (`games/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`), not the site's AI icon. Each page's <head> links them; the **Keep games and books out of search** workflow adds the three icon links to any new file that lacks them. The rest of the site keeps the AI icon.

## Keep games out of search (required)
Games are private fun, never in search results. Two guards, keep both:
- `robots.txt` has `Disallow: /games/` under every user agent (stops crawling).
- Every game file has `<meta name="robots" content="noindex, nofollow, noarchive">` in its `<head>` (stops indexing even if someone links to it).
Never add a game to `sitemap.xml`, `llms.txt` or any page link.
- Safety net: the **Keep games and books out of search** workflow (`.github/workflows/games-noindex.yml`, script `scripts/games_noindex.py`) adds the noindex tag to any game file that lacks it, on every push to `games/`, daily, and by hand. So a game uploaded without the tag is fixed automatically within a day (within a minute if uploaded directly).

## Add a game
Put the single HTML file at `games/<short-name>.html` (lowercase letters, digits, hyphens), make sure its `<head>` has the noindex tag above, and add a line to the list above.
