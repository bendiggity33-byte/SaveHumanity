#!/usr/bin/env python3
"""Branch-local NFL/NCAA scoreboard evidence collection (GET only).

This module deliberately does not import or modify the canonical sports pipeline,
database, gate policy, Kalshi client, or execution code.  ESPN is a Tier-B public
source, not a league-official source.  A final-looking ESPN row therefore remains
unverified for settlement even when its period scores add up correctly.

The default mode is mock.  Live mode is opt-in and uses only exact HTTPS GET
requests to the four allowlisted ESPN scoreboard endpoints.  Every source failure
is recorded and does not prevent the other leagues from being collected.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

SESSION_ID = "arena/9d216590-savehumanity"
ISSUE_URL = "https://github.com/bendiggity33-byte/SaveHumanity/issues/107"
NAME_TAG = "sh-10ac657f3b790da0"
ROOT = Path(__file__).resolve().parents[2]
ESPN_HOST = "site.api.espn.com"
ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
MAX_PAYLOAD_BYTES = 8 * 1024 * 1024
FRESHNESS_WINDOW_S = 15 * 60

# Tier B is intentional: these are reputable public feeds, not league-official
# provenance.  Keeping the tier in the source specification makes that limitation
# visible in every artifact rather than hiding it in a report footnote.
SOURCE_SPECS: dict[str, dict[str, str]] = {
    "NFL": {
        "sport": "football",
        "league": "nfl",
        "tier": "B",
        "provider": "ESPN public site API (Tier B; not league-official)",
    },
    "NCAAF": {
        "sport": "football",
        "league": "college-football",
        "tier": "B",
        "provider": "ESPN public site API (Tier B; not league-official)",
    },
    "NCAAMB": {
        "sport": "basketball",
        "league": "mens-college-basketball",
        "tier": "B",
        "provider": "ESPN public site API (Tier B; not league-official)",
    },
    "NCAWB": {
        "sport": "basketball",
        "league": "womens-college-basketball",
        "tier": "B",
        "provider": "ESPN public site API (Tier B; not league-official)",
    },
}


class FeedError(RuntimeError):
    """A sanitized, retryable or terminal feed error."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def utc_iso(epoch: float | None = None) -> str:
    value = time.time() if epoch is None else epoch
    return dt.datetime.fromtimestamp(value, tz=dt.timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(value: Any) -> float | None:
    """Parse an explicitly supplied server timestamp, never a game date."""
    if value in (None, ""):
        return None
    try:
        if isinstance(value, (int, float)):
            return float(value)
        text = str(value).strip()
        if re.fullmatch(r"\d+(?:\.\d+)?", text):
            return float(text)
        parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.timestamp()
    except (TypeError, ValueError, OverflowError):
        return None


def source_url(league: str, date_yyyymmdd: str) -> str:
    spec = SOURCE_SPECS[league]
    return f"{ESPN_BASE}/{spec['sport']}/{spec['league']}/scoreboard?dates={date_yyyymmdd}"


def validate_source_url(url: str) -> None:
    """Reject lookalike hosts, non-HTTPS URLs, and unexpected query parameters."""
    parsed = urllib.parse.urlparse(url)
    allowed_paths = {
        f"/apis/site/v2/sports/{spec['sport']}/{spec['league']}/scoreboard"
        for spec in SOURCE_SPECS.values()
    }
    query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    try:
        port = parsed.port
    except ValueError:
        raise FeedError("refusing feed URL with an invalid port")
    valid = (
        parsed.scheme == "https"
        and parsed.hostname == ESPN_HOST
        and parsed.path in allowed_paths
        and parsed.username is None
        and parsed.password is None
        and port in (None, 443)
        and not parsed.fragment
        and set(query) <= {"dates"}
        and all(len(values) == 1 and re.fullmatch(r"\d{8}", values[0]) for values in query.values())
    )
    if not valid:
        raise FeedError("refusing non-allowlisted feed URL")


def sanitize_text(value: Any, limit: int = 500) -> str:
    """Keep error text useful while removing credential-like assignments."""
    text = str(value)
    text = re.sub(r"-----BEGIN[^\n]*-----.*?-----END[^\n]*-----", "[REDACTED]", text, flags=re.S)
    text = re.sub(
        r"(?i)(private.?key|access.?key|signature|secret|token|password|credential|"
        r"user.?id|client.?order.?id|order.?id|sub.?account|account.?id|cursor)\s*[:=]\s*\S+",
        "[REDACTED]",
        text,
    )
    return text[:limit]


def error_record(league: str, url: str, exc: BaseException | str) -> dict[str, Any]:
    return {
        "league": league,
        "source_url": url,
        "error_type": type(exc).__name__ if isinstance(exc, BaseException) else "Error",
        "status": getattr(exc, "status", None) if isinstance(exc, BaseException) else None,
        "message": sanitize_text(exc),
    }


def fetch_get(url: str, *, timeout_s: float = 20.0, retries: int = 2) -> bytes:
    """Fetch public JSON with GET only; never include response headers in errors."""
    validate_source_url(url)
    last_error: BaseException | None = None
    for attempt in range(max(1, retries)):
        request = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "SaveHumanity-branch-local-research/1.0"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout_s) as response:
                raw = response.read(MAX_PAYLOAD_BYTES + 1)
                if len(raw) > MAX_PAYLOAD_BYTES:
                    raise FeedError("feed payload exceeds safety limit")
                return raw
        except urllib.error.HTTPError as exc:
            last_error = FeedError(f"HTTP {exc.code} GET {url}", exc.code)
            if exc.code not in (429, 500, 502, 503, 504) or attempt + 1 >= retries:
                break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = FeedError(f"network failure GET {url}: {sanitize_text(exc)}")
            if attempt + 1 >= retries:
                break
        except FeedError as exc:
            last_error = exc
            break
        if attempt + 1 < retries:
            time.sleep(min(2.0, 0.25 * (2**attempt)))
    raise last_error or FeedError("feed request failed")


