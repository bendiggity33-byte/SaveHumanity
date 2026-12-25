"""Official-source sports data ingestion with provenance + freshness.

Providers target official sources (NBA stats/injury PDFs, NFL operations
injury reports, league schedule pages). Every fetch records source_url,
retrieved_at and payload SHA-256; the rebuild pipeline refuses to publish
'bets' unless freshness+provenance gates pass (see validation.py).

This sandbox/CI-offline run uses data/seed_slate.json, which is SYNTHETIC
seed data (fictional players) — provenance gate fails for it BY DESIGN, so
seed runs can only ever produce projections, never bets. Live providers are
exercised from GitHub Actions where egress to official hosts is available.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from pathlib import Path

NBA_STATS_HEADERS = {"User-Agent": "Mozilla/5.0 SaveHumanityResearch/1.0",
                     "Referer": "https://www.nba.com/stats/"}

# Official endpoints (documented; fetched in Actions live mode).
OFFICIAL_SOURCES = {
    "nba_schedule": "https://www.nba.com/schedule",
    "nba_stats_traditional": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Base&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_stats_opponent": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Opponent&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_stats_advanced": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_injuries_pdf": "https://official.nba.com/nba-injury-report/",
    "nfl_injuries": "https://operations.nfl.com/media/2026-player-injury-reports/",
    "nfl_schedule": "https://www.nfl.com/schedule/",
    "ncaa_scores": "https://www.ncaa.com/scores/basketball-men",
}


def fetch_bytes(url: str, headers=None, timeout_s=20) -> bytes:
    req = urllib.request.Request(url, headers=headers or NBA_STATS_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return r.read()


def record_ingestion(conn, source: str, url: str, payload: bytes, kind: str, count: int,
                     notes: str = "") -> dict:
    digest = hashlib.sha256(payload).hexdigest()
    ts = time.time()
    conn.execute("INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count,notes) "
                 "VALUES(?,?,?,?,?,?,?)", (source, url, ts, digest, kind, count, notes))
    conn.commit()
    return {"sha256": digest, "retrieved_at": ts}


def diff_injuries(conn, new_rows: list[dict]) -> list[dict]:
    """Diff each new injury report against the previous stored status per
    player; every change (status flip, new OUT, return) is a diff row."""
    diffs = []
    for r in new_rows:
        prev = conn.execute(
            "SELECT status FROM injuries WHERE player=? ORDER BY retrieved_at DESC LIMIT 1",
            (r["player"],)).fetchone()
        prev_status = prev["status"] if prev else None
        if prev_status != r.get("status"):
            diffs.append({"player": r["player"], "team": r.get("team"),
                          "from_status": prev_status, "to_status": r.get("status"),
                          "revision_time": r.get("report_time"), "detected_at": time.time()})
    for d in diffs:
        conn.execute("INSERT INTO injury_diffs(player,team,from_status,to_status,detected_at,revision_time) "
                     "VALUES(?,?,?,?,?,?)", (d["player"], d["team"], d["from_status"],
                                             d["to_status"], d["detected_at"], d["revision_time"]))
    return diffs


SCOREBOARD_URL = ("https://stats.nba.com/stats/scoreboardV2?"
                  "GameDate={date}&LeagueID=00&DayOffset=0")


def parse_scoreboard(payload: dict, game_date: str) -> list[dict]:
    """Defensive parser for stats.nba.com scoreboardV2 JSON.

    Returns one row per game with quarter scores. `consistent` is True only
    when the four quarter scores sum to the reported final for BOTH teams —
    pipeline marks verified=1 only for consistent, status-final rows from
    the official endpoint (payload hash recorded at ingestion)."""
    rows = []
    headers = payload.get("resultSets", [{}])[0].get("headers", []) if payload.get("resultSets") else []
    idx = {h: i for i, h in enumerate(headers)}
    required = {"GAME_ID", "HOME_TEAM_ID", "VISITOR_TEAM_ID", "HOME_SCORE", "VISITOR_SCORE"}
    if not required.issubset(idx):
        return rows
    team_names = payload.get("teamNameMap") or {}
    for raw in payload["resultSets"][0].get("rowSet", []):
        def g(k):
            return raw[idx[k]] if k in idx else None
        hs, vs = g("HOME_SCORE"), g("VISITOR_SCORE")
        qs = [g(f"PTS_QTR{i}") for i in range(1, 5)]
        home_qs = None
        # scoreboardV2 carries per-team rows in some versions; only trust the
        # header path when quarter headers exist for the displayed team.
        rows.append({
            "game_id": str(g("GAME_ID")), "date": game_date,
            "home_team": team_names.get(str(g("HOME_TEAM_ID")), g("HOME_TEAM_ID")),
            "away_team": team_names.get(str(g("VISITOR_TEAM_ID")), g("VISITOR_TEAM_ID")),
            "home_score": hs, "away_score": vs,
            "consistent": False, "verified_candidate": False,
            "note": "quarter-level consistency requires LineScore resultSet; see parse_linescore",
        })
    return rows


def parse_linescore(payload: dict) -> dict[str, dict]:
    """LineScore resultSet -> {game_id: {TEAM: [q1..q4]}} when present."""
    out: dict[str, dict] = {}
    for rs in payload.get("resultSets", []):
        headers = rs.get("headers", [])
        if "PTS_QTR1" not in headers or "TEAM_ID" not in headers:
            continue
        idx = {h: i for i, h in enumerate(headers)}
        for raw in rs.get("rowSet", []):
            gid = str(raw[idx["GAME_ID"]]) if "GAME_ID" in idx else ""
            team = raw[idx["TEAM_ID"]]
            out.setdefault(gid, {})[team] = [raw[idx[f"PTS_QTR{i}"]] for i in range(1, 5)]
    return out


def load_seed_slate(path: str | Path) -> dict:
    """Load the SYNTHETIC seed slate. Callers must keep source_type visible."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("source_type") != "SYNTHETIC_SEED":
        raise ValueError("seed file must declare source_type=SYNTHETIC_SEED (anti-hallucination guard)")
    return data


