"""Read-only weather-market title and NWS-station metadata evidence pack.

Session: arena/7c39e1c3-savehumanity

This module deliberately does not fetch markets, place orders, or write to the
canonical database.  It reads the stored demo snapshot through SQLite's
``mode=ro`` URI and writes only caller-selected session-local artifacts.  A
station is resolved only through an explicit alias in the accompanying
registry.  Ticker suffixes are retained as evidence, never treated as proof of
a city or station.

The registry contains official NWS station metadata for eight US cities.  The
current stored demo weather snapshot may contain other cities; those remain
UNMAPPED_NO_VERIFIED_STATION until an official source and the Kalshi settlement
rules are reviewed.  This fail-closed behavior is intentional.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SESSION_ID = "arena/7c39e1c3-savehumanity"
SCHEMA_VERSION = 1
REPO_ROOT = Path(__file__).resolve().parents[1]
WEATHER_PREFIXES = (
    "KXHIGH", "KXLOW", "KXRAIN", "KXPRECIP", "KXWIND", "KXHIGHCE",
    "KXLOWCE", "KXHIGHCR", "KXLOWCR", "KXHIGHCS", "KXLOWCS",
    "KXHIGHCV", "KXLOWCV", "KXHIGHCL", "KXLOWCL",
)
TEMPERATURE_TITLE = re.compile(
    r"^Will the (?P<metric>maximum|minimum) temperature in "
    r"(?P<city>.+?) on (?P<period>.+?) be .+\?$",
    re.IGNORECASE,
)
RAIN_MONTH_TITLE = re.compile(
    r"^Rain in (?P<city>.+?) in (?P<period>[A-Za-z]+ \d{4})\?$",
    re.IGNORECASE,
)
RAIN_AMOUNT_TITLE = re.compile(
    r"^How much will it rain in (?P<city>.+?) in "
    r"(?P<period>[A-Za-z]+ \d{4})\?$",
    re.IGNORECASE,
)
RAIN_DAILY_TITLE = re.compile(
    r"^Will it rain in (?P<city>.+?) on "
    r"(?P<period>[A-Za-z]+ \d{1,2}, \d{4})\?$",
    re.IGNORECASE,
)


def normalize_place(value: str) -> str:
    """Normalize explicit aliases without discarding meaningful punctuation.

    Accent folding makes ``São Paulo`` and ``Sao Paulo`` comparable, while
    the registry still has to contain an explicit alias for either one.
    """
    decomposed = unicodedata.normalize("NFKD", value or "")
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", without_accents.casefold()).strip()


def parse_weather_title(title: str) -> dict[str, str] | None:
    """Parse the observed temperature and rain title forms without guessing.

    The returned ``period`` is retained so one series can safely contain
    multiple event dates or months.  Unsupported wording returns ``None``;
    the caller must not infer a city from a ticker suffix.
    """
    if not isinstance(title, str):
        return None
    text = title.strip()
    patterns = (
        (TEMPERATURE_TITLE, lambda m: f"{m.group('metric').lower()}_temperature"),
        (RAIN_MONTH_TITLE, lambda m: "rain"),
        (RAIN_AMOUNT_TITLE, lambda m: "rain_amount"),
        (RAIN_DAILY_TITLE, lambda m: "rain"),
    )
    for pattern, metric_fn in patterns:
        match = pattern.match(text)
        if not match:
            continue
        city = match.group("city").strip()
        period = match.group("period").strip()
        if not city or not period:
            return None
        return {"metric": metric_fn(match), "city": city, "period": period}
    return None


def parse_temperature_title(title: str) -> dict[str, str] | None:
    """Backward-compatible temperature-only parser used by offline tests."""
    parsed = parse_weather_title(title)
    if parsed is None or not parsed["metric"].endswith("_temperature"):
        return None
    return parsed


def is_weather_market(row: dict[str, Any]) -> bool:
    """Include explicitly categorized weather and known weather series prefixes."""
    category = str(row.get("category") or "").casefold()
    series = str(row.get("series_ticker") or "").upper()
    return category == "weather" or any(series.startswith(p) for p in WEATHER_PREFIXES)


def _read_only_connection(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"database does not exist: {path}")
    # Path.as_uri correctly escapes spaces, '#', and '?' in local paths.
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)


def _sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_weather_markets(db_path: str | Path) -> list[dict[str, Any]]:
    """Return a read-only snapshot of weather-market metadata rows.

    No INSERT/UPDATE/DELETE or database migration is performed.  The selected
    fields are sufficient for metadata analysis and avoid depending on the
    canonical database's evolving price schema.
    """
    conn = _read_only_connection(db_path)
    conn.row_factory = sqlite3.Row
    try:
        raw = conn.execute(
            "SELECT ticker, series_ticker, title, category, source, retrieved_at "
            "FROM markets"
        ).fetchall()
    finally:
        conn.close()
    result = []
    for row in raw:
        item = dict(row)
        if is_weather_market(item):
            result.append(item)
    return sorted(result, key=lambda r: (str(r.get("series_ticker") or ""), str(r.get("ticker") or "")))


def load_registry(registry_path: str | Path) -> dict[str, Any]:
    """Load and validate the small, explicit station registry."""
    path = Path(registry_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported weather station registry schema")
    stations = data.get("stations")
    if not isinstance(stations, list) or not stations:
        raise ValueError("registry must contain a non-empty stations list")
    ids = set()
    aliases: dict[str, str] = {}
    for station in stations:
        station_id = station.get("station_id")
        source = station.get("source_url", "")
        if not isinstance(station_id, str) or not re.fullmatch(r"[A-Z0-9]{3,4}", station_id):
            raise ValueError(f"invalid station id: {station_id!r}")
        if station_id in ids:
            raise ValueError(f"duplicate station id: {station_id}")
        ids.add(station_id)
        if source != f"https://api.weather.gov/stations/{station_id}":
            raise ValueError(f"station source is not the exact official NWS endpoint: {station_id}")
        if station.get("verification") != "official_nws_station_metadata":
            raise ValueError(f"station is not marked as officially verified: {station_id}")
        for alias in station.get("aliases", []):
            key = normalize_place(alias)
            if not key:
                raise ValueError(f"empty alias for {station_id}")
            if key in aliases and aliases[key] != station_id:
                raise ValueError(f"ambiguous registry alias: {alias}")
            aliases[key] = station_id
    data["_alias_index"] = aliases
    return data


def resolve_city(city: str, registry: dict[str, Any]) -> dict[str, Any] | None:
    """Resolve one explicit city alias, returning None when unverified/ambiguous."""
    station_id = registry.get("_alias_index", {}).get(normalize_place(city))
    if not station_id:
        return None
    for station in registry.get("stations", []):
        if station.get("station_id") == station_id:
            return station
    return None


def _iso_or_none(value: Any) -> float | None:
    return float(value) if isinstance(value, (int, float)) else None


def _portable_path(path: str | Path) -> str:
    """Prefer repo-relative paths in shared evidence; never require a sandbox home."""
    candidate = Path(path).expanduser().resolve()
    try:
        return candidate.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(candidate)


def build_snapshot(
    db_path: str | Path,
    registry: dict[str, Any],
    *,
    generated_at: str | None = None,
    registry_label: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic metadata snapshot from a read-only DB snapshot.

    Groups are keyed by series, parsed city, metric, and event period.  This
    prevents a multi-city series such as a rain basket from being mislabeled
    as one ambiguous city.  Unsupported titles remain separate audit rows.
    """
    db_path = Path(db_path)
    markets = read_weather_markets(db_path)
    grouped: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    unparsed: list[dict[str, Any]] = []
    for market in markets:
        series = str(market.get("series_ticker") or "UNKNOWN_SERIES")
        parsed = parse_weather_title(market.get("title") or "")
        if parsed is None:
            key = (series, "", "unsupported", "")
            unparsed.append({
                "ticker": market.get("ticker"),
                "series_ticker": series,
                "title": market.get("title"),
                "reason": "unsupported_weather_title",
            })
        else:
            key = (series, parsed["city"], parsed["metric"], parsed["period"])
        group = grouped.setdefault(key, {
            "series_ticker": series,
            "city": parsed["city"] if parsed else "",
            "metric": parsed["metric"] if parsed else "unsupported",
            "period": parsed["period"] if parsed else "",
            "rows": 0,
            "tickers": set(),
            "cities": set(),
            "metrics": set(),
            "periods": set(),
            "titles": [],
            "sources": set(),
            "retrieved_at": [],
        })
        group["rows"] += 1
        group["tickers"].add(str(market.get("ticker") or ""))
        group["sources"].add(str(market.get("source") or "unknown"))
        retrieved = _iso_or_none(market.get("retrieved_at"))
        if retrieved is not None:
            group["retrieved_at"].append(retrieved)
        if parsed:
            group["cities"].add(parsed["city"])
            group["metrics"].add(parsed["metric"])
            group["periods"].add(parsed["period"])
        if len(group["titles"]) < 3 and market.get("title") not in group["titles"]:
            group["titles"].append(market["title"])

    # A series can legitimately contain several cities or periods.  Preserve
    # that fact as an audit field instead of collapsing it into a false mapping.
    series_cities: dict[str, set[str]] = {}
    series_metrics: dict[str, set[str]] = {}
    for (series, city, metric, _period), group in grouped.items():
        if city:
            series_cities.setdefault(series, set()).add(city)
            series_metrics.setdefault(series, set()).add(metric)

    output_groups = []
    for key in sorted(grouped):
        series, _city, _metric, _period = key
        group = grouped[key]
        cities = sorted(group["cities"])
        metrics = sorted(group["metrics"])
        periods = sorted(group["periods"])
        city = cities[0] if len(cities) == 1 else None
        metric = metrics[0] if len(metrics) == 1 else None
        period = periods[0] if len(periods) == 1 else None
        station = resolve_city(city, registry) if city else None
        if group["metric"] == "unsupported":
            status = "UNSUPPORTED_WEATHER_TITLE"
            reason = "title form is not supported by this metadata parser; no city inferred"
        elif len(cities) != 1 or len(metrics) != 1 or len(periods) != 1:
            status = "AMBIGUOUS_MARKET_METADATA"
            reason = "group contains multiple cities, metrics, or periods; mapping refused"
        elif station is None:
            status = "UNMAPPED_NO_VERIFIED_STATION"
            reason = "no explicit verified alias in the registry; ticker suffix was not used"
        else:
            status = "VERIFIED_NWS_STATION_RESEARCH_ALIAS"
            reason = "explicit registry alias with official NWS station metadata"
        retrieved_values = group["retrieved_at"]
        output_groups.append({
            "event_key": "|".join(key),
            "series_ticker": series,
            "city": city,
            "cities": cities,
            "metric": metric,
            "metrics": metrics,
            "period": period,
            "periods": periods,
            "series_spans_multiple_cities": len(series_cities.get(series, set())) > 1,
            "series_spans_multiple_metrics": len(series_metrics.get(series, set())) > 1,
            "market_rows": group["rows"],
            "ticker_count": len(group["tickers"]),
            "sample_titles": group["titles"],
            "sources": sorted(group["sources"]),
            "retrieved_at_min": min(retrieved_values) if retrieved_values else None,
            "retrieved_at_max": max(retrieved_values) if retrieved_values else None,
            "mapping_status": status,
            "mapping_reason": reason,
            "station_id": station.get("station_id") if station else None,
            "station_name": station.get("station_name") if station else None,
            "station_source_url": station.get("source_url") if station else None,
            "settlement_use": "research_only_requires_kalshi_rules_confirmation",
        })

    all_retrieved = [g["retrieved_at_min"] for g in output_groups if g["retrieved_at_min"] is not None]
    all_retrieved += [g["retrieved_at_max"] for g in output_groups if g["retrieved_at_max"] is not None]
    summary = {
        "weather_market_rows": len(markets),
        "weather_series": len({g["series_ticker"] for g in output_groups}),
        "metadata_groups": len(output_groups),
        "cities": len({c for g in output_groups for c in g["cities"]}),
        "verified_groups": sum(g["mapping_status"] == "VERIFIED_NWS_STATION_RESEARCH_ALIAS" for g in output_groups),
        "unmapped_groups": sum(g["mapping_status"] == "UNMAPPED_NO_VERIFIED_STATION" for g in output_groups),
        "ambiguous_groups": sum(g["mapping_status"] == "AMBIGUOUS_MARKET_METADATA" for g in output_groups),
        "unsupported_groups": sum(g["mapping_status"] == "UNSUPPORTED_WEATHER_TITLE" for g in output_groups),
        "unparsed_market_rows": len(unparsed),
        "multi_city_series": len({s for s, cities in series_cities.items() if len(cities) > 1}),
    }
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": SESSION_ID,
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source": {
            "database": _portable_path(db_path),
            "read_only": True,
            "database_sha256": _sha256(db_path),
            "market_source_values": sorted({str(m.get("source") or "unknown") for m in markets}),
            "retrieved_at_min": min(all_retrieved) if all_retrieved else None,
            "retrieved_at_max": max(all_retrieved) if all_retrieved else None,
            "live_verification": "stored_snapshot_only_not_a_live_market_refresh",
        },
        "registry": {
            "label": registry_label or "weather_station_registry__sh7c39e1c3.json",
            "station_count": len(registry.get("stations", [])),
            "nws_api_documentation": registry.get("nws_api_documentation"),
        },
        "summary": summary,
        "groups": output_groups,
        "unparsed_markets": unparsed,
        "limitations": [
            "Metadata only; no prices, forecasts, actual observations, trades, ROI, or settlement outcomes are analyzed here.",
            "A verified NWS station alias is a research mapping, not confirmation of the contract's settlement station.",
            "Unresolved cities must not be mapped from ticker suffixes or from the existence of an airport code.",
            "Groups are split by parsed city, metric, and period so multi-city series are not collapsed into a false mapping.",
            "The database was opened read-only; the snapshot can become stale after another writer refreshes it.",
        ],
    }


