"""CLI runner for the integrated demo cycle (session sh9531e0ea).

Usage (GitHub Actions, secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY set):
    python3 scripts/cycle__sh9531e0ea.py [--dry-run] [--limit 100]

Step 1 is always the read-only auth check. Orders are placed only on a
BET decision (>=75% of 10 gates incl. hard gates), only when auth passed,
and never twice for the same deterministic client_order_id. Without
credentials the cycle still runs DB-state analysis and logs the verdict.
Exit code is 0 unless an unexpected internal error escapes run_cycle.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.cycle__sh9531e0ea import run_cycle  # noqa: E402
from savehumanity.kalshi_client import KalshiClient  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="never place orders")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()

    import os
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    client = None
    if key_id and pem:
        try:
            client = KalshiClient(key_id=key_id, private_key_pem=pem)
        except Exception as exc:  # malformed PEM etc: log, continue DB-only
            print(f"client construction failed (continuing DB-only): {exc}")
    summary = run_cycle(args.root, client=client, execute=not args.dry_run,
                        market_limit=args.limit)
    print(json.dumps({k: v for k, v in summary.items() if k != "rejections"}, indent=2, default=str))
    print(f"rejections={summary['rejections_logged']} errors={summary['errors']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
