"""CLI for the read-only Strategy Lab.

Example:
  python -m savehumanity.strategy_lab --root . --no-write
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .runner import DEFAULT_ARCHIVE, DEFAULT_RESOLUTIONS, ROOT, run_experiment


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only frozen Kalshi DEMO strategy backtests; never places orders.")
    parser.add_argument("--root", default=str(ROOT), help="repository/artifact root")
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE), help="JSONL or JSONL.gz quote archive")
    parser.add_argument("--resolutions", default=str(DEFAULT_RESOLUTIONS), help="finalized YES/NO resolution JSONL")
    parser.add_argument("--no-write", action="store_true", help="run in memory without writing artifacts")
    parser.add_argument("--bootstrap-iterations", type=int, default=1000)
    parser.add_argument("--spec-set", choices=("v1", "v2"), default="v1",
                        help="frozen strategy grid; v2 is an isolated nested gate-count ablation")
    parser.add_argument("--calibrate", action="store_true",
                        help="run point-in-time probability calibration on verified resolutions")
    parser.add_argument("--calibration-resolutions",
                        default=str(ROOT / "data" / "strategy_lab" / "verified_resolutions.jsonl"),
                        help="verified resolution JSONL used by --calibrate")
    parser.add_argument("--collect-feeds", action="store_true",
                        help="read-only public scoreboard collection; no Kalshi credentials or orders")
    parser.add_argument("--prepare-verified", action="store_true",
                        help="audit raw resolutions and write verified-only replay input")
    parser.add_argument("--dates", default="20261225,20261226,20261227,20261228",
                        help="comma-separated YYYYMMDD scoreboard dates")
    parser.add_argument("--leagues", default="NBA,NFL,NCAAF,MBB,WBB",
                        help="comma-separated public scoreboard leagues")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if args.calibrate:
        from .calibration import run_calibration
        payload = run_calibration(root=root, archive=Path(args.archive),
                                  resolutions_path=Path(args.calibration_resolutions),
                                  write=not args.no_write,
                                  bootstrap_iterations=args.bootstrap_iterations)
        print(json.dumps({
            "execution_policy": payload["execution_policy"],
            "resolved_markets": payload["inputs"]["split"]["resolved_markets"],
            "observation_rows": len(payload["observations"]),
            "holdout": {row["model"]: {"n": row["n"], "brier": row["brier"],
                                         "log_loss": row["log_loss"]}
                        for row in payload["summary"] if row["scope"] == "holdout"},
            "outputs": payload.get("outputs", {}),
        }, indent=2, sort_keys=True, allow_nan=False))
        return 0
    if args.collect_feeds:
        from .collect import collect_feeds
        summary = collect_feeds(root=root, dates=args.dates.split(","), leagues=args.leagues.split(","))
        print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))
        return 0 if summary["successes"] == len(summary["records"]) else 1
    if args.prepare_verified:
        from .verification import prepare_verified_resolutions
        summary = prepare_verified_resolutions(root, Path(args.resolutions))
        print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))
        return 0
    payload = run_experiment(root=root, archive=Path(args.archive),
                             resolutions_path=Path(args.resolutions), write=not args.no_write,
                             bootstrap_iterations=args.bootstrap_iterations, spec_set=args.spec_set)
    summary = {
        "run_id": payload["run_id"],
        "spec_set": payload.get("spec_set", "v1"),
        "execution_policy": payload["execution_policy"],
        "resolved_markets": payload["split"]["resolved_markets"],
        "specs": len(payload["specs"]),
        "outputs": payload.get("outputs", {}),
        "holdout": {
            spec_id: {
                "settled": row["metrics"]["settled"],
                "roi": row["metrics"]["roi_on_settled_cost"],
                "pnl_usd": row["metrics"]["pnl_usd"],
            }
            for spec_id, row in payload["runs"]["holdout"].items()
        },
    }
    print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
