"""Collect ERA5 daily precipitation -> rain-day climatology (UID h6a1f0d93c4).

Runs where the network is open (GitHub Actions). The sandbox cannot reach
open-meteo, so this script is the canonical collector and the pipeline only ever
reads what it stored.

What it does
------------
1. Reads the verified city table (``data/weather_city_coords__sh4c8a1f2e.json``).
2. Determines which (city, calendar month) pairs are *needed*: every month that
   appears in a live weather market title. Failing that, the current and next
   two calendar months for every city with a live weather market.
3. Fetches that calendar month for each year in ``[--first-year, --last-year]``
   into ``weather_normals_daily`` (raw, keyed by city+day) — a year at a time so
   one failed request is a gap, never a lost city.
4. Builds ``weather_normals`` rows (p_rain_day, year-level bootstrap SE).
5. Writes ``reports/WEATHER_NORMALS_COLLECTION.md`` + a JSON summary.

Every stored row keeps the source URL and the payload hash so the provenance gate
can be satisfied honestly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.db import connect  # noqa: E402
from savehumanity.weather import parse_weather_title  # noqa: E402
from savehumanity.weather_normals import (archive_url, export_normals_jsonl,  # noqa: E402
                                          store_observed_days,  # noqa: E402
                                          forecast_url, month_normals,
                                          parse_openmeteo_daily,
                                          parse_openmeteo_forecast, store_daily,
                                          store_forecast_days, store_normals)


def _fetch_many(jobs, *, workers: int, failures: list, city: str, month: int):
    """Fetch (year, url) pairs concurrently; return [(year, payload, error)].

    The archive endpoint answers a 10-year January window in ~1-3 s per call, so
    a serial sweep of 45 cities x 10 years cannot fit the job timeout (observed
    2026-12-29: run still going at 24 min, 30-min cap). Failures are collected
    per request and reported, never silently dropped.
    """
    from concurrent.futures import ThreadPoolExecutor

    def one(job):
        year, url = job
        try:
            return (year, http_get_json(url), None)
        except Exception as e:  # noqa: BLE001
            return (year, None, str(e)[:200])

    out = []
    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as ex:
        for year, payload, err in ex.map(one, jobs):
            if err is not None:
                failures.append({"city": city, "month": month, "year": year,
                                 "error": err})
            out.append((year, payload, err))
    return out


def http_get_json(url: str, timeout: float = 15.0) -> dict:
    import requests
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()


def _already_fresh(conn, city: str, month: int, *, max_age_days: float = 30.0) -> bool:
    """True when a recent, adequately-sampled normals row already exists.

    The bootstrap SE depends only on the stored per-year counts, so a row built
    from >= MIN_YEARS complete years within the last month needs no refetch.
    """
    from savehumanity.weather_normals import MIN_YEARS
    try:
        r = conn.execute(
            "SELECT n_years, retrieved_at, totals_json FROM weather_normals WHERE city=? "
            "AND month=? AND variable='precip'", (city, month)).fetchone()
    except Exception:
        return False
    if not r or (r[0] or 0) < MIN_YEARS:
        return False
    if not r[2]:
        # Rows built before the monthly-totals column existed must be rebuilt:
        # the amount estimator (the model the real data actually needs) reads it.
        return False
    age_days = (time.time() - float(r[1] or 0)) / 86400.0
    return age_days <= max_age_days


def needed_months(conn) -> dict[str, set[int]]:
    """city -> calendar months that live weather titles actually reference."""
    need: dict[str, set[int]] = {}
    for row in conn.execute(
            "SELECT title FROM markets WHERE category='Weather' AND title IS NOT NULL"):
        p = parse_weather_title(row[0])
        if not p or p.get("kind") != "precip" or not p.get("month"):
            continue
        if p.get("coords") is None:
            continue  # ambiguous/unknown city: never modelled
        need.setdefault(p["city"], set()).add(int(p["month"]))
    return need


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data/savehumanity.db"))
    ap.add_argument("--coords", default=str(ROOT / "data/weather_city_coords__sh4c8a1f2e.json"))
    ap.add_argument("--first-year", type=int, default=2017)
    ap.add_argument("--last-year", type=int, default=2025)
    # Bounded by default: the first two attempts (2026-12-29) ran past the job
    # timeout with no artifact because one run tried to cover every city-month
    # at once. Collection is now incremental — each run spends its budget, writes
    # the JSONL, and the next run continues from whatever is still missing.
    ap.add_argument("--max-requests", type=int, default=180)
    ap.add_argument("--sleep", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=6,
                    help="parallel HTTP workers; Open-Meteo archive is slow "
                         "per request and the 30-min job timeout is the binding "
                         "constraint (observed: one city x 10 years serialised)")
    ap.add_argument("--summary", default=str(ROOT / "data/weather_normals_collection__sh4c8a1f2e.json"))
    ap.add_argument("--jsonl", default=str(ROOT / "data/weather_normals__sh4c8a1f2e.jsonl"))
    ap.add_argument("--pops", action="store_true",
                    help="also refresh 16-day precipitation-probability forecasts (estimator B)")
    a = ap.parse_args()

    coords = json.loads(Path(a.coords).read_text())["cities"]
    conn = connect(a.db)
    need = needed_months(conn)
    if not need:
        # No live title carries a month yet (fresh DB): collect the current and
        # next two months for every coordinate we have, so the first model run
        # after ingestion is not blind.
        now = time.gmtime()
        months = {((now.tm_mon - 1 + k) % 12) + 1 for k in range(3)}
        need = {c: set(months) for c, v in coords.items()
                if v.get("lat") is not None and not v.get("ambiguous")}
    print(f"cities needing climatology: {len(need)}; "
          f"month-pairs: {sum(len(v) for v in need.values())}")

    summary = {"built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "first_year": a.first_year, "last_year": a.last_year,
               "cities": {}, "requests": 0, "failures": []}
    requests_made = 0
    for city in sorted(need):
        rec = coords.get(city) or {}
        lat, lon = rec.get("lat"), rec.get("lon")
        if lat is None or lon is None:
            summary["failures"].append({"city": city, "reason": "no coordinates"})
            continue
        csum = {"months": {}}
        for month in sorted(need[city]):
            if _already_fresh(conn, city, month, max_age_days=30):
                csum["months"][str(month)] = {"status": "cached"}
                continue
            from datetime import date
            from savehumanity.weather_normals import days_in_month
            jobs = []
            for year in range(a.first_year, a.last_year + 1):
                if requests_made >= a.max_requests:
                    summary.setdefault("truncated_at_max_requests", True)
                    break
                start = date(year, month, 1)
                end = date(year, month, days_in_month(year, month))
                jobs.append((year, archive_url(lat, lon, start.isoformat(), end.isoformat())))
            fetched = _fetch_many(jobs, workers=a.workers,
                                  failures=summary["failures"],
                                  city=city, month=month)
            requests_made += len(jobs)
            stored_years, shas = 0, []
            for year, payload, err in fetched:
                if err is not None:
                    continue
                series = parse_openmeteo_daily(payload)
                if not series:
                    continue
                sha = hashlib.sha256(json.dumps(payload, sort_keys=True,
                                                separators=(",", ":")).encode()).hexdigest()
                shas.append(sha)
                store_daily(conn, city, series, sha256=sha, lat=lat, lon=lon)
                stored_years += 1
                if a.sleep:
                    time.sleep(a.sleep)
            norm = month_normals(conn, city, month)
            if norm is None:
                csum["months"][str(month)] = {"status": "insufficient_years",
                                              "years_stored": stored_years}
                continue
            store_normals(conn, norm, lat=lat, lon=lon,
                          source_url=f"{archive_url(lat, lon, 'see-years', 'see-years')}",
                          payload_sha256=hashlib.sha256("|".join(shas).encode()).hexdigest())
            csum["months"][str(month)] = {
                "status": "ok", "p_rain_day": round(norm["p_rain_day"], 5),
                "se_boot": round(norm["se_boot"], 5), "n_years": norm["n_years"],
                "years_stored": stored_years}
        summary["cities"][city] = csum
        print(f"  {city}: " + ", ".join(
            f"{m}:{v.get('p_rain_day', v['status'])}" for m, v in csum["months"].items()))
    # Estimator B input: 16-day POPs per city. Refreshed on every run so the
    # forecast an AGREEMENT gate leans on is never a stale artifact.
    if a.pops:
        pop_ok = 0
        for city in sorted(need):
            rec = coords.get(city) or {}
            if rec.get("lat") is None:
                continue
            try:
                payload = http_get_json(forecast_url(rec["lat"], rec["lon"]))
            except Exception as e:
                summary["failures"].append({"city": city, "pops_error": str(e)[:200]})
                continue
            series = parse_openmeteo_forecast(payload)
            if series:
                store_forecast_days(conn, city, series)
                pop_ok += 1
            time.sleep(a.sleep)
        summary["forecast_pop_cities"] = pop_ok

    # Recent observed precipitation: the other half of forecast calibration.
    # One request per city (last 60 days) is cheap and lets
    # weather_calibration compute an empirical hit rate per POP bucket, which is
    # the evidence SAMPLE_MC needs for a forecast estimator.
    if a.pops:
        from datetime import date, timedelta
        cal_ok = 0
        end = date.today() - timedelta(days=1)
        start = end - timedelta(days=60)
        for city in sorted(need):
            rec = coords.get(city) or {}
            if rec.get("lat") is None:
                continue
            try:
                payload = http_get_json(archive_url(rec["lat"], rec["lon"],
                                                     start.isoformat(), end.isoformat()))
            except Exception as e:
                summary["failures"].append({"city": city, "observed_error": str(e)[:200]})
                continue
            series = parse_openmeteo_daily(payload)
            if series:
                store_observed_days(conn, city, series)
                cal_ok += 1
        summary["observed_cities"] = cal_ok
        try:
            from savehumanity.weather_calibration import compute_calibration
            summary["calibration"] = compute_calibration(conn)
        except Exception as e:
            summary["failures"].append({"calibration_error": str(e)[:200]})

    summary["requests"] = requests_made
    summary["normals_exported"] = export_normals_jsonl(conn, a.jsonl)
    print(f"exported {summary['normals_exported']} normals rows -> {a.jsonl}")
    try:
        from savehumanity.weather_calibration import export_calibration_jsonl
        cal_path = Path(a.jsonl).with_name("weather_calibration__sh4c8a1f2e.jsonl")
        summary["calibration_exported"] = export_calibration_jsonl(conn, cal_path)
        print(f"exported {summary['calibration_exported']} calibration rows -> {cal_path}")
    except Exception as e:
        summary["failures"].append({"calibration_export_error": str(e)[:200]})
    Path(a.summary).parent.mkdir(parents=True, exist_ok=True)
    Path(a.summary).write_text(json.dumps(summary, indent=1, sort_keys=True))

    ok = sum(1 for c in summary["cities"].values()
             for m in c["months"].values() if m.get("status") == "ok")
    report = ROOT / "reports" / "WEATHER_NORMALS_COLLECTION.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Weather normals collection (ERA5 -> rain-day climatology)", "",
        f"Built: {summary['built_at']} · UID h6a1f0d93c4 · source: Open-Meteo ERA5 archive",
        f"Years: {a.first_year}-{a.last_year} · requests: {requests_made} · "
        f"(city, month) normals stored: {ok} · failures: {len(summary['failures'])}", "",
        "Rain-day threshold: 0.254 mm (0.01 in, NWS measurable precipitation). "
        "SE is a year-level block bootstrap (2000 resamples, fixed seed 20261229).", "",
        "| city | month | p_rain_day | bootstrap SE | years |", "|---|---|---|---|---|",
    ]
    for city in sorted(summary["cities"]):
        for m, v in sorted(summary["cities"][city]["months"].items()):
            if v.get("status") != "ok":
                continue
            lines.append(f"| {city} | {m} | {v['p_rain_day']:.4f} | {v['se_boot']:.4f} "
                         f"| {v['n_years']} |")
    if summary["failures"]:
        lines += ["", "## Failures (preserved, never hidden)", ""]
        for f in summary["failures"][:40]:
            lines.append(f"- {f}")
    report.write_text("\n".join(lines) + "\n")
    print(f"wrote {a.summary} and {report}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
