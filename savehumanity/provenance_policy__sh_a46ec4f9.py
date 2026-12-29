"""Offline Tier-A/Tier-B provenance research for session sh_a46ec4f9.

This module deliberately does NOT change the canonical gates, pipeline, or
order path.  It reads the canonical SQLite database through SQLite's read-only
URI mode and answers a narrow question: what provenance do the stored inputs
actually have, and would a separately frozen DEMO-only Tier-B research policy
unlock any sports-profile signal?

The output is a counterfactual provenance screen, not a trading decision and
not a historical ROI backtest.  Stored gate outcomes are kept separate from
recomputed input screens so a later ingestion can never rewrite history.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "savehumanity.db"
OUT_JSON = ROOT / "data" / "provenance_policy__sh_a46ec4f9.json"
OUT_MD = ROOT / "reports" / "PROVENANCE_POLICY__sh_a46ec4f9.md"
PREREG_PATH = ROOT / "strategies" / "prereg_provenance_tierb_demo__sh_a46ec4f9.json"
SESSION_ID = "sh_a46ec4f9"
CLAIM_ISSUE = 311

TIER_A = "TIER_A_OFFICIAL"
TIER_B = "TIER_B_ESPN"
DEMO = "DEMO_EXCHANGE"
SYNTHETIC = "SYNTHETIC"
UNVERIFIED = "UNVERIFIED"

OFFICIAL_HOSTS = {
    "stats.nba.com", "official.nba.com", "cdn.nba.com", "api.nba.com",
}
ESPN_HOSTS = {"site.api.espn.com", "site.web.api.espn.com"}
DEMO_HOSTS = {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}

SLA_HOURS = {
    "games": 24.0,       # schedule
    "team_stats": 168.0, # statistics/ratings
    "players": 168.0,    # player statistics
    "injuries": 12.0,    # injury report
    "markets": 1.0,      # executable quote
}

# The ESPN fallback in this database is explicitly labelled Tier B and does
# not contain the opponent/advanced fields used by the full sports profile.
FULL_GAME_STAT_FIELDS = (
    "games_played", "wins", "losses", "points_for", "points_against",
    "opp_points_for", "opp_points_against", "pace", "off_rating",
    "def_rating", "net_rating",
)
RATING_FIELDS = ("games_played", "wins", "losses", "points_for", "points_against")

GAME_INGESTION_KINDS = (
    "nba_scoreboard", "espn_scoreboard", "espn_schedule", "schedule",
    "seed_slate", "kalshi_demo_markets",
)
STAT_INGESTION_KINDS = (
    "nba_stats_traditional", "espn_standings_fallback", "espn_team_stats",
    "team_stats",
)
PLAYER_INGESTION_KINDS = ("nba_player_stats", "espn_player_stats", "player_stats")
INJURY_INGESTION_KINDS = (
    "injury_report_pdf", "espn_injuries", "espn_injury_report", "injuries",
)


def open_readonly(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Open a database without creating, migrating, or committing anything."""
    path = Path(db_path).resolve()
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def iso_ts(value: float | int | None) -> str | None:
    if value is None:
        return None
    try:
        return dt.datetime.fromtimestamp(float(value), tz=dt.timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _host(value: str) -> str:
    """Extract a hostname without trusting a lookalike URL or a source label."""
    if not value:
        return ""
    text = str(value).strip()
    if "://" in text:
        try:
            return (urlsplit(text).hostname or "").lower()
        except ValueError:
            return ""
    # Source columns sometimes contain a human suffix, e.g.
    # ``site.api.espn.com (Tier B fallback)``.
    return text.split("(", 1)[0].strip().split("/", 1)[0].lower()


def _is_demo_host(host: str) -> bool:
    return host in DEMO_HOSTS or host.endswith(".demo.kalshi.co")


def classify_source(source: str | None, source_url: str | None = None,
                    notes: str | None = None) -> str:
    """Classify only explicitly recognizable source families.

    Synthetic data is always excluded.  Official NBA hosts are Tier A for this
    research; ESPN is labelled Tier B because that is how the canonical
    fallback ingestion is labelled.  Kalshi demo quotes are a separate evidence
    class and never become official sports schedule/statistics evidence.
    """
    src = str(source or "")
    url = str(source_url or "")
    note = str(notes or "")
    src_upper = src.upper()
    url_lower = url.lower()
    note_upper = note.upper()
    synthetic = (
        "SEED" in src_upper
        or "SYNTHETIC" in src_upper
        or url_lower.startswith("seed://")
        or ("SYNTHETIC" in note_upper and "NON-SYNTHETIC" not in note_upper
            and "NON_SYNTHETIC" not in note_upper)
    )
    if synthetic:
        return SYNTHETIC

    url_host = _host(url)
    host = url_host or _host(src)
    if host in OFFICIAL_HOSTS:
        return TIER_A
    if host in ESPN_HOSTS or host.endswith(".espn.com"):
        return TIER_B
    if _is_demo_host(host):
        return DEMO
    # A source label alone is enough only when no URL contradicts it.  A
    # lookalike URL must not be rescued by a ``kalshi_demo`` source string.
    if not url_host and "kalshi_demo" in src.lower():
        return DEMO
    return UNVERIFIED


def sanitize_url(value: str | None) -> str | None:
    """Keep a source link while stripping any userinfo/query credentials."""
    if not value:
        return None
    text = str(value)
    if "://" not in text:
        return text
    try:
        parts = urlsplit(text)
        host = parts.hostname or ""
        if parts.port:
            host += f":{parts.port}"
        # Query strings are not needed for provenance identity and can carry
        # tokens on some undocumented feeds.  Keep only scheme/host/path.
        return urlunsplit((parts.scheme, host, parts.path, "", ""))
    except ValueError:
        return None


class IngestionIndex:
    """In-memory exact batch index; no row-level SQL writes or network access."""

    def __init__(self, conn: sqlite3.Connection, as_of: float | None = None):
        if as_of is None:
            rows = conn.execute("SELECT * FROM ingestions").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM ingestions WHERE retrieved_at<=?", (float(as_of),)
            ).fetchall()
        self.rows = [dict(r) for r in rows]
        self.by_time: dict[float, list[dict]] = defaultdict(list)
        self.by_hash_time: dict[tuple[float, str], list[dict]] = defaultdict(list)
        for row in self.rows:
            try:
                ts = float(row["retrieved_at"])
            except (TypeError, ValueError):
                continue
            self.by_time[ts].append(row)
            sha = row.get("payload_sha256")
            if sha:
                self.by_hash_time[(ts, str(sha))].append(row)

    @staticmethod
    def _compatible(source: str | None, source_url: str | None,
                    ing: dict) -> bool:
        a = classify_source(source, source_url)
        b = classify_source(ing.get("source"), ing.get("source_url"))
        if a == UNVERIFIED or b == UNVERIFIED:
            return str(source or "") == str(ing.get("source") or "")
        return a == b

    def matching(self, row: dict, *, kind: str | Iterable[str] | None = None) -> list[dict]:
        try:
            ts = float(row.get("retrieved_at"))
        except (TypeError, ValueError):
            return []
        sha = row.get("payload_sha256")
        candidates = (self.by_hash_time.get((ts, str(sha)), [])
                      if sha else list(self.by_time.get(ts, [])))
        kinds = None
        if kind is not None:
            kinds = {kind} if isinstance(kind, str) else set(kind)
        out = []
        for ing in candidates:
            if kinds is not None and ing.get("kind") not in kinds:
                continue
            if not self._compatible(row.get("source"), row.get("source_url"), ing):
                continue
            out.append(ing)
        return out


