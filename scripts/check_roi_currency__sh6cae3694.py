"""Live-currency gate for the ROI front door (session arena/d814528d).

``roi_rank__sh6cae3694 --check`` recomputes the ROI payload from TODAY'S
databases and fails if the committed artifacts no longer match. That is the
correct place for the question "is the published report still true?" — but
it is the WRONG question for a unit test, because scheduled research bots
append signals/simulations every few minutes. Putting it in the test suite
is what made the ROI tests red on every bot commit (and invited the fix
"re-baseline the magic numbers", which silences real regressions).

This script is the publication-time gate. Run it either:

* **after** regenerating artifacts in the same job (then it must pass), or
* standalone to report drift without failing a build that does not own the
  regeneration (``--advisory``).

Exit codes:
    0  artifacts match the live databases
    1  drift detected (artifacts must be regenerated and committed)
    2  databases missing / unusable (fail closed, never a silent pass)

Usage:
    python3 scripts/check_roi_currency__sh6cae3694.py
    python3 scripts/check_roi_currency__sh6cae3694.py --advisory
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity import roi_rank__sh6cae3694 as roi_rank  # noqa: E402

DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"
ARTIFACT = ROOT / "data" / "roi_rankings__sh6cae3694.json"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--advisory", action="store_true",
                    help="report drift but exit 0 (for jobs that do not own regeneration)")
    args = ap.parse_args(argv)

    if not DB.exists():
        print(f"FAIL: production database missing: {DB}", file=sys.stderr)
        return 2
    if not ARTIFACT.exists():
        print(f"FAIL: ROI artifact missing: {ARTIFACT} — run "
              f"`python3 -m savehumanity.roi_rank__sh6cae3694`", file=sys.stderr)
        return 2

    live = roi_rank.compute(DB, FINALS)
    committed = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    same = committed.get("payload_sha256") == live["payload_sha256"]
    report = {
        "artifact_sha256": committed.get("payload_sha256"),
        "live_sha256": live["payload_sha256"],
        "match": same,
        "live_counts": live.get("counts"),
        "committed_counts": committed.get("counts"),
        "live_settled": len(live.get("settled_signals") or []),
        "committed_settled": len(committed.get("settled_signals") or []),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if same:
        print("OK: ROI artifacts match the live databases.")
        return 0
    msg = ("DRIFT: committed ROI artifacts no longer match the live databases. "
           "Regenerate with `python3 -m savehumanity.roi_rank__sh6cae3694` and "
           "commit data/roi_rankings__sh6cae3694.json + reports/ROI_ANALYSIS.md "
           "in the SAME change.")
    print(msg, file=sys.stderr)
    return 0 if args.advisory else 1


if __name__ == "__main__":
    raise SystemExit(main())
