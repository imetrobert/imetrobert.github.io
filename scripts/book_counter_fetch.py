#!/usr/bin/env python3
"""Fetch Latkes in Gatkes visit counts from GoatCounter and write stats/latkes-hanukkah.json
for the private dashboard stats/latkes-hanukkah.html. Counts only: no visitor details are ever stored.

How counting works: the book page sends one GoatCounter event per visit named
latkes-src-<utm_source> (links tagged utm_campaign=latkes-hanukkah) or latkes-src-untagged (plain link),
plus latkes-story-start / latkes-story-finished.

Run from the repo root: GOATCOUNTER_KEY=... python3 scripts/book_counter_fetch.py
Used by .github/workflows/book-counter.yml (hourly). Without the key it writes a "waiting" note and exits 0.
Docs: docs/BOOKS.md "Visitor counter".
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

SITE = "imetrobert"                 # GoatCounter code: https://imetrobert.goatcounter.com
START = "2026-12-04T00:00:00Z"      # campaign start
OUT = "stats/latkes-hanukkah.json"
PREFIX = "latkes-src-"

def write(data):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    old = None
    if os.path.exists(OUT):
        try:
            old = json.load(open(OUT))
        except Exception:
            pass
    if old and {k: v for k, v in old.items() if k != "updated"} == {k: v for k, v in data.items() if k != "updated"}:
        print("No change.")
        return
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print("Wrote", OUT)

def parse(hits):
    """hits: GoatCounter /stats/hits 'hits' list -> summary dict (pure function, tested offline)."""
    sources, days, untagged, extra = {}, {}, 0, {}
    for h in hits:
        path = (h.get("path") or "").strip("/")
        n = int(h.get("count") or 0)
        if path.startswith(PREFIX):
            src = path[len(PREFIX):] or "unknown"
            if src == "untagged":
                untagged += n
                continue
            sources[src] = sources.get(src, 0) + n
            for st in h.get("stats") or []:
                d, v = st.get("day"), int(st.get("daily") or 0)
                if d and v:
                    days[d] = days.get(d, 0) + v
        elif path in ("latkes-story-start", "latkes-story-finished"):
            extra[path.replace("latkes-", "")] = n
    return {
        "total": sum(sources.values()),
        "sources": sorted(([k, v] for k, v in sources.items()), key=lambda x: (-x[1], x[0])),
        "days": sorted(([k, v] for k, v in days.items()), reverse=True),
        "untagged": untagged,
        "story_start": extra.get("story-start", 0),
        "story_finished": extra.get("story-finished", 0),
    }

def main():
    now = datetime.now(timezone.utc)
    key = os.environ.get("GOATCOUNTER_KEY", "").strip()
    base = {"campaign": "latkes-hanukkah", "updated": now.strftime("%Y-%m-%d %H:%M UTC")}
    if not key:
        base["status"] = "waiting: the GOATCOUNTER_KEY secret is not set yet"
        write(base); return
    end = now.replace(minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:00:00Z")
    hits, more_pages, exclude = [], True, []
    try:
        while more_pages and len(hits) < 1000:
            q = f"start={START}&end={end}&group=day&limit=100"
            for pid in exclude:
                q += f"&exclude_paths={pid}"
            req = urllib.request.Request(f"https://{SITE}.goatcounter.com/api/v0/stats/hits?{q}",
                headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = json.load(r)
            page = body.get("hits") or []
            hits += page
            exclude += [str(h.get("path_id")) for h in page if h.get("path_id")]
            more_pages = bool(body.get("more")) and bool(page)
    except urllib.error.HTTPError as e:
        base["status"] = f"error: GoatCounter answered {e.code} (401/403 = check the key and its 'Read statistics' permission)"
        write(base); return
    except Exception as e:
        base["status"] = "error: could not reach GoatCounter (" + type(e).__name__ + "); the next hourly run will retry"
        write(base); return
    base.update(parse(hits)); base["status"] = "ok"
    write(base)

if __name__ == "__main__":
    main()
