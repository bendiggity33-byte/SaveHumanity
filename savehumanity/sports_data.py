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
import re
import time
import urllib.request
from pathlib import Path

# stats.nba.com rejects/throttles thin clients: public NBA collectors
# consistently require browser-grade headers incl. `x-nba-stats-token`.
# Live evidence (2026-12-25, Actions): with the previous 2-header set every
# fetch timed out ("The read operation timed out") -> provenance false ->
# zero bets despite 9,981 Kalshi markets ingested. Session sh0672a977.
NBA_STATS_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/124.0.0.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://www.nba.com",
    "Referer": "https://www.nba.com/stats/",
    "x-nba-stats-token": "true",
    "Connection": "keep-alive",
}

# Official endpoints (documented; fetched in Actions live mode).
OFFICIAL_SOURCES = {
    "nba_schedule": "https://www.nba.com/schedule",
    "nba_stats_traditional": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Base&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_stats_opponent": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Opponent&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_stats_advanced": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&PerMode=Totals&Season=2026-27&LeagueID=00",
    "nba_player_stats": "https://stats.nba.com/stats/leaguedashplayerstats?MeasureType=Base&PerMode=PerGame&Season=2026-27&LeagueID=00",
    "nba_injuries_pdf": "https://official.nba.com/nba-injury-report/",
    "nfl_injuries": "https://operations.nfl.com/media/2026-player-injury-reports/",
    "nfl_schedule": "https://www.nfl.com/schedule/",
    "ncaa_scores": "https://www.ncaa.com/scores/basketball-men",
}


def fetch_bytes(url: str, headers=None, timeout_s=30, retries: int = 3,
                backoff_s: float = 1.0) -> bytes:
    """Fetch bytes with retries on timeout/network/429/5xx.

    stats.nba.com intermittently times out from datacenter egress; a single
    attempt (previous behavior) made provenance a coin flip. Retries are
    GET-only by construction (this helper is only used for reads)."""
    import urllib.error as _ue
    last_exc: Exception | None = None
    for attempt in range(max(1, retries)):
        req = urllib.request.Request(url, headers=headers or NBA_STATS_HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as r:
                return r.read()
        except _ue.HTTPError as e:
            last_exc = e
            if e.code not in (429, 500, 502, 503, 504) or attempt + 1 >= retries:
                raise
        except Exception as e:  # timeout, URLError, TLS reset, ...
            last_exc = e
            if attempt + 1 >= retries:
                raise
        time.sleep(backoff_s * (2 ** attempt))
    raise last_exc  # unreachable


def record_ingestion(conn, source: str, url: str, payload: bytes, kind: str, count: int,
                     notes: str = "", retrieved_at: float | None = None) -> dict:
    digest = hashlib.sha256(payload).hexdigest()
    # Callers ingesting a batch can pin the batch timestamp so every market
    # row can later be tied to the exact hashed payload that produced it.
    ts = time.time() if retrieved_at is None else float(retrieved_at)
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
        def g(k, _raw=raw):
            return _raw[idx[k]] if k in idx else None
        hs, vs = g("HOME_SCORE"), g("VISITOR_SCORE")
        qs = [g(f"PTS_QTR{i}") for i in range(1, 5)]
        home_qs = None
        # scoreboardV2 carries per-team rows in some versions; only trust the
        # header path when quarter headers exist for the displayed team.
        rows.append({
            "game_id": str(g("GAME_ID")), "date": game_date,
            "home_team_id": str(g("HOME_TEAM_ID")), "away_team_id": str(g("VISITOR_TEAM_ID")),
            "home_team": team_names.get(str(g("HOME_TEAM_ID")), g("HOME_TEAM_ID")),
            "away_team": team_names.get(str(g("VISITOR_TEAM_ID")), g("VISITOR_TEAM_ID")),
            "home_score": hs, "away_score": vs,
            # scoreboardV2 GAME_STATUS_ID: 1=scheduled, 2=in progress, 3=final
            "status_id": g("GAME_STATUS_ID"),
            "status": "final" if g("GAME_STATUS_ID") == 3 else "scheduled",
            "q1_home": None, "q2_home": None, "q3_home": None, "q4_home": None,
            "q1_away": None, "q2_away": None, "q3_away": None, "q4_away": None,
            "consistent": False, "verified_candidate": False,
            "note": "quarter-level consistency requires LineScore resultSet; see merge_linescore",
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
                     len(seed.get("games", [])), "SYNTHETIC seed — fictional players; NOT real stats",
                     retrieved_at=ts)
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


# ---------------------------------------------------------------------------
# Official NBA parsers (live ingest). Pure functions over stats.nba.com
# resultSets payloads so they are unit-testable offline; fetch_official_nba
# wires them to the network. Every payload is hashed into ingestions.
# ---------------------------------------------------------------------------

def _resultset_rows(payload: dict) -> list[dict]:
    """First resultSet of a stats.nba.com JSON payload -> list of dicts."""
    sets = payload.get("resultSets") or []
    if not sets:
        return []
    headers = sets[0].get("headers", [])
    return [dict(zip(headers, raw)) for raw in sets[0].get("rowSet", [])]


def parse_team_stats_payloads(trad_payload: dict, opp_payload: dict,
                              adv_payload: dict, season: str) -> tuple[list[dict], dict[str, str]]:
    """Merge the three official pages (traditional / opponent / advanced
    leaguedashteamstats) by TEAM_ID into team_stats rows.

    Returns (rows, {team_id: team_name}). PerMode=Totals is used for team
    pages, so PTS is a season total; the pipeline derives per-game scoring
    as points_for / games_played.
    """
    trad = {str(r.get("TEAM_ID")): r for r in _resultset_rows(trad_payload)}
    opp = {str(r.get("TEAM_ID")): r for r in _resultset_rows(opp_payload)}
    adv = {str(r.get("TEAM_ID")): r for r in _resultset_rows(adv_payload)}
    id_name: dict[str, str] = {}
    rows = []
    for tid, t in trad.items():
        name = t.get("TEAM_NAME") or (adv.get(tid) or {}).get("TEAM_NAME") or tid
        id_name[tid] = name
        o = opp.get(tid) or {}
        a = adv.get(tid) or {}
        rows.append({
            "league": "NBA", "team": name, "season": season,
            # TEAM_ABBREVIATION is present on some payload variants; when it
            # is absent this stays None and the ticker linker logs that it
            # cannot map Kalshi club codes (never guesses them).
            "abbreviation": (str(t.get("TEAM_ABBREVIATION")).upper() or None) if t.get("TEAM_ABBREVIATION") else None,
            "games_played": t.get("GP"), "wins": t.get("W"), "losses": t.get("L"),
            "team_id": tid,
            "points_for": t.get("PTS"),
            # opponent page: OPP_PTS = points opponents scored against this team
            "points_against": o.get("OPP_PTS", o.get("PTS")),
            "opp_points_for": o.get("PTS"),
            "opp_points_against": o.get("OPP_PTS"),
            "pace": a.get("PACE"), "off_rating": a.get("OFF_RATING"),
            "def_rating": a.get("DEF_RATING"), "net_rating": a.get("NET_RATING"),
        })
    return rows, id_name


def upsert_team_stats(conn, rows: list[dict], source: str, payload_sha256: str,
                      retrieved_at: float) -> int:
    n = 0
    for t in rows:
        if t.get("games_played") in (None, 0) or t.get("points_for") is None:
            continue  # GP=0 rows would break per-game derivations downstream
        conn.execute(
            "INSERT OR REPLACE INTO team_stats(league,team,season,games_played,wins,losses,points_for,"
            "points_against,opp_points_for,opp_points_against,pace,off_rating,def_rating,net_rating,source,retrieved_at,payload_sha256) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["league"], t["team"], t["season"], t["games_played"], t["wins"], t["losses"],
             float(t["points_for"]),
             float(t["points_against"]) if t.get("points_against") is not None else None,
             float(t["opp_points_for"]) if t.get("opp_points_for") is not None else None,
             float(t["opp_points_against"]) if t.get("opp_points_against") is not None else None,
             t.get("pace"), t.get("off_rating"), t.get("def_rating"), t.get("net_rating"),
             source, retrieved_at, payload_sha256))
        n += 1
    conn.commit()
    return n


def parse_player_stats_payload(payload: dict, id_name: dict[str, str],
                               minutes_per_game_total: float = 240.0) -> list[dict]:
    """leaguedashplayerstats (PerMode=PerGame) -> players rows.

    season_sd is NOT available from season aggregates; it stays None and the
    simulator falls back to sqrt(mean) — flagged in limitations. Team is
    resolved TEAM_ID -> full TEAM_NAME via the team-stats id map, falling
    back to TEAM_ABBREVIATION. minutes_share = MIN per game / 240 (5x48).
    """
    rows = []
    for r in _resultset_rows(payload):
        pid = r.get("PLAYER_ID")
        if pid is None or r.get("GP") in (None, 0):
            continue
        tid = str(r.get("TEAM_ID")) if r.get("TEAM_ID") is not None else None
        team = id_name.get(tid) if tid else None
        if not team:
            team = r.get("TEAM_ABBREVIATION") or "UNKNOWN"
        minutes = r.get("MIN")
        rows.append({
            "player_id": f"NBA-{pid}", "league": "NBA", "team": team,
            # Raw official TEAM_ABBREVIATION, kept separately so the
            # abbrev->team map can be built from player payloads even when
            # `team` above already resolved to the full name.
            "abbreviation": (str(r.get("TEAM_ABBREVIATION")).upper() or None) if r.get("TEAM_ABBREVIATION") else None,
            "name": r.get("PLAYER_NAME"), "position": None,
            "season_ppg": r.get("PTS"), "season_sd": None,
            "career_ppg": None,
            "minutes_share": (float(minutes) / minutes_per_game_total) if minutes is not None else None,
            "last10_over_counts": {},
        })
    return rows


def upsert_players(conn, rows: list[dict], source: str, retrieved_at: float) -> int:
    n = 0
    for p in rows:
        conn.execute(
            "INSERT OR REPLACE INTO players(player_id,league,team,name,position,season_ppg,season_sd,"
            "career_ppg,minutes_share,last10_over_counts,source,retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (p["player_id"], p["league"], p["team"], p["name"], p.get("position"),
             float(p["season_ppg"]) if p.get("season_ppg") is not None else None,
             p.get("season_sd"), p.get("career_ppg"),
             float(p["minutes_share"]) if p.get("minutes_share") is not None else None,
             json.dumps(p.get("last10_over_counts") or {}), source, retrieved_at))
        n += 1
    conn.commit()
    return n


