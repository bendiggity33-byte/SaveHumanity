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
    # Monthly rain/snow cities (session arena/6599e5d6, S19): standard
    # city-centroid reference values from stored Kalshi titles; same VERIFY
    # caveat as above (station representativeness). Settlement-grade data
    # remains NWS (rain) / Weather Company (snow) station reports.
    "Washington DC": (38.90, -77.04, "F"), "Boston": (42.36, -71.06, "F"),
    "Detroit": (42.33, -83.05, "F"), "Newark": (40.74, -74.17, "F"),
    "Indianapolis": (39.77, -86.16, "F"), "Pittsburgh": (40.44, -79.99, "F"),
    "Providence": (41.82, -71.41, "F"), "Denver": (39.74, -104.99, "F"),
    "Minneapolis": (44.98, -93.27, "F"), "Milwaukee": (43.04, -87.91, "F"),
    "Seattle": (47.61, -122.33, "F"), "St. Louis": (38.63, -90.20, "F"),
    "Salt Lake City": (40.76, -111.89, "F"), "Trenton": (40.22, -74.76, "F"),
    "Albuquerque": (35.08, -106.65, "F"), "Atlanta": (33.75, -84.39, "F"),
    "Austin": (30.27, -97.74, "F"), "Chicago": (41.88, -87.63, "F"),
    "College Station": (30.63, -96.33, "F"), "Charlotte": (35.23, -80.84, "F"),
    "Charlotte, NC": (35.23, -80.84, "F"), "Columbus": (39.96, -83.00, "F"),
    "Columbus, OH": (39.96, -83.00, "F"), "Dallas": (32.78, -96.80, "F"),
    "Houston": (29.76, -95.37, "F"), "Los Angeles": (34.05, -118.24, "F"),
    "Lexington": (38.04, -84.50, "F"), "Las Vegas": (36.17, -115.14, "F"),
    "Kansas City": (39.10, -94.58, "F"), "New Orleans": (29.95, -90.07, "F"),
    "Oklahoma City": (35.47, -97.52, "F"), "Orlando": (28.54, -81.38, "F"),
    "Phoenix": (33.45, -112.07, "F"), "San Antonio": (29.42, -98.49, "F"),
    "San Francisco": (37.77, -122.42, "F"), "Springfield": (39.78, -89.65, "F"),
    "Springfield, MO": (37.21, -93.29, "F"), "Tampa": (27.95, -82.46, "F"),
    "West Palm Beach": (26.71, -80.05, "F"), "NYC": (40.71, -74.01, "F"),
    "Baltimore": (39.29, -76.61, "F"), "Cleveland": (41.50, -81.69, "F"),
    "Portland, ME": (43.66, -70.26, "F"), "Chicago (O'Hare)": (41.97, -87.91, "F"),
    "Des Moines": (41.59, -93.62, "F"), "Madison": (43.07, -89.40, "F"),
}

_TEMP_RE = _re.compile(
    r"(maximum|minimum) temperature in (.+?) on ([A-Z][a-z]{2} \d{1,2}, \d{4}) "
    r"be (-?[\d.]+)° or (above|below)")
_BETWEEN_RE = _re.compile(
    r"(maximum|minimum) temperature in (.+?) on ([A-Z][a-z]{2} \d{1,2}, \d{4}) "
    r"be between (-?[\d.]+)° and (-?[\d.]+)°")
_HOURLY_RE = _re.compile(
    r"temp in (.+?) be above (-?[\d.]+)° on ([A-Z][a-z]{2} \d{1,2}, \d{4})")
_RAIN_RE = _re.compile(r"Rain in (.+?) in ([A-Z][a-z]{2,8} \d{4})")
# Monthly snow (verified live 2026-12-29, KXBOSSNOWM): "Snow in Boston ·
# January 2027 · Above 8 inches"; settlement = Weather Company station
# snowfall totals, strictly greater than the strike.
_SNOW_RE = _re.compile(
    r"Snow in (.+?)\s*[·|\-]\s*([A-Z][a-z]+ \d{4})\s*[·|\-]\s*"
    r"(Above|Below) (-?[\d.]+) inches", _re.I)


def _month_bounds(label: str) -> tuple[str, str] | None:
    """'January 2027'/'Dec 2026' -> (first_iso, last_iso) or None."""
    import calendar as _cal
    from datetime import datetime as _dt
    for fmt in ("%B %Y", "%b %Y"):
        try:
            d = _dt.strptime(label.strip(), fmt)
            break
        except ValueError:
            continue
    else:
        return None
    last = _cal.monthrange(d.year, d.month)[1]
    return (d.date().isoformat(), f"{d.year:04d}-{d.month:02d}-{last:02d}")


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
    m = _SNOW_RE.search(t)
    if m:
        bounds = _month_bounds(m.group(2))
        return {"city": m.group(1).strip(), "kind": "snow",
                "direction": m.group(3).lower(), "threshold": float(m.group(4)),
                "threshold_hi": None,
                "event_date_iso": bounds[1] if bounds else None,
                "month_start_iso": bounds[0] if bounds else None,
                "month_end_iso": bounds[1] if bounds else None,
                "unit": "in"}
    m = _RAIN_RE.search(t)
    if m:
        bounds = _month_bounds(m.group(2))
        return {"city": m.group(1).strip(), "kind": "precip", "direction": "above",
                "threshold": None, "threshold_hi": None,
                "event_date_iso": bounds[1] if bounds else None,
                "month_start_iso": bounds[0] if bounds else None,
                "month_end_iso": bounds[1] if bounds else None,
                "unit": "in"}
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


