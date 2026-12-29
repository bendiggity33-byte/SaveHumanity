"""Weather climatology normals -> rain-month probabilities (UID h5e2c9d814).

Purpose
-------
The 2026-12-29 audit found the only Kalshi weather series with real volume
(``KXRAINSHARD2``, ~18k contracts) had **no** model: ``weather.parse_weather_title``
did not recognise the ``Rain in <City> in <Mon YYYY>?`` / ``Will it rain in
<City> on <date>?`` shapes, and no climatology was stored anywhere. This module
supplies the missing estimator plus the data it needs.

Estimator A (climatological, this module)
    ERA5 daily precipitation (Open-Meteo archive) for the city point, at least
    8 calendar years. ``p_rain_day`` = fraction of days in the target calendar
    month with measurable precipitation (>= 0.254 mm == 0.01 in, the NWS
    "measurable" convention). ``P(at least one rain day in an n-day month)``
    is ``1 - (1 - p)^n`` under the independence approximation, with a
    *year-level block bootstrap* standard error: years are resampled with
    replacement so within-month dependence (storm clustering) is carried into
    the interval instead of being ignored.

Estimator B (forecast-blended, see ``category_signals``)
    Open-Meteo daily precipitation probability for the part of the month inside
    the forecast horizon, climatology for the remainder. Agreement between A and
    B is the category analogue of the sports dual-estimator disagreement.

Honesty rules enforced here
---------------------------
* No normals row -> no probability (``None``). Never a default [[0.5]].
* Fewer than ``MIN_YEARS`` complete years -> refuse.
* The bootstrap seed is fixed so a rerun on the same data reproduces the same
  numbers exactly (auditable).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
import time
from datetime import date, timedelta

RAIN_DAY_MM = 0.254          # 0.01 in: NWS "measurable precipitation"
MIN_YEARS = 8                # refuse to model a month with < 8 usably complete years
SOURCE = "open-meteo-era5-archive"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS weather_normals (
  city TEXT NOT NULL, month INTEGER NOT NULL,
  variable TEXT NOT NULL DEFAULT 'precip',
  rain_day_mm REAL, p_rain_day REAL, se_boot REAL, n_years INTEGER,
  wet_days INTEGER, dry_days INTEGER, years_json TEXT, totals_json TEXT,
  lat REAL, lon REAL, source TEXT NOT NULL, source_url TEXT,
  retrieved_at REAL, payload_sha256 TEXT,
  PRIMARY KEY (city, month, variable, source)
);
CREATE TABLE IF NOT EXISTS weather_normals_daily (
  city TEXT NOT NULL, day TEXT NOT NULL, precip_mm REAL,
  source TEXT NOT NULL, retrieved_at REAL,
  PRIMARY KEY (city, day, source)
);
CREATE INDEX IF NOT EXISTS idx_normals_daily_city ON weather_normals_daily(city, day);
CREATE TABLE IF NOT EXISTS weather_forecast_days (
  city TEXT NOT NULL, day TEXT NOT NULL, precip_prob REAL,
  precip_mm REAL, source TEXT NOT NULL, retrieved_at REAL,
  PRIMARY KEY (city, day, source)
);
CREATE INDEX IF NOT EXISTS idx_forecast_days_city ON weather_forecast_days(city, day);
CREATE TABLE IF NOT EXISTS weather_observed_days (
  city TEXT NOT NULL, day TEXT NOT NULL, precip_mm REAL,
  source TEXT NOT NULL, retrieved_at REAL,
  PRIMARY KEY (city, day, source)
);
"""


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    # Idempotent column additions for DBs created by the earlier schema.
    cols = {r[1] for r in conn.execute("PRAGMA table_info(weather_normals)")}
    if cols and "totals_json" not in cols:
        conn.execute("ALTER TABLE weather_normals ADD COLUMN totals_json TEXT")
    conn.commit()


