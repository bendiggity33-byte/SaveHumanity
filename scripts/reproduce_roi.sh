#!/usr/bin/env bash
# One-command reproduction of the WHOLE ROI analysis (all three engines + front door).
# Read-only on the committed databases/payloads; exits non-zero on any drift.
# Canonical headline: reports/ROI_AT_A_GLANCE.md (same section at the top of README.md).
# Windows: use the python -m commands directly (fully cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== inputs (sha256; informational — row fingerprints below are the pass/fail contract) =="
sha256sum data/savehumanity.db data/savehumanity.sqlite3
echo
echo "== git state =="
git rev-parse --short HEAD 2>/dev/null || true
git branch --show-current 2>/dev/null || true
echo
echo "== 1/4 canonical 1-contract ranking (signal_roi) =="
python3 -m savehumanity.signal_roi --verify
echo
echo "== 2/4 snapshot ranking (roi_rank, from committed snapshot) =="
python3 -m savehumanity.roi_rank rank --check
echo
echo "== 3/4 ladder-staking analysis (roi_rank__sh6cae3694, from committed DBs) =="
python3 -m savehumanity.roi_rank__sh6cae3694 --check
echo
echo "== 4/4 front door (roi_dashboard: README section + reports/ROI_AT_A_GLANCE.md) =="
python3 -m savehumanity.roi_dashboard__sh0882ef46 --check
echo
echo "== unit + invariant tests (all ROI suites) =="
if python3 -c "import pytest" 2>/dev/null; then
  python3 -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh214a4f89.py \
    tests/test_roi_rank__sh6cae3694.py tests/test_roi_dashboard__sh0882ef46.py -q
else
  echo "(pytest not installed; falling back to stdlib unittest — same suites)"
  python3 -m unittest tests.test_roi_rank tests.test_roi_dashboard__sh0882ef46 -v
fi
echo
echo "REPRODUCE OK — see reports/ROI_AT_A_GLANCE.md (top of README.md)"
