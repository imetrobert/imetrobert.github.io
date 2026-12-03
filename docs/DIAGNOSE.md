# Diagnosing the blog pipeline (start here when something goes wrong)

Written for a chat with a small token budget and NO knowledge of this repo. Do not explore the repo. Do not read the big
scripts (generate-preview-page.py 112 KB, renderer.py 80 KB, gemini.py 81 KB, parser.py 47 KB, utils.py 49 KB).

If a chat is stuck or the situation is not covered here, read `docs/IF-ALL-ELSE-FAILS.md` (buttons-only recovery for a phone).

A "Run failed" email for ANY workflow here: the error lines are saved automatically at
https://raw.githubusercontent.com/imetrobert/imetrobert.github.io/main/docs/LAST-RED-RUN.md (match them in
https://raw.githubusercontent.com/imetrobert/aiwithrobert-root/main/docs/WORKFLOW-ERRORS.md). For the blog pipeline
itself, the report below says more.

## Step 1: get the report (30 seconds, from a phone)
GitHub > imetrobert/imetrobert.github.io > Actions > **Blog health report** > Run workflow. Open the finished run, copy the
summary text. That report holds: the last 8 pipeline events, the most recent failure with a plain explanation and next step,
the last runs of every blog workflow, which Gemini model will lead, today's request count, and what is staged.
Paste it into the chat. (Claude Code: `python3 scripts/diagnose.py` gives the same report.)

The raw log behind it is `blog/staging/run-log.json` (newest last, capped at 150 events). Every redraft, regeneration and
monthly run writes one entry with a code, what happened, the next step and a detail line. It is committed even when the run fails.

## Step 1b: the automatic issue check (read this before approving any draft)
Every generation and every redraft saves `blog/staging/issue-audit.json` next to the draft, and the preview page shows it as a
coloured box at the top ("Automatic issue check: OK / REVIEW / BLOCK"). It lists each problem with a plain fix. The Blog health
report prints it too. BLOCK = do not approve as is; REVIEW = look at it first. It also keeps up to 40 important lines from the
generation log ("run_flags"), so a chat never needs the Actions log. Code: `scripts/audit_issue.py`; test: `scripts/test_audit.py`.

| Finding | Meaning | Usual fix |
|---|---|---|
| GENERIC_TITLE | Title has no topic (month title only). Log shows EMPTY HEADLINE | Read the first 10 lines of `blog/staging/last-raw-output.json`. Headline line present = OUR code fault (parser.py; since 2026-12-01 `parse_sections` recovers a headline written without its header): fix, test with `test_headline_recovery.py`, then Actions > Replay draft. No headline in the answer = Regenerate once after 3 am |
| SUMMARY_MISMATCH | A "Three Lines" bullet names a company with no item below | Regenerate; since 2026-12-01 the renderer removes bullets about dropped stories |
| FAQ_GARBLED | A number is cut off ("24% m") | Fixed 2026-12-01 in parser.parse_adoption_stats; if it returns, check that regex |
| FEW_SPOTLIGHT / FEW_DEVELOPMENTS | Too few items survived the source filters | Regenerate (research is cached, about 3 requests) or accept; never loosen source rules |
| PLAN_NAME_UNCHECKED | A plan name that may not exist (for example "ChatGPT Ultra"; "Claude Ultra" is real since 2026-10-30) | Check the vendor release note; fix by redraft or regenerate |
| BRAND_CASING, RAW_HEADER, EMOJI, NEGATIVE_BELL, NO_CTA, EMPTY_DESK, NO_QUESTION | Structural or policy problems | See the fix text in the box |

Counts of stories come from the rendered page (`dev-body` and `spot-body` blocks), not from header names; the run's own `Parsed: N developments, M spotlight` line is saved in `run_flags`. To check any draft or published post by hand: `python3 scripts/audit_issue.py path/to/file.html`.

