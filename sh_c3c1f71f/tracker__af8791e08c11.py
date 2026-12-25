"""tracker — 24/7 live event + price x time tracking.

Every sweep records, for each tracked market: epoch seconds, USD price
(cents), bid/ask/last. Jumps >= $0.10 (10c) in either direction are flagged
with candidate news links (Google News queries built from market keywords —
no automated attribution without a search API key; FLAG-NEWS-LINKS).
When an event resolves, the resolution (YES/NO), resolution time, and the
verified source are recorded and the ledger is settled.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from . import audit, uids
from .model_core import MarketSnapshot, iso_utc

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
TRACK_DIR = os.path.join(PKG_DIR, "data", "generated", "tracking")

JUMP_C = 10  # $0.10


def _series_path() -> str:
    os.makedirs(TRACK_DIR, exist_ok=True)
    return os.path.join(TRACK_DIR, uids.unique_name("price-time-series", ".jsonl", kind="tracking"))


def _jumps_path() -> str:
    os.makedirs(TRACK_DIR, exist_ok=True)
    return os.path.join(TRACK_DIR, uids.unique_name("jump-events", ".jsonl", kind="tracking"))


def record_snapshot(client, tickers: Optional[List[str]] = None,
                    now_s: Optional[int] = None) -> Dict[str, Any]:
    """One sweep: snapshot every open tracked market into the series file."""
    now = now_s or int(time.time())
    snap_rows = []
    params: Dict[str, Any] = {"limit": 200}
    if tickers:
        params["tickers"] = ",".join(tickers) if isinstance(tickers, list) else tickers
    try:
        resp = client.get_markets(**params)
    except Exception as e:  # noqa: BLE001
        audit.log_failure("tracker", f"get_markets failed: {e}")
        return {"ok": False, "error": str(e)[:200], "rows": []}
    markets = resp.get("markets", []) if isinstance(resp, dict) else []
    p = _series_path()
    with open(p, "a", encoding="utf-8") as f:
        for m in markets:
            if m.get("status") not in ("open", "closed"):
                continue  # settled handled separately
            bid = int(m.get("yes_bid_c", 0) or 0)
            ask = int(m.get("yes_ask_c", 0) or 0)
            last = int(m.get("yes_last_trade_price_c", 0) or 0)
            mid = (bid + ask) // 2 if ask >= bid > 0 else last
            s = MarketSnapshot(ticker=m.get("ticker", "?"), t_s=now, bid_c=bid,
                               ask_c=ask, last_c=last, yes_price_c=mid)
            row = s.row()
            row["event_type"] = m.get("event_type", "")
            row["title"] = m.get("title", "")
            f.write(json.dumps(row, sort_keys=True) + "\n")
            snap_rows.append(row)
    return {"ok": True, "rows": snap_rows, "n": len(snap_rows), "series_path": p}


def load_series() -> List[Dict[str, Any]]:
    p = _series_path()
    if not os.path.exists(p):
        return []
    with open(p, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def detect_jumps(min_c: int = JUMP_C) -> List[Dict[str, Any]]:
    """Flag >= $0.10 moves between consecutive observations of a market and
    attach candidate news links for manual attribution."""
    series = sorted(load_series(), key=lambda r: (r["ticker"], r["t_s"]))
    jumps = []
    prev_by_ticker: Dict[str, Dict[str, Any]] = {}
    for row in series:
        t = row["ticker"]
        prev = prev_by_ticker.get(t)
        if prev and abs(row["price_c"] - prev["price_c"]) >= min_c:
            jumps.append({
                "ticker": t, "event_type": row.get("event_type", ""),
                "title": row.get("title", ""),
                "t_s": row["t_s"], "t_iso": row.get("t_iso", iso_utc(row["t_s"])),
                "from_c": prev["price_c"], "to_c": row["price_c"],
                "delta_c": row["price_c"] - prev["price_c"],
                "news_links": news_links_for(t, row.get("title", "")),
                "attribution_status": "pending-news-review",
            })
        prev_by_ticker[t] = row
    jp = _jumps_path()
    with open(jp, "w", encoding="utf-8") as f:
        for j in jumps:
            f.write(json.dumps(j, sort_keys=True) + "\n")
    return jumps


def news_links_for(ticker: str, title: str) -> List[Dict[str, str]]:
    """Candidate news sources to review for a sharp move (manual review)."""
    q = ticker.replace("-", " ")
    for token in ("KXD", "KXDEVENT"):
        q = q.replace(token, "")
    q = (title or ticker).strip() or q
    return [
        {"source": "google-news", "url": f"https://news.google.com/search?q={q.replace(' ', '+')}+today"},
        {"source": "google-news-ticker", "url": f"https://news.google.com/search?q=%22{q.replace(' ', '+')}%22"},
        {"source": "reddit-prediction-markets", "url": "https://www.reddit.com/r/PredictionsTop/"},
    ]


def settle_finished(client, ledger=None,
                    official_result_fn=None) -> Dict[str, Any]:
    """Resolve markets that finished: record YES/NO + source; settle ledger."""
    from .portfolio import Portfolio
    settled_rows = []
    try:
        resp = client.get_markets(status="settled", limit=200)
        markets = resp.get("markets", []) if isinstance(resp, dict) else []
    except Exception as e:  # noqa: BLE001
        audit.log_failure("tracker", f"settled fetch failed: {e}")
        return {"ok": False, "error": str(e)[:200], "settled": []}
    already = {s["payload"]["ticker"] for s in (ledger.settlements() if ledger else [])}
    for m in markets:
        t = m.get("ticker")
        if t in already:
            continue
        result = m.get("result") or ("yes" if m.get("yes_last_trade_price_c", 0) == 100 else
                                     "no" if m.get("yes_last_trade_price_c", 0) == 0 else None)
        if result is None:
            continue
        source = "exchange-settlement" if official_result_fn is None else \
            (official_result_fn(m) or "exchange-settlement")
        rec = {"ticker": t, "result": result, "resolved_at_s": m.get("settled_at_s", int(time.time())),
               "source": source, "title": m.get("title", "")}
        settled_rows.append(rec)
        if ledger is not None:
            # realized pnl comes from portfolio reconciliation in pipeline
            ledger.settle(t, result, source)
    return {"ok": True, "settled": settled_rows}


def market_report(tickers: Optional[List[str]] = None,
                  limit: int = 100) -> Dict[str, Any]:
    """Report rows: price USD + time in seconds for each tracked market."""
    series = load_series()
    if tickers:
        series = [r for r in series if r["ticker"] in tickers]
    latest_by_ticker: Dict[str, Dict[str, Any]] = {}
    for r in sorted(series, key=lambda x: x["t_s"]):
        latest_by_ticker[r["ticker"]] = r
    rows = sorted(latest_by_ticker.values(), key=lambda r: r["t_s"])[-limit:]
    return {"generated_at_s": int(time.time()), "rows": rows,
            "n_markets": len(latest_by_ticker)}
