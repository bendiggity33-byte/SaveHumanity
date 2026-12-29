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


def live_book_mid(yes_bid, yes_ask) -> float | None:
    """Mid price ONLY when the book is genuinely two-sided.

    Kalshi reports an empty/absent book as bid 0 / ask 0 or bid 0 / ask 100 (cents).
    Averaging those gives $0.000 or $0.500 — prices that never traded and that made
    the stored price series meaningless (98.7% of ticks in the 2026-12-25 audit).
    A quote is live only when 0 < bid <= ask < 1.
    """
    if yes_bid is None or yes_ask is None:
        return None
    b, a = float(yes_bid), float(yes_ask)
    if b <= 0.0 or a >= 1.0 or b > a:
        return None
    return round((b + a) / 2.0, 4)


def is_live_book(yes_bid, yes_ask) -> bool:
    return live_book_mid(yes_bid, yes_ask) is not None


def usable_yes_price(yes_bid, yes_ask, yes_mid, last_price) -> tuple[float | None, str]:
    """Best defensible YES price from one stored quote row, with its source.

    Session sh_4b843912 (2026-12-28): markets-table ingest still averaged
    dead books (bid 0/ask $1.00 -> stored mid $0.50; bid 0/ask 0 -> $0.00) on
    91.7% of rows (audit: 24,593 + 6,091 of 33,472), and exit evaluation
    consumed that stored mid directly — two resting demo trades were being
    evaluated at a fictitious $0.50 while their last traded prices were
    $0.99 / $0.01. Ticks were fixed 2026-12-25; the markets table and its
    consumers were not. This helper is the single rule every consumer now
    uses (exits, pipeline moneyline/prop pricing, weather event study,
    dashboard sparklines):

    * book present (bid/ask not None): live two-sided book -> recomputed
      mid ("live_book_mid"); dead book -> last traded price when usable
      ("last_price_dead_book"); else (None, "none"). The STORED mid is
      never trusted when bid/ask are present to contradict it.
    * book absent (both None, legacy/imported rows): stored mid
      ("stored_mid_no_book"), else last price ("last_price_no_book").
    """
    if yes_bid is not None or yes_ask is not None:
        mid = live_book_mid(yes_bid, yes_ask)
        if mid is not None:
            return mid, "live_book_mid"
        if last_price is not None and 0.0 < float(last_price) <= 1.0:
            return float(last_price), "last_price_dead_book"
        return None, "none"
    if yes_mid is not None and 0.0 < float(yes_mid) < 1.0:
        return float(yes_mid), "stored_mid_no_book"
    if last_price is not None and 0.0 < float(last_price) <= 1.0:
        return float(last_price), "last_price_no_book"
    return None, "none"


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
    # live_book_mid (main, session 33305c27): only a two-sided book yields a
    # usable mid; a 0/100 book must not masquerade as 0.50.
    mid = live_book_mid(yes_bid, yes_ask)
    last = float(last_price) if last_price is not None and float(last_price) > 0 else mid
    close_ts = parse_close_ts(close_time)
    secs = (close_ts - ts) if close_ts else None
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (ticker, ts, secs, yes_bid, yes_ask, mid, last, source))
    conn.commit()
    return {"ticker": ticker, "ts": ts, "seconds_to_close": secs, "yes_mid": mid, "last_price": last}


def _has_live_book(row) -> bool:
    """A stored tick is usable as a price only if its own book was two-sided.

    Rows written before the 2026-12-25 fix can carry yes_mid=0.5 from a 0/100 book;
    those must never act as a baseline even though a number is present. When no book
    columns were recorded at all (unit tests, imported series) the stored price is
    accepted, because there is nothing to contradict it.
    """
    b, a = row["yes_bid"], row["yes_ask"]
    if b is None and a is None:
        return True
    return live_book_mid(b, a) is not None


def _tick_price(row) -> float | None:
    p = row["yes_mid"] if row["yes_mid"] is not None else row["last_price"]
    return None if p is None else float(p)