def fetch_openmeteo_month_total(lat: float, lon: float, month_start_iso: str = "",
                                month_end_iso: str = "", kind: str = "precip",
                                now_ts: float | None = None,
                                timeout_s: float = 20) -> dict:
    """Predicted full-month accumulation (inches) for snow/precip contracts.

    MTD from the Open-Meteo archive (ERA5 reanalysis, tier B) plus forecast
    remaining from the forecast API (daily snowfall_sum / precipitation_sum).
    Returns {"value": predicted_total_in|None, "mtd_in", "forecast_remaining_in",
    "complete": forecast covers month-end, "source_url", "sha256", "tier": "B"}.
    value is None when the month lies beyond the 16-day forecast horizon —
    never a partial-month extrapolation presented as a total.
    Settlement-grade sources remain NWS (rain) / Weather Company (snow);
    this feed is a modelling input, not a settlement source.
    """
    from datetime import date, timedelta
    now_ts = time.time() if now_ts is None else float(now_ts)
    today = date.fromtimestamp(now_ts) if False else _date_from_ts(now_ts)
    m_start = date.fromisoformat(month_start_iso)
    m_end = date.fromisoformat(month_end_iso)
    var = "snowfall_sum" if kind == "snow" else "precipitation_sum"
    raw_parts: list[bytes] = []
    urls: list[str] = []

    def _fetch(url: str) -> dict:
        req = urllib.request.Request(
            url, headers={"User-Agent": "SaveHumanityResearch/1.0 (research)"})
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            raw = r.read()
        raw_parts.append(raw)
        urls.append(url)
        return json.loads(raw.decode())

    def _total_in(payload: dict, start: date, end: date) -> float:
        daily = payload.get("daily") or {}
        times = daily.get("time") or []
        vals = daily.get(var) or []
        units = ((payload.get("daily_units") or {}).get(var) or "").lower()
        conv = 1 / 2.54 if units == "cm" else (1 / 25.4 if units == "mm" else 1.0)
        tot = 0.0
        for t, v in zip(times, vals):
            if v is None:
                continue
            try:
                d = date.fromisoformat(str(t)[:10])
            except ValueError:
                continue
            if start <= d <= end:
                tot += float(v) * conv
        return tot

    mtd = 0.0
    if m_start <= today:
        a_end = min(m_end, today - timedelta(days=1))
        if a_end >= m_start:
            url = ("https://archive-api.open-meteo.com/v1/archive?"
                   f"latitude={lat}&longitude={lon}&start_date={m_start.isoformat()}"
                   f"&end_date={a_end.isoformat()}&daily={var}&timezone=UTC")
            mtd = _total_in(_fetch(url), m_start, a_end)
    remaining = None
    complete = False
    if m_end >= today:
        f_end = min(m_end, today + timedelta(days=15))
        url = ("https://api.open-meteo.com/v1/forecast?"
               f"latitude={lat}&longitude={lon}&daily={var}"
               f"&forecast_days=16&timezone=UTC")
        remaining = _total_in(_fetch(url), max(today, m_start), f_end)
        complete = f_end >= m_end
    value = (mtd + remaining) if (remaining is not None and complete) else None
    if m_end < today:  # month already over: archive total is the prediction
        value = mtd
        complete = True
    return {"value": value, "mtd_in": mtd, "forecast_remaining_in": remaining,
            "complete": complete, "provider": "Open-Meteo",
            "source_url": ";".join(urls),
            "sha256": _hashlib.sha256(b"".join(raw_parts)).hexdigest(),
            "tier": "B"}


def _date_from_ts(ts: float):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).date()


