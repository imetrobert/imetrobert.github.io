#!/usr/bin/env python3
"""Merge the two JSON files two workflows can write at the same time, during a rebase conflict.

git_push_retry.sh calls this for a conflicted blog/staging/usage.json (the Gemini request ledger) or
blog/model-config.json (the model scout's findings). Both are machine-written files, so a text merge
cannot work, but both can be merged by meaning:

  usage.json        keep the larger number for every day and model: it only counts things, so the
                    larger value is the safer one and no day is lost.
  model-config.json add what this run found and keep the leader decision from the incoming side:
                    a newly QUALIFIED model is added, a new rejection is added, log lines are
                    unioned, last_run and last_full_trial take the later value, and mode, pinned and
                    order always come from the incoming side, so a trial that finished late can
                    never demote a leader or take the lead itself.

Why: run 53240137937 spent eleven minutes on a full trial, then the push failed on a conflict in
model-config.json and the verdict was thrown away. The rebase is stage :2 (incoming) and :3 (ours).

Usage: python3 scripts/merge_json_conflict.py <path>     (while the conflict is open)
"""
import json
import subprocess
import sys
from datetime import datetime

CONFIG_KEYS = ("mode", "pinned", "order")     # the leader decision: incoming always wins


def _stage(stage, path):
    return json.loads(subprocess.check_output(["git", "show", f":{stage}:{path}"], text=True))


def _later(a, b):
    stamps = [s for s in (a, b) if s]
    if not stamps:
        return None

    def key(s):
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return datetime.min

    return max(stamps, key=key)


def merge_config(incoming, ours):
    """The incoming config with this run's findings added. Never changes the leader."""
    incoming = incoming or {}
    ours = ours or {}
    out = dict(incoming)
    rejected_here = set((out.get("rejected") or {}).keys())
    for key in ("qualified", "rejected"):
        merged = dict(out.get(key) or {})
        for model, val in (ours.get(key) or {}).items():
            if key == "qualified" and model in rejected_here:
                continue                      # the incoming side rejected it: a late pass cannot undo that
            merged.setdefault(model, val)     # the incoming side's verdict on a model wins
        out[key] = merged
    for key in ("known", "dismissed"):
        out[key] = sorted(set(out.get(key) or []) | set(ours.get(key) or []))
    limits = dict(ours.get("limits") or {})
    limits.update(out.get("limits") or {})
    out["limits"] = limits
    scout = dict(out.get("scout") or {})
    incoming_log = list(scout.get("log") or [])
    our_log = list((ours.get("scout") or {}).get("log") or [])
    scout["log"] = incoming_log + [line for line in our_log if line not in incoming_log]
    for key in ("last_run", "last_full_trial"):
        merged = _later(scout.get(key), (ours.get("scout") or {}).get(key))
        if merged:
            scout[key] = merged
    out["scout"] = scout
    for key in CONFIG_KEYS:
        if key in incoming:
            out[key] = incoming[key]
    out["available"] = []
    return out


def merge_usage(incoming, ours):
    """Per-day, per-model counters: keep the larger number, never lose a day."""
    from merge_usage import merge as merge_numbers
    return merge_numbers(incoming or {}, ours or {})


def merge_file(path):
    incoming, ours = _stage(2, path), _stage(3, path)
    if path.endswith("usage.json"):
        return merge_usage(incoming, ours)
    return merge_config(incoming, ours)


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    path = argv[0]
    try:
        merged = merge_file(path)
    except Exception as exc:
        print(f"Could not merge {path}: {exc}")
        return 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Merged {path} by meaning.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