def _md_cell(value: Any) -> str:
    return str(value if value is not None else "—").replace("|", "\\|").replace("\n", " ")


def render_report(snapshot: dict[str, Any], registry: dict[str, Any]) -> str:
    """Render a reviewable Markdown report with tables and explicit open questions."""
    summary = snapshot["summary"]
    lines = [
        "# Weather Market Metadata Evidence Pack",
        "",
        f"**Session:** `{snapshot['session_id']}`  ",
        f"**Generated:** `{snapshot['generated_at']}`  ",
        "**Scope:** read-only ticker/city/NWS-station metadata research; no orders or settlement claims.",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Weather market rows in stored snapshot | {summary['weather_market_rows']} |",
        f"| Weather series | {summary['weather_series']} |",
        f"| Metadata groups (series × city × metric × period) | {summary['metadata_groups']} |",
        f"| Distinct parsed cities | {summary['cities']} |",
        f"| Groups with a verified research alias | {summary['verified_groups']} |",
        f"| Groups without a verified station | {summary['unmapped_groups']} |",
        f"| Ambiguous groups | {summary['ambiguous_groups']} |",
        f"| Unsupported-title groups | {summary['unsupported_groups']} |",
        f"| Unsupported market rows | {summary['unparsed_market_rows']} |",
        f"| Series spanning multiple cities | {summary['multi_city_series']} |",
        "",
        "## Series-to-city mapping",
        "",
        "`VERIFIED_NWS_STATION_RESEARCH_ALIAS` means only that an explicit alias and an official NWS station record were verified. It does **not** prove the contract settlement station.",
        "",
        "| Series | City | Metric | Period | Rows | Mapping | Station | Official source |",
        "|---|---|---|---|---:|---|---|---|",
    ]
    for group in snapshot["groups"]:
        lines.append(
            "| {series} | {city} | {metric} | {period} | {rows} | {status} | {station} | {source} |".format(
                series=_md_cell(group["series_ticker"]),
                city=_md_cell(group["city"] or ", ".join(group["cities"]) or "unsupported"),
                metric=_md_cell(group["metric"] or ", ".join(group["metrics"]) or "unsupported"),
                period=_md_cell(group["period"] or ", ".join(group["periods"]) or "—"),
                rows=group["market_rows"],
                status=_md_cell(group["mapping_status"]),
                station=_md_cell(group["station_id"]),
                source=(f"[NWS {group['station_id']}]({group['station_source_url']})" if group["station_source_url"] else "—"),
            )
        )
    if not snapshot["groups"]:
        lines.append("| — | — | — | — | 0 | NO_WEATHER_ROWS | — | — |")

    lines += [
        "",
        "## Verified NWS station registry",
        "",
        "These eight records were checked against official NWS station endpoints on 2026-12-26. Aliases are explicit research inputs, not automatic settlement rules.",
        "",
        "| Canonical city | Aliases | Station | NWS station name | Official endpoint |",
        "|---|---|---|---|---|",
    ]
    for station in registry.get("stations", []):
        lines.append(
            f"| {_md_cell(station['canonical_city'])} | {_md_cell(', '.join(station['aliases']))} | "
            f"{_md_cell(station['station_id'])} | {_md_cell(station['station_name'])} | "
            f"[NWS]({station['source_url']}) |"
        )

    unresolved = [g for g in snapshot["groups"] if g["mapping_status"] in {
        "UNMAPPED_NO_VERIFIED_STATION", "AMBIGUOUS_MARKET_METADATA"
    }]
    lines += [
        "",
        "## Flagged for Review",
        "",
        "Unresolved does not mean that a city is outside the NWS service area; it means this pack has no officially verified mapping for that city. No station was inferred from a ticker suffix.",
        "",
        "| Series | City / ambiguity | Reason |",
        "|---|---|---|",
    ]
    if unresolved:
        for group in unresolved:
            lines.append(
                f"| {_md_cell(group['series_ticker'])} | {_md_cell(group['city'] or ', '.join(group['cities']) or 'ambiguous')} | "
                f"{_md_cell(group['mapping_reason'])} |"
            )
    else:
        lines.append("| — | — | No unresolved series in this snapshot. |")
    if snapshot["unparsed_markets"]:
        lines += ["", "### Unsupported titles", ""]
        for item in snapshot["unparsed_markets"]:
            lines.append(f"- `{item['ticker']}`: {item['title']} — {item['reason']}")

    lines += [
        "",
        "## Provenance and limitations",
        "",
        f"- Database: `{snapshot['source']['database']}` (opened with SQLite `mode=ro`).",
        f"- Snapshot SHA-256: `{snapshot['source']['database_sha256']}`.",
        f"- Stored market source values: {', '.join(snapshot['source']['market_source_values']) or 'none'}.",
        f"- Stored retrieval range (epoch seconds): {snapshot['source']['retrieved_at_min']} to {snapshot['source']['retrieved_at_max']}.",
        f"- Registry: `{snapshot['registry']['label']}` ({snapshot['registry']['station_count']} stations).",
        "- This is a stored-snapshot audit, not a live Kalshi or NWS refresh. No price, forecast, actual-weather, trade, ROI, or outcome claim is made.",
        "- NWS documentation states that observations are recorded at specific stations and that station IDs are required; see [NWS API documentation](https://www.weather.gov/documentation/services-web-api).",
        "- Before any settlement or order use, review the exact Kalshi market rules and the relevant national meteorological source. International mappings are intentionally not fabricated here.",
        "",
        "## Questions that would most improve the next research iteration",
        "",
        "1. What exact station, city grid, or national network does each Kalshi weather contract name in `rules_primary`, and how are ties and missing observations settled?",
        "2. Should a city forecast be compared with a city-center station, an airport ASOS station, or a gridded forecast? Which choice is specified by the contract rather than assumed?",
        "3. Are temperatures in the market title Celsius or Fahrenheit, and how are fractional thresholds and inclusive boundaries interpreted?",
        "4. For international series, which official national meteorological service and station identifier should be used, and what evidence is required before adding an alias?",
        "5. How should forecast revision timestamps, observation retrieval timestamps, and delayed/quality-controlled NWS observations be aligned for an event study without look-ahead?",
        "6. How should missing or delayed observations be handled so a market is never settled from a fabricated or stale value?",
        "",
        "## Reproduction",
        "",
        "Run from the repository root:",
        "",
        "```bash",
        "python savehumanity_7c39e1c3/weather_metadata__sh7c39e1c3.py \\",
        "  --db data/savehumanity.db \\",
        "  --output research/arena-7c39e1c3/weather_metadata_snapshot__sh7c39e1c3.json \\",
        "  --report research/arena-7c39e1c3/WEATHER_METADATA_REPORT__sh7c39e1c3.md",
        "```",
        "",
        "The command reads the DB read-only and writes only the two named session-local artifacts. Tests use temporary databases and synthetic rows clearly labeled as fixtures; they are not trading evidence.",
        "",
    ]
    return "\n".join(lines)


