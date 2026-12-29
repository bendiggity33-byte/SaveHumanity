#!/usr/bin/env bash
# Reproduce the ROI rankings report byte-for-byte.
# Usage: tools/reproduce_roi__e005aa3b.sh [--allow-different-db]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

echo "== 1/4  frozen spec integrity (strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.json[.sha256]) =="
python - <<'PY'
import hashlib, pathlib
spec = pathlib.Path("strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.json")
actual = hashlib.sha256(spec.read_bytes()).hexdigest()
recorded = pathlib.Path(str(spec) + ".sha256").read_text().split()[0]
assert actual == recorded, f"spec tampered: {actual} != {recorded}"
print("spec sha256 OK:", actual)
PY

echo "== 2/4  input DB hashes (recorded in the report; mismatch requires --allow-different-db) =="
sha256sum data/savehumanity.db data/savehumanity.sqlite3

echo "== 3/4  run (SOURCE_DATE_EPOCH pins the only wall-clock field) =="
SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}" \
python -m savehumanity.roi_ranking "$@"

echo "== 4/4  output hashes =="
sha256sum reports/ROI_RANKINGS__e005aa3b.md data/roi_rankings__e005aa3b.csv data/roi_rankings__e005aa3b.json
echo "Done. Compare the CSV sha256 across machines: identical inputs => identical hash."
