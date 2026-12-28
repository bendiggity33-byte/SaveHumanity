"""NOAA National Weather Service collector (official, no key).

Flow per NWS docs (https://www.weather.gov/documentation/services-web-api):
  GET https://api.weather.gov/points/{lat},{lon}  -> grid office + forecast URLs
  GET {forecastHourly}                            -> hourly periods
A descriptive User-Agent is REQUIRED (generic/missing UA is 403'd).
We store every forecast revision and diff temperature/PoP between issues —
forecast revisions are exactly what we test against Kalshi weather prices.
"""
from __future__ import annotations

from .http_client import CollectorError, fetch_json
from .provenance import Provenance

POINTS = "https://api.weather.gov/points/{lat:.4f},{lon:.4f}"
OBSERVATIONS = "https://api.weather.gov/stations/{station}/observations?limit=500"


def fetch_hourly_forecast(lat: float, lon: float) -> tuple[list[dict], Provenance]:
    url = POINTS.format(lat=lat, lon=lon)
    payload, prov = fetch_json(url)
    props = payload.get("properties", {})
    hourly_url = props.get("forecastHourly")
    if not hourly_url:
        raise CollectorError(f"NWS /points response missing forecastHourly for {lat},{lon}")
    fc, prov2 = fetch_json(hourly_url)
    periods = (fc.get("properties") or {}).get("periods", [])
    if not periods:
        raise CollectorError("NWS hourly forecast returned no periods")
    rows = [{
        "start_iso": p.get("startTime"), "temperature_f": p.get("temperature"),
        "temp_unit": p.get("temperatureUnit"),
        "pop_pct": (p.get("probabilityOfPrecipitation") or {}).get("value"),
        "wind_mph": (p.get("windSpeed") or ""),
        "short_forecast": p.get("shortForecast"),
    } for p in periods]
    return rows, prov2


def fetch_station_observations(station_id: str) -> tuple[list[dict], Provenance]:
    """Recent station observations (NWS keeps ~7 days), °C converted to °F.

    Returns rows {timestamp_iso, temperature_f} sorted by time, following
    pagination.next up to 3 pages. Used for IMP-06 forecast-error
    calibration: observed daily extremes vs forecast daily extremes."""
    url = OBSERVATIONS.format(station=station_id)
    rows: list[dict] = []
    prov = None
    for _page in range(3):
        if not url:
            break
        payload, prov = fetch_json(url)
        for f in payload.get("features", []) or []:
            p = f.get("properties", {}) or {}
            t = (p.get("temperature") or {}).get("value")
            ts = p.get("timestamp")
            if ts is None or t is None:
                continue
            rows.append({"timestamp_iso": ts,
                         "temperature_f": round(float(t) * 9.0 / 5.0 + 32.0, 1)})
        url = ((payload.get("pagination") or {}).get("next") or "")
    rows.sort(key=lambda r: r["timestamp_iso"])
    return rows, prov


def diff_revisions(old: list[dict], new: list[dict]) -> list[dict]:
    """Per-hourpoint temperature / PoP revisions between two forecast issues."""
    def idx(rows: list[dict]) -> dict[str, dict]:
        return {r["start_iso"]: r for r in rows if r.get("start_iso")}
    o, n = idx(old), idx(new)
    out = []
    for t in sorted(set(o) & set(n)):
        dt = (n[t].get("temperature_f") or 0) - (o[t].get("temperature_f") or 0)
        dp = ((n[t].get("pop_pct") or 0) - (o[t].get("pop_pct") or 0))
        if dt or dp:
            out.append({"start_iso": t, "temp_revision_f": dt, "pop_revision_pct": dp})
    return out
