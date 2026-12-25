"""Weather markets deep-dive: NWS forecasts vs actuals vs Kalshi prices.

Tracked relationships (per market/city):
- forecast high (issue time t0) vs forecast revisions (Δ per hour)
- forecast vs observed actual (NWS station observations after the fact)
- revisions/actual surprises vs Kalshi yes-price moves (price-time data)
Sources: api.weather.gov (NWS public JSON, no key). In locked sandboxes this
feed is unreachable; the pipeline logs it and continues (see LIMITATIONS).
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

from .feeds import fetch_json, UA


def nws_forecast(lat: float, lon: float) -> dict:
    pts = fetch_json(f"https://api.weather.gov/points/{lat:.4f},{lon:.4f}")
    forecast_url = pts["data"]["properties"]["forecast"]
    fc = fetch_json(forecast_url)
    periods = fc["data"]["properties"]["periods"]
    return {"source_url": forecast_url, "fetched_at": fc["fetched_at"],
            "sha256": fc["sha256"], "periods": periods,
            "generated_at": fc["data"]["properties"].get("generatedAt")}


def nws_observations(station_id: str, limit=50) -> dict:
    url = (f"https://api.weather.gov/stations/{station_id}/observations"
           f"?limit={limit}")
    return fetch_json(url)


def forecast_revisions(snapshots: list) -> list:
    """snapshots: [{fetched_at, periods:[{startTime,name,temperature,temperatureUnit}]}]
    Align by period name; report temperature change between consecutive issues."""
    revs = []
    by_name = {}
    for snap in snapshots:
        for p in snap.get("periods", []):
            key = p.get("name") or p.get("startTime")
            temp = p.get("temperature")
            if key in by_name and temp is not None and by_name[key][0] is not None:
                prev_temp, prev_ts = by_name[key]
                revs.append({"period": key, "from_temp": prev_temp, "to_temp": temp,
                             "delta": temp - prev_temp,
                             "from_ts": prev_ts, "to_ts": snap["fetched_at"],
                             "revision_per_hour": (temp - prev_temp) /
                             max((snap["fetched_at"] - prev_ts) / 3600, 0.01)})
            by_name[key] = (temp, snap["fetched_at"])
    return revs


def observed_high(observations: dict, date_iso: str):
    """Max observed temperatureF on a date from NWS observations payload."""
    vals = []
    for f in observations.get("features", []):
        props = f.get("properties", {})
        ts = props.get("timestamp", "")
        if ts[:10] == date_iso:
            t = ((props.get("temperature") or {}).get("value"))
            if t is not None:
                vals.append(t * 9 / 5 + 32)  # NWS reports Celsius
    return max(vals) if vals else None


def weather_price_impact(forecast_revisions_list, price_ticks):
    """Join revision timestamps to Kalshi yes-price ticks; compute price
    change in the 60 minutes after each revision >= 2°F."""
    impacts = []
    for rev in forecast_revisions_list:
        if abs(rev.get("delta", 0)) < 2:
            continue
        before = [t for t in price_ticks if t["ts"] <= rev["to_ts"]]
        after = [t for t in price_ticks if rev["to_ts"] < t["ts"] <= rev["to_ts"] + 3600]
        if before and after and before[-1].get("yes_last") is not None and after[-1].get("yes_last") is not None:
            impacts.append({**rev, "price_change_1h": after[-1]["yes_last"] - before[-1]["yes_last"]})
    return impacts
