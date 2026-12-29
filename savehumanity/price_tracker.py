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
        if abs(delta) < threshold_usd:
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


def label_moves(conn, *, min_baseline_age_s: float = 600.0) -> dict:
    """Persist the artifact/real classification onto every ``price_moves`` row.

    The 2026-12-29 audit found 3,340 of 4,244 logged ">=$0.10 moves" were
    artifacts (3,189 empty-book first quotes, 140 warmup, 8 young-series, 3
    no-baseline). Recomputing that classification in every report was fragile:
    the feed itself kept showing artifact jumps as market events. This writes
    ``move_class``/``move_class_reason`` once so downstream queries, the
    dashboard and the report all read the same verdict, and rows logged before
    the classifier existed get corrected too.
    """
    cols = {r[1] for r in conn.execute("PRAGMA table_info(price_moves)")}
    for col in ("move_class", "move_class_reason"):
        if col not in cols:
            conn.execute(f"ALTER TABLE price_moves ADD COLUMN {col} TEXT")
    audit = audit_logged_moves(conn, min_baseline_age_s=min_baseline_age_s)
    real = 0
    for row in audit["rows"]:
        conn.execute("UPDATE price_moves SET move_class=?, move_class_reason=? WHERE id=?",
                     (row["move_class"], row["reason"], row["id"]))
        if row["move_class"] == "REAL_MOVE":
            real += 1
    conn.commit()
    return {"n": audit["n"], "real_moves": real, "artifacts": audit["n"] - real,
            "by_class": audit["by_class"]}


def real_moves(conn, *, limit: int = 200) -> list[dict]:
    """The honest >$0.10 feed: only rows labelled REAL_MOVE."""
    try:
        rows = conn.execute(
            "SELECT ticker, ts, from_price, to_price, move_usd, news_urls, news_status, "
            "move_class FROM price_moves WHERE move_class='REAL_MOVE' "
            "ORDER BY ABS(move_usd) DESC LIMIT ?", (int(limit),)).fetchall()
    except Exception:
        return []
    return [dict(r) for r in rows]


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


def _fetch_with_retry(url: str, *, timeout_s: float = 15, attempts: int = 3,
                      backoff_s: float = 1.5, opener=None) -> bytes:
    """GET with retry/backoff on transient failures (429/5xx/URLError).

    Why: the 2026-12-29 audit found the news attribution feed failed on ~90% of
    lookups (414 of 4,244 moves recorded 503/429), so the "sudden >= $0.10 move
    + relevant news" study had almost no attributed events. A single attempt is
    not an attribution result — it is a request that was rate-limited.
    """
    import random as _random
    delays = [backoff_s * (2 ** i) * (0.75 + 0.5 * _random.random())
              for i in range(max(0, attempts - 1))]
    last = None
    for attempt in range(max(1, attempts)):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "SaveHumanityResearch/1.0"})
            opener_ = opener or urllib.request.urlopen
            with opener_(req, timeout=timeout_s) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
        if attempt < len(delays):
            time.sleep(delays[attempt])
    raise last if last is not None else RuntimeError("fetch failed with no exception")


def google_news_rss(query: str, timeout_s: float = 15, attempts: int = 3) -> list[str]:
    """Best-effort news links via Google News RSS (no key required). Used in
    Actions; fails soft offline and the move keeps a PENDING status.

    Retries transient errors before concluding "no news": an unattributed move
    and an unasked question must not look the same in the research record.
    """
    url = ("https://news.google.com/rss/search?q=" +
           urllib.parse.quote(query) + "&hl=en-US&gl=US&ceid=US:en")
    root = ET.fromstring(_fetch_with_retry(url, timeout_s=timeout_s, attempts=attempts))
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
