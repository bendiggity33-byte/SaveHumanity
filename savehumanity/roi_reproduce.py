"""ROI reproducibility umbrella — ONE command that proves every ROI artifact.

The repository carries four independent, content-addressed ROI artifacts:

* ``data/roi/signal_roi_latest.json``        (signal_roi — one-contract baseline)
* ``data/roi_rankings__sh6cae3694.json``     (roi_rank__sh6cae3694 — 1-unit ladder)
* ``data/roi_dataset/ranking_manifest.json`` (roi_rank — flat-stake snapshot)
* ``ROI_AT_A_GLANCE.md``                    (roi_glance — the front door)

and two human-readable front-door pages built from them
(``reports/SIGNAL_ROI_RANKING.md``, ``reports/ROI_ANALYSIS.md``, plus
``reports/ROI_RANKING.md``). This module runs every check and prints ONE
summary table. It exits non-zero if any check fails, so it can be gated in CI.

CLI:

    python -m savehumanity.roi_reproduce          # verify everything
    python -m savehumanity.roi_reproduce --json   # machine-readable summary
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (label, argv) — each command must exit 0 to pass.
CHECKS = [
    ("SIGNAL_ROI_RANKING (signal_roi --verify)",
     ["-m", "savehumanity.signal_roi", "--verify"]),
    ("ROI_RANKING snapshot (roi_rank rank --check)",
     ["-m", "savehumanity.roi_rank", "rank", "--check"]),
    ("ROI_ANALYSIS ladder (roi_rank__sh6cae3694 --check)",
     ["-m", "savehumanity.roi_rank__sh6cae3694", "--check"]),
    ("ROI_AT_A_GLANCE front door (roi_glance --check)",
     ["-m", "savehumanity.roi_glance", "--check"]),
]


def run_check(argv: list[str]) -> tuple[int, str, float]:
    cmd = [sys.executable, *argv]
    start = time.time()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    elapsed = time.time() - start
    out = (proc.stdout or "").strip()
    # keep the last useful line (e.g. "REPRODUCTION MATCH", "GLANCE OK")
    last = out.splitlines()[-1] if out else "(no output)"
    return proc.returncode, last, elapsed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Run every ROI reproducibility check and print one summary table.")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON instead of the table")
    args = ap.parse_args(argv)

    results = []
    for label, cmd in CHECKS:
        code, last, elapsed = run_check(cmd)
        results.append({
            "check": label,
            "command": f"python -m {' '.join(cmd[1:])}",
            "exit_code": code,
            "status": "PASS" if code == 0 else "FAIL",
            "note": last,
            "seconds": round(elapsed, 2),
        })

    passed = all(r["status"] == "PASS" for r in results)

    if args.json:
        print(json.dumps({"ok": passed, "checks": results}, indent=2, sort_keys=True))
    else:
        print("=" * 78)
        print("ROI REPRODUCTION — one command, every pack")
        print("=" * 78)
        print(f"{'PACK':<52}{'STATUS':<6}{'TIME':>6}")
        print("-" * 78)
        for r in results:
            mark = "PASS" if r["status"] == "PASS" else "FAIL"
            print(f"{r['check']:<52}{mark:<6}{r['seconds']:>5.1f}s")
        print("-" * 78)
        for r in results:
            print(f"  [{r['status']}] {r['check']}")
            print(f"      $ {r['command']}")
            print(f"      {r['note']}")
        print("=" * 78)
        print("ALL CHECKS PASS" if passed else "AT LEAST ONE CHECK FAILED")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
