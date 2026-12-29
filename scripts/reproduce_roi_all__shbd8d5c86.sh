#!/usr/bin/env bash
# One command to reproduce the whole ROI front door (session shbd8d5c86):
# the tables at the top of README.md / reports/ROI_SIMPLE.md, verified
# against all three underlying ROI implementations. Read-only; no network,
# no keys. Exits non-zero on any drift.
# Windows: use `python -m savehumanity.roi_simple__shbd8d5c86 --check` directly.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== ROI front door + all three underlying systems =="
python3 -m savehumanity.roi_simple__shbd8d5c86 --check
echo
echo "== ROI test suites =="
python3 -m pytest \
  tests/test_roi_simple__shbd8d5c86.py \
  tests/test_roi_rank__sh214a4f89.py \
  tests/test_roi_rank__sh6cae3694.py \
  tests/test_roi_rank.py -q
echo
echo "REPRODUCE ALL OK — see reports/ROI_SIMPLE.md"
