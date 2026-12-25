# file-uid: a4fdadd7f4549d3c (over content excluding this line; see FILE_IDENTIFIERS.json)
"""24/7 price-as-function-of-time tracking (REST polling; WS-ready).

Tracks each ticker's price in USD at second resolution (ts_epoch_sec float +
ISO), detects sharp jumps |dp| >= $0.10 between consecutive ticks, and for
every jump emits news-search links (Google News query + GDELT DOC API query)
so a human/agent can attribute the move. Live events are tracked until the
market reports a final resolution (yes/no).

GitHub Actions runs this on a cron (live-tracker.yml); a WS consumer can
feed the same tick store via record_tick with source="kalshi-demo-ws".
Time-price relationship outputs: correlation(price, time), correlation(price,
time-to-close), max drawdown/drawup, velocity (USD/min) percentiles.
"""
from __future__ import annotations

import math
import urllib.parse

from .utils import pearson

JUMP_THRESHOLD_USD = 0.10


def news_links(query: str) -> dict:
    q = urllib.parse.quote_plus(query)
    return {
        "google_news": f"https://news.google.com/search?q={q}&hl=en-US&gl=US&ceid=US:en",
        "gdelt_doc_api": ("https://api.gdeltproject.org/api/v2/doc/doc"
                          f"?query={q}&mode=artlist&maxrecords=10&format=json&timespan=48h"),
        "note": "Open the newer of the two for the jump window; headline timestamps should bracket the tick time.",
    }


def detect_jumps(ticks: list[dict], threshold: float = JUMP_THRESHOLD_USD,
                 query_by_ticker: dict | None = None) -> list[dict]:
    ticks = sorted(ticks, key=lambda t: t["ts_epoch_sec"])
    jumps = []
    for a, b in zip(ticks, ticks[1:]):
        if a.get("price_usd") is None or b.get("price_usd") is None:
            continue
        dp = b["price_usd"] - a["price_usd"]
        if abs(dp) >= threshold:
            ticker = b.get("ticker", "?")
            q = (query_by_ticker or {}).get(ticker, ticker)
            jumps.append({
                "ticker": ticker,
                "from_ts": a["ts_iso"], "to_ts": b["ts_iso"],
                "from_price_usd": a["price_usd"], "to_price_usd": b["price_usd"],
                "change_usd": round(dp, 4),
                "window_seconds": round(b["ts_epoch_sec"] - a["ts_epoch_sec"], 3),
                "velocity_usd_per_min": round(dp / max(1e-9, (b["ts_epoch_sec"] - a["ts_epoch_sec"]) / 60.0), 4),
                "news_links": news_links(q),
                "attribution_status": "LINK_PROVIDED_REQUIRES_REVIEW",
            })
    return jumps


def price_time_relationship(ticks: list[dict], close_epoch_sec: float | None = None) -> dict:
    ts = [t for t in sorted(ticks, key=lambda x: x["ts_epoch_sec"]) if t.get("price_usd") is not None]
    if len(ts) < 3:
        return {"ticker_ticks": len(ts), "status": "INSUFFICIENT_TICKS"}
    times = [t["ts_epoch_sec"] for t in ts]
    prices = [t["price_usd"] for t in ts]
    out = {
        "ticker_ticks": len(ts),
        "first_ts": ts[0]["ts_iso"], "last_ts": ts[-1]["ts_iso"],
        "span_seconds": round(times[-1] - times[0], 1),
        "first_price": prices[0], "last_price": prices[-1],
        "corr_price_vs_time": round(pearson(times, prices), 4),
        "max_price": max(prices), "min_price": min(prices),
        "range_usd": round(max(prices) - min(prices), 4),
    }
    if close_epoch_sec:
        ttc = [close_epoch_sec - t for t in times]
        out["corr_price_vs_time_to_close"] = round(pearson(ttc, prices), 4)
        out["close_epoch_sec"] = close_epoch_sec
    # drawdown / drawup
    peak, max_dd = prices[0], 0.0
    trough, max_du = prices[0], 0.0
    for p in prices:
        peak = max(peak, p); max_dd = max(max_dd, peak - p)
        trough = min(trough, p); max_du = max(max_du, p - trough)
    out["max_drawdown_usd"] = round(max_dd, 4)
    out["max_drawup_usd"] = round(max_du, 4)
    vels = []
    for a, b in zip(ts, ts[1:]):
        dt = b["ts_epoch_sec"] - a["ts_epoch_sec"]
        if dt > 0:
            vels.append(abs(b["price_usd"] - a["price_usd"]) / (dt / 60.0))
    if vels:
        vels.sort()
        out["velocity_usd_per_min_median"] = round(vels[len(vels) // 2], 4)
        out["velocity_usd_per_min_p95"] = round(vels[min(len(vels) - 1, int(0.95 * len(vels)))], 4)
    out["large_moves_ge_0.10"] = len(detect_jumps(ts))
    return out


def resolution_of_market(market_payload: dict) -> str | None:
    """Map a Kalshi market payload to YES/NO once finalised; else None (keep tracking)."""
    status = str(market_payload.get("status", "")).lower()
    result = str(market_payload.get("result", "") or "").lower()
    if result in ("yes", "no"):
        return result.upper()
    if status in ("finalized", "settled", "closed") and result in ("yes", "no"):
        return result.upper()
    return None
