"""Weather METAR RMK T-group decoder & NWS observation/forecast analysis engine.

Verified real-world catch (2026-12-26):
The NWS JSON endpoint for KDEN returned temperature.value = null (qualityControl: "Z")
while the raw METAR string in the SAME JSON response contained "T00611167" (+6.1 C / -16.7 C).
Decoding the RMK T-group recovers exact 0.1 C precision for weather-market pricing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

METAR_TGROUP_RE = re.compile(r"\bT([01])(\d{3})([01])(\d{3})\b")
METAR_TEMP_DEW_RE = re.compile(r"\b(M?\d{2})/(M?\d{2})\b")
METAR_ALTIMETER_RE = re.compile(r"\bA(\d{4})\b")
METAR_WIND_RE = re.compile(r"\b(\d{3}|VRB)(\d{2,3})(?:G(\d{2,3}))?KT\b")
METAR_SLP_RE = re.compile(r"\bSLP(\d{3})\b")


def c_to_f(temp_c: float) -> float:
    return temp_c * 9.0 / 5.0 + 32.0


def parse_metar(raw_metar: str) -> dict[str, Any]:
    """Parse key temperature, dewpoint, wind, and pressure fields from a raw METAR string."""
    out: dict[str, Any] = {
        "raw": raw_metar,
        "temp_c": None,
        "temp_f": None,
        "dewpoint_c": None,
        "dewpoint_f": None,
        "temp_precision_source": None,
        "wind_dir_deg": None,
        "wind_kt": None,
        "wind_gust_kt": None,
        "altimeter_inhg": None,
        "slp_hpa": None,
    }
    tm = METAR_TGROUP_RE.search(raw_metar)
    if tm:
        tsign = -1.0 if tm.group(1) == "1" else 1.0
        dsign = -1.0 if tm.group(3) == "1" else 1.0
        tc = round(tsign * int(tm.group(2)) / 10.0, 1)
        dc = round(dsign * int(tm.group(4)) / 10.0, 1)
        out["temp_c"] = tc
        out["temp_f"] = round(c_to_f(tc), 2)
        out["dewpoint_c"] = dc
        out["dewpoint_f"] = round(c_to_f(dc), 2)
        out["temp_precision_source"] = "RMK_T_GROUP_0.1C"
    else:
        td = METAR_TEMP_DEW_RE.search(raw_metar)
        if td:
            def _parse_signed(tok: str) -> float:
                return float(-int(tok[1:]) if tok.startswith("M") else int(tok))
            tc = _parse_signed(td.group(1))
            dc = _parse_signed(td.group(2))
            out["temp_c"] = tc
            out["temp_f"] = round(c_to_f(tc), 2)
            out["dewpoint_c"] = dc
            out["dewpoint_f"] = round(c_to_f(dc), 2)
            out["temp_precision_source"] = "BODY_INT_1C"

    wm = METAR_WIND_RE.search(raw_metar)
    if wm:
        out["wind_dir_deg"] = wm.group(1)
        out["wind_kt"] = int(wm.group(2))
        out["wind_gust_kt"] = int(wm.group(3)) if wm.group(3) else None

    am = METAR_ALTIMETER_RE.search(raw_metar)
    if am:
        out["altimeter_inhg"] = round(int(am.group(1)) / 100.0, 2)

    sm = METAR_SLP_RE.search(raw_metar)
    if sm:
        val = int(sm.group(1))
        out["slp_hpa"] = round((1000.0 + val / 10.0) if val < 500 else (900.0 + val / 10.0), 1)

    return out


def analyze_weather_data(repo_root: Path) -> dict[str, Any]:
    """Analyze fresh 2026-12-26 NWS observations + archived repo weather logs."""
    live_path = repo_root / "sh_5d9766f0" / "data" / "nws_live_obs_20261226__sh5d9766f0.json"
    live_bundle = json.loads(live_path.read_text(encoding="utf-8"))

    decoded_live: list[dict[str, Any]] = []
    null_json_recovered = 0
    for obs in live_bundle["observations"]:
        parsed = parse_metar(obs["raw_metar"])
        recovered = obs.get("json_temp_c") is None and parsed["temp_c"] is not None
        if recovered:
            null_json_recovered += 1
        decoded_live.append(
            {
                "station_id": obs["station_id"],
                "station_name": obs["station_name"],
                "timestamp": obs["timestamp"],
                "source_url": obs["source_url"],
                "json_temp_c": obs.get("json_temp_c"),
                "json_temp_qc": obs.get("json_temp_qc"),
                "metar_temp_c": parsed["temp_c"],
                "metar_temp_f": parsed["temp_f"],
                "metar_dewpoint_c": parsed["dewpoint_c"],
                "wind": f"{parsed['wind_dir_deg']} {parsed['wind_kt']}kt"
                + (f" G{parsed['wind_gust_kt']}kt" if parsed["wind_gust_kt"] else ""),
                "altimeter_inhg": parsed["altimeter_inhg"],
                "slp_hpa": parsed["slp_hpa"],
                "precision_source": parsed["temp_precision_source"],
                "recovered_from_null_json": recovered,
            }
        )

    # Read archived JSONL weather observations & forecasts
    obs_path = repo_root / "data" / "sh8b3f2a9c_510c1949_weather_observations.jsonl"
    fc_path = repo_root / "data" / "sh8b3f2a9c_ef410d93_weather_forecasts.jsonl"

    arch_obs_total = 0
    arch_obs_ok = 0
    arch_stations: set[str] = set()
    arch_recovered_nulls = 0
    if obs_path.exists():
        for line in obs_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            arch_obs_total += 1
            if r.get("ok"):
                arch_obs_ok += 1
            if r.get("station"):
                arch_stations.add(r["station"])
            if r.get("temp_c") is None and r.get("raw_metar"):
                if parse_metar(r["raw_metar"])["temp_c"] is not None:
                    arch_recovered_nulls += 1

    fc_total = 0
    fc_ok = 0
    fc_errors: dict[str, int] = {}
    if fc_path.exists():
        for line in fc_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            fc_total += 1
            if r.get("ok"):
                fc_ok += 1
            else:
                err = str(r.get("error", "unknown"))[:80]
                fc_errors[err] = fc_errors.get(err, 0) + 1

    return {
        "fresh_retrieved_at_utc": live_bundle["retrieved_at_utc"],
        "fresh_observations": decoded_live,
        "fresh_null_json_temps_recovered": null_json_recovered,
        "archived_obs_total": arch_obs_total,
        "archived_obs_ok": arch_obs_ok,
        "archived_obs_stations": sorted(arch_stations),
        "archived_null_json_temps_recovered": arch_recovered_nulls,
        "archived_forecasts_total": fc_total,
        "archived_forecasts_ok": fc_ok,
        "archived_forecast_errors": fc_errors,
    }
