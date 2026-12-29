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

import json
import time

from .config import Config, KALSHI_DEMO_BASE_URLS, categorize_series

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


def _strike_to_line(m: dict) -> float | None:
    """Markets.line from the API strike fields (session arena/6599e5d6,
    S19). Monthly rain/snow thresholds live in floor_strike (rain titles
    carry no number at all — verified live 2026-12-29 KXRAINPHILM).
    Ticker-suffix fallback ('-26DEC-9') only when no strike field exists;
    multi-part suffixes and non-numeric suffixes -> None, never guessed."""
    import re as _re
    for key in ("floor_strike", "cap_strike"):
        v = m.get(key)
        if v not in (None, ""):
            try:
                return float(v)
            except (TypeError, ValueError):
                pass
    ticker = str(m.get("ticker") or "")
    if "-" in ticker:
        suffix = ticker.rsplit("-", 1)[-1].strip()
        if _re.fullmatch(r"-?\d+(?:\.\d+)?", suffix):
            try:
                return float(suffix)
            except ValueError:
                return None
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
    # Live-book mid ONLY (session sh_4b843912): averaging a dead book
    # (0/0 -> $0.00, 0/100 -> $0.50) poisoned 91.7% of stored markets rows
    # and downstream exit/pricing decisions. Mirrors price_tracker tick rule.
    from .price_tracker import live_book_mid
    yes_mid = live_book_mid(yes_bid, yes_ask)
    # Official Get Markets payloads carry no `category` field (verified
    # 2026-12-25 against docs.kalshi.com/api-reference/market/get-markets);
    # if a future revision adds one, prefer it verbatim over our mapping.
    api_category = m.get("category")
    return {
        "ticker": ticker,
        "event_ticker": m.get("event_ticker"),
        "series_ticker": series,
        "title": m.get("title") or m.get("subtitle") or m.get("yes_sub_title"),
        "category": str(api_category) if api_category else categorize_series(series or ticker, cfg),
        "league": league_for(series, ticker),
        "yes_bid": yes_bid,
        "yes_ask": yes_ask,
        "yes_mid": yes_mid,
        "last_price": price_usd(m, "last_price"),
        "open_interest": _num(m.get("open_interest_fp", m.get("open_interest"))),
        "volume": _num(m.get("volume_fp", m.get("volume"))),
        "close_time": m.get("close_time"),
        "status": m.get("status"),
        "line": _strike_to_line(m),
        # Tick grid (#111): raw price_ranges JSON so order entry can snap
        # to the market's own bands instead of assuming 1-cent ticks.
        "price_ranges": json.dumps(m.get("price_ranges")) if m.get("price_ranges") is not None else None,
        "source": "kalshi_demo",
        "retrieved_at": retrieved_at or time.time(),
    }


def _num(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def fetch_open_markets(client, *, max_pages: int = 20, page_size: int = 200, exclude_mve: bool = True,
                       series_ticker: str | None = None, status: str = "open"):
    """Return (rows, pages_fetched, truncated). Dedupes by ticker. Demo-only client.
    exclude_mve drops multivariate combo markets (mostly unpriced) so single-event markets are sampled.
    series_ticker restricts the listing to one series (per-series fetch).
    status is any Kalshi Get Markets status filter (open|closed|settled|...;
    verified against the official reference 2026-12-25)."""
    seen, out, cursor, pages = set(), [], None, 0
    while pages < max_pages:
        kw = {"mve_filter": "exclude"} if exclude_mve else {}
        if series_ticker:
            kw["series_ticker"] = series_ticker
        resp = client.get_markets(status=status, limit=page_size, cursor=cursor, **kw)
        pages += 1
        for m in resp.get("markets", []) or []:
            if m.get("ticker") and m["ticker"] not in seen:
                seen.add(m["ticker"])
                out.append(m)
        cursor = resp.get("cursor") or None
        if not cursor:
            return out, pages, False
    return out, pages, True  # truncated: more pages exist


# Full-game sports series fetched explicitly per-series (sh3b07645c). The
# global newest-first listing is crowded out by high-count combo series
# (2026-12-25 demo DB: KXMVECROSSCATEGORY 1104 + KXMVEONEMISS 836 rows vs
# only 4 KXNBAGAME rows in the 20-page global cap). KXNBAGAME/KXNFLGAME/
# KXNCAAMBGAME/KXNCAAWBGAME are present in the stored demo universe;
# KXNCAAFGAME appears in stored price-series artefacts. VERIFY each against
# the official Kalshi series list before relying on it for a new league —
# a wrong name returns zero rows, never wrong rows.
SPORTS_FULLGAME_SERIES = ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
                          "KXNCAAMBGAME", "KXNCAAWBGAME")


