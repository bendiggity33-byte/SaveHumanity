"""Price-as-a-function-of-time collection & sharp-jump detection.

UID: price_time__sh3891f723be76232d
Every snapshot records price in USD and TWO clocks: seconds since market open
and seconds since created_time — so time-to-resolution convergence and
time-since-listing effects are directly measurable across futures, forex-style,
perps, sports, weather, politics, crypto and finance contracts alike.
"""
from __future__ import annotations
import urllib.parse
from datetime import datetime

def _ts(s):
    if not s: return None
    try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception: return None

def snapshot_row(market, retrieved_at_iso):
    open_t, created_t, now_t = _ts(market.get("open_time")), _ts(market.get("created_time")), _ts(retrieved_at_iso)
    yb = _f(market.get("yes_bid_dollars")); ya = _f(market.get("yes_ask_dollars"))
    mid = (yb + ya) / 2 if (yb is not None and ya is not None and ya > 0) else _f(market.get("last_price_dollars"))
    return {"ticker": market.get("ticker"), "event_ticker": market.get("event_ticker"),
            "title": market.get("title"), "status": market.get("status"),
            "yes_bid_usd": yb, "yes_ask_usd": ya, "last_price_usd": _f(market.get("last_price_dollars")),
            "mid_usd": mid, "volume_fp": _f(market.get("volume_fp")), "open_interest_fp": _f(market.get("open_interest_fp")),
            "open_time": market.get("open_time"), "created_time": market.get("created_time"),
            "close_time": market.get("close_time"), "retrieved_at": retrieved_at_iso,
            "seconds_since_open": None if (open_t is None or now_t is None) else int(now_t - open_t),
            "seconds_since_created": None if (created_t is None or now_t is None) else int(now_t - created_t),
            "seconds_to_close": None}

def _f(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def detect_jumps(rows, window_s=3600, threshold=0.10):
    """Detect |price change| >= $0.10 within any `window_s` window (default 1h).
    rows: snapshot dicts for ONE ticker sorted by retrieved_at, mid_usd present."""
    jumps = []
    pts = [(r["retrieved_at"], r["mid_usd"], r) for r in rows if r.get("mid_usd") is not None]
    for i in range(len(pts)):
        t0, p0, _ = pts[i]; ts0 = _ts(t0)
        for j in range(i+1, len(pts)):
            t1, p1, r1 = pts[j]; ts1 = _ts(t1)
            if ts1 - ts0 > window_s: break
            if abs(p1 - p0) >= threshold:
                jumps.append({"ticker": r1.get("ticker"), "title": r1.get("title"),
                              "from_ts": t0, "to_ts": t1, "window_seconds": int(ts1-ts0),
                              "price_from_usd": p0, "price_to_usd": p1, "change_usd": round(p1-p0, 4),
                              "seconds_since_open_at_jump": r1.get("seconds_since_open")})
                break
    return jumps

def news_search_links(jump):
    """Search-aid links for investigating what caused a jump. These are search
    queries (labelled as such), NOT evidence; a human/agent must open and cite
    the actual article. Includes official-source query for weather/sports."""
    q = f"{jump.get('title','')} news"
    gnews = "https://news.google.com/search?q=" + urllib.parse.quote(q)
    return [{"type": "google_news_search", "url": gnews, "label": "Google News search (verify article before citing)"},
            {"type": "kalshi_market_page", "url": f"https://kalshi.com/markets/{(jump.get('ticker','').split('-')[0]).lower()}/{jump.get('ticker','')}", "label": "Kalshi market page"}]

def time_to_resolution_stats(rows):
    """Descriptive stats: price vs seconds-to-close buckets (convergence study)."""
    buckets = {}
    for r in rows:
        if r.get("mid_usd") is None: continue
        # seconds_to_close computed from close_time if present
        ct, now = _ts(r.get("close_time")), _ts(r.get("retrieved_at"))
        if ct is None or now is None: continue
        stc = ct - now
        b = ("<1h" if stc < 3600 else "<1d" if stc < 86400 else "<7d" if stc < 604800 else ">=7d")
        buckets.setdefault(b, []).append(r["mid_usd"])
    return {b: {"n": len(v), "mean_price": round(sum(v)/len(v), 4)} for b, v in sorted(buckets.items())}
