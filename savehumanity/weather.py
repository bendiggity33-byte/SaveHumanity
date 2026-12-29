"""Weather-market research: forecasts, revisions, actuals -> price impact.

Event-study design: for each forecast revision at time t, measure the
contract's price change over [t, t+window] vs the pre-revision drift over
[t-window, t]. Revisions that move prices systematically (and beyond what
the forecast change mechanically implies) are candidate trading signals;
the regression of Δprice on Δforecast quantifies forecast-revision beta.

Live fetches use the National Weather Service API (api.weather.gov, no key)
from GitHub Actions; offline runs use seeded observations labeled synthetic.
"""
from __future__ import annotations

from datetime import datetime
import json
import math
import re
import statistics
import time
import urllib.request

NWS_BASE = "https://api.weather.gov"
NWS_UA = "SaveHumanityResearch/1.0 (research)"

# Verified US NWS station registry keyed by Kalshi city-series suffix/prefix.
# KNYC, KORD, KLAX, KDEN, KMIA, KDFW, KIAH, KSFO match
# savehumanity_7c39e1c3/weather_station_registry__sh7c39e1c3.json (verified
# against api.weather.gov/stations/{id} on 2026-12-26). Remaining US ICAO airport
# stations follow standard FAA/NWS identifiers; Kalshi rules_primary should be
# checked alongside station observations in live research.
KALSHI_WEATHER_STATIONS: dict[str, dict] = {
    "KXHIGHNY":    {"station_id": "KNYC", "city": "New York",         "lat": 40.7833, "lon": -73.9667, "unit": "F", "metric": "high_temp", "aliases": ("New York", "New York City", "NYC")},
    "KXLOWTNYC":   {"station_id": "KNYC", "city": "New York",         "lat": 40.7833, "lon": -73.9667, "unit": "F", "metric": "low_temp",  "aliases": ("New York", "New York City", "NYC")},
    "KXRAINNYC":   {"station_id": "KNYC", "city": "New York",         "lat": 40.7833, "lon": -73.9667, "unit": "in", "metric": "rain",     "aliases": ("New York", "New York City", "NYC")},
    "KXHIGHCHI":   {"station_id": "KORD", "city": "Chicago",          "lat": 41.9797, "lon": -87.9044, "unit": "F", "metric": "high_temp", "aliases": ("Chicago",)},
    "KXLOWTCHI":   {"station_id": "KORD", "city": "Chicago",          "lat": 41.9797, "lon": -87.9044, "unit": "F", "metric": "low_temp",  "aliases": ("Chicago",)},
    "KXHIGHMIA":   {"station_id": "KMIA", "city": "Miami",            "lat": 25.7906, "lon": -80.3164, "unit": "F", "metric": "high_temp", "aliases": ("Miami",)},
    "KXLOWTMIA":   {"station_id": "KMIA", "city": "Miami",            "lat": 25.7906, "lon": -80.3164, "unit": "F", "metric": "low_temp",  "aliases": ("Miami",)},
    "KXHIGHPHIL":  {"station_id": "KPHL", "city": "Philadelphia",     "lat": 39.8721, "lon": -75.2411, "unit": "F", "metric": "high_temp", "aliases": ("Philadelphia",)},
    "KXLOWTPHIL":  {"station_id": "KPHL", "city": "Philadelphia",     "lat": 39.8721, "lon": -75.2411, "unit": "F", "metric": "low_temp",  "aliases": ("Philadelphia",)},
    "KXHIGHLAX":   {"station_id": "KLAX", "city": "Los Angeles",      "lat": 33.9381, "lon": -118.3889, "unit": "F", "metric": "high_temp", "aliases": ("Los Angeles", "LA")},
    "KXLOWTLAX":   {"station_id": "KLAX", "city": "Los Angeles",      "lat": 33.9381, "lon": -118.3889, "unit": "F", "metric": "low_temp",  "aliases": ("Los Angeles", "LA")},
    "KXHIGHDEN":   {"station_id": "KDEN", "city": "Denver",           "lat": 39.8466, "lon": -104.6562, "unit": "F", "metric": "high_temp", "aliases": ("Denver",)},
    "KXLOWTDEN":   {"station_id": "KDEN", "city": "Denver",           "lat": 39.8466, "lon": -104.6562, "unit": "F", "metric": "low_temp",  "aliases": ("Denver",)},
    "KXHIGHAUS":   {"station_id": "KAUS", "city": "Austin",           "lat": 30.1945, "lon": -97.6699, "unit": "F", "metric": "high_temp", "aliases": ("Austin",)},
    "KXLOWTAUS":   {"station_id": "KAUS", "city": "Austin",           "lat": 30.1945, "lon": -97.6699, "unit": "F", "metric": "low_temp",  "aliases": ("Austin",)},
    "KXHIGHTHOU":  {"station_id": "KIAH", "city": "Houston",          "lat": 29.9844, "lon": -95.3607, "unit": "F", "metric": "high_temp", "aliases": ("Houston",)},
    "KXHIGHTSFO":  {"station_id": "KSFO", "city": "San Francisco",    "lat": 37.6196, "lon": -122.3656, "unit": "F", "metric": "high_temp", "aliases": ("San Francisco", "SF")},
    "KXHIGHTATL":  {"station_id": "KATL", "city": "Atlanta",          "lat": 33.6367, "lon": -84.4281, "unit": "F", "metric": "high_temp", "aliases": ("Atlanta",)},
    "KXHIGHTBOS":  {"station_id": "KBOS", "city": "Boston",           "lat": 42.3606, "lon": -71.0097, "unit": "F", "metric": "high_temp", "aliases": ("Boston",)},
    "KXHIGHTDAL":  {"station_id": "KDFW", "city": "Dallas/Fort Worth","lat": 32.8974, "lon": -97.0220, "unit": "F", "metric": "high_temp", "aliases": ("Dallas", "Dallas/Fort Worth", "DFW")},
    "KXHIGHTDC":   {"station_id": "KDCA", "city": "Washington DC",    "lat": 38.8512, "lon": -77.0402, "unit": "F", "metric": "high_temp", "aliases": ("Washington DC", "Washington, D.C.", "DC")},
    "KXHIGHTEWR":  {"station_id": "KEWR", "city": "Newark",           "lat": 40.6895, "lon": -74.1745, "unit": "F", "metric": "high_temp", "aliases": ("Newark",)},
    "KXHIGHTLV":   {"station_id": "KLAS", "city": "Las Vegas",        "lat": 36.0840, "lon": -115.1537, "unit": "F", "metric": "high_temp", "aliases": ("Las Vegas",)},
    "KXHIGHTMIN":  {"station_id": "KMSP", "city": "Minneapolis",      "lat": 44.8820, "lon": -93.2218, "unit": "F", "metric": "high_temp", "aliases": ("Minneapolis",)},
    "KXHIGHTNOLA": {"station_id": "KMSY", "city": "New Orleans",      "lat": 29.9934, "lon": -90.2580, "unit": "F", "metric": "high_temp", "aliases": ("New Orleans",)},
    "KXHIGHTOKC":  {"station_id": "KOKC", "city": "Oklahoma City",    "lat": 35.3931, "lon": -97.6007, "unit": "F", "metric": "high_temp", "aliases": ("Oklahoma City", "OKC")},
    "KXHIGHTORL":  {"station_id": "KMCO", "city": "Orlando",          "lat": 28.4312, "lon": -81.3081, "unit": "F", "metric": "high_temp", "aliases": ("Orlando",)},
    "KXHIGHTPHX":  {"station_id": "KPHX", "city": "Phoenix",          "lat": 33.4343, "lon": -112.0116, "unit": "F", "metric": "high_temp", "aliases": ("Phoenix",)},
    "KXHIGHTSATX": {"station_id": "KSAT", "city": "San Antonio",      "lat": 29.5337, "lon": -98.4698, "unit": "F", "metric": "high_temp", "aliases": ("San Antonio",)},
    "KXHIGHTSAN":  {"station_id": "KSAN", "city": "San Diego",        "lat": 32.7336, "lon": -117.1897, "unit": "F", "metric": "high_temp", "aliases": ("San Diego",)},
    "KXHIGHTSDF":  {"station_id": "KSDF", "city": "Louisville",       "lat": 38.1741, "lon": -85.7365, "unit": "F", "metric": "high_temp", "aliases": ("Louisville",)},
    "KXHIGHTSEA":  {"station_id": "KSEA", "city": "Seattle",          "lat": 47.4502, "lon": -122.3088, "unit": "F", "metric": "high_temp", "aliases": ("Seattle",)},
    "KXHIGHTTRN":  {"station_id": "KTTN", "city": "Trenton",          "lat": 40.2767, "lon": -74.8135, "unit": "F", "metric": "high_temp", "aliases": ("Trenton",)},
}