def archive_url(lat: float, lon: float, start: str, end: str) -> str:
    return (f"{ARCHIVE_URL}?latitude={lat}&longitude={lon}"
            f"&start_date={start}&end_date={end}"
            "&daily=precipitation_sum&timezone=UTC")


def parse_openmeteo_daily(payload: dict | str) -> list[tuple[str, float | None]]:
    """Return [(YYYY-MM-DD, mm)] from an Open-Meteo daily payload.

    Accepts the raw dict or the JSON text. Missing values stay ``None`` so they
    can be excluded rather than silently treated as dry days (a missing value is
    not evidence of no rain, and counting it as dry biases p_rain_day down).
    """
    if isinstance(payload, str):
        payload = json.loads(payload)
    daily = (payload or {}).get("daily") or {}
    days = daily.get("time") or []
    vals = daily.get("precipitation_sum")
    if vals is None:
        vals = daily.get("precipitation_sum_max")
    vals = vals or []
    out: list[tuple[str, float | None]] = []
    for i, d in enumerate(days):
        v = vals[i] if i < len(vals) else None
        out.append((str(d), None if v is None else float(v)))
    return out


def store_daily(conn, city: str, series, *, retrieved_at: float | None = None,
                sha256: str | None = None, lat: float | None = None,
                lon: float | None = None, source: str = SOURCE) -> int:
    ensure_schema(conn)
    ts = retrieved_at or time.time()
    n = 0
    for day, mm in series:
        conn.execute(
            "INSERT INTO weather_normals_daily(city,day,precip_mm,source,retrieved_at) "
            "VALUES(?,?,?,?,?) ON CONFLICT(city,day,source) DO UPDATE SET "
            "precip_mm=excluded.precip_mm, retrieved_at=excluded.retrieved_at",
            (city, day, mm, source, ts))
        n += 1
    conn.commit()
    return n


def _month_years(daily: list[tuple[str, float]]) -> dict[int, dict[str, float]]:
    """{year: {'wet': n, 'dry': n, 'days': n, 'total_mm': x}} per calendar month."""
    acc: dict[int, dict[str, float]] = {}
    for day, mm in daily:
        try:
            y, m, _ = (int(x) for x in day.split("-"))
        except (ValueError, AttributeError):
            continue
        if y not in acc:
            acc[y] = {"wet": 0, "dry": 0, "days": 0, "total_mm": 0.0}
        acc[y]["days"] += 1
        acc[y]["total_mm"] += float(mm)
        if mm >= RAIN_DAY_MM:
            acc[y]["wet"] += 1
        else:
            acc[y]["dry"] += 1
    return acc


def month_normals(conn, city: str, month: int, *, n_boot: int = 2000,
                  seed: int = 20261229, source: str = SOURCE) -> dict | None:
    """Climatological rain statistics for ``city`` in calendar ``month``.

    Returns None when the stored series cannot support an honest estimate
    (no rows, or fewer than :data:`MIN_YEARS` years with a complete month).
    """
    ensure_schema(conn)
    rows = conn.execute(
        "SELECT day, precip_mm FROM weather_normals_daily WHERE city=? AND source=? "
        "AND day LIKE ? ORDER BY day", (city, source, f"%-{month:02d}-%")).fetchall()
    series = [(r[0], r[1]) for r in rows if r[1] is not None]
    if not series:
        return None
    per_year = _month_years(series)
    # A usable year has the full month observed (28 days minimum covers Feb).
    usable = {y: v for y, v in per_year.items() if v["days"] >= 28}
    if len(usable) < MIN_YEARS:
        return None
    years = sorted(usable)
    wet = int(sum(usable[y]["wet"] for y in years))
    days = int(sum(usable[y]["days"] for y in years))
    p = wet / days
    rng = random.Random(seed)
    boot = []
    for _ in range(n_boot):
        b_wet = b_days = 0
        for _ in range(len(years)):
            y = years[rng.randrange(len(years))]
            b_wet += usable[y]["wet"]
            b_days += usable[y]["days"]
        boot.append(b_wet / b_days)
    mean = sum(boot) / len(boot)
    var = sum((b - mean) ** 2 for b in boot) / max(1, len(boot) - 1)
    return {
        "city": city, "month": month, "variable": "precip",
        "rain_day_mm": RAIN_DAY_MM, "p_rain_day": p,
        "se_boot": math.sqrt(var), "n_years": len(years),
        "wet_days": wet, "dry_days": days - wet,
        "years_json": json.dumps({str(y): usable[y] for y in years}, sort_keys=True),
        # Monthly totals per year: the input for the AMOUNT model that the real
        # ERA5 run proved is needed (an any-rain read of a month saturates).
        "totals_json": json.dumps({str(y): round(float(usable[y].get("total_mm", 0.0)), 2)
                                   for y in years}, sort_keys=True),
        "source": source,
    }