def _one_match(index: IngestionIndex, row: dict, *, kind: str | Iterable[str] | None = None) -> tuple[dict | None, bool]:
    candidates = index.matching(row, kind=kind)
    if not candidates:
        return None, False
    # Multiple different batches at one timestamp are ambiguous when the row
    # has no hash of its own.  Never pick one arbitrarily.
    identities = {(x.get("kind"), x.get("source"), x.get("source_url"),
                   x.get("payload_sha256")) for x in candidates}
    if len(identities) > 1:
        return None, True
    return candidates[0], False


def assess_record(conn: sqlite3.Connection, table: str, row: dict | sqlite3.Row,
                  index: IngestionIndex, reference_ts: float,
                  *, kind: str | Iterable[str] | None = None) -> dict[str, Any]:
    """Return source, hash-link, freshness, and verification evidence for a row."""
    r = dict(row)
    match, ambiguous = _one_match(index, r, kind=kind)
    retrieved = r.get("retrieved_at")
    try:
        retrieved_float = float(retrieved) if retrieved is not None else None
    except (TypeError, ValueError):
        retrieved_float = None
    source = r.get("source") or (match or {}).get("source")
    source_url = r.get("source_url") or (match or {}).get("source_url")
    tier = classify_source(source, source_url, r.get("notes"))
    row_sha = r.get("payload_sha256")
    ing_sha = (match or {}).get("payload_sha256")
    if row_sha and match and str(row_sha) == str(ing_sha):
        hash_evidence = "row_sha256"
    elif match and ing_sha:
        hash_evidence = "batch_sha256_only"
    else:
        hash_evidence = "none"
    age_hours = None
    future_timestamp = False
    if retrieved_float is not None:
        age_hours = (float(reference_ts) - retrieved_float) / 3600.0
        future_timestamp = age_hours < -1e-9
        if future_timestamp:
            age_hours = None
    sla = SLA_HOURS.get(table)
    fresh = bool(
        age_hours is not None and not future_timestamp and sla is not None
        and age_hours <= sla + 1e-9
    )
    verified = bool(
        match is not None and not ambiguous and source_url
        and tier not in (SYNTHETIC, UNVERIFIED) and hash_evidence != "none"
        and not future_timestamp
    )
    return {
        "table": table,
        "record_id": r.get("ticker") or r.get("game_id") or r.get("player_id") or r.get("id"),
        "source": source,
        "source_url": sanitize_url(source_url),
        "tier": tier,
        "retrieved_at": retrieved_float,
        "retrieved_at_utc": iso_ts(retrieved_float),
        "age_hours_at_reference": (round(age_hours, 6) if age_hours is not None else None),
        "fresh": fresh,
        "sla_hours": sla,
        "future_timestamp": future_timestamp,
        "row_sha256_present": bool(row_sha),
        "hash_evidence": hash_evidence,
        "ingestion_id": (match or {}).get("id"),
        "ingestion_kind": (match or {}).get("kind"),
        "ingestion_sha256": ing_sha,
        "ingestion_match": match is not None,
        "ambiguous_batch": ambiguous,
        "verified": verified,
    }


