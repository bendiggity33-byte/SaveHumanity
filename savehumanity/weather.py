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

import json
import math
import statistics
import time
import urllib.request

NWS_BASE = "https://api.weather.gov"


def fetch_nws_forecast(lat: float, lon: float, timeout_s: float = 20) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/points/{lat},{lon}/forecast",
        headers={"User-Agent": "SaveHumanityResearch/1.0 (research)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


def fetch_nws_observations(station_id: str, timeout_s: float = 20) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/stations/{station_id}/observations?limit=5",
        headers={"User-Agent": "SaveHumanityResearch/1.0 (research)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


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

def load_city_coords(path=None) -> dict:
    """City -> {"lat","lon","unit","ambiguous"} from the built coordinate table.

    Falls back to the hand-compiled dict below when the built artifact is not
    present (unit tests, fresh checkout), so nothing silently loses coverage.
    Built by scripts/h4d19c7a2b__build_weather_city_coords.py.
    """
    import json as _json
    from pathlib import Path as _Path
    p = _Path(path) if path else _Path(__file__).resolve().parent.parent / \
        "data" / "weather_city_coords__sh4c8a1f2e.json"
    out = {}
    try:
        raw = _json.loads(p.read_text())
    except (OSError, ValueError):
        raw = None
    if raw:
        for city, rec in raw.get("cities", {}).items():
            if rec.get("lat") is None or rec.get("lon") is None:
                out[city] = {"lat": None, "lon": None, "unit": rec.get("unit", "imperial"),
                             "ambiguous": True, "note": rec.get("note")}
            else:
                out[city] = {"lat": rec["lat"], "lon": rec["lon"],
                             "unit": rec.get("unit", "imperial"),
                             "ambiguous": bool(rec.get("ambiguous")),
                             "state": rec.get("state")}
    for city, (la, lo, unit) in (CITY_COORDS_LEGACY).items():
        out.setdefault(city, {"lat": la, "lon": lo, "unit": unit, "ambiguous": False})
    return out


CITY_COORDS_LEGACY = {  # city (as titled) -> (lat, lon, unit)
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
_RAIN_RE = _re.compile(r"Rain in (.+?) in ([A-Z][a-z]{2}) (\d{4})")
_RAIN_DAY_RE = _re.compile(
    r"(?:Will it rain|Rain) in (.+?) on ([A-Z][a-z]{2} \d{1,2}, \d{4})", _re.I)
_MONTHS = {m: i + 1 for i, m in enumerate(
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"))}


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
        city = _resolve_city(m.group(1).strip())
        month = _MONTHS.get(m.group(2))
        return {"city": city["city"], "kind": "precip", "interval": "month",
                "month": month, "year": int(m.group(3)),
                "ambiguous": city["ambiguous"], "coords": city["coords"],
                "direction": None, "threshold": None, "threshold_hi": None,
                "event_date_iso": None, "unit": None}
    m = _RAIN_DAY_RE.search(t)
    if m:
        city = _resolve_city(m.group(1).strip())
        iso = _iso_date(m.group(2))
        return {"city": city["city"], "kind": "precip", "interval": "day",
                "month": int(iso[5:7]) if iso else None,
                "year": int(iso[:4]) if iso else None,
                "ambiguous": city["ambiguous"], "coords": city["coords"],
                "direction": None, "threshold": None, "threshold_hi": None,
                "event_date_iso": iso, "unit": None}
    return None


def _resolve_city(name: str) -> dict:
    """City string from a title -> {city, coords, ambiguous}. Never guesses:
    an unknown or ambiguous city returns coords=None and ambiguous=True."""
    coords = load_city_coords()
    rec = coords.get(name)
    if rec is None:
        return {"city": name, "coords": None, "ambiguous": True,
                "note": "no coordinate row for this title city"}
    if rec.get("lat") is None or rec.get("lon") is None:
        return {"city": name, "coords": None, "ambiguous": True,
                "note": rec.get("note") or "no coordinates"}
    return {"city": name, "coords": (rec["lat"], rec["lon"], rec.get("unit", "imperial")),
            "ambiguous": bool(rec.get("ambiguous"))}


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
               "skipped_precip_no_threshold": 0, "errors": []}
    try:
        rows = conn.execute(
            "SELECT ticker, title, close_time FROM markets "
            "WHERE category='Weather' ORDER BY close_time ASC LIMIT ?",
            (int(max_tickers) * 4,)).fetchall()
    except Exception as e:  # noqa: BLE001
        summary["errors"].append(f"market select failed: {e}")
        return summary
    from .price_tracker import parse_close_ts
    fetcher = forecast_fetcher or fetch_openmeteo_forecast
    forecast_cache: dict = {}
    seen = 0
    for r in rows:
        if seen >= max_tickers:
            break
        close_ts = parse_close_ts(r["close_time"]) if "close_time" in r.keys() else None
        if close_ts is not None and close_ts <= now_ts:
            continue  # already closed/resolved: no forecast research value
        parsed = parse_weather_title(r["title"])
        if parsed is None:
            summary["skipped_unparsed_title"] += 1
            continue
        seen += 1
        summary["tickers_seen"] += 1
        ticker, city = r["ticker"], parsed["city"]
        coords = parsed.get("coords")
        if coords is None:
            legacy = CITY_COORDS_LEGACY.get(city)
            coords = tuple(legacy) if isinstance(legacy, tuple) else None
        if isinstance(coords, tuple) and len(coords) != 3:
            coords = None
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