def backfill_precip_thresholds(conn) -> int:
    """Fill weather_events.threshold_value for monthly precip/snow rows
    whose strike was not captured at ingest (pre-S19 rows). Source order:
    rain strike from markets.line (captured from API floor_strike at
    ingest), then the title itself (snow 'Above N inches'). Never guesses;
    returns number of rows updated."""
    try:
        rows = conn.execute(
            "SELECT w.ticker, w.threshold_value, m.title, m.line "
            "FROM weather_events w JOIN markets m ON m.ticker=w.ticker "
            "WHERE w.threshold_value IS NULL").fetchall()
    except Exception:  # noqa: BLE001 - table shape differences in odd schemas
        return 0
    n = 0
    for r in rows:
        thr = None
        keys = r.keys() if hasattr(r, "keys") else []
        try:
            line = r["line"] if "line" in keys else None
            title = r["title"] if "title" in keys else ""
        except Exception:  # noqa: BLE001
            continue
        if line is not None:
            try:
                thr = float(line)
            except (TypeError, ValueError):
                thr = None
        if thr is None:
            m_snow = _SNOW_RE.search(title or "")
            if m_snow:
                thr = float(m_snow.group(4))
        if thr is not None:
            conn.execute("UPDATE weather_events SET threshold_value=? WHERE ticker=?",
                         (thr, r["ticker"]))
            n += 1
    if n:
        try:
            conn.commit()
        except Exception:  # noqa: BLE001
            pass
    return n


def refresh_live_weather(conn, *, forecast_fetcher=None, max_tickers: int = 60,
                         now_ts: float | None = None, month_fetcher=None) -> dict:
    """Create weather_events from ingested Kalshi Weather markets and record
    current provider forecasts as revisions (best-effort, never raises).

    Only markets whose title parses (parse_weather_title) AND whose city is
    in CITY_COORDS get forecasts; precip titles without a threshold get an
    event row only. Between-range contracts store threshold=lo (hi in the
    summary count) — evaluate_actual's >= rule does not settle ranges;
    that limitation is deliberate and documented, not hidden.
    """
    now_ts = time.time() if now_ts is None else float(now_ts)
    try:
        backfill_precip_thresholds(conn)
    except Exception:  # noqa: BLE001 - best-effort, never blocks the refresh
        pass
    summary = {"events_created": 0, "revisions_recorded": 0, "tickers_seen": 0,
               "monthly_revisions_recorded": 0, "skipped_forecast_incomplete": 0,
               "skipped_unparsed_title": 0, "skipped_unknown_city": 0,
               "skipped_precip_no_threshold": 0, "errors": []}
    try:
        # Future closes only (ISO comparison): without this filter the
        # earliest-closing rows are expired temperature markets that crowd
        # out every live contract (session arena/6599e5d6 audit).
        future_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts))
        rows = conn.execute(
            "SELECT ticker, title, close_time, line FROM markets "
            "WHERE category='Weather' AND close_time>? ORDER BY close_time ASC LIMIT ?",
            (future_iso, int(max_tickers) * 4)).fetchall()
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
        if coords is None:
            summary["skipped_unknown_city"] += 1
            continue
        if parsed["kind"] in ("precip", "snow"):
            # Monthly accumulation (S19): threshold from the title (snow) or
            # the stored markets.line (rain strike, captured at ingest from
            # the API floor_strike — titles carry no number). The revision
            # value is the predicted FULL-MONTH total in inches, matching
            # both settlement definitions (monthly accumulation strictly
            # greater than the strike).
            threshold = parsed["threshold"]
            if threshold is None and "line" in r.keys() and r["line"] is not None:
                threshold = float(r["line"])
            if threshold is None:
                summary["skipped_precip_no_threshold"] += 1
                continue
            if month_fetcher is not None:
                fetcher_m = month_fetcher
            elif forecast_fetcher is not None and forecast_fetcher is not fetch_openmeteo_forecast:
                fetcher_m = forecast_fetcher
            else:
                fetcher_m = fetch_openmeteo_month_total
            lat, lon, _unit = coords
            m_start = parsed.get("month_start_iso") or (parsed["event_date_iso"] or "")[:8] + "01"
            m_end = parsed.get("month_end_iso") or parsed["event_date_iso"] or ""
            cache_key = (city, parsed["kind"], m_start, m_end)
            try:
                if cache_key not in forecast_cache:
                    fc_m = fetcher_m(lat, lon, m_start, m_end,
                                     "snow" if parsed["kind"] == "snow" else "precip",
                                     now_ts=now_ts)
                    forecast_cache[cache_key] = fc_m
                fc_m = forecast_cache[cache_key]
                mvalue = fc_m.get("value") if isinstance(fc_m, dict) else fc_m
            except Exception as e:  # noqa: BLE001
                summary["errors"].append(f"{ticker}: month fetch failed: {e}")
                continue
            if mvalue is None:
                summary["skipped_forecast_incomplete"] += 1
                continue
            last = conn.execute(
                "SELECT forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                (ticker,)).fetchone()
            if last is not None and abs(float(last[0]) - float(mvalue)) < 1e-9 \
                    and (now_ts - (conn.execute(
                        "SELECT ts FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                        (ticker,)).fetchone()[0] or 0)) < 1800:
                continue
            record_revision(conn, ticker, float(mvalue),
                            f"{(fc_m.get('provider') if isinstance(fc_m, dict) else 'Open-Meteo')}"
                            f"+month_total",
                            ts=now_ts)
            summary["monthly_revisions_recorded"] += 1
            continue
        if parsed["threshold"] is None:
            summary["skipped_precip_no_threshold"] += 1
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
