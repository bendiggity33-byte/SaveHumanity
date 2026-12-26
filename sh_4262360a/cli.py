"""Command-line entry point for the isolated research harness.

Examples:
    python -m sh_4262360a.cli --mode paper --out-dir research/arena-4262360a/generated
    python -m sh_4262360a.cli --auth-check

The auth-check path makes only the existing client's GET exchange-status and
GET balance calls.  It never constructs or sends an order.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from .sample_data import (sample_observations, sample_price_ticks,
                          sample_weather_actuals, sample_weather_revisions)
from .walkforward import run_walkforward, sha256_text
from .reporting import write_artifacts


def _sanitize_error(value: Any) -> str:
    text = str(value)
    text = re.sub(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
                  "[redacted private key]", text, flags=re.DOTALL)
    return text[:500]


def read_only_auth_check() -> dict[str, Any]:
    """Optional read-only demo auth check; no order methods are called."""
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    private_key = os.environ.get("KALSHI_PRIVATE_KEY", "")
    if not key_id or not private_key:
        return {"authenticated": False, "error": "Kalshi demo credentials not configured; no request sent",
                "orders_placed": 0}
    try:
        from savehumanity.kalshi_client import KalshiClient
        client = KalshiClient(key_id=key_id, private_key_pem=private_key)
        exchange = client.exchange_status()
        balance = client.get_balance()
        return {"authenticated": True, "exchange_status_ok": bool(exchange),
                "balance_payload_keys": sorted((balance or {}).keys()), "orders_placed": 0}
    except Exception as exc:  # network/auth failures are data, not a reason to stop research
        error = _sanitize_error(exc)
        if private_key:
            error = error.replace(private_key, "[redacted private key]")
        return {"authenticated": False, "error": error, "orders_placed": 0}


def _load_observations(path: str | None):
    if not path:
        return sample_observations()
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, list):
        raise ValueError("observation JSON must be a list")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("paper", "live"), default="paper",
                        help="paper creates paper records; live is read-only evaluation only")
    parser.add_argument("--observations", help="optional JSON list of observation objects")
    parser.add_argument("--out-dir", default="research/arena-4262360a/generated")
    parser.add_argument("--n-sims", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--auth-check", action="store_true", help="read-only GET auth check; no orders")
    args = parser.parse_args(argv)
    if args.auth_check:
        print(json.dumps(read_only_auth_check(), indent=2))
        return 0
    if args.n_sims < 1:
        parser.error("--n-sims must be positive")
    result = run_walkforward(_load_observations(args.observations), mode=args.mode,
                             n_sims=args.n_sims, seed=args.seed, out_dir=args.out_dir)
    written = write_artifacts(result, args.out_dir, ticks=sample_price_ticks(),
                              weather_revisions=sample_weather_revisions(),
                              weather_actuals=sample_weather_actuals())
    summary = {
        "mode": result["mode"], "execution_policy": result["execution_policy"],
        "strategy_sha256": result["strategy"]["payload_sha256"],
        "evaluations": len(result["records"]), "performance": result["performance"],
        "ledger_verify": result["ledger_verify"],
        # Portable names keep the summary byte-identical across output dirs.
        "artifacts": {key: Path(value).name for key, value in written.items()},
        "orders_placed": 0,
    }
    summary_text = json.dumps(summary, indent=2, sort_keys=True, default=str) + "\n"
    summary_digest = sha256_text(summary_text)
    summary_path = Path(args.out_dir) / f"run_summary__sh-{summary_digest[:16]}.json"
    summary_path.write_text(summary_text, encoding="utf-8", newline="\n")
    print(json.dumps({**summary, "run_summary": str(summary_path)}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