def ingest_kalshi_markets(conn, client, cfg: Config, summary: dict, max_pages: int = 20,
                          sports_series=SPORTS_FULLGAME_SERIES, series_max_pages: int = 10) -> int:
    """Fetch open DEMO markets and upsert them into `markets`. Returns row count.

    Two passes, deduped by ticker: (1) the global paged listing (price-time
    universe across all categories), then (2) one paged fetch per sports
    full-game series so the game universe cannot be crowded out by combo
    series ahead of it in the global listing. Per-series failures are
    logged and never abort the run."""
    from .db import log_limitation
    base_url = getattr(client, "base_url", None)
    if base_url is not None:
        try:
            from .kalshi_client import _assert_demo_base_url
            base_url = _assert_demo_base_url(base_url)
        except Exception as e:
            summary.setdefault("errors", []).append(f"refused non-demo market client: {e}")
            log_limitation(conn, "kalshi", f"non-demo market client refused: {e}",
                           "no market fetch or ingestion performed", "use an exact Kalshi demo base URL", status="open")
            return 0
    else:
        # Offline fake clients in tests do not implement a transport.  Real
        # pipeline clients always carry an exact validated demo base URL.
        base_url = KALSHI_DEMO_BASE_URLS[0]
    ts = time.time()
    try:
        raw, pages, truncated = fetch_open_markets(client, max_pages=max_pages)
    except Exception as e:  # network/auth/schema: log, never crash the run
        summary.setdefault("errors", []).append(f"Kalshi market fetch failed: {e}")
        log_limitation(conn, "kalshi", f"market fetch failed: {e}",
                       "no fresh Kalshi prices this run", "retry next run; check demo host", status="open")
        return 0
    merged: dict[str, dict] = {m["ticker"]: m for m in raw if m.get("ticker")}
    summary["kalshi_sports_series_fetched"] = {}
    for series in sports_series or ():
        try:
            srows, spages, strunc = fetch_open_markets(
                client, max_pages=series_max_pages, series_ticker=series)
        except Exception as e:  # one bad series must not lose the rest
            summary.setdefault("errors", []).append(f"Kalshi series fetch failed ({series}): {e}")
            log_limitation(conn, "kalshi", f"series fetch failed ({series}): {e}",
                           "that sports universe is stale this cycle",
                           "verify series_ticker against official series list", status="open")
            continue
        for m in srows:
            if m.get("ticker"):
                merged[m["ticker"]] = m
        summary["kalshi_sports_series_fetched"][series] = len(srows)
        if strunc:
            log_limitation(conn, "kalshi", f"series {series} truncated at {series_max_pages} pages",
                           "that sports universe is incomplete this run",
                           "raise series_max_pages or narrow by event_ticker", status="open")
    raw = list(merged.values())
    # Record the exact combined raw batch after global and per-series fetches.
    # This preserves the branch's payload-hash provenance while retaining the
    # new per-series universe recovery and per-series failure isolation.
    from .sports_data import record_ingestion
    raw_payload = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
    # GET /markets is served by the READ host since 2026-12-28; record the
    # URL actually fetched when the client exposes its routing bases.
    fetch_base = getattr(client, "read_base_url", None) or base_url
    try:
        from .kalshi_client import _assert_demo_base_url as _assert_fetch_base
        fetch_base = _assert_fetch_base(fetch_base)
    except Exception:
        fetch_base = base_url
    ingestion = record_ingestion(
        conn, "kalshi_demo", f"{fetch_base.rstrip('/')}/markets", raw_payload,
        "kalshi_demo_markets", len(raw), f"pages={pages};truncated={truncated}",
        retrieved_at=ts)
    summary["kalshi_market_payload_sha256"] = ingestion["sha256"]
    n = 0
    for m in raw:
        r = row_from_market(m, cfg, ts)
        if r is None:
            continue
        existing = conn.execute(
            "SELECT m.game_id,m.market_kind,m.side_team,m.line,m.source,m.league,"
            "g.source AS game_source FROM markets m "
            "LEFT JOIN games g ON g.game_id=m.game_id WHERE m.ticker=?",
            (r["ticker"],)).fetchone()
        # Never carry synthetic or orphaned linkage into a live row. Use an
        # UPSERT rather than INSERT OR REPLACE so verified linkage can survive
        # a refresh without being deleted and recreated implicitly.
        preserve = bool(existing and existing["source"] == "kalshi_demo"
                        and existing["game_id"] is not None
                        and existing["game_source"] not in (None, "SEED_SYNTHETIC"))
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
            "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,market_kind,"
            "side_team,line,source,retrieved_at,price_ranges) "
            "VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(ticker) DO UPDATE SET "
            "event_ticker=excluded.event_ticker, series_ticker=excluded.series_ticker, "
            "title=excluded.title, category=excluded.category, "
            "league=COALESCE(excluded.league, markets.league), "
            "yes_bid=excluded.yes_bid, yes_ask=excluded.yes_ask, yes_mid=excluded.yes_mid, "
            "last_price=excluded.last_price, open_interest=excluded.open_interest, "
            "volume=excluded.volume, close_time=excluded.close_time, "
            "game_id=excluded.game_id, market_kind=excluded.market_kind, "
            "side_team=excluded.side_team, line=COALESCE(excluded.line, markets.line), "
            "source=excluded.source, retrieved_at=excluded.retrieved_at, "
            "price_ranges=COALESCE(excluded.price_ranges, markets.price_ranges)",
            (r["ticker"], r["event_ticker"], r["series_ticker"], r["title"], r["category"],
             existing["league"] if preserve and existing["league"] else r["league"],
             r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"], r["open_interest"], r["volume"],
             r["close_time"], existing["game_id"] if preserve else None,
             existing["market_kind"] if preserve else None,
             existing["side_team"] if preserve else None,
             (existing["line"] if preserve and existing["line"] is not None
              else r.get("line")), r["source"], r["retrieved_at"],
             r.get("price_ranges")))
        n += 1
    conn.commit()
    summary["kalshi_markets_fetched"] = n
    summary["kalshi_market_pages"] = pages
    if truncated:
        log_limitation(conn, "kalshi", f"market listing truncated at {max_pages} pages",
                       "universe incomplete this run", "raise max_pages or filter by series", status="open")
    return n


