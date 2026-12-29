#!/usr/bin/env bash
# One-command reproduction of the ROI analysis — the 4.0 umbrella.
#
# Runs EVERY ROI pack and every check the repository keeps, and fails loudly
# if any number drifted from the committed artifacts:
#
#   1. savehumanity.signal_roi --verify           (one-contract baseline)
#   2. savehumanity.roi_rank rank --check         (flat-stake snapshot)
#   3. savehumanity.roi_rank__sh6cae3694 --check  (1-unit ladder)
#   4. savehumanity.roi_glance --check            (ROI_AT_A_GLANCE.md front door)
#
# Read-only on the committed databases; writes NOTHING; no network; no keys.
# Windows: `python -m savehumanity.roi_reproduce` (fully cross-platform) —
# this script is bash sugar for CI/Unix only.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== ROI REPRODUCTION (umbrella) =="
python3 -m savehumanity.roi_reproduce

echo
echo "== inputs (sha256) =="
sha256sum data/savehumanity.db data/savehumanity.sqlite3 2>/dev/null || true
echo
echo "== git state =="
git rev-parse --short HEAD 2>/dev/null || true
git branch --show-current 2>/dev/null || true
echo
echo "== unit tests (pytest when available, unittest otherwise) =="
if python3 -c "import pytest" 2>/dev/null; then
  python3 -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py \
    tests/test_roi_rank__sh214a4f89.py tests/test_roi_glance.py -q
elif .venv/bin/python -c "import pytest" 2>/dev/null; then
  .venv/bin/python -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py \
    tests/test_roi_rank__sh214a4f89.py tests/test_roi_glance.py -q
else
  echo "(pytest not installed; running stdlib-unittest packs only)"
  python3 -m unittest tests.test_roi_rank__sh6cae3694 tests.test_roi_glance -v
fi
echo
echo "REPRODUCE OK — see ROI_AT_A_GLANCE.md"