def merge_linescore(games: list[dict], payload: dict,
                    id_name: dict[str, str]) -> list[dict]:
    """Attach quarter scores + consistency flags from a scoreboardV2
    payload's LineScore resultSet. A game is a verified_candidate only when
    status is final AND all four quarters are present AND they sum exactly
    to the reported final for BOTH teams (see settlement policy). Team ids
    resolve to names via id_name (built from the team-stats pages), because
    scoreboardV2 rows carry TEAM_IDs, not names.
    """
    lines = parse_linescore(payload)
    for g in games:
        by_team = lines.get(g["game_id"]) or {}
        for side, tid_key, prefix in (("home", "home_team_id", "home"), ("away", "away_team_id", "away")):
            tid = g.get(tid_key)
            qs = by_team.get(tid) or by_team.get(int(tid) if str(tid).isdigit() else tid)
            if qs and len(qs) == 4 and all(v is not None for v in qs):
                for i, v in enumerate(qs, 1):
                    g[f"q{i}_{prefix}"] = int(v)
            if tid and str(tid) in id_name:
                g[f"{side}_team"] = id_name[str(tid)]
        hs, vs = g.get("home_score"), g.get("away_score")
        qh = [g.get(f"q{i}_home") for i in range(1, 5)]
        qa = [g.get(f"q{i}_away") for i in range(1, 5)]
        g["consistent"] = bool(
            hs is not None and vs is not None
            and all(v is not None for v in qh + qa)
            and sum(qh) == hs and sum(qa) == vs)
        g["verified_candidate"] = bool(g["consistent"] and g.get("status") == "final")
    return games


def upsert_games(conn, games: list[dict], source: str,
                 retrieved_at: float) -> int:
    """One row per game (official results feed). verified=1 ONLY for
    verified_candidate rows (final + quarter-consistent)."""
    n = 0
    for g in games:
        if not g.get("home_team") or not g.get("away_team"):
            continue
        conn.execute(
            "INSERT OR REPLACE INTO games(game_id,league,date,tip_time,away_team,home_team,status,"
            "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,"
            "source,verified,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"NBA-{g['game_id']}", "NBA", g["date"], g.get("tip_time"),
             g["away_team"], g["home_team"], g.get("status", "scheduled"),
             g.get("away_score"), g.get("home_score"),
             g.get("q1_away"), g.get("q2_away"), g.get("q3_away"), g.get("q4_away"),
             g.get("q1_home"), g.get("q2_home"), g.get("q3_home"), g.get("q4_home"),
             source, 1 if g.get("verified_candidate") else 0, retrieved_at))
        n += 1
    conn.commit()
    return n


_EVENT_MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}
_EVENT_RE = re.compile(r"^[A-Z0-9]+-(\d{2})([A-Z]{3})(\d{2})([A-Z]{4,8})$")


def parse_event_ticker(event_ticker: str | None) -> dict | None:
    """`KXNBAGAME-26DEC29MILOKC` -> {"date": "2026-12-29", "codes_raw": "MILOKC"}.

    Kalshi event tickers encode YYMMMDD + the two club codes concatenated
    with no separator; the market ticker appends the YES-side code
    (`...-MILOKC-OKC`). Returns None for anything else. Pure function over
    the real demo tickers stored in `markets` (verified 2026-12-25).
    """
    m = _EVENT_RE.match(event_ticker or "")
    if not m or m.group(2) not in _EVENT_MONTHS:
        return None
    yy, mon, dd, codes_raw = m.groups()
    return {"date": f"{2000 + int(yy)}-{_EVENT_MONTHS[mon]:02d}-{int(dd):02d}",
            "codes_raw": codes_raw}


