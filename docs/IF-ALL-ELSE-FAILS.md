# If all else fails (blog pipeline): what to do when free Claude is stuck

Written for Robert on a phone, after paid Claude ended. Everything here is a button in GitHub (Actions > pick the workflow > Run workflow). Nothing needs a computer.

## Three rules that prevent most disasters
1. **Gemini's free limit is about 20 requests a day per model; it resets at 3 am Eastern.** A full issue costs 5-9 requests, a Regenerate about 3 once research is cached. If a run fails with 429 or "UNGROUNDED_REJECTED", do nothing until 3 am, then run once. Pressing the button again earlier only burns requests.
2. **Never loosen a safety rule to make a run pass:** no ungrounded (no-search) fallback, no weaker source rules, no hand-edited generated files (`blog/posts/*.html`, `blog/index.html`, `sitemap.xml`, `feed.xml`, `llms.txt`). If a chat suggests one, say no and ask for another fix.
3. **A missing issue is not a disaster.** The previous issue stays live. Skipping a month, or publishing a few days late, harms nothing. A wrong issue that is live is worse than a late one.

## Situation > what to do
| Situation | Do this |
|---|---|
| Month-end run failed, no draft | Wait for 3 am Eastern. Actions > **Monthly blog** > Run workflow: output `staging`, force_run on, coverage_month = the month that just ended (for the December issue: November) |
| Draft looks wrong (title, summary, numbers) | First: preview page box "Automatic issue check" and `docs/DIAGNOSE.md` Step 1b/1c. If the fault is our code, fix it, then Actions > **Replay draft** (no quota). If the model's answer is bad: one **Regenerate** with a comment, after 3 am |
| Want to start the issue over | Actions > **Discard staged draft** (staging_filename = the file shown in blog/staging), then Monthly blog as above |
| Before approving | Actions > **Rehearse publish**: all lines must say PASS. Then Approve on the preview page |
| Approve failed halfway | Open the failed run, read the red step. Do not re-run Approve until the cause is fixed. Check blog/posts for a half-published file; if the issue is live but something else is missing (index, sitemap), run **Rehearse publish** and fix the failing step |
| A live issue is wrong | "Roll back" button on the nothing-pending preview page, or Actions > **Roll back latest blog issue** (post_filename = newest post). The old address becomes a redirect to /blog/. Then rerun the month |
| Tiny typo in a live post | Edit that one file in GitHub's web editor (blog/posts/<file>, and blog/posts/latest.html if it is the newest). Typos only, nothing else |
| Gemini key rejected (403) | Create a new key in Google AI Studio; replace the secret GEMINI_API_KEY (repo Settings > Secrets > Actions); run again |
| Preview page asks for a token | Make a fine-grained token limited to this repo with Actions and Contents read/write, no expiry; paste it in the box on the health page |
| Everything is red and nothing makes sense | Actions > **Blog health report** > Run workflow, copy the summary, paste it to a free Claude with the prompt in `docs/DIAGNOSE.md` |

## If free Claude keeps going in circles
- Give it only: the health report, `blog/staging/issue-audit.json`, and the first 60 lines of `blog/staging/last-raw-output.json`. Tell it not to open files over 20 KB whole.
- Ask for **one** change in **one** file as exact old text and new text, and the test that proves it: `python3 -W ignore scripts/test_pipeline.py` or `scripts/test_audit.py` or `scripts/test_replay.py`. You apply it in GitHub's web editor, then watch **Blog tests** go green.
- If it proposes a rewrite, a new dependency, a paid service, or touching more than two files: stop and start a fresh chat with the same material.
- A fresh chat is cheaper than a long one. Start over after about 15 messages.

## What stays safe whatever happens
Published posts, the sitemap and the feed only change when you press Approve or Roll back. A failed generation never touches them. Failed runs leave their explanation in `blog/staging/run-log.json`.