**Free-Claude prompt: the check says REVIEW or BLOCK**
```
Blog issue check failed. Repo imetrobert/imetrobert.github.io. Read docs/DIAGNOSE.md "Step 1b" and blog/staging/issue-audit.json only. For each
finding say whether I should (a) Regenerate once, (b) redraft one section with a direction, or (c) change code. For (c) give exact old/new text for
one file and the test that proves it (python3 -W ignore scripts/test_audit.py). Do not open any file over 20 KB whole. Remember the Gemini free
limit is about 20 requests a day per model, so never advise more than one Regenerate before 3 am Eastern the next day.
```

**Free-Claude prompt: a run failed (red) or finished with no new draft**
```
Blog run failed. Repo imetrobert/imetrobert.github.io. Read docs/DIAGNOSE.md Step 2, then the last entries of blog/staging/run-log.json and blog/staging/usage.json.
Tell me the cause in one sentence and whether waiting until 3 am Eastern is enough (quota) or a code change is needed. Do not suggest paid Claude.
```

## Step 1c: three no-quota tools (use these BEFORE spending a Regenerate)
Gemini's free tier allows only about 20 requests a day per model, so first find out whether the problem is OUR code or the model's answer.

1. **Saved raw answer.** Every generation saves what Gemini wrote in `blog/staging/last-raw-output.json` (field `content`). Read the first 40 lines to see
   exactly what the model produced (for example a headline without its HEADLINE header).
2. **Replay (no quota).** After fixing parser, renderer, filters or section titles, Actions > **Replay draft** > Run workflow re-renders the staged draft
   from that saved answer. Same stories, new code, zero Gemini requests. Offline: `python3 scripts/replay_raw.py --dry-run` prints the audit without writing.
   Replay cannot fix a bad answer (wrong facts, too few stories): that needs one Regenerate.
3. **Rehearsal (no quota, changes nothing).** The review page (Approve section, "Rehearse publish (dry run)") and the Pipeline health page have a button; the last result (PASS/FAIL and which check failed) is shown on both and saved in `blog/staging/rehearsal.json`. Or Actions > **Rehearse publish** > Run workflow. It runs every step of Approve on a temporary copy and prints
   PASS or FAIL per step (index, sitemap, RSS, llms.txt, pillar pages, indexable tag). Run it before approving. Offline: `python3 scripts/rehearse_publish.py`.
   Approving a draft the preview page marks BLOCK now asks for confirmation first.

**Free-Claude prompt: the draft looks wrong and I want to avoid a Regenerate**
```
Blog draft problem. Repo imetrobert/imetrobert.github.io. Read docs/DIAGNOSE.md Step 1b and 1c, blog/staging/issue-audit.json, and the first 60 lines of
blog/staging/last-raw-output.json. Decide: is the fault in our code (then give exact old/new text for ONE file, name the test that proves it, and tell me to run
Actions > Replay draft, which costs no Gemini quota) or in the model's answer (then tell me to press Regenerate once, with a comment, after 3 am Eastern)?
Do not open any file over 20 KB whole. Never suggest paid Claude.
```

**Free-Claude prompt: before I approve**
```
Before I approve the blog issue. Repo imetrobert/imetrobert.github.io. Read blog/staging/issue-audit.json and tell me in 5 lines whether it is safe to approve.
Then tell me to run Actions > Rehearse publish and paste its summary here; list any FAIL and the exact fix.
```

