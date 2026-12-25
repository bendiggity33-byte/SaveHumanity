"""Price-as-function-of-time recording + sharp-move (>= $0.10) detection
with news-link lookup. Every tick stores seconds_to_close so time-to-expiry
effects (theta-like decay toward resolution) can be measured directly."""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone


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
    mid = None
    if yes_bid is not None and yes_ask is not None:
        mid = (float(yes_bid) + float(yes_ask)) / 200.0 if max(yes_bid, yes_ask) > 1 else (yes_bid + yes_ask) / 2
        # Kalshi API cents -> dollars handled by caller; here accept dollars.
        mid = (float(yes_bid) + float(yes_ask)) / 2.0
    last = float(last_price) if last_price is not None else mid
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
    """Compare latest tick per ticker vs the tick closest to lookback_s ago;
    flag moves >= threshold and attach news links (or PENDING status)."""
    tickers = [r[0] for r in conn.execute("SELECT DISTINCT ticker FROM price_ticks").fetchall()]
    moves = []
    for t in tickers:
        rows = conn.execute(
            "SELECT ts, yes_mid, last_price FROM price_ticks WHERE ticker=? ORDER BY ts DESC LIMIT 40",
            (t,)).fetchall()
        if len(rows) < 2:
            continue
        latest = rows[0]["yes_mid"] if rows[0]["yes_mid"] is not None else rows[0]["last_price"]
        if latest is None:
            continue
        ref = None
        for r in rows[1:]:
            ref = r["yes_mid"] if r["yes_mid"] is not None else r["last_price"]
            if rows[0]["ts"] - r["ts"] >= lookback_s or r is rows[-1]:
                break
        if ref is None:
            continue
        delta = float(latest) - float(ref)
        if abs(delta) >= threshold_usd:
            already = conn.execute(
                "SELECT 1 FROM price_moves WHERE ticker=? AND ABS(to_price-?)<1e-9 AND ts>=?",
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
                "INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes) "
                "VALUES(?,?,?,?,?,?,?,?)",
                (t, rows[0]["ts"], float(ref), float(latest), delta,
                 ";".join(urls), status,
                 f"move >= ${threshold_usd} detected; news lookup status={status}"))
            conn.commit()
            moves.append({"id": cur.lastrowid, "ticker": t, "from_price": float(ref),
                          "to_price": float(latest), "move_usd": delta, "news_status": status})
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
    prices = [p for p in prices if p is not None]
    if not prices:
        return {"ticker": ticker, "ticks": 0}
    return {"ticker": ticker, "ticks": len(rows), "first_usd": prices[0],
            "last_usd": prices[-1], "min_usd": min(prices), "max_usd": max(prices),
            "range_u": round(max(prices) - min(prices), 4)}
