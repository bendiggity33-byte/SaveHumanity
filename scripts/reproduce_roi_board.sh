#!/usr/bin/env bash
# One-command reproduction of the ROI leaderboard (README "START HERE" block and
# reports/ROI_LEADERBOARD.md). Reads ONLY the committed, hashed snapshot in
# data/roi_dataset/. No database, no network, no API keys.
# Windows: run the three python lines directly (they are cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"   # override with PYTHON=/path/to/venv/bin/python
if ! "$PY" -c "import pytest" 2>/dev/null; then
  echo "pytest is missing for $PY. Run: $PY -m pip install -r requirements.txt  (or set PYTHON=<venv python>)" >&2
  exit 1
fi

echo "== snapshot (sha256) =="
sha256sum data/roi_dataset/signals_snapshot.csv
echo

echo "== 1. rebuild leaderboard + README block; fail on any drift =="
"$PY" -m savehumanity.roi_board --check
echo

echo "== 2. re-derive ranking.csv / ranking.json; fail on drift =="
"$PY" -m savehumanity.roi_rank rank --check
echo

echo "== 3. unit + reproducibility tests =="
"$PY" -m pytest tests/test_roi_board.py tests/test_roi_rank.py -q

echo
echo "REPRODUCE OK — see reports/ROI_LEADERBOARD.md (start at the README 'START HERE' block)"