## Step 2: read the error code
| Code | Meaning | Do this |
|---|---|---|
| QUOTA_EXHAUSTED | Gemini 429s: free limits hit | Wait (a minute for per-minute limits, until 3 am Eastern for daily; each model has only about 20 requests a day); run again |
| API_KEY_REJECTED | Google returned 403 | New key in Google AI Studio; replace secret GEMINI_API_KEY; run again |
| NO_API_KEY | Secret missing in this run | Check repo secrets |
| MODEL_UNAVAILABLE | Model 404/400 | Approval page: Back to Auto or pin another; Model Scout also repairs it |
| UNGROUNDED_REJECTED | No search-backed answer; nothing changed on purpose. Usually the free Gemini daily quota is spent (about 4 full runs a day; "429" in the job log) | Wait until after midnight Pacific (3 am Eastern) and run again: Actions > monthly-blog.yml > Run workflow (output staging, force_run on, coverage month). Never add an ungrounded fallback; the "ungrounded retry" wording in gemini.py comments means the same grounded request is retried |
| ALL_MODELS_FAILED | Every model in the fallback list failed | Look for 429/500/503/timeout lines in the run; usually temporary |
| JUNK_OUTPUT / TOO_SHORT / FORMAT_MISMATCH | Model returned notes, a stub or the wrong format; the issue was NOT changed (after one automatic retry) | Run again; add a specific direction; pin a stronger model |
| TOO_SIMILAR | New draft almost identical to the current one; not applied | Add a direction saying what angle to take |
| VERIFY_FAILED | Edit written but the post-write check failed; rolled back automatically | Nothing changed; open the run, read which check failed |
| BLOCK_NOT_FOUND | Section not found in the staged page | Page layout changed; regenerate the issue |
| LINKEDIN_REJECTED | The LinkedIn draft broke a rule twice (format, length, link in post, invented "my analytics" claim, "Robert" in his own comment); no draft saved | Run **Redraft LinkedIn post** again; the DETAIL line names the rule (`parse()` in scripts/linkedin_post.py) |
| ROLLBACK_REFUSED | Rollback refused on purpose, nothing changed | DETAIL says why: not the newest issue, a draft is in staging (approve/discard it first), or no earlier issue would remain |
| SECTION_NOT_REDRAFTABLE | Only 4 judgment sections can be redrafted | Regenerate the whole issue for the reported sections |

The full wording lives in `scripts/runlog.py` (CATALOGUE). `python3 scripts/runlog.py explain <CODE>` prints one.

## Known behaviours that look like bugs (they are not)
- **Preview looks unchanged after a redraft**: GitHub Pages takes 2 to 3 minutes. Reload with `?v=<run id>` or wait. Check
  `run-log.json`: a line with status ok and "% different from before" means it did change.
- **A reported section will not redraft**: only the Desk, Executive Summary, Looking Ahead and One Question are redraftable (the reported
  sections went through date and source rules). To change those, regenerate the whole issue.
- **Redraft says rejected, issue unchanged**: working as designed. The quality gate (junk, too short, wrong format, copy of the current text)
  refused a bad draft and kept the good one. It retries once by itself.
- **Funky model output**: the weaker lite models flatten the judgment sections. The log line "LITE MODEL" says when one answered.
- **Approve log says "FINALIZE: share image was missing, drew ..."**: normal self-repair, not an error (scripts/finalize_publish.py).
- **LinkedIn shows an old picture, a grey box or "No image found"**: LinkedIn keeps the preview it saw first, per address. Run
  linkedin.com/post-inspector on the exact link; if it still shows the old image, the image address needs a new `?v=N` (the
  December 2026 post uses `?v=2`). Posts and comments already published keep their old preview: delete and re-add the link.
- **Shared links end in `?utm_source=...&utm_medium=share`**: by design. LinkedIn, Email, Copy link and the Share sheet add
  attribution tags (`utils.tag_share_links`), so Google Analytics shows who came from a forwarded link. Links inside the site
  are never tagged on purpose.
- **A 429 on the first model with almost no requests today** usually means that model has no free quota on this key. Weekly Model Scout demotes it.

## Rollback and LinkedIn features: what they do, and what looks like a bug (they are not)
- **Rollback** (button on the "Nothing pending" page, `rollback-blog.yml`, `scripts/rollback_post.py`): turns the newest issue into a redirect to /blog/,
  rebuilds index/feed/llms.txt/sitemap/adoption page, undoes that approval's survey wave, then the page offers **Rerun <month>** (same coverage month).
  Full description: docs/blog-pipeline.md "Rolling back a published issue and rerunning it". Tests: `scripts/test_rollback.py`.
  - The rollback button is missing: it only appears once an issue is published and the page was rewritten by an approve/discard or rollback run.
  - "Refused": see ROLLBACK_REFUSED above. Approve or discard a waiting draft first.
  - After a rollback the old URL stays a redirect even after the replacement publishes (the new issue has a new filename). Intended.
  - The Rerun button runs `monthly-blog.yml` with force_run; the draft appears on the review page in a few minutes like any monthly run.
