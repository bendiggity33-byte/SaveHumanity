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
from pathlib import Path

from ..collectors.weather_nws import diff_revisions, fetch_hourly_forecast
from ..timeutil import epoch_s, now_iso, now_utc
from .weather_strategy import measure_lags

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
    hay = f"{getattr(q, 'title', '')} {getattr(q, 'rules_primary', '')}".lower()
    for city in CITY_COORDS:
        if city in hay:
            return city
    return None


def event_looks_weather(ev: dict) -> bool:
    text = f"{ev.get('category','')} {ev.get('series_ticker','')} {ev.get('title','')} {ev.get('sub_title','')}".upper()
    return any(tok in text for tok in ("WEATHER", "TEMP", "RAIN", "SNOW", "HURRICANE")) \
        or "KXHIGH" in text or "KXLOW" in text


def parse_threshold_f(title: str) -> float | None:
    """Heuristic threshold extraction ('above 32°', 'over 85 degrees').
    Returns None when unparseable — caller must not guess (G10)."""
    m = re.search(r"(?:above|over|exceed(?:s)?|at least|>=?)\s*(\d+(?:\.\d+)?)\s*(?:°|deg)", title.lower())
    if m:
        return float(m.group(1))
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°f|degrees)\s*(?:or above|or higher|above)", title.lower())
    return float(m.group(1)) if m else None


def track_weather(markets, ticks_by_ticker: dict[str, list[dict]], snapshots_dir: Path,
                  *, fetch_fn=fetch_hourly_forecast) -> dict:
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    from collections import Counter
    cat_counts = Counter((getattr(q, "category", "") or "(empty)") for q in markets)
    series_counts = Counter((getattr(q, "series_ticker", "") or "(empty)") for q in markets)
    summary = {"weather_markets": 0, "snapshots": 0, "revision_events": 0,
               "lag_events": [], "notes": [],
               "markets_scanned": len(markets),
               "categories_seen": dict(cat_counts.most_common(15)),
               "series_seen_top": dict(series_counts.most_common(15))}
    now_s = epoch_s(now_utc())
    seen_cities: dict[str, list] = {}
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
        seen_cities[city] = hourly
        if prev:
            diffs = diff_revisions(prev, hourly)
            summary["revision_events"] += len(diffs)
            if diffs:
                # lag measurement per market in this city (event ≈ retrieval time)
                for q in qs:
                    ticks = ticks_by_ticker.get(q.ticker, [])
                    if ticks:
                        res = measure_lags(
                            [{"event_epoch_s": now_s, "old_prob": 0.0,
                              "new_prob": float(len(diffs))}], ticks)
                        summary["lag_events"].append(
                            {"ticker": q.ticker, "city": city, "revisions": len(diffs),
                             "median_half_reaction_minutes": res["median_half_reaction_minutes"],
                             "note": "event time approximated by snapshot retrieval (flagged)"})
    return summary