def classify_move(conn, ticker: str, from_price: float, to_price: float, ts: float,
                  *, min_baseline_age_s: float = 600.0,
                  zero_book_eps: float = 0.005,
                  young_series_max_ticks: int = 3) -> tuple[str, str]:
    """Classify a logged move as REAL_MOVE or a first-quote artifact.

    Root cause this guards against (found 2026-12-25 in the live DB): 219 of 240
    logged ">= $0.10 moves" started from from_price=0.0, i.e. the very first tick
    of a freshly listed market where the book is empty (no bid, no ask -> mid 0.0).
    When the book fills a few minutes later the series "jumps" to ~0.50. That is
    a listing artifact, not a news-driven repricing. A second artifact class is a
    move measured from the first ever tick of a series with <= 3 ticks, where the
    baseline is simply "the first observation" rather than an established price.
    """
    if from_price <= zero_book_eps:
        return "OPEN_BOOK_ARTIFACT", "reference quote is an empty book (no bid/ask)"
    hist = conn.execute(
        "SELECT ts, yes_mid, last_price FROM price_ticks WHERE ticker=? ORDER BY ts", (ticker,)
    ).fetchall()
    if not hist:
        return "NO_HISTORY", "no ticks stored for this ticker"
    first_price = _tick_price(hist[0])
    before = [h for h in hist if h["ts"] <= ts]
    span = ts - float(hist[0]["ts"] or 0.0)
    if span < min_baseline_age_s:
        return "WARMUP", f"series younger than {min_baseline_age_s:.0f}s at move time"
    if (len(hist) <= young_series_max_ticks and span < 2 * min_baseline_age_s
            and first_price is not None and abs(first_price - from_price) < 1e-9):
        # we watched the whole series appear inside a 20-minute window: that is
        # an opening book, not a market repricing
        return "YOUNG_SERIES", f"baseline is first tick of a {len(hist)}-tick series spanning {span:.0f}s"
    if len(before) <= 1:
        return "NO_BASELINE", "baseline precedes an established price series"
    return "REAL_MOVE", "baseline is an established live quote"


