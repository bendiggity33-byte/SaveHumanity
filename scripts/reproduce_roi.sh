#!/usr/bin/env bash
# Reproduce the ROI ranking (spec SH-ROI-RANK-v1) from the committed, content-hashed snapshot.
# Usage:  bash scripts/reproduce_roi.sh            (PYTHON=... to pick an interpreter)
# Needs only the repo + requirements.txt. No network, no Kalshi keys, does not touch the live DB.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" -m savehumanity.roi_rank verify --snapshot-dir data/roi_snapshot
"$PY" -m savehumanity.roi_rank rank --snapshot-dir data/roi_snapshot
if git rev-parse --git-dir >/dev/null 2>&1; then
  if git diff --quiet -- reports/ROI_RANKING.md data/roi_ranking.json data/roi_ranking.csv data/roi_settled_signals.csv; then
    echo "reproduce_roi: outputs byte-identical to the committed ranking."
  else
    echo "reproduce_roi: outputs DIFFER from the committed ranking (see git diff)." >&2
    exit 1
  fi
fi
