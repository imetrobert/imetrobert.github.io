# Blog pipeline — detailed rules (moved verbatim from CLAUDE.md)

**Index: this file is long (about 750 lines). Do not read it whole. Find the section with `grep -n "^##" docs/blog-pipeline.md`, then read only that range.**

| If the task is about | Read the section |
|---|---|
| Audience, topics, what to cover | Audience and focus since the December 2026 issue |
| Post layout, files a post is made of | The issue structure is a three-file contract |
| The "From Robert's Desk" section | `From Robert's Desk` |
| Rewriting one section | Redrafting one section |
| Changing the Gemini model | Adopting a new Gemini model without a code change; Gemini quota |
| Approval page behaviour | The approval page must never reload itself; Preview page tracks the real GitHub run |
| Wrong headline, duplicated issue, bad dates | The headline sections; The model sometimes writes the issue twice; Dates |
| Sources and brands | Sources, an allowlist; Canadian Spotlight; Brand |
| Sharing and LinkedIn | Sharing; LinkedIn promotion draft; Promo kit and reply helper |
| Undoing a published issue | Rolling back a published issue and rerunning it |


Read only the subsection you are about to change: `grep -n '^### ' docs/blog-pipeline.md` for the list, then read that range.

## `blog/` — do NOT hand-edit posts

Blog posts are **generated, not written**: a monthly GitHub Action calls
Gemini to draft a post, stages it, emails you a preview link, and only
publishes to `blog/posts/` after you click Approve in the preview UI. Full
details in `BLOG_PREVIEW_SETUP.md` — read that before touching anything
under `blog/` or `scripts/`.

- `blog/posts/*.html` — published posts. Generated + approved via the
  workflow, not edited directly.
- `blog/posts/latest.html`, `blog/index.html`, `sitemap.xml` — regenerated
  automatically by `scripts/blog_index.py` / `scripts/regenerate_sitemap.py`
  as part of that same pipeline. Don't hand-edit these either — changes
  will be overwritten on the next run.
- If you want to influence the *voice* of future posts (not fix a typo in
  a past one), that's a prompt/generation change in `scripts/generate-blog.py`
  or `scripts/renderer.py`, not a content edit.

### Audience and focus since the December 2026 issue (read this first)

Until the November 2026 issue the briefing was written for executives at mid-to-large
Canadian organizations. From the December 2026 issue (covering November) it is written for
**owners and small teams of Canadian small businesses** who pay for a low-cost AI plan
(ChatGPT, Claude, Gemini, Microsoft 365 Copilot), and it feeds leads to the free feasibility
check on biz.aiwithrobert.com. Name, URLs, issue numbers and the archive are unchanged.

What changed, and where:

- **Section headers and inline labels did NOT change** (`KEY AI DEVELOPMENTS`,
  `STRATEGIC READ`, `OWNER`, `ONE QUESTION FOR YOUR LEADERSHIP TEAM`...). The parser, the
  redraft workflow and the Model Scout gate still key on them. Only their **meaning in the
  prompt** (`gemini.py`) and their **titles on the page** (`renderer.py`) changed:

  | Header in the text | Title on the page | Now carries |
  |---|---|---|
  | `EXECUTIVE SUMMARY` | This Month in Three Lines | 3 conclusions for an owner |
  | `KEY AI DEVELOPMENTS` | New in Your AI Subscription | 5-6 changes to the low-cost plans (at least 4), top 3 with "What it means for a small business" and badges Usefulness / Usable / Worth trying |
  | `CANADIAN SPOTLIGHT` | The Canadian Angle | 3 items: household brands serving small business, one regulator or program item, Canadian availability |
  | `STRATEGIC ACTIONS FOR THIS MONTH` | Worth Trying This Month | **3** use-case teasers, `OWNER` shown as "Who" |
  | `ONE QUESTION FOR YOUR LEADERSHIP TEAM` | One question for your business | one question for an owner |

- **Tease, do not teach.** The prompt forbids set-up steps, prompt wording and workarounds,
  and forbids any offer or mention of Robert's services. The page adds ONE call to action at
  the end: `utils.feasibility_cta_html()` (inline styles, marker `<!-- feasibility-cta -->`),
  linked with `utm_campaign=issue-YYYY-MM`. To change its wording edit that function, then
  run `python3 scripts/add_feasibility_cta.py` to refresh every published post (idempotent;
  archive posts use `utm_campaign=archive-<post date>`; redirect stubs are skipped).
- **Plan claims are the main risk.** The prompt says to state a plan tier, a price or Canadian
  availability only when the source does, and otherwise to write "check whether your plan has
  it". Read those claims on the preview page before approving.