def split_codes(codes_raw: str, known: set[str]) -> list[str] | None:
    """Split `MILOKC`/`SFKC` into two club codes against the KNOWN sourced
    abbreviation set. Returns the split only when exactly one split has both
    parts known — ambiguous concatenations (e.g. LA+LAL vs LAL+A?) are
    refused rather than guessed. Canonical-path counterpart of the
    src/h7ca9eb795a8 heuristic, tightened to refuse ambiguity."""
    raw = (codes_raw or "").upper()
    known = {k.upper() for k in known if k}
    hits = [[raw[:cut], raw[cut:]] for cut in range(2, len(raw) - 1)
            if raw[:cut] in known and raw[cut:] in known]
    return hits[0] if len(hits) == 1 else None


def abbrev_map_from_rows(*row_groups) -> dict[str, str]:
    """{ABBR: team_name} from parsed official rows carrying both fields.
    An abbreviation mapping to two different names is dropped (ambiguous),
    never resolved by guess. Rows whose `team` is itself just the
    abbreviation fallback (unresolved) contribute nothing."""
    out: dict[str, str] = {}
    ambiguous: set[str] = set()
    for rows in row_groups:
        for r in rows or []:
            abbr, name = (r.get("abbreviation") or "").upper(), r.get("team")
            if not abbr or not name or name.upper() == abbr:
                continue
            if abbr in out and out[abbr] != name:
                ambiguous.add(abbr)
            out[abbr] = name
    for abbr in ambiguous:
        out.pop(abbr, None)
    return out


def upsert_team_abbreviations(conn, mapping: dict[str, str], league: str,
                              source: str, retrieved_at: float) -> int:
    """Persist a sourced abbrev->team map (from official payload fields,
    never hand-guessed) so the ticker linker can run in later cycles."""
    conn.execute("CREATE TABLE IF NOT EXISTS team_abbreviations (league TEXT NOT NULL, "
                 "abbrev TEXT NOT NULL, team_name TEXT NOT NULL, source TEXT, "
                 "retrieved_at REAL, PRIMARY KEY(league, abbrev))")
    for abbr, name in mapping.items():
        conn.execute("INSERT OR REPLACE INTO team_abbreviations(league,abbrev,team_name,source,retrieved_at) "
                     "VALUES(?,?,?,?,?)", (league, abbr.upper(), name, source, retrieved_at))
    conn.commit()
    return len(mapping)


def _event_segment(market_row) -> str | None:
    """Event segment for ticker parsing: stored event_ticker if it parses,
    else the date-bearing segment of the market ticker itself."""
    for cand in (market_row["event_ticker"] if "event_ticker" in market_row.keys() else None,
                 market_row["ticker"]):
        if not cand:
            continue
        if parse_event_ticker(cand):
            return cand
        for seg in str(cand).split("-"):
            if parse_event_ticker(f"X-{seg}"):
                return f"X-{seg}"
    return None


def link_markets_to_games(conn, abbrev_map: dict[str, str] | None = None) -> int:
    """Link live Kalshi markets to scheduled official games. Returns # linked.

    Why v2 (2026-12-25, session sh3b07645c): v1 required BOTH full team names
    in the market title, but real Kalshi titles name one side only
    ("Oklahoma City wins", "Milwaukee wins") while the ticker/event encodes
    BOTH clubs: KXNBAGAME-26DEC29MILOKC-OKC. Result: 0 of 5,961 live demo
    markets linked. V2 therefore tries, in order:
      1. Ticker path — parse date+codes from event_ticker, split codes
         against the sourced abbrev map (official TEAM_ABBREVIATION fields,
         persisted in team_abbreviations; or caller-supplied abbrev_map),
         map codes to official team names, require a UNIQUE scheduled game
         on that date with exactly that team pair. Order-insensitive.
      2. Title fallback (v1 semantics, unchanged) — both full team names
         appear in the title.
    Full-game moneyline markets (series ending GAME) also get side_team set
    from the ticker suffix code and market_kind='moneyline', so the pipeline
    can tell a home-YES market from an away-YES market. Other series sharing
    the event (props etc.) get game_id only; their side_team (player_id
    convention) is never overwritten. Unlinked markets still feed the
    price-time tracker; they just cannot produce simulated signals."""
    linked = 0
    markets = conn.execute("SELECT ticker, event_ticker, series_ticker, title, league "
                           "FROM markets WHERE game_id IS NULL").fetchall()
    games = conn.execute("SELECT game_id, date, home_team, away_team, league FROM games "
                         "WHERE status='scheduled'").fetchall()
    # --- sourced abbreviation maps -------------------------------------
    by_league: dict[str, dict[str, str]] = {}
    try:
        for r in conn.execute("SELECT league, abbrev, team_name FROM team_abbreviations"):
            by_league.setdefault(r["league"], {})[r["abbrev"].upper()] = r["team_name"]
    except Exception:  # table may not exist on pre-v2 DBs; connect() creates it
        pass
    if abbrev_map:  # caller-supplied flat map applies to every league
        for lg in {g["league"] for g in games}:
            by_league.setdefault(lg, {}).update({k.upper(): v for k, v in abbrev_map.items()})
    flat: dict[str, str] = {}
    for mp in by_league.values():
        for abbr, name in mp.items():
            if abbr in flat and flat[abbr] != name:
                flat[abbr] = None  # ambiguous across leagues: refuse flat use
            else:
                flat.setdefault(abbr, name)
    flat = {k: v for k, v in flat.items() if v}

    def resolve(abbr: str, league: str | None) -> str | None:
        if league and abbr in by_league.get(league, {}):
            return by_league[league][abbr]
        return flat.get(abbr)

    by_date_pair: dict = {}
    for g in games:
        by_date_pair.setdefault((g["date"], frozenset([g["home_team"], g["away_team"]])), []).append(g)

    for m in markets:
        game, side_team = None, None
        seg = _event_segment(m)
        parsed = parse_event_ticker(seg) if seg else None
        if parsed:
            league_map = by_league.get(m["league"] or "", {})
            known = set(league_map) | set(flat)
            codes = split_codes(parsed["codes_raw"], known)
            if codes:
                names = [resolve(c, m["league"]) for c in codes]
                if all(names):
                    cands = by_date_pair.get((parsed["date"], frozenset(names)), [])
                    if len(cands) == 1:
                        game = cands[0]
                        suffix = (m["ticker"] or "").rsplit("-", 1)[-1].upper()
                        series = (m["series_ticker"] or "")
                        if suffix in codes and series.upper().endswith("GAME"):
                            side_team = resolve(suffix, m["league"])
        if game is None:  # v1 title fallback, semantics unchanged
            title = (m["title"] or "").lower()
            for g in games:
                if g["home_team"].lower() in title and g["away_team"].lower() in title:
                    game = g
                    break
        if game is None:
            continue
        if side_team:
            conn.execute("UPDATE markets SET game_id=?, league=COALESCE(league,?), "
                         "side_team=?, market_kind=COALESCE(market_kind,'moneyline') WHERE ticker=?",
                         (game["game_id"], game["league"], side_team, m["ticker"]))
        else:
            conn.execute("UPDATE markets SET game_id=?, league=COALESCE(league,?) WHERE ticker=?",
                         (game["game_id"], game["league"], m["ticker"]))
        linked += 1
    conn.commit()
    return linked