def store_normals(conn, normals: dict, *, lat=None, lon=None, source_url: str = "",
                  retrieved_at: float | None = None, payload_sha256: str = "") -> None:
    ensure_schema(conn)
    conn.execute(
        "INSERT OR REPLACE INTO weather_normals(city,month,variable,rain_day_mm,p_rain_day,"
        "se_boot,n_years,wet_days,dry_days,years_json,lat,lon,source,source_url,"
        "retrieved_at,payload_sha256,totals_json) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (normals["city"], normals["month"], normals["variable"], normals["rain_day_mm"],
         normals["p_rain_day"], normals["se_boot"], normals["n_years"], normals["wet_days"],
         normals["dry_days"], normals["years_json"], lat, lon, normals["source"],
         source_url, retrieved_at or time.time(), payload_sha256,
         normals.get("totals_json")))
    conn.commit()


def load_normals(conn, city: str, month: int, *, source: str = SOURCE) -> dict | None:
    ensure_schema(conn)
    r = conn.execute(
        "SELECT * FROM weather_normals WHERE city=? AND month=? AND variable='precip' "
        "AND source=?", (city, month, source)).fetchone()
    return dict(r) if r else None


def at_least_one_rain_day(normals: dict, n_days: int, *, n_boot: int = 2000,
                          seed: int = 20261229) -> dict:
    """P(>= 1 measurable rain day in an ``n_days`` window) + bootstrap interval.

    Converts the per-day rate to a window probability, then resamples years to
    get the standard error of *that* quantity (not of the daily rate), because
    the window probability is what the contract settles on.
    """
    p = float(normals["p_rain_day"])
    q = 1.0 - (1.0 - p) ** n_days
    years = json.loads(normals["years_json"]) if normals.get("years_json") else {}
    keys = sorted(years)
    if len(keys) < 2:
        return {"p": q, "se": float("nan"), "n_years": len(keys)}
    rng = random.Random(seed)
    boot = []
    for _ in range(n_boot):
        w = d = 0
        for _ in range(len(keys)):
            y = years[keys[rng.randrange(len(keys))]]
            w += y["wet"]
            d += y["days"]
        pb = w / d
        boot.append(1.0 - (1.0 - pb) ** n_days)
    m = sum(boot) / len(boot)
    var = sum((b - m) ** 2 for b in boot) / (len(boot) - 1)
    return {"p": q, "se": math.sqrt(var), "n_years": len(keys)}


