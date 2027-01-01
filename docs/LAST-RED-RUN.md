# Last red run in imetrobert/imetrobert.github.io

Written automatically when a workflow fails (shared robot: aiwithrobert-root scripts/red_log.py).
Free Claude: match the error lines below in https://raw.githubusercontent.com/imetrobert/aiwithrobert-root/main/docs/WORKFLOW-ERRORS.md (common errors) and docs/errors/<this repo, lower case>.md there, then answer
with ONE change file or the button to press. If the run below is older than the email Robert got, ask him to paste the lines.

- Workflow: Promo kit (promo-kit.yml)
- When: 2027-01-01T21:14:05Z  (written 2027-01-01 21:14 UTC)
- Commit: Publish: The Briefing — January 2027 | Approved via review workflow | Sitemap regenerated
- Run page: https://github.com/imetrobert/imetrobert.github.io/actions/runs/53200616511

## Job "promo" failed at step: Build the promo kit
Errors reported by GitHub:
```
Process completed with exit code 1.
The promo kit (hook options, French version or follow-up posts) or a comment reply broke a rule twice in a row, so nothing was saved. Run 'Promo kit' (or 'Reply helper') again; a different draft usually passes. If it repeats, the DETAIL line names the rule; see scripts/promo_kit.py (_clean_post, parse_drip).
```
Output before the error:
```
  Finish reason: STOP
  SUCCESS: 2716 chars from gemini-2.5-flash-lite
  QUOTA: 31 request(s) today from this pipeline (127,657 tokens). Daily requests are the free-tier limit repeated testing actually hits. Other apps using this API key draw on the same quota and are not counted here.
  LITE MODEL: gemini-2.5-flash-lite is a lite-tier model. The reported half of an issue holds up on lite; the judgment half — strategic reads, the Desk, the predictions — flattens into restated news. Read those sections closely. This fires whether lite is the configured leader or a fallback.
Trying model: gemini-2.5-flash-lite (attempt 1/3)
  HTTP status: 200
  Finish reason: STOP
  SUCCESS: 2711 chars from gemini-2.5-flash-lite
  QUOTA: 32 request(s) today from this pipeline (130,418 tokens). Daily requests are the free-tier limit repeated testing actually hits. Other apps using this API key draw on the same quota and are not counted here.
  LITE MODEL: gemini-2.5-flash-lite is a lite-tier model. The reported half of an issue holds up on lite; the judgment half — strategic reads, the Desk, the predictions — flattens into restated news. Read those sections closely. This fires whether lite is the configured leader or a fallback.
Promo kit failed: French post is 2250 characters (allowed 700 to 1900)
  RESULT: FAILED [PROMO_REJECTED] The promo kit (hook options, French version or follow-up posts) or a comment reply broke a rule twice in a row, so nothing was saved.
  NEXT STEP: Run 'Promo kit' (or 'Reply helper') again; a different draft usually passes. If it repeats, the DETAIL line names the rule; see scripts/promo_kit.py (_clean_post, parse_drip).
  DETAIL: French post is 2250 characters (allowed 700 to 1900)
##[error]The promo kit (hook options, French version or follow-up posts) or a comment reply broke a rule twice in a row, so nothing was saved. Run 'Promo kit' (or 'Reply helper') again; a different draft usually passes. If it repeats, the DETAIL line names the rule; see scripts/promo_kit.py (_clean_
##[error]Process completed with exit code 1.
```

