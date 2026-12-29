#!/usr/bin/env bash
# Pre-push gate for a repo where many sessions push at once.
#
# Session arena/3d8c3258-savehumanity. Each check below caught a real regression
# this week: stale ROI artifacts turned `main` red, an unregistered file broke
# the registry tests, and a workflow with `contents: write` and no concurrency
# group is how two runs end up racing to push the same branch.
#
# Run it before `git push`. Every failing check prints the one command that
# fixes it, so nothing here needs a manual.
#
#   bash scripts/prepush_gate__sh3d8c3258.sh
#
# Exit 0 = safe to push. Exit 1 = run the suggested command, re-stage, retry.
# It is read-only until you choose to run the fix it prints (`--fix` applies the
# two auto-fixable ones: registry sync and workflow concurrency).
set -uo pipefail

cd "$(dirname "$0")/.." || exit 3

PY=${PY:-python3}
command -v "$PY" >/dev/null 2>&1 || { echo "no $PY on PATH"; exit 3; }

FIX=0
[ "${1:-}" = "--fix" ] && FIX=1

fail=0
report() { printf '\n== %s ==\n' "$1"; }

# 1. Working tree cleanliness (untracked scripts are the usual culprit).
report "untracked files"
untracked=$(git status --porcelain | grep '^??' || true)
if [ -n "$untracked" ]; then
  echo "$untracked"
  echo "note: these are not committed; the registry and the tests only see tracked files"
fi

# 2. Registry describes the committed code.
report "file registry (code scope)"
if ! $PY scripts/registry_sync__sh3d8c3258.py --check; then
  echo "FIX: $PY scripts/registry_sync__sh3d8c3258.py --apply"
  fail=1
  [ "$FIX" = 1 ] && $PY scripts/registry_sync__sh3d8c3258.py --apply
fi

# 3. Every workflow that can push serializes itself.
report "workflow concurrency"
if ! $PY scripts/add_workflow_concurrency__sh3d8c3258.py --check | tail -3; then
  echo "FIX: $PY scripts/add_workflow_concurrency__sh3d8c3258.py --apply"
  fail=1
  [ "$FIX" = 1 ] && $PY scripts/add_workflow_concurrency__sh3d8c3258.py --apply
fi

# 4. ROI artifacts match the committed DB (the recurring red-CI cause).
report "ROI reproducibility"
if $PY -m savehumanity.roi_rank__sh6cae3694 --check >/tmp/prepush_roi.log 2>&1; then
  echo "ok"
else
  tail -4 /tmp/prepush_roi.log
  echo "FIX: $PY -m savehumanity.roi_rank__sh6cae3694 && git add data/roi_rankings__*.json reports/ROI_ANALYSIS.md"
  fail=1
fi

# 5. Repo health ratchet (structural decay).
report "repo health ratchet"
if $PY scripts/repo_health__sh3d8c3258.py \
      --baseline reports/repo_health_baseline__sh3d8c3258.json >/tmp/prepush_health.log 2>&1; then
  echo "ok"
else
  tail -6 /tmp/prepush_health.log
  echo "see reports/REPO_REVIEW_AND_RECOMMENDATIONS__sh3d8c3258.md"
  fail=1
fi

# 6. Fast test subset (the full suite is in CI).
report "targeted tests"
if ! $PY -m pytest -q tests/test_registry_sync__sh3d8c3258.py \
        tests/test_add_workflow_concurrency__sh3d8c3258.py \
        tests/test_roi_rank__sh6cae3694.py >/tmp/prepush_tests.log 2>&1; then
  tail -10 /tmp/prepush_tests.log
  fail=1
fi

if [ "$fail" = 0 ]; then
  echo
  echo "pre-push gate: ALL CLEAR"
  exit 0
fi
echo
echo "pre-push gate: fix the items above (or re-run with --fix for the auto-fixable ones)"
exit 1
