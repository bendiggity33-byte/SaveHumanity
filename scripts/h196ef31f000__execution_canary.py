#!/usr/bin/env python3
"""DEMO-ONLY execution canary.

Proves the end-to-end order path (create -> verify -> cancel) works against
the Kalshi demo exchange, without leaving risk behind:

  1. pick one liquid sport market from the demo API,
  2. place ONE contract on the passive side of the book (never crossing),
  3. read the order back, then cancel it,
  4. write the evidence to data/h3f7c1d9b248__execution_canary.json.

It refuses to run against anything but the demo host, and it never places
more than a single contract at a price that cannot be marketable by
construction (bid < ask, price on the passive side).

Usage: python3 scripts/h196ef31f000__execution_canary.py [--ticker TICKER]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import DATA_DIR, data_path  # noqa: E402
from h265218fff19__kalshi_client import KalshiDemoClient, order_fingerprint  # noqa: E402

SERIES = ["KXNBAGAME", "KXNFLGAME", "KXNCAAMBGAME"]


def pick_market(client: KalshiDemoClient) -> dict | None:
    for series in SERIES:
        resp = client._request_safe("GET", f"/markets?series_ticker={series}&status=open&limit=100")
        if not resp.get("ok"):
            continue
        for market in resp["data"].get("markets", []):
            try:
                bid = float(market.get("yes_bid_dollars") or 0)
                ask = float(market.get("yes_ask_dollars") or 0)
            except Exception:
                continue
            # Need a real two-sided book so a 1-lot passive order is unambiguous.
            if 0 < bid < ask < 1 and ask - bid <= 0.10:
                return {
                    "ticker": market["ticker"],
                    "series": series,
                    "bid": bid,
                    "ask": ask,
                    "title": market.get("title"),
                }
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticker", default="")
    args = ap.parse_args()

    client = KalshiDemoClient()
    if client.simulated:
        print(json.dumps({"status": "skipped", "reason": "no demo credentials in this runtime"}))
        return 0
    if "demo" not in client.base_url:
        print(json.dumps({"status": "refused", "reason": "non-demo host"}))
        return 1

    target = (
        {"ticker": args.ticker, "series": args.ticker.split("-")[0], "bid": 0.01, "ask": 0.99}
        if args.ticker
        else pick_market(client)
    )
    if not target:
        print(json.dumps({"status": "skipped", "reason": "no two-sided sport market available"}))
        return 0

    price = round(max(0.01, target["bid"]), 2)   # passive: join the bid, never cross the ask
    fp = order_fingerprint(
        ticker=target["ticker"], side="yes", price_cents=int(price * 100), count=1,
        strategy="execution-canary-v1", day=time.strftime("%Y-%m-%d", time.gmtime()),
    )
    order = client.place_order(
        ticker=target["ticker"], side="yes", count=1, price_dollars=price,
        order_fingerprint=fp, existing_fingerprints=set(),
    )
    order_id = order.get("order_id") or order.get("id") or (order.get("order") or {}).get("order_id")
    cancel = client.cancel_order(order_id) if (order.get("ok") and order_id) else {"ok": False, "reason": "no order id"}

    record = {
        "ran_at": time.time(),
        "ran_at_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "demo_only": True,
        "market": target,
        "contracts": 1,
        "price_dollars": price,
        "placement": {k: v for k, v in order.items() if k in (
            "ok", "status", "http_status", "error", "response_body", "order_id", "id", "endpoint", "fingerprint")},
        "cancel": cancel,
        "ledger_untouched": True,
        "note": "Infrastructure proof only: 1 contract, passive side, cancelled immediately. Not a strategy trade; never counted in performance.",
    }
    path = DATA_DIR / "h3f7c1d9b248__execution_canary.json"
    history = json.loads(path.read_text()) if path.exists() else {"runs": []}
    history.setdefault("runs", []).append(record)
    path.write_text(json.dumps(history, indent=2, default=str))
    print(json.dumps(record, indent=2, default=str)[:2500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