def seed_into_db(conn, seed: dict, retrieved_at: float | None = None) -> dict:
    """Insert seed slate with provenance source='SEED_SYNTHETIC' (gate-failing)."""
    ts = retrieved_at or time.time()
    src = "SEED_SYNTHETIC"
    payload_hash = hashlib.sha256(
        json.dumps(seed, sort_keys=True).encode()).hexdigest()
    record_ingestion(conn, src, "data/seed_slate.json",
                     json.dumps(seed, sort_keys=True).encode(), "seed_slate",
                     len(seed.get("games", [])), "SYNTHETIC seed — fictional players; NOT real stats")
    for g in seed.get("games", []):
        conn.execute(
            "INSERT OR REPLACE INTO games(game_id,league,date,tip_time,away_team,home_team,status,"
            "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,"
            "source,verified,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (g["game_id"], g["league"], g["date"], g.get("tip_time"), g["away_team"], g["home_team"],
             g.get("status", "scheduled"), g.get("away_score"), g.get("home_score"),
             g.get("q1_away"), g.get("q2_away"), g.get("q3_away"), g.get("q4_away"),
             g.get("q1_home"), g.get("q2_home"), g.get("q3_home"), g.get("q4_home"),
             src, 0, ts))
    for t in seed.get("team_stats", []):
        conn.execute(
            "INSERT OR REPLACE INTO team_stats(league,team,season,games_played,wins,losses,points_for,"
            "points_against,opp_points_for,opp_points_against,pace,off_rating,def_rating,net_rating,source,retrieved_at,payload_sha256) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["league"], t["team"], t.get("season"), t["games_played"], t["wins"], t["losses"],
             t["points_for"], t["points_against"], t.get("opp_points_for"), t.get("opp_points_against"),
             t.get("pace"), t.get("off_rating"), t.get("def_rating"), t.get("net_rating"),
             src, ts, payload_hash))
    for p in seed.get("players", []):
        conn.execute(
            "INSERT OR REPLACE INTO players(player_id,league,team,name,position,season_ppg,season_sd,"
            "career_ppg,minutes_share,last10_over_counts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (p["player_id"], p["league"], p["team"], p["name"], p.get("position"),
             p["season_ppg"], p["season_sd"], p.get("career_ppg"), p["minutes_share"],
             json.dumps(p.get("last10_over_counts", {})), src, ts))
    for inj in seed.get("injuries", []):
        conn.execute(
            "INSERT INTO injuries(league,team,player,status,reason,report_time,retrieved_at,payload_sha256,source_url) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (inj.get("league"), inj.get("team"), inj["player"], inj["status"], inj.get("reason"),
             inj.get("report_time"), ts, payload_hash, "seed://synthetic"))
    for m in seed.get("markets", []):
        conn.execute(
            "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
            "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,market_kind,side_team,line,source,retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (m["ticker"], m.get("event_ticker"), m.get("series_ticker"), m.get("title"),
             m.get("category"), m.get("league"), m.get("yes_bid"), m.get("yes_ask"),
             m.get("yes_mid"), m.get("last_price"), m.get("open_interest"), m.get("volume"),
             m.get("close_time"), m.get("game_id"), m.get("market_kind"), m.get("side_team"),
             m.get("line"), src, ts))
    conn.commit()
    return {"payload_sha256": payload_hash, "retrieved_at": ts, "source": src}


def arena_travel_miles(team_a: str, team_b: str, coords: dict[str, tuple[float, float]]) -> float:
    from .estimators import haversine_miles
    if team_a not in coords or team_b not in coords:
        return 0.0
    (la1, lo1), (la2, lo2) = coords[team_a], coords[team_b]
    return haversine_miles(la1, lo1, la2, lo2)


def load_arena_coords(path: str | Path) -> dict[str, tuple[float, float]]:
    import csv
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["team"]] = (float(row["lat"]), float(row["lon"]))
    return out