def detect_moves(conn, *, threshold_usd: float = 0.10, lookback_s: float = 3600.0,
                 news_fetcher=None, min_baseline_age_s: float = 600.0,
                 zero_book_eps: float = 0.005, log_artifacts: bool = False,
                 diag: dict | None = None) -> list[dict]:
    """Compare latest tick per ticker vs the tick closest to lookback_s ago;
    flag moves >= threshold and attach news links (or PENDING status).

    Artifact suppression (added 2026-12-25): a move is only logged when its
    baseline is an established live quote (see classify_move). First-quote and
    empty-book jumps are counted in `diag` instead of being logged as market
    events, so the >= $0.10 feed and its news attribution stay truthful.
    Pass log_artifacts=True to persist them anyway (audit/debug runs only).
    """
    if diag is not None:
        diag.update({"scanned": 0, "logged": 0, "warmup": 0, "open_book": 0,
                     "young_series": 0, "below_threshold": 0, "duplicate": 0,
                     "no_price": 0, "thin_series": 0})
    tickers = [r[0] for r in conn.execute("SELECT DISTINCT ticker FROM price_ticks").fetchall()]
    moves = []
    for t in tickers:
        if diag is not None:
            diag["scanned"] += 1
        rows = conn.execute(
            "SELECT ts, yes_bid, yes_ask, yes_mid, last_price FROM price_ticks "
            "WHERE ticker=? ORDER BY ts DESC LIMIT 40", (t,)).fetchall()
        if len(rows) < 2:
            if diag is not None:
                diag["thin_series"] += 1
            continue
        latest = rows[0]["yes_mid"] if rows[0]["yes_mid"] is not None else rows[0]["last_price"]
        if latest is None:
            if diag is not None:
                diag["no_price"] += 1
            continue
        if not _has_live_book(rows[0]) or float(latest) <= 0.0:
            if diag is not None:
                diag["no_price"] += 1
            continue
        ref = None
        oldest = rows[-1]
        for r in rows[1:]:
            if rows[0]["ts"] - r["ts"] >= lookback_s:
                ref = r
                break
        if ref is None:
            # no tick is a full lookback old: only accept the oldest row as the
            # baseline if it is itself an established quote (>= min_baseline_age_s)
            if (rows[0]["ts"] - oldest["ts"]) >= min_baseline_age_s:
                ref = oldest
            else:
                if diag is not None:
                    diag["warmup"] += 1
                continue
        ref_price = _tick_price(ref)
        if ref_price is None or not _has_live_book(ref):
            if diag is not None:
                diag["open_book"] += 1
            continue
        delta = float(latest) - float(ref_price)
        # Float-edge epsilon (F6, session sh5b82e809 fix; cf. gate_sweep):
        # 0.60-0.50 = 0.09999999999999998 < 0.10 in binary, which silently
        # dropped exact-$0.10 moves from the >= $0.10 alert feed.
        if abs(delta) < threshold_usd - 1e-9:
            if diag is not None:
                diag["below_threshold"] += 1
            continue
        klass, why = classify_move(conn, t, float(ref_price), float(latest), rows[0]["ts"],
                                   min_baseline_age_s=min_baseline_age_s,
                                   zero_book_eps=zero_book_eps)
        if klass != "REAL_MOVE" and not log_artifacts:
            if diag is not None:
                key = {"OPEN_BOOK_ARTIFACT": "open_book", "YOUNG_SERIES": "young_series",
                       "WARMUP": "warmup"}.get(klass, "thin_series")
                diag[key] += 1
            continue
        already = conn.execute(
            "SELECT 1 FROM price_moves WHERE ticker=? AND ABS(to_price-?)<1e-9 AND ts>=?",
            (t, float(latest), rows[0]["ts"] - lookback_s)).fetchone()
        if already:
            if diag is not None:
                diag["duplicate"] += 1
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
            (t, rows[0]["ts"], float(ref_price), float(latest), delta,
             ";".join(urls), status,
             f"move >= ${threshold_usd}; class={klass} ({why}); "
             f"baseline_age_s={rows[0]['ts'] - ref['ts']:.0f}; news lookup status={status}"))
        conn.commit()
        if diag is not None:
            diag["logged"] += 1
        moves.append({"id": cur.lastrowid, "ticker": t, "from_price": float(ref_price),
                      "to_price": float(latest), "move_usd": delta, "news_status": status,
                      "move_class": klass})
    return moves


def audit_logged_moves(conn, *, min_baseline_age_s: float = 600.0) -> dict:
    """Retro-audit every already-persisted price_moves row with classify_move so
    historical artifacts (logged before 2026-12-25) are visible in reports and
    can be excluded from honest move counts."""
    out = {"n": 0, "by_class": {}, "rows": [], "real_moves": 0, "artifacts": 0}
    for m in conn.execute(
            "SELECT id, ticker, ts, from_price, to_price, move_usd, news_status FROM price_moves ORDER BY id"):
        klass, why = classify_move(conn, m["ticker"], float(m["from_price"] or 0.0),
                                   float(m["to_price"] or 0.0), float(m["ts"] or 0.0),
                                   min_baseline_age_s=min_baseline_age_s)
        out["n"] += 1
        out["by_class"][klass] = out["by_class"].get(klass, 0) + 1
        if klass == "REAL_MOVE":
            out["real_moves"] += 1
        else:
            out["artifacts"] += 1
        out["rows"].append({"id": m["id"], "ticker": m["ticker"], "from_price": m["from_price"],
                            "to_price": m["to_price"], "move_usd": m["move_usd"],
                            "news_status": m["news_status"], "move_class": klass, "reason": why})
    return out


