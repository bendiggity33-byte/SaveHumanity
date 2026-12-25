"""Weather-market research: forecast vs actual vs price.

For Kalshi weather tickers: pull Open-Meteo forecasts (no key required) for
the contract's location series, log every forecast REVISION with timestamp,
then compare against observed actuals (Open-Meteo archive) and against the
contract price path. The report section quantifies: (a) forecast error at
issue, (b) price reaction per revision, (c) settled outcome vs forecast.
Failures are logged and the weather lane continues independently.
"""
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import core_config_sh2f3f3f38fcdcc938f as C


def _get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-SH2 weather research"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_forecast(lat, lon, days=3):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "temperature_unit": "fahrenheit", "precipitation_unit": "inch", "forecast_days": days,
        "timezone": "UTC"})
    return _get_json(f"{C.OPEN_METEO_FORECAST}?{q}")


def fetch_actuals(lat, lon, date_iso):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "start_date": date_iso, "end_date": date_iso,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "temperature_unit": "fahrenheit", "precipitation_unit": "inch", "timezone": "UTC"})
    return _get_json(f"{C.OPEN_METEO_ARCHIVE}?{q}")


def revision_delta(prev_daily, new_daily) -> dict:
    """How much the forecast moved between two pulls (the price-relevant signal)."""
    def series(d, k):
        return ((d or {}).get("daily") or {}).get(k) or []
    out = {}
    for k in ("temperature_2m_max", "precipitation_sum"):
        a, b = series(prev_daily, k), series(new_daily, k)
        diffs = [round(y - x, 3) for x, y in zip(a, b) if x is not None and y is not None]
        out[k] = {"old": a[:1], "new": b[:1], "revision_deltas": diffs}
    out["revised_at"] = datetime.now(timezone.utc).isoformat()
    return out


def weather_gate_note(forecast_ok: bool, revision_stability: float | None) -> str:
    if not forecast_ok:
        return "forecast feed unavailable; weather lane is research-only this cycle"
    if revision_stability is not None and abs(revision_stability) > 5:
        return "large forecast revision (>5F/0.5in equivalent) - expect price jump; widen caution"
    return "forecast stable across revisions"