def is_pdf_bytes(blob: bytes) -> bool:
    """True only for real PDF payloads (%PDF- magic). DEFECT #134: the
    official landing URL returns a Next.js HTML page, and the previous
    code archived 40 HTML files as '*.pdf' (0/40 had %PDF magic)."""
    return bytes(blob[:5]) == b"%PDF-"


def extract_injury_report_urls(html: bytes) -> tuple[list[str], str | None]:
    """Extract real injury-PDF URLs + revision time from the NBA landing
    page's __NEXT_DATA__ JSON:
    props.pageProps.injuryReports.{lastUpdated, reports[].url}.
    Falls back to a regex scan for ak-static.cms.nba.com PDF URLs.
    Returns (urls, lastUpdated_or_None). Never raises."""
    import re as _re
    text = html.decode("utf-8", errors="replace")
    urls: list[str] = []
    revision = None
    m = _re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', text, _re.S)
    if m:
        try:
            data = json.loads(m.group(1))
            ir = (((data.get("props") or {}).get("pageProps") or {})
                  .get("injuryReports") or {})
            revision = ir.get("lastUpdated") or ir.get("updatedAt")
            for rep in ir.get("reports") or []:
                u = rep.get("url") if isinstance(rep, dict) else None
                if u and u not in urls:
                    urls.append(u)
        except Exception:  # noqa: BLE001 - fall through to regex scan
            pass
    if not urls:
        for u in _re.findall(r"https://ak-static\.cms\.nba\.com/[^\s\"'<>]+\.pdf", text):
            if u not in urls:
                urls.append(u)
    return urls, revision


def _injury_pdf_sort_key(url: str):
    """Chronological key for Injury-Report_YYYY-MM-DD_HH_MM{AM,PM}.pdf."""
    import re as _re
    m = _re.search(r"Injury-Report_(\d{4}-\d{2}-\d{2})_(\d{2})_(\d{2})(AM|PM)", url)
    if not m:
        return (url,)
    date_s, hh, mm, ap = m.groups()
    hour = int(hh) % 12 + (12 if ap == "PM" else 0)
    return (date_s, hour, int(mm))


def fetch_latest_injury_pdf(landing_url: str, fetcher=None) -> dict:
    """Resolve the REAL injury PDF behind the official landing page.

    Fetches the landing URL; if it already is a PDF (magic-checked),
    returns it directly. Otherwise extracts ak-static.cms.nba.com PDF
    URLs from __NEXT_DATA__, picks the chronologically latest, fetches
    it and magic-verifies. Returns {blob, source_url, revision_time,
    content_kind ('pdf'|'html_landing'), landing_url}. Raises only on
    transport errors or a non-PDF payload at the resolved PDF URL."""
    fetch = fetcher or fetch_bytes
    blob = fetch(landing_url)
    if is_pdf_bytes(blob):
        return {"blob": blob, "source_url": landing_url, "revision_time": None,
                "content_kind": "pdf", "landing_url": landing_url}
    urls, revision = extract_injury_report_urls(blob)
    if not urls:
        return {"blob": blob, "source_url": landing_url, "revision_time": revision,
                "content_kind": "html_landing", "landing_url": landing_url}
    latest = max(urls, key=_injury_pdf_sort_key)
    pdf = fetch(latest)
    if not is_pdf_bytes(pdf):
        raise ValueError(f"resolved injury URL did not return %PDF bytes: {latest}")
    return {"blob": pdf, "source_url": latest, "revision_time": revision,
            "content_kind": "pdf", "landing_url": landing_url}


def store_injury_report(blob: bytes, source_url: str, conn, *, league: str = "NBA",
                        report_time: str | None = None,
                        base_dir: str | Path | None = None) -> dict:
    """Persist one injury-report payload content-addressed by SHA-256,
    with retrieval timestamp + source URL recorded in ingestions.

    DEFECT #134 fix: only real %PDF payloads are written as '*.pdf'
    (kind='injury_report_pdf'). HTML landing pages are stored honestly
    as '*.html' under kind='injury_report_landing_html' — never again
    mislabeled as PDFs. Returns {sha256, path, retrieved_at,
    content_kind, revision_time}."""
    import hashlib as _hl
    digest = _hl.sha256(blob).hexdigest()
    root = Path(__file__).resolve().parents[1]
    dest_dir = Path(base_dir) if base_dir else (root / "data" / "injury_reports")
    dest_dir.mkdir(parents=True, exist_ok=True)
    is_pdf = is_pdf_bytes(blob)
    dest = dest_dir / f"{digest}.pdf" if is_pdf else dest_dir / f"{digest}.html"
    if not dest.exists():
        dest.write_bytes(blob)
    ts = time.time()
    kind = "injury_report_pdf" if is_pdf else "injury_report_landing_html"
    record_ingestion(conn, "official.nba.com", source_url, blob, kind, 1,
                     f"league={league} report_time={report_time} stored={dest.as_posix()}",
                     retrieved_at=ts)
    return {"sha256": digest, "path": dest.as_posix(), "retrieved_at": ts,
            "content_kind": "pdf" if is_pdf else "html_landing",
            "revision_time": report_time}