def _number(value: Any) -> int | float | None:
    if value is None or value == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return int(number) if number.is_integer() else number


def _period_values(competitor: dict[str, Any]) -> list[int | float | None]:
    values: list[int | float | None] = []
    for line in competitor.get("linescores") or []:
        if not isinstance(line, dict):
            values.append(_number(line))
        else:
            values.append(_number(line.get("value", line.get("displayValue"))))
    return values


def _consistent_periods(score: int | float | None, periods: list[int | float | None]) -> bool:
    # All four supported sports have four regulation periods.  Missing periods
    # or an overtime mismatch must not be turned into a verified final.
    if score is None or len(periods) < 4 or any(value is None for value in periods):
        return False
    return abs(sum(float(value) for value in periods) - float(score)) < 1e-9


def _server_timestamp(payload: dict[str, Any]) -> float | None:
    """Read only explicit payload-level server timestamps."""
    candidates: list[Any] = []
    for key in ("lastUpdated", "last_updated", "updated", "timestamp"):
        if key in payload:
            candidates.append(payload[key])
    header = payload.get("header")
    if isinstance(header, dict):
        for key in ("lastUpdated", "updated", "timestamp"):
            if key in header:
                candidates.append(header[key])
    for candidate in candidates:
        parsed = parse_utc(candidate)
        if parsed is not None:
            return parsed
    return None