def snapshot_timestamp(conn: sqlite3.Connection) -> float:
    """Use the latest stored event time, not the sandbox wall clock."""
    queries = [
        "SELECT MAX(retrieved_at) FROM ingestions",
        "SELECT MAX(retrieved_at) FROM markets",
        "SELECT MAX(retrieved_at) FROM team_stats",
        "SELECT MAX(retrieved_at) FROM players",
        "SELECT MAX(retrieved_at) FROM injuries",
        "SELECT MAX(retrieved_at) FROM games",
        "SELECT MAX(ts) FROM price_ticks",
    ]
    values = []
    for query in queries:
        try:
            value = conn.execute(query).fetchone()[0]
            if value is not None:
                values.append(float(value))
        except sqlite3.Error:
            continue
    return max(values) if values else dt.datetime.now(dt.timezone.utc).timestamp()


def _latest_team_stats(conn: sqlite3.Connection, league: str, teams: Iterable[str],
                       as_of: float) -> dict[str, dict]:
    teams = list(teams)
    if not teams:
        return {}
    placeholders = ",".join("?" * len(teams))
    rows = conn.execute(
        f"SELECT * FROM team_stats WHERE league=? AND team IN ({placeholders}) "
        "AND retrieved_at<=? ORDER BY retrieved_at DESC, id DESC",
        (league, *teams, float(as_of)),
    ).fetchall()
    latest: dict[str, dict] = {}
    for row in rows:
        latest.setdefault(row["team"], dict(row))
    return latest


def _latest_player_batches(conn: sqlite3.Connection, league: str, teams: Iterable[str],
                           as_of: float) -> dict[str, list[dict]]:
    teams = list(teams)
    if not teams:
        return {}
    placeholders = ",".join("?" * len(teams))
    rows = conn.execute(
        f"SELECT * FROM players WHERE league=? AND team IN ({placeholders}) "
        "AND retrieved_at<=? ORDER BY retrieved_at DESC, player_id DESC",
        (league, *teams, float(as_of)),
    ).fetchall()
    by_team_time: dict[tuple[str, float], list[dict]] = defaultdict(list)
    latest_time: dict[str, float] = {}
    for row in rows:
        team = row["team"]
        ts = float(row["retrieved_at"])
        latest_time[team] = max(latest_time.get(team, float("-inf")), ts)
        by_team_time[(team, ts)].append(dict(row))
    return {team: by_team_time[(team, ts)] for team, ts in latest_time.items()}


def _current_injuries(conn: sqlite3.Connection, league: str, teams: Iterable[str],
                      as_of: float) -> list[dict]:
    teams = list(teams)
    if not teams:
        return []
    placeholders = ",".join("?" * len(teams))
    rows = conn.execute(
        f"SELECT * FROM injuries WHERE league=? AND team IN ({placeholders}) "
        "AND retrieved_at<=? ORDER BY retrieved_at DESC, id DESC",
        (league, *teams, float(as_of)),
    ).fetchall()
    current: dict[tuple[str, str], dict] = {}
    for row in rows:
        current.setdefault((row["team"], row["player"]), dict(row))
    return list(current.values())


def _missing_fields(row: dict, fields: Iterable[str]) -> list[str]:
    return [field for field in fields if row.get(field) is None]


def _allowed_tiers(policy: str) -> set[str]:
    return {TIER_A} if policy == "tier_a" else {TIER_A, TIER_B}


def evaluate_market_ratings_provenance(conn: sqlite3.Connection, game: dict,
                                       as_of: float) -> dict[str, Any]:
    """Time-aware ratings screen for the existing market-slate path.

    This intentionally does not require an official schedule: market-slate is
    a separate frozen profile whose game rows are demo-event-derived.  It only
    assesses the two team-ratings inputs and never emits or orders a signal.
    """
    index = IngestionIndex(conn, as_of=as_of)
    teams = [game["away_team"], game["home_team"]]
    stats = _latest_team_stats(conn, game["league"], teams, as_of)
    reasons: list[str] = []
    assessments = []
    for team in teams:
        row = stats.get(team)
        if row is None:
            reasons.append(f"missing team ratings for {team}")
            continue
        a = assess_record(conn, "team_stats", row, index, as_of, kind=STAT_INGESTION_KINDS)
        assessments.append(a)
        if not a["verified"]:
            reasons.append(f"unverified team ratings for {team}")
        if a["tier"] not in (TIER_A, TIER_B):
            reasons.append(f"ratings tier {a['tier']} for {team}")
        missing = _missing_fields(row, RATING_FIELDS)
        if missing:
            reasons.append(f"ratings fields missing for {team}: {','.join(missing)}")
        if not a["fresh"]:
            reasons.append(f"stale/missing ratings freshness for {team}")
    return {
        "ok": not reasons and len(assessments) == 2,
        "reasons": list(dict.fromkeys(reasons)),
        "inputs": assessments,
        "as_of": float(as_of),
        "as_of_utc": iso_ts(as_of),
    }


