"""Live weather tracking: Kalshi weather markets x NWS forecast revisions.

Per run: discover weather markets, resolve their city (title heuristic,
flagged), fetch the NWS hourly forecast, persist a snapshot per city,
diff against the previous snapshot, and measure price lag against stored
ticks (event time = snapshot retrieval time — an approximation flagged
in every output). This accumulates the IMP-03 evidence base; it does not
place trades (settlement-rule clarity per market is gate G10's job).
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from ..collectors.weather_nws import (diff_revisions, fetch_hourly_forecast,
                                      fetch_station_observations)
from ..timeutil import epoch_s, now_iso, now_utc
from .weather_strategy import (DEFAULT_REVISION_THRESHOLD, FULL_DAY_MIN_HOURS,
                               measure_lags,
                               prob_interval_cross, prob_threshold_cross,
                               revision_events, revision_events_interval,
                               score_weather_probs)

# Approximate city centroids used ONLY to resolve an NWS gridpoint
# (NWS rounds to its 2.5km grid; centroid precision is sufficient).
# These are generic geographic references, not market data.
CITY_COORDS = {
    "chicago": (41.8781, -87.6298), "new york": (40.7128, -74.0060),
    "los angeles": (34.0522, -118.2437), "san francisco": (37.7749, -122.4194),
    "denver": (39.7392, -104.9903), "miami": (25.7617, -80.1918),
    "dallas": (32.7767, -96.7970), "houston": (29.7604, -95.3698),
    "seattle": (47.6062, -122.3321), "boston": (42.3601, -71.0589),
    "phoenix": (33.4484, -112.0740), "atlanta": (33.7490, -84.3880),
    "las vegas": (36.1699, -115.1398), "austin": (30.2672, -97.7431),
    "minneapolis": (44.9778, -93.2650), "detroit": (42.3314, -83.0458),
}


def is_weather_market(q) -> bool:
    series = (getattr(q, "series_ticker", "") or "").upper()
    text = f"{getattr(q,'category','')} {series} {getattr(q,'ticker','')}".upper()
    if any(tok in text for tok in ("WEATHER", "TEMP", "RAIN", "SNOW", "HURRICANE")):
        return True
    # Kalshi temperature series pattern: KXHIGH<city> / KXLOW<city> etc.
    return series.startswith(("KXHIGH", "KXLOW")) or "KXHIGH" in text or "KXLOW" in text


def city_of_market(q) -> str | None:
    hay = f"{getattr(q, 'title', '')} {getattr(q, 'subtitle', '')} {getattr(q, 'rules_primary', '')}".lower()
    for city in CITY_COORDS:
        if city in hay:
            return city
    return None


def event_looks_weather(ev: dict) -> bool:
    text = f"{ev.get('category','')} {ev.get('series_ticker','')} {ev.get('title','')} {ev.get('sub_title','')}".upper()
    return any(tok in text for tok in ("WEATHER", "TEMP", "RAIN", "SNOW", "HURRICANE")) \
        or "KXHIGH" in text or "KXLOW" in text


def parse_threshold(text: str):
    """(value_f, above) for clean single-threshold phrasings in market text
    ('above 32°', '32° or above', 'below 32°', '32° or below').
    Returns None for anything else — including range/bracket phrasings
    ('between 30 and 32°'), which we refuse to guess at (G10 honesty)."""
    t = (text or "").lower()
    m = re.search(r"(?:above|over|exceed(?:s)?|at least|>=?)\s*(\d+(?:\.\d+)?)\s*(?:°|deg)", t)
    if m:
        return float(m.group(1)), True
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°f|degrees?|°)\s*(?:or above|or higher|above|or more)", t)
    if m:
        return float(m.group(1)), True
    m = re.search(r"(?:below|under|at most|<=?)\s*(\d+(?:\.\d+)?)\s*(?:°|deg)", t)
    if m:
        return float(m.group(1)), False
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°f|degrees?|°)\s*(?:or below|or lower|below|or less)", t)
    if m:
        return float(m.group(1)), False
    return None


def parse_threshold_f(title: str) -> float | None:
    """Backward-compatible value-only wrapper."""
    p = parse_threshold(title)
    return p[0] if p else None


def parse_interval(text: str):
    """(lo_f, hi_f) for explicit bracket text actually returned by the
    exchange ('50° to 51°'). Returns None unless both bounds are stated
    as temperatures with lo<hi — we never infer bounds from tickers
    (verified: ticker T51 carries text '52° or above')."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°f|degrees?|°)\s*(?:to|–|—|-)\s*"
                  r"(\d+(?:\.\d+)?)\s*(?:°f|degrees?|°)", (text or "").lower())
    if not m:
        return None
    lo, hi = float(m.group(1)), float(m.group(2))
    return (lo, hi) if lo < hi else None


