"""Weather markets deep-dive: official NWS forecasts, revisions, actuals,
and their relationship to Kalshi weather contract prices.

UID: weather__shef4ba2d87e9dd91a
Official source: National Weather Service api.weather.gov (no key).
For each weather event we archive: forecast issuance time, forecast value,
subsequent revisions, observed actual, and Kalshi price snapshots aligned in
event time (seconds since forecast issuance) so reaction latency is measurable.
"""
from __future__ import annotations
import json, math, urllib.request
from datetime import datetime, timezone
from core_stats__sh999739317a472127 import norm_cdf, clip

NWS = "https://api.weather.gov"

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-Research/1.0", "Accept": "application/geo+json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def forecast_for_grid(office, grid_x, grid_y):
    """NWS gridpoint forecast (official). Returns periods with getForecast."""
    url = f"{NWS}/gridpoints/{office}/{grid_x},{grid_y}/forecast"
    d = _get(url)
    return {"source_url": url, "raw": d}

def extract_temp_forecasts(forecast_json):
    """Flatten periods to [{start_time, temperature, unit, retrieved_at}]."""
    out = []
    props = forecast_json.get("raw", forecast_json).get("properties", {})
    gen = props.get("generatedAt", "")
    for p in props.get("periods", []):
        if "temperature" in p:
            out.append({"start_time": p.get("startTime"), "temperature": p.get("temperature"),
                        "unit": p.get("temperatureUnit"), "forecast_issued_at": gen})
    return out

def revision_series(snapshots):
    """snapshots: chronological list of extract_temp_forecasts outputs.
    Returns per-target-time revision path (how the forecast for a fixed hour moved)."""
    by_target = {}
    for snap in snapshots:
        for row in snap:
            by_target.setdefault(row["start_time"], []).append(
                {"issued_at": row.get("forecast_issued_at"), "temperature": row.get("temperature")})
    return by_target

def prob_threshold(forecast_mean, forecast_sd, threshold, above=True):
    """P(actual >= threshold) given forecast mean/sd (calibrate sd from past
    forecast errors in the weather archive; default 2.0F is a placeholder to be
    replaced by measured RMSE — see price-time/weather docs)."""
    p_above = 1 - norm_cdf((threshold - forecast_mean) / max(forecast_sd, 0.1))
    return clip(p_above if above else 1 - p_above, 0.001, 0.999)

def price_reaction(price_points, event_ts_iso):
    """price_points: [{ts_iso, price}] sorted. Returns reaction stats around an
    event timestamp (forecast issuance/revision/actual release): price change
    in [-300s,+300s], [+300s,+3600s], max jump magnitude + latency in seconds."""
    def P(s): return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    try: ev = P(event_ts_iso)
    except Exception: return {"error": "bad event ts"}
    pts = sorted(price_points, key=lambda x: x["ts_iso"])
    def price_at(offset_s):
        target = ev.timestamp() + offset_s
        best = None
        for p in pts:
            if P(p["ts_iso"]).timestamp() <= target: best = p["price"]
            else: break
        return best
    base = price_at(0)
    if base is None: return {"error": "no price before event"}
    out = {"event_ts": event_ts_iso, "price_at_event": base}
    for label, off in [("plus_60s", 60), ("plus_300s", 300), ("plus_3600s", 3600)]:
        v = price_at(off)
        out[label] = None if v is None else round(v - base, 4)
    # latency to first |jump|>=0.10 after event
    prev = None; lat = None
    for p in pts:
        ts = P(p["ts_iso"]).timestamp()
        if prev is not None and ts >= ev.timestamp() and abs(p["price"] - prev) >= 0.10:
            lat = int(ts - ev.timestamp()); break
        if ts <= ev.timestamp() + 86400: prev = p["price"]
    out["seconds_to_first_10c_jump_after_event"] = lat
    return out

def weather_event_record(city, metric, threshold, direction, forecast_mean, forecast_sd,
                         kalshi_ticker, kalshi_price, retrieved_at):
    p = prob_threshold(forecast_mean, forecast_sd, threshold, above=(direction == "above"))
    edge = p - kalshi_price if kalshi_price is not None else None
    return {"city": city, "metric": metric, "threshold": threshold, "direction": direction,
            "forecast_mean": forecast_mean, "forecast_sd": forecast_sd, "model_p": round(p, 4),
            "kalshi_ticker": kalshi_ticker, "kalshi_price": kalshi_price,
            "edge_vs_market": None if edge is None else round(edge, 4), "retrieved_at": retrieved_at,
            "notes": "Weather edge must also pass G01 freshness (revision time) and G04 agreement "
                     "with an independent source (e.g. second model/ECMWF via NWS 'forecastHourly')."}