def evaluate_game_provenance(conn: sqlite3.Connection, game: dict | sqlite3.Row,
                             as_of: float, policy: str = "tier_b_demo_research") -> dict[str, Any]:
    """Screen all sports-model inputs at a historical signal timestamp.

    ``tier_a`` delegates to the canonical official-only provenance function.
    ``tier_b_demo_research`` is a conservative counterfactual: it permits
    explicitly labelled ESPN inputs but still requires a complete schedule,
    statistics, player, injury, hash, and freshness evidence.  It never changes
    a stored gate or produces an order.
    """
    if policy not in ("tier_a", "tier_b_demo_research"):
        raise ValueError(f"unknown policy {policy}")
    g = dict(game)
    as_of = float(as_of)
    teams = [g["away_team"], g["home_team"]]
    stats = _latest_team_stats(conn, g["league"], teams, as_of)
    players = _latest_player_batches(conn, g["league"], teams, as_of)
    injuries = _current_injuries(conn, g["league"], teams, as_of)
    index = IngestionIndex(conn, as_of=as_of)

    if policy == "tier_a":
        try:
            from .validation import game_provenance
        except ImportError:  # direct ``python savehumanity/<module>.py`` execution
            if str(ROOT) not in sys.path:
                sys.path.insert(0, str(ROOT))
            from savehumanity.validation import game_provenance
        home_players = players.get(g["home_team"], [])
        away_players = players.get(g["away_team"], [])
        ok, reasons = game_provenance(
            conn, g, stats.get(g["home_team"]), stats.get(g["away_team"]),
            home_players, away_players, injuries,
        )
        return {
            "policy": policy, "ok": bool(ok), "reasons": list(reasons),
            "as_of": as_of, "as_of_utc": iso_ts(as_of),
            "game": g["game_id"], "inputs": {
                "home_stats": stats.get(g["home_team"]),
                "away_stats": stats.get(g["away_team"]),
                "home_players": home_players, "away_players": away_players,
                "injuries": injuries,
            },
        }

    reasons: list[str] = []
    allowed = _allowed_tiers(policy)
    game_assessment = assess_record(conn, "games", g, index, as_of, kind=GAME_INGESTION_KINDS)
    if not game_assessment["verified"]:
        reasons.append("schedule/game row lacks exact verified ingestion")
    if game_assessment["tier"] not in allowed:
        reasons.append(f"schedule source tier {game_assessment['tier']} is not eligible")
    if game_assessment["tier"] == TIER_A and game_assessment["ingestion_kind"] != "nba_scoreboard":
        reasons.append("official schedule requires an nba_scoreboard ingestion")
    if game_assessment["tier"] == TIER_B and game_assessment["ingestion_kind"] not in ("espn_scoreboard", "espn_schedule"):
        reasons.append("ESPN schedule requires an espn_scoreboard/espn_schedule ingestion")
    if not game_assessment["fresh"]:
        reasons.append("schedule input is stale or missing")

    stat_assessments = []
    for team in teams:
        row = stats.get(team)
        if row is None:
            reasons.append(f"missing team statistics for {team}")
            continue
        a = assess_record(conn, "team_stats", row, index, as_of, kind=STAT_INGESTION_KINDS)
        stat_assessments.append(a)
        if not a["verified"]:
            reasons.append(f"unverified team statistics for {team}")
        if a["tier"] not in allowed:
            reasons.append(f"statistics tier {a['tier']} for {team} is not eligible")
        if a["tier"] == TIER_A:
            for required_kind in ("nba_stats_traditional", "nba_stats_opponent", "nba_stats_advanced"):
                if not index.matching(row, kind=required_kind):
                    reasons.append(f"official statistics batch missing for {team}: {required_kind}")
        elif a["tier"] == TIER_B and a["ingestion_kind"] not in ("espn_standings_fallback", "espn_team_stats"):
            reasons.append(f"ESPN statistics batch kind is invalid for {team}")
        missing = _missing_fields(row, FULL_GAME_STAT_FIELDS)
        if missing:
            reasons.append(f"full-game statistics fields missing for {team}: {','.join(missing)}")
        if not a["fresh"]:
            reasons.append(f"statistics freshness failed for {team}")

    player_assessments = []
    player_batch_times = set()
    for team in teams:
        rows = players.get(team, [])
        if not rows:
            reasons.append(f"missing player-stat rows for {team}")
            continue
        for row in rows:
            a = assess_record(conn, "players", row, index, as_of, kind=PLAYER_INGESTION_KINDS)
            player_assessments.append(a)
            if not a["verified"]:
                reasons.append(f"unverified player-stat row for {team}/{row.get('player_id')}")
            if a["tier"] not in allowed:
                reasons.append(f"player-stat tier {a['tier']} for {team} is not eligible")
            if not a["fresh"]:
                reasons.append(f"player-stat freshness failed for {team}")
            if a["ingestion_kind"] not in PLAYER_INGESTION_KINDS:
                reasons.append(f"player-stat batch kind missing/invalid for {team}")
            if a["tier"] == TIER_A and a["ingestion_kind"] != "nba_player_stats":
                reasons.append(f"official player-stat batch kind is invalid for {team}")
            if a["tier"] == TIER_B and a["ingestion_kind"] not in ("espn_player_stats", "player_stats"):
                reasons.append(f"ESPN player-stat batch kind is invalid for {team}")
            if a["retrieved_at"] is not None:
                player_batch_times.add(a["retrieved_at"])
    if len(player_batch_times) > 1:
        reasons.append("player rows do not come from one consistent batch")

    injury_assessments = []
    injury_teams = {r.get("team") for r in injuries}
    if injury_teams != set(teams):
        reasons.append("current injury rows are missing for one or both teams")
    for row in injuries:
        a = assess_record(conn, "injuries", row, index, as_of, kind=INJURY_INGESTION_KINDS)
        injury_assessments.append(a)
        if not a["verified"] or not a["row_sha256_present"]:
            reasons.append(f"injury row lacks verified row hash/batch for {row.get('player')}")
        if a["tier"] not in allowed:
            reasons.append(f"injury tier {a['tier']} for {row.get('team')} is not eligible")
        if not a["fresh"]:
            reasons.append(f"injury freshness failed for {row.get('team')}")
        if not a["ingestion_kind"] or "injur" not in str(a["ingestion_kind"]).lower():
            reasons.append(f"injury batch kind missing/invalid for {row.get('player')}")
        if a["tier"] == TIER_A and a["ingestion_kind"] != "injury_report_pdf":
            reasons.append(f"official injury batch kind is invalid for {row.get('player')}")
        if a["tier"] == TIER_B and a["ingestion_kind"] not in ("espn_injuries", "espn_injury_report"):
            reasons.append(f"ESPN injury batch kind is invalid for {row.get('player')}")

    return {
        "policy": policy,
        "ok": not reasons,
        "reasons": list(dict.fromkeys(reasons)),
        "as_of": as_of,
        "as_of_utc": iso_ts(as_of),
        "game": g["game_id"],
        "game_assessment": game_assessment,
        "statistics": stat_assessments,
        "players": player_assessments,
        "injuries": injury_assessments,
    }