def _espn_fallback_team_rows(conn, season: str, ts: float, out: dict) -> int:
    """Tier-B ESPN standings fallback when stats.nba.com is unreachable.

    Stores REAL measured per-game points for/against (never invented
    numbers) with source labeled ESPN + payload hash recorded. Returns the
    number of team rows stored. `out['ok']` is deliberately NOT set: the
    PROVENANCE hard gate requires the official league source, so fallback
    rows feed projections only. Import is local (collectors has no
    sports_data dependency today; keep it that way)."""
    try:
        from .collectors import _stat_value, espn_standings, parse_espn_team_lines
        year = int(str(season)[:4])  # "2026-27" -> ESPN season 2026
        data, prov = espn_standings("NBA", year)
        if not data:
            out["errors"].append(f"espn fallback: {prov.get('error') or 'no payload'}")
            return 0
        lines = parse_espn_team_lines(data, "NBA")
        if not lines:
            out["errors"].append("espn fallback: no team lines parsed (pf/pa missing)")
            return 0
        wins_by_name = {}
        for child in (data or {}).get("children") or []:
            for e in ((child.get("standings") or {}).get("entries") or []):
                nm = ((e.get("team") or {}).get("displayName")
                      or (e.get("team") or {}).get("shortDisplayName"))
                if nm:
                    st = e.get("stats") or []
                    wins_by_name[nm] = (_stat_value(st, "wins"), _stat_value(st, "losses"))
        # The hash stamped on the team rows and the hash in `ingestions` MUST be
        # the digest of the identical bytes. They were not: the row digest used
        # json.dumps(sort_keys=True) while the ingestion hashed
        # json.dumps(default) — two different payloads, two different digests.
        # Any hash-based provenance check against these rows therefore failed
        # forever, no matter how fresh the feed was (found 2026-12-25 while
        # wiring the market slate: 0/48 PROVENANCE passes on real ESPN rows).
        canonical = json.dumps(data, sort_keys=True, default=str).encode()
        rec = record_ingestion(conn, "site.api.espn.com",
                               prov.get("source_url", ""), canonical,
                               "espn_standings_fallback", len(lines),
                               "Tier-B fallback: provenance gate remains official-only (projections only)",
                               retrieved_at=ts)
        digest = rec["sha256"]
        rows = []
        for name, ln in lines.items():
            w, l = wins_by_name.get(name, (None, None))
            rows.append({
                "league": "NBA", "team": name, "season": season,
                "games_played": ln["games"], "wins": w, "losses": l,
                "team_id": ln.get("team_id") or name,
                "points_for": ln["pf"] * ln["games"],
                "points_against": ln["pa"] * ln["games"],
                "opp_points_for": None, "opp_points_against": None,
                "pace": None, "off_rating": None, "def_rating": None, "net_rating": None,
            })
        src = "site.api.espn.com (Tier B fallback)"
        n = upsert_team_stats(conn, rows, src, digest, ts)
        # Persist the club codes the SAME hashed payload carries (session
        # sh685652bf). Without them Kalshi game event tickers
        # (KXNBAGAME-26DEC25PHILAL) cannot be resolved to team names, so the
        # 10k+ ingested demo markets never reach the signal path at all. This
        # is sourced mapping only: espn_abbrev_map returns nothing for a
        # payload without a code field, and the market slate refuses to guess.
        try:
            from .market_slate import espn_abbrev_map
            abbr = espn_abbrev_map(data)
            if abbr:
                out["abbrev_captured"] = upsert_team_abbreviations(
                    conn, abbr, "NBA", src, ts)
            else:
                out["errors"].append(
                    "espn fallback: payload carried no team code field; "
                    "market slate stays empty rather than guessing abbreviations")
        except Exception as e2:  # noqa: BLE001
            out["errors"].append(f"espn abbreviation capture failed: {e2}")
        return n
    except Exception as e:  # noqa: BLE001 - fallback must never crash the cycle
        out["errors"].append(f"espn fallback failed: {e}")
        return 0


def fetch_official_nba(conn, *, fetcher=None, season: str = "2026-27",
                       game_dates: list[str] | None = None) -> dict:
    """Live official NBA ingest: three team-stat pages + player stats +
    scoreboard (today/yesterday by default). Returns provenance summary;
    ok=True only when team rows were parsed AND stored from official
    payloads. Network failures raise to the caller (pipeline logs them).
    `fetcher(url)->bytes` is injectable for offline tests."""
    fetch = fetcher or fetch_bytes
    src = "stats.nba.com"
    out = {"ok": False, "team_rows": 0, "fallback_team_rows": 0, "player_rows": 0,
           "games_stored": 0, "verified_finals": 0, "errors": []}
    payloads, digests = {}, {}
    # One batch timestamp ties every successfully recorded endpoint to the
    # exact hashed payloads.  Per-endpoint isolation prevents one timeout from
    # aborting the other feeds, while official rows still require the
    # traditional payload's hash.
    ts = time.time()
    for key in ("nba_stats_traditional", "nba_stats_opponent", "nba_stats_advanced"):
        url = OFFICIAL_SOURCES[key]
        try:
            blob = fetch(url)
            payloads[key] = json.loads(blob.decode("utf-8", errors="replace"))
            digests[key] = record_ingestion(conn, src, url, blob, key, 0, retrieved_at=ts)
        except Exception as e:  # noqa: BLE001 - logged; partial ingest continues
            out["errors"].append(f"{key}: {e}")
            payloads[key] = {}
    rows, id_name = parse_team_stats_payloads(
        payloads.get("nba_stats_traditional") or {},
        payloads.get("nba_stats_opponent") or {},
        payloads.get("nba_stats_advanced") or {}, season)
    traditional_digest = digests.get("nba_stats_traditional")
    if rows and traditional_digest:
        out["team_rows"] = upsert_team_stats(
            conn, rows, src, traditional_digest["sha256"], ts)
    else:
        if rows:
            out["errors"].append(
                "nba_stats_traditional: official rows lack a hashed batch; not stored")
        # Tier-B fallback (ESPN standings) can drive projections only.  It
        # never makes the official provenance gate pass.
        fb = _espn_fallback_team_rows(conn, season, ts, out)
        out["fallback_team_rows"] = fb
    out["id_name_map_size"] = len(id_name)
    # Sourced abbrev->team map for the Kalshi ticker linker (sh3b07645c):
    # built ONLY from official TEAM_ABBREVIATION fields, never guessed.
    abbrev_map = abbrev_map_from_rows(rows)
    # players (best-effort: stats feed must not lose team provenance)
    prows = []
    try:
        purl = OFFICIAL_SOURCES["nba_player_stats"]
        pblob = fetch(purl)
        prec = record_ingestion(conn, src, purl, pblob, "nba_player_stats", 0,
                                retrieved_at=ts)
        prows = parse_player_stats_payload(
            json.loads(pblob.decode("utf-8", errors="replace")), id_name)
        out["player_rows"] = upsert_players(conn, prows, src, ts)
        abbrev_map = abbrev_map_from_rows(rows, prows)
    except Exception as e:  # noqa: BLE001 - logged, team ingest already ok
        out["errors"].append(f"player stats: {e}")
    out["team_abbreviations"] = upsert_team_abbreviations(conn, abbrev_map, "NBA", src, ts)
    if not abbrev_map:
        out["errors"].append(
            "team abbreviations: no TEAM_ABBREVIATION values in official payloads; "
            "Kalshi ticker linker will fall back to title matching only")
    # scoreboards: provided dates, else today + yesterday (ISO in storage;
    # stats.nba accepts YYYY-MM-DD GameDate in current versions — if the
    # endpoint rejects it, the error surfaces in out['errors']).
    if game_dates is None:
        import datetime as _dt
        today = _dt.date.today()
        game_dates = [today.isoformat(), (today - _dt.timedelta(days=1)).isoformat()]
    for gd in game_dates:
        url = SCOREBOARD_URL.format(date=gd)
        try:
            blob = fetch(url)
            record_ingestion(conn, src, url, blob, "nba_scoreboard", 0, f"GameDate={gd}",
                             retrieved_at=ts)
            payload = json.loads(blob.decode("utf-8", errors="replace"))
            games = merge_linescore(parse_scoreboard(payload, gd), payload, id_name)
            out["games_stored"] += upsert_games(conn, games, src, ts)
            out["verified_finals"] += sum(1 for g in games if g.get("verified_candidate"))
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"scoreboard {gd}: {e}")
    out["ok"] = out["team_rows"] > 0
    return out


def _pdf_unescape(s: bytes) -> str:
    txt = s.decode("latin-1", errors="replace")
    txt = txt.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\")
    return txt


