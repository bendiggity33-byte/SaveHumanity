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
                close_time=None, source="kalshi_demo", ts: float | None = None,
                dedupe: bool = True) -> dict:
    """Record one tick; skip consecutive duplicates by default.

    Session sh20e0bddf: 98.4% of consecutive stored ticks were identical
    (613k of 641k rows) and price_ticks+index had grown to ~96MB of the
    ~100MB DB — pushing data/savehumanity.db over GitHub's 100MiB file
    limit so every canonical artifact commit failed. A tick whose
    (bid, ask, last) equals the previous tick carries no price information;
    time-price analysis works on change points. ``dedupe=False`` forces insert.
    """
    ts = time.time() if ts is None else ts
    if dedupe:
        prev = conn.execute(
            "SELECT yes_bid, yes_ask, last_price FROM price_ticks WHERE ticker=? ORDER BY ts DESC, id DESC LIMIT 1",
            (ticker,)).fetchone()
        if prev is not None:
            def _eq(a, b):
                return (a is None and b is None) or (a is not None and b is not None and float(a) == float(b))
            if _eq(prev["yes_bid"], yes_bid) and _eq(prev["yes_ask"], yes_ask) and _eq(prev["last_price"], last_price):
                return {"ticker": ticker, "ts": ts, "seconds_to_close": None,
                        "yes_mid": prev["yes_mid"] if "yes_mid" in prev.keys() else None,
                        "last_price": last_price, "deduped": True}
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


def compact_duplicate_ticks(conn) -> int:
    """Delete consecutive-duplicate ticks (keep first of each identical run
    per ticker, predecessor by id). One-time / periodic maintenance; returns
    rows deleted. Logical price history (change points) is preserved."""
    cur = conn.execute(
        "DELETE FROM price_ticks WHERE id IN ("
        "  SELECT t.id FROM price_ticks t"
        "  JOIN price_ticks p ON p.id = (SELECT MAX(id) FROM price_ticks x"
        "                                WHERE x.ticker = t.ticker AND x.id < t.id)"
        "  WHERE t.yes_bid IS p.yes_bid AND t.yes_ask IS p.yes_ask"
        "    AND t.last_price IS p.last_price)")
    conn.commit()
    return cur.rowcount or 0


def prune_old_ticks(conn, *, max_age_hours: float = 720.0, keep_per_ticker: int = 500,
                    now: float | None = None) -> int:
    """Retention: delete ticks older than ``max_age_hours`` beyond the newest
    ``keep_per_ticker`` ticks of each ticker. Young ticks are never pruned.
    Returns rows deleted. (30d/500 defaults: move detection needs ~1h, reports
    use latest ticks; long-window research uses the archived change series.)"""
    now = time.time() if now is None else now
    cutoff = now - max_age_hours * 3600.0
    cur = conn.execute(
        "DELETE FROM price_ticks WHERE ts < ? AND id NOT IN ("
        "  SELECT id FROM (SELECT id, ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY ts DESC, id DESC) AS rn"
        "                  FROM price_ticks) WHERE rn <= ?)",
        (cutoff, int(keep_per_ticker)))
    conn.commit()
    return cur.rowcount or 0


def maybe_compact_db(conn, db_path, *, threshold_bytes: int = 85 * 1024 * 1024) -> dict:
    """If the DB file exceeds ``threshold_bytes``, compact duplicate ticks,
    prune old ticks, and VACUUM in place. Returns a summary dict; no-op
    (``{"ran": False}``) below threshold. Keeps data/savehumanity.db under
    GitHub's 100MiB committed-file limit so cycle artifact pushes succeed."""
    try:
        from pathlib import Path as _P
        size = _P(db_path).stat().st_size
    except Exception:
        return {"ran": False}
    if size <= threshold_bytes:
        return {"ran": False, "bytes_before": size}
    deleted_dups = compact_duplicate_ticks(conn)
    deleted_old = prune_old_ticks(conn)
    conn.execute("VACUUM")
    conn.commit()
    new_size = _P(db_path).stat().st_size
    return {"ran": True, "bytes_before": size, "bytes_after": new_size,
            "duplicate_ticks_removed": deleted_dups, "old_ticks_pruned": deleted_old}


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