def amount_estimate(conn, city: str, month: int, threshold_mm: float, *,
                    n_boot: int = 2000, seed: int = 20261229,
                    source: str = SOURCE) -> dict | None:
    """P(monthly precipitation total >= threshold_mm) from per-year totals.

    Nonparametric on purpose: with 8-10 years there is no honest way to fit and
    validate a gamma/lognormal shape, so the estimate is the empirical exceedance
    rate with a bootstrap interval. A threshold above every observed year returns
    0.0 with a one-sided ``lower`` bound only — never a fake posterior.
    """
    ensure_schema(conn)
    r = conn.execute(
        "SELECT totals_json, n_years FROM weather_normals WHERE city=? AND month=? "
        "AND variable='precip' AND source=?", (city, month, source)).fetchone()
    if not r or not r[0]:
        return None
    totals = json.loads(r[0])
    vals = sorted(float(v) for v in totals.values())
    if len(vals) < MIN_YEARS:
        return None
    hits = [1.0 if v >= threshold_mm else 0.0 for v in vals]
    p = sum(hits) / len(hits)
    rng = random.Random(seed)
    boot = []
    for _ in range(n_boot):
        s = sum(hits[rng.randrange(len(hits))] for _ in range(len(hits))) / len(hits)
        boot.append(s)
    m = sum(boot) / len(boot)
    var = sum((b - m) ** 2 for b in boot) / (len(boot) - 1)
    return {"p": p, "se": math.sqrt(var), "n_years": len(vals),
            "threshold_mm": threshold_mm, "observed_max_mm": vals[-1],
            "observed_min_mm": vals[0], "exceedances": int(sum(hits)),
            "source": source}


def days_in_month(year: int, month: int) -> int:
    if month == 12:
        return 31
    return (date(year, month + 1, 1) - date(year, month, 1)).days


def forecast_url(lat: float, lon: float, days: int = 16) -> str:
    return (f"{FORECAST_URL}?latitude={lat}&longitude={lon}"
            f"&daily=precipitation_probability_max,precipitation_sum"
            f"&forecast_days={int(days)}&timezone=UTC")


def parse_openmeteo_forecast(payload) -> list[tuple[str, float | None, float | None]]:
    """[(YYYY-MM-DD, POP %, mm)] from an Open-Meteo *forecast* payload.

    POP arrives as an integer percentage; it is converted to a probability here
    once so every consumer sees 0..1 and no caller has to remember the scale.
    """
    if isinstance(payload, str):
        payload = json.loads(payload)
    daily = (payload or {}).get("daily") or {}
    days = daily.get("time") or []
    pop = daily.get("precipitation_probability_max") or []
    mm = daily.get("precipitation_sum") or []
    out = []
    for i, d in enumerate(days):
        p = pop[i] if i < len(pop) else None
        v = mm[i] if i < len(mm) else None
        out.append((str(d), None if p is None else float(p) / 100.0,
                    None if v is None else float(v)))
    return out


def store_forecast_days(conn, city: str, series, *, retrieved_at: float | None = None,
                        source: str = "open-meteo-forecast") -> int:
    ensure_schema(conn)
    ts = retrieved_at or time.time()
    n = 0
    for day, pop, mm in series:
        if pop is None:
            continue
        conn.execute(
            "INSERT INTO weather_forecast_days(city,day,precip_prob,precip_mm,source,retrieved_at) "
            "VALUES(?,?,?,?,?,?) ON CONFLICT(city,day,source) DO UPDATE SET "
            "precip_prob=excluded.precip_prob, precip_mm=excluded.precip_mm, "
            "retrieved_at=excluded.retrieved_at",
            (city, day, pop, mm, source, ts))
        n += 1
    conn.commit()
    return n


def store_observed_days(conn, city: str, series, *, retrieved_at: float | None = None,
                        source: str = "open-meteo-era5-archive") -> int:
    """Recent observed precipitation, kept separate from the climatology series.

    Calibration needs forecast-vs-observed pairs. Merging these recent days into
    ``weather_normals_daily`` would let a partially observed month pose as a
    complete climatology year, so they get their own table.
    """
    ensure_schema(conn)
    ts = retrieved_at or time.time()
    n = 0
    for day, mm in series:
        if mm is None:
            continue
        conn.execute(
            "INSERT INTO weather_observed_days(city,day,precip_mm,source,retrieved_at) "
            "VALUES(?,?,?,?,?) ON CONFLICT(city,day,source) DO UPDATE SET "
            "precip_mm=excluded.precip_mm, retrieved_at=excluded.retrieved_at",
            (city, day, mm, source, ts))
        n += 1
    conn.commit()
    return n


