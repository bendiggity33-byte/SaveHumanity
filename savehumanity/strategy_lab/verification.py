"""Conservative resolution verification for offline Strategy Lab replays.

The raw collector's ``price_usd`` is a quote fallback, not a settlement value.
This module never uses it to infer an outcome.  A sports resolution is accepted
only when the exchange row is finalized and a unique stored public final:

* has a verified-final marker and numeric scores;
* has complete period scores whose sums equal both final scores;
* agrees with the retrieved ESPN schedule artifact when that artifact exists;
* matches the league, local/UTC event date, team pair, and backed side uniquely.

The resulting row carries explicit verification provenance.  Other categories
remain unverified unless a future collector supplies an exchange settlement
timestamp and source URL.  This module performs no network calls and no trades.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from zoneinfo import ZoneInfo

from .data import parse_timestamp
from .report import write_json, write_jsonl


VERIFIED_STATUSES = {"verified", "verified_exchange"}
LEAGUE_PREFIXES = {
    "KXNBAGAME": "NBA", "KXNRA": "NBA", "KXNBA": "NBA",
    "KXNFLGAME": "NFL", "KXNFL": "NFL",
    "KXNCAAFGAME": "NCAAF", "KXNCAAF": "NCAAF",
    "KXNCAAMGAME": "NCAAM", "KXNCAAM": "NCAAM",
    "KXNCAAWBGAME": "NCAAW", "KXNCAAWB": "NCAAW",
}
# Spellings observed in Kalshi tickers and ESPN abbreviations.  These are
# identifier aliases only; they never determine a winner by themselves.
TEAM_ALIASES: dict[str, dict[str, tuple[str, ...]]] = {
    "NBA": {
        "GS": ("GS", "GSW"), "WSH": ("WSH", "WAS"),
        "UTAH": ("UTAH", "UTA"), "BKN": ("BKN", "PBKN"),
        "NY": ("NY", "NYK"), "SA": ("SA", "SAS"), "NO": ("NO", "NOP"),
    },
    "NFL": {
        "WSH": ("WSH", "WAS"), "ARI": ("ARI", "ARIZ"),
        "TB": ("TB", "TAM"), "JAX": ("JAX", "JAC"),
        "NYJ": ("NYJ", "NY"), "SF": ("SF", "SFO"), "KC": ("KC", "KCC"),
    },
    "NCAAF": {}, "NCAAM": {}, "NCAAW": {},
}
TICKER_RE = re.compile(
    r"^(?P<prefix>[A-Z0-9]+)-(?P<date>\d{2}[A-Z]{3}\d{2})(?P<event>.+)-(?P<side>[A-Z0-9]+)$"
)


def _number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def _periods(value: Any) -> list[float] | None:
    if isinstance(value, str):
        parts = value.split("|")
    elif isinstance(value, (list, tuple)):
        parts = list(value)
    else:
        return None
    if len(parts) < 2:
        return None
    numbers = [_number(part) for part in parts]
    if any(number is None for number in numbers):
        return None
    return [float(number) for number in numbers if number is not None]


def _valid_scores(away: Any, home: Any, away_periods: Any, home_periods: Any) -> tuple[float, float] | None:
    away_score, home_score = _number(away), _number(home)
    a_periods, h_periods = _periods(away_periods), _periods(home_periods)
    if away_score is None or home_score is None or a_periods is None or h_periods is None:
        return None
    if sum(a_periods) != away_score or sum(h_periods) != home_score:
        return None
    return away_score, home_score


def _feed_index(root: Path) -> dict[str, list[dict[str, Any]]]:
    index: dict[str, list[dict[str, Any]]] = {}
    directories = [root / "data" / "feeds", root / "data" / "strategy_lab" / "collected_feeds"]
    paths = [path for directory in directories if directory.exists()
             for path in sorted(directory.glob("schedule_*.json"))]
    for path in paths:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        source_url = str(payload.get("source_url") or "")
        if not source_url.startswith("https://"):
            continue
        # Fresh collectors use the same payload shape as the historical feeds.
        games = payload.get("games")
        if games is None and isinstance(payload.get("events"), list):
            games = []
            for event in payload["events"]:
                competition = (event.get("competitions") or [{}])[0]
                teams = {}
                for competitor in competition.get("competitors") or []:
                    team = competitor.get("team") or {}
                    teams[competitor.get("homeAway")] = {
                        "abbrev": team.get("abbreviation"), "score": competitor.get("score"),
                        "team": team.get("displayName") or team.get("name"),
                        "linescores": [item.get("value") for item in competitor.get("linescores") or []],
                    }
                status = (competition.get("status") or {}).get("type") or {}
                games.append({"game_id": event.get("id"), "status": status.get("name"),
                              "completed": status.get("completed"), "date": event.get("date"),
                              "away": teams.get("away"), "home": teams.get("home")})
        for game in games or []:
            if not isinstance(game, dict) or game.get("game_id") is None:
                continue
            status = str(game.get("status") or "").upper()
            if status not in {"STATUS_FINAL", "FINAL"} or game.get("completed") is False:
                continue
            away, home = game.get("away") or {}, game.get("home") or {}
            scores = _valid_scores(away.get("score"), home.get("score"),
                                   away.get("linescores"), home.get("linescores"))
            if scores is None:
                continue
            record = {
                "game_id": str(game["game_id"]), "source_url": source_url,
                "source_kind": "retrieved_schedule_payload",
                "retrieved_at": payload.get("fetched_at"), "path": path.as_posix(),
                "date": str(game.get("date") or payload.get("date") or ""),
                "away_score": scores[0], "home_score": scores[1],
                "away_abbr": str(away.get("abbrev") or ""), "home_abbr": str(home.get("abbrev") or ""),
                "away_team": str(away.get("team") or ""), "home_team": str(home.get("team") or ""),
                "away_periods": _periods(away.get("linescores")) or [],
                "home_periods": _periods(home.get("linescores")) or [],
                "completed": game.get("completed"),
            }
            index.setdefault(record["game_id"], []).append(record)
    return index


def _league_from_source(url: str) -> str | None:
    if "/nba/" in url:
        return "NBA"
    if "/nfl/" in url:
        return "NFL"
    if "college-football" in url:
        return "NCAAF"
    if "mens-college-basketball" in url:
        return "NCAAM"
    if "womens-college-basketball" in url:
        return "NCAAW"
    return None


def _same_abbr(league: str, left: str, right: str) -> bool:
    return left == right or right in _variants(league, left) or left in _variants(league, right)


def _load_finals(root: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    path = root / "data" / "finals" / "official_finals_feed.csv"
    counters = {"rows": 0, "invalid": 0, "feed_crosschecked": 0, "missing_feed": 0,
                "feed_only": 0, "feed_records": 0, "independent_web_records": 0,
                "independent_web_crosschecked": 0}
    feeds = _feed_index(root)
    counters["feed_records"] = sum(len(matches) for matches in feeds.values())
    by_id: dict[str, dict[str, Any]] = {}
    invalid_ids: set[str] = set()
    if path.exists():
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                counters["rows"] += 1
                if str(row.get("verified_official_final") or "").lower() != "true":
                    counters["invalid"] += 1
                    continue
                scores = _valid_scores(row.get("away_score"), row.get("home_score"),
                                       row.get("away_period_scores"), row.get("home_period_scores"))
                if scores is None or not row.get("game_id"):
                    counters["invalid"] += 1
                    continue
                game_id = str(row["game_id"])
                league = str(row.get("league") or "")
                matching_feeds = feeds.get(game_id, [])
                if matching_feeds and any(
                    f["away_score"] != scores[0] or f["home_score"] != scores[1]
                    or f["away_periods"] != (_periods(row.get("away_period_scores")) or [])
                    or f["home_periods"] != (_periods(row.get("home_period_scores")) or [])
                    or not _same_abbr(league, f["away_abbr"], row.get("away_abbr") or "")
                    or not _same_abbr(league, f["home_abbr"], row.get("home_abbr") or "")
                    for f in matching_feeds
                ):
                    counters["invalid"] += 1
                    invalid_ids.add(game_id)
                    continue
                feed = sorted(matching_feeds, key=lambda f: str(f["retrieved_at"]))[-1] if matching_feeds else None
                if feed is not None:
                    counters["feed_crosschecked"] += 1
                else:
                    counters["missing_feed"] += 1
                source_url = str(row.get("source_url") or "") or (feed or {}).get("source_url", "")
                by_id[game_id] = {
                    "game_id": game_id, "league": league, "date": str(row.get("date") or ""),
                    "away_abbr": str(row.get("away_abbr") or ""), "home_abbr": str(row.get("home_abbr") or ""),
                    "away_score": scores[0], "home_score": scores[1],
                    "away_periods": _periods(row.get("away_period_scores")) or [],
                    "home_periods": _periods(row.get("home_period_scores")) or [],
                    "source_url": source_url if source_url.startswith("https://") else "",
                    "retrieved_at": (feed or {}).get("retrieved_at"),
                    "verified_at": row.get("settled_stamp") or None,
                    "source": row.get("source") or "stored public final feed",
                    "feed_crosschecked": bool(feed),
                }
    # An externally cross-checked public final can supplement the CSV.  These
    # records contain no claim of raw API retrieval; their exact source URLs,
    # timestamps, and period scores are reviewed separately.  Conflicting
    # stored final observations are rejected, never silently selected.
    independent_path = root / "data" / "finals" / "independent_web_finals.json"
    independent: dict[str, list[dict[str, Any]]] = {}
    if independent_path.exists():
        try:
            payload = json.loads(independent_path.read_text(encoding="utf-8"))
            records = payload.get("records", []) if isinstance(payload, dict) else payload
            if not isinstance(records, list):
                raise ValueError("records must be a list")
            for record in records:
                if not isinstance(record, dict) or not record.get("game_id"):
                    counters["invalid"] += 1
                    continue
                game_id = str(record["game_id"])
                league = str(record.get("league") or "")
                away_abbr = str(record.get("away_abbr") or "")
                home_abbr = str(record.get("home_abbr") or "")
                source_url = str(record.get("source_url") or "")
                retrieved_at = record.get("retrieved_at")
                completed = record.get("completed")
                scores = _valid_scores(record.get("away_score"), record.get("home_score"),
                                       record.get("away_period_scores"),
                                       record.get("home_period_scores"))
                if (scores is None or _league_from_source(source_url) not in {None, league}
                        or not source_url.startswith("https://") or not retrieved_at
                        or completed is not True or not record.get("date")):
                    counters["invalid"] += 1
                    invalid_ids.add(game_id)
                    continue
                independent.setdefault(game_id, []).append({
                    "game_id": game_id, "league": league, "date": str(record["date"]),
                    "away_abbr": away_abbr, "home_abbr": home_abbr,
                    "away_score": scores[0], "home_score": scores[1],
                    "away_periods": _periods(record.get("away_period_scores")) or [],
                    "home_periods": _periods(record.get("home_period_scores")) or [],
                    "source_url": source_url, "retrieved_at": retrieved_at,
                    "source_kind": "independent_public_web_final",
                    "verification_method": record.get("verification_method") or "public final score table",
                })
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            counters["invalid"] += 1
            counters["independent_web_error"] = str(exc)
    counters["independent_web_records"] = sum(len(records) for records in independent.values())
    for game_id in set(feeds) | set(independent):
        candidates = feeds.get(game_id, []) + independent.get(game_id, [])
        if game_id in by_id:
            # Cross-check an existing CSV observation against every available
            # independent final, including period scores and team aliases.
            existing = by_id[game_id]
            conflicts = [c for c in candidates
                         if c["away_score"] != existing["away_score"]
                         or c["home_score"] != existing["home_score"]
                         or c["away_periods"] != existing["away_periods"]
                         or c["home_periods"] != existing["home_periods"]
                         or not _same_abbr(existing["league"], c["away_abbr"], existing["away_abbr"])
                         or not _same_abbr(existing["league"], c["home_abbr"], existing["home_abbr"])]
            if conflicts:
                invalid_ids.add(game_id)
                by_id.pop(game_id, None)
                counters["invalid"] += len(conflicts)
                continue
            existing["source_kind"] = (
                "stored_public_final_with_feed_crosscheck" if existing.get("feed_crosschecked")
                else "stored_public_final"
            )
            if independent.get(game_id):
                web = independent[game_id][-1]
                existing["source_kind"] = "stored_public_final_with_independent_web_crosscheck"
                existing["independent_crosschecked"] = True
                existing["independent_source_url"] = web["source_url"]
                existing["independent_retrieved_at"] = web["retrieved_at"]
                # Supply provenance from the independently observed public
                # final; never infer it from the exchange row or polling price.
                existing["source_url"] = existing["source_url"] or web["source_url"]
                existing["retrieved_at"] = existing["retrieved_at"] or web["retrieved_at"]
                existing["verified_at"] = existing["verified_at"] or web["retrieved_at"]
                existing["verification_method"] = web.get("verification_method", "public final score table")
                counters["feed_crosschecked"] += 1
                counters["independent_web_crosschecked"] += 1
            continue
        if game_id in invalid_ids or not candidates:
            continue
        first = candidates[0]
        if any(c["away_score"] != first["away_score"] or c["home_score"] != first["home_score"]
               or c["away_periods"] != first["away_periods"] or c["home_periods"] != first["home_periods"]
               or not _same_abbr(first["league"], c["away_abbr"], first["away_abbr"])
               or not _same_abbr(first["league"], c["home_abbr"], first["home_abbr"])
               for c in candidates[1:]):
            counters["invalid"] += len(candidates)
            invalid_ids.add(game_id)
            continue
        league = first.get("league") or _league_from_source(first["source_url"])
        if league not in LEAGUE_PREFIXES.values() or not first.get("date") or not first.get("retrieved_at"):
            continue
        feed = next((f for f in feeds.get(game_id, []) if f["retrieved_at"]), None)
        source = next((r for r in independent.get(game_id, []) if r["retrieved_at"]), first)
        by_id[game_id] = {
            "game_id": game_id, "league": league, "date": first["date"],
            "away_abbr": first["away_abbr"], "home_abbr": first["home_abbr"],
            "away_score": first["away_score"], "home_score": first["home_score"],
            "away_periods": first["away_periods"], "home_periods": first["home_periods"],
            "source_url": first["source_url"], "retrieved_at": first["retrieved_at"],
            "verified_at": first["retrieved_at"],
            "source": "independent public final web record",
            "source_kind": ("independent_public_web_final" if independent.get(game_id)
                            else first.get("source_kind", "retrieved_schedule_payload")),
            "verification_method": source.get("verification_method", "public final score table"),
            "feed_crosschecked": bool(feed),
            "independent_crosschecked": bool(independent.get(game_id)),
            "independent_source_url": source["source_url"],
            "independent_retrieved_at": source["retrieved_at"],
        }
        counters["feed_only"] += 1
        if independent.get(game_id):
            counters["independent_web_crosschecked"] += 1

    # A freshly retrieved feed can verify a final even when the old CSV does
    # not contain that game.  Conflicting feed versions are fail-closed.
    for game_id, matching in feeds.items():
        if game_id in by_id or game_id in invalid_ids:
            continue
        if any(f["away_score"] != matching[0]["away_score"]
               or f["home_score"] != matching[0]["home_score"]
               or f["away_periods"] != matching[0]["away_periods"]
               or f["home_periods"] != matching[0]["home_periods"]
               or not _same_abbr(_league_from_source(f["source_url"]) or "", f["away_abbr"], matching[0]["away_abbr"])
               or not _same_abbr(_league_from_source(f["source_url"]) or "", f["home_abbr"], matching[0]["home_abbr"])
               for f in matching[1:]):
            counters["invalid"] += 1
            invalid_ids.add(game_id)
            continue
        feed = sorted(matching, key=lambda f: str(f["retrieved_at"]))[-1]
        league = _league_from_source(feed["source_url"])
        if league is None or not feed["date"] or not feed["retrieved_at"]:
            continue
        by_id[game_id] = {
            "game_id": game_id, "league": league, "date": feed["date"],
            "away_abbr": feed["away_abbr"], "home_abbr": feed["home_abbr"],
            "away_score": feed["away_score"], "home_score": feed["home_score"],
            "away_periods": feed["away_periods"], "home_periods": feed["home_periods"],
            "source_url": feed["source_url"], "retrieved_at": feed["retrieved_at"],
            "verified_at": feed["retrieved_at"], "source": "retrieved public scoreboard payload",
            "feed_crosschecked": False,
        }
        counters["feed_only"] += 1
    return list(by_id.values()), counters


def _variants(league: str, abbr: str) -> tuple[str, ...]:
    return TEAM_ALIASES.get(league, {}).get(abbr, (abbr,))


def _ticker_date(value: str) -> str | None:
    try:
        parsed = datetime.strptime(value, "%y%b%d")
        return parsed.date().replace(year=2000 + int(value[:2])).isoformat()
    except (ValueError, IndexError):
        return None


def _official_dates(value: str) -> set[str]:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return {parsed.date().isoformat(),
                parsed.astimezone(ZoneInfo("America/New_York")).date().isoformat()}
    except ValueError:
        return set()


def _match_sports(row: dict[str, Any], finals: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, str]:
    match = TICKER_RE.match(str(row.get("ticker") or ""))
    if not match:
        return None, "not_a_supported_sports_ticker"
    prefix = match.group("prefix")
    league = LEAGUE_PREFIXES.get(prefix)
    if league is None:
        return None, "unsupported_category"
    ticker_date = _ticker_date(match.group("date"))
    if ticker_date is None:
        return None, "invalid_ticker_date"
    event, side = match.group("event"), match.group("side")
    candidates: dict[tuple[str, str], dict[str, Any]] = {}
    for final in finals:
        if final["league"] != league or ticker_date not in _official_dates(final["date"]):
            continue
        away_variants = _variants(league, final["away_abbr"])
        home_variants = _variants(league, final["home_abbr"])
        if event not in {a + h for a in away_variants for h in home_variants}:
            continue
        backed = []
        if side in away_variants:
            backed.append("away")
        if side in home_variants:
            backed.append("home")
        if len(set(backed)) != 1:
            continue
        key = (final["game_id"], backed[0])
        candidates[key] = {**final, "backed": backed[0]}
    if not candidates:
        return None, "no_unique_public_final_match"
    if len(candidates) != 1:
        return None, "ambiguous_public_final_match"
    final = next(iter(candidates.values()))
    if not final["source_url"] or not final["verified_at"]:
        return None, "final_missing_retrieved_source_or_timestamp"
    if final["away_score"] == final["home_score"]:
        return None, "tied_moneyline_has_no_binary_winner"
    winner = "away" if final["away_score"] > final["home_score"] else "home"
    expected = "yes" if final["backed"] == winner else "no"
    if str(row.get("result") or row.get("resolved_yes_no") or "").lower() != expected:
        return None, f"exchange_result_disagrees_with_public_final(expected={expected})"
    return final, "verified"


def verify_resolutions(root: str | Path, rows: Iterable[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Return audited rows and summary; never mutate the input row objects."""
    root = Path(root).resolve()
    finals, final_counters = _load_finals(root)
    output: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for original in rows:
        row = dict(original)
        ticker = str(row.get("ticker") or "")
        status = str(row.get("status") or "").lower()
        result = str(row.get("result") or row.get("resolved_yes_no") or "").lower()
        source = str(row.get("source") or "")
        row["verification_status"] = "unverified"
        row["verification"] = {}
        row["verification_reason"] = ""
        if not ticker or result not in {"yes", "no"} or not source.startswith("kalshi_demo"):
            row["verification_reason"] = "invalid_exchange_resolution"
        elif status not in {"finalized", "determined"}:
            row["verification_reason"] = "exchange_status_not_final"
        elif row.get("settlement_ts") and str(row.get("source_url") or "").startswith("https://"):
            row["verification_status"] = "verified_exchange"
            row["verification"] = {
                "method": "exchange_finalized_payload_with_settlement_timestamp",
                "source_url": row["source_url"], "verified_at": row["settlement_ts"],
            }
            row["verification_reason"] = "verified_exchange_payload"
        else:
            final, reason = _match_sports(row, finals)
            row["verification_reason"] = reason
            if final is not None:
                row["verification_status"] = "verified"
                row["verification"] = {
                    "method": "unique_independent_public_final_crosscheck",
                    "source_url": final["source_url"], "verified_at": final["verified_at"],
                    "retrieved_at": final["retrieved_at"], "game_id": final["game_id"],
                    "league": final["league"], "away_abbr": final["away_abbr"],
                    "home_abbr": final["home_abbr"], "away_score": final["away_score"],
                    "home_score": final["home_score"],
                    "away_period_scores": final["away_periods"], "home_period_scores": final["home_periods"],
                    "period_scores_sum_verified": True, "feed_crosschecked": final["feed_crosschecked"],
                    "source_kind": final.get("source_kind", "stored_public_final"),
                    "verification_method": final.get("verification_method", "stored public final crosscheck"),
                    "independent_crosschecked": final.get("independent_crosschecked", False),
                    "independent_source_url": final.get("independent_source_url"),
                    "independent_retrieved_at": final.get("independent_retrieved_at"),
                    "backed_side": final["backed"], "expected_result": result,
                    "note": "ESPN/public final is an independent cross-check, not a league-official feed claim",
                }
                row["verification_reason"] = "verified_by_unique_public_final"
        counts[row["verification_status"]] = counts.get(row["verification_status"], 0) + 1
        output.append(row)
    verified_rows = sum(1 for row in output if row["verification_status"] in VERIFIED_STATUSES)
    summary = {
        "input_rows": len(output), **counts,
        "verified": verified_rows,
        "verified_rows": verified_rows,
        "finals": final_counters,
        "policy": "price_usd is never used as a settlement outcome; unverified rows are excluded from replay",
    }
    return output, summary


def prepare_verified_resolutions(root: str | Path, input_path: str | Path,
                                 output_dir: str | Path | None = None) -> dict[str, Any]:
    """Write audit and verified-only JSONL artifacts without touching inputs."""
    root = Path(root).resolve()
    input_path = Path(input_path)
    rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    audited, summary = verify_resolutions(root, rows)
    directory = Path(output_dir) if output_dir is not None else root / "data" / "strategy_lab"
    directory.mkdir(parents=True, exist_ok=True)
    audit_path = directory / "resolution_audit.jsonl"
    verified_path = directory / "verified_resolutions.jsonl"
    write_jsonl(audit_path, audited)
    verified = [row for row in audited if row["verification_status"] in VERIFIED_STATUSES]
    write_jsonl(verified_path, verified)
    def artifact_name(path: Path) -> str:
        try:
            return path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return str(path)
    summary.update({"audit": artifact_name(audit_path), "verified_artifact": artifact_name(verified_path),
                    "verified_sha256": hashlib.sha256(verified_path.read_bytes()).hexdigest()})
    write_json(directory / "resolution_verification_summary.json", summary)
    return summary