def _extract_pdf_blocks(blob: bytes) -> list[dict]:
    """Decode FlateDecode PDF content streams into positioned text blocks
    ``[{stream_idx, x, y, text}]`` using stdlib ``zlib`` only."""
    import zlib
    blocks: list[dict] = []
    for s_idx, m in enumerate(re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", blob, re.S)):
        raw = m.group(1)
        try:
            data = zlib.decompress(raw)
        except Exception:
            data = raw
        if b"BT" not in data or b"ET" not in data:
            continue
        for bt in re.finditer(rb"(?:^|[\r\n])\s*BT\s*[\r\n](.*?)[\r\n]\s*ET(?:\s|[\r\n]|$)", data, re.S):
            seg = bt.group(1)
            x, y = 0.0, 0.0
            first_xy = None
            parts: list[str] = []
            for tok in re.finditer(
                rb"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+Td\b|\((?:[^()\\]|\\.)*\)",
                seg,
            ):
                if tok.group(1) is not None:
                    x += float(tok.group(1))
                    y += float(tok.group(2))
                    if first_xy is None:
                        first_xy = (x, y)
                else:
                    parts.append(_pdf_unescape(tok.group(0)[1:-1]))
            text = " ".join(p.strip() for p in parts if p.strip())
            if text:
                bx, by = first_xy if first_xy is not None else (0.0, 0.0)
                blocks.append({"stream": s_idx, "x": bx, "y": by, "text": text})
    return blocks


def extract_pdf_text_clean(blob: bytes) -> str:
    """Extract readable line-structured text from a PDF without third-party
    dependencies (prefers ``pypdf`` when installed, else reconstructs lines
    from FlateDecode ``BT...ET`` coordinates)."""
    try:
        import io

        import pypdf  # type: ignore
        reader = pypdf.PdfReader(io.BytesIO(blob))
        txt = "\n".join((page.extract_text() or "") for page in reader.pages)
        if txt.strip():
            return txt
    except Exception:
        pass
    blocks = _extract_pdf_blocks(blob)
    if not blocks:
        return ""
    lines: list[str] = []
    cur_stream = None
    cur_y = None
    cur_cells: list[tuple[float, str]] = []
    for b in sorted(blocks, key=lambda r: (r["stream"], round(r["y"] / 4.0), r["x"])):
        if cur_stream != b["stream"] or cur_y is None or abs(b["y"] - cur_y) > 8.0:
            if cur_cells:
                lines.append(" | ".join(t for _, t in sorted(cur_cells, key=lambda c: c[0])))
            cur_stream = b["stream"]
            cur_y = b["y"]
            cur_cells = [(b["x"], b["text"])]
        else:
            cur_cells.append((b["x"], b["text"]))
    if cur_cells:
        lines.append(" | ".join(t for _, t in sorted(cur_cells, key=lambda c: c[0])))
    return "\n".join(lines)


def _normalize_nba_player_name(raw_name: str) -> str:
    s = re.sub(r"\s+", " ", (raw_name or "")).strip()
    if "," in s:
        last, rest = [p.strip() for p in s.split(",", 1)]
        if last and rest:
            return f"{rest} {last}".strip()
    return s


def parse_nba_injury_pdf(blob_or_text: bytes | str) -> dict:
    """Parse an official ``ak-static.cms.nba.com`` injury PDF into structured
    player rows ``[{game_date, game_time, matchup, team, player, raw_player,
    status, reason}]`` + ``report_title_time``."""
    STATUS_NORM = {
        "OUT": "OUT", "DOUBTFUL": "DOUBTFUL", "QUESTIONABLE": "QUESTIONABLE",
        "PROBABLE": "PROBABLE", "AVAILABLE": "AVAILABLE",
    }
    report_time = None
    rows: list[dict] = []

    if isinstance(blob_or_text, (bytes, bytearray)):
        blob = bytes(blob_or_text)
        blocks = _extract_pdf_blocks(blob)
        if blocks:
            for b in blocks:
                if b["text"].startswith("Injury Report:"):
                    report_time = b["text"].replace("Injury Report:", "").strip()
                    break
            # NBA official PDF table x-coordinates:
            # Date ~24, Time ~120, Matchup ~200, Team ~265, Player ~426, Status ~586, Reason ~667
            # Anchor each player entry by Status cells around x in [540, 640], then attach same-stream
            # Date/Time/Matchup/Team/Player carried down from latest y <= row_y and nearby Reason.
            by_stream: dict[int, list[dict]] = {}
            for b in blocks:
                by_stream.setdefault(b["stream"], []).append(b)
            cur_date, cur_time, cur_matchup, cur_team = None, None, None, None
            for s_idx in sorted(by_stream):
                sblocks = sorted(by_stream[s_idx], key=lambda r: (r["y"], r["x"]))
                # Ignore header/footer y-bands (<122 is header, >530 is footer)
                body = [b for b in sblocks if 122.0 <= b["y"] <= 530.0]
                players = [b for b in body if 390.0 <= b["x"] <= 540.0]
                statuses = [b for b in body if 540.0 < b["x"] <= 645.0
                            and b["text"].strip().upper() in STATUS_NORM]
                dates = [b for b in body if b["x"] < 95.0 and re.match(r"\d{2}/\d{2}/\d{4}", b["text"])]
                times = [b for b in body if 95.0 <= b["x"] < 185.0 and "ET" in b["text"]]
                matchups = [b for b in body if 185.0 <= b["x"] < 250.0 and "@" in b["text"]]
                teams = [b for b in body if 250.0 <= b["x"] < 390.0
                         and "NOT YET SUBMITTED" not in b["text"].upper()]
                reasons = [b for b in body if b["x"] > 645.0]

                def _nearest_le(cands, target_y, fallback):
                    le = [c for c in cands if c["y"] <= target_y + 4.0]
                    return le[-1]["text"] if le else fallback

                for st_b in sorted(statuses, key=lambda r: r["y"]):
                    sy = st_b["y"]
                    cur_date = _nearest_le(dates, sy, cur_date)
                    cur_time = _nearest_le(times, sy, cur_time)
                    cur_matchup = _nearest_le(matchups, sy, cur_matchup)
                    cur_team = _nearest_le(teams, sy, cur_team)
                    pl_cands = [p for p in players if abs(p["y"] - sy) <= 8.0]
                    if not pl_cands:
                        continue
                    raw_pl = " ".join(p["text"] for p in pl_cands)
                    rs_cands = [r for r in reasons if abs(r["y"] - sy) <= 14.0]
                    reason = " ".join(r["text"] for r in sorted(rs_cands, key=lambda r: (r["y"], r["x"])))
                    rows.append({
                        "game_date": cur_date, "game_time": cur_time,
                        "matchup": cur_matchup, "team": cur_team,
                        "player": _normalize_nba_player_name(raw_pl),
                        "raw_player": raw_pl,
                        "status": STATUS_NORM[st_b["text"].strip().upper()],
                        "reason": reason,
                    })
            if rows:
                return {"report_title_time": report_time, "rows": rows}
        text = extract_pdf_text_clean(blob)
    else:
        text = str(blob_or_text or "")

    # Plain-text line fallback (pypdf / unit test text fixtures)
    m_hdr = re.search(r"Injury Report:\s*([^\n|]+)", text)
    if m_hdr:
        report_time = m_hdr.group(1).strip()
    cur_date, cur_time, cur_matchup, cur_team = None, None, None, None
    for line in text.splitlines():
        m_d = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", line)
        if m_d:
            cur_date = m_d.group(1)
        m_t = re.search(r"\b(\d{2}:\d{2}\s*\(ET\))", line)
        if m_t:
            cur_time = m_t.group(1)
        m_m = re.search(r"\b([A-Z]{2,4}@[A-Z]{2,4})\b", line)
        if m_m:
            cur_matchup = m_m.group(1)
        m_st = re.search(r"\b(Out|Doubtful|Questionable|Probable|Available)\b", line, re.I)
        if not m_st:
            continue
        cells = [c.strip() for c in line.split("|") if c.strip()]
        raw_pl = ""
        for i, c in enumerate(cells):
            if re.fullmatch(r"(Out|Doubtful|Questionable|Probable|Available)", c, re.I) and i > 0:
                raw_pl = cells[i - 1]
                if i >= 2 and "@" not in cells[i - 2] and "ET" not in cells[i - 2] and not re.match(r"\d{2}/\d{2}", cells[i - 2]):
                    cur_team = cells[i - 2]
                break
        if not raw_pl:
            # Handle space-delimited lines like "MIA | Butler, Jimmy | Out | Knee" or "Jimmy Butler - Out"
            before = line[:m_st.start()].strip(" -—:|")
            seg = [s.strip() for s in re.split(r"\s*\|\s*|\s+-\s+", before) if s.strip()]
            if seg:
                raw_pl = seg[-1]
        if raw_pl and "Player Name" not in raw_pl:
            reason = line[m_st.end():].strip(" |-—:")
            rows.append({
                "game_date": cur_date, "game_time": cur_time,
                "matchup": cur_matchup, "team": cur_team,
                "player": _normalize_nba_player_name(raw_pl),
                "raw_player": raw_pl,
                "status": m_st.group(1).upper(),
                "reason": reason,
            })
    return {"report_title_time": report_time, "rows": rows}


def compute_last10_over_counts(player_logs: list[dict], *, stat_key: str = "PTS",
                               lines: tuple[float, ...] = (14.5, 19.5, 24.5, 29.5)) -> dict[str, int]:
    """Compute real ``last10_over_counts`` from verified/Tier-B per-game player
    stat logs sorted most-recent first (up to 10 games)."""
    valid = []
    for g in player_logs:
        val = g.get(stat_key)
        if val is None:
            continue
        try:
            valid.append((str(g.get("date") or ""), float(val)))
        except (TypeError, ValueError):
            continue
    valid.sort(key=lambda x: x[0], reverse=True)
    last10 = [v for _, v in valid[:10]]
    if not last10:
        return {}
    out: dict[str, int] = {"games": len(last10)}
    for ln in lines:
        out[str(ln)] = sum(1 for v in last10 if v > float(ln))
    return out


# ---------------------------------------------------------------------------
# Multi-league Tier-B ingest (session sh_4b843912, 2026-12-28)
#
# The ESPN collectors (collectors.py) already covered all five project
# leagues, but the live pipeline only ever called the NBA paths: NFL and
# NCAA team_stats contained nothing but the synthetic seed (2 rows each),
# so those universes could only ever produce seed projections. This wires
# Tier-B standings + scoreboards for every league into _live_ingest.
# HONESTY RULES (unchanged): ESPN is Tier-B — rows are stored with source
# labeled ESPN + payload hash, games always verified=0, and the sports
# PROVENANCE hard gate still fails (official league source required), so
# Tier-B data drives projections/calibration only, never orders/settlement.
# ---------------------------------------------------------------------------
ESPN_TIERB_LEAGUES = {  # project league label -> collectors SPORT_MAP key
    "NBA": "NBA", "NFL": "NFL", "NCAA Football": "NCAAF",
    "NCAA Men's Basketball": "NCAAMB", "NCAA Women's Basketball": "NCAWB",
    # League expansion 2026-12-29 (arena/04912d8c): NHL only, because its
    # moneyline is two-legged and binary-margin shaped. Soccer is NOT
    # Tier-B-ingested here yet: its markets are 3-way (home/draw/away)
    # and the binary pipeline estimators would misprice the draw mass —
    # see league_registry.LEAGUES + sport_models.soccer_probs.
    "NHL": "NHL",
}
ESPN_TIERB_SOURCE = "site.api.espn.com (Tier B)"


def _espn_wins_losses_by_name(standings: dict) -> dict:
    from .collectors import _stat_value
    out: dict[str, tuple] = {}
    entries: list[dict] = []
    for child in (standings or {}).get("children") or []:
        entries += ((child.get("standings") or {}).get("entries") or [])
    if not entries:
        entries = (standings or {}).get("entries") or \
            (((standings or {}).get("standings") or {}).get("entries") or [])
    for e in entries:
        team = e.get("team") or {}
        nm = team.get("displayName") or team.get("shortDisplayName")
        if nm:
            st = e.get("stats") or []
            out[nm] = (_stat_value(st, "wins"), _stat_value(st, "losses"),
                       _stat_value(st, "ties"))
    return out


def parse_espn_scoreboard_games(payload: dict, league_label: str,
                                sport_key: str, date_iso: str) -> list[dict]:
    """ESPN scoreboard payload -> games rows (defensive; Tier-B).

    Only PRE (scheduled, scoreless) and POST (final, both scores present)
    events are stored; in-progress events are skipped so they can never be
    simulated as upcoming or settled as final.
    """
    rows = []
    for ev in (payload or {}).get("events") or []:
        state = (((ev.get("status") or {}).get("type") or {}).get("state") or "")
        if state not in ("pre", "post"):
            continue
        comps = ev.get("competitions") or []
        competitors = (comps[0].get("competitors") if comps else []) or []
        by_side = {}
        for c in competitors:
            team = c.get("team") or {}
            name = team.get("displayName") or team.get("shortDisplayName")
            side = c.get("homeAway")
            if name and side in ("home", "away"):
                by_side[side] = (name, c.get("score"))
        if "home" not in by_side or "away" not in by_side:
            continue

        def _score(v):
            try:
                return int(float(str(v).replace(",", "")))
            except (TypeError, ValueError):
                return None

        home_team, home_raw = by_side["home"]
        away_team, away_raw = by_side["away"]
        home_score, away_score = _score(home_raw), _score(away_raw)
        status = "final" if (state == "post" and home_score is not None
                             and away_score is not None) else "scheduled"
        if status == "scheduled":
            home_score = away_score = None
        rows.append({
            "game_id": f"ESPN-{sport_key}-{ev.get('id') or date_iso}",
            "league": league_label, "date": (ev.get("date") or date_iso)[:10],
            "home_team": home_team, "away_team": away_team, "status": status,
            "home_score": home_score, "away_score": away_score,
        })
    return rows


def upsert_espn_games(conn, rows: list[dict], retrieved_at: float) -> int:
    """Store Tier-B ESPN games. verified is ALWAYS 0 here (Tier-B): these
    rows feed projections, rest/travel schedules, calibration research and
    slate-final linking — never settlement (which requires verified=1)."""
    n = 0
    for g in rows:
        conn.execute(
            "INSERT OR REPLACE INTO games(game_id,league,date,tip_time,away_team,home_team,status,"
            "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,"
            "source,verified,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (g["game_id"], g["league"], g["date"], None, g["away_team"], g["home_team"],
             g["status"], g["away_score"], g["home_score"],
             *(None,) * 8, "espn_scoreboard_tierb", 0, retrieved_at))
        n += 1
    if n:
        conn.commit()
    return n


