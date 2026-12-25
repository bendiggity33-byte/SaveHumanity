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
