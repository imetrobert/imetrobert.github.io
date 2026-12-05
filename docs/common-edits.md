# Common edits (read this instead of exploring the repo)

Two surfaces: the hand-edited homepage (`index.html` + `css/style.css`) and the generated blog (never hand-edit `blog/`, `sitemap.xml`, `feed.xml`, `llms.txt`). For blog problems go to `docs/DIAGNOSE.md` and `docs/RUNBOOK.md` instead.

## Swap the homepage photo (profile.jpg)
The portrait on the personal homepage is `profile.jpg` in the repo root, used by the `<img class="profile-image">` near line 218 of `index.html` (full address `https://imetrobert.github.io/profile.jpg`; no WebP copy and no workflow here). On GitHub: open the file, Upload files, upload the new photo with the SAME name, keep the proportions and stay under about 300 KB. Alt text is English text on that `<img>` in `index.html`. The blog's share image is a different file, `blog/og-blog.jpg`; the per-issue images in `blog/og/` are generated, never hand-edited.

## 1. Change the phone number or email
Phone `514-250-8491` and email `robert@imetrobert.com` each appear in two places in `index.html`: the JSON-LD Person block near the top (`"email"`, `"telephone"`, about lines 68-69) and the `.contact-bar` in the body (about line 228). One replace-everywhere block changes every copy (tested 2026-12-05):
```
@@@ REPLACE ALL IN: index.html
@@@ FIND
robert@imetrobert.com
@@@ REPLACE
NEW@imetrobert.com
@@@ END
```
Same for the phone (`514-250-8491`). Pages redeploys about a minute after the robot applies it.

## 2. Reword the bio, a stat or a section
`grep -n 'id="story"' index.html` (also `impact`, `ebook`, `video`, `blog`, `journey`, `skills`), read only that `<section>`, edit the text, commit. "25+ years" is written separately in the `<meta name="description">` (line 18) and in `#impact`: change both.

## 3. Add or change an award
Awards live only in the JSON-LD `"award": [...]` list (about line 84). Edit that list; nothing else mentions them.

## 4. Styling
Edit `css/style.css` only. Never add inline `<style>` blocks to `index.html`. No emoji on visitor-facing pages: use the inline SVG icons (see `docs/site-rules.md`, "Icons").

## 5. Replace the cover, photo or social image
Replace `cover-2027.png`, `profile.jpg` or `blog/og-blog.jpg` in place with the same file name. Do not touch `favicon.svg` (see "Brand mark" in `docs/site-rules.md`).

## 6. Blog wording, voice or sections
That is a prompt or code change in `scripts/` (`gemini.py` emits, `parser.py` splits, `renderer.py` renders: change all three together), never an edit of a published post. Read "Audience and focus since the December 2026 issue" at the top of `docs/blog-pipeline.md` first. Use `grep -n` on the big scripts; do not read them whole.

## 6b. Regenerate the issue with a comment (the example-rich version that worked)
On the review page type the comment in the comments box, then tap Regenerate (one run costs about 7 of the 20 free Gemini requests; do it after 3:00 AM Eastern and at most twice a day; check the quota note on Pipeline health first). Quotes and apostrophes are safe since 2026-12-01. The comment that produced the December 2026 issue (relatable examples, 3 Spotlight items) was:

> For every item in Key AI Developments and Canadian Spotlight, add one short, concrete example of a real small Canadian business owner using it, in a job I would recognise: a Montreal accountant, dental office, property manager, plumber, consultant or retail shop with 1 to 20 people. Show the before and after in plain words, for example: instead of re-typing receipts every Friday, she lets the tool do the first pass. The reader should think: that is my Tuesday, I wish I knew how to set that up. Keep it believable and general, with no invented names, numbers or results, and no mention of consultants or training. Canadian Spotlight needs 3 items, each about a brand Canadians know (a bank, telco, grocer or retailer) and what it means for a business my size.

Afterwards: read the issue-check box, tap Rehearse publish, wait for PASS, then Approve. A regenerate overwrites the draft and its saved raw answer, so Replay draft cannot bring the old draft back. Change only the trades or the brands in the comment for a different angle; do not remove the "no invented names, numbers or results" sentence.

## 7. Never do
- Hand-edit anything under `blog/posts/`, `blog/index.html`, `sitemap.xml`, `feed.xml`, `llms.txt`.
- Index `/blog/staging/` (robots Disallow and noindex on every page there).
- Share `latest.html`; always the post permalink.
- Delete a published post by hand: use the rollback button (`rollback-blog.yml`).

## Check after a change
Open www.imetrobert.com on the phone and reload. For script changes: `python3 -W ignore scripts/test_pipeline.py` (the "Blog tests" workflow also runs on every push to `scripts/`).


## LinkedIn shows the old picture or no picture for a post
1. Check the image opens: the post's `og:image` address (in the page source, or `blog/og/<post file name>.jpg`).
   If it is missing, run `python3 scripts/og_image.py blog/og/<post>.jpg "MONTH YEAR"` (or ask free Claude for the file to upload).
2. Paste the exact link (tags included) into linkedin.com/post-inspector and tap Inspect, twice if needed.
3. Still old? Change the image address in the post and `blog/posts/latest.html` (if it is the newest issue) from `.jpg` or
   `.jpg?v=N` to `.jpg?v=N+1`, all three tags (og:image, twitter:image, JSON-LD image). Inspect again.
4. Already-posted comments or Featured items: delete and re-add the link.

## Attribution tags on links
- Share buttons (LinkedIn, Email, Copy link, Share): tagged automatically, `utm_source=<channel>&utm_medium=share&utm_campaign=issue-YYYY-MM`
  (`utils.tag_share_links`; run `python3 scripts/tag_share_links.py` to re-tag old pages, safe to repeat).
- Links to biz.aiwithrobert.com: tagged `utm_source=imetrobert-blog` with a campaign per place (issue CTA, related reading, blog home).
- Links you post yourself on LinkedIn: add `?utm_source=linkedin&utm_medium=social&utm_campaign=<what it is>`.
- Never tag links between pages of www.imetrobert.com: it splits the visit in Google Analytics.
