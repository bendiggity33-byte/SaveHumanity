#!/usr/bin/env bash
# One-command reproduction of the ROI analysis — canonical front door first.
#
#   bash scripts/reproduce_roi.sh
#
# Canonical contract (numbers-only fingerprint, stable across price-tick
# ingestion): python3 -m savehumanity.roi_summary --check
# Deep-dive engines are cross-checked read-only:
#   * signal_roi --verify            (1-contract fingerprints)
#   * roi_rank rank --check          (flat-stake snapshot, data/roi_dataset/)
# The ladder module's own --check (roi_rank__sh6cae3694) folds the whole-DB
# byte hash into its payload, so it breaks whenever ticks are ingested even
# if no ranked number changed; its numbers are covered live by roi_summary
# --check above. Regenerate that report with
# `python3 -m savehumanity.roi_rank__sh6cae3694` when the DB snapshot moves.
# Windows: run the three python commands directly (fully cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== canonical ROI front door (reports/ROI.md + README block) =="
python3 -m savehumanity.roi_summary --check
echo
echo "== 1-contract engine fingerprints =="
python3 -m savehumanity.signal_roi --verify >/dev/null && echo "signal_roi: REPRODUCTION MATCH"
echo
echo "== flat-stake snapshot ranking =="
python3 -m savehumanity.roi_rank rank --check
echo
echo "== ROI tests =="
python3 -m pytest tests/test_roi_summary.py tests/test_roi_rank__sh214a4f89.py tests/test_roi_rank.py -q
echo
echo "REPRODUCE OK — start at reports/ROI.md (or the ROI block at the top of README.md)"