def _signal_path(strategy_id: str) -> str:
    return "market_slate" if "market-slate" in str(strategy_id).lower() else "sports"


def _stored_provenance(conn: sqlite3.Connection, signal_id: int) -> bool | None:
    row = conn.execute(
        "SELECT passed FROM validation_gates WHERE signal_id=? AND gate_name='PROVENANCE'",
        (signal_id,),
    ).fetchone()
    return None if row is None else bool(row[0])


def _market_at_signal(conn: sqlite3.Connection, ticker: str, as_of: float) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if row is None:
        return {"verified": False, "reasons": ["market row missing"]}
    if row["retrieved_at"] is None or float(row["retrieved_at"]) > float(as_of):
        return {"verified": False, "reasons": ["current market row postdates signal; historical quote batch not reconstructed"]}
    index = IngestionIndex(conn, as_of=as_of)
    a = assess_record(conn, "markets", dict(row), index, as_of, kind=("kalshi_demo_markets",))
    return {
        "verified": a["verified"] and a["tier"] == DEMO and a["fresh"],
        "assessment": a,
        "reasons": [] if a["verified"] and a["tier"] == DEMO and a["fresh"] else ["market quote provenance/freshness failed"],
    }


def _inventory(conn: sqlite3.Connection, reference_ts: float) -> dict[str, Any]:
    index = IngestionIndex(conn)
    tables = ("games", "team_stats", "players", "injuries", "markets")
    table_summary = []
    source_summary: Counter[tuple] = Counter()
    examples: dict[str, list[dict]] = defaultdict(list)
    for table in tables:
        counts = Counter()
        for row in conn.execute(f"SELECT * FROM {table}"):
            a = assess_record(conn, table, dict(row), index, reference_ts)
            counts["rows"] += 1
            counts[f"tier_{a['tier'].lower()}"] += 1
            counts[f"hash_{a['hash_evidence']}"] += 1
            if a["verified"]:
                counts["verified"] += 1
            if a["fresh"]:
                counts["fresh"] += 1
            if a["verified"] and a["fresh"]:
                counts["verified_and_fresh"] += 1
            if a["tier"] == SYNTHETIC:
                counts["synthetic"] += 1
            key = (table, a["tier"], a["source"], a["source_url"], a["hash_evidence"])
            source_summary[key] += 1
            if len(examples[table]) < 3 and not a["verified"]:
                examples[table].append({
                    "record_id": a["record_id"], "tier": a["tier"],
                    "source": a["source"], "source_url": a["source_url"],
                    "reasons": ["unverified", "synthetic" if a["tier"] == SYNTHETIC else "see source/hash evidence"],
                })
        table_summary.append({
            "table": table, **dict(counts),
            "rows": counts["rows"], "verified": counts["verified"],
            "fresh": counts["fresh"], "verified_and_fresh": counts["verified_and_fresh"],
        })
    ingestion_summary = []
    grouped: Counter[tuple] = Counter()
    truncated = Counter()
    for row in index.rows:
        grouped[(row.get("source"), row.get("kind"), row.get("source_url"))] += 1
        if "truncated" in str(row.get("notes") or "").lower():
            truncated[(row.get("source"), row.get("kind"))] += 1
    for (source, kind, url), n in sorted(grouped.items(), key=lambda x: (-x[1], str(x[0]))):
        ingestion_summary.append({
            "source": source, "kind": kind, "source_url": sanitize_url(url),
            "count": n, "truncated_batches": truncated[(source, kind)],
        })
    return {
        "tables": table_summary,
        "sources": [
            {"table": k[0], "tier": k[1], "source": k[2], "source_url": k[3],
             "hash_evidence": k[4], "rows": n}
            for k, n in sorted(source_summary.items(), key=lambda x: (x[0][0], -x[1], str(x[0])))
        ],
        "unverified_examples": dict(examples),
        "ingestions": ingestion_summary,
    }


