#!/usr/bin/env bash
# One-command reproduction of the ROI analysis (see reports/ROI_ANALYSIS.md §7).
# Read-only on the committed databases; exits non-zero on any drift.
# Windows: use `python -m savehumanity.roi_rank__sh6cae3694` directly (fully cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== inputs (sha256) =="
sha256sum data/savehumanity.db data/savehumanity.sqlite3
echo
echo "== git state =="
git rev-parse --short HEAD 2>/dev/null || true
git branch --show-current 2>/dev/null || true
echo
echo "== recompute + compare committed artifacts =="
python3 -m savehumanity.roi_rank__sh6cae3694 --check
echo
echo "== verify README ROI front-page block =="
python3 -m savehumanity.roi_frontpage --check
echo
echo "== independent 1-contract cross-check =="
python3 -m savehumanity.signal_roi --verify
echo
echo "== unit + invariant tests =="
if python3 -c "import pytest" 2>/dev/null; then
  python3 -m pytest tests/test_roi_rank__sh6cae3694.py tests/test_roi_frontpage.py -q
else
  echo "(pytest not installed; falling back to stdlib unittest — same TestCase class)"
  python3 -m unittest tests.test_roi_rank__sh6cae3694 tests.test_roi_frontpage -v
fi
echo
echo "REPRODUCE OK — see reports/ROI_ANALYSIS.md"