def _parse_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _forecast_at(hourly: list[dict], expires_iso: str | None):
    """Hourpoint governing market expiry: last period starting at/before
    expiry, else the nearest period. Returns (valid_iso, temp_f) or None."""
    target = _parse_iso(expires_iso)
    best = None
    for r in hourly:
        st = _parse_iso(r.get("start_iso"))
        temp = r.get("temperature_f")
        if st is None or temp is None:
            continue
        if target is None or st <= target:
            if best is None or st > best[0]:
                best = (st, r["start_iso"], float(temp))
    if best is None:  # expiry before all periods: nearest available
        for r in hourly:
            st = _parse_iso(r.get("start_iso"))
            if st is not None and r.get("temperature_f") is not None:
                return r["start_iso"], float(r["temperature_f"])
        return None
    return best[1], best[2]


# Kalshi KXHIGH settlement stations (named in market rules_primary);
# ICAO ids for IMP-06 observed-extreme calibration.
CITY_STATIONS = {
    "new york": "KNYC", "chicago": "KMDW", "miami": "KMIA", "los angeles": "KLAX",
}


def _daily_extremes_full(hourly: list[dict]) -> dict:
    """{local_date_iso: (max_f, min_f, n_hours)} over hourly forecast rows."""
    by_date: dict[str, list[float]] = {}
    for r in hourly:
        st = _parse_iso(r.get("start_iso"))
        temp = r.get("temperature_f")
        if st is None or temp is None:
            continue
        by_date.setdefault(st.date().isoformat(), []).append(float(temp))
    return {d: (max(v), min(v), len(v)) for d, v in by_date.items()}


def _daily_extremes(hourly: list[dict]) -> dict:
    """{local_date_iso: (max_f, min_f)} over hourly forecast rows."""
    return {d: (mx, mn) for d, (mx, mn, _n) in _daily_extremes_full(hourly).items()}


# A forecast day counts as FULL-DAY coverage only at >=20 hourly points.
# (Turn-11 fix: turn-10 joined completed observed days against extremes
# from snapshots issued after most of that day had passed, so fc_day_max
# covered evening hours only — e.g. LA 2026-12-27 fc max 56°F vs observed
# 71.6°F. Calibration now joins against extremes recorded in
# forecast_extremes.jsonl at ISSUE time, full-coverage days only.)
FORECAST_FULL_DAY_MIN_HOURS = FULL_DAY_MIN_HOURS


def _day_aggregates(hourly: list[dict], valid_iso: str | None):
    """(forecast_day_max_f, forecast_day_min_f) over the LOCAL date of
    valid_iso. Daily-high/low markets settle on the day's extreme, not the
    temperature at one hourpoint — aggregates let OOS diagnosis test that
    modelling choice without refetching forecasts."""
    target = _parse_iso(valid_iso)
    if target is None:
        return None, None
    day = target.date()
    temps = []
    for r in hourly:
        st = _parse_iso(r.get("start_iso"))
        temp = r.get("temperature_f")
        if st is not None and temp is not None and st.date() == day:
            temps.append(float(temp))
    if not temps:
        return None, None
    return max(temps), min(temps)


