"""Read-only, future-session replay of archived Kalshi DEMO sports markets.

This module is deliberately an offline adapter around the paper-only
walk-forward harness.  It never calls Kalshi, ESPN, a database write API, or an
order endpoint.  The three evidence classes remain distinct:

* ``kalshi_demo_archive``: persisted demo quotes, not verified fills;
* ``official_verified``: the persisted official-final feed;
* ``synthetic_fixture``: only mechanism tests, never real archive inputs.

The official CSV's ``date`` is start-like and ``settled_stamp`` is retrieval
 time.  Neither is represented as a verified final timestamp.  Entry quotes
are strictly before the earlier of the official start and (when present) the
 demo-resolution detection time.  Historical statistics and calibration use
only rows whose retrieval timestamp is no later than the entry evaluation.
"""
from __future__ import annotations

import copy
import csv
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from savehumanity.archive_io import (
    file_sha256,
    finite_float,
    iter_archive_rows,
    parse_timestamp,
    sha256_json,
)
from savehumanity.maxexec_c57367ad import calibration_from_resolutions, load_archive

from .models import (
    DEMO_ARCHIVE_EVIDENCE,
    OFFICIAL_EVIDENCE,
    PAPER_RECORD_CLASS,
    SYNTHETIC_FIXTURE_EVIDENCE,
    Observation,
    StrategySpec,
    default_thresholds,
)
from .reporting import write_artifacts
from .research_metrics import trade_summary
from .roi_analysis import (
    VERIFIED_DEMO_EVIDENCE_CLASS,
    eligible_settled_records,
    record_evidence_class,
    settlement_exclusions,
)
from .walkforward import Ledger, iso_utc, run_walkforward

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz"
DEFAULT_FINALS = ROOT / "data/finals/official_finals_feed.csv"
DEFAULT_RESOLUTIONS = ROOT / "data/sh8b3f2a9c_74c494d2_resolutions.jsonl"
DEFAULT_OUTPUT = ROOT / "research/arena-demo-replay"
DEFAULT_SESSION_ID = "arena/d0bdd66f-savehumanity"
CHECKPOINT_VERSION = 2
_ENGINE_FILES = (
    "savehumanity/archive_io.py",
    "savehumanity/maxexec_c57367ad.py",
    "sh_4262360a/models.py",
    "sh_4262360a/research_metrics.py",
    "sh_4262360a/walkforward.py",
    "sh_4262360a/reporting.py",
    "sh_4262360a/demo_replay.py",
)

_SERIES_LEAGUE = {
    "KXNBAGAME": "NBA",
    "KXNFLGAME": "NFL",
    "KXNCAAFGAME": "NCAAF",
    "KXNCAAMBGAME": "NCAAM",
}
_JOIN_LEAGUES = {"NBA", "NFL", "NCAAF"}
_TICKER_RE = re.compile(
    r"^(?P<series>KXNBAGAME|KXNFLGAME|KXNCAAFGAME|KXNCAAMBGAME)-"
    r"(?P<date>\d{2}[A-Z]{3}\d{2})(?P<matchup>[A-Z][A-Z0-9]*)-(?P<side>[A-Z0-9]+)$"
)
# These are explicit crosswalk entries, not fuzzy team-name matching.  The
# reverse map is used only to identify the side of an already matched ticker.
_OFFICIAL_TO_ARCHIVE: dict[str, dict[str, str]] = {
    "NBA": {
        "GS": "GSW", "SA": "SAS", "NO": "NOP", "WSH": "WAS",
        "UTAH": "UTA", "NY": "NYK",
    },
    "NFL": {"JAX": "JAC"},
    # Do not infer NU->NW without a persisted league crosswalk.
    "NCAAF": {},
}


def _archive_abbr(league: str, abbr: str) -> str:
    return _OFFICIAL_TO_ARCHIVE.get(league, {}).get(abbr, abbr)


def _official_abbr(league: str, abbr: str) -> str:
    for official, archived in _OFFICIAL_TO_ARCHIVE.get(league, {}).items():
        if archived == abbr:
            return official
    return abbr


def _league_for_harness(league: str) -> str:
    return {"NCAAF": "NCAA Football"}.get(league, league)


def _first_timestamp(row: dict[str, Any], fields: Iterable[str]) -> float | None:
    for field in fields:
        value = row.get(field)
        if value is not None and value != "":
            parsed = parse_timestamp(value)
            if parsed is not None:
                return parsed
    return None


def _first_float(row: dict[str, Any], fields: Iterable[str]) -> float | None:
    for field in fields:
        value = finite_float(row.get(field))
        if value is not None:
            return value
    return None


def _portable_path(path: str | Path) -> str:
    """Use repo-relative paths in artifacts whenever the input is in ROOT."""
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def _engine_fingerprint() -> str:
    """Bind replay checkpoints to the code that produced their metrics."""
    return sha256_json({
        relative: file_sha256(ROOT / relative) for relative in _ENGINE_FILES
    })


def parse_full_game_ticker(ticker: str) -> dict[str, Any] | None:
    """Parse only the supported full-game ticker grammar."""
    match = _TICKER_RE.fullmatch(ticker or "")
    if not match:
        return None
    try:
        date_ts = datetime.strptime(
            match.group("date").title(), "%y%b%d"
        ).replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None
    return {
        "ticker": ticker,
        "series": match.group("series"),
        "league": _SERIES_LEAGUE[match.group("series")],
        "date_label": match.group("date"),
        "date_ts": date_ts,
        "matchup": match.group("matchup"),
        "side": match.group("side"),
    }


def load_official_finals(path: str | Path = DEFAULT_FINALS) -> list[dict[str, Any]]:
    """Read and hash the official-final CSV without modifying it."""
    path = Path(path)
    feed_hash = file_sha256(path)
    rows: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            row = dict(raw)
            game_id = row.get("game_id", "")
            if not game_id:
                continue
            try:
                home_score = int(row.get("home_score", ""))
                away_score = int(row.get("away_score", ""))
            except (TypeError, ValueError):
                home_score = away_score = None
            row["home_score"] = home_score
            row["away_score"] = away_score
            row["start_ts"] = parse_timestamp(row.get("date"))
            # This is retrieval/availability time, not a final-time claim.
            row["result_available_ts"] = parse_timestamp(row.get("settled_stamp"))
            row["verified_final"] = str(row.get("verified_official_final", "")).lower() == "true"
            row["payload_sha256"] = sha256_json(row)
            row["feed_sha256"] = feed_hash
            row["source_url"] = f"official-finals://{path.name}#{game_id}"
            rows.append(row)
    rows.sort(key=lambda row: (row["start_ts"] is None, row["start_ts"] or 0.0, row["game_id"]))
    return rows


