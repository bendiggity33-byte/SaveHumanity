"""Weather markets: NWS (api.weather.gov, official) forecast vs Kalshi price.
Forecast revisions are stored; analysis correlates price changes with revision size."""
from __future__ import annotations
import sqlite3, time
from .http_util import fetch_json
from .db import jdump

CITIES = {  # Kalshi weather city series examples -> coords (Central Park etc.); verify station in market rules
 "KXHIGHNY": ("New York", 40.7789, -73.9679), "KXHIGHCHI": ("Chicago", 41.837, -87.620),
 "KXHIGHDEN": ("Denver", 39.856, -104.673), "KXHIGHMIA": ("Miami", 25.795, -80.287),
 "KXHIGHLA": ("Los Angeles", 33.942, -118.408), "KXHIGHDAL": ("Dallas", 32.896, -97.038),
}

def fetch_nws_forecast(lat: float, lon: float) -> dict:
    pts, m1 = fetch_json(f"https://api.weather.gov/points/{lat},{lon}", headers={"Accept": "application/geo+json"})
    if not pts: return {"ok": False, "meta": m1, "periods": []}
    furl = (((pts.get("properties") or {}).get("forecast")) or "")
    fc, m2 = fetch_json(furl)
    periods = (((fc or {}).get("properties") or {}).get("periods") or []) if fc else []
    return {"ok": bool(periods), "periods": periods, "forecast_url": furl, "meta": m2}

def record_forecasts(c: sqlite3.Connection, series_ticker: str) -> dict:
    if series_ticker not in CITIES: return {"ok": False, "error": "unknown series"}
    city, lat, lon = CITIES[series_ticker]
    r = fetch_nws_forecast(lat, lon)
    highs = []
    for p in r.get("periods", []):
        if p.get("isDaytime"):
            highs.append(p.get("temperature")); break
    if highs and highs[0] is not None:
        c.execute("INSERT INTO forecasts(ts_epoch,city,series_ticker,forecast_high_f,source,raw) VALUES(?,?,?,?,?,?)",
                  (time.time(), city, series_ticker, float(highs[0]), r.get("forecast_url",""), jdump(r.get("periods",[])[:2])))
        c.commit()
    return {"ok": r["ok"], "city": city, "forecast_high_f": highs[0] if highs else None, "meta": r.get("meta")}

def bucket_probs_normal(forecast_high_f: float, sd_f: float = 3.0, buckets: list[tuple] | None = None) -> dict:
    """Normal approx for daily high vs forecast. buckets: [(label, lo, hi)] inclusive-ish."""
    from .simulation import norm_cdf
    if buckets is None:
        buckets = [("<70°F", -999, 70), ("70-74°F", 70, 75), ("75-79°F", 75, 80), ("80-84°F", 80, 85), ("85°F+", 85, 999)]
    out = {}
    for label, lo, hi in buckets:
        out[label] = max(0.0, norm_cdf((hi - forecast_high_f)/sd_f) - norm_cdf((lo - forecast_high_f)/sd_f))
    s = sum(out.values()) or 1.0
    return {k: v/s for k, v in out.items()}
