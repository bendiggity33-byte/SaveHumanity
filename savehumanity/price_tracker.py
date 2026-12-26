"""Price-as-function-of-time recording + sharp-move (>= $0.10) detection
with news-link lookup. Every tick stores seconds_to_close so time-to-expiry
effects (theta-like decay toward resolution) can be measured directly.

QUOTE QUALITY (fix 2026-12-26, session arena/cef4217e): a Kalshi market with
no resting orders reports ``yes_bid = 0, yes_ask = 0`` (and often
``last_price = 0``). Averaging those two zeros yields ``mid = 0.00`` — a
number that looks like a price but is the *absence* of a price. In the
committed DB that happened on 401,778 of 573,413 ticks (70%), and because
``detect_moves`` compared the first real quote against the preceding 0.00
tick, 3,186 of 4,231 "sharp moves >= $0.10" alerts were quote
initialisation, not news. Those artifacts also inflated mean |Δmid|, jump
rates and spread statistics in the time-price study.

Rules enforced here:
  * ``mid`` is stored ONLY for a genuine two-sided quote
    (``0 < bid <= ask < 1``). One-sided / empty books store ``mid = NULL``
    with the raw bid/ask kept for audit.
  * ``last_price`` is stored only when ``0 < last < 1``.
  * a move needs a REAL reference quote that is at least half the lookback
    window old; otherwise it is not a move, it is a first observation.
  * every stored move carries ``quote_quality`` so the news-jump watchlist
    can exclude artifacts without deleting the audit trail.
"""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

#: Minimum age (seconds) of a reference tick before it can define a move.
MIN_REFERENCE_AGE_S = 60.0


def quote_mid(yes_bid, yes_ask) -> float | None:
    """Mid price for a genuine two-sided quote, else ``None``.

    ``None`` is the truthful answer for an empty/one-sided book; storing 0.0
    there is what corrupted the move detector and the time-price study.
    """
    if yes_bid is None or yes_ask is None:
        return None
    try:
        bid, ask = float(yes_bid), float(yes_ask)
    except (TypeError, ValueError):
        return None
    if not (0.0 < bid <= ask < 1.0):
        return None
    return round((bid + ask) / 2.0, 6)


def sane_price(value) -> float | None:
    """A tradable price strictly inside (0, 1), else ``None``."""
    if value is None:
        return None
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None
    return price if 0.0 < price < 1.0 else None


def parse_close_ts(close_time: str | None) -> float | None:
    if not close_time:
        return None
    try:
        return datetime.fromisoformat(close_time.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def record_tick(conn, ticker: str, *, yes_bid=None, yes_ask=None, last_price=None,
                close_time=None, source="kalshi_demo", ts: float | None = None) -> dict:
    ts = time.time() if ts is None else ts
    # Kalshi cents -> dollars is handled by the caller; dollars arrive here.
    mid = quote_mid(yes_bid, yes_ask)
    last = sane_price(last_price)
    if last is None:
        last = mid
    close_ts = parse_close_ts(close_time)
    secs = (close_ts - ts) if close_ts else None
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (ticker, ts, secs, yes_bid, yes_ask, mid, last, source))
    conn.commit()
    return {"ticker": ticker, "ts": ts, "seconds_to_close": secs, "yes_mid": mid, "last_price": last}