def load_resolutions(path: str | Path = DEFAULT_RESOLUTIONS) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """Load demo-poll resolution metadata for cutoff/audit only.

    Resolution prices and outcomes are never copied into an entry observation.
    If duplicate tickers exist, the earliest detection timestamp is the
    conservative cutoff and the duplicate is counted in the audit counters.
    """
    path = Path(path)
    by_ticker: dict[str, dict[str, Any]] = {}
    counters = {"rows": 0, "bad_json": 0, "non_object": 0, "duplicates": 0}
    for raw in iter_archive_rows(path, counters):
        ticker = raw.get("ticker")
        if not isinstance(ticker, str) or not ticker:
            continue
        detected = parse_timestamp(raw.get("detected_at"))
        row = dict(raw)
        row["detected_ts"] = detected
        row["payload_sha256"] = sha256_json(raw)
        previous = by_ticker.get(ticker)
        if previous is not None:
            counters["duplicates"] += 1
            if detected is not None and (previous["detected_ts"] is None or detected < previous["detected_ts"]):
                by_ticker[ticker] = row
        else:
            by_ticker[ticker] = row
    return by_ticker, counters


def scan_full_game_tickers(path: str | Path = DEFAULT_ARCHIVE) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """First streaming pass: discover full-game tickers and source metadata."""
    path = Path(path)
    found: dict[str, dict[str, Any]] = {}
    counters = {"rows": 0, "bad_json": 0, "non_object": 0, "full_game_rows": 0}
    for row in iter_archive_rows(path, counters):
        ticker = row.get("ticker")
        if not isinstance(ticker, str):
            continue
        parts = parse_full_game_ticker(ticker)
        if parts is None:
            continue
        counters["full_game_rows"] += 1
        entry = found.get(ticker)
        if entry is None:
            entry = found[ticker] = {
                **parts, "row_count": 0, "titles": set(), "first_ts": None, "last_ts": None,
            }
        entry["row_count"] += 1
        title = row.get("title")
        if isinstance(title, str) and title:
            entry["titles"].add(title)
        ts = _first_timestamp(row, ("ts", "market_updated_time", "retrieved_at"))
        if ts is not None:
            entry["first_ts"] = ts if entry["first_ts"] is None else min(entry["first_ts"], ts)
            entry["last_ts"] = ts if entry["last_ts"] is None else max(entry["last_ts"], ts)
    for entry in found.values():
        entry["titles"] = sorted(entry["titles"])
    return found, counters


def _ticker_matches_game(parts: dict[str, Any], game: dict[str, Any]) -> bool:
    if parts["league"] not in _JOIN_LEAGUES or parts["league"] != game.get("league") or game.get("start_ts") is None:
        return False
    away = _archive_abbr(game["league"], game.get("away_abbr", ""))
    home = _archive_abbr(game["league"], game.get("home_abbr", ""))
    if not away or not home:
        return False
    if parts["matchup"] not in (away + home, home + away):
        return False
    side = _official_abbr(game["league"], parts["side"])
    if side not in (game.get("away_abbr"), game.get("home_abbr")):
        return False
    # Ticker dates are local-date labels, not UTC start timestamps.  A bounded
    # window accommodates that difference; multiple candidates are rejected.
    return abs(parts["date_ts"] - game["start_ts"]) <= 2 * 86400


