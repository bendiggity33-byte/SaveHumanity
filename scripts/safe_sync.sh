#!/usr/bin/env bash
# Fail-loud sync of the working branch before a push (arena/5094e14e).
#
# Replaces `git pull --no-rebase --no-edit -X ours origin "$BRANCH" || true`.
# That form resolved every conflict silently in favour of the LOCAL side, which
# for the committed SQLite database and ledgers meant remote research rows could
# be discarded without any record, and the `|| true` hid the failure entirely.
#
# This script never resolves a conflict. It either fast-forwards / merges
# cleanly, or it aborts the merge and exits non-zero so the workflow step fails
# visibly and the run can be repeated from a fresh checkout.
#
# Usage: scripts/safe_sync.sh <branch>
set -euo pipefail

BRANCH="${1:?usage: safe_sync.sh <branch>}"

git fetch --quiet origin "$BRANCH"

if git merge-base --is-ancestor "origin/$BRANCH" HEAD; then
  echo "safe_sync: HEAD already contains origin/$BRANCH"
  exit 0
fi

if git merge --no-edit --no-ff "origin/$BRANCH"; then
  echo "safe_sync: merged origin/$BRANCH cleanly"
  exit 0
fi

conflicted="$(git diff --name-only --diff-filter=U || true)"
git merge --abort >/dev/null 2>&1 || true
if [ -n "$conflicted" ]; then
  echo "::error::safe_sync: merge with origin/$BRANCH conflicted in: $(echo "$conflicted" | tr '\n' ' ')" >&2
  echo "safe_sync: refusing to auto-resolve (no side-preferring merge strategy). Re-run from a fresh checkout." >&2
else
  echo "::error::safe_sync: merge with origin/$BRANCH failed without a content conflict (identity, dirty tree or repo state). See git output above." >&2
fi
exit 1