def time_price_decay(conn, *, buckets: int = 5) -> list[dict]:
    """Price-volatility vs time-to-close (the "theta" question the project asks).

    For every ticker with >= 3 ticks, compute successive |Δmid| per hour and bin
    the observations by seconds_to_close. Contracts should show larger per-hour
    moves far from expiry and violent repricing close to it; empty-book ticks
    (mid == 0.0, no quote) are counted separately, never averaged in as prices.
    """
    rows_ = conn.execute(
        "SELECT ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price "
        "FROM price_ticks WHERE seconds_to_close IS NOT NULL ORDER BY ticker, ts").fetchall()
    per_ticker: dict[str, list] = {}
    for r in rows_:
        per_ticker.setdefault(r["ticker"], []).append(r)
    obs = []
    empty_book_ticks = 0
    counted_ticks = 0
    for t, series in per_ticker.items():
        prev = None
        for r in series:
            counted_ticks += 1
            p = r["yes_mid"] if r["yes_mid"] is not None else r["last_price"]
            if p is None or not _has_live_book(r):
                empty_book_ticks += 1
                prev = None  # never bridge a dead-book gap: it is not a price
                continue
            p = float(p)
            if prev is not None and p > 0.0 and prev[1] > 0.0 and r["ts"] > prev[0]:
                dt_h = (r["ts"] - prev[0]) / 3600.0
                if dt_h > 0:
                    obs.append({"ttc": float(r["seconds_to_close"]),
                                "abs_dp_per_h": abs(p - prev[1]) / dt_h,
                                "dt_h": dt_h})
            prev = (r["ts"], p)
    if not obs:
        return []
    obs.sort(key=lambda o: o["ttc"])
    size = max(1, len(obs) // buckets)
    out = []
    for i in range(buckets):
        chunk = obs[i * size: (i + 1) * size] if i < buckets - 1 else obs[i * size:]
        if not chunk:
            continue
        out.append({
            "bucket": i + 1,
            "ttc_lo_h": round(chunk[0]["ttc"] / 3600.0, 1),
            "ttc_hi_h": round(chunk[-1]["ttc"] / 3600.0, 1),
            "n_obs": len(chunk),
            "mean_abs_move_per_h": round(sum(o["abs_dp_per_h"] for o in chunk) / len(chunk), 4),
            "median_abs_move_per_h": round(sorted(o["abs_dp_per_h"] for o in chunk)[len(chunk) // 2], 4),
            "mean_tick_gap_h": round(sum(o["dt_h"] for o in chunk) / len(chunk), 2),
        })
    for b in out:
        b["empty_book_ticks"] = empty_book_ticks
        b["ticks_examined"] = counted_ticks
    return out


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


def build_news_query(ticker: str, title: str | None = None,
                     category: str | None = None) -> str:
    """Turn a Kalshi ticker + optional title/category into a human-readable
    news search query (never raw ticker tokens like ``KXNBAGAME-26DEC26...``)."""
    import re as _re
    t_up = (ticker or "").upper()
    series = t_up.split("-")[0]

    # Map common series prefixes to crisp topic hints
    topic = ""
    if series.startswith("KXNBA"):
        topic = "NBA"
    elif series.startswith("KXNFL"):
        topic = "NFL"
    elif series.startswith("KXNCAAF"):
        topic = "college football"
    elif series.startswith(("KXNCAAMB", "KXNCAAWB")):
        topic = "college basketball"
    elif series.startswith(("KXHIGH", "KXLOW", "KXRAIN")):
        topic = "weather forecast"
    elif series.startswith(("KXBTC", "KXETH", "KXDOGE", "KXSOL")):
        topic = "cryptocurrency price"
    elif series.startswith("KXINX"):
        topic = "S&P 500 market"
    elif series.startswith("KXFED"):
        topic = "Federal Reserve interest rate"
    elif category and category not in ("Other", "Multivariate/Combo"):
        topic = str(category)

    clean = (title or "").strip()
    if clean and clean.lower().startswith("title ") and "kx" in clean.lower():
        clean = ""
    if clean:
        # Remove Kalshi boilerplate & contract thresholds so news RSS finds articles
        clean = _re.sub(r"^(Will\s+the\s+|Will\s+|How\s+much\s+will\s+)", "", clean, flags=_re.I)
        clean = _re.sub(r"\b(Winner|Total|Spread|Points|Rebounds|Assists|Touchdowns)\b\??", "", clean, flags=_re.I)
        clean = _re.sub(r"\bon\s+[A-Z][a-z]{2,8}\s+\d{1,2}(?:,\s*\d{4})?\??", "", clean)
        clean = _re.sub(r"\b(in\s+)?20\d{2}\b", "", clean)
        clean = _re.sub(r"[?:\"']", " ", clean)
        clean = _re.sub(r"\s+", " ", clean).strip(" -,:.")
        # Limit overly long combo titles ("yes X,yes Y,yes Z") to first two legs
        if "yes " in clean.lower() or "," in clean:
            parts = [p.strip() for p in _re.split(r",|\byes\b|\bno\b", clean, flags=_re.I) if p.strip()]
            clean = " ".join(parts[:2])
        words = clean.split()[:8]
        q = " ".join(words)
        if topic and topic.lower() not in q.lower():
            q = f"{q} {topic}"
        return q.strip() or ticker

    # Fallback when title is missing: parse ticker parts cleanly
    parts = t_up.split("-")
    if len(parts) >= 2 and parts[0].startswith(("KXNBA", "KXNFL", "KXNCAA")):
        tail = parts[1]
        m = _re.match(r"\d{2}[A-Z]{3}\d{2}([A-Z]+)", tail)
        teams = m.group(1) if m else tail
        return f"{teams} {topic or 'sports'}".strip()
    if parts[0].startswith("KXHIGH") or parts[0].startswith("KXLOW"):
        city_code = parts[0].replace("KXHIGHT", "").replace("KXHIGH", "").replace("KXLOWT", "").replace("KXLOW", "")
        return f"{city_code} weather temperature forecast"
    if parts[0].startswith("KXBTC"):
        return "Bitcoin price news"
    if parts[0].startswith("KXETH"):
        return "Ethereum price news"
    return f"{series} {topic}".strip()


def cached_news_fetcher(conn, *, base_fetcher=None, min_delay_s: float = 0.25):
    """Wrap ``google_news_rss`` (or custom ``base_fetcher(query) -> list[str]``)
    with DB title lookup + natural-language ``build_news_query`` + in-run query
    cache + gentle rate-limiting."""
    fetch = base_fetcher or google_news_rss
    cache: dict[str, list[str]] = {}
    last_call = [0.0]

    def _lookup(ticker: str, title: str | None = None, category: str | None = None) -> list[str]:
        if title is None or category is None:
            try:
                row = conn.execute(
                    "SELECT title, category FROM markets WHERE ticker=? LIMIT 1", (ticker,)
                ).fetchone()
                if row:
                    title = title if title is not None else row["title"]
                    category = category if category is not None else row["category"]
            except Exception:
                pass
        query = build_news_query(ticker, title=title, category=category)
        if query in cache:
            return cache[query]
        elapsed = time.monotonic() - last_call[0]
        if last_call[0] > 0 and elapsed < min_delay_s:
            time.sleep(min_delay_s - elapsed)
        last_call[0] = time.monotonic()
        urls = fetch(query)
        cache[query] = list(urls or [])
        return cache[query]

    return _lookup


def backfill_move_news(conn, *, news_fetcher=None, limit: int = 40,
                       real_moves_only: bool = True) -> dict:
    """Re-query news links for unlinked ``price_moves`` using human-readable queries.

    Targets rows whose ``news_status`` begins with ``PENDING``,
    ``NO_NEWS_FOUND``, or ``NEWS_FETCH_FAILED``. Keeps artifacts untouched when
    ``real_moves_only=True``."""
    fetcher = news_fetcher or cached_news_fetcher(conn)
    candidates = conn.execute(
        "SELECT pm.id, pm.ticker, pm.ts, pm.from_price, pm.to_price, pm.news_status, "
        "m.title, m.category "
        "FROM price_moves pm LEFT JOIN markets m ON m.ticker=pm.ticker "
        "WHERE pm.news_status LIKE 'PENDING%' OR pm.news_status LIKE 'NO_NEWS_FOUND%' "
        "   OR pm.news_status LIKE 'NEWS_FETCH_FAILED%' "
        "ORDER BY pm.ts DESC"
    ).fetchall()
    summary = {"scanned": len(candidates), "attempted": 0, "linked": 0, "no_news": 0, "failed": 0}
    for r in candidates:
        if summary["attempted"] >= limit:
            break
        if real_moves_only:
            klass, _ = classify_move(conn, r["ticker"], float(r["from_price"] or 0.0),
                                     float(r["to_price"] or 0.0), float(r["ts"] or 0.0))
            if klass != "REAL_MOVE":
                continue
        summary["attempted"] += 1
        query = build_news_query(r["ticker"], title=r["title"], category=r["category"])
        try:
            try:
                urls = fetcher(r["ticker"], title=r["title"], category=r["category"])
            except TypeError:
                urls = fetcher(r["ticker"])
            status = "LINKED" if urls else "NO_NEWS_FOUND"
            if urls:
                summary["linked"] += 1
            else:
                summary["no_news"] += 1
            conn.execute(
                "UPDATE price_moves SET news_urls=?, news_status=?, notes=COALESCE(notes,'') || ? WHERE id=?",
                (";".join(urls or []), status, f" | backfill_query={query}", r["id"]),
            )
        except Exception as e:
            summary["failed"] += 1
            conn.execute(
                "UPDATE price_moves SET news_status=?, notes=COALESCE(notes,'') || ? WHERE id=?",
                (f"NEWS_FETCH_FAILED: {e}", f" | backfill_query={query}", r["id"]),
            )
    conn.commit()
    return summary


def utc_hour_liquidity(conn) -> list[dict]:
    """Bin live-book tick count and successive ``|Δmid|/h`` across UTC hours 00..23."""
    rows = conn.execute(
        "SELECT ticker, ts, yes_bid, yes_ask, yes_mid, last_price "
        "FROM price_ticks ORDER BY ticker, ts"
    ).fetchall()
    hourly: dict[int, dict] = {
        h: {"utc_hour": h, "live_ticks": 0, "abs_moves_per_h": [], "spreads": []}
        for h in range(24)
    }
    prev_by_t: dict[str, tuple[float, float]] = {}
    for r in rows:
        if not _has_live_book(r):
            prev_by_t.pop(r["ticker"], None)
            continue
        p = _tick_price(r)
        if p is None or p <= 0:
            continue
        hr = datetime.fromtimestamp(float(r["ts"]), tz=timezone.utc).hour
        hourly[hr]["live_ticks"] += 1
        if r["yes_bid"] is not None and r["yes_ask"] is not None:
            hourly[hr]["spreads"].append(float(r["yes_ask"]) - float(r["yes_bid"]))
        prev = prev_by_t.get(r["ticker"])
        if prev is not None and r["ts"] > prev[0]:
            dt_h = (r["ts"] - prev[0]) / 3600.0
            if dt_h > 0:
                hourly[hr]["abs_moves_per_h"].append(abs(p - prev[1]) / dt_h)
        prev_by_t[r["ticker"]] = (float(r["ts"]), float(p))
    out = []
    for h in range(24):
        rec = hourly[h]
        moves = rec["abs_moves_per_h"]
        spreads = rec["spreads"]
        out.append({
            "utc_hour": h,
            "live_ticks": rec["live_ticks"],
            "n_moves": len(moves),
            "mean_abs_move_per_h": round(sum(moves) / len(moves), 4) if moves else None,
            "mean_spread": round(sum(spreads) / len(spreads), 4) if spreads else None,
        })
    return out


def calibration_and_convergence_by_resolutions(conn, resolutions_by_ticker: dict[str, str] | None = None) -> dict:
    """Measure live-book market probability calibration (deciles + extreme tails)
    and accuracy convergence by ``seconds_to_close`` horizon on resolved tickers."""
    import math as _math
    if resolutions_by_ticker is None:
        resolutions_by_ticker = {
            r["ticker"]: str(r["result"]).lower()
            for r in conn.execute("SELECT ticker, result FROM market_resolutions WHERE result IN ('yes','no')").fetchall()
        }
    if not resolutions_by_ticker:
        return {"n_resolved_tickers_with_ticks": 0, "n_ticks": 0, "deciles": [], "horizons": [], "tails": {}}

    placeholders = ",".join("?" for _ in resolutions_by_ticker)
    ticks = conn.execute(
        f"SELECT ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price "
        f"FROM price_ticks WHERE ticker IN ({placeholders}) ORDER BY ticker, ts",
        list(resolutions_by_ticker.keys()),
    ).fetchall()

    # One latest tick per (ticker, horizon_bucket) avoids over-weighting high-frequency tickers,
    # while also capturing overall tick calibration.
    horizon_defs = [
        ("<1h", -1e9, 3600.0),
        ("1-6h", 3600.0, 21600.0),
        ("6-24h", 21600.0, 86400.0),
        ("24-72h", 86400.0, 259200.0),
        (">72h", 259200.0, 1e12),
    ]
    horizon_obs: dict[str, dict[str, tuple[float, int]]] = {name: {} for name, _, _ in horizon_defs}
    latest_per_ticker: dict[str, tuple[float, int]] = {}
    all_obs: list[tuple[float, int]] = []

    for r in ticks:
        if not _has_live_book(r):
            continue
        p = _tick_price(r)
        if p is None or not (0.0 < p < 1.0):
            continue
        res = resolutions_by_ticker.get(r["ticker"])
        if res not in ("yes", "no"):
            continue
        y = 1 if res == "yes" else 0
        all_obs.append((float(p), y))
        latest_per_ticker[r["ticker"]] = (float(p), y)
        ttc = r["seconds_to_close"]
        if ttc is not None:
            ttc_f = float(ttc)
            for name, lo, hi in horizon_defs:
                if lo <= ttc_f < hi:
                    horizon_obs[name][r["ticker"]] = (float(p), y)
                    break

    def _metrics(pairs: list[tuple[float, int]]) -> dict:
        if not pairs:
            return {"n": 0, "brier": None, "log_loss": None, "mean_pred": None, "actual_yes_rate": None}
        eps = 1e-6
        brier = sum((p - y) ** 2 for p, y in pairs) / len(pairs)
        ll = -sum(y * _math.log(min(max(p, eps), 1 - eps)) + (1 - y) * _math.log(min(max(1 - p, eps), 1 - eps))
                  for p, y in pairs) / len(pairs)
        return {
            "n": len(pairs),
            "brier": round(brier, 4),
            "log_loss": round(ll, 4),
            "mean_pred": round(sum(p for p, _ in pairs) / len(pairs), 4),
            "actual_yes_rate": round(sum(y for _, y in pairs) / len(pairs), 4),
        }

    # Decile bins on deduped latest-per-ticker? Or all ticks — provide deduped ticker-level + tick count
    deciles = []
    ticker_pairs = list(latest_per_ticker.values())
    for i in range(10):
        lo, hi = i / 10.0, (i + 1) / 10.0
        chunk = [(p, y) for p, y in ticker_pairs if (lo <= p < hi or (i == 9 and p == 1.0))]
        m = _metrics(chunk)
        deciles.append({"bin": f"{lo:.1f}-{hi:.1f}", **m})

    tails = {
        "longshots_lt_0.10": _metrics([(p, y) for p, y in ticker_pairs if p < 0.10]),
        "favorites_gt_0.90": _metrics([(p, y) for p, y in ticker_pairs if p > 0.90]),
    }
    horizons = [{"horizon": name, **_metrics(list(horizon_obs[name].values()))} for name, _, _ in horizon_defs]
    return {
        "n_resolved_tickers_with_ticks": len(latest_per_ticker),
        "n_ticks": len(all_obs),
        "overall_latest": _metrics(ticker_pairs),
        "deciles": deciles,
        "tails": tails,
        "horizons": horizons,
    }