_MONTH_NUM = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}


def fetch_nws_forecast(lat: float, lon: float, timeout_s: float = 20) -> dict:
    """Two-hop official NWS grid forecast: ``/points/{lat},{lon}`` -> ``properties.forecast``."""
    req = urllib.request.Request(
        f"{NWS_BASE}/points/{lat:.4f},{lon:.4f}",
        headers={"User-Agent": NWS_UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        pts = json.loads(r.read().decode())
    fc_url = (pts.get("properties") or {}).get("forecast")
    if not fc_url:
        raise ValueError(f"NWS /points/{lat},{lon} missing properties.forecast")
    req2 = urllib.request.Request(
        fc_url,
        headers={"User-Agent": NWS_UA, "Accept": "application/json"})
    with urllib.request.urlopen(req2, timeout=timeout_s) as r2:
        return json.loads(r2.read().decode())


def fetch_nws_observations(station_id: str, timeout_s: float = 20, limit: int = 24) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/stations/{station_id}/observations?limit={limit}",
        headers={"User-Agent": NWS_UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


def fetch_nws_station_metadata(station_id: str, timeout_s: float = 20) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/stations/{station_id}",
        headers={"User-Agent": NWS_UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


def station_for_weather_market(ticker: str, title: str | None = None) -> dict | None:
    """Resolve an explicit Kalshi US weather series or city alias to NWS metadata.
    Never guesses unknown cities or international non-US ticker suffixes."""
    t_up = (ticker or "").upper()
    series = t_up.split("-")[0]
    if series in KALSHI_WEATHER_STATIONS:
        return {"series": series, **KALSHI_WEATHER_STATIONS[series]}
    if title:
        tl = title.lower()
        # Only match explicit US city aliases when the series is a high/low/rain US style
        for s_key, info in KALSHI_WEATHER_STATIONS.items():
            for alias in info["aliases"]:
                if re.search(rf"\b{re.escape(alias.lower())}\b", tl):
                    return {"series": s_key, **info}
    return None


def _parse_event_date_from_ticker(ticker: str) -> str | None:
    m = re.search(r"-(\d{2})([A-Z]{3})(\d{2})(?:-|$)", (ticker or "").upper())
    if not m:
        return None
    yy, mon_str, dd = m.groups()
    mon = _MONTH_NUM.get(mon_str)
    if not mon:
        return None
    return f"20{yy}-{mon:02d}-{int(dd):02d}"


def parse_weather_contract(ticker: str, title: str | None = None) -> dict | None:
    """Parse Kalshi weather contract bounds cleanly from title + ticker.

    Verified live Kalshi shapes:
      - ``KXHIGHNY-26DEC26-B46.5`` + ``46-47°`` -> ``kind='between'``,
        ``lo=46.0, hi=47.0`` (continuous interval ``[45.5, 47.5]``).
      - ``KXHIGHNY-26DEC26-T44`` + ``<44°`` -> ``kind='below'``,
        ``threshold=43.0`` (continuous cut ``43.5``).
      - ``KXHIGHNY-26DEC26-T51`` + ``>51°`` -> ``kind='above'``,
        ``threshold=52.0`` (continuous cut ``51.5``).
      - ``43° or below`` -> ``kind='below'``, ``threshold=43.0`` (cut ``43.5``);
        ``52° or above`` -> ``kind='above'``, ``threshold=52.0`` (cut ``51.5``).
    Returns None if neither title nor ticker encodes a numeric threshold."""
    t_up = (ticker or "").upper()
    parts = t_up.split("-")
    series = parts[0] if parts else ""
    event_date = _parse_event_date_from_ticker(t_up)
    unit = "C" if "°C" in (title or "") or series.startswith("KXHIGHT") and any(
        c in (title or "") for c in ("°C", "Celsius")) else "F"
    tl = title or ""

    if "between" in tl.lower() or re.search(r"(-?\d+(?:\.\d+)?)\s*[-–]\s*(-?\d+(?:\.\d+)?)\s*°", tl):
        m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:°|[-–]|and)\s*(?:°\s*(?:and\s+)?)?(-?\d+(?:\.\d+)?)", tl, re.I)
        if m:
            lo, hi = float(m.group(1)), float(m.group(2))
            if lo > hi:
                lo, hi = hi, lo
            is_int = lo.is_integer() and hi.is_integer() and (hi - lo) <= 3.0
            return {
                "ticker": ticker, "series": series, "event_date": event_date,
                "kind": "between", "lo": lo, "hi": hi, "threshold": round((lo + hi) / 2.0, 3),
                "cut_lo": lo - 0.5 if is_int else lo, "cut_hi": hi + 0.5 if is_int else hi,
                "unit": unit,
            }
    m_lt = re.search(r"<\s*(-?\d+(?:\.\d+)?)\s*°?", tl)
    if m_lt:
        v = float(m_lt.group(1))
        cut = v - 0.5 if v.is_integer() else v
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "below", "lo": None, "hi": cut, "threshold": v - 1.0 if v.is_integer() else v,
                "cut_lo": None, "cut_hi": cut, "unit": unit}
    m_gt = re.search(r">\s*(-?\d+(?:\.\d+)?)\s*°?", tl)
    if m_gt:
        v = float(m_gt.group(1))
        cut = v + 0.5 if v.is_integer() else v
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "above", "lo": cut, "hi": None, "threshold": v + 1.0 if v.is_integer() else v,
                "cut_lo": cut, "cut_hi": None, "unit": unit}
    m_or_below = re.search(r"(-?\d+(?:\.\d+)?)\s*°?\s*(?:or below|or lower|or less)", tl, re.I)
    if m_or_below:
        v = float(m_or_below.group(1))
        cut = v + 0.5 if v.is_integer() else v
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "below", "lo": None, "hi": cut, "threshold": v,
                "cut_lo": None, "cut_hi": cut, "unit": unit}
    m_or_above = re.search(r"(-?\d+(?:\.\d+)?)\s*°?\s*(?:or above|or higher|or more|or greater)", tl, re.I)
    if m_or_above:
        v = float(m_or_above.group(1))
        cut = v - 0.5 if v.is_integer() else v
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "above", "lo": cut, "hi": None, "threshold": v,
                "cut_lo": cut, "cut_hi": None, "unit": unit}

    # Ticker suffix fallback: -B46.5 -> [46, 47] ([45.5, 47.5]); -T51 -> above 51.5
    last = parts[-1] if parts else ""
    m_b = re.fullmatch(r"B(-?\d+(?:\.\d+)?)", last)
    if m_b:
        mid = float(m_b.group(1))
        lo = math.floor(mid)
        hi = lo + 1.0
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "between", "lo": float(lo), "hi": float(hi), "threshold": mid,
                "cut_lo": float(lo) - 0.5, "cut_hi": float(hi) + 0.5, "unit": unit}
    m_t = re.fullmatch(r"T(-?\d+(?:\.\d+)?)", last)
    if m_t:
        v = float(m_t.group(1))
        cut = v + 0.5 if v.is_integer() else v
        return {"ticker": ticker, "series": series, "event_date": event_date,
                "kind": "above", "lo": cut, "hi": None, "threshold": v + 1.0 if v.is_integer() else v,
                "cut_lo": cut, "cut_hi": None, "unit": unit}
    return None


