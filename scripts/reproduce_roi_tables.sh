#!/usr/bin/env bash
# One command to reproduce every ROI table at the top of README.md.
# Reads only committed files (except the optional DB check). Exits non-zero on any drift.
#
#   bash scripts/reproduce_roi_tables.sh
#
# Windows: run the four `python -m ...` lines below directly in PowerShell.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1. book + strategy/group ranking (snapshot -> ranking, fails on drift) =="
python -m savehumanity.roi_rank rank --check

echo "== 2. category market-price baseline (snapshot -> ranking, fails on drift) =="
python -m savehumanity.category_roi rank --check

echo "== 3. signal ROI recomputed from the DB (read-only, fingerprint match) =="
python -m savehumanity.signal_roi --verify

echo "== 4. README ROI block matches the committed data =="
python -m savehumanity.readme_roi --check

echo "== 5. tests for every ROI module =="
python -m pytest tests/test_roi_rank__sh214a4f89.py tests/test_category_roi.py \
  tests/test_readme_roi.py tests/test_roi_rank__sh6cae3694.py -q

echo
echo "REPRODUCE OK — every ROI table at the top of README.md matches the committed data."
