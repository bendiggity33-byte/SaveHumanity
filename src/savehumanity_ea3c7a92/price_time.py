"""Time-and-price analysis: ticks (price USD, time in seconds), sharp moves
>= $0.10, time-to-close vs price, and news-link flagging (never hallucinated:
a move without a verified source URL is flagged NEWS_LINK_REQUIRED)."""
from __future__ import annotations
import math
from .config import SHARP_MOVE_USD

def _corr(xs, ys):
    n = min(len(xs), len(ys))
    if n < 3: return 0.0
    xs, ys = xs[:n], ys[:n]; mx = sum(xs)/n; my = sum(ys)/n
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    vx = sum((x-mx)**2 for x in xs); vy = sum((y-my)**2 for y in ys)
    return cov/math.sqrt(vx*vy) if vx and vy else 0.0

def analyze_ticks(ticks: list[dict]) -> dict:
    """ticks: {ticker, ts_utc (iso), seconds_to_close (float), price_usd (float),
    bid, ask, news_url(optional verified), news_headline(optional)}"""
    by = {}
    for t in ticks: by.setdefault(t["ticker"], []).append(t)
    moves = []; series_stats = []
    for ticker, ts in by.items():
        ts = sorted(ts, key=lambda x: x.get("ts_utc",""))
        prices = [float(t["price_usd"]) for t in ts]
        secs = [float(t.get("seconds_to_close", 0)) for t in ts]
        for a, b in zip(ts, ts[1:]):
            delta = float(b["price_usd"]) - float(a["price_usd"])
            if abs(delta) >= SHARP_MOVE_USD:
                moves.append({"ticker": ticker, "from_ts": a.get("ts_utc"), "to_ts": b.get("ts_utc"),
                              "from_price": float(a["price_usd"]), "to_price": float(b["price_usd"]),
                              "delta_usd": round(delta,4),
                              "seconds_between": round((float(b.get("seconds_to_close",0))-float(a.get("seconds_to_close",0)))*-1,1) if False else None,
                              "news_url": b.get("news_url") or "",
                              "news_headline": b.get("news_headline") or "",
                              "news_status": "VERIFIED_LINK" if b.get("news_url") else "NEWS_LINK_REQUIRED",
                              "note": ">= $0.10 sharp move. Attach a verified news URL; never invent one."})
        series_stats.append({"ticker": ticker, "n_ticks": len(ts),
                             "first_price": prices[0] if prices else None, "last_price": prices[-1] if prices else None,
                             "range_usd": round(max(prices)-min(prices),4) if prices else 0,
                             "corr_seconds_to_close_vs_price": round(_corr(secs, prices),4),
                             "volatility_sd": round(math.sqrt(sum((p-sum(prices)/len(prices))**2 for p in prices)/len(prices)),4) if prices else 0})
    return {"sharp_moves_ge_0_10": moves, "series": series_stats, "threshold_usd": SHARP_MOVE_USD}
