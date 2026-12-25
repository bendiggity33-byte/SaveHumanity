# file-uid: 330019273afd99fe (over content excluding this line; see FILE_IDENTIFIERS.json)
"""NWS (official) forecast enrichment for Kalshi weather markets.

Source: National Weather Service api.weather.gov (official U.S. government).
For each verified Kalshi series station we pull the hourly forecast grid and
take today's forecast high (deg F). Station coordinates are approximate
(VERIFY_BEFORE_OPERATIONAL_USE, same convention as arena coordinates) and the
settlement source named in live Kalshi market rules must still be confirmed
per contract before any demo execution — forecasts here are model inputs.

Revision accumulation: every fetch appends {ts_epoch, series, forecast_high_F}
to data/live/weather_revisions.jsonl so weather.revision_price_analysis can
measure forecast-revision -> price transmission over time.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .sports_data import fetch_bytes
from .utils import now_iso

NWS_HEADERS = {"User-Agent": "SaveHumanityResearch/1.0 (contact: research@example.invalid)",
               "Accept": "application/geo+json"}

# series -> (label, lat, lon, station_note). Coordinates approximate — verify.
STATIONS = {
    "KXHIGHNY": ("New York City (CLINYC Central Park)", 40.7789, -73.9692),
    "KXHIGHCHI": ("Chicago (CLIMDW Midway)", 41.7868, -87.7522),
    "KXHIGHLAX": ("Los Angeles (CLILAX)", 33.9425, -118.4081),
    "KXHIGHAUS": ("Austin (CLIAUS Bergstrom)", 30.1945, -97.6700),
    "KXHIGHDEN": ("Denver (CLIDEN)", 39.8561, -104.6737),
    "KXHIGHPHIL": ("Philadelphia (CLIPHL)", 39.8744, -75.2424),
    "KXHIGHMIA": ("Miami (verify station in rules)", 25.7959, -80.2870),
}


def _get_json(url: str, timeout: int = 20) -> dict:
    body, _status = fetch_bytes(url, timeout=timeout, headers=NWS_HEADERS)
    return json.loads(body.decode("utf-8"))


def fetch_forecast_high(series: str, fetcher=_get_json) -> float | None:
    """Today's forecast high (F) for a series station via NWS hourly forecast."""
    if series not in STATIONS:
        return None
    _label, lat, lon = STATIONS[series]
    points = fetcher(f"https://api.weather.gov/points/{lat},{lon}")
    hourly_url = (points.get("properties") or {}).get("forecastHourly")
    if not hourly_url:
        return None
    hourly = fetcher(hourly_url)
    periods = (hourly.get("properties") or {}).get("periods") or []
    temps = []
    for p in periods[:36]:
        t = p.get("temperature")
        if t is None:
            continue
        unit = str(p.get("temperatureUnit") or "F").upper()
        temps.append(float(t) * 9 / 5 + 32 if unit == "C" else float(t))
    return round(max(temps), 1) if temps else None


def accumulate_revision(series: str, forecast_high_F: float, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"ts_epoch": int(time.time()), "ts_iso": now_iso(), "series": series,
           "forecast_high_F": forecast_high_F, "source": "api.weather.gov"}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec


def load_revisions(path: Path, series: str) -> list[dict]:
    out = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("series") == series:
                    out.append({"ts_epoch": r["ts_epoch"], "forecast_high_F": r["forecast_high_F"]})
    return sorted(out, key=lambda r: r["ts_epoch"])


def parse_strike(ticker: str) -> tuple[float, str] | None:
    """Kalshi strike suffix: T55 = above 55 (open-ended), B88.5 = bracket (skipped)."""
    if not ticker:
        return None
    m = re.search(r"-T(\d+(?:\.\d+)?)$", ticker)
    if m:
        return float(m.group(1)), "above"
    return None


def build_weather_markets(markets: list[dict], forecasts: dict[str, float],
                          revisions_by_series: dict[str, list[dict]]) -> list[dict]:
    """Kalshi weather markets + NWS forecasts -> pipeline weather_markets entries.
    Only T-strike (above) markets with a forecast are emitted; brackets skipped."""
    out = []
    for m in markets:
        ticker = m.get("ticker") or ""
        series = m.get("series_ticker") or ticker.split("-")[0]
        parsed = parse_strike(ticker)
        if not parsed or series not in forecasts:
            continue
        strike, kind = parsed
        price = None
        for k in ("yes_bid_dollars", "last_price_dollars"):
            if m.get(k) is not None:
                try:
                    price = float(m[k]); break
                except (TypeError, ValueError):
                    pass
        if price is None:
            continue
        label = STATIONS.get(series, (series, 0, 0))[0]
        out.append({
            "ticker": ticker, "series": series,
            "station": f"{label} — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules",
            "strike_F": strike, "strike_kind": kind, "market_price_usd": price,
            "forecast_sd_F": 3.0,
            "forecast_revisions": revisions_by_series.get(series, []),
            "forecast_high_F": forecasts[series],
            "tip_iso": str(m.get("expiration_time") or ""),
        })
    return out