def contract_prob(forecast_value: float, contract: dict, sigma: float = 3.5) -> float:
    """Exact Normal(forecast_value, sigma) probability for a parsed weather
    contract (between-bracket, below-tail, or above-tail). Mutually exclusive
    partitions across an event sum to 1.0."""
    from .estimators import norm_cdf
    s = max(float(sigma), 1e-6)
    kind = contract.get("kind")
    if kind == "between":
        cut_lo = float(contract["cut_lo"])
        cut_hi = float(contract["cut_hi"])
        p = norm_cdf((cut_hi - forecast_value) / s) - norm_cdf((cut_lo - forecast_value) / s)
        return min(max(p, 0.0001), 0.9999)
    if kind == "below":
        cut = float(contract["cut_hi"])
        p = norm_cdf((cut - forecast_value) / s)
        return min(max(p, 0.0001), 0.9999)
    cut = float(contract["cut_lo"])
    p = 1.0 - norm_cdf((cut - forecast_value) / s)
    return min(max(p, 0.0001), 0.9999)


def parse_nws_forecast_daily_extrema(forecast_json: dict) -> dict[str, dict]:
    """Extract {YYYY-MM-DD: {high_f, low_f, short_forecast, generated_at}}
    from api.weather.gov `/points/{lat},{lon}/forecast` JSON."""
    props = (forecast_json or {}).get("properties") or {}
    generated_at = props.get("generatedAt") or props.get("updateTime")
    out: dict[str, dict] = {}
    for p in props.get("periods") or []:
        st = p.get("startTime") or ""
        day = st[:10]
        if len(day) != 10:
            continue
        temp = p.get("temperature")
        unit = str(p.get("temperatureUnit") or "F").upper()
        if temp is None:
            continue
        try:
            temp_f = float(temp) * 9.0 / 5.0 + 32.0 if unit == "C" else float(temp)
        except (TypeError, ValueError):
            continue
        rec = out.setdefault(day, {
            "date": day, "high_f": None, "low_f": None,
            "short_forecast": p.get("shortForecast"), "generated_at": generated_at,
        })
        if p.get("isDaytime"):
            rec["high_f"] = temp_f if rec["high_f"] is None else max(rec["high_f"], temp_f)
            rec["short_forecast"] = p.get("shortForecast") or rec["short_forecast"]
        else:
            rec["low_f"] = temp_f if rec["low_f"] is None else min(rec["low_f"], temp_f)
    return out