PRIORITY_SETTLEMENT_SERIES = (
    # Full-game sports series whose settlements actually settle our
    # signals/trades. The global settled listing pages newest-first and is
    # crowded out by 15-minute FX contracts (session arena/6599e5d6 audit:
    # 600 stored resolutions, 0 matching any traded NBA ticker), so
    # per-series sweeps are required for realized ROI to ever exist.
    "KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME", "KXNCAAWBGAME",
)


def ingest_resolutions(conn, client, cfg: Config, summary: dict, max_pages: int = 3,
                       series_tickers=None, series_max_pages: int = 2) -> int:
    """Track events until resolution: sweep DEMO markets with
    ``status=settled`` and store one row per ticker in
    ``market_resolutions`` (result yes/no as returned by Kalshi, plus
    settlement_ts/close_time from the same payload — all verified fields
    in the official Get Markets schema). A later provisional->final
    update overwrites; rows without a result are skipped, never guessed.
    Best-effort: failures are logged and return 0. Returns rows stored."""
    from .db import log_limitation
    ts = time.time()
    try:
        raw, _pages, _trunc = fetch_open_markets(client, max_pages=max_pages, status="settled")
    except Exception as e:
        summary.setdefault("errors", []).append(f"Kalshi resolution sweep failed: {e}")
        log_limitation(conn, "kalshi", f"resolution sweep failed: {e}",
                       "event resolutions stale this run; live ticks continue",
                       "retry next run; check demo host", status="open")
        return 0
    # Per-series settled sweeps: one bad series never aborts the others.
    merged = {m.get("ticker"): m for m in raw if m.get("ticker")}
    summary["resolution_series_fetched"] = {}
    for series in (series_tickers or ()):
        try:
            srows, _sp, _st = fetch_open_markets(
                client, max_pages=series_max_pages, status="settled", series_ticker=series)
        except Exception as e:
            summary.setdefault("errors", []).append(
                f"Kalshi resolution sweep failed ({series}): {e}")
            log_limitation(conn, "kalshi", f"resolution sweep failed ({series}): {e}",
                           "that series' settlements stale this run",
                           "verify series_ticker against official series list", status="open")
            continue
        for m in srows:
            if m.get("ticker"):
                merged[m["ticker"]] = m
        summary["resolution_series_fetched"][series] = len(srows)
    raw = list(merged.values())
    n = 0
    for m in raw:
        ticker = m.get("ticker")
        result = str(m.get("result") or "").strip().lower()
        if not ticker or result not in ("yes", "no"):
            continue
        r = row_from_market(m, cfg, ts)
        conn.execute(
            "INSERT INTO market_resolutions(ticker,series_ticker,category,title,result,"
            "close_time,settlement_ts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(ticker) DO UPDATE SET series_ticker=excluded.series_ticker, "
            "category=excluded.category, title=excluded.title, result=excluded.result, "
            "close_time=excluded.close_time, settlement_ts=excluded.settlement_ts, "
            "source=excluded.source, retrieved_at=excluded.retrieved_at",
            (ticker, r["series_ticker"] if r else m.get("series_ticker"),
             r["category"] if r else "Other",
             r["title"] if r else m.get("title"),
             result, m.get("close_time"), m.get("settlement_ts"),
             "kalshi_demo", ts))
        n += 1
    conn.commit()
    summary["resolutions_recorded"] = n
    return n