def write_artifacts(snapshot: dict[str, Any], registry: dict[str, Any], output: str | Path, report: str | Path) -> None:
    output = Path(output)
    report = Path(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(snapshot, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    report.write_text(render_report(snapshot, registry), encoding="utf-8")


def main(argv: Iterable[str] | None = None) -> int:
    module_dir = Path(__file__).resolve().parent
    repo_root = module_dir.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(repo_root / "data" / "savehumanity.db"))
    parser.add_argument("--registry", default=str(module_dir / "weather_station_registry__sh7c39e1c3.json"))
    parser.add_argument("--output", default=str(repo_root / "research" / "arena-7c39e1c3" / "weather_metadata_snapshot__sh7c39e1c3.json"))
    parser.add_argument("--report", default=str(repo_root / "research" / "arena-7c39e1c3" / "WEATHER_METADATA_REPORT__sh7c39e1c3.md"))
    parser.add_argument("--generated-at", help=argparse.SUPPRESS)  # deterministic test hook
    args = parser.parse_args(list(argv) if argv is not None else None)
    protected = {Path(args.db).resolve(), Path(args.registry).resolve()}
    artifacts = [Path(args.output).resolve(), Path(args.report).resolve()]
    if artifacts[0] == artifacts[1]:
        parser.error("--output and --report must be different files")
    if protected.intersection(artifacts):
        parser.error("refusing to overwrite the database or station registry")
    registry = load_registry(args.registry)
    snapshot = build_snapshot(args.db, registry, generated_at=args.generated_at,
                              registry_label=str(Path(args.registry).name))
    write_artifacts(snapshot, registry, args.output, args.report)
    print(json.dumps({
        "session": SESSION_ID,
        "output": str(args.output),
        "report": str(args.report),
        "summary": snapshot["summary"],
        "database_read_only": True,
        "orders_placed": 0,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