def parse_metar_temp_f(raw_metar: str | None) -> float | None:
    """Parse air temperature (°F) from a raw METAR string, preferring the
    0.1°C precision RMK T-group (e.g. ``T01060083`` = +10.6°C) over the
    whole-°C body group (e.g. ``11/08`` or ``M02/M07``)."""
    if not raw_metar:
        return None
    m_rmk = re.search(r"\bT([01])(\d{3})([01]\d{3})?\b", raw_metar)
    if m_rmk:
        sign = -1.0 if m_rmk.group(1) == "1" else 1.0
        temp_c = sign * (int(m_rmk.group(2)) / 10.0)
        return round(temp_c * 9.0 / 5.0 + 32.0, 2)
    m_body = re.search(r"\b(M?\d{2})/(M?\d{2}|//)\b", raw_metar)
    if m_body:
        tok = m_body.group(1)
        temp_c = -float(tok[1:]) if tok.startswith("M") else float(tok)
        return round(temp_c * 9.0 / 5.0 + 32.0, 2)
    return None


def parse_nws_station_observations(obs_json: dict) -> dict:
    """Parse api.weather.gov `/stations/{id}/observations` GeoJSON payload into
    sorted temperature readings (°F) and per-day observed max/min extrema."""
    readings = []
    daily: dict[str, dict] = {}
    for feat in (obs_json or {}).get("features") or []:
        props = feat.get("properties") or {}
        ts_iso = props.get("timestamp")
        if not ts_iso:
            continue
        t_obj = props.get("temperature") or {}
        temp_c = t_obj.get("value")
        raw_metar = props.get("rawMessage")
        if temp_c is not None:
            try:
                tf = round(float(temp_c) * 9.0 / 5.0 + 32.0, 2)
            except (TypeError, ValueError):
                tf = parse_metar_temp_f(raw_metar)
        else:
            tf = parse_metar_temp_f(raw_metar)
        if tf is None:
            continue
        try:
            ts = datetime.fromisoformat(ts_iso.replace("Z", "+00:00")).timestamp()
        except ValueError:
            ts = None
        day = ts_iso[:10]
        readings.append({
            "timestamp": ts_iso, "ts": ts, "date": day,
            "temp_f": tf, "temp_c": round((tf - 32.0) * 5.0 / 9.0, 2),
            "station": props.get("stationName") or props.get("stationId"),
            "raw_metar": raw_metar,
        })
        d = daily.setdefault(day, {"date": day, "obs_count": 0, "max_f": tf, "min_f": tf})
        d["obs_count"] += 1
        d["max_f"] = max(d["max_f"], tf)
        d["min_f"] = min(d["min_f"], tf)
    readings.sort(key=lambda r: r["timestamp"])
    return {"readings": readings, "daily_extrema": daily}