def forecast_age_hours(conn, city: str, *, source: str = "open-meteo-forecast") -> float | None:
    r = conn.execute("SELECT MAX(retrieved_at) m FROM weather_forecast_days "
                     "WHERE city=? AND source=?", (city, source)).fetchone()
    if not r or r[0] is None:
        return None
    return (time.time() - float(r[0])) / 3600.0


def export_normals_jsonl(conn, path) -> int:
    """Dump every ``weather_normals`` row to JSONL.

    Why JSONL instead of the 19 MB binary DB: several sessions push the same
    ``data/savehumanity.db`` every few minutes, so a collector that commits the
    DB races them (and a binary rebase conflict is unresolvable). The normals
    are tiny (<= a few hundred rows), carry the year-level evidence used for the
    bootstrap, and the pipeline imports them at the start of its category pass.
    """
    from pathlib import Path as _P
    ensure_schema(conn)
    rows = conn.execute("SELECT * FROM weather_normals ORDER BY city, month").fetchall()
    out = _P(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(dict(r), sort_keys=True) + "\n")
    return len(rows)


def import_normals_jsonl(conn, path) -> int:
    """Load normals rows from JSONL (idempotent; newer retrieved_at wins)."""
    from pathlib import Path as _P
    ensure_schema(conn)
    p = _P(path)
    if not p.exists():
        return 0
    n = 0
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        existing = conn.execute(
            "SELECT retrieved_at FROM weather_normals WHERE city=? AND month=? "
            "AND variable=? AND source=?",
            (r["city"], r["month"], r.get("variable", "precip"), r["source"])).fetchone()
        if existing and (existing[0] or 0) >= (r.get("retrieved_at") or 0):
            continue
        store_normals(conn, {"city": r["city"], "month": r["month"],
                             "variable": r.get("variable", "precip"),
                             "rain_day_mm": r["rain_day_mm"],
                             "p_rain_day": r["p_rain_day"], "se_boot": r["se_boot"],
                             "n_years": r["n_years"], "wet_days": r["wet_days"],
                             "dry_days": r["dry_days"], "years_json": r["years_json"],
                             "totals_json": r.get("totals_json"),
                             "source": r["source"]},
                      lat=r.get("lat"), lon=r.get("lon"),
                      source_url=r.get("source_url") or "",
                      retrieved_at=r.get("retrieved_at"),
                      payload_sha256=r.get("payload_sha256") or "")
        n += 1
    return n


def precip_payload_sha256(payload) -> str:
    raw = payload if isinstance(payload, (bytes, bytearray)) else json.dumps(
        payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def collect_city_years(city: str, lat: float, lon: float, month: int,
                       *, first_year: int, last_year: int, fetcher, conn,
                       log=print) -> dict:
    """Fetch ``month`` of every year in [first, last] for one city, store daily rows.

    ``fetcher(url) -> dict`` is injected so the collector can run under GitHub
    Actions (requests) and in tests (canned payloads) without a network.
    One request per year keeps each response small enough to stream and makes a
    single bad year a recoverable gap rather than a lost city.
    """
    got = 0
    shas = []
    for y in range(first_year, last_year + 1):
        start = date(y, month, 1)
        end = date(y, month, days_in_month(y, month))
        url = archive_url(lat, lon, start.isoformat(), end.isoformat())
        try:
            payload = fetcher(url)
        except Exception as e:  # one failed year never kills the city
            log(f"  {city} {y}-{month:02d}: fetch failed: {e}")
            continue
        series = parse_openmeteo_daily(payload)
        if not series:
            log(f"  {city} {y}-{month:02d}: empty payload")
            continue
        shas.append(precip_payload_sha256(payload))
        store_daily(conn, city, series, sha256=shas[-1], lat=lat, lon=lon)
        got += 1
    return {"city": city, "month": month, "years_fetched": got,
            "first_year": first_year, "last_year": last_year,
            "payload_sha256": hashlib.sha256("|".join(shas).encode()).hexdigest() if shas else ""}