def analyze(db_path: str | Path = DB_PATH) -> dict[str, Any]:
    """Run the read-only provenance audit and return a JSON-serializable payload."""
    conn = open_readonly(db_path)
    reference_ts = snapshot_timestamp(conn)
    inventory = _inventory(conn, reference_ts)
    index = IngestionIndex(conn)

    signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id")]
    games = {r["game_id"]: dict(r) for r in conn.execute("SELECT * FROM games")}
    audit_rows = []
    reason_counts: Counter[tuple[str, str, str]] = Counter()
    for signal in signals:
        path = _signal_path(signal["strategy_id"])
        game = games.get(signal["game_id"])
        as_of = float(signal["ts"] or signal["created_at"] or reference_ts)
        stored = _stored_provenance(conn, int(signal["id"]))
        row = {
            "id": signal["id"], "path": path, "game_id": signal["game_id"],
            "ticker": signal["ticker"], "strategy_id": signal["strategy_id"],
            "stored_decision": signal["decision"], "stored_provenance": stored,
            "as_of": as_of, "as_of_utc": iso_ts(as_of),
        }
        if game is None:
            row.update({"tier_a_game_inputs_ok": False, "tier_b_game_inputs_ok": False,
                        "ratings_screen_ok": False,
                        "blocking_reasons": ["linked game row missing"]})
        elif path == "sports":
            tier_a = evaluate_game_provenance(conn, game, as_of, "tier_a")
            tier_b = evaluate_game_provenance(conn, game, as_of, "tier_b_demo_research")
            market = _market_at_signal(conn, signal["ticker"], as_of)
            row.update({
                "tier_a_game_inputs_ok": tier_a["ok"],
                "tier_b_game_inputs_ok": tier_b["ok"],
                "tier_a_reasons": tier_a["reasons"],
                "tier_b_reasons": tier_b["reasons"],
                "market_at_signal_ok": market["verified"],
                "tier_b_full_provenance_ok": bool(tier_b["ok"] and market["verified"]),
                "blocking_reasons": tier_b["reasons"] + market["reasons"],
            })
            for reason in tier_b["reasons"]:
                reason_counts[("sports", "tier_b", reason)] += 1
        else:
            ratings = evaluate_market_ratings_provenance(conn, game, as_of)
            row.update({
                "ratings_screen_ok": ratings["ok"],
                "ratings_reasons": ratings["reasons"],
                # The proposal explicitly does not redefine this path.
                "tier_b_game_inputs_ok": None,
                "blocking_reasons": [] if ratings["ok"] else ratings["reasons"],
            })
            for reason in ratings["reasons"]:
                reason_counts[("market_slate", "ratings", reason)] += 1
        row["historical_reconstruction_limited"] = any(
            "missing" in reason.lower() or "postdates" in reason.lower()
            for reason in row.get("blocking_reasons", [])
        )
        audit_rows.append(row)

    def count(path: str, field: str, value: Any = True) -> int:
        return sum(1 for r in audit_rows if r["path"] == path and r.get(field) is value)

    sports = [r for r in audit_rows if r["path"] == "sports"]
    slate = [r for r in audit_rows if r["path"] == "market_slate"]
    summary = {
        "signals_total": len(audit_rows),
        "sports_signals": len(sports),
        "sports_stored_provenance_pass": sum(1 for r in sports if r["stored_provenance"] is True),
        "sports_tier_a_game_inputs_ok": count("sports", "tier_a_game_inputs_ok"),
        "sports_tier_b_game_inputs_ok": count("sports", "tier_b_game_inputs_ok"),
        "sports_tier_b_full_provenance_ok": count("sports", "tier_b_full_provenance_ok"),
        "sports_potentially_unlocked_by_tier_b": sum(
            1 for r in sports
            if r["stored_provenance"] is not True and r.get("tier_b_full_provenance_ok") is True
        ),
        "market_slate_signals": len(slate),
        "market_slate_stored_provenance_pass": sum(1 for r in slate if r["stored_provenance"] is True),
        "market_slate_ratings_screen_ok": count("market_slate", "ratings_screen_ok"),
        "market_slate_ratings_screen_not_reproducible": (
            len(slate) - count("market_slate", "ratings_screen_ok")
        ),
        "market_slate_historical_reconstruction_limited": sum(
            1 for r in slate if r.get("historical_reconstruction_limited") is True
        ),
        "sports_historical_reconstruction_limited": sum(
            1 for r in sports if r.get("historical_reconstruction_limited") is True
        ),
        "market_slate_proposal_changed": False,
    }
    # A screen pass is only an unlock candidate when the exact demo quote was
    # also available at the signal time.  Otherwise it remains blocked/review.
    summary["sports_remaining_blocked_or_unassessable"] = (
        summary["sports_signals"] - summary["sports_potentially_unlocked_by_tier_b"]
    )

    prereg = json.loads(PREREG_PATH.read_text(encoding="utf-8")) if PREREG_PATH.exists() else None
    prereg_sha = sha256_file(PREREG_PATH) if PREREG_PATH.exists() else None
    if prereg:
        assert prereg.get("emitting") is False
        assert prereg.get("execution", {}).get("enabled") is False

    if summary["sports_potentially_unlocked_by_tier_b"] == 0:
        recommendation = (
            "DO NOT ACTIVATE Tier-B execution on this snapshot. The sports-profile inputs remain "
            "blocked; keep the proposal non-emitting and complete verified feeds first."
        )
    else:
        recommendation = (
            "Tier-B unlocked candidate signals exist, but they remain non-emitting until a separate "
            "owner-approved, out-of-sample-validated strategy version and read-only demo auth check."
        )

    payload = {
        "session_id": SESSION_ID,
        "claim_issue": CLAIM_ISSUE,
        "branch": "arena/a46ec4f9-savehumanity",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "snapshot_ts": reference_ts,
        "snapshot_utc": iso_ts(reference_ts),
        "source_db": "data/savehumanity.db",
        "mode": "read_only_offline_demo_research_no_orders",
        "database_sha256_before": sha256_file(db_path),
        "inventory": inventory,
        "signal_summary": summary,
        "signal_audit": audit_rows,
        "blocking_reasons": [
            {"path": path, "screen": screen, "reason": reason, "count": n}
            for (path, screen, reason), n in sorted(reason_counts.items(), key=lambda x: (-x[1], x[0]))
        ],
        "preregistration": {
            "path": str(PREREG_PATH.relative_to(ROOT)),
            "sha256": prereg_sha,
            "status": (prereg or {}).get("status"),
            "emitting": (prereg or {}).get("emitting"),
            "execution_enabled": (prereg or {}).get("execution", {}).get("enabled"),
        },
        "recommendation": recommendation,
        "limitations": [
            "No network request, credential read, authentication call, order, cancellation, or settlement was performed.",
            "Stored PROVENANCE gate outcomes are historical evidence; recomputed screens use inputs available at each signal timestamp and do not rewrite those outcomes.",
            "A current markets row that postdates a signal is not treated as a historical quote; that signal remains unassessable/blocked rather than being backfilled with lookahead.",
            "Some historical inputs were overwritten or not retained in the current tables. A failed reconstruction is labelled not reproducible, not as proof that the original stored gate failed.",
            "This is a provenance screen, not an ROI, calibration, or settlement study. No verified final-score outcome dataset was used.",
            "Source tiers are based on explicit source/host labels; unknown sources remain UNVERIFIED.",
        ],
    }
    payload["database_sha256_after"] = sha256_file(db_path)
    conn.close()
    return payload


