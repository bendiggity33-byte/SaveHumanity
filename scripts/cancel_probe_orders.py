"""Cancel orphaned DEMO orders left by the 2026-12-25 source probe.

The probe (scripts/hcd93882162b__probe_sources.py) once POSTed a real
1-contract, 1-cent bid to the Kalshi DEMO account without recording it in the
trade ledger. This script lists RESTING demo orders, and cancels only orders
that match that exact signature (price $0.01, 1 contract remaining). Every
resting order is written to the audit log, cancelled or not.

Dry-run unless --execute. Demo host only (KalshiClient refuses non-demo URLs).
Official endpoint: DELETE /trade-api/v2/portfolio/events/orders/{order_id}
(docs.kalshi.com/api-reference/orders/cancel-order-v2).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.kalshi_client import KalshiClient, KalshiError  # noqa: E402


def _num(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _is_probe_signature(o: dict) -> bool:
    # V2 order fields are dollar/fixed-point strings; accept both naming styles.
    price = _num(o.get("yes_price_dollars", o.get("yes_price")))
    remaining = _num(o.get("remaining_count_fp", o.get("remaining_count")))
    if price is None or remaining is None:
        return False
    cents = price * 100 if price <= 1 else price
    return abs(cents - 1.0) < 1e-9 and abs(remaining - 1.0) < 1e-9


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true", help="actually cancel matches")
    args = ap.parse_args()

    key_id, pem = os.environ.get("KALSHI_KEY_ID"), os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        print("KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set; nothing done")
        return 2
    client = KalshiClient(key_id=key_id, private_key_pem=pem)

    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    log = {"run_utc": ts, "execute": args.execute, "resting_orders": [], "cancelled": [], "errors": []}
    try:
        orders = client.get_orders(status="resting").get("orders", []) or []
    except KalshiError as e:
        log["errors"].append(f"list resting failed: {e}")
        orders = []

    for o in orders:
        rec = {k: o.get(k) for k in ("order_id", "client_order_id", "ticker", "market_ticker", "side",
                                     "action", "status", "yes_price_dollars", "remaining_count_fp")}
        rec["matches_probe_signature"] = _is_probe_signature(o)
        log["resting_orders"].append(rec)
        if not rec["matches_probe_signature"]:
            continue
        oid = o.get("order_id")
        ticker = o.get("ticker") or o.get("market_ticker")
        if not args.execute:
            log["cancelled"].append({"order_id": oid, "action": "DRY_RUN_NOT_CANCELLED"})
            continue
        try:
            path = f"/portfolio/events/orders/{oid}"
            if ticker:
                path += f"?market_ticker={ticker}"
            resp = client.request("DELETE", path)
            log["cancelled"].append({"order_id": oid, "action": "CANCELLED", "response": resp})
        except KalshiError as e:
            log["errors"].append(f"cancel {oid} failed: {e}")

    out = ROOT / "data" / "order_hygiene" / f"{ts}__cancel_probe_orders.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(log, indent=2, default=str))
    print(json.dumps({k: (v if k != "resting_orders" else len(v)) for k, v in log.items()},
                     indent=2, default=str)[:2000])
    print(f"audit log: {out.relative_to(ROOT)}")
    return 0 if not log["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
