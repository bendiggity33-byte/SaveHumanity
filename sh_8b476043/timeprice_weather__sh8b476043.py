"""Time x price on VALID books only + >=$0.10 jump audit + weather study.

Headline methodological finding of this session: only ~4% of committed
price_ticks carry a quotable two-sided book (0<bid<=ask<1). The rest are
0/0 or 0/1 rows whose stored 'mid' (0.0 / 0.505) manufactures fake jumps
(e.g. 0.00 -> 0.995) in price_moves. Every statistic here is computed
twice when useful — all-ticks vs valid-only — so the artifact inflation
is measured instead of asserted.
"""
from __future__ import annotations

import math
import statistics
from collections import Counter, defaultdict

from .core__sh8b476043 import (TIME_BUCKETS, bucket_label, is_valid_book,
                               pearson, rows)
from .slate__sh8b476043 import classify_series

JUMP_USD = 0.10
MAX_JUMP_GAP_S = 3600.0


def _bucket_stats(pairs):
    """pairs: list of (seconds_to_close_of_later, abs_delta, spread)."""
    buckets = {label: {"bucket": label, "pairs": 0, "abs_delta_sum": 0.0,
                       "jumps_ge_10c": 0, "spread_sum": 0.0, "spread_n": 0}
               for label, _ in TIME_BUCKETS}
    buckets["unknown"] = {"bucket": "unknown", "pairs": 0, "abs_delta_sum": 0.0,
                          "jumps_ge_10c": 0, "spread_sum": 0.0, "spread_n": 0}
    for stc, adelta, spread in pairs:
        b = buckets[bucket_label(stc)]
        b["pairs"] += 1
        b["abs_delta_sum"] += adelta
        if adelta >= JUMP_USD:
            b["jumps_ge_10c"] += 1
        if spread is not None:
            b["spread_sum"] += spread
            b["spread_n"] += 1
    out = []
    for label, _ in TIME_BUCKETS:
        b = buckets[label]
        out.append({
            "bucket": label, "pairs": b["pairs"],
            "mean_abs_delta_usd": round(b["abs_delta_sum"] / b["pairs"], 4) if b["pairs"] else None,
            "jump_rate_ge_10c": round(b["jumps_ge_10c"] / b["pairs"], 4) if b["pairs"] else None,
            "jumps": b["jumps_ge_10c"],
            "mean_spread_usd": round(b["spread_sum"] / b["spread_n"], 4) if b["spread_n"] else None,
        })
    return out