def parse_espn_scoreboard(
    payload: dict[str, Any],
    *,
    league: str,
    source_url_value: str,
    retrieved_at: float,
    payload_sha256: str,
    source_tier: str = "B",
) -> list[dict[str, Any]]:
    """Parse one row per ESPN event/competition without inventing missing data."""
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list):
        raise FeedError("JSON payload does not contain an events list")
    server_timestamp = _server_timestamp(payload)
    freshness_ok = server_timestamp is not None and abs(retrieved_at - server_timestamp) <= FRESHNESS_WINDOW_S
    provenance_ok = bool(
        source_tier == "A"
        and str(source_url_value).startswith("https://")
        and re.fullmatch(r"[0-9a-f]{64}", payload_sha256 or "")
        and retrieved_at
    )
    rows: list[dict[str, Any]] = []
    for event in payload["events"]:
        if not isinstance(event, dict):
            continue
        competitions = event.get("competitions") or []
        if not isinstance(competitions, list) or not competitions:
            continue
        # ESPN events normally have one competition.  If malformed input has
        # several, retain the first and expose the count rather than duplicating
        # a game into multiple settlement rows.
        competition = competitions[0] if isinstance(competitions[0], dict) else {}
        status = competition.get("status") or {}
        status_type = status.get("type") or {}
        completed = status_type.get("completed") is True
        status_label = (
            status_type.get("description")
            or status.get("displayClock")
            or status_type.get("name")
            or "unknown"
        )
        competitors: dict[str, dict[str, Any]] = {}
        for raw in competition.get("competitors") or []:
            if not isinstance(raw, dict):
                continue
            side = raw.get("homeAway")
            if side not in ("home", "away"):
                continue
            team = raw.get("team") or {}
            competitors[side] = {
                "id": str(team.get("id") or raw.get("id") or ""),
                "name": team.get("displayName") or team.get("name") or team.get("shortDisplayName") or "",
                "abbreviation": team.get("abbreviation") or "",
                "score": _number(raw.get("score")),
                "periods": _period_values(raw),
            }
        home = competitors.get("home", {})
        away = competitors.get("away", {})
        # ESPN uses zero as a placeholder for some pre-game rows.  Do not present
        # that placeholder as an observed score; the raw payload hash retains it.
        pre_game = status_type.get("state") == "pre" or "scheduled" in str(status_label).lower()
        home_score = None if pre_game else home.get("score")
        away_score = None if pre_game else away.get("score")
        home_periods = home.get("periods", [])
        away_periods = away.get("periods", [])
        final_candidate = completed and home_score is not None and away_score is not None
        consistent = bool(
            final_candidate
            and _consistent_periods(home_score, home_periods)
            and _consistent_periods(away_score, away_periods)
        )
        verified_final = bool(final_candidate and consistent and provenance_ok)
        if not final_candidate:
            verification_reason = "not a completed final with both scores"
        elif not consistent:
            verification_reason = "period scores are missing, incomplete, or do not sum to the final"
        elif source_tier == "B":
            verification_reason = "Tier-B source; an official league final is required"
        elif source_tier != "A":
            verification_reason = "synthetic/non-official source; an official league final is required"
        elif not provenance_ok:
            verification_reason = "official tier claimed without valid HTTPS source and SHA-256 provenance"
        else:
            verification_reason = "official source, provenance, and period consistency checks passed"
        event_date = event.get("date") or competition.get("date") or ""
        rows.append(
            {
                "game_id": str(event.get("id") or competition.get("id") or ""),
                "competition_id": str(competition.get("id") or ""),
                "additional_competition_count": max(0, len(competitions) - 1),
                "league": league,
                "date": event_date,
                "status": status_label,
                "completed": completed,
                "away_team": away.get("name") or "",
                "home_team": home.get("name") or "",
                "away_team_id": away.get("id") or "",
                "home_team_id": home.get("id") or "",
                "away_abbreviation": away.get("abbreviation") or "",
                "home_abbreviation": home.get("abbreviation") or "",
                "away_score": away_score,
                "home_score": home_score,
                "away_periods": away_periods,
                "home_periods": home_periods,
                "final_candidate": final_candidate,
                "periods_consistent": consistent,
                "verified_final": verified_final,
                "verification_reason": verification_reason,
                "source_tier": source_tier,
                "source_url": source_url_value,
                "payload_sha256": payload_sha256,
                "retrieved_at_utc": utc_iso(retrieved_at),
                "server_timestamp_utc": utc_iso(server_timestamp) if server_timestamp is not None else None,
                "freshness_gate_passed": freshness_ok,
                "provenance_gate_passed": provenance_ok,
            }
        )
    return rows


def _mock_payload(league: str, date_yyyymmdd: str) -> dict[str, Any]:
    """Explicitly fictional payload used only by --mode mock."""
    basketball = league in ("NCAAMB", "NCAWB")
    away_score = 100 if basketball else 24
    home_score = 98 if basketball else 20
    away_periods = [25, 25, 25, 25] if basketball else [7, 7, 7, 3]
    home_periods = [25, 24, 25, 24] if basketball else [3, 7, 7, 3]

    def competitor(side: str, name: str, score: int, periods: list[int]) -> dict[str, Any]:
        return {
            "homeAway": side,
            "team": {"id": f"MOCK-{side.upper()}", "displayName": name, "abbreviation": "SYN"},
            "score": str(score),
            "linescores": [{"value": value} for value in periods],
        }

    return {
        "events": [
            {
                "id": f"MOCK-{league}-FINAL",
                "date": f"{date_yyyymmdd[:4]}-{date_yyyymmdd[4:6]}-{date_yyyymmdd[6:]}T00:00Z",
                "competitions": [
                    {
                        "id": f"MOCK-{league}-COMP",
                        "status": {
                            "displayClock": "Final",
                            "type": {"name": "STATUS_FINAL", "state": "post", "completed": True, "description": "Final"},
                        },
                        "competitors": [
                            competitor("away", "SYNTHETIC Away", away_score, away_periods),
                            competitor("home", "SYNTHETIC Home", home_score, home_periods),
                        ],
                    }
                ],
            },
            {
                "id": f"MOCK-{league}-SCHEDULED",
                "date": f"{date_yyyymmdd[:4]}-{date_yyyymmdd[4:6]}-{date_yyyymmdd[6:]}T01:00Z",
                "competitions": [
                    {
                        "id": f"MOCK-{league}-SCHED-COMP",
                        "status": {
                            "displayClock": "0:00",
                            "type": {"name": "STATUS_SCHEDULED", "state": "pre", "completed": False, "description": "Scheduled"},
                        },
                        "competitors": [
                            {"homeAway": "away", "team": {"displayName": "SYNTHETIC Away"}, "score": "0"},
                            {"homeAway": "home", "team": {"displayName": "SYNTHETIC Home"}, "score": "0"},
                        ],
                    }
                ],
            },
        ]
    }


