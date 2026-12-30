"""Live price-as-function-of-time tracking.

Every observation is stored as (ticker, price USD, ts_s epoch seconds, ISO
time) so price-vs-time relationships can be studied directly: futures,
perps-like Kalshi series (crypto/finance), binary contracts — all the same
shape. Sharp moves >= $0.10 within a window are flagged and enriched with
news-search links + fetched RSS headlines for the human reviewer.

24/7 tracking in practice: the REST tracker here polls on an interval and
can run forever locally; in GitHub Actions the 5-minute scheduled workflow
(``live-tracker.yml``) performs one poll per run and commits the series.
GitHub cron is best-effort (delays/drops happen) — see the limitations log.
A WebSocket collector sketch (authenticated, demo hosts) lives in
``ws_tracker`` notes inside the Kalshi client workflow; REST polling is the
portable baseline because it needs no third-party websocket package.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .collectors import fetch_news_rss, google_news_search_url
from .unique_names import unique_name

JUMP_THRESHOLD_DOLLARS = 0.10


def series_path(data_dir: Path, ticker: str) -> Path:
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in ticker)
    return Path(data_dir) / unique_name(f"data/processed/PRICE_SERIES_{safe}.jsonl")


def append_tick(path: Path, tick: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tick = dict(tick)
    tick.setdefault("ts_s", int(time.time()))
    tick.setdefault("ts", datetime.fromtimestamp(tick["ts_s"], timezone.utc).isoformat())
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(tick, sort_keys=True) + "\n")


def read_series(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def detect_jumps(series: list[dict], window_seconds: int = 900,
                 threshold: float = JUMP_THRESHOLD_DOLLARS) -> list[dict]:
    """Detect >=$0.10 moves within *window_seconds* (either direction)."""
    jumps = []
    for i in range(1, len(series)):
        prev, cur = series[i - 1], series[i]
        dt = cur["ts_s"] - prev["ts_s"]
        dp = cur["price"] - prev["price"]
        if 0 < dt <= window_seconds and abs(dp) >= threshold:
            jumps.append({
                "ticker": cur.get("ticker"), "from_price": prev["price"],
                "to_price": cur["price"], "delta": round(dp, 4),
                "window_seconds": dt,
                "start_ts": prev["ts"], "end_ts": cur["ts"],
                "start_ts_s": prev["ts_s"], "end_ts_s": cur["ts_s"],
                "direction": "UP" if dp > 0 else "DOWN",
            })
    return jumps


def price_time_statistics(series: list[dict]) -> dict:
    """Simple, honest time-price descriptors (no fabricated relationships)."""
    if len(series) < 2:
        return {"ticks": len(series)}
    prices = [t["price"] for t in series]
    span = series[-1]["ts_s"] - series[0]["ts_s"]
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    mean_step = sum(abs(d) for d in deltas) / len(deltas)
    # lag-1 autocorrelation of price changes (momentum vs mean-reversion hint)
    if len(deltas) >= 3:
        m = sum(deltas) / len(deltas)
        num = sum((deltas[i] - m) * (deltas[i - 1] - m) for i in range(1, len(deltas)))
        den = sum((d - m) ** 2 for d in deltas) or 1.0
        autocorr = num / den
    else:
        autocorr = None
    return {
        "ticks": len(series), "span_seconds": span,
        "first_price": prices[0], "last_price": prices[-1],
        "net_change": round(prices[-1] - prices[0], 4),
        "mean_abs_tick_move": round(mean_step, 4),
        "max_price": max(prices), "min_price": min(prices),
        "lag1_autocorrelation_of_changes": (round(autocorr, 4) if autocorr is not None else None),
        "autocorr_interpretation": (
            "positive=>changes tend to persist (momentum-like)" if (autocorr or 0) > 0.1 else
            "negative=>changes tend to revert (mean-reversion-like)" if (autocorr or 0) < -0.1 else
            "near zero=>tick changes look ~unpredictable at this sampling"),
    }


def enrich_jumps_with_news(jumps: list[dict], query_for_ticker: Callable[[dict], str],
                           fetch_rss: bool = True) -> list[dict]:
    """Attach a Google News search URL + (optionally) RSS headlines per jump."""
    out = []
    for j in jumps:
        q = query_for_ticker(j)
        item = dict(j)
        item["news_search_url"] = google_news_search_url(q)
        item["news_query"] = q
        if fetch_rss:
            headlines, prov = fetch_news_rss(q)
            item["news_headlines"] = headlines
            item["news_provenance"] = {k: prov.get(k) for k in
                                       ("source_url", "retrieved_at", "http_status", "tier")}
        out.append(item)
    return out


def poll_market_once(client, ticker: str, data_dir: Path) -> dict:
    """One REST poll: fetch market, append (price, ts_s) tick, return summary."""
    ticker = str(ticker or "").strip()
    if not ticker:
        # An empty ticker must never become an API request (Priority 1,
        # empty TRACKED_TICKERS): fail loudly to the caller, which logs it.
        raise ValueError("poll_market_once called with an empty ticker; refusing to issue an invalid API request")
    m = client.get_market(ticker)
    market = m.get("market", m)
    price_raw = (market.get("last_price_dollars") or market.get("yes_bid_dollars")
                 or market.get("previous_price_dollars") or "0")
    try:
        price = float(price_raw)
    except (TypeError, ValueError):
        price = 0.0
    tick = {
        "ticker": ticker,
        "price": price,
        "yes_bid": market.get("yes_bid_dollars"),
        "yes_ask": market.get("yes_ask_dollars"),
        "volume": market.get("volume_fp"),
        "open_interest": market.get("open_interest_fp"),
        "status": market.get("status"),
        "result": market.get("result") or "",
        "title": market.get("title"),
    }
    path = series_path(Path(data_dir), ticker)
    append_tick(path, tick)
    series = read_series(path)
    return {"tick": tick, "series_path": str(path),
            "stats": price_time_statistics(series),
            "jumps": detect_jumps(series),
            "resolved": tick["result"] in ("yes", "no"),
            "resolution": tick["result"] or None}
