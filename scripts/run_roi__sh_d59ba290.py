#!/usr/bin/env python3
"""One-command ROI reproduction for CI and for humans. UID: sh-d59ba290-roi-v1

Runs the whole chain and fails loudly if anything disagrees:

    build  -> freeze the verified dataset from the canonical DB
    rank   -> recompute metrics, rewrite reports/ROI_SIMPLE.md + reports/roi/*
    verify -> re-derive the dataset and prove it still matches the frozen hash
    guard  -> re-run `rank` and assert the outputs are byte-identical (determinism)

Usage:
    python scripts/run_roi__sh_d59ba290.py             # full run + verification
    python scripts/run_roi__sh_d59ba290.py --quick     # skip the determinism re-run

Exit codes: 0 all good · 1 verification or determinism failure · 2 environment problem.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = (
    ROOT / "reports" / "ROI_SIMPLE.md",
    ROOT / "reports" / "roi_dashboard.html",
    ROOT / "docs" / "roi.html",
    ROOT / "reports" / "roi" / "roi_leaderboard.csv",
    ROOT / "reports" / "roi" / "roi_signals.csv",
    ROOT / "reports" / "roi" / "roi_gate_ladder.csv",
    ROOT / "reports" / "roi" / "roi_categories.csv",
    ROOT / "reports" / "roi" / "roi_walk_forward.csv",
    ROOT / "reports" / "roi" / "roi_power.csv",
    ROOT / "reports" / "roi" / "roi_gate_ablation.csv",
)


def _run(*args: str) -> int:
    print(f"\n$ python -m savehumanity.roi {' '.join(args)}", flush=True)
    proc = subprocess.run([sys.executable, "-m", "savehumanity.roi", *args], cwd=ROOT)
    return proc.returncode


def _digests() -> dict[str, str]:
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in ARTIFACTS if p.exists()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true",
                        help="skip the determinism re-run")
    args = parser.parse_args(argv)

    if not (ROOT / "data" / "savehumanity.db").exists():
        print("canonical DB missing: data/savehumanity.db", file=sys.stderr)
        return 2

    if _run("all") != 0:
        print("build/rank failed", file=sys.stderr)
        return 1
    first = _digests()

    if _run("verify") != 0:
        print("VERIFY FAILED — the frozen dataset does not reproduce from the DB.",
              file=sys.stderr)
        return 1

    if not args.quick:
        if _run("rank") != 0:
            print("second rank pass failed", file=sys.stderr)
            return 1
        second = _digests()
        drift = sorted(k for k in set(first) | set(second) if first.get(k) != second.get(k))
        if drift:
            print("DETERMINISM FAILED — these artifacts changed between identical runs:",
                  file=sys.stderr)
            for name in drift:
                print(f"  {name}", file=sys.stderr)
            return 1
        print(f"\ndeterminism OK across {len(first)} artifacts")

    print("\nROI reproduction complete. Artifacts:")
    for name in sorted(first):
        print(f"  {name}  {first[name][:16]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