def fetch_espn_league_tierb(conn, league_label: str, *, season_year: int,
                            dates_iso: list[str], standings_fetcher=None,
                            scoreboard_fetcher=None) -> dict:
    """One league: Tier-B standings team_stats + scoreboard games.

    Fetchers are injectable for offline tests (default: collectors ESPN).
    Every failure is captured in the returned errors list — this function
    never raises, mirroring the pipeline's best-effort live ingest.
    """
    from .collectors import espn_scoreboard as _sb
    from .collectors import espn_standings as _st
    sport_key = ESPN_TIERB_LEAGUES.get(league_label)
    out = {"league": league_label, "sport_key": sport_key, "team_rows": 0,
           "games_stored": 0, "finals": 0, "errors": []}
    if not sport_key:
        out["errors"].append(f"no ESPN Tier-B mapping for league {league_label!r}")
        return out
    ts = time.time()
    # --- standings -> team_stats (measured pf/pa only; never invented) ---
    try:
        data, prov = (standings_fetcher or _st)(sport_key, season_year)
        if not data:
            out["errors"].append(f"standings: {(prov or {}).get('error') or 'no payload'}")
        else:
            from .collectors import parse_espn_team_lines
            lines = parse_espn_team_lines(data, sport_key)
            if not lines:
                out["errors"].append("standings: no team lines parsed (pf/pa missing)")
            else:
                canonical = json.dumps(data, sort_keys=True, default=str).encode()
                rec = record_ingestion(
                    conn, "site.api.espn.com",
                    (prov or {}).get("source_url", ""), canonical,
                    "espn_standings_tierb", len(lines),
                    f"Tier-B ESPN standings for {league_label} season={season_year}; "
                    "provenance gate remains official-only (projections only)",
                    retrieved_at=ts)
                wl = _espn_wins_losses_by_name(data)
                rows = []
                for name, ln in lines.items():
                    w, l, _ties = wl.get(name, (None, None, None))
                    rows.append({
                        "league": league_label, "team": name,
                        "season": str(season_year), "games_played": ln["games"],
                        "wins": w, "losses": l, "team_id": ln.get("team_id") or name,
                        "points_for": ln["pf"] * ln["games"],
                        "points_against": ln["pa"] * ln["games"],
                        "opp_points_for": None, "opp_points_against": None,
                        "pace": None, "off_rating": None, "def_rating": None,
                        "net_rating": None})
                out["team_rows"] = upsert_team_stats(
                    conn, rows, ESPN_TIERB_SOURCE, rec["sha256"], ts)
                # Persist club codes from the SAME hashed standings payload
                # (pattern mirrors the NBA fallback above): without sourced
                # codes the market slate cannot resolve event tickers like
                # KXNHLGAME-27JAN01BOSCHI-BOS to team names. Codes only —
                # anything without a code field yields no entry.
                try:
                    from .market_slate import espn_abbrev_map
                    abbr = espn_abbrev_map(data)
                    if abbr:
                        out["abbrev_captured"] = upsert_team_abbreviations(
                            conn, abbr, league_label, ESPN_TIERB_SOURCE, ts)
                except Exception as e2:  # noqa: BLE001 - codes must never kill ingest
                    out["errors"].append(f"abbrev capture: {e2}")
    except Exception as e:  # noqa: BLE001 - one league must not kill the cycle
        out["errors"].append(f"standings: {e}")
    # --- scoreboards -> games (today/yesterday by default from caller) ---
    for date_iso in dates_iso or []:
        try:
            yyyymmdd = date_iso.replace("-", "")
            data, prov = (scoreboard_fetcher or _sb)(sport_key, yyyymmdd)
            if not data:
                out["errors"].append(
                    f"scoreboard {date_iso}: {(prov or {}).get('error') or 'no payload'}")
                continue
            canonical = json.dumps(data, sort_keys=True, default=str).encode()
            record_ingestion(
                conn, "site.api.espn.com", (prov or {}).get("source_url", ""),
                canonical, "espn_scoreboard_tierb", 0,
                f"Tier-B ESPN scoreboard {league_label} dates={yyyymmdd}",
                retrieved_at=ts)
            grows = parse_espn_scoreboard_games(data, league_label, sport_key, date_iso)
            out["games_stored"] += upsert_espn_games(conn, grows, ts)
            out["finals"] += sum(1 for g in grows if g["status"] == "final")
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"scoreboard {date_iso}: {e}")
    return out


