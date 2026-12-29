#!/usr/bin/env bash
# One command to reproduce every ROI number shown at the top of README.md.
#
#   bash scripts/reproduce_roi.sh
#
# Read-only on the committed databases. No network, no Kalshi credentials, no
# orders. Exits non-zero on the first failing check, so it is safe in CI.
#
# Steps (each prints its own PASS/FAIL line):
#   1. ROI analysis recompute      python -m savehumanity.roi_rank__sh6cae3694 --check
#   2. Independent cross-check     python -m savehumanity.signal_roi --verify
#   3. README tables match         python -m savehumanity.roi_front_page --check
#   4. Invariant + unit tests      tests/test_roi_*.py (pytest, or unittest fallback)
#
# Windows: run the same `python -m ...` commands directly (fully cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"

echo "== inputs (informational SHA-256; NOT part of any pass/fail check) =="
sha256sum data/savehumanity.db data/savehumanity.sqlite3 2>/dev/null || true
echo "git: $(git rev-parse --short HEAD 2>/dev/null || echo unknown) on $(git branch --show-current 2>/dev/null || echo unknown)"
echo

echo "== 1/4 ROI analysis recompute (fingerprint check) =="
"$PY" -m savehumanity.roi_rank__sh6cae3694 --check
echo

echo "== 2/4 independent cross-check (signal_roi) =="
"$PY" -m savehumanity.signal_roi --verify
echo

echo "== 3/4 README ROI tables match the artifacts =="
"$PY" -m savehumanity.roi_front_page --check
echo

echo "== 4/4 invariant + unit tests =="
TESTS="tests/test_roi_rank__sh6cae3694.py tests/test_roi_front_page__b6306190.py"
if "$PY" -c "import pytest" 2>/dev/null; then
  "$PY" -m pytest $TESTS -q -p no:cacheprovider
else
  echo "(pytest not installed; falling back to stdlib unittest — same TestCase classes)"
  for t in $TESTS; do
    PYTHONPATH="$PWD/tests:$PWD" "$PY" -m unittest "$(basename "${t%.py}")" -v
  done
fi
echo

echo "REPRODUCE OK — every ROI number at the top of README.md was recomputed from the committed data."