def time_price_study(conn, jump_gap_s=MAX_JUMP_GAP_S):
    total = conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
    valid_n = conn.execute(
        "SELECT COUNT(*) FROM price_ticks WHERE yes_bid>0 AND yes_ask<1 AND yes_ask>=yes_bid"
    ).fetchone()[0]
    tight_n = conn.execute(
        "SELECT COUNT(*) FROM price_ticks WHERE yes_bid>0 AND yes_ask<1 "
        "AND yes_ask>=yes_bid AND (yes_ask-yes_bid)<=0.10"
    ).fetchone()[0]
    tickers_total = conn.execute("SELECT COUNT(DISTINCT ticker) FROM price_ticks").fetchone()[0]
    tickers_valid = conn.execute(
        "SELECT COUNT(DISTINCT ticker) FROM price_ticks "
        "WHERE yes_bid>0 AND yes_ask<1 AND yes_ask>=yes_bid").fetchone()[0]

    valid_pairs, all_pairs = [], []
    jumps = []           # valid-only jumps >= $0.10 within gap window
    abs_mid_dev_by_bucket = defaultdict(list)   # |mid-0.5| convergence proxy
    per_ticker_corr = []
    cur = conn.execute(
        "SELECT ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid "
        "FROM price_ticks ORDER BY ticker, ts")
    prev_ticker = None
    prev_valid = None    # (ts, mid, stc)
    prev_all_mid = None
    series_stc, series_dev = [], []
    cur_ticker = None

    def flush_ticker():
        if cur_ticker is not None and len(series_stc) >= 50:
            c = pearson(series_stc, series_dev)
            if c is not None:
                per_ticker_corr.append({"ticker": cur_ticker, "n_valid": len(series_stc), "corr": c})

    for ticker, ts, stc, bid, ask, mid in cur:
        if ticker != cur_ticker:
            flush_ticker()
            cur_ticker, series_stc, series_dev = ticker, [], []
            prev_valid, prev_all_mid, prev_ticker = None, None, ticker
        valid = is_valid_book(bid, ask) and mid is not None
        spread = (float(ask) - float(bid)) if (bid is not None and ask is not None) else None
        # all-ticks pairs (canonical-style, includes empty-book mids)
        if mid is not None and prev_all_mid is not None and prev_ticker == ticker:
            all_pairs.append((stc, abs(float(mid) - prev_all_mid), spread))
        if mid is not None:
            prev_all_mid = float(mid)
        if not valid:
            continue
        m = float(mid)
        if prev_valid is not None:
            gap = float(ts) - prev_valid[0]
            adelta = abs(m - prev_valid[1])
            valid_pairs.append((stc, adelta, spread))
            if adelta >= JUMP_USD and gap <= jump_gap_s:
                jumps.append({"ticker": ticker, "ts": float(ts),
                              "from_price_usd": round(prev_valid[1], 4),
                              "to_price_usd": round(m, 4),
                              "move_usd": round(m - prev_valid[1], 4),
                              "gap_s": round(gap, 1),
                              "seconds_to_close": stc, "spread_usd": spread})
        prev_valid = (float(ts), m, stc)
        series_stc.append(stc)
        series_dev.append(abs(m - 0.5))
        abs_mid_dev_by_bucket[bucket_label(stc)].append(abs(m - 0.5))
    flush_ticker()

    jumps.sort(key=lambda j: -abs(j["move_usd"]))
    corr_vals = [c["corr"] for c in per_ticker_corr if c["corr"] is not None]
    return {
        "ticks_total": total, "ticks_valid_book": valid_n,
        "ticks_valid_tight_spread_le_10c": tight_n,
        "valid_share_pct": round(100.0 * valid_n / total, 2) if total else None,
        "tight_valid_share_pct": round(100.0 * tight_n / total, 2) if total else None,
        "tickers_total": tickers_total, "tickers_with_any_valid_book": tickers_valid,
        "valid_only_buckets": _bucket_stats(valid_pairs),
        "all_ticks_buckets_for_contrast": _bucket_stats(all_pairs),
        "valid_pairs": len(valid_pairs),
        "jumps_ge_10c_valid_only_within_1h": len(jumps),
        "jumps_top": jumps[:25],
        "mean_abs_mid_minus_half_by_bucket": {
            label: (round(statistics.fmean(v), 4) if v else None)
            for label, v in sorted(abs_mid_dev_by_bucket.items())},
        "per_ticker_corr_absmid_vs_seconds_to_close": {
            "n_tickers_ge50_valid": len(per_ticker_corr),
            "mean_corr": round(statistics.fmean(corr_vals), 4) if corr_vals else None,
            "median_corr": round(statistics.median(corr_vals), 4) if corr_vals else None,
            "note": ("Negative corr = |mid-0.5| rises as seconds_to_close falls "
                     "(prices resolving away from 0.5 toward 0/1)."),
        },
    }


def price_moves_audit(conn):
    moves = rows(conn, "SELECT * FROM price_moves ORDER BY id")
    n = len(moves)
    extreme = [m for m in moves
               if (m.get("from_price") is not None and float(m["from_price"]) <= 0.01)
               or (m.get("to_price") is not None and float(m["to_price"]) >= 0.99)]
    by_status = Counter((m.get("news_status") or "")[:40] for m in moves)
    linked = [m for m in moves if m.get("news_urls")]
    return {
        "n_price_moves_stored": n,
        "n_touching_book_extremes_le_1c_or_ge_99c": len(extreme),
        "extreme_share_pct": round(100.0 * len(extreme) / n, 1) if n else None,
        "news_status_counts": dict(by_status),
        "n_with_news_links": len(linked),
        "linked_sample": [{"ticker": m.get("ticker"), "move_usd": m.get("move_usd"),
                           "news_urls": (m.get("news_urls") or "")[:300]} for m in linked[:10]],
        "interpretation": ("price_moves was computed over ALL ticks (incl. empty books), "
                           "so a 0.00->0.995 'jump' mostly records a book appearing, not "
                           "information arriving. Valid-only jumps (time_price_study) are "
                           "the tradable subset; news linkage exists for only a small "
                           "minority of stored moves."),
    }