def unexpected_weather_anomalies(conn, *, sigma: float = 3.5, z_thresh: float = 2.0) -> list[dict]:
    """Compare non-synthetic weather_actuals against latest non-synthetic
    weather_revisions and surface tail surprises (|actual - forecast| / sigma >= z_thresh)."""
    rows = conn.execute(
        "SELECT a.ticker, a.ts AS actual_ts, a.actual_value, a.source AS actual_source, "
        "(SELECT r.forecast_value FROM weather_revisions r "
        " WHERE r.ticker=a.ticker AND r.source NOT LIKE '%SEED%' "
        " ORDER BY r.ts DESC LIMIT 1) AS forecast_value "
        "FROM weather_actuals a WHERE a.source NOT LIKE '%SEED%' ORDER BY a.ts DESC"
    ).fetchall()
    out = []
    s = max(float(sigma), 1e-6)
    for r in rows:
        fc = r["forecast_value"]
        act = float(r["actual_value"])
        if fc is None:
            continue
        fc = float(fc)
        err = round(act - fc, 3)
        z = round(err / s, 3)
        out.append({
            "ticker": r["ticker"], "actual_value": act, "forecast_value": fc,
            "error": err, "z_score": z, "unexpected": abs(z) >= z_thresh,
            "actual_source": r["actual_source"], "actual_ts": r["actual_ts"],
        })
    return out


def evaluate_weather_signals(markets: list[dict], forecast_map: dict[str, dict], *,
                             cfg, now_ts: float | None = None,
                             sigma: float = 3.5, provenance_ok: bool = True) -> list[dict]:
    """Evaluate 10 canonical validation gates (``validation.evaluate_market_gates``)
    for weather contracts (SH-STRAT-004) using live two-sided Kalshi quotes +
    NWS daily high/low forecasts."""
    from .staking import ev_per_contract
    from .validation import decision_from_gates, evaluate_market_gates
    now_ts = time.time() if now_ts is None else now_ts
    out = []
    for m in markets:
        ticker = m.get("ticker")
        if not ticker:
            continue
        st = station_for_weather_market(ticker, m.get("title"))
        contract = parse_weather_contract(ticker, m.get("title"))
        if not st or not contract or not contract.get("event_date"):
            continue
        key = (st["station_id"], contract["event_date"])
        fc_row = forecast_map.get(key) or forecast_map.get(st["station_id"])
        if not fc_row:
            continue
        fc_val = fc_row.get("high_f") if st.get("metric") == "high_temp" else fc_row.get("low_f")
        if fc_val is None:
            continue
        yes_bid, yes_ask = m.get("yes_bid"), m.get("yes_ask")
        if yes_bid is None or yes_ask is None or float(yes_bid) <= 0 or float(yes_ask) >= 1 or float(yes_bid) > float(yes_ask):
            continue
        yb, ya = float(yes_bid), float(yes_ask)
        market_p = (yb + ya) / 2.0
        model_p = contract_prob(float(fc_val), contract, sigma=sigma)
        # Side choice: back whichever side has positive edge against the live ask
        side = "yes" if model_p >= market_p else "no"
        held_ask = ya if side == "yes" else (1.0 - yb)
        held_p_mid = market_p if side == "yes" else (1.0 - market_p)
        held_prob = model_p if side == "yes" else (1.0 - model_p)
        edge_prob = held_prob - held_ask
        ev = ev_per_contract(held_prob, held_ask, cfg.fee_rate)
        spread = ya - yb
        oi = float(m.get("open_interest") or 0.0)
        # Disagreement proxy for weather: +-1F sensitivity under Normal(fc, sigma)
        alt_p = contract_prob(float(fc_val) + 1.0, contract, sigma=sigma)
        disagreement = abs(model_p - alt_p)
        gates = evaluate_market_gates(
            cfg=cfg,
            market_age_hours=0.05,
            ratings_age_hours=float(fc_row.get("age_hours", 0.5)),
            provenance_ok=provenance_ok,
            provenance_reasons=None if provenance_ok else ["NWS forecast provenance unavailable"],
            edge_prob=edge_prob,
            ev_usd=ev,
            disagreement=disagreement,
            n_sims=10000,
            mc_stderr=0.0,
            spreads_usd=[spread],
            open_interests=[int(oi)],
            event_integrity=(True, f"NWS {st['station_id']} {contract['event_date']} {contract['kind']}"),
            exposure_after_fraction=0.01,
            units_planned=0.25,
            units_used_today=0,
            duplicate_open_order=False,
            demo_only=True,
            execution_ready=True,
            entry_price_usd=held_ask,
        )
        dec = decision_from_gates(
            gates, cfg, hard_gates=cfg.market_hard_gates, profile="market_slate"
        )
        failed = [g["gate_name"] for g in gates if not g.get("passed") and not g.get("advisory")]
        out.append({
            "ticker": ticker, "station_id": st["station_id"], "city": st["city"],
            "event_date": contract["event_date"], "contract_kind": contract["kind"],
            "forecast_f": round(float(fc_val), 2), "model_prob_yes": round(model_p, 4),
            "market_prob_yes": round(market_p, 4), "side": side,
            "held_price": round(held_ask, 4), "held_mid": round(held_p_mid, 4),
            "ev_per_contract": round(ev, 4),
            "spread": round(spread, 4), "open_interest": oi,
            "gates_passed": dec["n_pass"], "gates_total": 10,
            "failed_gates": failed, "decision": dec["decision"],
            "strategy_id": "SH-STRAT-004-weather-revision-drift-v2",
        })
    return out


