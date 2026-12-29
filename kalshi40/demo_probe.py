"""Read-only Kalshi DEMO probe: maker-fee measurement + book-depth snapshots.

Purpose (S-40-01 remainder + S-40-04 remainder)
------------------------------------------------
Two load-bearing assumptions in the kalshi40 reports can only be settled
against the live API:

1. **Maker fee = 0.00** — the entire §4d stress matrix hinges on it.
2. **Queue position inferred from print volume** — the archive has no book
   depth, so S-40-04's queue scenarios are an approximation.

This module measures both *without placing any order*:

* ``fees`` mode authenticates (Ed25519/RSA-PSS via the legacy client),
  then reads order/fill history (`GET /portfolio/orders`,
  `GET /portfolio/fills`) and aggregates every fee-bearing field actually
  returned. If history contains maker fills with explicit maker-fee fields,
  the assumed 0.00 is confirmed or refuted by the account's own record.
  Nothing is published except sanitized aggregates (field names + totals +
  counts): no balance, no raw payloads, no credentials.
* ``orderbooks`` mode snapshots public depth for chosen tickers
  (`GET /markets/{ticker}/orderbook`, unsigned), giving the depth
  distribution the queue model currently guesses at.
* ``auth`` mode is the balance-only connectivity check.

Safety invariants: GET requests only (enforced by construction — this
module never calls a POST path, and tests assert the transport saw only
GETs); credentials come from ``KALSHI_KEY_ID`` / ``KALSHI_PRIVATE_KEY``
env (GitHub Actions secrets), are never logged or written; demo host is
re-asserted by the underlying client on every request. Run it via
`.github/workflows/kalshi40-demo-fee-probe.yml` (manual dispatch).
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# fee extraction (defensive: API field names are discovered, not assumed)
# ---------------------------------------------------------------------------
def fee_fields(obj, prefix: str = "") -> list[tuple[str, float]]:
    """Every ``(path, value)`` whose key contains "fee" and parses numeric."""
    found: list[tuple[str, float]] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if "fee" in str(key).lower():
                try:
                    found.append((path, float(value)))
                except (TypeError, ValueError):
                    pass
            elif isinstance(value, (dict, list)):
                found.extend(fee_fields(value, path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(fee_fields(item, f"{prefix}[{i}]"))
    return found


def _records(payload: dict, *keys: str) -> list[dict]:
    for key in keys:
        value = payload.get(key)
        if isinstance(value, list):
            return [v for v in value if isinstance(v, dict)]
    return []


def summarize_fees(orders_by_status: dict[str, dict], fills_payload: dict | None) -> dict:
    """Aggregate fee fields from orders/fills payloads into a publishable dict.

    Maker/taker attribution is reported **only** when the payload carries
    explicit maker/taker fee fields or an ``is_taker`` flag; otherwise the
    totals are labelled unclassified rather than guessed at.
    """
    sources: dict[str, dict] = {}
    for label, payload in orders_by_status.items():
        records = _records(payload or {}, "orders")
        totals: dict[str, float] = {}
        n_with_fees = 0
        for rec in records:
            fields = fee_fields(rec)
            if fields:
                n_with_fees += 1
            for path, value in fields:
                # aggregate by bare field name (first path segment after any index)
                name = path.split(".")[-1].strip("[]0123456789")
                totals[name] = totals.get(name, 0.0) + value
        sources[f"orders[{label}]"] = {
            "n_records": len(records),
            "n_records_with_fee_fields": n_with_fees,
            "fee_totals_usd": {k: round(v, 6) for k, v in sorted(totals.items())},
        }
    if fills_payload is not None:
        records = _records(fills_payload, "fills")
        totals = {}
        maker = taker = 0.0
        maker_n = taker_n = 0
        for rec in records:
            for path, value in fee_fields(rec):
                name = path.split(".")[-1].strip("[]0123456789")
                totals[name] = totals.get(name, 0.0) + value
            fee_total = sum(v for _, v in fee_fields(rec))
            if rec.get("is_taker") is True:
                taker += fee_total; taker_n += 1
            elif rec.get("is_taker") is False:
                maker += fee_total; maker_n += 1
        sources["fills"] = {
            "n_records": len(records),
            "fee_totals_usd": {k: round(v, 6) for k, v in sorted(totals.items())},
            "explicit_maker_fee_total_usd": round(maker, 6) if maker_n else None,
            "explicit_maker_fill_count": maker_n,
            "explicit_taker_fee_total_usd": round(taker, 6) if taker_n else None,
            "explicit_taker_fill_count": taker_n,
        }
    return {"sources": sources}


def probe_fees(client) -> dict:
    """Read-only fee measurement. ``client`` needs get_balance/get_orders/request."""
    out: dict = {"generated_at": datetime.now(timezone.utc).isoformat(),
                 "demo_only": True, "auth": "unknown", "errors": []}
    try:
        client.get_balance()
        out["auth"] = "ok"
    except Exception as exc:
        out["auth"] = f"failed: {type(exc).__name__}"
        out["errors"].append(f"balance: {type(exc).__name__}: {exc}")
        return out
    orders_by_status: dict[str, dict] = {}
    for status in ("settled", "executed", "resting"):
        try:
            orders_by_status[status] = client.get_orders(status=status)
        except Exception as exc:
            out["errors"].append(f"orders[{status}]: {type(exc).__name__}: {exc}")
    fills_payload = None
    try:
        fills_payload = client.request("GET", "/portfolio/fills?limit=200")
    except Exception as exc:
        out["errors"].append(f"fills: {type(exc).__name__}: {exc}")
    out.update(summarize_fees(orders_by_status, fills_payload))
    return out


# ---------------------------------------------------------------------------
# orderbook depth snapshots
# ---------------------------------------------------------------------------
def _levels(book: dict, side: str) -> list[tuple[float, float]]:
    levels = []
    for lvl in book.get(side) or []:
        try:
            price, size = float(lvl[0]), float(lvl[1])
        except (TypeError, ValueError, IndexError):
            continue
        levels.append((price, size))
    return levels


def parse_orderbook(ticker: str, payload: dict, ts: float) -> dict:
    """Best-bid/ask depth summary from a Kalshi orderbook payload (defensive)."""
    book = (payload or {}).get("orderbook") or {}
    yes_bids = _levels(book, "yes") if isinstance(book, dict) else []
    no_bids = _levels(book, "no") if isinstance(book, dict) else []
    row: dict = {"ticker": ticker, "ts": ts, "source": "kalshi40_demo_probe",
                 "parse_note": "levels as returned; prices coerced to float"}
    if yes_bids:
        price, size = max(yes_bids)
        row.update({"best_yes_bid": price, "best_yes_bid_size": size,
                    "n_yes_bid_levels": len(yes_bids),
                    "yes_bid_total_size": round(sum(s for _, s in yes_bids), 4)})
    if no_bids:
        price, size = max(no_bids)
        row.update({"best_yes_ask_implied": round(1.0 - price, 6),
                    "best_no_bid_size": size,
                    "n_no_bid_levels": len(no_bids),
                    "no_bid_total_size": round(sum(s for _, s in no_bids), 4)})
    return row


def probe_orderbooks(client, tickers: list[str]) -> list[dict]:
    ts = datetime.now(timezone.utc).timestamp()
    rows = []
    for ticker in tickers:
        try:
            payload = client.request("GET", f"/markets/{ticker}/orderbook",
                                     signed=False)
        except Exception:
            continue
        rows.append(parse_orderbook(ticker, payload, ts))
    return rows


# ---------------------------------------------------------------------------
# entry point (Actions only; inert without credentials/network)
# ---------------------------------------------------------------------------
def default_client():
    from savehumanity.kalshi_client import KalshiClient, normalize_pem

    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = normalize_pem(os.environ.get("KALSHI_PRIVATE_KEY", ""))
    return KalshiClient(key_id=key_id or None, private_key_pem=pem or None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["auth", "fees", "orderbooks"])
    parser.add_argument("--tickers", default="", help="comma-separated (orderbooks)")
    parser.add_argument("--out", default="", help="write sanitized JSON summary here")
    args = parser.parse_args(argv)

    if args.mode in ("fees", "auth") and not os.environ.get("KALSHI_KEY_ID"):
        out = {"status": "skipped",
               "detail": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not configured",
               "demo_only": True}
        print(json.dumps(out, indent=2))
        return 0

    client = default_client()
    if args.mode == "auth":
        try:
            client.get_balance()
            out = {"status": "ok", "demo_only": True}
            code = 0
        except Exception as exc:
            out = {"status": f"failed: {type(exc).__name__}", "demo_only": True}
            code = 1
        print(json.dumps(out, indent=2))
        return code
    if args.mode == "fees":
        out = probe_fees(client)
        print(json.dumps(out, indent=2, sort_keys=True))
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n",
                                      encoding="utf-8")
        return 0 if out.get("auth") == "ok" else 1
    tickers = [t.strip() for t in args.tickers.split(",") if t.strip()]
    rows = probe_orderbooks(client, tickers)
    for row in rows:
        print(json.dumps(row, sort_keys=True))
    if args.out and rows:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":  # pragma: no cover - Actions entry point
    raise SystemExit(main())