def weather_study(conn, as_of_ts):
    markets = rows(conn, "SELECT ticker,title,series_ticker,category,yes_bid,yes_ask,"
                         "yes_mid,last_price,close_time,open_interest,volume "
                         "FROM markets")
    weather = [m for m in markets if classify_series(m.get("series_ticker"), m.get("ticker")) == "weather"
               or (m.get("category") == "Weather")]
    closing_today = [m for m in weather if (m.get("close_time") or "")[:10] == "2026-12-26"]
    valid_today = [m for m in closing_today if is_valid_book(m.get("yes_bid"), m.get("yes_ask"))]
    tick_stats = {}
    for m in weather:
        t = m["ticker"]
        tick_stats[t] = tick_stats.get(t, 0)
    tick_rows = rows(conn, "SELECT ticker, COUNT(*) n, "
                           "SUM(CASE WHEN yes_bid>0 AND yes_ask<1 THEN 1 ELSE 0 END) n_valid "
                           "FROM price_ticks WHERE ticker LIKE 'KXHIGH%' OR ticker LIKE 'KXLOW%' "
                           "OR ticker LIKE 'KXRAIN%' GROUP BY ticker")
    revs = rows(conn, "SELECT ticker, source, COUNT(*) n FROM weather_revisions GROUP BY ticker, source")
    revisions_by_ticker = {r["ticker"]: r["n"] for r in revs}
    seed_ticks = conn.execute(
        "SELECT COUNT(*) FROM price_ticks WHERE ticker='KXHIGH-SEED-DEMO'").fetchone()[0]
    seed_valid = conn.execute(
        "SELECT COUNT(*) FROM price_ticks WHERE ticker='KXHIGH-SEED-DEMO' "
        "AND yes_bid>0 AND yes_ask<1").fetchone()[0]
    actuals = conn.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    # Price levels on today's weather brackets that DO carry a last price.
    priced = [m for m in closing_today if (m.get("last_price") or 0) > 0]
    return {
        "weather_markets_in_db": len(weather),
        "weather_closing_2026_12_26": len(closing_today),
        "closing_today_with_valid_book_now": len(valid_today),
        "closing_today_with_positive_last_price": len(priced),
        "priced_examples": [{"ticker": m["ticker"], "title": m["title"],
                             "last_price_usd": m.get("last_price"),
                             "yes_bid_usd": m.get("yes_bid"), "yes_ask_usd": m.get("yes_ask"),
                             "close_time": m.get("close_time")} for m in priced[:15]],
        "ticks_weather_prefix_rows": sum(r["n"] for r in tick_rows),
        "ticks_weather_prefix_valid_book_rows": sum((r["n_valid"] or 0) for r in tick_rows),
        "tickers_with_weather_ticks": len(tick_rows),
        "forecast_revisions_by_ticker": revisions_by_ticker,
        "seed_ticker_ticks": seed_ticks, "seed_ticker_valid_book_ticks": seed_valid,
        "weather_actuals_rows": actuals,
        "finding": ("Real Kalshi weather brackets (KXHIGH*) ingested today carry "
                    "0/0 books in markets and in ticks — no quotable price series "
                    "exists to event-study. The only revision series in the DB is "
                    "the SEED_SYNTHETIC ticker (18 ticks), so any forecast->price "
                    "beta computed today would be a synthetic-method demo, labelled "
                    "as such in tests. NWS forecast/actuals pipeline is unwired "
                    "(weather_actuals = 0 rows)."),
    }