def _append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, default=str) + "\n")


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def track_weather(markets, ticks_by_ticker: dict[str, list[dict]], snapshots_dir: Path,
                  *, fetch_fn=fetch_hourly_forecast, outcome_markets=None,
                  obs_fn=fetch_station_observations) -> dict:
    """outcome_markets: settled quotes joined ONLY for outcome resolution
    (OOS scoring). They never enter prob tracking (no lookahead rows for
    already-resolved markets) and never count as seen weather markets."""
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    from collections import Counter
    weather_dir = snapshots_dir.parent
    revisions_path = weather_dir / "revisions.jsonl"
    rev_events_path = weather_dir / "revision_events.jsonl"
    probs_path = weather_dir / "model_probs.jsonl"
    calib_path = weather_dir / "calibration.jsonl"
    _cal_all = _load_jsonl(calib_path)
    # Only valid (full-coverage) rows block re-joins; legacy turn-10 rows
    # without fc_hours were computed from partial-day forecasts and must
    # neither block a correct row nor enter calibration_stats.
    calib_keys = {(r.get("city"), r.get("local_date")) for r in _cal_all
                  if (r.get("fc_hours") or 0) >= FORECAST_FULL_DAY_MIN_HOURS}
    calib_excluded_incomplete = len(_cal_all) - len(calib_keys)
    # Forecast-extremes ledger (recorded at issue time, this run's appends
    # deliberately excluded from this run's joins: candidate forecasts for
    # a completed date must have been issued before that date completed).
    fc_ext_path = weather_dir / "forecast_extremes.jsonl"
    fc_ledger = _load_jsonl(fc_ext_path)
    fc_ledger_keys = {(r.get("city"), r.get("target_date"),
                       str(r.get("issued_iso", ""))[:10]) for r in fc_ledger}
    fc_candidates: dict[tuple, list[dict]] = {}
    for r in fc_ledger:
        if (r.get("fc_hours") or 0) >= FORECAST_FULL_DAY_MIN_HOURS:
            fc_candidates.setdefault((r.get("city"), r.get("target_date")), []).append(r)
    cat_counts = Counter((getattr(q, "category", "") or "(empty)") for q in markets)
    series_counts = Counter((getattr(q, "series_ticker", "") or "(empty)") for q in markets)
    summary = {"weather_markets": 0, "snapshots": 0, "revision_events": 0,
               "revisions_logged": 0, "material_revision_events": 0,
               "model_probs_tracked": 0, "model_probs_total": 0,
               "calibration_rows_added": 0, "obs_cities_failed": 0,
              "calibration_excluded_incomplete": calib_excluded_incomplete,
              "forecast_extremes_recorded": 0,
               "probs_skipped_no_threshold": 0, "probs_skipped_no_valid": 0,
               "lag_events": [], "oos_weather": {"n": 0, "note": "no resolved tracked markets yet"},
               "subtitle_samples": [], "_forecasts": {}, "notes": [],
               "markets_scanned": len(markets),
               "categories_seen": dict(cat_counts.most_common(15)),
               "series_seen_top": dict(series_counts.most_common(15))}
    now_s = epoch_s(now_utc())
    by_city: dict[str, list] = {}
    for q in markets:
        if not is_weather_market(q):
            continue
        summary["weather_markets"] += 1
        city = city_of_market(q)
        if not city:
            summary["notes"].append(f"{q.ticker}: city not resolved from title (heuristic limit)")
            continue
        by_city.setdefault(city, []).append(q)
        if getattr(q, "subtitle", "") and len(summary["subtitle_samples"]) < 5:
            summary["subtitle_samples"].append({"ticker": q.ticker, "subtitle": q.subtitle})
    for city, qs in sorted(by_city.items()):
        lat, lon = CITY_COORDS[city]
        try:
            hourly, prov = fetch_fn(lat, lon)
        except Exception as e:
            summary["notes"].append(f"{city}: NWS fetch failed: {e}")
            continue
        snap_path = snapshots_dir / f"nws-{city.replace(' ', '-')}.json"
        issued = now_iso()
        prev = None
        if snap_path.exists():
            try:
                prev = json.loads(snap_path.read_text(encoding="utf-8")).get("hourly")
            except (ValueError, OSError):
                prev = None
        snap_path.write_text(json.dumps(
            {"city": city, "lat": lat, "lon": lon, "retrieved_iso": issued,
             "provenance": prov.to_dict() if hasattr(prov, "to_dict") else {},
             "hourly": hourly}, indent=1, default=str), encoding="utf-8")
        summary["snapshots"] += 1
        diffs = diff_revisions(prev, hourly) if prev else []
        summary["revision_events"] += len(diffs)
        if diffs:
            _append_jsonl(revisions_path,
                          {"ts_iso": issued, "city": city, "diffs": diffs})
            summary["revisions_logged"] += 1
        source_url = getattr(prov, "source_url", "") or ""
        summary["_forecasts"][city] = {"current": hourly, "prev": prev,
                                       "source_url": source_url, "retrieved_iso": issued}
        # IMP-06 step 2 (turn-11 design): record this issue's FULL-DAY
        # forecast extremes in a ledger at issue time. Calibration joins
        # (below, and in later runs) use ONLY ledger rows issued in prior
        # runs — a completed observed date can then never be scored
        # against a forecast that only saw part of that day.
        station = CITY_STATIONS.get(city)
        if station:
            for _dstr, (_mx, _mn, _nh) in sorted(_daily_extremes_full(hourly).items()):
                if _nh < FORECAST_FULL_DAY_MIN_HOURS:
                    continue
                _fkey = (city, _dstr, issued[:10])
                if _fkey in fc_ledger_keys:
                    continue
                _append_jsonl(fc_ext_path, {
                    "city": city, "target_date": _dstr,
                    "fc_day_max_f": _mx, "fc_day_min_f": _mn, "fc_hours": _nh,
                    "issued_iso": issued,
                    "forecast_source_url": source_url})
                fc_ledger_keys.add(_fkey)
                summary["forecast_extremes_recorded"] += 1
            try:
                obs_rows, obs_prov = obs_fn(station)
                obs_by_date: dict[str, list[float]] = {}
                for o in obs_rows:
                    st = _parse_iso(o.get("timestamp_iso"))
                    if st is not None and o.get("temperature_f") is not None:
                        obs_by_date.setdefault(st.date().isoformat(), []).append(float(o["temperature_f"]))
                if obs_by_date:
                    latest_date = max(obs_by_date)  # today: incomplete day, excluded
                    for dstr in sorted(obs_by_date):
                        if dstr == latest_date or len(obs_by_date[dstr]) < 12:
                            continue
                        cands = fc_candidates.get((city, dstr))
                        if not cands:
                            continue  # no prior full-day forecast recorded: no join, no guess
                        key = (city, dstr)
                        if key in calib_keys:
                            continue
                        # Latest prior issue (shortest lead) among full-day forecasts.
                        fc = max(cands, key=lambda r: (str(r.get("issued_iso", "")),
                                                       r.get("fc_hours") or 0))
                        fc_max, fc_min = fc["fc_day_max_f"], fc["fc_day_min_f"]
                        ob_max = max(obs_by_date[dstr])
                        ob_min = min(obs_by_date[dstr])
                        _append_jsonl(calib_path, {
                            "city": city, "station_id": station, "local_date": dstr,
                            "fc_day_max_f": fc_max, "fc_day_min_f": fc_min,
                            "fc_hours": fc.get("fc_hours"),
                            "fc_issued_iso": fc.get("issued_iso"),
                            "obs_day_max_f": ob_max, "obs_day_min_f": ob_min,
                            "err_max_f": round(fc_max - ob_max, 1),
                            "err_min_f": round(fc_min - ob_min, 1),
                            "obs_count": len(obs_by_date[dstr]),
                            "obs_source_url": getattr(obs_prov, "source_url", "") or "",
                            "retrieved_iso": issued})
                        calib_keys.add(key)
                        summary["calibration_rows_added"] += 1
            except Exception as e:
                summary["obs_cities_failed"] += 1
                summary["notes"].append(f"{city}: station observations failed: {e}")
        for q in qs:
            text = (f"{getattr(q, 'title', '')} {getattr(q, 'subtitle', '')} "
                    f"{getattr(q, 'rules_primary', '')}")
            thr_info = parse_threshold(text)
            interval = None if thr_info else parse_interval(text)
            if thr_info is None and interval is None:
                summary["probs_skipped_no_threshold"] += 1
                continue
            kind = "threshold" if thr_info else "interval"
            spec: dict = {}
            if thr_info:
                spec = {"threshold_f": thr_info[0], "threshold_above": thr_info[1]}
            else:
                spec = {"lo_f": interval[0], "hi_f": interval[1]}
            # Material per-market probability revisions (preregistered
            # threshold) become lag-harness events, persisted so later
            # runs can measure reaction once ticks span the window.
            if prev:
                revs = (revision_events(prev, hourly, threshold_value=thr_info[0],
                                        above=thr_info[1])
                        if thr_info else
                        revision_events_interval(prev, hourly, lo=interval[0], hi=interval[1]))
                for rev in revs:
                    if abs(rev.shift) >= DEFAULT_REVISION_THRESHOLD:
                        _append_jsonl(rev_events_path, {
                            "ticker": q.ticker, "city": city, "kind": kind, **spec,
                            "valid_iso": rev.valid_iso, "issued_iso": issued,
                            "event_epoch_s": now_s, "event_time_note":
                                "retrieval time approximates revision time (flagged)",
                            "old_prob": round(rev.old_prob, 4),
                            "new_prob": round(rev.new_prob, 4),
                            "shift": round(rev.shift, 4)})
                        summary["material_revision_events"] += 1
            # Model-probability tracking row (feeds OOS scoring = gate G5).
            at = _forecast_at(hourly, getattr(q, "expires_iso", None))
            if at is None:
                summary["probs_skipped_no_valid"] += 1
                continue
            valid_iso, temp_f = at
            prob = (prob_threshold_cross(temp_f, thr_info[0], above=thr_info[1])
                    if thr_info else
                    prob_interval_cross(temp_f, interval[0], interval[1]))
            day_max_f, day_min_f = _day_aggregates(hourly, valid_iso)
            _append_jsonl(probs_path, {
                "ts_iso": issued, "ticker": q.ticker, "city": city, "kind": kind, **spec,
                "valid_iso": valid_iso, "forecast_f": temp_f,
                "forecast_day_max_f": day_max_f, "forecast_day_min_f": day_min_f,
                "prob_model": round(prob, 4), "price_mid": q.mid,
                "prob_source_url": source_url})
            summary["model_probs_tracked"] += 1
    # Lag re-measurement over ALL logged material events (event time =
    # retrieval time, flagged). Events whose 6h post window has not yet
    # elapsed in stored ticks report measured=0 honestly.
    events_by_ticker: dict[str, list[dict]] = {}
    for row in _load_jsonl(rev_events_path):
        events_by_ticker.setdefault(row.get("ticker", ""), []).append(row)
    for ticker, rows in sorted(events_by_ticker.items()):
        ticks = ticks_by_ticker.get(ticker, [])
        evs = [{"event_epoch_s": r.get("event_epoch_s", 0),
                "old_prob": r.get("old_prob", 0.0), "new_prob": r.get("new_prob", 0.0)}
               for r in rows]
        res = measure_lags(evs, ticks) if ticks else {"n_with_lag": 0, "median_half_reaction_minutes": None}
        summary["lag_events"].append({
            "ticker": ticker, "city": rows[0].get("city", ""),
            "revisions": len(rows), "measured": res.get("n_with_lag", 0),
            "median_half_reaction_minutes": res.get("median_half_reaction_minutes"),
            "note": "event time approximated by snapshot retrieval (flagged)"})
    # OOS scoring: tracked probs joined to outcomes visible in this scan.
    # Outcomes are ALSO persisted (first-seen) so offline diagnosis never
    # depends on ephemeral in-run joins.
    prob_rows = _load_jsonl(probs_path)
    summary["model_probs_total"] = len(prob_rows)
    outcomes = {q.ticker: str(getattr(q, "result", "") or "").lower()
                for q in list(markets) + list(outcome_markets or [])
                if getattr(q, "result", None)}
    outcomes_path = weather_dir / "outcomes.jsonl"
    known_outcomes = {r.get("ticker") for r in _load_jsonl(outcomes_path)}
    for tk, res in sorted(outcomes.items()):
        if tk not in known_outcomes:
            _append_jsonl(outcomes_path, {"ticker": tk, "result": res,
                                          "first_seen_iso": now_iso()})
    summary["outcomes_total"] = len(_load_jsonl(outcomes_path))
    pairs = []
    for r in prob_rows:
        out = outcomes.get(r.get("ticker", ""))
        if out in ("yes", "no") and r.get("price_mid") is not None:
            pairs.append((float(r["prob_model"]), float(r["price_mid"]), out == "yes"))
    if pairs:
        summary["oos_weather"] = score_weather_probs(pairs)
    return summary
