#!/usr/bin/env bash
# Reproduce the signal ROI ranking (session shc9be2d49).
# Usage: scripts/reproduce_roi.sh            (from anywhere inside the repo)
# Needs only Python 3.11+ (stdlib). No network, no Kalshi keys, read-only DB.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" -m savehumanity.roi_ranking__shc9be2d49 --db data/savehumanity.db \
  --out-md reports/ROI_RANKING__shc9be2d49.md \
  --out-json data/roi_ranking__shc9be2d49.json
sha256sum reports/ROI_RANKING__shc9be2d49.md data/roi_ranking__shc9be2d49.json 2>/dev/null \
  || shasum -a 256 reports/ROI_RANKING__shc9be2d49.md data/roi_ranking__shc9be2d49.json