- **Plan changes are researched first (`scripts/plan_research.py`).** Asked for a whole issue
  in one request, the model cited real plan changes to resellers and training-company blogs, and
  the source allowlist deleted them (three trials kept 0, 2 and 1 of six items; naming the
  acceptable sources in the prompt did not help, because the source name is text the model
  types). Now `gemini.prepare_plan_block()` runs one search-grounded request per vendor (a second
  one, restricted to the vendor's own sites, when the first yields nothing), and a finding is kept
  only when Google's grounding record for that request shows the search landed on the vendor's
  own site or a listed outlet. The Source name printed on the page comes from that record
  (`VENDORS[...]["own"]` and `OUTLETS` map domains to names). The verified list is put in the
  prompt as "VERIFIED PLAN CHANGES" and the model may report no other change to the four
  products. Costs 4 to 8 extra Gemini requests per generation; the Model Scout reuses one
  research pass for all its candidates. To see what the search finds without changing anything:
  Actions > "Plan research test (prints only)". To add a vendor domain or an outlet, edit the
  two tables at the top of `plan_research.py`. `utils.is_documentation_source()` no longer rejects
  "release notes" / "changelog" (help-centre how-to pages are still rejected).
- **One-time transition note.** `_transition_note()` in `gemini.py` asks for a short
  explanation at the top of From Robert's Desk only when the coverage month is
  `_TRANSITION_COVERAGE_MONTH` ("November 2026"). It never fires for any other issue.
- `BRAND_TAGLINE` in `utils.py`, the blog index title/description and `llms.txt` text in
  `blog_index.py`, and the homepage `#blog` blurb carry the new positioning. The blog index
  and `llms.txt` only change when the next issue is published.
- Model Scout's completeness gate asks for at least 3 actions (was 4).

Sections written below this one that describe executives, five actions or the old page
titles describe how the rules came about; where they disagree with this section, this
section wins.

### The issue structure is a three-file contract

`gemini.py` emits plain text under ALL-CAPS section headers → `parser.py`
splits on `SECTION_HEADERS` → `renderer.py` renders one block per section.
**Adding, renaming or removing a section means editing all three**, plus the
CSS in `renderer.py`. Change one and the section silently disappears from the
published page — the parser returns `""` and the renderer skips it, with no
error anywhere.

Sections, in the order they appear in an issue:

| Section | Carries |
|---------|---------|
| `HEADLINE` / `INTRODUCTION` | Title + 3-sentence opener |
| `EXECUTIVE SUMMARY` | 3 conclusions, numbered |
| `KEY AI DEVELOPMENTS` | 5-6 stories; the **first 3** carry `STRATEGIC READ` + `IMPORTANCE`/`HORIZON`/`ATTENTION` |
| `CANADIAN SPOTLIGHT` | 3 items, government items mandatory here |
| `FROM ROBERTS DESK` | 300-450 words, the signature section |
| `STRATEGIC ACTIONS FOR THIS MONTH` | 5 actions + `OWNER`/`PRIORITY`/`EFFORT`/`IMPACT` |
| `ADOPTION SNAPSHOT` | 5 Canadian stats |
| `LOOKING AHEAD: THREE PREDICTIONS` | `One month:` / `Six months:` / `One year:` |
| `ONE QUESTION FOR YOUR LEADERSHIP TEAM` | One question |

Rules that keep this working:

- **Ratings are inline labels ending in a full stop, before `Source:`.** The
  source regex anchors on a period or newline preceding the word "Source", so
  `ATTENTION: Yes. Source: Reuters | ...` parses and
  `ATTENTION: Yes | Source: ...` does not.
- **Every rating is optional in the parser.** A story with no ratings renders
  as a compact log entry, an action with no owner renders without badges. That
  is what lets an old-format post, or a bad month, degrade instead of shipping
  empty badge rows.
- **Section headers must start their own line.** `parse_sections` anchors on
  line starts precisely because "Looking ahead" and "Executive summary" are
  ordinary English — an unanchored match would cut the document at the first
  prose use and swallow everything after it. Both phrases are banned from prose
  in the prompt for the same reason.
- `SECTION_ALIASES` in `parser.py` maps old and misspelled headers to the
  canonical one. `ROBERTS TAKE` is there so posts written before the rename
  still parse.

### `From Robert's Desk` — the one section that must be Robert's

It was "Robert's Take" (2-3 sentences) and is now the signature section. The
CSS classes did **not** change with the rename: `.roberts-take`,
`.roberts-header`, `.roberts-body` are load bearing, because
`inject_take.py` finds the block through them to substitute the text typed in
the preview page. Rename those classes and injection silently no-ops — and the
failure mode is the *model's* draft publishing under Robert's byline.

The preview page pre-fills its textarea with the model's draft
(`_extract_desk_draft` in `generate-preview-page.py`), so the monthly job is
editing rather than writing from nothing. A `localStorage` draft still wins
over the pre-fill.

### Redrafting one section (`scripts/redraft_section.py`)

The preview page can send a single section back to Gemini instead of
regenerating the whole issue — pick the section, optionally type a steer, and
the block is rewritten in place. The staging filename does not change, so every
other section and the preview URL survive.

- **Only the four judgment sections are redraftable**, registered in
  `gemini.REDRAFTABLE_SECTIONS`: the Desk, Executive Summary, Looking Ahead,
  One Question. The reported sections are deliberately excluded — their
  items passed date rules, source-quality rules and cross-section deduplication
  during the monthly run, and a one-section rewrite reproduces none of that.
- **The redraft call is ungrounded** (no `google_search`). It works only from
  the issue as already written, so it can sharpen an argument but cannot
  introduce an event or statistic that never went through the sourcing rules.
- **Section specs live once**, as `_SPEC_*` constants in `gemini.py`, and are
  interpolated into both the monthly prompt and the redraft prompt. Never
  paraphrase a spec into the redraft path — the two would drift, and a
  redrafted section quietly following different rules is invisible.
- **Each redraftable section is rendered by exactly one function**
  (`_build_summary_section`, `_build_predictions_section`, …) so the redraft rebuilds a
  block identical to a full render.
- **`find_block()` counts div tokens** rather than regex-matching the block.
  These sections nest divs several deep and a non-greedy regex stops at the
  first inner `</div>`.
- **The FAQ is refreshed when a section it quotes is redrafted.** Looking Ahead
  feeds an FAQ answer, which exists twice — visible `.faq-a` and
  FAQPage JSON-LD. `FAQ_FED_BY` in `redraft_section.py` updates both, using
  `renderer.faq_plain` / `faq_join` so the scrubbing rules match exactly.
  Its question strings must match `faq_candidates` in `renderer.py` verbatim.
- **Nothing is written unless the redraft parsed and rendered.** A response that
  does not fit the section's format leaves the issue untouched.
- The preview picker is generated from `REDRAFTABLE_SECTIONS`, but the
  `workflow_dispatch` choice list in `redraft-section.yml` is hand-maintained —
  Actions cannot generate it. Adding a section means editing both.

### Adopting a new Gemini model without a code change

> **Superseded 2026-11-11 by the model scout.** Models are no longer adopted by hand. The leader
> lock to `gemini-2.5-flash` is gone; instead `utils.resolve_model_order()` only ever leads with a
> PROVEN model: the baseline plus models `scripts/model_scout.py` has qualified (probe: callable
> on the free tier and search-grounded; trial: a full issue passes a completeness gate). Weekly
> `model-scout.yml` also re-tests the leader and demotes it if it stops working; rejected models
> are retried after 14 days (probe failures) or 30 days (poor issue). Models under 200 daily
> requests (e.g. `gemini-3.8-flash`: 20) and Lite/Pro models never lead. The preview page shows
> scout status and offers Pin / Back to Auto / "Test for new models now". Tests:
> `python3 scripts/test_model_scout.py` (offline). The text below is the older design and
> background; the discovery/limit-prompt UI it describes is dormant because `available` stays empty.


`blog/model-config.json` holds the model order and per-model daily limits.
`gemini.py` reads it via `load_model_config()`; `MODELS_TO_TRY` and
`MODEL_DAILY_LIMITS` are only the fallback for a repo with no config yet. The
approval page reads the file and writes it back through the GitHub Contents API
with the same PAT that dispatches workflows — which is what makes adopting a
newly launched model a UI decision instead of an edit here.

What can and cannot be discovered drives the whole design:

- **The model list can be.** `GET /v1beta/models?key=…` returns everything the
  key can call, so a new model appears on the next run and is recorded in
  `available`.
- **Rate limits cannot.** That response carries names and token limits but no
  RPD/RPM/TPM and no free-tier flag, and no other Google API exposes them. So
  the page *asks* for the new model's daily limit and refuses to adopt without
  one. Do not invent a default for an unknown model. `_quota_help_html()` renders
  the how-to-find-it steps, written once and used beside **both** limit inputs so
  the two cannot drift — and it leads with the project selector, because quotas
  are per Cloud project and that is the step people miss.
- **Whether a new model is better cannot be either.** flash-lite was available
  and produced a materially worse issue. So a new model is **offered, never
  adopted automatically**, and adopting it pushes the old order down into the
  fallback chain rather than replacing it — a bad new model degrades to what
  was already working.

Other things that matter:

- **The offer is filtered hard, and only ever shows models NEWER than the
  current leader.** A first run listed seventeen "new" models: image
  generators, the Gemma family, `-latest` aliases, `-001` version pins, and
  `2.0-flash-lite`, which is *older* than what we lead with. An offer that long
  is noise, and noise gets dismissed unread. `is_text_generation_model()` plus a
  version comparison cut that to four. `_MODEL_EXCLUDE_TOKENS` is a token
  denylist rather than a name list, so a future `gemini-4.2-flash-image` is
  filtered by `-image` with no edit.
- **`-latest` aliases are excluded deliberately.** `gemini-flash-latest` would
  track the newest flash automatically — which sounds like the longevity goal,
  but it would change the model under a published issue with no decision point,
  and the whole reason a new model is offered rather than adopted is that
  availability is not quality.
- **The question is not "is it newer" but "does it cost headroom".** Free-tier
  Pro limits are tens of requests a day against Flash's thousands, so adopting
  a Pro model would remove most of the daily budget. The panel shows the
  CURRENT model's limit beside the new one, computes the delta live as the
  number is typed (green for a gain, amber under 50% loss, red beyond), and
  `modelTierRisk()` warns from the model NAME before any lookup — pro and lite
  each get a specific caution. A cut of more than half needs an explicit
  `confirm()`; it is an informed decision, not a blocked one, because the
  budget does not recover until midnight Pacific.
- **The panel hands over a COPY-PASTE PROMPT, not instructions.** Step-by-step
  console directions told the reviewer where to click; the prompt answers the
  question. It is built from the models actually in play, names the current
  model and its recorded limit, asks for RPD/RPM/TPM plus the percentage change,
  and asks for uncertainty to be stated rather than estimated — a confidently
  wrong RPD drives a quota bar that is confidently wrong too.
- **RPM is captured but is not the constraint.** This pipeline peaks at roughly
  three requests inside a minute (the 400/404 retry is immediate, the transient
  retry waits 45s, the fallback waits 30s) and the `blog-pipeline` concurrency
  group serialises runs, so anything from about 5 RPM up is untouchable. The
  field exists because free-tier RPD is often IDENTICAL across candidate models —
  all four offered in one run were 1500 RPD — so RPM is sometimes the only
  number that differentiates them, and because a future low-RPM model would
  throttle a single generation.
- **The JS lives inside a Python f-string.** `"\n"` there is interpreted at
  render time and becomes a real newline inside a JS string literal, which kills
  the entire script block — every button on the page, silently. Write `"\\n"`.
  Run `node --check` on the extracted `<script>` after touching this file.
- **The help block leads with the rate-limits doc, not the console.** For a
  model the project has never called there is usually no console quota row yet,
  so `_RATE_LIMIT_DOC` is the only place the number exists *before* adoption —
  which is exactly when the decision is made. The console step follows, to
  confirm what the project actually has.
- **Adoption must be reversible.** The chain is listed under the leader with a
  `Lead` button on each fallback, so any model can be promoted back. Adoption
  was one-way at first, and a leader with no free-tier quota then left the
  pipeline burning two requests and 75s per run with no remedy in the UI at all
  — the only way out was hand-editing `blog/model-config.json`.
- **Dismiss applies to the SELECTED model only.** It used to dismiss every
  offered model at once and permanently; three models vanished from one press of
  a button labelled "Not now". It now reads "Hide this one".
- **The offer is a dropdown, not a label.** Discovery can return several newer
  models at once, and a single "Lead with it" button taking the first would
  adopt something never chosen.
- **A listed model is not necessarily a callable one.** `ListModels` reports
  what the key can SEE, not what it may call. `gemini-3.1-flash-lite` was
  offered, adopted, and then returned 429 on every request — no free-tier quota
  on that project. A 429 on the CONFIGURED LEADER early in the day is almost
  never rate limiting, so it prints `LEADER UNUSABLE` naming the request count
  and telling the reviewer to revert; without it the pipeline quietly spends two
  requests and ~75s on an unusable model on every single run.
- **Discovery runs after the issue is generated and fails silently.** It is a
  convenience; it must never be able to stop a run.
- **A malformed config falls back to the constants** rather than raising —
  verified for broken JSON and for wrong types.
- **`dismissed` is permanent** for that model, so declining an offer does not
  re-prompt every month.

### Gemini quota — requests per day, on the approval page

The free tier is **not a monthly token pool**. It is rate limits: requests per
minute, tokens per minute, and requests per **day**. Repeated test runs hit the
daily request count long before anything else, so that is the only number the
preview page shows.

- **A run is not a request.** One generation can fire several — a 503 buys the
  same model a second attempt, a fallback tries the next model, a 400/404
  retries without grounding. `record_gemini_request()` is called at the HTTP
  call itself in `_call_gemini`, so redrafts and regenerations count too.
- **The ledger is `blog/staging/usage.json`**, committed by all three workflows
  (`git add blog/` and `git add blog/staging/`), keyed by **Pacific** date
  because that is when Google resets the quota. Keeps 60 days.
- **Writing it can never lose an issue**: every failure path returns quietly
  with a NOTE in the log.
- **The page re-fetches the ledger on load** rather than trusting the value
  baked in at generation time — a redraft makes requests without regenerating
  the page.
- **Limits are PER MODEL and separate.** `MODEL_DAILY_LIMITS` in `utils.py`
  carries the free-tier defaults (flash 1500, flash-lite 1000). Ten flash
  requests and five lite requests are `10/1500` and `5/1000`, not fifteen
  against one number — a combined bar would misreport both, and would hide that
  a fallback run does not spend the leader's quota. The panel renders one row
  per model used today, each with its own bar and its own editable limit.
- **Defaults are overridable per model**, kept in `localStorage`, because Google
  assigns quotas per Cloud PROJECT and no longer publishes a universal table. Free-tier limits vary
  by model and change over time; inventing a number would produce a confident
  percentage that is wrong. Saved in `localStorage`, and until it is set the
  panel shows the raw count and asks for it. Green under 60%, amber to 85%, red
  above.
- **It counts only this pipeline, and says so on the page.** An API key belongs
  to one Google Cloud project and every app using that key draws on the same
  quota, so anything else is invisible here. The authoritative view is Cloud
  Console → APIs & Services → Generative Language API → Quotas, linked from the
  panel.

**What of Robert's own writing reaches Google.** Only the redraft steer box.
`inject_take.py` runs in `approve-blog.yml` — at approval, after every Gemini
call — so the Desk text goes straight into the published HTML and is never sent.
The redraft guidance field IS sent with the issue on every redraft, and the free
tier permits human review and training on submitted data, so the box carries a
warning saying exactly that. Keep it that way if the redraft path changes.

### The approval page must never reload itself with `location.reload()`

`blog/staging/preview.html` sits at a fixed URL and is **replaced on every
run**, while GitHub Pages serves it with a ten-minute `max-age` that cannot be
overridden from the repo. So a same-URL reload can legitimately be answered
from cache, and the reviewer is left looking at the previous run's issue with
the previous run's "Generated" stamp.

**Every reload path in `generate-preview-page.py` goes through
`forceRefresh()`**, which navigates to `location.pathname + "?v=" + Date.now()`
— a URL never requested before cannot be in any cache, browser or CDN. It is
built from `pathname`, not `href`, so repeat presses don't stack params.

- The Force Refresh button used to re-point only the **iframe** `src`. That
  reloads the draft but leaves the approval page itself — including the stamp,
  which is rendered server-side — exactly as cached. The one control meaning
  "show me the current version" could not change the one field you would check
  to see whether it had worked.
- The regenerate poller is the same trap in reverse: it proves a new page
  exists with a cache-busted `fetch`, announces "New version ready", and then
  must not reload in a way that can be served the old one.
- `forceRefresh()` calls `flushTake()` first. The Desk textarea saves on a
  400ms debounce, so the last keystrokes before a refresh would otherwise be
  lost — and the Desk is the one section that is genuinely Robert's.
- `checkForStalePage()` compares the baked-in stamp against a `no-store` fetch
  of the live page and raises the amber bar. It guards on `#stale-bar` so two
  warnings can't stack.
- The iframe's load handler is attached in JS. As an `onload=` attribute it
  threw `ReferenceError` on every load, because an iframe with an empty `src`
  fires `load` for `about:blank` while the page is still parsing — before the
  script at the end of `<body>` exists.

**Force Refresh button asks GitHub first (`pressRefresh()` in `generate-preview-page.py`).** If a regenerate, redraft or monthly run is queued or in progress
it stays on the page and shows "Not ready yet ... started M:SS ago" with a link to the run; the elapsed time is recomputed on every press. With no saved
token, no active run, or an unreachable GitHub it reloads exactly as before. `forceRefresh()` itself is unchanged: the stale-page bar and the
"new version is live" path call it directly and must never be blocked.

### Preview page tracks the real GitHub run (regenerate and redraft)

Added 2026-11-11. Completion used to be guessed by searching the live page for the text
"Regenerated with custom prompt", which a redraft never writes (so redrafts hung or reloaded
onto old content) and which could not see a failed run.

- Every `preview.html` carries `<meta name="preview-run" content="<run id>">`. A job is DONE
  when the live page's run id differs from the one live at dispatch time; it FAILED when the
  GitHub run ends in anything but success (read through the Actions API with the dispatch
  token; the failing step name is shown).
- The pending job lives in `localStorage` (`blog_pending_job`), so closing or reloading the
  page resumes the watch (`resumeJob()`); a page that is already the new result clears it.
- Our run is the first run of that workflow not in the `known` id list captured before
  dispatch (no dependence on clock agreement between browser and GitHub).
- All blog workflows push through `scripts/git_push_retry.sh` (rebase and retry), because
  `keepalive.yml` and other pushes are outside the `blog-pipeline` concurrency group.
- JS tests: the job logic is plain JS in the f-string; after editing run `node --check` on the
  extracted `<script>`.

### Canadian Spotlight leads with brands the reader knows

The section kept filling with federal programs and AI vendors (Cohere, Ada,
Coveo, Mila). Both are credible; neither is a name a reader meets in daily life,
so the one section meant to feel local read like industry trade press.

`CANADIAN_HOUSEHOLD_BRANDS` in `utils.py` is the single source — banks,
telecoms, retailers, airlines, energy, food. It is used **twice**: interpolated
into the Spotlight spec so the model knows the universe, and matched by
`is_household_canadian_brand()` so `renderer.py` orders those items first. Same
pattern as `STOCK_VOICE_PHRASES`; if the two drifted, the prompt would ask for
one thing and the ordering would reward another.

- **The spec selects in priority order**: household-name adopters first (aim for
  2 of 3), government second (still routed here, but at most one slot unless
  brand stories are short), Canadian AI vendors last.
- **What earns a slot is a described deployment**, not an investment. "Bank X
  launched an assistant handling Y% of service conversations" qualifies; "Bank X
  is investing in AI" is the filler this is meant to replace.
- **The renderer sorts brands first anyway.** `sort()` is stable, so within each
  group the model's own ordering survives. This covers the case where it finds
  the right stories and lists them in the wrong order.
- **`SPOTLIGHT BRANDS:` in the run log** reports how many items named a
  household brand, and says so plainly when none did.
- **The spec tells the model HOW to search, not just what to prefer.** A priority
  list alone did not work: the first run after it produced three government items.
  A generic "Canadian AI news <month>" query returns federal announcements because
  Ottawa publishes constantly and ranks for those terms, so the spec asks for a
  separate query per company ("RBC artificial intelligence", "Telus AI customer
  service") worked through sector by sector, and says to stop and search brands
  after two government items. Same lesson as the developments section.
- **"MANDATORY here" is a routing rule, not a quota.** It means a government item
  belongs in this section rather than Key Developments — not that the section must
  be filled with them. Spelled out in the spec because the model read it the
  other way.
- **Matching is word-boundary** so "Bell Canada" cannot fire inside "Campbell".
  It is used for ordering and reporting only — nothing is ever dropped for
  failing it, which is what makes a loose match acceptable here.
- **Nothing is padded to hit the quota.** The spec says so explicitly: a brand
  item cited to a vendor blog is worse than a well-sourced government item, and
  the sourcing allowlist applies to this section unchanged.

### Sources — an allowlist, and the wire distinction

`is_acceptable_source()` in `utils.py` is an **allowlist**: a development is
dropped unless its citation is a known publication, a government or regulatory
body, the subject's own newsroom, or a press-release wire. Five issues ran on a
blocklist and each one found a new way past it ("Signal49 Research",
"BenchLM.ai", "Analytics Vidhya"), because those names are arbitrary and no
pattern can anticipate them. The cost is intended: a month with little primary
reporting yields a thin issue to regenerate, not a full one nobody can check.

**Press-release wires are acceptable sources but never independent ones.** CNW
and GlobeNewswire are how Canadian companies actually issue announcements, so
dropping them discards real primary material — but they carry a release
verbatim for a fee, so counting them as journalism would let a month of pure
corporate PR report itself as independently sourced.

- `_NEWSWIRE_NAMES` / `is_newswire()` are **deliberately separate from**
  `_KNOWN_PUBLICATIONS`. Adding a wire to the publication list would flip it to
  "independent" in the tally and silently defeat the WEAK SOURCING warning.
- Wire *journalism* is a different thing: Reuters, Bloomberg and Canadian Press
  employ reporters and stay on the publication list.
- In `renderer.py` the newswire test runs **before** the publication test, and
  scores first-party. The run log breaks it out — `5 first-party (2 via a
  press-release wire)` — because "first-party" alone hides how much of the
  month came through PR.
- `"cnw"` is exact-match only; three letters would collide with ordinary words.
- **Corporate newsrooms stay in `_KNOWN_PUBLICATIONS` but never count as
  independent.** `_FIRST_PARTY_NEWSROOMS` / `is_first_party_newsroom()` are
  tested *before* the publication branch in the tally, exactly like the wires —
  Microsoft Source reporting a Microsoft partnership has a stake in the story.
  A run scored `2 independent` on Hugging Face and Microsoft Source, which
  suppressed `ALL FIRST-PARTY` on an issue where every development was in fact
  first-party. The tally was reporting the opposite of the truth on the one
  number the reviewer steers by.

### The model sometimes writes the issue twice

`parse_sections` records only **first** occurrences, and the last section runs
to end-of-document — so a duplicated issue lands entirely inside the final
section. A real run put 9,776 characters into `ONE QUESTION FOR YOUR LEADERSHIP
TEAM`, and the closing question published with a raw ALL-CAPS header inline in
its own text.

Guarded in both places, like the future-date rule:

1. **Prompt** — `WRITE THE ISSUE EXACTLY ONCE` in the OUTPUT FORMAT block.
2. **Parser** — any header found *after* the last known header start marks a
   restart, and the document is truncated there with a `DUPLICATE ISSUE:` line
   naming how much was discarded.

Detection uses the anchored `_find_header` pattern, not a loose search, so
ordinary prose cannot trigger it.

`WEAK SOURCING` fires when a development carries **no usable source line at
all**, and it means what it says: regenerate, or cut those items. It does *not*
fire on first-party citation. It used to demand two independent publications and
call anything less "effectively unsourced", which fought the section's own
definition — `KEY AI DEVELOPMENTS` is specified as company announcements, so
first-party citation is its natural state, and Hugging Face disclosing a Hugging
Face incident is the authoritative source rather than a weak one. It fired on
accurate issues, and a warning that fires on good issues stops being read.

`ALL FIRST-PARTY` is the softer replacement: it notes when nothing in the month
was independently reported, so anything a company would have reason to spin is
uncorroborated. A prompt for a closer read, not a blocker.

**Sourcing failures started in `KEY AI DEVELOPMENTS` and have since reached the
Spotlight too.** For five runs the aggregators (BenchLM.ai ×3, Analytics Vidhya,
ThursdAI ×3) all landed in the global section while the Canadian section cited
BetaKit, Mila and the Government of Canada correctly — but a later run cited an
ISED funding program to a business-services blog and Quebec Law 25 guidance to a
marketing site, when both bodies had announced them themselves. Do not assume
the Spotlight is safe; it is still parsed **flag-only**, so a bad citation there
publishes with nothing but an `UNRECOGNISED SOURCES` line. Hence the
government-source rule in its spec: cite the body's own page.

The developments spec tells the model **how to search**:
a roundup is a lead to follow, not a result to discard — the old "discard it"
rule threw away the lead along with the bad citation, leaving nothing and a
quota of 5-6 to fill — and it asks for one search per beat rather than one
"AI news <month>" query, which returns roundups because roundups are what match
it. Prohibition alone was escalated four times and never worked.

**Regulators must be recognised by their full legal names.** Several were known
only by abbreviation, so `OSFI` passed while `Office of the Superintendent of
Financial Institutions` was flagged unrecognised — and would have been *dropped*
from a development. That is the name a regulator publishes under, and the
Spotlight spec now tells the model to cite these bodies directly, so
`is_government_entity()` has to know them or the rule generates warnings on
correct behaviour. It matches `office of the`, `superintendent of`,
`privacy commissioner`, `commission d'`, `radio-television` and similar.

**Documentation is not an announcement.** `is_documentation_source()` rejects
help centres, docs pages, `Microsoft Learn`, release notes and API references,
and it is checked *first* in `is_acceptable_source` — those names carry the
company's own name, so every other test would wave them through. A run cited a
ChatGPT Work launch to "OpenAI Help Center": undated evergreen material used as
evidence that something happened that month. Matched on specific phrases, never
on bare "learn" or "support", which would fire inside real publication names.

Two rules that keep the allowlist from refusing real journalism:

- **`_KNOWN_PUBLICATIONS` is matched on WORD BOUNDARIES, not raw substring.**
  `intel` (the chipmaker) was firing inside `futurum intelligence`, so any source
  named "… Intelligence" was silently accepted as Intel's newsroom — and
  analyst-style names ending in "Intelligence" are exactly what the allowlist
  exists to catch. Boundaries keep `CBC News` matching `cbc`. The hazard note
  below said "three-letter"; `intel` is five, which is how it survived.
- **`_KNOWN_ABBREVIATIONS` is matched exactly, and must stay out of
  `_KNOWN_PUBLICATIONS`.** That set was matched as a *substring*, so a
  three-letter key in it would fire inside unrelated names. `TNW` (The Next
  Web) carried a real story that was dropped because only the long form was
  listed.
- **A domain that names a known outlet is that outlet.** The bare-domain test
  runs *after* stripping the suffix and asking `is_recognised_publication`,
  including a camelCase split, so `Reuters.com`, `BetaKit.com` and
  `TheGlobeAndMail.com` survive while `Fintech.ca` and `BenchLM.ai` do not.
  `.ca` belongs in that TLD list — it is the likeliest bare domain a Canadian
  publication will meet, and it was missing.

### The headline must never be prompt text

A run published `Find a significant Canadian AI-related event from July 2026
that can be stated as a specific claim` as its **H1, page title, og:title and
URL slug**. The model echoed roughly a hundred lines of instructions before
writing `INTRODUCTION`; it never wrote a standalone `HEADLINE` line, so
`parse_sections` fell through to its **unanchored** search, matched the word
inside the echoed text, and made 6,340 characters the HEADLINE section.
`_clean_headline` takes the first line of that section, and the instruction it
found passed every existing check — right length, four real words, not a
generic opener.

Guarded at both ends, and neither guard alone is enough:

1. **Size.** A HEADLINE section over 400 characters is a parse failure, not a
   headline. It is rejected before `_clean_headline` sees it.
2. **Shape.** `_INSTRUCTION_OPENERS` rejects imperative openers (`find`,
   `write`, `select`, `include`, `ensure`, `do not`, …) and
   `_INSTRUCTION_PHRASES` rejects instruction wording. A news headline is
   declarative; an imperative one came from the prompt.

Both print `PROMPT ECHO:` and fall back to the month title. Rule 0 in the
prompt already bans reusing its wording — this is the parser guard for when
that does not hold, same as the date and duplicate-issue rules.

### The headline is written before the filters run

`HEADLINE` comes from the model, but the date, source-quality and dedup filters
run afterwards — so a dropped story can leave the title promising something the
page never delivers. Two diagnostics in `renderer.py`, deliberately tiered:

- `TITLE MISMATCH` — **none** of the headline's distinctive terms appears
  anywhere in the issue.
- `TITLE NOT REPORTED` — they appear only in the introduction or commentary, so
  no development or spotlight item actually covers the headline.

**Warn only when nothing matches, never when one term is missing.** Requiring
every term to appear flagged a correct headline over a synonym: the title read
"…$700M for SMEs" and the introduction said "small and medium businesses". One
match is enough to prove the headline belongs to the issue.

**Metonyms and figures are matched too, because one term is not a sample.** A
headline reading "Ottawa commits $500M to AI compute access" has exactly one
capitalised word, so "none matched" and "this one word is phrased differently"
were the same test — and it fired on a correct issue whose Spotlight carried the
story as "Government of Canada (ISED)". `_title_synonyms` maps `ottawa` to the
federal-government wordings, and figures in the title (`$500M` → `500`) are
extracted as terms so a numeric claim can carry the match on its own.

### Coverage month is a dropdown, and the year list needs extending

`monthly-blog.yml` takes the coverage month as two `choice` inputs
(`coverage_month` + `coverage_year`) rather than a free-text "June 2026".
Actions has **no date input type** — `string`, `choice`, `boolean` and
`environment` are the only ones, and GitHub renders the form — so a calendar
picker is not available, but a dropdown removes the typo.

That is worth more than tidiness. `generate-blog.py` parses the value with
`strptime("%B %Y")`, so `Jul 2026` or `July, 2026` raised `ValueError` and the
run silently covered the **current** month behind a single `WARNING` line,
while `July 2062` parsed cleanly and would have generated a nonsense issue.

- `'(normal run)'` and `'(current year)'` are the sentinels. A `choice` input
  always sends a value, so "blank means normal" needed an explicit option.
- Inputs are read via `env:` rather than interpolated into the shell, so a
  value arrives as data, not as code.
- A year chosen without a month prints a NOTE and is ignored — a half-finished
  override should not quietly run the current month.
- **The year list is hand-maintained** (`2026`–`2030`), like the
  `workflow_dispatch` choice list in `redraft-section.yml`. Actions cannot
  generate options. Extend it before 2031.
- Scheduled runs pass no inputs at all, so the `-n "$IN_MONTH"` guard is what
  keeps the cron path on the current month. Don't drop it.
- `regenerate-blog.yml` deliberately keeps `coverage_month` as a **string**: it
  is dispatched by the preview page's Regenerate button, which sends a composed
  `"July 2026"` through the API. Converting it would break that call.

### The fallback model degrades judgment, not facts

`utils.DEFAULT_MODEL_ORDER` leads with `gemini-3.5-flash` (since 2027-01-01; the 2.5 models
answered without searching); the fallbacks reliably produce
the *reported* half of an issue and flatten the *judgment* half — strategic
reads, the Desk, the predictions — into restated news. Since the judgment half
is the product now, availability must not silently buy a weaker issue:

- A transient status (`_TRANSIENT_STATUSES` — 429/500/502/503/504) buys the
  same model **a second attempt after 45s** before the run falls back. A 503
  means busy, not broken; Google's own message calls the spike temporary. One
  issue was generated by flash-lite because a single 503 dropped it a tier.
- When a fallback model is used, the run log prints `FALLBACK MODEL:` naming
  which sections to read closely. Check for that line before trusting an
  issue's analysis.

### Dates — nothing may be reported before it happens

The scheduled run fires on the **1st of the month** (`monthly-blog.yml`
gates on `CURRENT_DAY = 1`) and reports the month that just ended, so every
event is already in the past. A normal run covers the previous month on any
day. A month still in progress can only be asked for by choosing it in
`coverage_month`, or through `regenerate-blog.yml`, which has no day check and
defaults `coverage_month` to the current month. The prompt demands
the obvious gap-fill.

Guarded in two places, deliberately:

1. **Prompt** — a `CRITICAL FUTURE-DATE RULE` naming today's actual date, and a
   reminder in the developments spec. It tells the model that forward-dating is
   fabrication rather than forecasting, that predictions belong in Looking
   Ahead, and that such items are discarded before publication.
2. **Parser** — `_drop_future_dated()` removes any development dated after
   today, because a prompt rule is not a guarantee.

Details worth knowing before changing it:

- Items carry no year. `_resolve_item_date()` resolves one from the coverage
  date by trying the year either side and taking the closest, so a December
  item in a January issue does not land eleven months out.
- The filter is **skipped when `coverage_date` is None** — without a year there
  is no way to resolve "August 12", and guessing is worse than not checking.
  `renderer.py` passes `coverage_date or current_date`.
- Comparison is strictly `>`, so a same-day item survives. Undated items and
  unparseable dates survive too — an unreadable date is not evidence.
- Only **developments** are filtered. Spotlight items carry no dates, and
  adoption stats carry source years, not event dates.
- Dropping is loud: the parser prints a summary explaining the mid-month cause,
  and `renderer.py` warns when fewer than 4 developments survive. The visible
  symptom is a thin issue, and without that the reviewer assumes a bug.

### Brand — one definition in `utils.py`

Since 2026-11-17 the blog is published by the Business brand. `BRAND` ("AI With Robert for Business: The Briefing"), `BRAND_SHORT`
("AI With Robert for Business"), `BRAND_TAGLINE`, `AUTHOR` and the publisher constants (`PUBLISHER_NAME`, `PUBLISHER_ID` =
`https://biz.aiwithrobert.com/#business`, `PARENT_ID` = the hub's organization id, `publisher_jsonld()`) live in `utils.py` and are imported
by every generator. **Never hardcode the publication name.** The blog stays at www.imetrobert.com/blog/ (moving it to the Business domain
was considered and deferred: GitHub Pages has no real redirects). The personal homepage (index.html, css/style.css, /favicon.svg) keeps its own look.

- `BRAND_SHORT` is a space alias, not a second brand (nav bars, breadcrumbs, the post SEO title).
- **Casing (decided 2026-11-29):** the Business brand is written "AI With Robert for Business" (capital W) everywhere new, matching the Business site and the invoicing app. Issues published before 2026-11-30 and the generated `blog/index.html` keep the old lowercase until the next publish regenerates the index; never find-and-replace "with" blindly, and "AI with Robert" for the Seniors site and main-site references stays lowercase on purpose.
- Logo and icons for blog pages are the Business logo: `blog/logo.svg`, `blog/logo-512.png`, `blog/favicon-16x16.png`, `blog/favicon-32x32.png`,
  `blog/apple-touch-icon.png` (copied from the aiwithrobert-biz repo; `blog/og-blog.jpg` is that site's share card). Pages link `/blog/favicon-32x32.png`,
  not `/favicon.svg`. The social card (`og_image.py`) is the lockup `headline="AI With Robert"` over `subhead="for Business"`.
- Issues, the index and the pillar pages name AI With Robert for Business as schema.org `publisher` (Organization, same `@id` as the Business site);
  Robert Simon stays the `author` (Person, same `@id` as everywhere else).
- Prompts (`gemini.py`, `linkedin_post.py`) use `{BRAND}`; the LinkedIn promo audience is unchanged (the Business site's small-business owners).
- **The archive WAS re-branded** (reverse of the earlier rule) by `scripts/rebrand_blog_biz.py` (idempotent): favicon links, `og:site_name`, the nav
  name, the logo alt text, the breadcrumb and the publisher in the JSON-LD. Issue titles, headlines and body copy are historical text and were left alone.
  Run it again after any change to `BRAND`, `BRAND_SHORT` or the publisher.
- Traffic tags stay `imetrobert-blog/...` so the toolkit's "Where leads come from" keeps working.

### Sharing — always the permalink, never `latest.html`

Posts carry a share row at the end of the issue (`_build_share_row` in
`renderer.py`); the blog index carries one on the latest-issue card and two
buttons per archive row (`_share_hrefs` / `_permalink` in `blog_index.py`).
LinkedIn, email, copy link, and the OS share sheet on mobile.

**Every share target must be the dated permalink.** A post is served at both
`/blog/posts/YYYY-MM-DD-slug.html` and `/blog/posts/latest.html`, and
`latest.html` is a rotating alias — same URL, different article next month. So:

- Posts build their links from `canonical`, never `location.href`.
- The blog index builds them via `_permalink()`, which prefers
  `canonical_filename` — `posts[0]` is read from `latest.html` and its
  `filename` really is `latest.html`.
- This is the same reason the index already links the newest issue by its
  permalink, and why social platforms caching OG data per URL makes a shared
  alias actively wrong rather than merely stale.

Other things that are deliberate:

- LinkedIn and email are plain `href`s resolved at build time, so they work
  with JavaScript off. Only clipboard and the share sheet need scripting.
- `.share-native` renders `hidden` and is revealed only if `navigator.share`
  exists, so desktop never shows a button that would do nothing.
- Archive-row buttons sit **outside** the row's `<a>`. Interactive elements
  nested in a link are invalid, recover unpredictably, and can leave a keyboard
  user unable to reach them.
- There is no "copy the full issue text" button and no prompt cards. The
  "Work this issue with your own AI assistant" section was removed — it never
  reached a published post, so nothing in `blog/posts/` carries it.
- To fix a typo in an already-published post: `scripts/fix_old_posts.py`
  exists for bulk fixes; for a one-off, editing the specific
  `blog/posts/YYYY-MM-DD-*.html` file directly is fine since nothing
  regenerates already-published posts automatically.


## Rolling back a published issue and rerunning it

For when an issue is approved and a big fault shows up afterwards. The "nothing pending" page (blog/staging/preview.html)
shows a **Roll back <issue>** button once an issue is published. It fires `rollback-blog.yml` -> `scripts/rollback_post.py`:

- The post's URL becomes a noindex redirect stub to /blog/ (shared links land on the blog home). The stub is skipped by the
  index, feed, llms.txt and sitemap because those scripts skip noindex meta-refresh pages by what they are. It stays a stub
  after the replacement publishes (the new issue has a new filename).
- `latest.html` points at the newest remaining issue; index, feed, llms.txt, adoption page and sitemap are rebuilt.
- The survey wave(s) the approval recorded are undone by comparing `data/survey.json` in the post's first commit with its
  parent (replaced waves are restored). If no waves remain, the Canadian AI Pulse page is deleted.
- It refuses unless the file is the newest published issue, no draft is waiting in staging, and an earlier issue remains.
- The review page then shows **Rerun <month>**, which fires `monthly-blog.yml` with `force_run=true` and the issue's own
  coverage month (a December issue always reruns November, whatever today's date). "From Robert's Desk" starts blank.
- Tests: `python3 -W ignore scripts/test_rollback.py` (also run by the Blog tests workflow).
- The button only appears after approve/discard rewrites the placeholder; the page is also rewritten by this feature's PR.

## Promo kit and reply helper
After the main LinkedIn draft, `approve-blog.yml` runs `scripts/promo_kit.py` (continue-on-error): 3 alternative hooks, a Quebec-French post, and 3 follow-up posts (days 8/15/22) written from the issue only, each mapped to one Business-site page from `TARGETS`. Links are built in code with `utm_source=linkedin` and `utm_campaign=issue-YYYY-MM[-dN|-fr]`. The page shows them under the LinkedIn card with copy buttons and calendar reminders (a one-event .ics built in `write_nothing_pending_placeholder._ics`). `scripts/reply_helper.py` drafts 3 replies to a pasted comment. Tests: `scripts/test_promo.py`. Rollback deletes `promo.json` and `reply.json`.

## LinkedIn promotion draft

When an issue is approved, `approve-blog.yml` runs `scripts/linkedin_post.py` (continue-on-error, so it can never block a
publish). It drafts a LinkedIn post and a separate first comment (with the permalink and `utm_source=linkedin`) from the
issue's own text only, with no search and no outside facts, and saves `blog/staging/linkedin.json`. The "nothing pending"
page (`write_nothing_pending_placeholder.py`) shows it with Copy buttons, an Open LinkedIn link and a comments box.
"Rewrite with my comments" fires `linkedin-post.yml` (same script with the comments; the previous draft is sent along) and
the page polls `linkedin.json` until the new version lands. Plain text only (LinkedIn ignores markdown), no link in the post
body, no emoji. A draft for an older issue is not shown, and rollback deletes it. The first draft for an already-published
issue can be made by running **Redraft LinkedIn post** with the post filename and blank comments.
Tests: `python3 -W ignore scripts/test_linkedin.py`. Failures appear in the run log as kind `linkedin`.

## Related reading block
Every new issue gets `utils.related_pages_html()` (three Business-site links, `RELATED_PAGES`) just before the feasibility CTA; links carry `utm_campaign=issue-YYYY-MM-related`. The LinkedIn text builder ignores it (`related-pages` is stripped in `linkedin_post.issue_text`). Past issues do not have it.
## Plan-changes page
`scripts/pillar_plans.py` (called from `blog_index.update_blog_index`, failures only logged) writes `blog/ai-plan-changes.html` from every "New in Your AI Subscription" card in the published issues, newest first, with source and a feasibility-check button (`utm_campaign=plans-page`). It writes nothing until an issue has that section (December 2026 onward); it is in the sitemap and llms.txt only when the file exists. Test: `test_plans_page_lists_subscription_items_only_when_present` in `scripts/test_pipeline.py`.

## Gemini quota guard (added 2026-12-01)
Why: on 2026-11-30 three regenerates and a monthly run in one Pacific day got `429` from `gemini-2.5-flash`, and each failed run kept re-asking the same dead models for 10+ minutes. The pinned model is a full Flash model; the jobs repo measured about 20 requests a day for those on a free key (not official, varies by project), so the "1500" in `blog/model-config.json` is not the real cap.
- `gemini._call_gemini` remembers a refused model: 429 for 4 minutes (`utils.REFUSAL_MEMORY_SECONDS`, so a busy minute cannot take the model away for the whole run), 404 for the rest of the process. Later calls skip it with no request and no 30 s wait. `plan_research.py` stops researching further vendors when every model has been refused.
- Plan research is cached in `blog/staging/plan-research-cache.json` for 72 hours (`utils.PLAN_RESEARCH_MAX_AGE_HOURS`), same month only, never when empty. A regenerate reuses it and skips about 6 search-and-read calls. `FRESH_PLAN_RESEARCH=1` in the environment forces a new search. Lite models were NOT used for research on purpose: the code notes they ignore the line format the parser needs.
- `usage.json` now records `refused` (model: requests served before Google refused it that day) and failed runs commit it (`scripts/commit_runlog.sh`). The preview page shows a red warning above Regenerate after a refusal, and an amber one at 15+ requests.
- Google's daily quota resets at midnight Pacific = 3:00 AM Eastern. Test: `python3 scripts/test_quota_guard.py` (runs in Blog tests).

- Optional drafts use a Lite model first (2026-12-01): the LinkedIn draft, promo kit, comment replies and content-gap report make no search calls, so `utils.draft_model_order()` puts `LITE_DRAFT_MODELS` (gemini-2.5-flash-lite, its own daily pool, not the Flash one) ahead of the usual chain, which stays as fallback. The issue, regenerates and redrafts do not change. Drafts may read slightly flatter; you review them before posting.
- Model Scout runs monthly (the 15th) and only PROBES. The full trial (as costly as an issue) runs only when you press "Test for new models now" (`SCOUT_FULL_TRIAL=1` for manual runs). A scheduled probe that passes is logged but never promoted.

## Human-first writing (core editorial rule, 2026-12-01)
`_EDITORIAL_PREAMBLE` in `scripts/gemini.py` now carries a "HUMAN-FIRST WRITING" block that outranks the style rules: write like a knowledgeable person who understands running a small business, for independent professionals and consultants, owners of 1 to 20 employees, service and professional-services firms in the West End, Greater Montreal and across Canada. Guiding principle: write for the business owner, not for the AI industry. The preamble reaches the monthly prompt, the custom (regenerate) prompt and section redrafts. It does not loosen the ban on invented anecdotes. Test: `scripts/test_prompt_rules.py`.


- No negative stories about Bell Canada (Robert's editorial decision, 2026-12-01): an OFF-LIMITS block in `_EDITORIAL_PREAMBLE` tells the model to leave them out silently, and `utils.negative_bell_sentences` + a "BELL CHECK" log line in `scripts/generate-blog.py` flag any sentence that still pairs Bell with a negative word. It flags only, never edits. Skim the issue for Bell before approving; the prompt is a request, not a guarantee. Test: `scripts/test_prompt_rules.py`.
- Limit and wording fix (2026-12-01): `gemini-2.5-flash` daily limit is now 20 (was 1500) in `utils.MODEL_DAILY_LIMITS` and `blog/model-config.json`, so the quota card and amber warning fire in time. After a 429 the log says "LEADER REFUSED ... most likely the daily limit" when 5 or more requests already went through that day, and keeps the "no free-tier quota on this project" message only for a model that failed with almost no use. 20 is a measured guess, not an official figure: correct it on the preview page's limit box if Google's AI Studio rate-limit page shows another number.
- Real limits (AI Studio, project "monthly blog", measured 2026-11-30): gemini-2.5-flash 20 requests/day and 5/min; gemini-2.5-flash-lite 20/day and 10/min; token limit 250K/min (never the problem). Google counts refused requests too (peak 33 against 20). The 3.x models are not in this project. The Gemini 4 models listed there (e.g. Hydrogen, 20/day) are untested, and Model Scout ignores them because it only considers names containing "flash". Check https://aistudio.google.com/rate-limit before changing any limit.
- Second quota pool (2026-12-01): Model Scout also tests Gemini 4+ text models (`utils.is_standby_candidate`: not Lite, not Pro, not the ones hidden on the preview page, at most 2 probed per run). One that passes a grounded probe AND, on a manual "Test for new models now" run, a full trial issue is stored in `blog/model-config.json` `qualified` with `"role": "standby"`. `utils.resolve_model_order` puts it right after the leader (never ahead of gemini-2.5-flash), so when the leader's 20/day is spent the next request goes to a model with its own quota. The scheduled monthly run only probes and never adds one. If it stops working the scout demotes it. A trial run asks for plan research first: it reuses the 72-hour cache if one exists, otherwise it spends Flash requests, so run it after a successful issue. Tests: `Standby` class in `scripts/test_model_scout.py`.


### Free-tier-only chain (added 2026-12-01)
`gemini-2.0-flash` is retired (always 404) and was removed from the chain, the config and the preview page. Lite's recorded limit is 20 a day (measured in AI Studio), not 1000. The scout already rejects any model whose probe returns 429 (no free quota), so models with 0 daily requests never qualify.

### Headline written without its header (added 2026-12-01)
On 2026-12-01 the model wrote the headline as the first line and went straight to INTRODUCTION, so the issue got the generic title "The Briefing — December 2026". `parser.parse_sections` now treats a single 15-160 character line before the first header as the headline when no HEADLINE header exists (log: "HEADLINE RECOVERED"); `_clean_headline` still vets it. Test: `scripts/test_headline_recovery.py`. If a title is still generic, use Regenerate or the redraft box; the run log shows "EMPTY HEADLINE".

### Automatic issue audit and the 2026-12-01 batch fix
A regenerate on 2026-12-01 reported SUCCESS but its draft had four defects nothing flagged together: a generic title (the model wrote the headline without the HEADLINE header), a "This Month in Three Lines" bullet about a Shopify story that the source filter had dropped, a garbled FAQ number ("24% m", from a case-insensitive `M` in the adoption number regex), and a plan name ("Claude Ultra") that needs checking. Fixes: `parser.parse_sections` recovers the headline; `parser._note_dropped` + `renderer.drop_summary_for_removed_stories` remove bullets about dropped stories (heading becomes "This Month at a Glance" when fewer than 3 remain); adoption regex has `\b` after the unit and no longer strips a leading figure like "40 million"; CIRA is a recognised source. New `scripts/audit_issue.py` runs after every generation and redraft, writes `blog/staging/issue-audit.json` (verdict, findings with fixes, and up to 40 run flags), shows a box on the preview page and prints in `diagnose.py`. generate-blog.py tees its output so the flags are saved. Read `docs/DIAGNOSE.md` "Step 1b".

### Saved answer, replay and rehearsal (added 2026-12-01)
`generate-blog.py` saves the model's raw answer to `blog/staging/last-raw-output.json` right after Gemini replies (before parsing can fail) and `commit_runlog.sh` commits it even after a failed run. `scripts/replay_raw.py` / workflow `replay-draft.yml` re-render the staged draft from it with no Gemini request (keep its render sequence identical to `generate-blog.py main()`). `scripts/rehearse_publish.py` / workflow `rehearse-publish.yml` run every Approve step on a temporary copy and report PASS/FAIL. The preview page asks for confirmation before approving a draft whose audit verdict is BLOCK. Tests: `scripts/test_replay.py` (replay, dry run, rehearsal).