- **LinkedIn draft** (shown on the "Nothing pending" page after an approve; `scripts/linkedin_post.py`, `linkedin-post.yml`, data in `blog/staging/linkedin.json`):
  built only from the issue's text, written for small-business owners (the Business site audience; the WHO READS IT block in `build_prompt`).
  - No draft shown after a publish: Gemini failed or was rate limited (the approve still succeeded). Run **Redraft LinkedIn post** with the post filename and blank comments.
  - A draft for an older issue is never shown (it must match the newest published issue); a rollback deletes the draft.
  - "Rewrite with my comments" takes about 2 minutes; the page polls for the new version. If it never changes, open the **LinkedIn draft** row on the health page.
  - To change the audience, tone or rules edit `build_prompt` / `parse` in `scripts/linkedin_post.py`; `scripts/test_linkedin.py` checks the audience block is present.
  - The model's "thinking" shares the output budget; it is set to 8000 tokens. A reply cut off at MAX_TOKENS is rejected.
- **Promo kit** (card under the LinkedIn draft; `scripts/promo_kit.py`, `promo-kit.yml`, data in `blog/staging/promo.json`; built automatically after each approve, or tap "Build the promo kit"): 3 other opening lines, a Quebec-French version of the post, and 3 follow-up posts (days 8, 15, 22 after publishing, each with an "Add reminder to my calendar" button that downloads a calendar event). Each follow-up links to the matching Business service page; the `TARGETS` table in `promo_kit.py` mirrors `aiwithrobert-biz/scripts/pages_data.py` (update both if a page is added). Links are added by the program, never the model, and carry `utm_source=linkedin&utm_campaign=issue-YYYY-MM-dN` (French: `-fr`), which the Business site saves on the lead and the toolkit's "Lead sources" screen groups.
  - Card missing or "Build the promo kit" shown: the build failed or has not run (the approve still succeeded). Run **Promo kit** with the post filename; error code PROMO_REJECTED means a rule was broken twice (the DETAIL line names it).
- **Reply helper** (card "Reply to a comment"; `scripts/reply_helper.py`, `reply-helper.yml`, `blog/staging/reply.json`): paste a LinkedIn comment, get 3 reply options in about 2 minutes. Same error code.

## After the Business rebrand: what the first new issue should look like (checklist for the Dec 1 2026 run)

The blog became "AI With Robert for Business: The Briefing" on 2026-11-17 (see "Brand" in docs/blog-pipeline.md). Offline tests pass, but the first live issue
is the real test. After the issue is staged (preview page) and again after Approve, check:

1. Preview page: the issue header shows the Business bulb-and-speech-bubble logo, navy and gold colours and the name above. Nothing says "Practical AI" or "AI Insights".
2. The issue's browser tab icon is the Business logo (file `/blog/favicon-32x32.png`), not the old "AI" tile.
3. Social card: open `https://www.imetrobert.com/blog/og/<the issue file name>.jpg`. It must show the pale-blue card with the Business logo, the month in a navy badge and
   "AI With Robert / for Business / The Briefing". A blue gradient card means `scripts/og_image.py` fell back or an old file is cached (LinkedIn caches previews: use LinkedIn Post Inspector).
4. The end-of-issue box is the navy "Get a free feasibility check" button; its link must contain `utm_source=imetrobert-blog&utm_campaign=issue-YYYY-MM#feas-check`.
5. `blog/index.html`: the latest-issue card shows the new issue; the header says the new name; the byline "Robert Simon" links to imetrobert.com; a feasibility-check box sits under Previous Issues.
6. The Business site's "The Briefing" section (biz.aiwithrobert.com, #insights) names the new issue after its daily sync (09:41 UTC) or after Actions > "Sync insights" > Run workflow in imetrobert/aiwithrobert-biz.
7. LinkedIn draft and promo kit on the nothing-pending page mention the new name, not "Practical AI".

