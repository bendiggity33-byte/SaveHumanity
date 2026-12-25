"""timeprice — the relationship between time and price.

Analytics per market and per event type:
  - drift (cents/hour) and realized volatility (cents/sqrt-hour)
  - autocorrelation of price changes + AR(1) half-life of mean reversion
  - jump frequency (>= $0.10) and jump size distribution
  - distance-to-settlement vs price (how prices converge in the final hours)
Purpose (per the research brief): uncover how price evolves as a function of
time for futures, forex-like contracts, perps, sports, weather, crypto.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Dict, List


def market_stats(series: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Stats for ONE market's (t_s, price_c) series."""
    pts = sorted(((int(r["t_s"]), int(r["price_c"])) for r in series), key=lambda x: x[0])
    n = len(pts)
    if n < 2:
        return {"n": n, "enough": False}
    t0, t1 = pts[0][0], pts[-1][0]
    dur_s = max(1, t1 - t0)
    p0, p1 = pts[0][1], pts[-1][1]
    changes = [pts[i + 1][1] - pts[i][1] for i in range(n - 1)]
    dts = [max(1, pts[i + 1][0] - pts[i][0]) for i in range(n - 1)]
    mu = sum(changes) / len(changes)
    var = sum((c - mu) ** 2 for c in changes) / max(1, len(changes) - 1)
    sd = math.sqrt(max(0.0, var))
    # volatility normalized to cents per sqrt(hour): scale each change by
    # sqrt(3600/dt)
    vol_scaled = [c / math.sqrt(dt / 3600.0) for c, dt in zip(changes, dts) if dt > 0]
    vol_mu = sum(vol_scaled) / len(vol_scaled) if vol_scaled else 0.0
    vol_var = sum((v - vol_mu) ** 2 for v in vol_scaled) / max(1, len(vol_scaled) - 1)
    realized_vol = math.sqrt(max(0.0, vol_var))
    # AR(1) on changes -> mean-reversion half-life in seconds
    ar1, half_life_s = 0.0, None
    if len(changes) >= 4:
        mu_c = mu
        num = sum((changes[i] - mu_c) * (changes[i + 1] - mu_c) for i in range(len(changes) - 1))
        den = sum((c - mu_c) ** 2 for c in changes)
        if den > 0:
            ar1 = num / den
            if 0 < ar1 < 1:
                mean_dt = sum(dts) / len(dts)
                half_life_s = round(-mean_dt / math.log(1 - ar1), 1)
    jumps = [c for c in changes if abs(c) >= 10]
    return {
        "n": n, "enough": True, "duration_s": dur_s, "duration_h": round(dur_s / 3600.0, 2),
        "start_price_c": p0, "end_price_c": p1,
        "drift_c_per_h": round((p1 - p0) / (dur_s / 3600.0), 3),
        "realized_vol_c_per_sqrth": round(realized_vol, 3),
        "change_mean_c": round(mu, 3), "change_sd_c": round(sd, 3),
        "ar1": round(ar1, 3), "mean_reversion_half_life_s": half_life_s,
        "n_jumps_ge_10c": len(jumps),
        "max_abs_change_c": max((abs(c) for c in changes), default=0),
    }


def aggregate_by_event_type(series: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    by_market: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    meta: Dict[str, str] = {}
    for r in series:
        by_market[r["ticker"]].append(r)
        meta[r["ticker"]] = r.get("event_type", "unknown")
    by_type: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for t, rows in by_market.items():
        st = market_stats(rows)
        st["ticker"] = t
        by_type[meta[t]].append(st)
    out = {}
    for etype, stats in by_type.items():
        enough = [s for s in stats if s.get("enough")]
        if not enough:
            out[etype] = {"n_markets": len(stats), "enough": False}
            continue
        out[etype] = {
            "n_markets": len(stats), "n_enough": len(enough), "enough": True,
            "mean_abs_drift_c_per_h": round(
                sum(abs(s["drift_c_per_h"]) for s in enough) / len(enough), 3),
            "mean_realized_vol": round(
                sum(s["realized_vol_c_per_sqrth"] for s in enough) / len(enough), 3),
            "mean_jumps": round(sum(s["n_jumps_ge_10c"] for s in enough) / len(enough), 2),
            "mean_half_life_s": (lambda hl: round(sum(hl) / len(hl), 1) if hl else None)(
                [s["mean_reversion_half_life_s"] for s in enough
                 if s.get("mean_reversion_half_life_s")]),
            "markets": sorted(enough, key=lambda s: -abs(s["drift_c_per_h"]))[:12],
        }
    return out


def convergence_study(series: List[Dict[str, Any]],
                      close_times: Dict[str, int]) -> List[Dict[str, Any]]:
    """Price vs time-to-settlement: average |price-100/0| in final buckets.
    Shows how the market converges as resolution approaches."""
    buckets = defaultdict(list)
    for r in series:
        ct = close_times.get(r["ticker"])
        if not ct:
            continue
        dt_h = (ct - int(r["t_s"])) / 3600.0
        if dt_h < 0:
            continue
        b = (">12h" if dt_h > 12 else "6-12h" if dt_h > 6 else "3-6h" if dt_h > 3
             else "1-3h" if dt_h > 1 else "0-1h")
        buckets[b].append(r["price_c"])
    order = ["0-1h", "1-3h", "3-6h", "6-12h", ">12h"]
    out = []
    for b in order:
        pxs = buckets.get(b, [])
        if not pxs:
            continue
        mu = sum(pxs) / len(pxs)
        out.append({"bucket_h_to_settlement": b, "n": len(pxs),
                    "mean_price_c": round(mu, 1),
                    "mean_distance_from_extremes_c": round(
                        sum(min(p, 100 - p) for p in pxs) / len(pxs), 2)})
    return out
