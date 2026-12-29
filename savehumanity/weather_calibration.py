"""Forecast-pop calibration: does a POP of 40% actually rain 40% of the time?

Why this module exists
----------------------
A forecast-derived probability has no Monte Carlo standard error, so the
`SAMPLE_MC` gate (10,000 sims, stderr <= 0.005) can never be satisfied by it —
no honest forecast estimator reaches that bar. The meaningful evidence is the
*empirical* calibration of the provider's POP against observed days at the same
city: how often did it actually rain when the forecast said 40%?

What it produces
----------------
``weather_calibration`` rows per (city, bucket): matched pairs n, observed rain
rate, the binomial standard error of that rate, and the Brier contribution.
Those numbers feed `SAMPLE_MC` (n = matched pairs, stderr = hit-rate SE) and the
reliability table in the weather report.

Rule enforced: a bucket with fewer than ``MIN_PAIRS_PER_BUCKET`` pairs is
reported but flagged ``usable = 0``, and the model layer only consumes usable
buckets. A 2-of-3 bucket is not evidence.
"""
from __future__ import annotations

import math
from datetime import date, timedelta

from .weather_normals import RAIN_DAY_MM, ensure_schema

MIN_PAIRS_PER_BUCKET = 20
BUCKETS = ((0.0, 0.10), (0.10, 0.25), (0.25, 0.40), (0.40, 0.60),
           (0.60, 0.75), (0.75, 0.90), (0.90, 1.01))

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS weather_calibration (
  city TEXT NOT NULL, bucket_lo REAL NOT NULL, bucket_hi REAL NOT NULL,
  n_pairs INTEGER, observed_rate REAL, stderr REAL, brier REAL,
  usable INTEGER, source TEXT, computed_at REAL,
  PRIMARY KEY (city, bucket_lo, bucket_hi)
);
"""


def bucket_for(p: float) -> tuple[float, float] | None:
    for lo, hi in BUCKETS:
        if lo <= p < hi:
            return lo, hi
    return None


def matched_pairs(conn, *, max_days_back: int = 120) -> list[dict]:
    """Join stored forecast POPs to observed rain on the same city/day.

    Only days that are BOTH forecast and observed are used; a missing observation
    is excluded rather than counted as dry (counting it dry would bias every
    bucket downward and make the forecast look over-confident).
    """
    ensure_schema(conn)
    conn.executescript(SCHEMA_SQL)
    cutoff = (date.today() - timedelta(days=max_days_back)).isoformat()
    rows = conn.execute(
        "SELECT f.city, f.day, f.precip_prob, o.precip_mm "
        "FROM weather_forecast_days f JOIN weather_observed_days o "
        "ON o.city = f.city AND o.day = f.day "
        "WHERE f.precip_prob IS NOT NULL AND o.precip_mm IS NOT NULL AND f.day >= ?",
        (cutoff,)).fetchall()
    return [{"city": r[0], "day": r[1], "pop": float(r[2]),
             "observed_rain": 1.0 if float(r[3]) >= RAIN_DAY_MM else 0.0}
            for r in rows]


def compute_calibration(conn, *, max_days_back: int = 120) -> dict:
    """Rebuild weather_calibration from the stored pairs. Idempotent."""
    import time as _time
    pairs = matched_pairs(conn, max_days_back=max_days_back)
    by: dict[tuple[str, float, float], list[dict]] = {}
    for p in pairs:
        b = bucket_for(p["pop"])
        if b is None:
            continue
        by.setdefault((p["city"], b[0], b[1]), []).append(p)
    stored = 0
    for (city, lo, hi), rows in by.items():
        n = len(rows)
        rate = sum(r["observed_rain"] for r in rows) / n
        se = math.sqrt(max(rate * (1 - rate), 1e-12) / n)
        brier = sum((r["pop"] - r["observed_rain"]) ** 2 for r in rows) / n
        conn.execute(
            "INSERT OR REPLACE INTO weather_calibration(city,bucket_lo,bucket_hi,n_pairs,"
            "observed_rate,stderr,brier,usable,source,computed_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (city, lo, hi, n, rate, se, brier,
             1 if n >= MIN_PAIRS_PER_BUCKET else 0,
             "open-meteo-forecast vs era5-observed", _time.time()))
        stored += 1
    conn.commit()
    return {"pairs": len(pairs), "buckets": stored,
            "usable_buckets": sum(1 for (c, lo, hi) in by
                                  if len(by[(c, lo, hi)]) >= MIN_PAIRS_PER_BUCKET)}


def evidence_for(conn, city: str, pop: float) -> dict | None:
    """Empirical evidence behind a POP bucket for this city, or None."""
    b = bucket_for(pop)
    if b is None:
        return None
    r = conn.execute(
        "SELECT n_pairs, observed_rate, stderr, brier, usable FROM weather_calibration "
        "WHERE city=? AND bucket_lo=? AND bucket_hi=?", (city, b[0], b[1])).fetchone()
    if not r:
        return None
    return {"bucket": b, "n_pairs": r[0], "observed_rate": r[1], "stderr": r[2],
            "brier": r[3], "usable": bool(r[4])}


def export_calibration_jsonl(conn, path) -> int:
    """Dump calibration buckets to JSONL (same reason as normals: the binary DB
    is pushed by many sessions every few minutes and cannot be raced)."""
    import json as _json
    import time as _time
    from pathlib import Path as _P
    ensure_schema(conn)
    conn.executescript(SCHEMA_SQL)
    rows = conn.execute("SELECT * FROM weather_calibration ORDER BY city, bucket_lo").fetchall()
    out = _P(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(_json.dumps(dict(r), sort_keys=True) + "\n")
    return len(rows)


def import_calibration_jsonl(conn, path) -> int:
    from pathlib import Path as _P
    import json as _json
    ensure_schema(conn)
    conn.executescript(SCHEMA_SQL)
    p = _P(path)
    if not p.exists():
        return 0
    n = 0
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = _json.loads(line)
        except ValueError:
            continue
        existing = conn.execute(
            "SELECT computed_at FROM weather_calibration WHERE city=? AND bucket_lo=? "
            "AND bucket_hi=?", (r["city"], r["bucket_lo"], r["bucket_hi"])).fetchone()
        if existing and (existing[0] or 0) >= (r.get("computed_at") or 0):
            continue
        conn.execute(
            "INSERT OR REPLACE INTO weather_calibration(city,bucket_lo,bucket_hi,n_pairs,"
            "observed_rate,stderr,brier,usable,source,computed_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (r["city"], r["bucket_lo"], r["bucket_hi"], r["n_pairs"], r["observed_rate"],
             r["stderr"], r["brier"], r["usable"], r.get("source"), r.get("computed_at")))
        n += 1
    conn.commit()
    return n
