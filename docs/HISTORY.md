# History and decisions (for free Claude)

Read this only to learn WHY something is the way it is, or before reversing a decision. The current rules and recipes are in `CLAUDE.md` and `docs/common-edits.md`; always open the real file before editing. Condensed on 2026-12-01 from Robert's working notes. This repo is public, so no personal, financial or account details are kept here. When a significant change is made, add one dated line at the end.

## What this is
Monthly AI briefing at imetrobert.com/blog, branded "AI With Robert for Business: The Briefing" (capital W since 2026-11-30). Pipeline: Gemini (free tier) -> parser -> renderer -> staged draft -> review page -> Approve publishes. Workflows share the concurrency group `blog-pipeline`.

## Audience and editorial rules he set (do not change without his say-so)
- From the December 2026 issue (#16, covering November) it is written for owners and small teams of Canadian small businesses (1-20 employees; independent professionals and service firms in Montreal's West End, Greater Montreal and across Canada): what the low-cost AI plans (ChatGPT, Claude, Gemini, Microsoft 365 Copilot) can now do, with use-case teasers (tease, not teach) and one call to action to the Business site's free feasibility check. Principle: write for the business owner, not the AI industry.
- Friendly, helpful, relatable tone; no repetition of a story across sections; never feature competing AI consulting, training or certification offers; every announcement carries a real Canadian small-business example; prompts-to-workflows gap addressed in From Robert's Desk (general patterns, no client stories). He approved the 2026-11-26 sample as the baseline.
- Do not report negative stories about Bell Canada (prompt omits them; a BELL CHECK log line flags slips).
- Section headers and parser are a three-file contract (gemini.py, parser.py, renderer.py): change all three or a section silently vanishes.

## Key decisions and why
- Grounding: the monthly issue must be built from live Google Search. An ungrounded run on 2026-10-31 wrote the November issue from stale facts, so ungrounded results are rejected, with no silent retry.
- Models: only PROVEN models may lead (baseline plus those model_scout.py qualified). gemini-3.8-flash once led unproven and failed. Chain is now gemini-2.5-flash then gemini-2.5-flash-lite; 2.0-flash was removed (retired). Lite answers ungrounded, so it can never write the issue; it drafts non-search work.
- Free quota: per Google project and per model, resets 3:00 AM Eastern; flash 5 RPM / 20 RPD, flash-lite 10 RPM / 20 RPD (refused requests count). One generation uses about 5-9 requests. Quota guard: 429 remembered 240 s, 404 for the process, usage ledger blog/staging/usage.json, plan research cached 72 h, preview-page quota warning. Regenerate after 3 AM ET and not more than twice a day.
- Plan research (scripts/plan_research.py): one grounded request per vendor, a finding is kept only if grounding shows the vendor's own domain or a listed outlet; official-body items must cite the body. Source links are Google search links built from publication + headline on purpose (never invented or dead).
- Sign-in gate on review pages (blog/staging/gate.js, app id blog-review). Static site: a staged draft is still reachable by exact address.
- Rollback (rollback-blog.yml): old URL becomes a noindex redirect stub; rerun uses the issue's own coverage month; refuses unless newest issue, nothing staged, an earlier issue remains.
- LinkedIn draft, promo kit and reply helper run after approve (continue-on-error); audience is the Business site's owners.
- IndexNow (key file at repo root must stay published) pings Bing after publish.
- The approval page must never use location.reload (cache-busting forceRefresh instead).

## Free-Claude tooling (built 2026-12-01; his top priority)
- scripts/audit_issue.py writes blog/staging/issue-audit.json after each generation or redraft (OK/REVIEW/BLOCK plus fixes); shown on the review page; Approve asks to confirm on BLOCK.
- Every generation saves the model's raw answer (last-raw-output.json). Workflow "Replay draft" re-renders the draft from it with no Gemini request after a code fix.
- Workflow "Rehearse publish" dry-runs Approve on a copy (16 checks) and saves blog/staging/rehearsal.json; buttons on the review page and Pipeline health page.
- docs/DIAGNOSE.md (Steps 1b and 1c, copy-paste prompts) and docs/IF-ALL-ELSE-FAILS.md (buttons-only recovery).
- Known defects fixed: generic headline when the model omits the HEADLINE header (parser recovers it), summary line about a dropped story, garbled adoption number, CIRA unrecognised. "Claude Ultra" is a real plan (renamed 2026-10-30), do not flag it.

## Status (2026-12-01)
The December 2026 issue is published (third regenerate; audit OK; Rehearse publish PASS 16/16). The comment that produced relatable examples named trades (accountant, dental office, property manager, plumber, consultant, retail shop), asked for a believable before-and-after on every item and a "that is my Tuesday" reaction, with no invented names or numbers. Typed comments do reach the run (--topic). Still open: Gemini 4 standby models returned 429 until about 2026-12-15; 15 archived posts and blog/index.html keep the old lowercase brand until regenerated; a two-step issue pipeline (search step then no-search writer) is an idea only. The Business site's Briefing section syncs from the blog feed every 30 minutes (biz repo sync-insights.yml).

## Dated changes
- 2026-12-01: a Regenerate comment containing an apostrophe or double quote made the run fail in under a second (exit code 2, "unexpected EOF"), because the comment was pasted into the shell command. Workflow inputs (regenerate prompt, redraft guidance) now pass through environment variables. If a run ever fails instantly with a shell syntax error, look for text from a workflow input pasted into a `run:` line.

- 2026-12-01: SEO/AIO check of the December post found the meta description (and og/twitter/JSON-LD copies) ending in a cut-off "This..."; renderer.py now ends the description at the last full sentence (80+ chars) and the live post and latest.html were patched by hand. Same day blog_index.tidy_excerpt() does this for the index card and feed. The page title is long (166 characters) because it is headline + brand suffix; shortening the suffix is a possible later tweak.
- 2026-12-01: page title tag no longer ends with "| Robert Simon" (renderer.py seo_title; December post and latest.html patched). Older archive posts keep the suffix.
- 2026-12-01: the regenerate comment that worked is now recipe 6b in docs/common-edits.md.

- 2026-12-01: LinkedIn showed the old blue "Practical AI / AI Insights" card and a grey placeholder. Causes: (1) blog/og-blog.jpg (blog home card) was the old blue design, now redrawn with scripts/og_image.py ("MONTHLY BRIEFING" badge); (2) four per-post cards were old blue and the rest said lowercase "with", so all 26 blog/og/*.jpg were redrawn as "AI With Robert for Business"; (3) the December post's og:image file (blog/og/2026-12-01-...jpg) was never committed, so it 404ed (added); (4) the plans page blog/ai-plan-changes.html had no Open Graph tags (scripts/pillar_plans.py now writes them); (5) the homepage share image used the imetrobert.github.io host (now www.imetrobert.com). rehearse_publish.py now fails if the post's og:image file does not exist. LinkedIn keeps old previews cached: run linkedin.com/post-inspector on the exact link, and re-add the link in already-posted comments (existing previews do not update).
- 2026-12-01 audit (all public sites): no missing referenced files on the blog, seniors, Business or hub sites; no failing latest workflow run in any repo. Known and left on purpose: twitter:image is absent on most seniors/Business/hub pages (X and LinkedIn fall back to og:image); archived blog posts keep old branding text; the hub keeps lowercase "with" where the hub brand uses it.
- 2026-12-01 (later): LinkedIn Post Inspector said "No image found" for the December post even after the card was added, because LinkedIn had cached the earlier missing image under the same address. Fix: the December post, latest.html and blog/index.html (and the template in scripts/blog_index.py) now point og:image at the same file with ?v=2. If an image is ever replaced under the same file name, add or raise ?v= on its address. Also: twitter:title still ended in the old "AI News for Canadian Business" (scripts/renderer.py and 9 posts), now uses the current brand.

- 2026-12-01 post-publish audit: promo kit follow-up posts all linked the same page while their comments named other pages
  (promo_kit.parse_drip now trusts the page the comment names and never repeats a page; December data fixed); feed, Blog JSON-LD,
  share email text and fallback excerpts still said "Canadian business leaders" (now small Canadian businesses);
  article:published_time is now 09:00 Montreal time (LinkedIn showed Nov 30); Business site /fr/ showed "December 2026"
  in the Briefing (build_fr_page.py now writes "décembre 2026"; build-assets.yml now also runs when that builder changes).
- 2026-12-01: every share link (LinkedIn, Email, Copy link, Share sheet) carries utm tags for Google Analytics
  (utils.tag_share_links in renderer.py and blog_index.py; scripts/tag_share_links.py patched published pages; test
  scripts/test_share_tags.py). Homepage links to aiwithrobert.com are tagged. Internal links stay untagged on purpose.
- 2026-12-01: docs/code-map.md and docs/code/ (one snippet per function of each script over 30 KB, huge functions in ~25 KB
  parts), rebuilt by workflow "Code map" on every push to scripts/, so free Claude reads one function instead of a 100 KB file.
  robots.txt disallows /docs/.
- 2026-12-01: why the December share image was missing: Regenerate, Replay draft and Redraft committed only blog/staging/, so the card the renderer drew in blog/og/ was thrown away. They now also commit blog/og/, Discard removes a discarded draft's unused card, and Approve runs scripts/finalize_publish.py (draws a missing card, tags share links, makes latest.html equal the post). Rehearse publish runs the same step and now has 19 checks; a full local rehearsal on a stand-in draft with a missing card and untagged links passed 19/19. Publish commit message now says "The Briefing".
- 2026-12-01 SEO pass: new issues' title tag is "<headline> | The Briefing" only when that fits in 65 characters, else the headline alone (December post patched); blog home title "The Briefing: What Low-Cost AI Plans Can Do for Small Business" and a 141-character description (blog_index.py); homepage description shortened to 156 characters; audit_issue.py flags LONG_HEADLINE (over 90 characters, REVIEW only, no prompt change).
- 2026-12-01 estate audit (all 15 repos): latest run of every workflow green; hub health check all OK; every repo's own checks and tests pass when run locally (blog suites, sites, toolkit, 27 planner tests, marketplace and access-page browser tests, invoicing/ETF/jobs builds with 0 npm vulnerabilities); no secrets in any repo; generated files match their sources; merged branches cleaned in 14 repos. Blog fix: audit_issue.audit() now saves blog/staging/issue-audit.json only for files in blog/staging/, because test_pipeline's redraft test was overwriting the real audit shown on the review page. test_all_keys.py needs the real API keys, so it only passes in Actions.

## 2026-12-02: change-file robot
- Fixes from free Claude now arrive as change files pasted into changes/ (guide: docs/CHANGE-FILES.md in aiwithrobert-root). .github/workflows/apply-changes.yml calls the shared robot, which runs this repo's checks and restarts its build/deploy workflows. Robert never hand-edits code on the iPhone.
- 2026-12-03: new .github/workflows/red-log.yml: when any workflow here fails, the shared robot in aiwithrobert-root writes its error lines to docs/LAST-RED-RUN.md (free Claude reads that instead of Robert copying logs). Change files may use REPLACE ALL IN (same text in many files).

## 2026-12-03: games folder
- New games/ folder: one self-contained HTML game per file (games/fruit-mania.html, games/cheesy-melon.html), served at www.imetrobert.com/games/<name>.html, not linked from the site or the sitemap.
- docs/GAMES.md lists every game (one line each) with add and delete steps. To delete a game: Actions > "Delete a game" (.github/workflows/delete-game.yml), type the short name and DELETE; it removes the file and its GAMES.md line. CLAUDE.md has a games/ section pointing to GAMES.md.
- 2026-12-03: third game games/freshens-frozen-yogurt.html (80s mall frozen yogurt counter game). All games are kept out of search: robots.txt Disallow: /games/ for every user agent plus a noindex, nofollow, noarchive meta tag in each game file (rule written in docs/GAMES.md and CLAUDE.md).
- 2026-12-03: safety net so every future game stays out of search: workflow "Keep games out of search" (.github/workflows/games-noindex.yml, scripts/games_noindex.py) adds the noindex tag to any file in games/ that lacks it, on pushes to games/, daily at 07:17 UTC (commits by other robots do not trigger push workflows), and by hand. robots.txt Disallow: /games/ already covers every file and subfolder there.

## 2026-12-03: books folder
- New books/ folder for Robert's private books, one self-contained HTML file each; first book books/latkes-in-gatkes.html (animated Hanukkah picture book "Latkes in Gatkes" by Robert Simon). Served at www.imetrobert.com/books/<name>.html, not linked from the site, sitemap or llms.txt.
- Kept out of search the same way as games: robots.txt Disallow: /books/ for every user agent plus a noindex, nofollow, noarchive meta tag in each book. The "Keep games out of search" workflow is now "Keep games and books out of search" (same file games-noindex.yml and scripts/games_noindex.py, now also covers books/). docs/BOOKS.md lists books with add, replace and remove steps; CLAUDE.md has a books/ section.
- 2026-12-03: Latkes in Gatkes got a "Read to me" button: device voice with Yiddish pronunciation fixes, auto page turns, and it plays recorded MP3s from books/audio/latkes-in-gatkes/ (cover, title, dedication, p01-p16, end) when they exist (docs/BOOKS.md).
- 2026-12-03: Zaidie redrawn as a traditional shtetl grandfather (long grey beard, peyos, dark kapote with tzitzit, black yarmulke indoors and brimmed hat outdoors) because the first version looked like Santa Claus; two verses now say "coat" instead of "waistcoat".
- 2026-12-03: the Read to me button was removed from Latkes in Gatkes: the device voices sounded robotic. A natural voice would need real recorded narration (Robert, a grandparent, or an ElevenLabs voice) added back as MP3s.
- 2026-12-03: Latkes in Gatkes got a hidden "Listen" button that appears only when books/audio/latkes-in-gatkes/cover.mp3 exists and plays Robert's ElevenLabs recordings page by page (adds an ElevenLabs credit line). He records them from a narration kit (voice description + per-page script with pronunciation respellings) kept as a Claude artifact.
- 2026-12-03: narration is ON by default once the MP3s are uploaded (cover shows "Tap to begin the story", first tap starts it; "Sound off" is remembered per device).
- 2026-12-04: all 20 narration MP3s are uploaded to books/audio/latkes-in-gatkes/ (recorded by Robert in ElevenLabs with a designed "Zaidie" voice; title.mp3 re-recorded so it differs from cover.mp3). The book now opens with sound on ("Tap to begin the story"). Device text-to-speech must not come back (it sounded robotic). If ElevenLabs Voice Design refuses a description, describe the voice by sound only (age, warmth, accent), never by religion or ethnicity.
