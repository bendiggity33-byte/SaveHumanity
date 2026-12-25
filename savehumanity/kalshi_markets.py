"""Kalshi DEMO market ingest (public REST, cursor-paged).

Schema verified against the official Kalshi API reference
(https://docs.kalshi.com/api-reference/market/get-markets, fetched 2026-12-25):
  * prices are dollar STRINGS: yes_bid_dollars, yes_ask_dollars, last_price_dollars
  * sizes are fixed-point strings: volume_fp, open_interest_fp
  * paging: pass `cursor` back exactly; stop when the returned cursor is empty
  * status filter values: unopened | open | paused | closed | settled
Legacy integer-cent fields (yes_bid, last_price, ...) are read only as a fallback.
Every row carries source + retrieved_at so downstream analysis can audit it.
"""
from __future__ import annotations

import time

from .config import Config, categorize_series

# Series-prefix -> league. Conservative: anything not listed stays None (unclassified).
# TODO(verify): confirm each prefix against the official Kalshi series list before relying on it.
LEAGUE_PREFIXES = {
    "KXNBA": "NBA",
    "KXNFL": "NFL",
    "KXNCAAF": "NCAA-FB",
    "KXNCAAMB": "NCAA-MB",
    "KXNCAAWB": "NCAA-WB",
}


def _dollars(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if 0.0 <= f <= 1.0 else None


def price_usd(m: dict, field: str):
    """Return a USD (0..1) price for `field` ('yes_bid', 'yes_ask', 'last_price')."""
    d = _dollars(m.get(f"{field}_dollars"))
    if d is not None:
        return d
    legacy = m.get(field)
    if isinstance(legacy, (int, float)) and 0 <= legacy <= 100:
        return legacy / 100.0
    return None


def league_for(series_ticker: str | None, ticker: str) -> str | None:
    s = (series_ticker or ticker or "").upper()
    for prefix in sorted(LEAGUE_PREFIXES, key=len, reverse=True):
        if s.startswith(prefix):
            return LEAGUE_PREFIXES[prefix]
    return None


def row_from_market(m: dict, cfg: Config, retrieved_at: float | None = None) -> dict | None:
    ticker = m.get("ticker")
    if not ticker:
        return None
    series = m.get("series_ticker")
    if not series and m.get("event_ticker"):
        series = m["event_ticker"].split("-")[0]
    yes_bid = price_usd(m, "yes_bid")
    yes_ask = price_usd(m, "yes_ask")
    yes_mid = round((yes_bid + yes_ask) / 2, 4) if yes_bid is not None and yes_ask is not None else None
    return {
        "ticker": ticker,
        "event_ticker": m.get("event_ticker"),
        "series_ticker": series,
        "title": m.get("title") or m.get("subtitle") or m.get("yes_sub_title"),
        "category": categorize_series(series or ticker, cfg),
        "league": league_for(series, ticker),
        "yes_bid": yes_bid,
        "yes_ask": yes_ask,
        "yes_mid": yes_mid,
        "last_price": price_usd(m, "last_price"),
        "open_interest": _num(m.get("open_interest_fp", m.get("open_interest"))),
        "volume": _num(m.get("volume_fp", m.get("volume"))),
        "close_time": m.get("close_time"),
        "status": m.get("status"),
        "source": "kalshi_demo",
        "retrieved_at": retrieved_at or time.time(),
    }


def _num(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def fetch_open_markets(client, *, max_pages: int = 20, page_size: int = 200, exclude_mve: bool = True):
    """Return (rows, pages_fetched, truncated). Dedupes by ticker. Demo-only client.
    exclude_mve drops multivariate combo markets (mostly unpriced) so single-event markets are sampled."""
    seen, out, cursor, pages = set(), [], None, 0
    while pages < max_pages:
        kw = {"mve_filter": "exclude"} if exclude_mve else {}
        resp = client.get_markets(status="open", limit=page_size, cursor=cursor, **kw)
        pages += 1
        for m in resp.get("markets", []) or []:
            if m.get("ticker") and m["ticker"] not in seen:
                seen.add(m["ticker"])
                out.append(m)
        cursor = resp.get("cursor") or None
        if not cursor:
            return out, pages, False
    return out, pages, True  # truncated: more pages exist


def ingest_kalshi_markets(conn, client, cfg: Config, summary: dict, max_pages: int = 20) -> int:
    """Fetch open DEMO markets and upsert them into `markets`. Returns row count."""
    from .db import log_limitation
    ts = time.time()
    try:
        raw, pages, truncated = fetch_open_markets(client, max_pages=max_pages)
    except Exception as e:  # network/auth/schema: log, never crash the run
        summary.setdefault("errors", []).append(f"Kalshi market fetch failed: {e}")
        log_limitation(conn, "kalshi", f"market fetch failed: {e}",
                       "no fresh Kalshi prices this run", "retry next run; check demo host", status="open")
        return 0
    n = 0
    for m in raw:
        r = row_from_market(m, cfg, ts)
        if r is None:
            continue
        # NOTE: INSERT OR REPLACE would delete the row and NULL the linkage
        # columns (game_id/market_kind/side_team/line) set by
        # link_markets_to_games. ON CONFLICT ... DO UPDATE preserves them.
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
            "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,source,retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(ticker) DO UPDATE SET "
            "event_ticker=excluded.event_ticker, series_ticker=excluded.series_ticker, "
            "title=excluded.title, category=excluded.category, "
            "league=COALESCE(excluded.league, markets.league), "
            "yes_bid=excluded.yes_bid, yes_ask=excluded.yes_ask, yes_mid=excluded.yes_mid, "
            "last_price=excluded.last_price, open_interest=excluded.open_interest, "
            "volume=excluded.volume, close_time=excluded.close_time, "
            "source=excluded.source, retrieved_at=excluded.retrieved_at",
            (r["ticker"], r["event_ticker"], r["series_ticker"], r["title"], r["category"], r["league"],
             r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"], r["open_interest"], r["volume"],
             r["close_time"], r["source"], r["retrieved_at"]))
        n += 1
    conn.commit()
    summary["kalshi_markets_fetched"] = n
    summary["kalshi_market_pages"] = pages
    if truncated:
        log_limitation(conn, "kalshi", f"market listing truncated at {max_pages} pages",
                       "universe incomplete this run", "raise max_pages or filter by series", status="open")
    return n