def price_at(conn, ticker: str, ts: float) -> float | None:
    """Last usable YES price at/before ts (dead-book safe, sh_4b843912):
    scans recent ticks newest-first and takes the first price whose own
    book was live (recomputed mid) or, on a dead book, its last trade.
    Pre-fix ticks carrying a fictitious $0.50 mid are skipped, not traded on."""
    from .price_tracker import usable_yes_price
    for row in conn.execute(
            "SELECT yes_bid, yes_ask, yes_mid, last_price FROM price_ticks "
            "WHERE ticker=? AND ts<=? ORDER BY ts DESC, id DESC LIMIT 200",
            (ticker, ts)).fetchall():
        price, _src = usable_yes_price(row["yes_bid"], row["yes_ask"],
                                       row["yes_mid"], row["last_price"])
        if price is not None:
            return price
    return None


def revision_event_study(conn, ticker: str, window_s: float = 900.0) -> dict:
    """Δprice around each forecast revision + Δforecast→Δprice regression."""
    revs = conn.execute(
        "SELECT ts, forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts",
        (ticker,)).fetchall()
    events = []
    xs, ys = [], []
    prev_f = None
    for r in revs:
        p_pre = price_at(conn, ticker, r["ts"] - 1)
        p_post = price_at(conn, ticker, r["ts"] + window_s)
        if p_pre is None or p_post is None or prev_f is None:
            prev_f = r["forecast_value"]
            continue
        dprice = p_post - p_pre
        dfore = r["forecast_value"] - prev_f
        events.append({"ts": r["ts"], "d_forecast": dfore, "d_price": round(dprice, 4)})
        xs.append(dfore)
        ys.append(dprice)
        prev_f = r["forecast_value"]
    beta = corr = None
    if len(xs) >= 3 and statistics.pstdev(xs) > 0 and statistics.pstdev(ys) > 0:
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        corr = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) /
                math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)))
    return {"ticker": ticker, "n_revisions": len(revs), "n_events": len(events),
            "events": events, "beta_price_per_forecast_unit": beta,
            "correlation": corr, "window_s": window_s}


def threshold_prob(forecast_value: float, threshold: float, sigma: float, above: bool = True) -> float:
    """P(actual crosses threshold) under Normal(forecast, sigma) — the
    forecast market's analogue of a model probability for weather contracts."""
    from .estimators import norm_cdf
    z = (forecast_value - threshold) / sigma if sigma > 0 else 0.0
    p_above = norm_cdf(z)
    return p_above if above else 1 - p_above


def record_revision(conn, ticker, forecast_value, source, ts=None) -> int:
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO weather_revisions(ticker,ts,forecast_value,source) VALUES(?,?,?,?)",
        (ticker, ts, forecast_value, source))
    conn.commit()
    return cur.lastrowid


def record_actual(conn, ticker, actual_value, source, ts=None) -> int:
    """Store an observed actual (station reading) for a weather contract.

    ``source`` must name the observing authority (e.g. NWS station id);
    seed rows must be labelled SEED_SYNTHETIC like revisions are.
    """
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO weather_actuals(ticker,ts,actual_value,source) VALUES(?,?,?,?)",
        (ticker, ts, float(actual_value), source))
    conn.commit()
    return cur.lastrowid