def _process_source(
    league: str,
    url: str,
    raw: bytes,
    *,
    retrieved_at: float,
    source_tier: str,
    provider: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    digest = hashlib.sha256(raw).hexdigest()
    result: dict[str, Any] = {
        "league": league,
        "source_url": url,
        "provider": provider,
        "source_tier": source_tier,
        "retrieved_at_utc": utc_iso(retrieved_at),
        "payload_sha256": digest,
        "payload_bytes": len(raw),
        "fetch_ok": True,
        "json_ok": False,
        "games_parsed": 0,
        "errors": [],
    }
    try:
        payload = json.loads(raw.decode("utf-8"))
        games = parse_espn_scoreboard(
            payload,
            league=league,
            source_url_value=url,
            retrieved_at=retrieved_at,
            payload_sha256=digest,
            source_tier=source_tier,
        )
        result["json_ok"] = True
        result["games_parsed"] = len(games)
        server_timestamp = _server_timestamp(payload)
        result["server_timestamp_utc"] = utc_iso(server_timestamp) if server_timestamp is not None else None
        result["freshness_gate_passed"] = bool(
            server_timestamp is not None and abs(retrieved_at - server_timestamp) <= FRESHNESS_WINDOW_S
        )
        result["freshness_reason"] = (
            "explicit payload server timestamp is within the freshness window"
            if result["freshness_gate_passed"]
            else "no trusted payload server timestamp; retrieval time alone is not freshness verification"
        )
        result["provenance_gate_passed"] = bool(
            source_tier == "A"
            and str(source_url_value).startswith("https://")
            and re.fullmatch(r"[0-9a-f]{64}", digest)
        )
        result["provenance_reason"] = (
            "official league source tier with HTTPS URL and payload SHA-256"
            if result["provenance_gate_passed"]
            else "Tier-B/public, synthetic, or incomplete provenance; canonical PROVENANCE remains false"
        )
        return result, games, []
    except Exception as exc:
        record = error_record(league, url, exc)
        result["errors"].append(record)
        result["freshness_gate_passed"] = False
        result["provenance_gate_passed"] = False
        return result, [], [record]


def collect_feeds(
    *,
    mode: str = "mock",
    date_yyyymmdd: str | None = None,
    fetcher: Callable[..., bytes] = fetch_get,
    timeout_s: float = 20.0,
    retries: int = 2,
    captured_at: float | None = None,
) -> dict[str, Any]:
    """Collect all four sources independently and return sanitized evidence."""
    if mode not in ("mock", "live"):
        raise ValueError("mode must be mock or live")
    if date_yyyymmdd is None:
        date_yyyymmdd = dt.datetime.now(tz=dt.timezone.utc).strftime("%Y%m%d")
    elif not re.fullmatch(r"\d{8}", date_yyyymmdd):
        raise ValueError("date must use YYYYMMDD")
    captured_at = time.time() if captured_at is None else captured_at
    evidence: dict[str, Any] = {
        "schema_version": 1,
        "session_id": SESSION_ID,
        "issue_url": ISSUE_URL,
        "mode": mode,
        "data_class": "SYNTHETIC_MOCK" if mode == "mock" else "TIER_B_FEED_LIVE_PARTIAL",
        "captured_at_utc": utc_iso(captured_at),
        "date_yyyymmdd": date_yyyymmdd,
        "sources": [],
        "games": [],
        "errors": [],
        "coverage": {},
        "policy": {
            "source_tier_rule": "Tier-A official league source required for verified finals and PROVENANCE",
            "tier_b_rule": "Tier-B rows may be researched but are never verified finals or settlement inputs",
            "freshness_rule": "an explicit trusted payload server timestamp within 900 seconds is required",
            "trading": "read-only evidence only; no orders, cancellations, or portfolio writes",
        },
        "orders_placed": 0,
        "write_methods_attempted": [],
        "notes": [
            "ESPN is Tier-B and is not represented as league-official.",
            "A consistent period-score sum does not make a Tier-B final verified.",
            "No canonical database, dashboard, ledger, or shared output is written.",
        ],
    }
    for league, spec in SOURCE_SPECS.items():
        url = source_url(league, date_yyyymmdd)
        if mode == "mock":
            raw = json.dumps(_mock_payload(league, date_yyyymmdd), sort_keys=True).encode()
            source_tier = "SYNTHETIC"
            provider = "SYNTHETIC_MOCK — fictional rows; not market or official evidence"
            source_url_value = f"mock://{league}"
        else:
            source_url_value = url
            source_tier = spec["tier"]
            provider = spec["provider"]
            try:
                raw = fetcher(url, timeout_s=timeout_s, retries=retries)
            except Exception as exc:
                record = error_record(league, url, exc)
                evidence["sources"].append(
                    {
                        "league": league,
                        "source_url": url,
                        "provider": provider,
                        "source_tier": source_tier,
                        "fetch_ok": False,
                        "json_ok": False,
                        "games_parsed": 0,
                        "freshness_gate_passed": False,
                        "provenance_gate_passed": False,
                        "errors": [record],
                    }
                )
                evidence["errors"].append(record)
                continue
        result, games, errors = _process_source(
            league,
            source_url_value,
            raw,
            retrieved_at=captured_at,
            source_tier=source_tier,
            provider=provider,
        )
        evidence["sources"].append(result)
        evidence["games"].extend(games)
        evidence["errors"].extend(errors)

    for league in SOURCE_SPECS:
        games = [row for row in evidence["games"] if row["league"] == league]
        evidence["coverage"][league] = {
            "games": len(games),
            "final_candidates": sum(bool(row["final_candidate"]) for row in games),
            "period_consistent_finals": sum(bool(row["periods_consistent"]) for row in games),
            "verified_finals": sum(bool(row["verified_final"]) for row in games),
            "tier_b_or_synthetic_rows": sum(row["source_tier"] != "A" for row in games),
        }
    if mode == "live":
        if evidence["errors"]:
            evidence["data_class"] = "TIER_B_FEED_LIVE_PARTIAL"
        elif not evidence["games"]:
            evidence["data_class"] = "TIER_B_FEED_LIVE_EMPTY"
        else:
            evidence["data_class"] = "TIER_B_FEED_LIVE_CAPTURED"
    return evidence


def _cell(value: Any) -> str:
    if value is None:
        return "—"
    text = str(value).replace("|", "\\|").replace("\n", " ")
    return text[:500]


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    lines.extend("| " + " | ".join(_cell(value) for value in row) + " |" for row in rows)
    return "\n".join(lines) + "\n"


def render_report(evidence: dict[str, Any]) -> str:
    lines = [
        "# OFFICIAL FEED VERIFICATION — NFL / NCAA\n\n",
        f"_Captured {evidence['captured_at_utc']} for {evidence['date_yyyymmdd']}; session `{SESSION_ID}`._\n\n",
        "> **READ-ONLY RESEARCH — 0 orders placed.**  "
        + ("All rows are **SYNTHETIC_MOCK** and are not live or official evidence.\n\n" if evidence["mode"] == "mock" else f"Live attempt state: **{evidence['data_class']}**. ESPN rows are Tier-B, not league-official.\n\n"),
        "This branch-local evidence pack does not modify the canonical database, pipeline, gates, ledger, dashboard, or shared outputs.\n\n",
        "## Source and provenance coverage\n\n",
        _table(
            ["League", "Tier", "Fetch/JSON", "Games", "Final candidates", "Verified finals", "Freshness gate", "Provenance gate", "Source"],
            [
                [
                    source["league"],
                    source.get("source_tier"),
                    f"{source.get('fetch_ok')} / {source.get('json_ok')}",
                    source.get("games_parsed", 0),
                    evidence["coverage"].get(source["league"], {}).get("final_candidates", 0),
                    evidence["coverage"].get(source["league"], {}).get("verified_finals", 0),
                    source.get("freshness_gate_passed", False),
                    source.get("provenance_gate_passed", False),
                    source.get("source_url"),
                ]
                for source in evidence["sources"]
            ],
        ),
        "\n## Games and final-verification reasoning\n\n",
        _table(
            ["League", "Game", "Date", "Away", "Home", "Status", "Away score", "Home score", "Away periods", "Home periods", "Tier", "Verified final", "Reason"],
            [
                [
                    row["league"], row["game_id"], row["date"], row["away_team"], row["home_team"], row["status"],
                    row["away_score"], row["home_score"], row["away_periods"], row["home_periods"], row["source_tier"],
                    row["verified_final"], row["verification_reason"],
                ]
                for row in evidence["games"]
            ],
        ),
        "\n## Coverage summary\n\n",
        _table(
            ["League", "Games", "Final candidates", "Period-consistent finals", "Verified finals", "Tier-B/synthetic rows"],
            [[league, *values.values()] for league, values in evidence["coverage"].items()],
        ),
        "\n## Errors and Flagged for Review\n\n",
        _table(["League", "Type", "HTTP", "Sanitized message"], [[e.get("league"), e.get("error_type"), e.get("status"), e.get("message")] for e in evidence["errors"]]),
        "\n- ESPN/Tier-B data is useful for research but does not satisfy the canonical official-provenance hard gate.\n",
        "- Retrieval time is not a substitute for a trusted server timestamp; freshness remains false when that timestamp is absent.\n",
        "- No final is settlement-ready unless an official league source, provenance, and period consistency all pass.\n",
        "- This pack does not collect player props, injury PDFs, arena coordinates, Kalshi prices, or portfolio performance; those remain separate owned tasks.\n",
        "- See the sibling JSON snapshot and manifest for payload hashes and reproducibility metadata.\n",
    ]
    return "".join(lines)


def _unique_name(prefix: str, suffix: str, content: bytes) -> str:
    digest = hashlib.sha256(content).hexdigest()[:16]
    name = f"{prefix}__{NAME_TAG}-{digest}{suffix}"
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        raise ValueError("unsafe artifact filename")
    return name


def write_artifacts(evidence: dict[str, Any], output_dir: str | Path) -> dict[str, str]:
    out = Path(output_dir)
    if not out.is_absolute():
        out = ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    snapshot_bytes = (json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode()
    snapshot_name = _unique_name("official_feed_snapshot", ".json", snapshot_bytes)
    (out / snapshot_name).write_bytes(snapshot_bytes)
    report_text = render_report(evidence)
    report_name = _unique_name("OFFICIAL_FEED_REPORT", ".md", report_text.encode())
    (out / report_name).write_text(report_text, encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "session_id": SESSION_ID,
        "issue_url": ISSUE_URL,
        "created_utc": utc_iso(),
        "mode": evidence["mode"],
        "data_class": evidence["data_class"],
        "orders_placed": 0,
        "shared_outputs_modified": False,
        "artifacts": {"snapshot": snapshot_name, "report": report_name},
        "sha256": {
            snapshot_name: hashlib.sha256(snapshot_bytes).hexdigest(),
            report_name: hashlib.sha256(report_text.encode()).hexdigest(),
        },
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    manifest_name = _unique_name("official_feed_manifest", ".json", manifest_bytes)
    (out / manifest_name).write_bytes(manifest_bytes)
    return {"snapshot": str(out / snapshot_name), "report": str(out / report_name), "manifest": str(out / manifest_name)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("mock", "live"), default="mock")
    parser.add_argument("--date", dest="date_yyyymmdd", help="UTC game date as YYYYMMDD")
    parser.add_argument("--output-dir", default="research/arena-9d216590_official_feeds/artifacts")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args(argv)
    if args.timeout <= 0 or args.retries < 1:
        parser.error("timeout must be positive and retries must be at least one")
    if args.date_yyyymmdd and not re.fullmatch(r"\d{8}", args.date_yyyymmdd):
        parser.error("--date must use YYYYMMDD")
    evidence = collect_feeds(
        mode=args.mode,
        date_yyyymmdd=args.date_yyyymmdd,
        timeout_s=args.timeout,
        retries=args.retries,
    )
    paths = write_artifacts(evidence, args.output_dir)
    print(json.dumps({
        "data_class": evidence["data_class"],
        "sources": len(evidence["sources"]),
        "games": len(evidence["games"]),
        "errors": len(evidence["errors"]),
        "verified_finals": sum(row["verified_final"] for row in evidence["games"]),
        "orders_placed": evidence["orders_placed"],
        "artifacts": paths,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
