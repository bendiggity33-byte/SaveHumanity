"""Live archive collector — the S-40-02 growth engine (Actions-only).

Why this exists
---------------
Session 3's diagnosis: the settlement sample is capped at 35 independent
events mostly because **99 of 390 labelled markets have zero quotes** in the
committed archive. No offline builder variant fixes missing quotes. The only
fix is collecting quotes/trades *before* markets resolve and resolutions
*after*, continuously, from a runner with egress — GitHub Actions
(`.github/workflows/kalshi40-live-collect.yml`).

What it writes (existing loader formats, so no universe change is needed
for quotes/resolutions to flow into `kalshi40`):

* open-market quotes -> ``data/price_time__sh9531e0ea.jsonl`` (poll format:
  ticker/ts/yes_bid_usd/yes_ask_usd/title — see `archive.load_poll_jsonl`);
* settled markets -> ``data/sh8b3f2a9c_74c494d2_resolutions.jsonl``
  (ticker/resolved_yes_no/detected_at/status/title — see
  `labels.load_labels`), skipping tickers already logged;
* recent public trades -> ``data/kalshi40_prints.jsonl`` (ticker/ts/price/
  size). No loader source consumes this file yet: prints cannot join the
  frozen u2 universe retroactively, so they are banked for a future u3
  whose pre-registration can admit them honestly. Duplicates across runs
  are possible; a future loader must dedup on (ticker, ts, price, size).

Safety: **public, unsigned GETs only** (`signed=False` everywhere). No
credentials are read, no order can be placed from this module — it does not
even import the signing path. In this sandbox every call fails on TLS,
which is expected: collection is an Actions job. All parsing is defensive
(API field shapes vary: dollar strings, legacy cents, missing fields) and
unit-tested offline against fake clients.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .archive import POLL_JSONL, iso_to_epoch
from .labels import RESOLUTION_LOG

PRINTS_PATH = Path(__file__).resolve().parents[1] / "data" / "kalshi40_prints.jsonl"


def _f(value) -> float | None:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _price_dollars(market: dict, dollar_key: str, cent_key: str) -> float | None:
    """Kalshi returns ``*_dollars`` strings; legacy payloads use cents."""
    v = _f(market.get(dollar_key))
    if v is not None:
        return v
    cents = _f(market.get(cent_key))
    return cents / 100.0 if cents is not None else None


def parse_poll_row(market: dict, ts: float) -> dict | None:
    """One open market -> one poll-format quote row (loader-compatible)."""
    ticker = market.get("ticker")
    if not ticker:
        return None
    bid = _price_dollars(market, "yes_bid_dollars", "yes_bid")
    ask = _price_dollars(market, "yes_ask_dollars", "yes_ask")
    if bid is None and ask is None:
        return None
    return {
        "ts": ts,
        "iso": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat(),
        "ticker": ticker,
        "series_ticker": market.get("series_ticker"),
        "yes_bid_usd": bid if bid is not None else 0.0,
        "yes_ask_usd": ask if ask is not None else 1.0,
        "title": market.get("title") or market.get("subtitle") or "",
        "source": "kalshi40_live_collect",
    }


def parse_resolution_row(market: dict, detected_at: str) -> dict | None:
    """One settled market -> one resolution-log row, or None if not final."""
    ticker = market.get("ticker")
    result = str(market.get("result") or "").strip().lower()
    if not ticker or result not in ("yes", "no"):
        return None
    return {
        "ticker": ticker,
        "resolved_yes_no": result,
        "result": result,
        "detected_at": detected_at,
        "status": market.get("status") or "finalized",
        "title": market.get("title") or market.get("subtitle") or "",
        "source": "kalshi40_live_collect",
    }


def parse_trade_row(trade: dict) -> dict | None:
    """One public trade -> one prints row (banked for a future universe)."""
    ticker = trade.get("ticker")
    ts = iso_to_epoch(trade.get("created_time") or trade.get("created_ts"))
    if not ticker or ts is None:
        return None
    price = _price_dollars(trade, "yes_price_dollars", "yes_price")
    size = _f(trade.get("count"))
    if price is None or size is None:
        return None
    return {"ticker": ticker, "ts": ts, "price_usd": price, "size": size,
            "source": "kalshi40_live_collect"}


def _existing_resolution_tickers(path: Path) -> set[str]:
    tickers: set[str] = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("ticker"):
                tickers.add(d["ticker"])
    return tickers


def _append_rows(path: Path, rows: list[dict]) -> int:
    if not rows:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return len(rows)


def _paginate_markets(client, status: str, *, pages: int, limit: int) -> list[dict]:
    markets: list[dict] = []
    cursor = None
    for _ in range(max(1, pages)):
        resp = client.get_markets(status=status, limit=limit, cursor=cursor)
        batch = resp.get("markets") or []
        markets.extend(batch)
        cursor = resp.get("cursor") or None
        if not batch or not cursor:
            break
    return markets


def collect(client, *, poll_path: Path = POLL_JSONL,
            resolution_path: Path = RESOLUTION_LOG,
            prints_path: Path = PRINTS_PATH,
            pages: int = 2, limit: int = 100, now_ts: float | None = None) -> dict:
    """One collection cycle. Per-section failures are recorded, not raised.

    ``client`` is any object with ``get_markets(status, limit, cursor)`` and
    ``request(method, path, signed=...)`` — the legacy demo client in
    production, a fake in tests. Only unsigned GETs are issued.
    """
    ts = now_ts if now_ts is not None else datetime.now(timezone.utc).timestamp()
    detected_at = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
    summary: dict = {"poll_rows": 0, "resolution_rows": 0, "print_rows": 0,
                     "errors": []}

    try:
        markets = _paginate_markets(client, "open", pages=pages, limit=limit)
        rows = [r for r in (parse_poll_row(m, ts) for m in markets) if r]
        summary["poll_rows"] = _append_rows(Path(poll_path), rows)
        summary["open_markets_seen"] = len(markets)
    except Exception as exc:  # network down in sandbox / API change: record it
        summary["errors"].append(f"open markets: {type(exc).__name__}: {exc}")

    try:
        markets = _paginate_markets(client, "settled", pages=pages, limit=limit)
        known = _existing_resolution_tickers(Path(resolution_path))
        rows = []
        for m in markets:
            row = parse_resolution_row(m, detected_at)
            if row and row["ticker"] not in known:
                rows.append(row)
                known.add(row["ticker"])
        summary["resolution_rows"] = _append_rows(Path(resolution_path), rows)
        summary["settled_markets_seen"] = len(markets)
    except Exception as exc:
        summary["errors"].append(f"settled markets: {type(exc).__name__}: {exc}")

    try:
        resp = client.request("GET", f"/markets/trades?limit={limit}", signed=False)
        rows = [r for r in (parse_trade_row(t) for t in resp.get("trades") or []) if r]
        summary["print_rows"] = _append_rows(Path(prints_path), rows)
        summary["trades_seen"] = len(resp.get("trades") or [])
    except Exception as exc:
        summary["errors"].append(f"trades: {type(exc).__name__}: {exc}")

    summary["rows_written"] = (summary["poll_rows"] + summary["resolution_rows"]
                               + summary["print_rows"])
    return summary


def default_client():
    """Legacy demo client, constructed unsigned (signer never loaded)."""
    from savehumanity.kalshi_client import KalshiClient

    return KalshiClient()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=2)
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args(argv)
    summary = collect(default_client(), pages=args.pages, limit=args.limit)
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["rows_written"] == 0 and summary["errors"]:
        print("collect: every section failed (network/credentials?) — see errors",
              flush=True)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover - Actions entry point
    raise SystemExit(main())