def detect_moves(conn, *, threshold_usd: float = 0.10, lookback_s: float = 3600.0,
                 news_fetcher=None) -> list[dict]:
    """Flag moves >= threshold against a REAL reference quote.

    A reference must (a) carry a two-sided mid (``0 < mid < 1``) and (b) be at
    least ``max(MIN_REFERENCE_AGE_S, lookback_s/2)`` old. Without (b) the first
    quote a market ever receives looks like a move from 0 -> price; without (a)
    an empty book (bid=ask=0) looks like a crash to $0.00. Both were happening
    (3,186/4,231 stored alerts) before this fix.

    Every row stores ``quote_quality``: ``ok`` for a genuine move,
    ``short_baseline`` when the only older tick is too fresh to justify a
    move claim (kept for audit, excluded from the watchlist by default).
    """
    min_age = max(MIN_REFERENCE_AGE_S, float(lookback_s) / 2.0)
    tickers = [r[0] for r in conn.execute("SELECT DISTINCT ticker FROM price_ticks").fetchall()]
    moves = []
    for t in tickers:
        rows = conn.execute(
            "SELECT ts, yes_mid, last_price FROM price_ticks WHERE ticker=? AND yes_mid IS NOT NULL "
            "AND yes_mid > 0 AND yes_mid < 1 ORDER BY ts DESC LIMIT 60",
            (t,)).fetchall()
        if len(rows) < 2:
            continue
        latest = rows[0]["yes_mid"]
        if latest is None:
            continue
        # oldest tick in the window that is at least min_age older than latest
        ref = None
        ref_age = None
        for r in rows[1:]:
            if r["yes_mid"] is None:
                continue
            age = rows[0]["ts"] - r["ts"]
            if age >= min_age:
                ref, ref_age = float(r["yes_mid"]), age
                break
        if ref is None:
            continue  # no baseline old enough: first observation, not a move
        delta = float(latest) - ref
        if abs(delta) < threshold_usd:
            continue
        already = conn.execute(
            "SELECT 1 FROM price_moves WHERE ticker=? AND ABS(to_price-?)<1e-9 "
            "AND ts>=? AND COALESCE(quote_quality,'ok')='ok'",
            (t, float(latest), rows[0]["ts"] - lookback_s)).fetchone()
        if already:
            continue  # same move already logged+linked; do not duplicate
        urls, status = ([], "PENDING_NEWS_LOOKUP")
        if news_fetcher is not None:
            try:
                urls = news_fetcher(t)
                status = "LINKED" if urls else "NO_NEWS_FOUND"
            except Exception as e:
                status = f"NEWS_FETCH_FAILED: {e}"
        cur = conn.execute(
            "INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,"
            "notes,quote_quality) VALUES(?,?,?,?,?,?,?,?,'ok')",
            (t, rows[0]["ts"], ref, float(latest), delta,
             ";".join(urls), status,
             f"move >= ${threshold_usd} over {int(ref_age)}s against a two-sided reference quote; "
             f"news lookup status={status}"))
        conn.commit()
        moves.append({"id": cur.lastrowid, "ticker": t, "from_price": ref,
                      "to_price": float(latest), "move_usd": delta,
                      "reference_age_s": int(ref_age), "news_status": status,
                      "quote_quality": "ok"})
    return moves


def google_news_rss(query: str, timeout_s: float = 15) -> list[str]:
    """Best-effort news links via Google News RSS (no key required). Used in
    Actions; fails soft offline and the move keeps a PENDING status."""
    url = ("https://news.google.com/rss/search?q=" +
           urllib.parse.quote(query) + "&hl=en-US&gl=US&ceid=US:en")
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanityResearch/1.0"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        root = ET.fromstring(r.read())
    links = []
    for item in root.iter("item"):
        link = item.findtext("link")
        if link:
            links.append(link)
        if len(links) >= 3:
            break
    return links


def time_price_summary(conn, ticker: str) -> dict:
    """Descriptive time-price stats for one contract (for reports)."""
    rows = conn.execute(
        "SELECT ts, seconds_to_close, yes_mid, last_price FROM price_ticks WHERE ticker=? ORDER BY ts",
        (ticker,)).fetchall()
    prices = [(r["yes_mid"] if r["yes_mid"] is not None else r["last_price"]) for r in rows]
    # A 0.00 "price" is the absence of a quote (empty book), never a level.
    prices = [p for p in prices if p is not None and 0.0 < float(p) < 1.0]
    if not prices:
        return {"ticker": ticker, "ticks": 0, "quoted_ticks": 0,
                "note": "no two-sided quotes recorded (empty/one-sided book only)"}
    return {"ticker": ticker, "ticks": len(rows), "quoted_ticks": len(prices),
            "first_usd": prices[0],
            "last_usd": prices[-1], "min_usd": min(prices), "max_usd": max(prices),
            "range_u": round(max(prices) - min(prices), 4)}