If any of 1 to 4 is wrong on a new issue only, the cause is in code: `scripts/utils.py` (BRAND, BRAND_SHORT, publisher_jsonld), `renderer.py`, `og_image.py`. If it is wrong on OLD issues only, run
`python3 scripts/rebrand_blog_biz.py` (safe to repeat; never touches post bodies), then regenerate the index and the social cards (docs/blog-pipeline.md "Brand").

## Step 3: tests (run before and after any code change)
`python3 -W ignore scripts/test_pipeline.py` (redraft path with a stubbed Gemini: good drafts, junk, too short, copies, malformed, retries,
rollback, run log), `python3 -W ignore scripts/test_rollback.py`, `python3 -W ignore scripts/test_linkedin.py`, `python3 -W ignore scripts/test_promo.py` and `python3 scripts/test_model_scout.py`. Both are offline and take seconds. The **Blog tests** workflow runs them
on every push to `scripts/` and every Monday; a red run means something drifted.

## Which file for what (only open the range you need; `grep -n "def name"`)
- **No terminal (free Claude reading raw links)?** Open `docs/code-map.md` first: it lists every script and function, and for the big scripts links one small snippet file per function. Fetch the snippet, not the script.
- Redraft logic and quality gates: `scripts/redraft_section.py` (check_text, verify_written, redraft)
- Error codes and the run log: `scripts/runlog.py`
- Prompts and the section specs: `scripts/gemini.py` (`_SPEC_*`, `generate_section_redraft`, `_call_gemini`)
- Model order and scouting: `utils.resolve_model_order`, `scripts/model_scout.py`, `blog/model-config.json`
- Vendor research for "New in Your AI Subscription": `scripts/plan_research.py`
- Review page: `scripts/generate-preview-page.py`
- Rollback: `scripts/rollback_post.py`; LinkedIn draft: `scripts/linkedin_post.py`; the "Nothing pending" page: `scripts/write_nothing_pending_placeholder.py`
- Workflows: `.github/workflows/` (redraft-section, regenerate-blog, monthly-blog, approve-blog, discard-blog, rollback-blog, linkedin-post, model-scout, blog-tests, blog-health)

## Changing a section list
The redraftable sections live in `gemini.REDRAFTABLE_SECTIONS` AND the hand-kept choice list in `redraft-section.yml`; `test_pipeline.py`
fails if they disagree.

## Pipeline health page (from the review page, in both states)
`/blog/staging/health.html` (hand-kept static page, never regenerated by the pipeline). Linked from the review page top bar
("Pipeline health") and from the "Nothing pending" page. It shows the last run's result or failure with the plain next step,
the latest run of every blog workflow, the last 20 events from `run-log.json`, and buttons to run the health report, the tests and the model scout.

## Copy-paste prompts for the free Claude (cheapest way to investigate and fix)
Always start with the **health report** (Step 1) and paste it under the prompt. The report already names the failing step, the error
code and the next step, so the chat does not need to explore anything. If the chat can read the repo, add: "Repo: imetrobert/imetrobert.github.io".
If it cannot, ask it for exact edits (file, old text, new text) that you apply in GitHub's web editor.

**Universal starter (use when unsure)**
```
Blog pipeline problem. Read docs/DIAGNOSE.md only, then the health report below. Do not open any script over 30 KB whole: find the function in
docs/code-map.md and read only its snippet file. Tell me: (1) the cause in one sentence, (2) the smallest fix, as exact old/new text for one file, (3) which test proves it:
python3 -W ignore scripts/test_pipeline.py. Do not refactor anything. Health report:
[paste]
```

**A section redraft was rejected, returned junk, or "nothing changed"**
```
A redraft of the section [NAME] failed. The health report below has the code. Open only scripts/redraft_section.py (functions check_text and
redraft) and scripts/gemini.py (generate_section_redraft). Decide whether the gate was right (the model output was really bad: then I only need
to rerun or give a direction) or too strict (a good draft was rejected: then loosen the specific check and add a test case to
scripts/test_pipeline.py). Give exact edits. Report:
[paste]
```

