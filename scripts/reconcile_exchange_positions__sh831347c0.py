#!/usr/bin/env python3
"""Owner-run, GET-only DEMO order/fill/position reconciliation (issue #412).

Credentials are read from the existing KALSHI_KEY_ID/KALSHI_PRIVATE_KEY
environment only when this script is explicitly run.  They are never printed
or written.  The report contains sanitized, allowlisted evidence only.

Exit status: 0 = COMPLETE, 1 = CRITICAL, 2 = INCONCLUSIVE (including missing
secrets or any failed/incomplete requested read).  No order, cancel, offset,
or hedge API is called.  The tracked DB is opened mode=ro and hashed before
and after.  Default output is isolated to sh_831347c0/, not shared reports/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity import exchange_reconciliation__sh831347c0 as rec  # noqa: E402

DEFAULT_OUT = ROOT / "sh_831347c0" / "exchange_reconciliation.json"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "savehumanity.db")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--open-only", action="store_true",
                        help="require current-position proof only for open local trades")
    parser.add_argument("--max-pages", type=int, default=25)
    parser.add_argument("--page-limit", type=int, default=200)
    parser.add_argument("--max-targeted-orders", type=int, default=200)
    return parser


def _write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _inconclusive(code: str, message: str, *, error: Exception | None = None) -> dict:
    finding = {"code": code, "severity": "inconclusive", "message": message}
    if error is not None:
        finding["error"] = rec._error_view(error)
    return {
        "schema": rec.SCHEMA,
        "status": "INCONCLUSIVE",
        "read_only": True,
        "findings": [finding],
        "orders_emitted": 0,
        "cancel_orders_emitted": 0,
        "hedge_orders_emitted": 0,
        "db_writes": 0,
    }


def main(argv=None, *, environ=None, client_factory=None) -> int:
    args = _parser().parse_args(argv)
    env = os.environ if environ is None else environ
    key_id = env.get("KALSHI_KEY_ID")
    private_key = env.get("KALSHI_PRIVATE_KEY")
    if not key_id or not private_key:
        report = _inconclusive(
            "SECRETS_ABSENT",
            "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY are not both set; no exchange request was made",
        )
        _write_report(args.out, report)
        print(f"status=INCONCLUSIVE code=SECRETS_ABSENT out={args.out}")
        return 2

    if client_factory is None:
        from savehumanity.kalshi_client import KalshiClient

        client_factory = KalshiClient
    try:
        # The default factory is the existing exact-demo-host client.  No
        # production URL or live-trading opt-in is accepted by this CLI.
        client = client_factory(key_id=key_id, private_key_pem=private_key)
        report = rec.reconcile_account(
            client, args.db, include_closed=not args.open_only,
            max_pages=args.max_pages, page_limit=args.page_limit,
            max_targeted_orders=args.max_targeted_orders,
        )
    except Exception as exc:  # noqa: BLE001 - never echo exception text/secrets
        report = _inconclusive(
            "RECONCILIATION_FAILED",
            "reconciliation could not complete; exception text is deliberately omitted",
            error=exc,
        )
        _write_report(args.out, report)
        print(f"status=INCONCLUSIVE code=RECONCILIATION_FAILED out={args.out}")
        return 2

    _write_report(args.out, report)
    findings = report.get("summary", {}).get("findings", len(report.get("findings") or []))
    print(f"status={report['status']} findings={findings} out={args.out}")
    return rec.exit_code(report)


if __name__ == "__main__":
    raise SystemExit(main())