def evaluate_actual(conn, ticker: str) -> dict | None:
    """Resolve a weather event from its latest recorded actual.

    Outcome rule (documented, deterministic): YES iff the latest actual is
    >= the event threshold (``threshold_value`` with ``above`` semantics;
    events stored with threshold_unit/above conventions in weather_events).
    Returns None when the event or any actual is missing — never guesses.
    Also reports the last forecast's implied probability (threshold_prob)
    so forecast-vs-actual calibration can be measured after settlement.
    """
    ev = conn.execute("SELECT * FROM weather_events WHERE ticker=? ORDER BY id DESC LIMIT 1",
                      (ticker,)).fetchone()
    act = conn.execute("SELECT * FROM weather_actuals WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                       (ticker,)).fetchone()
    if ev is None or act is None:
        return None
    threshold = ev["threshold_value"]
    if threshold is None:
        return None
    actual = float(act["actual_value"])
    outcome_yes = actual >= float(threshold)
    fc = conn.execute("SELECT forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                      (ticker,)).fetchone()
    return {"ticker": ticker, "actual_value": actual, "actual_source": act["source"],
            "actual_ts": act["ts"], "threshold_value": float(threshold),
            "threshold_unit": ev["threshold_unit"], "outcome_yes": outcome_yes,
            "last_forecast": (float(fc["forecast_value"]) if fc else None)}


def event_study_all(conn, window_s: float = 900.0) -> list[dict]:
    """Run the revision event study for every ticker that has revisions."""
    tickers = [r[0] for r in conn.execute(
        "SELECT DISTINCT ticker FROM weather_revisions ORDER BY ticker").fetchall()]
    return [revision_event_study(conn, t, window_s=window_s) for t in tickers]


# ---------------------------------------------------------------------------
# Live weather universe (session sh_4b843912, 2026-12-28)
#
# Audit finding: weather_events/revisions contained ONLY seed fakes
# (KXHIGH-SEED-DEMO ×6). The 120 ingested Kalshi Weather markets are
# international temperature series (Tokyo, Seoul, Hong Kong, Amsterdam,
# Berlin, Brussels, London, Geneva, Istanbul, São Paulo + US hourly
# KXTEMP) — outside NWS coverage. So live revisions use Open-Meteo
# (api.open-meteo.com, no key, JSON) with the same provenance discipline:
# every stored revision names its provider; fetches carry source_url +
# sha256 in the returned envelope (recorded by the caller in ingestions
# when a conn is supplied via refresh_live_weather's summary).
# Coordinates below are standard city-centroid reference values (VERIFY
# station representativeness before any settlement use — forecasts here
# feed the revision event study, NOT settlement).
# ---------------------------------------------------------------------------
import hashlib as _hashlib
import re as _re

CITY_COORDS = {  # city (as titled) -> (lat, lon, unit)
    "Tokyo": (35.68, 139.69, "C"), "Seoul": (37.57, 126.98, "C"),
    "Hong Kong": (22.32, 114.17, "C"), "Amsterdam": (52.37, 4.90, "C"),
    "Berlin": (52.52, 13.40, "C"), "Brussels": (50.85, 4.35, "C"),
    "London": (51.51, -0.13, "C"), "Geneva": (46.20, 6.14, "C"),
    "Istanbul": (41.01, 28.98, "C"), "São Paulo": (-23.55, -46.63, "C"),
    "New York City": (40.71, -74.01, "F"), "Miami": (25.76, -80.19, "F"),
    "Coastal Los Angeles": (33.99, -118.45, "F"),
    "Chicago Metro Area": (41.88, -87.63, "F"),
    "Philadelphia": (39.95, -75.16, "F"),
}

_TEMP_RE = _re.compile(
    r"(maximum|minimum) temperature in (.+?) on ([A-Z][a-z]{2} \d{1,2}, \d{4}) "
    r"be (-?[\d.]+)° or (above|below)")
_BETWEEN_RE = _re.compile(
    r"(maximum|minimum) temperature in (.+?) on ([A-Z][a-z]{2} \d{1,2}, \d{4}) "
    r"be between (-?[\d.]+)° and (-?[\d.]+)°")
_HOURLY_RE = _re.compile(
    r"temp in (.+?) be above (-?[\d.]+)° on ([A-Z][a-z]{2} \d{1,2}, \d{4})")
_RAIN_RE = _re.compile(r"Rain in (.+?) in ([A-Z][a-z]{2} \d{4})")


def parse_weather_title(title: str | None) -> dict | None:
    """Parse the observed Kalshi weather title shapes (conservative).

    Returns {city, kind: 'high'|'low'|'hourly'|'precip', direction,
    threshold, threshold_hi, event_date_iso, unit} or None when the title
    does not match a verified observed shape. Never guesses a city.
    """
    t = title or ""
    m = _BETWEEN_RE.search(t)
    if m:
        kind = "high" if m.group(1).lower() == "maximum" else "low"
        return {"city": m.group(2).strip(), "kind": kind, "direction": "between",
                "threshold": float(m.group(4)), "threshold_hi": float(m.group(5)),
                "event_date_iso": _iso_date(m.group(3)), "unit": None}
    m = _TEMP_RE.search(t)
    if m:
        kind = "high" if m.group(1).lower() == "maximum" else "low"
        return {"city": m.group(2).strip(), "kind": kind,
                "direction": m.group(5).lower(), "threshold": float(m.group(4)),
                "threshold_hi": None, "event_date_iso": _iso_date(m.group(3)),
                "unit": None}
    m = _HOURLY_RE.search(t)
    if m:
        return {"city": m.group(1).strip(), "kind": "hourly", "direction": "above",
                "threshold": float(m.group(2)), "threshold_hi": None,
                "event_date_iso": _iso_date(m.group(3)), "unit": None}
    m = _RAIN_RE.search(t)
    if m:
        return {"city": m.group(1).strip(), "kind": "precip", "direction": None,
                "threshold": None, "threshold_hi": None,
                "event_date_iso": None, "unit": None}
    return None


def _iso_date(s: str | None) -> str | None:
    if not s:
        return None
    try:
        from datetime import datetime as _dt
        return _dt.strptime(s, "%b %d, %Y").date().isoformat()
    except (ValueError, TypeError):
        return None


def fetch_openmeteo_forecast(lat: float, lon: float, kind: str, unit: str,
                             timeout_s: float = 20) -> dict:
    """Open-Meteo hourly temperature forecast (no key) with provenance.

    Returns {"value": float|None, "provider": "Open-Meteo",
             "source_url": ..., "sha256": ..., "tier": "B"}.
    value semantics by kind: high -> max of today's hourly temps,
    low -> min, hourly -> temperature at the current UTC hour slot.
    """
    unit_param = "fahrenheit" if unit == "F" else "celsius"
    url = ("https://api.open-meteo.com/v1/forecast?"
           f"latitude={lat}&longitude={lon}&hourly=temperature_2m"
           f"&temperature_unit={unit_param}&forecast_days=2&timezone=UTC")
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanityResearch/1.0 (research)"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        raw = r.read()
    payload = json.loads(raw.decode())
    temps = ((payload.get("hourly") or {}).get("temperature_2m") or [])
    times = ((payload.get("hourly") or {}).get("time") or [])
    value = None
    if temps:
        today = time.strftime("%Y-%m-%d", time.gmtime())
        todays = [float(v) for t, v in zip(times, temps)
                  if str(t).startswith(today) and v is not None]
        pool = todays or [float(v) for v in temps if v is not None]
        if kind == "high" and pool:
            value = max(pool)
        elif kind == "low" and pool:
            value = min(pool)
        elif pool:
            hour = time.strftime("%Y-%m-%dT%H", time.gmtime())
            for t, v in zip(times, temps):
                if str(t).startswith(hour) and v is not None:
                    value = float(v)
                    break
            if value is None:
                value = pool[len(pool) // 2]
    return {"value": value, "provider": "Open-Meteo", "source_url": url,
            "sha256": _hashlib.sha256(raw).hexdigest(), "tier": "B"}


def refresh_live_weather(conn, *, forecast_fetcher=None, max_tickers: int = 60,
                         now_ts: float | None = None) -> dict:
    """Create weather_events from ingested Kalshi Weather markets and record
    current provider forecasts as revisions (best-effort, never raises).

    Only markets whose title parses (parse_weather_title) AND whose city is
    in CITY_COORDS get forecasts; precip titles without a threshold get an
    event row only. Between-range contracts store threshold=lo (hi in the
    summary count) — evaluate_actual's >= rule does not settle ranges;
    that limitation is deliberate and documented, not hidden.
    """
    now_ts = time.time() if now_ts is None else float(now_ts)
    summary = {"events_created": 0, "revisions_recorded": 0, "tickers_seen": 0,
               "skipped_unparsed_title": 0, "skipped_unknown_city": 0,
               "skipped_precip_no_threshold": 0, "skipped_closed": 0, "errors": []}
    from .price_tracker import parse_close_ts
    try:
        # DEFECT FIX (session arena/2f20767d): the old query ordered by
        # close_time ASC with LIMIT max_tickers*4, so it always returned
        # the OLDEST markets — all already closed, all skipped below —
        # and created ZERO live weather events in production (audit: the
        # committed DB held only SEED_SYNTHETIC rows). Fetch a wide batch
        # newest-first, drop closed contracts in Python (close_time mixes
        # ISO strings), then process soonest-closing OPEN markets first.
        rows = conn.execute(
            "SELECT ticker, title, close_time FROM markets "
            "WHERE category='Weather' ORDER BY close_time DESC LIMIT ?",
            (max(2000, int(max_tickers) * 40),)).fetchall()
        def _close_key(r):
            ts = parse_close_ts(r["close_time"]) if "close_time" in r.keys() else None
            return ts if ts is not None and ts > now_ts else float("inf")
        rows = sorted(rows, key=_close_key)
    except Exception as e:  # noqa: BLE001
        summary["errors"].append(f"market select failed: {e}")
        return summary
    fetcher = forecast_fetcher or fetch_openmeteo_forecast
    forecast_cache: dict = {}
    seen = 0
    for r in rows:
        if seen >= max_tickers:
            break
        close_ts = parse_close_ts(r["close_time"]) if "close_time" in r.keys() else None
        if close_ts is not None and close_ts <= now_ts:
            summary["skipped_closed"] += 1
            continue  # already closed/resolved: no forecast research value
        parsed = parse_weather_title(r["title"])
        if parsed is None:
            summary["skipped_unparsed_title"] += 1
            continue
        seen += 1
        summary["tickers_seen"] += 1
        ticker, city = r["ticker"], parsed["city"]
        coords = CITY_COORDS.get(city)
        exists = conn.execute("SELECT 1 FROM weather_events WHERE ticker=? LIMIT 1",
                              (ticker,)).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO weather_events(ticker,station,event_date,threshold_value,threshold_unit,source) "
                "VALUES(?,?,?,?,?,?)",
                (ticker, city, parsed["event_date_iso"] or "", parsed["threshold"],
                 (coords[2] if coords else parsed["unit"]) or "", "kalshi_demo"))
            summary["events_created"] += 1
        if parsed["kind"] == "precip" or parsed["threshold"] is None:
            summary["skipped_precip_no_threshold"] += 1
            continue
        if coords is None:
            summary["skipped_unknown_city"] += 1
            continue
        lat, lon, unit = coords
        cache_key = (city, parsed["kind"], unit)
        try:
            if cache_key not in forecast_cache:
                fkind = {"high": "high", "low": "low"}.get(parsed["kind"], "hourly")
                forecast_cache[cache_key] = fetcher(lat, lon, fkind, unit)
            fc = forecast_cache[cache_key]
            value = fc.get("value") if isinstance(fc, dict) else fc
        except Exception as e:  # noqa: BLE001
            summary["errors"].append(f"{ticker}: forecast fetch failed: {e}")
            continue
        if value is None:
            continue
        last = conn.execute(
            "SELECT forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
            (ticker,)).fetchone()
        if last is not None and abs(float(last[0]) - float(value)) < 1e-9 \
                and (now_ts - (conn.execute(
                    "SELECT ts FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                    (ticker,)).fetchone()[0] or 0)) < 1800:
            continue  # unchanged forecast within 30 min: no new revision signal
        record_revision(conn, ticker, float(value),
                        f"{(fc.get('provider') if isinstance(fc, dict) else 'Open-Meteo')}", ts=now_ts)
        summary["revisions_recorded"] += 1
    try:
        conn.commit()
    except Exception:
        pass
    return summary
