#!/usr/bin/env bash
# Regenerate + verify every committed artifact that is DERIVED from the
# canonical databases.
#
# WHY THIS EXISTS. The reproducibility gates (roi_rank__sh6cae3694 --check,
# roi_rank rank --check, signal_roi --verify) recompute reports from
# data/savehumanity.db and fail loudly on any drift. They are deliberately
# strict: they are the tamper-evidence story of the project. But a scheduled
# cycle that appends rows to the DB and commits WITHOUT regenerating those
# artifacts turns every later job that runs the suite red. That is what
# happened on 2026-12-29: the committed artifacts were pinned to a 51-settled
# DB while the DB had advanced to 63, and three scheduled workflows on main
# ("Refresh Official Data & Rebuild", "SH2 24-7 Tracking & Demo Trading Cycle",
# "SaveHumanity canonical cycle") failed on their test steps.
#
# The bot commits carry `[skip ci]`, so ci.yml never runs on exactly the pushes
# that change the DB — the drift is therefore invisible until an unrelated
# scheduled job trips it. Any workflow that commits data/savehumanity.db should
# call this script BEFORE `git add` so the DB and its derived artifacts always
# land in the same commit.
#
# Safety: read-only on the databases (opened mode=ro by the generators); writes
# only the artifacts listed under "touched" below. No network, no secrets, no
# order path is ever reached. Demo-only project; real money stays hard-disabled.
#
# Usage:
#   bash scripts/regenerate_derived_artifacts.sh          # regenerate + verify
#   bash scripts/regenerate_derived_artifacts.sh --check  # verify only (CI gate)
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

TOUCHED=(
  reports/ROI_ANALYSIS.md
  reports/ROI_RANKING.md
  data/roi_rankings__sh6cae3694.json
  data/signal_roi_rankings__sh6cae3694.csv
  data/roi_dataset
  data/roi
  reports/SIGNAL_ROI_RANKING.md
  reports/ROI_BOTTOM_LINE.md
  reports/ACTUAL_ROI.md
  reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md
  data/research
)

if [[ "${1:-}" == "--check" ]]; then
  echo "== verify only =="
  "$PY" -m savehumanity.roi_rank__sh6cae3694 --check
  "$PY" -m savehumanity.roi_rank rank --check
  "$PY" -m savehumanity.signal_roi --verify
  echo "ALL DERIVED-ARTIFACT GATES OK"
  exit 0
fi

echo "== regenerate: simple ROI front door (sh6cae3694) =="
"$PY" -m savehumanity.roi_rank__sh6cae3694

echo "== regenerate: frozen snapshot ranking (roi_rank) =="
"$PY" -m savehumanity.roi_rank all

echo "== regenerate: signal ROI leaderboard (signal_roi) =="
"$PY" -m savehumanity.signal_roi

echo "== regenerate: authoritative actual ROI (actual_roi, fill-confirmed) =="
"$PY" -m savehumanity.actual_roi --json data/roi/actual_roi_latest.json --md reports/ACTUAL_ROI.md

echo "== regenerate: authoritative research dashboard =="
"$PY" -m savehumanity.authoritative_report

echo "== verify all gates =="
"$PY" -m savehumanity.roi_rank__sh6cae3694 --check
"$PY" -m savehumanity.roi_rank rank --check
"$PY" -m savehumanity.signal_roi --verify

echo
echo "== stage these paths in the same commit that stages data/savehumanity.db =="
for p in "${TOUCHED[@]}"; do
  [[ -e "$p" ]] && echo "  $p"
done
echo "DERIVED ARTIFACTS REGENERATED AND VERIFIED"