def link_espn_finals_to_slate_games(conn, *, retrieved_at: float | None = None) -> int:
    """Bridge Tier-B ESPN finals onto kalshi_demo_event_ticker slate games.

    Slate games carry no official-final path (their source excludes them
    from the sports pipeline), so resting slate trades could never settle
    from finals and the exiter's SETTLEMENT_PENDING guard never engaged.
    Match rule (conservative): exact date AND both team names equal
    (case/space-insensitive, home/away order either way). Scores land on
    the slate row with verified UNCHANGED (0): settlement still requires a
    verified official final, but exits now evaluate at decided prices and
    calibration gains a Tier-B final (labeled as such by source mix).
    Returns the number of slate games updated. Idempotent.
    """
    ts = time.time() if retrieved_at is None else float(retrieved_at)

    def norm(name) -> str:
        return " ".join(str(name or "").split()).casefold()

    espn_finals = conn.execute(
        "SELECT * FROM games WHERE source='espn_scoreboard_tierb' AND status='final' "
        "AND home_score IS NOT NULL AND away_score IS NOT NULL").fetchall()
    by_key = {}
    for g in espn_finals:
        key = (g["date"], frozenset({norm(g["home_team"]), norm(g["away_team"])}))
        by_key[key] = g
    updated = 0
    slate = conn.execute(
        "SELECT * FROM games WHERE source='kalshi_demo_event_ticker' AND status='scheduled'").fetchall()
    for g in slate:
        key = (g["date"], frozenset({norm(g["home_team"]), norm(g["away_team"])}))
        src = by_key.get(key)
        if src is None:
            continue
        # Map scores onto the SLATE row's home/away orientation.
        if norm(src["home_team"]) == norm(g["home_team"]):
            hs, as_ = src["home_score"], src["away_score"]
        else:
            hs, as_ = src["away_score"], src["home_score"]
        conn.execute(
            "UPDATE games SET status='final', home_score=?, away_score=?, retrieved_at=? "
            "WHERE game_id=?", (hs, as_, ts, g["game_id"]))
        updated += 1
    if updated:
        conn.commit()
    return updated