def _table(rows: list[dict], columns: list[str]) -> list[str]:
    lines = ["| " + " | ".join(columns) + " |", "|" + "|".join(["---"] * len(columns)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in columns) + " |")
    return lines


def render_markdown(payload: dict[str, Any]) -> str:
    s = payload["signal_summary"]
    inv = {r["table"]: r for r in payload["inventory"]["tables"]}
    prereg = payload["preregistration"]
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH — Provenance Policy Research (`sh_a46ec4f9`)",
        "",
        f"- **Claim:** GitHub Issue #{payload['claim_issue']}",
        f"- **Branch:** `{payload['branch']}`",
        f"- **Snapshot:** `{payload['snapshot_utc']}` (latest stored event time)",
        f"- **Source DB:** `{payload['source_db']}` — opened with SQLite `mode=ro`",
        f"- **Preregistration:** `{prereg['path']}` (`sha256={prereg['sha256']}`)",
        f"- **Status:** `{prereg['status']}`; emitting=`{prereg['emitting']}`; execution_enabled=`{prereg['execution_enabled']}`",
        "- **Orders placed:** 0. No credentials, network calls, real-money path, or settlement changes.",
        "",
        "## Executive finding",
        "",
        f"The stored database contains **{s['signals_total']} signals**: **{s['sports_signals']} sports-profile** "
        f"signals ({s['sports_stored_provenance_pass']} stored PROVENANCE passes) and **{s['market_slate_signals']} "
        f"market-slate signals** ({s['market_slate_stored_provenance_pass']} stored PROVENANCE passes). "
        f"The conservative Tier-B sports screen leaves **{s['sports_potentially_unlocked_by_tier_b']} newly unlocked candidates**; "
        f"{s['sports_remaining_blocked_or_unassessable']} sports signals remain blocked or unassessable.",
        "",
        "The older blanket statement that every real input is blocked is therefore not supported by this snapshot: "
        "the market-slate path already has stored provenance passes. Those passes are **not** evidence that the "
        "sports full-game path has official schedule, player, injury, and advanced-stat inputs. The frozen proposal "
        "keeps those paths separate and remains non-emitting.",
        "",
        "## Source inventory",
        "",
    ]
    inv_rows = []
    for table in ("games", "team_stats", "players", "injuries", "markets"):
        r = inv[table]
        inv_rows.append({
            "table": f"`{table}`", "rows": f"{r['rows']:,}",
            "verified": f"{r.get('verified', 0):,}", "fresh": f"{r.get('fresh', 0):,}",
            "Tier-A": f"{r.get('tier_tier_a_official', 0):,}",
            "Tier-B": f"{r.get('tier_tier_b_espn', 0):,}",
            "demo": f"{r.get('tier_demo_exchange', 0):,}",
            "synthetic": f"{r.get('synthetic', 0):,}",
        })
    lines += _table(inv_rows, ["table", "rows", "verified", "fresh", "Tier-A", "Tier-B", "demo", "synthetic"])
    lines += [
        "",
        "`verified` means an exact ingestion match plus a recognized non-synthetic source and hash evidence; "
        "it does **not** mean Tier-A official sports provenance (demo-event rows can be verified demo evidence). "
        "`fresh` applies the table-specific SLA at the snapshot timestamp. Batch-only hash linkage is shown in "
        "the JSON inventory and is not silently treated as row-level hashing.",
        "",
        "## Signal provenance audit",
        "",
    ]
    signal_rows = [
        {"path": "sports", "signals": s["sports_signals"],
         "stored PROVENANCE pass": s["sports_stored_provenance_pass"],
         "Tier-A game inputs OK": s["sports_tier_a_game_inputs_ok"],
         "Tier-B game inputs OK": s["sports_tier_b_game_inputs_ok"],
         "Tier-B full provenance OK": s["sports_tier_b_full_provenance_ok"],
         "potential unlock": s["sports_potentially_unlocked_by_tier_b"]},
        {"path": "market-slate", "signals": s["market_slate_signals"],
         "stored PROVENANCE pass": s["market_slate_stored_provenance_pass"],
         "Tier-A game inputs OK": "separate profile",
         "Tier-B game inputs OK": "not redefined",
         "Tier-B full provenance OK": "not applicable",
         "potential unlock": "0 (proposal excludes this path)"},
    ]
    lines += _table(signal_rows, list(signal_rows[0]))
    lines += [
        "",
        f"The time-aware market-slate ratings screen reproduced **{s['market_slate_ratings_screen_ok']}/{s['market_slate_signals']}** "
        f"signals from currently retained rows; **{s['market_slate_ratings_screen_not_reproducible']}** were not "
        "reconstructable because earlier ratings were overwritten or not retained. This is a durability limitation, "
        "not a claim that the stored passes were invalid. A current quote row that postdates a signal is never used "
        "as a lookahead substitute.",
        "",
        "### Leading blocking reasons (Tier-B sports screen)",
        "",
    ]
    reasons = [r for r in payload["blocking_reasons"] if r["path"] == "sports"]
    if reasons:
        lines += _table([
            {"reason": r["reason"], "signals": r["count"]} for r in reasons[:20]
        ], ["reason", "signals"])
    else:
        lines.append("No Tier-B sports blocking reasons were recorded.")
    lines += [
        "",
        "## Frozen proposal and decision rule",
        "",
        "The preregistration is a **research proposal only**. It permits evaluation of explicitly labelled, "
        "hash-linked ESPN Tier-B inputs in a future separate sports research profile, but requires a complete "
        "input set, 0.25-unit cap, demo-only execution controls, read-only authentication before any future "
        "execution, duplicate-order prevention, and verified settlement. It does not alter the existing Tier-A "
        "sports gate, the market-slate profile, any historical signal, or any order.",
        "",
        "**Recommendation:** " + payload["recommendation"],
        "",
        "## SUGGESTIONS & IMPROVEMENTS",
        "",
        "1. **Keep Tier-B non-emitting until complete inputs exist.** ESPN standings alone lacks the advanced "
        "statistics, player batches, and real injury evidence required by the full sports profile.",
        "2. **Strengthen batch linkage before any emitting version.** Players, games, and markets do not all carry "
        "row-level payload hashes; require an explicit schema migration or immutable batch manifest rather than "
        "assuming a timestamp proves every row.",
        "3. **Measure source disagreement before policy activation.** Compare ESPN and official finals on identical "
        "completed games, with at least 30 settled out-of-sample events per proposed strategy, and preserve null results.",
        "4. **Audit the market-slate profile independently.** Its stored provenance passes are real stored evidence, "
        "but they must not be cited as official sports provenance or used to justify loosening the sports hard gate.",
        "5. **Retain the no-trade default.** Any future activation requires a new emitting preregistration, owner "
        "approval, read-only Kalshi DEMO auth, and duplicate-order reconciliation.",
        "",
        "## FLAGGED FOR REVIEW",
        "",
    ]
    lines += [f"- {item}" for item in payload["limitations"]]
    lines += [
        "",
        "## Verification and checkpoint",
        "",
        f"- DB SHA-256 before: `{payload['database_sha256_before']}`",
        f"- DB SHA-256 after:  `{payload['database_sha256_after']}`",
        f"- Read-only hash unchanged: **{payload['database_sha256_before'] == payload['database_sha256_after']}**",
        "- Re-run: `python3 savehumanity/provenance_policy__sh_a46ec4f9.py`",
        "- Tests: `python3 -m pytest tests/test_provenance_policy__sh_a46ec4f9.py -q`",
        "",
        "---",
        "*Offline, demo-only research. No performance or profitability claim is made without verified outcomes.*",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DB_PATH))
    parser.add_argument("--json-out", default=str(OUT_JSON))
    parser.add_argument("--md-out", default=str(OUT_MD))
    args = parser.parse_args(argv)
    payload = analyze(args.db)
    json_path = Path(args.json_out)
    md_path = Path(args.md_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    print(json.dumps({
        "json": str(json_path), "markdown": str(md_path),
        "signals": payload["signal_summary"]["signals_total"],
        "sports_tier_b_unlocked": payload["signal_summary"]["sports_potentially_unlocked_by_tier_b"],
        "db_read_only_unchanged": payload["database_sha256_before"] == payload["database_sha256_after"],
    }, indent=2))


if __name__ == "__main__":
    main()
