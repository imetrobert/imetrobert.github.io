#!/usr/bin/env bash
# Push the current branch; if another workflow pushed first (keepalive.yml and the
# usage ledger are not in the blog-pipeline concurrency group), rebase onto
# origin/main and try again instead of failing a run that already finished its
# expensive Gemini work.
set -uo pipefail
for i in 1 2 3 4; do
  if git push; then exit 0; fi
  echo "Push rejected (attempt $i of 4). Rebasing onto origin/main and retrying."
  if ! git pull --rebase origin main; then
    # The files two workflows routinely write at the same time are the usage ledger and the model
    # config. Both are machine-written JSON, so merge them by meaning (counters keep the larger
    # number; a late scout trial adds its findings but never changes the leader) and carry on.
    # Any other conflicted file is a real conflict: stop.
    merged=1
    for f in blog/staging/usage.json blog/model-config.json; do
      if git diff --name-only --diff-filter=U | grep -qx "$f"; then
        python3 scripts/merge_json_conflict.py "$f" || merged=0
        git add "$f"
      fi
    done
    if [ "$merged" = "1" ] && [ -z "$(git diff --name-only --diff-filter=U)" ] \
       && GIT_EDITOR=true git rebase --continue; then
      echo "Merged a machine-written JSON conflict automatically."
    else
      git rebase --abort 2>/dev/null || true
      echo "Rebase conflict; cannot retry automatically."
      exit 1
    fi
  fi
  sleep $((i * 3))
done
echo "Push still failing after 4 attempts."
exit 1