**I redrafted but the section on the preview did not update**
```
I redrafted [SECTION] and the review page still shows the old text. Check run-log.json in the report: if status is ok with "% different", the file
changed and the page is just cached (GitHub Pages takes 2-3 minutes; reload with ?v=<run id>). If status is failed, explain the code. Only if both
look fine, inspect scripts/generate-preview-page.py around the iframe src and the run-id poller. Report:
[paste]
```

**Gemini model is funky or the writing is poor**
```
The writing quality is poor or the model behaves oddly. From the report, tell me which model answered (look for LITE MODEL or the model in
run-log.json). Open only utils.resolve_model_order and blog/model-config.json. Recommend ONE action: pin a specific proven model on the review
page, run Model Scout, or edit blog/model-config.json order. No code change unless the order logic is wrong. Report:
[paste]
```

**Monthly run did not stage a draft, or failed**
```
The monthly blog run failed or staged nothing. Use the report: find the first failing step in the latest monthly-blog.yml run, read only its last 60
log lines (I will paste them if you ask), and map it to a code in docs/DIAGNOSE.md. If it is QUOTA_EXHAUSTED or ALL_MODELS_FAILED tell me when to
rerun (Actions > Generate Monthly AI Blog Post > Run workflow > Force run, coverage month = the month that just ended). Report:
[paste]
```

**429 / quota messages**
```
I keep getting 429 from Gemini. From the report: today's request count against the limits, which model leads, and whether the first model got 429
with almost no requests (that means no free quota on that model; Model Scout demotes it). Tell me whether to wait, pin another model, or just rerun
after a minute. No code changes. Report:
[paste]
```

**Review page buttons do nothing, spinner stuck, or shows an old state**
```
The review page is stuck. Rule: the page must never reload itself with location.reload() (docs/blog-pipeline.md, heading "approval page must never
reload itself"). Check the report for the latest run conclusion of the workflow I pressed. If the run succeeded, it is Pages cache: reload with
?v=<run id>. If it failed, explain the code. Only then grep scripts/generate-preview-page.py for the function name involved. Report:
[paste]
```

**Published issue looks wrong (index, sitemap, share links)**
```
After approving, the published post or blog index looks wrong. Read docs/blog-pipeline.md headings "Sharing" and "Previous Issues" rules, then grep
scripts/blog_index.py and scripts/regenerate_sitemap.py for the specific problem. Share links must use the post permalink, never latest.html. Give exact
edits and say whether rebuild-blog-index.yml needs to be run. Report:
[paste]
```

**The LinkedIn draft is missing, wrong or off-audience**
```
LinkedIn draft problem on the blog. Read docs/DIAGNOSE.md section "Rollback and LinkedIn features", then only scripts/linkedin_post.py (build_prompt and
parse). Health report / run log line below. Give exact old/new text for one file and run: python3 -W ignore scripts/test_linkedin.py. Do not change the
rules that stop invented data or links in the post. Report:
[paste]
```

**A rollback was refused, or the page looks wrong after one**
```
Blog rollback problem. Read docs/DIAGNOSE.md section "Rollback and LinkedIn features", then only scripts/rollback_post.py and the run log line below.
Tell me why it was refused or what is left over (old URL, index, sitemap, survey page), and the smallest fix as exact old/new text.
Test: python3 -W ignore scripts/test_rollback.py. Report:
[paste]
```

Token tips: paste the report, not screenshots of logs; name the file and function; ask for "exact old/new text" instead of whole files; run the offline tests
(seconds, no Gemini) before asking Gemini to do anything again.

## Look-like-bugs: "Commit the result" failed with a usage.json conflict
Two workflows finished at the same time and both wrote blog/staging/usage.json. Since 2026-11-14 scripts/git_push_retry.sh merges that file itself (scripts/merge_usage.py keeps the larger counts). If you still see it, the Gemini work was done but its result (e.g. model-config.json) was not saved: run the workflow again.