def match_tickers_to_finals(
    tickers: dict[str, dict[str, Any]], finals: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Join unique team-pair/date candidates and reject every ambiguity."""
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_game: dict[str, list[str]] = defaultdict(list)
    for ticker, parts in tickers.items():
        for game in finals:
            if game.get("verified_final") and _ticker_matches_game(parts, game):
                candidates[ticker].append(game)
                by_game[game["game_id"]].append(ticker)
    assigned: dict[str, str] = {}
    ambiguous: set[str] = set()
    for ticker, games in candidates.items():
        unique = {game["game_id"]: game for game in games}
        if len(unique) == 1:
            assigned[ticker] = next(iter(unique))
        elif len(unique) > 1:
            ambiguous.add(ticker)
    matches: list[dict[str, Any]] = []
    rejected_games: set[str] = set()
    finals_by_id = {game["game_id"]: game for game in finals}
    for game_id, ticker_list in by_game.items():
        usable = [ticker for ticker in ticker_list if ticker in assigned and assigned[ticker] == game_id]
        game = finals_by_id[game_id]
        sides = {_official_abbr(game["league"], tickers[ticker]["side"]) for ticker in usable}
        if len(usable) != 2 or sides != {game["away_abbr"], game["home_abbr"]}:
            rejected_games.add(game_id)
            ambiguous.update(usable)
            continue
        home_ticker = next(t for t in usable if _official_abbr(game["league"], tickers[t]["side"]) == game["home_abbr"])
        away_ticker = next(t for t in usable if _official_abbr(game["league"], tickers[t]["side"]) == game["away_abbr"])
        matches.append({
            "game_id": game_id,
            "league": game["league"],
            "home_ticker": home_ticker,
            "away_ticker": away_ticker,
            "official_start": game["date"],
            "join_basis": "explicit team-pair crosswalk + bounded ticker-date window; unique two-sided match",
        })
    matches.sort(key=lambda row: (finals_by_id[row["game_id"]]["start_ts"] or float("inf"), row["game_id"]))
    matched_tickers = {row["home_ticker"] for row in matches} | {row["away_ticker"] for row in matches}
    unmatched_official = [
        {"game_id": game["game_id"], "league": game["league"], "date": game["date"],
         "away": game.get("away_abbr"), "home": game.get("home_abbr")}
        for game in finals if game["game_id"] not in {row["game_id"] for row in matches}
    ]
    audit = {
        "rule": "unique explicit-alias team pair and side, bounded +/-2 day local-date window; ambiguous matches rejected",
        "full_game_tickers": len(tickers),
        "join_eligible_tickers": sum(parts["league"] in _JOIN_LEAGUES for parts in tickers.values()),
        "unsupported_tickers": sorted(ticker for ticker, parts in tickers.items() if parts["league"] not in _JOIN_LEAGUES),
        "matched_tickers": len(matched_tickers),
        "matched_games": len(matches),
        "unmatched_tickers": sorted(set(tickers) - matched_tickers),
        "ambiguous_tickers": sorted(ambiguous),
        "unmatched_official_games": unmatched_official,
        "rejected_game_ids": sorted(rejected_games),
    }
    return matches, audit


def load_quote_rows(path: str | Path, wanted: set[str]) -> tuple[dict[str, list[dict[str, Any]]], dict[str, int]]:
    """Second streaming pass: retain valid bid/ask rows for selected tickers."""
    path = Path(path)
    quotes: dict[str, list[dict[str, Any]]] = defaultdict(list)
    counters = {"rows": 0, "bad_json": 0, "non_object": 0, "selected_rows": 0,
                "invalid_quote_rows": 0, "trade_only_rows": 0}
    for row in iter_archive_rows(path, counters):
        ticker = row.get("ticker")
        if ticker not in wanted:
            continue
        counters["selected_rows"] += 1
        ts = _first_timestamp(row, ("ts", "market_updated_time", "retrieved_at"))
        bid = _first_float(row, ("yes_bid_dollars", "yes_bid"))
        ask = _first_float(row, ("yes_ask_dollars", "yes_ask"))
        if row.get("channel") == "trade":
            counters["trade_only_rows"] += 1
        if ts is None or bid is None or ask is None or not (0.0 <= bid <= ask <= 1.0):
            counters["invalid_quote_rows"] += 1
            continue
        retrieved = parse_timestamp(row.get("retrieved_at"))
        if retrieved is None:
            retrieved = ts
        volume_field = None
        volume_value = None
        for field in ("volume_24h_fp", "volume_fp"):
            value = finite_float(row.get(field))
            if value is not None:
                volume_field, volume_value = field, value
                break
        price = _first_float(row, ("price_usd", "last_price_dollars"))
        quotes[ticker].append({
            "ticker": ticker, "ts": ts, "retrieved_at": retrieved,
            "bid": bid, "ask": ask, "price": price,
            "spread": ask - bid, "channel": row.get("channel") or "poll",
            "source": row.get("source"), "source_url": row.get("source_url"),
            "volume_field": volume_field, "volume_value": volume_value,
            "row_sha256": sha256_json(row),
        })
    for rows in quotes.values():
        rows.sort(key=lambda row: (row["ts"], row["retrieved_at"], row["row_sha256"]))
    return dict(quotes), counters


def choose_quote_pair(
    home_rows: list[dict[str, Any]], away_rows: list[dict[str, Any]], cutoff: float
) -> tuple[dict[str, Any] | None, str]:
    """Choose the latest available quote on each side strictly before cutoff."""
    def available(row: dict[str, Any]) -> bool:
        return row["ts"] < cutoff and row["retrieved_at"] < cutoff

    home = [row for row in home_rows if available(row)]
    away = [row for row in away_rows if available(row)]
    if not home or not away:
        return None, "no valid bid/ask quote pair strictly before the pre-tip/pre-resolution cutoff"
    key = lambda row: (row["ts"], row["retrieved_at"], row["row_sha256"])
    home_quote, away_quote = max(home, key=key), max(away, key=key)
    evaluated = max(home_quote["ts"], away_quote["ts"],
                    home_quote["retrieved_at"], away_quote["retrieved_at"])
    if evaluated >= cutoff:
        return None, "latest quote retrieval/evaluation timestamp is not strictly before cutoff"
    retrieved = min(home_quote["retrieved_at"], away_quote["retrieved_at"])
    quote_age = max(0.0, evaluated - min(home_quote["ts"], away_quote["ts"])) / 3600.0
    if home_quote["volume_field"] is not None and home_quote["volume_field"] == away_quote["volume_field"]:
        liquidity_metric = home_quote["volume_field"]
        liquidity_value = max(home_quote["volume_value"] or 0.0, away_quote["volume_value"] or 0.0)
    else:
        liquidity_metric, liquidity_value = "unavailable", None
    pair = {
        "home": home_quote, "away": away_quote,
        "evaluated_ts": evaluated, "retrieved_ts": retrieved,
        "quote_age_hours": quote_age,
        "spread_usd": max(home_quote["spread"], away_quote["spread"]),
        "liquidity_metric": liquidity_metric, "liquidity_value": liquidity_value,
    }
    pair["payload_sha256"] = sha256_json(pair)
    return pair, "ok"


def _historical_stats(
    team: str, league: str, current_game_id: str, finals: list[dict[str, Any]], evaluated_ts: float
) -> tuple[dict[str, Any], list[str]]:
    """Build totals only from official rows retrievable by evaluation time."""
    stats: dict[str, Any] = {"games_played": 0, "wins": 0, "losses": 0,
                             "points_for": 0.0, "points_against": 0.0}
    source_ids: list[str] = []
    for game in finals:
        if game.get("league") != league or game["game_id"] == current_game_id:
            continue
        if not game.get("verified_final") or game.get("home_score") is None or game.get("away_score") is None:
            continue
        start = game.get("start_ts")
        available = game.get("result_available_ts")
        if start is None or available is None or available < start:
            continue
        # Retrieval time, not start-like final_at, establishes availability.
        if start >= evaluated_ts or available > evaluated_ts:
            continue
        if game["home_score"] == game["away_score"]:
            continue
        if team == game.get("home_abbr"):
            won = game["home_score"] > game["away_score"]
            pf, pa = game["home_score"], game["away_score"]
        elif team == game.get("away_abbr"):
            won = game["away_score"] > game["home_score"]
            pf, pa = game["away_score"], game["home_score"]
        else:
            continue
        stats["games_played"] += 1
        stats["wins"] += int(won)
        stats["losses"] += int(not won)
        stats["points_for"] += float(pf)
        stats["points_against"] += float(pa)
        source_ids.append(game["game_id"])
    if not stats["games_played"]:
        return {}, []
    return stats, sorted(source_ids)


def build_observations(
    matches: list[dict[str, Any]], finals: list[dict[str, Any]],
    quotes: dict[str, list[dict[str, Any]]], resolutions: dict[str, dict[str, Any]],
    archive_hash: str, finals_hash: str,
) -> tuple[list[Observation], list[dict[str, Any]]]:
    """Create common pre-tip events; never use resolution outcomes as entries."""
    finals_by_id = {game["game_id"]: game for game in finals}
    observations: list[Observation] = []
    exclusions: list[dict[str, Any]] = []
    for match in matches:
        game = finals_by_id[match["game_id"]]
        tip = game.get("start_ts")
        if tip is None or not game.get("verified_final"):
            exclusions.append({"game_id": game["game_id"], "reason": "missing valid official start or verified final"})
            continue
        available = game.get("result_available_ts")
        if available is None or available < tip:
            exclusions.append({"game_id": game["game_id"],
                               "reason": "official retrieval timestamp is missing or precedes the start"})
            continue
        if game.get("home_score") is None or game.get("away_score") is None or game["home_score"] == game["away_score"]:
            exclusions.append({"game_id": game["game_id"], "reason": "moneyline settlement requires two non-tied final scores"})
            continue
        resolution_rows = [resolutions[ticker] for ticker in
                           (match["home_ticker"], match["away_ticker"]) if ticker in resolutions]
        resolution_timestamps = [row.get("detected_ts") for row in resolution_rows
                                 if row.get("detected_ts") is not None]
        resolution_ts = min(resolution_timestamps) if resolution_timestamps else None
        cutoff = min(tip, resolution_ts) if resolution_ts is not None else tip
        pair, reason = choose_quote_pair(
            quotes.get(match["home_ticker"], []), quotes.get(match["away_ticker"], []), cutoff
        )
        if pair is None:
            exclusions.append({
                "game_id": game["game_id"], "home_ticker": match["home_ticker"],
                "away_ticker": match["away_ticker"], "pre_tip_cutoff": iso_utc(tip),
                "pre_resolution_cutoff": iso_utc(resolution_ts), "reason": reason,
            })
            continue
        evaluated = pair["evaluated_ts"]
        home_stats, home_source = _historical_stats(
            game["home_abbr"], game["league"], game["game_id"], finals, evaluated
        )
        away_stats, away_source = _historical_stats(
            game["away_abbr"], game["league"], game["game_id"], finals, evaluated
        )
        stats_complete = bool(home_stats and away_stats)
        stats_ids = sorted(set(home_source + away_source))
        source_url = f"kalshi-demo-archive://{match['home_ticker']}?quote_ts={pair['home']['ts']:.6f}"
        metadata = {
            "event_type": "full_game_moneyline",
            "market_source": "kalshi_demo_archive",
            "settlement_evidence_class": OFFICIAL_EVIDENCE,
            "calibration_class": DEMO_ARCHIVE_EVIDENCE,
            "payload_sha256": pair["payload_sha256"],
            "archive_file_sha256": archive_hash,
            "official_feed_sha256": finals_hash,
            "home_ticker": match["home_ticker"], "away_ticker": match["away_ticker"],
            "quote_pair": pair, "quote_valid": True,
            "quote_age_hours": pair["quote_age_hours"],
            "liquidity_metric": pair["liquidity_metric"], "liquidity_value": pair["liquidity_value"],
            "liquidity_evidence_class": ("archive_volume_proxy_not_open_interest"
                                          if pair["liquidity_metric"] in ("volume_24h_fp", "volume_fp")
                                          else "missing"),
            "open_interest_source": "not available; post-game database OI deliberately excluded",
            "settlement_source_url": game["source_url"],
            "settlement_payload_sha256": game["payload_sha256"],
            "final_timestamp_verified": False,
            "final_timestamp_basis": "official_feed_date_start_like_not_verified_final_time",
            "result_available_at": iso_utc(game.get("result_available_ts")),
            "result_availability_basis": "official_feed_settled_stamp_retrieval_time_not_final_time",
            "pre_tip_cutoff": iso_utc(tip),
            "pre_resolution_cutoff": iso_utc(resolution_ts),
            "resolution_detected_at": iso_utc(resolution_ts),
            "resolution_detected_by_ticker": {
                ticker: iso_utc(resolutions[ticker].get("detected_ts"))
                for ticker in (match["home_ticker"], match["away_ticker"]) if ticker in resolutions
            },
            "resolution_cutoff_basis": "strictly before earliest detection proxy across both sides; resolution price/result never used for entry",
            "quote_cutoff": iso_utc(cutoff),
            "stats_complete": stats_complete,
            "stats_source_game_ids": stats_ids,
            "stats_payload_sha256": sha256_json(stats_ids),
            "stats_availability_basis": "official rows with settled_stamp retrieval time <= evaluation; not final_at",
            "stats_evidence_class": OFFICIAL_EVIDENCE if stats_complete else "missing",
            "injury_status_basis": "no verified pre-game injury snapshot supplied; INJURY_RISK fails closed",
            "rest_travel_basis": "pre-registered neutral modelling assumptions, not verified team inputs",
            "verified_demo_fill": False, "no_orders": True,
            "join_basis": match["join_basis"],
        }
        observations.append(Observation(
            game_id=game["game_id"],
            date=datetime.fromtimestamp(tip, timezone.utc).date().isoformat(),
            league=_league_for_harness(game["league"]),
            home=game.get("home_team") or game["home_abbr"],
            away=game.get("away_team") or game["away_abbr"],
            market_ticker=match["home_ticker"],
            market_home_price=pair["home"]["ask"], market_away_price=pair["away"]["ask"],
            home_stats=home_stats, away_stats=away_stats,
            home_score=game["home_score"], away_score=game["away_score"], verified_final=True,
            evidence_class=DEMO_ARCHIVE_EVIDENCE, source_url=source_url,
            retrieved_at=iso_utc(pair["retrieved_ts"]), evaluated_at=iso_utc(evaluated),
            tip_time=iso_utc(tip), final_at=iso_utc(tip),
            injury_status_known=False, injury_adjustment=0.0, relied_player_out_unpriced=False,
            spread_usd=pair["spread_usd"], open_interest=None,
            rest_home_days=2, rest_away_days=2, travel_home_miles=0.0, travel_away_miles=0.0,
            metadata=metadata,
        ))
    observations.sort(key=lambda obs: (parse_timestamp(obs.evaluated_at) or float("inf"), obs.game_id))
    return observations, exclusions


def frozen_strategy_specs() -> list[StrategySpec]:
    """Pre-register variants before any replay result is inspected."""
    base = default_thresholds()
    base.update({
        "max_quote_age_hours": 6.0,
        "min_entry_price_usd": 0.01, "max_entry_price_usd": 0.99,
        "allowed_sides": ("yes", "no"),
        # Volume is only a named research proxy, never a substitute for OI.
        "min_volume_24h_fp": 1.0, "min_volume_fp": 1.0,
    })
    strict = copy.deepcopy(base)
    strict.update({
        "max_spread_usd": 0.04, "min_ev_per_contract_usd": 0.02,
        "max_estimator_disagreement": 0.10, "max_quote_age_hours": 2.0,
        "min_entry_price_usd": 0.05, "max_entry_price_usd": 0.95,
        "min_calibration_events": 12,
    })
    conservative = copy.deepcopy(base)
    conservative.update({
        "max_spread_usd": 0.03, "min_ev_per_contract_usd": 0.03,
        "max_estimator_disagreement": 0.05, "max_quote_age_hours": 1.0,
        "min_entry_price_usd": 0.10, "max_entry_price_usd": 0.90,
        "min_calibration_events": 16,
    })
    common = {
        "universe": ("NBA", "NFL", "NCAA Football"),
        "settlement_rule": "Official final scores settle paper records only; demo archive quotes are not fills; unknown injury status fails closed",
        "account": "paper_only_no_orders",
    }
    return [
        StrategySpec(strategy_id="SH-REPLAY-DEMO-BASE-V1",
                     signal="Archived demo asks + retrieval-time-filtered official history; frozen base gates", thresholds=base, **common),
        StrategySpec(strategy_id="SH-REPLAY-DEMO-STRICT-V1",
                     signal="Archived demo asks + retrieval-time-filtered official history; frozen strict gates", thresholds=strict, **common),
        StrategySpec(strategy_id="SH-REPLAY-DEMO-CONSERVATIVE-V1",
                     signal="Archived demo asks + retrieval-time-filtered official history; frozen conservative gates", thresholds=conservative, **common),
    ]


def prepare_replay(
    archive_path: str | Path = DEFAULT_ARCHIVE, finals_path: str | Path = DEFAULT_FINALS,
    resolutions_path: str | Path = DEFAULT_RESOLUTIONS, session_id: str = DEFAULT_SESSION_ID,
) -> dict[str, Any]:
    """Read-only preparation shared by all frozen strategy runs."""
    archive_path, finals_path, resolutions_path = Path(archive_path), Path(finals_path), Path(resolutions_path)
    archive_hash, finals_hash = file_sha256(archive_path), file_sha256(finals_path)
    finals = load_official_finals(finals_path)
    resolutions, resolution_counters = load_resolutions(resolutions_path)
    tickers, archive_counters = scan_full_game_tickers(archive_path)
    matches, join_audit = match_tickers_to_finals(tickers, finals)
    wanted = {row[key] for row in matches for key in ("home_ticker", "away_ticker")}
    quotes, quote_counters = load_quote_rows(archive_path, wanted)
    observations, exclusions = build_observations(
        matches, finals, quotes, resolutions, archive_hash, finals_hash
    )
    # Calibration is a separate diagnostic over demo resolutions.  It uses
    # strictly pre-resolution prices and is never an official settlement claim.
    resolution_series, calibration_archive_counters = load_archive(archive_path, tickers=set(resolutions))
    resolution_rows = list(resolutions.values())
    finals_by_id = {game["game_id"]: game for game in finals}
    tip_by_ticker = {
        match[key]: finals_by_id[match["game_id"]]["date"]
        for match in matches for key in ("home_ticker", "away_ticker")
    }
    calibration = calibration_from_resolutions(
        resolution_series, resolution_rows, tip_by_ticker=tip_by_ticker
    )
    manifest = {
        "session_id": session_id,
        "archive": {"path": _portable_path(archive_path), "sha256": archive_hash, "counters": archive_counters},
        "official_finals": {"path": _portable_path(finals_path), "sha256": finals_hash, "rows": len(finals)},
        "resolutions": {"path": _portable_path(resolutions_path), "sha256": file_sha256(resolutions_path),
                        "unique_tickers": len(resolutions), "counters": resolution_counters},
        "quote_scan": quote_counters,
        "calibration_archive_scan": calibration_archive_counters,
        "evidence_classes": [SYNTHETIC_FIXTURE_EVIDENCE, PAPER_RECORD_CLASS,
                             DEMO_ARCHIVE_EVIDENCE, OFFICIAL_EVIDENCE],
        "evidence_class_roles": {
            SYNTHETIC_FIXTURE_EVIDENCE: "mechanism-test inputs only",
            PAPER_RECORD_CLASS: "paper execution records; never verified fills",
            DEMO_ARCHIVE_EVIDENCE: "persisted Kalshi demo quotes",
            OFFICIAL_EVIDENCE: "official final outcomes and retrieval-time evidence",
        },
        "timestamp_cautions": {
            "official_date": "start-like; not verified final_at",
            "official_settled_stamp": "retrieval/availability time; not verified final_at",
            "demo_resolution_detected_at": "detection proxy; not official settlement time",
        },
    }
    return {
        "matches": matches, "join_audit": join_audit, "observations": observations,
        "quote_exclusions": exclusions, "manifest": manifest,
        "resolution_calibration": calibration, "finals": finals, "resolutions": resolutions,
        "quotes": quotes,
    }


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._") or "strategy"


def _result_payload(result: dict[str, Any]) -> dict[str, Any]:
    ledger = result.get("ledger")
    payload = {key: value for key, value in result.items() if key != "ledger"}
    payload["ledger_entries"] = ledger.entries if isinstance(ledger, Ledger) else []
    return payload


def _load_result(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    ledger = Ledger()
    ledger.entries = payload.pop("ledger_entries", [])
    payload["ledger"] = ledger
    return payload


def _calibration_view(result: dict[str, Any]) -> dict[str, Any]:
    """Keep the post-run diagnostic separate from walk-forward calibration."""
    diagnostics = result.get("prediction_diagnostics", {})
    models = diagnostics.get("models", {})
    fields = ("n", "brier", "log_loss", "accuracy", "accuracy_ci95")
    return {
        key: {field: models.get(key, {}).get(field) for field in fields}
        for key in ("p_estimator_a", "p_estimator_b", "p_model", "p_market", "p_final")
    }


def _result_ledger_entries(result: dict[str, Any]) -> list[dict[str, Any]] | None:
    if "ledger_entries" in result:
        return result.get("ledger_entries") or []
    ledger = result.get("ledger")
    if ledger is not None and hasattr(ledger, "entries"):
        return list(ledger.entries)
    return None


def _leaderboard(results: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for strategy_id, result in results.items():
        records = result["records"]
        ledger_entries = _result_ledger_entries(result)
        eligible = eligible_settled_records(records, ledger_entries)
        trade = trade_summary(eligible)
        exclusions = settlement_exclusions(records, ledger_entries)
        timing = result.get("timing_metrics", {})
        gate_rows = result.get("gate_metrics", {}).get("by_gate", [])
        pass_fractions = [r.get("gate_pass_fraction") for r in records
                          if isinstance(r.get("gate_pass_fraction"), (int, float))]
        settled_count = len(eligible)
        verified_count = sum(
            record_evidence_class(row) == VERIFIED_DEMO_EVIDENCE_CLASS for row in eligible
        )
        rows.append({
            "strategy_id": strategy_id,
            "strategy_sha256": result["strategy"]["payload_sha256"],
            "evaluations": len(records),
            "paper_trades": sum(row.get("decision") == "BET" for row in records),
            "settled_paper_trades": settled_count,
            "paper_pnl_usd": trade["pnl_usd"],
            "paper_roi_pct": trade["roi_pct"],
            "win_rate": trade["win_rate"],
            "win_rate_ci95": trade["win_rate_ci95"],
            "max_drawdown_usd": trade["max_drawdown_usd"],
            "max_drawdown_pct_of_bankroll": trade["max_drawdown_pct_of_bankroll"],
            "profit_factor": trade["profit_factor"],
            "risk_reward_ratio": trade["risk_reward_ratio"],
            "mean_ev_per_contract": trade["mean_ev_per_contract"],
            "invalid_settled_records": sum(
                count for reason, count in exclusions.items() if "invalid_pnl" in reason
            ),
            "settlement_exclusions": exclusions,
            "verified_demo_trades": verified_count,
            "rejected": sum(row.get("decision") == "REJECT" for row in records),
            "ledger_verify": result.get("ledger_verify", {}).get("ok", False),
            "paper_record_class": "paper" if result.get("mode") == "paper" else "read_only_evaluation",
            "evidence_classes": sorted({record_evidence_class(row) for row in records}),
            "settlement_evidence_classes": sorted({
                (row.get("market_conditions") or {}).get("settlement_evidence_class") for row in records
                if (row.get("market_conditions") or {}).get("settlement_evidence_class") is not None}),
            "decision_counts": dict(Counter(row.get("decision") or "unknown" for row in records)),
            "execution_class_counts": dict(Counter(row.get("execution_class") or "unknown" for row in records)),
            "verified_demo_trade_flags": sum(row.get("verified_demo_trade") is True for row in records),
            "calibration": _calibration_view(result),
            "calibration_basis": result.get("calibration_basis", "post-run diagnostic"),
            "average_gate_pass_fraction": (
                sum(pass_fractions) / len(pass_fractions) if pass_fractions else None),
            "gate_pass_rates": {row["gate"]: row.get("pass_rate") for row in gate_rows},
            "timing": timing,
            "league_metrics": result.get("league_trade_metrics", []),
            "event_type_metrics": result.get("event_type_trade_metrics", []),
            "execution_metrics": result.get("execution_trade_metrics", []),
            "evidence_metrics": result.get("evidence_trade_metrics", []),
            "small_sample": settled_count < 5,
            "rank": None, "rank_scope": "legacy_paper_roi", "rank_reason": None,
        })
    for row in rows:
        if row["settled_paper_trades"] == 0:
            row["rank_reason"] = "no eligible settled records"
        elif row["settled_paper_trades"] < 5:
            row["rank_reason"] = (
                f"small sample n={row['settled_paper_trades']} (<5); descriptive ROI only"
            )
        elif row["paper_roi_pct"] is None:
            row["rank_reason"] = "ROI undefined: no positive settled cost basis"
    rankable = [row for row in rows if row["rank_reason"] is None]
    rankable.sort(key=lambda row: (
        -float(row["paper_roi_pct"]), -float(row["paper_pnl_usd"]), row["strategy_id"]
    ))
    for index, row in enumerate(rankable, 1):
        row["rank"] = index
    rows.sort(key=lambda row: (
        row["rank"] is None,
        -(row["paper_roi_pct"] if row["rank"] is not None else 0.0),
        row["strategy_id"],
    ))
    return rows


def _fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return format(value, f".{digits}f")
    return str(value)


def _pct(value: Any) -> str:
    return "—" if value is None else format(value, ".2%")


def _render_leaderboard(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Frozen archived-DEMO replay leaderboard", "",
        "> PAPER ONLY — NO ORDERS, NO VERIFIED DEMO FILLS. "
        "Archived demo quotes and official finals are separate evidence classes.", "",
        "| Rank | Strategy | Evaluations | Paper trades | Settled | Paper PnL $ | Paper ROI % | Win rate | Max DD $ | Risk/reward | Final Brier | Avg gates | Verified demo | Small n |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        final_calibration = row["calibration"].get("p_final", {})
        lines.append(
            f"| {row['rank'] if row['rank'] is not None else '—'} | `{row['strategy_id']}` | {row['evaluations']} | {row['paper_trades']} | "
            f"{row['settled_paper_trades']} | {row['paper_pnl_usd']:.4f} | "
            f"{_fmt(row['paper_roi_pct'])} | {_pct(row['win_rate'])} | "
            f"{_fmt(row['max_drawdown_usd'])} | {_fmt(row['risk_reward_ratio'])} | "
            f"{_fmt(final_calibration.get('brier'))} | "
            f"{_pct(row['average_gate_pass_fraction'])} | {row['verified_demo_trades']} | "
            f"{'yes' if row['small_sample'] else 'no'} |"
        )
    unranked = [row for row in rows if row["rank"] is None]
    if unranked:
        lines += ["", "Unranked (descriptive only): " + "; ".join(
            f"`{row['strategy_id']}` — {row['rank_reason']}" for row in unranked
        )]
    lines += [
        "", "Rankings require at least five eligible settled paper trades. Rejected counterfactuals, "
        "malformed settlements, and unverified demo labels are excluded. See `research_comparison.md` "
        "for separate calibration, drawdown, risk/reward, sport, timing, gate, and execution rankings.", ""
    ]
    return "\n".join(lines)


def _ranking(rows: list[dict[str, Any]], getter, *, reverse: bool = True,
             require_settled: bool = False, require_prediction: bool = False) -> list[dict[str, Any]]:
    eligible = []
    for row in rows:
        value = getter(row)
        if value is None or not isinstance(value, (int, float)):
            continue
        if require_settled and row["settled_paper_trades"] <= 0:
            continue
        if require_prediction and row["calibration"].get("p_final", {}).get("n", 0) <= 0:
            continue
        prediction_n = row["calibration"].get("p_final", {}).get("n", 0)
        if require_prediction:
            sample_n = prediction_n
        elif require_settled:
            sample_n = row["settled_paper_trades"]
        else:
            sample_n = row["evaluations"]
        if (require_settled or require_prediction) and sample_n < 5:
            continue
        eligible.append({
            "strategy_id": row["strategy_id"], "value": value,
            "settled_paper_trades": row["settled_paper_trades"],
            "prediction_n": prediction_n,
            "small_sample": sample_n < 5,
        })
    eligible.sort(key=lambda item: (
        -item["value"] if reverse else item["value"], item["strategy_id"]))
    return eligible


def _group_comparison(rows: list[dict[str, Any]], group_key: str,
                      field: str) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        for group in row.get(group_key, []):
            output.append({
                "strategy_id": row["strategy_id"], "group_field": field,
                "group": group.get(field, "unknown"),
                "evaluations": group.get("evaluations", 0),
                "settled_paper_trades": group.get("n", 0),
                "wins": group.get("wins", 0), "win_rate": group.get("win_rate"),
                "roi_pct": group.get("roi_pct"), "pnl_usd": group.get("pnl_usd"),
                "max_drawdown_usd": group.get("max_drawdown_usd"),
                "risk_reward_ratio": group.get("risk_reward_ratio"),
                "reliable": group.get("reliable", False),
                "invalid_settled_records": group.get("invalid_settled_records", 0),
            })
    return output


def _research_comparison(results: dict[str, dict[str, Any]],
                         leaderboard: list[dict[str, Any]]) -> dict[str, Any]:
    rows = leaderboard
    rankings = {
        "roi_pct": _ranking(rows, lambda r: r["paper_roi_pct"], require_settled=True),
        "win_rate": _ranking(rows, lambda r: r["win_rate"], require_settled=True),
        "brier_p_final": _ranking(
            rows, lambda r: r["calibration"].get("p_final", {}).get("brier"),
            reverse=False, require_prediction=True),
        "log_loss_p_final": _ranking(
            rows, lambda r: r["calibration"].get("p_final", {}).get("log_loss"),
            reverse=False, require_prediction=True),
        "max_drawdown_usd": _ranking(
            rows, lambda r: r["max_drawdown_usd"], reverse=False, require_settled=True),
        "risk_reward_ratio": _ranking(rows, lambda r: r["risk_reward_ratio"], require_settled=True),
        "average_gate_pass_fraction": _ranking(rows, lambda r: r["average_gate_pass_fraction"]),
    }
    ranked_ids = {name: {item["strategy_id"] for item in items}
                  for name, items in rankings.items()}
    unranked = [
        {"strategy_id": row["strategy_id"],
         "metrics_without_eligible_sample": [
             name for name, ids in ranked_ids.items() if row["strategy_id"] not in ids]}
        for row in rows
    ]
    return {
        "basis": (
            "Frozen strategies on identical prepared events. Trade and calibration rankings require at least five "
            "eligible observations; smaller samples remain descriptive and unranked; "
            "calibration rankings are post-run diagnostics over pre-event predictions, not verified out-of-sample "
            "calibration. No composite score is implied; small samples remain flagged."
        ),
        "small_sample_threshold": 5,
        "strategies": rows,
        "rankings": rankings,
        "unranked": unranked,
        "by_league": _group_comparison(rows, "league_metrics", "league"),
        "by_event_type": _group_comparison(rows, "event_type_metrics", "event_type"),
        "by_execution_class": _group_comparison(rows, "execution_metrics", "execution_class"),
        "by_evidence_class": _group_comparison(
            rows, "evidence_metrics", "market_conditions.evidence_class"),
        "timing": [
            {"strategy_id": row["strategy_id"], "timing": row["timing"],
             "average_gate_pass_fraction": row["average_gate_pass_fraction"],
             "gate_pass_rates": row["gate_pass_rates"]}
            for row in rows
        ],
        "execution_evidence": [
            {"strategy_id": row["strategy_id"], "paper_record_class": row["paper_record_class"],
             "decision_counts": row["decision_counts"],
             "execution_class_counts": row["execution_class_counts"],
             "evidence_classes": row["evidence_classes"],
             "settlement_evidence_classes": row["settlement_evidence_classes"],
             "orders_placed": 0, "verified_demo_trades": row["verified_demo_trades"],
             "verified_demo_trade_flags": row["verified_demo_trade_flags"]}
            for row in rows
        ],
    }


def _render_research_comparison(comparison: dict[str, Any]) -> str:
    lines = [
        "# Multi-dimensional frozen-strategy research comparison", "",
        "> READ-ONLY / PAPER-ONLY. No orders or verified demo fills. "
        "Each ranking is separate; no composite score or profitability claim is made.", "",
        comparison["basis"], "",
    ]
    ranking_titles = {
        "roi_pct": ("ROI ranking", "Paper ROI %", False),
        "win_rate": ("Win-rate ranking", "Win rate", True),
        "brier_p_final": ("Final-probability Brier ranking (lower is better)", "Brier", False),
        "log_loss_p_final": ("Final-probability log-loss ranking (lower is better)", "Log loss", False),
        "max_drawdown_usd": ("Maximum drawdown ranking (lower is better)", "Max drawdown $", False),
        "risk_reward_ratio": ("Average win/loss risk-reward ranking", "Risk/reward", False),
        "average_gate_pass_fraction": ("Gate-configuration diagnostic", "Average gates passed", True),
    }
    for key, (title, label, percent) in ranking_titles.items():
        lines += [f"## {title}", ""]
        items = comparison["rankings"][key]
        if not items:
            lines += ["_No eligible observations; strategy is explicitly unranked for this metric._", ""]
            continue
        lines += [f"| Rank | Strategy | {label} | Settled paper trades | Prediction n | Small n |",
                  "|---:|---|---:|---:|---:|---|"]
        for index, item in enumerate(items, 1):
            value = _pct(item["value"]) if percent else _fmt(item["value"])
            lines.append(f"| {index} | `{item['strategy_id']}` | {value} | "
                         f"{item['settled_paper_trades']} | {item['prediction_n']} | "
                         f"{'yes' if item['small_sample'] else 'no'} |")
        lines.append("")
    lines += ["## Sport/category comparison (paper trades only)", "",
              "| Strategy | League | Evaluations | Settled | Win rate | ROI % | Max DD $ | Risk/reward | Reliable n>=5 |",
              "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for row in comparison["by_league"]:
        lines.append(f"| `{row['strategy_id']}` | {row['group']} | {row['evaluations']} | "
                     f"{row['settled_paper_trades']} | {_pct(row['win_rate'])} | {_fmt(row['roi_pct'])} | "
                     f"{_fmt(row['max_drawdown_usd'])} | {_fmt(row['risk_reward_ratio'])} | "
                     f"{'yes' if row['reliable'] else 'no'} |")
    lines += ["", "## Timing and gate configuration", "",
              "| Strategy | Median seconds to close | Median quote age hours | Average gates passed |",
              "|---|---:|---:|---:|"]
    for row in comparison["timing"]:
        timing = row["timing"]
        lines.append(f"| `{row['strategy_id']}` | {_fmt(timing.get('median_seconds_to_close'), 1)} | "
                     f"{_fmt(timing.get('median_quote_age_hours'), 3)} | "
                     f"{_pct(row['average_gate_pass_fraction'])} |")
    lines += ["", "## Execution evidence", "",
              "| Strategy | Record class | Decisions | Evidence classes | Orders | Verified demo trades | Demo flags |",
              "|---|---|---|---|---:|---:|---:|"]
    for row in comparison["execution_evidence"]:
        lines.append(f"| `{row['strategy_id']}` | {row['paper_record_class']} | "
                     f"{row['decision_counts']} | {', '.join(row['evidence_classes'])} | "
                     f"{row['orders_placed']} | {row['verified_demo_trades']} | "
                     f"{row['verified_demo_trade_flags']} |")
    lines += ["", "Calibration values are post-run diagnostics only. Archived DEMO quotes and official finals remain distinct; "
              "rejected counterfactuals never contribute trade PnL.", ""]
    return "\n".join(lines)


def _render_replay_report(prepared: dict[str, Any], leaderboard: list[dict[str, Any]],
                          results: dict[str, dict[str, Any]]) -> str:
    audit = prepared["join_audit"]
    manifest = prepared["manifest"]
    lines = [
        "# Archived Kalshi DEMO full-game replay", "",
        "> **READ-ONLY / PAPER-ONLY / NO ORDERS.** No live collection or authentication check was performed.", "",
        "## Evidence and timestamp policy", "",
        f"- Session scope: `{manifest.get('session_id', 'unspecified')}`; output is read-only research, not a live session.",
        "- Paper is an execution class, distinct from synthetic-fixture inputs; neither is a verified demo fill.",
        "- Archived market rows are `kalshi_demo_archive`; they are not verified fills.",
        "- Official finals are `official_verified`; their outcomes settle paper records only.",
        "- Synthetic fixtures are mechanism tests and are not used as real archive inputs.",
        "- Official `date` is start-like; `settled_stamp` is retrieval time. Neither is called a verified final time.",
        "- Entry quotes must be strictly before the official start and, when present, demo-resolution detection time.",
        "- Historical stats/calibration require official retrieval time <= evaluation time; resolution results never enter entry observations.",
        "- Verified settlement requires scores and valid final/availability chronology; pre-tip or missing retrieval evidence is excluded.",
        "- Unknown pre-game injury status fails the hard INJURY_RISK gate. Post-game database OI is not used.", "",
        "## Coverage", "",
        f"- Full-game archive tickers: **{audit['full_game_tickers']}** "
        f"({audit.get('join_eligible_tickers', audit['full_game_tickers'])} join-eligible)",
        f"- Unsupported college-basketball tickers retained in audit: **{len(audit.get('unsupported_tickers', []))}**; no NCAAM/NCAAW official-final join is claimed",
        f"- Uniquely matched two-sided games: **{audit['matched_games']}** ({audit['matched_tickers']} tickers)",
        f"- Quote evaluations emitted: **{len(prepared['observations'])}**",
        f"- Quote/settlement exclusions retained: **{len(prepared['quote_exclusions'])}**",
        f"- Official final rows: **{manifest['official_finals']['rows']}**",
        f"- Demo resolution tickers: **{manifest['resolutions']['unique_tickers']}**", "",
        "## Frozen strategy comparison (chronological)", "",
        _render_leaderboard(leaderboard), "",
        "The full multi-dimensional comparison is in `research_comparison.md` and `research_comparison.json`.", "",
        "## Interpretation", "",
        "A zero-trade or small-sample result is a fail-closed data/gate result, not evidence of profitability or unprofitability. "
        "No threshold was tuned from these results. Each strategy used the same prepared events and a frozen pre-registration hash.", "",
        "## Resume", "",
        "`resume_checkpoint.json` is keyed by input/source fingerprints, an engine fingerprint, and each strategy hash, seed, and simulation count. "
        "Completed results reload from JSON; incomplete runs resume the ledger, calibration history, and daily-unit state. "
        "An input or engine mismatch fails closed; use `--no-resume` for a fresh run rather than reusing stale results.", "",
    ]
    return "\n".join(lines)


def run_replay(
    archive_path: str | Path = DEFAULT_ARCHIVE, finals_path: str | Path = DEFAULT_FINALS,
    resolutions_path: str | Path = DEFAULT_RESOLUTIONS, output_dir: str | Path = DEFAULT_OUTPUT,
    *, specs: list[StrategySpec] | None = None, n_sims: int = 2000, seed: int = 20261225,
    resume: bool = True, session_id: str = DEFAULT_SESSION_ID,
) -> dict[str, Any]:
    """Run/read-only replay with atomic, fingerprinted resume checkpoints."""
    if n_sims < 1:
        raise ValueError("n_sims must be positive")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    prepared = prepare_replay(archive_path, finals_path, resolutions_path, session_id=session_id)
    observations = prepared["observations"]
    specs = specs if specs is not None else frozen_strategy_specs()
    input_fingerprint = sha256_json({
        "archive_sha256": prepared["manifest"]["archive"]["sha256"],
        "finals_sha256": prepared["manifest"]["official_finals"]["sha256"],
        "resolutions_sha256": prepared["manifest"]["resolutions"]["sha256"],
        "observations": [obs.to_dict() for obs in observations],
        "session_id": session_id, "n_sims": n_sims, "seed": seed,
    })
    spec_fingerprint = {spec.strategy_id: sha256_json(spec.payload()) for spec in specs}
    checkpoint_path = output_dir / "resume_checkpoint.json"
    engine_fingerprint = _engine_fingerprint()
    checkpoint: dict[str, Any] = {
        "version": CHECKPOINT_VERSION, "session_id": session_id,
        "input_fingerprint": input_fingerprint, "engine_fingerprint": engine_fingerprint,
        "spec_fingerprints": spec_fingerprint, "strategies": {},
    }
    if resume and checkpoint_path.exists():
        old = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if old.get("session_id") != session_id:
            raise ValueError("resume checkpoint session mismatch; choose a new output directory")
        if old.get("version") != CHECKPOINT_VERSION or old.get("input_fingerprint") != input_fingerprint:
            raise ValueError("resume checkpoint input fingerprint mismatch; choose a new output directory")
        if old.get("engine_fingerprint") != engine_fingerprint:
            raise ValueError("resume checkpoint engine fingerprint mismatch; use --no-resume for a fresh run")
        if old.get("spec_fingerprints") != spec_fingerprint:
            raise ValueError("resume checkpoint strategy fingerprint mismatch; choose a new output directory")
        checkpoint = old
    elif not resume:
        # Do not delete any source data; just start a fresh output checkpoint.
        _atomic_json(checkpoint_path, checkpoint)

    results: dict[str, dict[str, Any]] = {}
    for spec in specs:
        safe_id = _safe_id(spec.strategy_id)
        strategy_dir = output_dir / "strategies" / safe_id
        strategy_dir.mkdir(parents=True, exist_ok=True)
        result_path = strategy_dir / "result.json"
        old_strategy = checkpoint["strategies"].get(spec.strategy_id, {})
        if resume and old_strategy.get("completed") and result_path.exists():
            result = _load_result(result_path)
            results[spec.strategy_id] = result
            _atomic_json(result_path, _result_payload(result))
            write_artifacts(result, strategy_dir)
            continue

        def save_state(state: dict[str, Any], spec: StrategySpec = spec, result_path: Path = result_path) -> None:
            checkpoint["strategies"][spec.strategy_id] = {
                **state, "completed": False, "result_path": str(result_path.relative_to(output_dir)),
            }
            _atomic_json(checkpoint_path, checkpoint)

        result = run_walkforward(
            observations, spec=spec, mode="paper", n_sims=n_sims, seed=seed,
            out_dir=strategy_dir,
            resume_state=(old_strategy if old_strategy.get("next_index") is not None
                          and not old_strategy.get("completed") else None),
            state_callback=save_state,
        )
        _atomic_json(result_path, _result_payload(result))
        # Standard content-addressed reports are retained alongside result.json.
        write_artifacts(result, strategy_dir)
        checkpoint["strategies"][spec.strategy_id] = {
            "next_index": len(observations), "completed": True,
            "result_path": str(result_path.relative_to(output_dir)),
            "strategy_payload_sha256": result["strategy"]["payload_sha256"],
            "seed": seed, "n_sims": n_sims,
        }
        _atomic_json(checkpoint_path, checkpoint)
        results[spec.strategy_id] = result

    leaderboard = _leaderboard(results)
    comparison = _research_comparison(results, leaderboard)
    _atomic_json(output_dir / "leaderboard.json", leaderboard)
    (output_dir / "leaderboard.md").write_text(_render_leaderboard(leaderboard), encoding="utf-8")
    _atomic_json(output_dir / "research_comparison.json", comparison)
    (output_dir / "research_comparison.md").write_text(
        _render_research_comparison(comparison), encoding="utf-8")
    _atomic_json(output_dir / "join_audit.json", prepared["join_audit"])
    _atomic_json(output_dir / "source_manifest.json", prepared["manifest"])
    _atomic_json(output_dir / "quote_exclusions.json", prepared["quote_exclusions"])
    _atomic_json(output_dir / "resolution_calibration.json", prepared["resolution_calibration"])
    report = _render_replay_report(prepared, leaderboard, results)
    (output_dir / "replay_report.md").write_text(report, encoding="utf-8")
    summary = {
        "session_id": session_id,
        "execution_policy": "READ_ONLY_PAPER_ONLY_NO_ORDERS",
        "orders_placed": 0, "verified_demo_trades": 0,
        "input_fingerprint": input_fingerprint,
        "engine_fingerprint": engine_fingerprint,
        "strategy_fingerprints": spec_fingerprint,
        "evaluations": {key: len(value["records"]) for key, value in results.items()},
        "leaderboard": leaderboard,
        "research_comparison": _portable_path(output_dir / "research_comparison.md"),
        "checkpoint": _portable_path(checkpoint_path),
        "report": _portable_path(output_dir / "replay_report.md"),
    }
    _atomic_json(output_dir / "run_summary.json", summary)
    return {"prepared": prepared, "results": results, "leaderboard": leaderboard,
            "research_comparison": comparison, "checkpoint": checkpoint,
            "output_dir": str(output_dir), "summary": summary}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE))
    parser.add_argument("--finals", default=str(DEFAULT_FINALS))
    parser.add_argument("--resolutions", default=str(DEFAULT_RESOLUTIONS))
    parser.add_argument("--out-dir", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--n-sims", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--session-id", default=DEFAULT_SESSION_ID)
    parser.add_argument("--no-resume", action="store_true")
    args = parser.parse_args()
    outcome = run_replay(args.archive, args.finals, args.resolutions, args.out_dir,
                         n_sims=args.n_sims, seed=args.seed, resume=not args.no_resume,
                         session_id=args.session_id)
    print(json.dumps(outcome["summary"], indent=2, sort_keys=True, default=str))
