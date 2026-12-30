"""Official/verified data collectors with provenance on every fetch.

Provenance record per fetch: {source_url, retrieved_at, ts_s, http_status,
sha256_of_body, bytes, tier}. Nothing enters the models without one; the
provenance gate (G02) checks it. Tiers:
  A = official governing source (NBA injury PDF, NWS weather.gov, Kalshi)
  B = reputable public API (ESPN site API — useful, but NOT league-official)
  C = everything else (news RSS for jump context only, never for modelling)

All collectors fail soft: network errors return (None, provenance_with_error)
and the pipeline logs + continues — per spec, a failed connection never
stops the whole system.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .unique_names import unique_name

USER_AGENT = "SaveHumanity-Research/1.0 (demo research; contact via GitHub repo)"


def _fetch(url: str, timeout_s: float = 25.0, attempts: int = 3) -> tuple[bytes | None, dict]:
    """Fetch with bounded retry (session sh20e0bddf).

    ESPN/NWS single-shot fetches timed out intermittently from Actions
    egress; a transient timeout should not discard a whole feed. Retries
    apply only to transient failures (timeout/DNS/connection, HTTP 5xx,
    HTTP 429); deterministic 4xx (400/403/404) return immediately. The
    provenance dict always describes the LAST attempt, and ``attempts``
    records how many tries were made.
    """
    prov = {"source_url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "ts_s": int(time.time()), "http_status": None, "sha256": None,
            "bytes": 0, "error": None, "attempts": 0}
    for attempt in range(1, max(1, attempts) + 1):
        prov["attempts"] = attempt
        prov["retrieved_at"] = datetime.now(timezone.utc).isoformat()
        prov["ts_s"] = int(time.time())
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                     "Accept": "application/json,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                body = resp.read()
                prov["http_status"] = resp.status
                prov["error"] = None
        except Exception as exc:  # DNS, HTTP, timeout — log and continue
            prov["error"] = f"{type(exc).__name__}: {exc}"
            code = getattr(exc, "code", None)
            transient = (code is None or code >= 500 or code == 429)
            if transient and attempt < attempts:
                time.sleep(min(8.0, 0.5 * (2 ** (attempt - 1))))
                continue
            return None, prov
        prov["sha256"] = hashlib.sha256(body).hexdigest()
        prov["bytes"] = len(body)
        return body, prov
    return None, prov


def fetch_json(url: str) -> tuple[Any | None, dict]:
    body, prov = _fetch(url)
    if body is None:
        return None, prov
    try:
        return json.loads(body.decode("utf-8")), prov
    except Exception as exc:
        prov["error"] = f"JSON parse failed: {exc}"
        return None, prov


# ---------------------------------------------------------------------------
# ESPN public API (Tier B) — scoreboard, teams, schedules, standings, rosters
# ---------------------------------------------------------------------------
ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
ESPN_SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/summary"
ESPN_SCOREBOARD = ESPN_BASE + "/{sport}/{league}/scoreboard?dates={yyyymmdd}"
ESPN_TEAMS = ESPN_BASE + "/{sport}/{league}/teams?limit=100"
ESPN_STANDINGS = "https://site.api.espn.com/apis/v2/sports/{sport}/{league}/standings?season={season}"

# Derived from the league registry (session ffb9decc) so the ESPN segment
# mapping can never drift from sports_data/market_slate again. Legacy five
# entries are unchanged; expansion adds NHL + five soccer competitions.
from .sport_leagues import SPORT_MAP  # noqa: E402,F401


def espn_scoreboard(sport: str, date_yyyymmdd: str) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment:
        return None, {"error": f"No ESPN mapping for {sport}"}
    url = ESPN_SCOREBOARD.format(sport=segment[0], league=segment[1], yyyymmdd=date_yyyymmdd)
    data, prov = fetch_json(url)
    prov["tier"] = "B"
    prov["provider"] = "ESPN public site API (not league-official)"
    return data, prov


def espn_teams(sport: str) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment:
        return None, {"error": f"No ESPN mapping for {sport}"}
    url = ESPN_TEAMS.format(sport=segment[0], league=segment[1])
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN public site API"
    return data, prov


# ---------------------------------------------------------------------------
# NBA official injury report PDFs (Tier A) — store + timestamp + diff
# ---------------------------------------------------------------------------
# The NBA posts daily injury-report PDFs under official.nba.com. The exact
# dated URL rotates; operators set NBA_INJURY_PDF_URL in the environment (the
# refresh workflow discovers the current link from the NBA transactions page
# best-effort). We never invent a URL.
import os

NBA_INJURY_PDF_URL = os.environ.get("NBA_INJURY_PDF_URL", "")


def fetch_nba_injury_pdf(url: str | None = None, raw_dir: Path | None = None) -> dict:
    url = url or NBA_INJURY_PDF_URL
    if not url:
        return {"ok": False, "error": "NBA_INJURY_PDF_URL not configured; "
                "official injury PDF URL rotates daily and must be set by the refresh workflow.",
                "revision_time": None, "retrieved_at": datetime.now(timezone.utc).isoformat()}
    body, prov = _fetch(url)
    prov["tier"] = "A"; prov["provider"] = "NBA official (official.nba.com)"
    if body is None:
        return {"ok": False, "error": prov.get("error"), "provenance": prov,
                "revision_time": None, "retrieved_at": prov["retrieved_at"]}
    result = {"ok": True, "provenance": prov, "retrieved_at": prov["retrieved_at"],
              "revision_time": prov["retrieved_at"]}  # PDF internal revision unknown; see note
    if raw_dir is not None:
        raw_dir = Path(raw_dir); raw_dir.mkdir(parents=True, exist_ok=True)
        # Filename embeds retrieval epoch-seconds so consecutive reports stay distinct.
        stamp = f"{prov['ts_s']}"
        fname = unique_name(f"data/raw/NBA_INJURY_REPORT_{stamp}.pdf")
        path = raw_dir / fname
        path.write_bytes(body)
        result["stored_path"] = str(path)
        result["stored_sha256"] = prov["sha256"]
    result["text_extract"] = _extract_pdf_text(body)
    return result


def _extract_pdf_text(body: bytes, limit_chars: int = 200_000) -> str:
    """Best-effort text extraction without third-party PDF libraries.

    Pulls FlateDecode-decodable text streams + any readable strings. This is
    a diagnostic extract; for production parsing prefer a real PDF parser
    (documented in the limitations log).
    """
    import zlib

    chunks: list[str] = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", body, re.S):
        raw = m.group(1)
        try:
            data = zlib.decompress(raw)
        except Exception:
            data = raw
        for t in re.findall(rb"\((?:[^()\\]|\\.)*\)", data):
            try:
                chunks.append(t[1:-1].decode("latin-1"))
            except Exception:
                continue
        if len(" ".join(chunks)) > limit_chars:
            break
    return " ".join(chunks)[:limit_chars]


def diff_injury_reports(old_text: str, new_text: str) -> dict:
    """Line-diff digest between consecutive injury reports (status changes)."""
    def status_map(text: str) -> dict[str, str]:
        out = {}
        # Heuristic: "Player ... Out/Questionable/Doubtful/Probable" mentions.
        for m in re.finditer(r"([A-Z][a-zA-Z.'-]+(?:\s+[A-Z][a-zA-Z.'-]+)+)\s*[-—:]\s*(Out|Questionable|Doubtful|Probable)", text):
            out[m.group(1)] = m.group(2)
        return out
    old, new = status_map(old_text), status_map(new_text)
    changed = [{"player": p, "from": old.get(p), "to": new[p]}
               for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)]
    return {"players_old": len(old), "players_new": len(new),
            "status_changes": changed,
            "note": "Heuristic name/status extraction; verify against the PDF before betting."}


# ---------------------------------------------------------------------------
# National Weather Service (Tier A) — api.weather.gov
# ---------------------------------------------------------------------------
def nws_forecast(lat: float, lon: float) -> tuple[Any | None, dict]:
    url = f"https://api.weather.gov/points/{lat:.4f},{lon:.4f}"
    data, prov = fetch_json(url)
    prov["tier"] = "A"; prov["provider"] = "US National Weather Service"
    if not data or "properties" not in data:
        return None, prov
    forecast_url = data["properties"].get("forecast")
    if not forecast_url:
        return None, prov
    fdata, fprov = fetch_json(forecast_url)
    fprov["tier"] = "A"; fprov["provider"] = "US National Weather Service"
    fprov["points_url"] = url
    return fdata, fprov


# ---------------------------------------------------------------------------
# Official per-game results feed (Tier A once verified; one row per game)
# ---------------------------------------------------------------------------
RESULTS_FIELDS = ["date", "sport", "home_team", "away_team", "home_score",
                  "away_score", "q1_home", "q1_away", "q2_home", "q2_away",
                  "q3_home", "q3_away", "q4_home", "q4_away", "ot_home",
                  "ot_away", "source_url", "retrieved_at", "sha256", "verified_final"]


def append_results_feed(rows: list[dict], path: Path) -> int:
    """Append verified finals only; dedupe on (date,sport,home,away)."""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    existing = set()
    if path.exists():
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                existing.add((r["date"], r["sport"], r["home_team"], r["away_team"]))
    new_rows = [r for r in rows if r.get("verified_final")
                and (r["date"], r["sport"], r["home_team"], r["away_team"]) not in existing]
    write_header = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RESULTS_FIELDS, extrasaction="ignore")
        if write_header:
            w.writeheader()
        for r in new_rows:
            w.writerow(r)
    return len(new_rows)


def read_results_feed(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------------------
# Arena coordinates + travel distance (sourced table, Tier B/C — flagged)
# ---------------------------------------------------------------------------
def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def compute_rest_and_travel(schedule: list[dict], arena_coords: dict[str, tuple[float, float]],
                            team: str, game_date: str,
                            lookback_days: int = 14) -> dict:
    """Rest days, back-to-back, 3-in-4, and travel miles from the schedule.

    schedule rows: {date(YYYY-MM-DD), home_team, away_team}.
    """
    games = sorted([g for g in schedule
                    if team in (g.get("home_team"), g.get("away_team"))],
                   key=lambda g: g["date"])
    played_before = [g for g in games if g["date"] < game_date]
    this = next((g for g in games if g["date"] == game_date), None)
    fmt = "%Y-%m-%d"
    gd = datetime.strptime(game_date, fmt).date()
    rest_days = None
    if played_before:
        last = datetime.strptime(played_before[-1]["date"], fmt).date()
        rest_days = (gd - last).days - 1
    b2b = bool(played_before and (gd - datetime.strptime(played_before[-1]["date"], fmt).date()).days == 1)
    in4 = [g for g in played_before
           if 0 < (gd - datetime.strptime(g["date"], fmt).date()).days <= 3]
    three_in_four = b2b and len(in4) >= 2
    travel = 0.0
    if played_before and this:
        prev_venue_home = played_before[-1]["home_team"]
        prev_coords = arena_coords.get(prev_venue_home)
        team_home = arena_coords.get(team)
        cur_coords = arena_coords.get(this["home_team"])
        if prev_coords and cur_coords:
            # miles travelled to reach this game: last venue -> this venue
            travel = haversine_miles(prev_coords[0], prev_coords[1], cur_coords[0], cur_coords[1])
        elif team_home and cur_coords:
            travel = haversine_miles(team_home[0], team_home[1], cur_coords[0], cur_coords[1])
    # rest_days = full days off between last game and this one (B2B -> 0)
    return {"team": team, "game_date": game_date, "rest_days": rest_days,
            "back_to_back": b2b, "three_in_four": three_in_four,
            "travel_miles_to_game": round(travel, 1),
            "games_in_prior_3_days": len(in4)}


def rest_diff(schedule: list[dict], arena_coords: dict[str, tuple[float, float]],
              home: str, away: str, game_date: str) -> dict:
    h = compute_rest_and_travel(schedule, arena_coords, home, game_date)
    a = compute_rest_and_travel(schedule, arena_coords, away, game_date)
    rd = None
    if h["rest_days"] is not None and a["rest_days"] is not None:
        rd = h["rest_days"] - a["rest_days"]
    return {"home": h, "away": a, "rest_diff_days": rd,
            "travel_miles_diff": round(h["travel_miles_to_game"] - a["travel_miles_to_game"], 1)}


def espn_standings(sport: str, season: int) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment:
        return None, {"error": f"No ESPN mapping for {sport}"}
    url = ESPN_STANDINGS.format(sport=segment[0], league=segment[1], season=season)
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN public site API (standings)"
    return data, prov


def _stat_value(stats: list[dict], *names: str) -> float | None:
    wanted = {n.lower() for n in names}
    for s in stats or []:
        if str(s.get("name", "")).lower() in wanted:
            try:
                return float(s.get("value"))
            except (TypeError, ValueError):
                try:
                    return float(str(s.get("displayValue", "")).replace(",", ""))
                except ValueError:
                    return None
    return None


def parse_espn_team_lines(standings: dict, sport: str) -> dict[str, dict]:
    """Best-effort TeamSeason inputs from an ESPN standings payload.

    Looks for per-game points for/against under several known ESPN stat
    names; games played from `gamesPlayed`/`games`. Anything missing yields
    no line for that team (the pipeline then marks projections unavailable
    instead of inventing numbers). Returns {team_display_name: {...}}.
    """
    out: dict[str, dict] = {}
    # ESPN groups standings by conference under `children` — iterate ALL of
    # them (taking only children[0] silently drops half the league).
    entries: list[dict] = []
    for child in (standings or {}).get("children") or []:
        entries += ((child.get("standings") or {}).get("entries") or [])
    if not entries:  # flatter shapes
        entries = (standings or {}).get("entries") or \
            (((standings or {}).get("standings") or {}).get("entries") or [])
    # Sport family from the ESPN segment (registry-driven), so the
    # basketball shooting-profile defaults below are never stamped onto
    # hockey/soccer lines (session ffb9decc). Unknown keys fall back to
    # the legacy NFL/NCAAF name check.
    _segment = SPORT_MAP.get((sport or "").upper())
    seg_sport = _segment[0] if _segment else ""
    is_football = seg_sport == "football" or sport.upper() in ("NFL", "NCAAF")
    is_basketball = seg_sport == "basketball"
    for e in entries:
        team = (e.get("team") or {})
        name = team.get("displayName") or team.get("shortDisplayName")
        if not name:
            continue
        stats = e.get("stats") or []
        games = _stat_value(stats, "gamesPlayed", "games", "gp",
                            "matchesPlayed", "played") or 0
        if not games:
            # ESPN standings carry wins/losses (verified live 2026-12-25),
            # not gamesPlayed — derive the denominator from W+L(+ties).
            # Soccer standings use draws instead of ties; both read.
            games = (_stat_value(stats, "wins") or 0) + (_stat_value(stats, "losses") or 0) \
                + (_stat_value(stats, "ties", "draws") or 0)
        # Per-game scoring candidates per sport family (session ffb9decc):
        # basketball/NFL legacy names first, then hockey goals, soccer goals,
        # rugby points. All are VERIFY-against-live-payload candidates —
        # a missing name yields no line, never an invented number.
        pf = _stat_value(stats, "avgPointsFor", "pointsForPerGame", "avgScoreFor",
                         "pointsForAverage", "goalsFor", "avgGoalsFor",
                         "goalsForAverage", "avgGoals")
        pa = _stat_value(stats, "avgPointsAgainst", "pointsAgainstPerGame",
                         "avgScoreAgainst", "pointsAgainstAverage", "goalsAgainst",
                         "avgGoalsAgainst", "goalsAgainstAverage", "avgGoalsAgainst")
        if pf is None or pa is None:
            total_pf = _stat_value(stats, "pointsFor", "totalPointsFor",
                                   "totalGoalsFor", "goalsScored")
            total_pa = _stat_value(stats, "pointsAgainst", "totalPointsAgainst",
                                   "totalGoalsAgainst", "goalsConceded")
            if games and total_pf is not None and total_pa is not None:
                pf, pa = total_pf / games, total_pa / games
        # Plausibility guard (session ffb9decc): a "goalsFor" candidate may
        # carry a SEASON TOTAL in some payload shapes. >8 goals/game is
        # impossible in soccer/hockey, so reclassify as a total over the
        # known games denominator instead of storing pf=198 "per game".
        if games and seg_sport in ("soccer", "hockey") and pf is not None and pa is not None:
            if pf > 8.0 or pa > 8.0:
                pf, pa = pf / games, pa / games
        if pf is None or pa is None or not games:
            continue
        line = {"name": name, "games": int(games), "pf": pf, "pa": pa, "team_id": str(team.get("id", ""))}
        draws = _stat_value(stats, "draws", "ties")
        if draws is not None:
            line["draws"] = int(draws)
        if is_football:
            line.update({"drives_per_game": 11.0,
                         "p_td_per_drive": max(0.02, min(0.5, pf / 11.0 / 7.0 * 0.85)),
                         "p_fg_per_drive": 0.16})
        elif is_basketball:
            # Shooting-profile defaults consistent with pf are NOT measured
            # splits; Estimator B then approximates possessions. Flagged.
            # (Basketball only — stamping these on hockey/soccer lines was
            # meaningless; Tier-B upserts ignore them either way.)
            line.update({"p_two_pt_make": 0.36, "p_three_pt_make": 0.13,
                         "p_free_throw_trip_pts": 0.18, "possessions_per_game": 100.0,
                         "shooting_profile_source": "DEFAULT_APPROX_FLAGGED (replace with official splits)"})
        out[name] = line
    return out


def measured_home_win_rate(results_rows: list[dict]) -> tuple[float | None, int]:
    """Home-win rate measured from the verified results feed (pin source)."""
    decided = [r for r in results_rows if r.get("home_score") not in (None, "")
               and r.get("away_score") not in (None, "")]
    if not decided:
        return None, 0
    wins = sum(1 for r in decided if float(r["home_score"]) > float(r["away_score"]))
    return wins / len(decided), len(decided)


# ---------------------------------------------------------------------------
# ESPN team statistics / roster / schedule / game summary (Tier B)
# Shapes verified live 2026-12-25 (teams/13/statistics, teams/13/roster,
# scoreboard). All parsers are defensive: missing fields -> omitted keys,
# never invented values.
# ---------------------------------------------------------------------------
def espn_team_statistics(sport: str, team_id: str) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment or not team_id:
        return None, {"error": "no mapping/team"}
    url = f"{ESPN_BASE}/{segment[0]}/{segment[1]}/teams/{team_id}/statistics"
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN team statistics (traditional categories)"
    return data, prov


def parse_team_statistics(payload: dict) -> dict[str, float]:
    """Flatten results.stats.categories[].stats[] -> {name: value}."""
    out: dict[str, float] = {}
    try:
        cats = payload["results"]["stats"]["categories"]
    except Exception:
        return out
    for cat in cats or []:
        for s in cat.get("stats") or []:
            name = s.get("name")
            try:
                out[name] = float(s.get("value"))
            except (TypeError, ValueError):
                continue
    return out


def derive_possession_profile(flat: dict[str, float]) -> dict | None:
    """Measured per-possession shooting profile from team averages.

    possessions ≈ FGA − ORB + TOV + 0.44·FTA (standard estimate).
    Returns {p_two_pt_make, p_three_pt_make, p_free_throw_trip_pts,
    possessions_per_game} as *per-possession* probabilities, or None when
    the required averages are absent.
    """
    def g(*names):
        for n in names:
            if n in flat:
                return flat[n]
        return None
    fga = g("avgFieldGoalsAttempted")
    orb = g("avgOffensiveRebounds") or 0.0
    tov = g("avgTurnovers") or 0.0
    fta = g("avgFreeThrowsAttempted") or 0.0
    if not fga:
        return None
    poss = fga - orb + tov + 0.44 * fta
    if poss <= 0:
        return None
    fgm = g("avgFieldGoalsMade") or 0.0
    tpm = g("avgThreePointFieldGoalsMade") or 0.0
    ftm = g("avgFreeThrowsMade") or 0.0
    return {
        "p_two_pt_make": max(0.0, min(0.9, (fgm - tpm) / poss)),
        "p_three_pt_make": max(0.0, min(0.9, tpm / poss)),
        "p_free_throw_trip_pts": max(0.0, ftm / poss),
        "possessions_per_game": round(poss, 2),
    }


def espn_roster(sport: str, team_id: str) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment or not team_id:
        return None, {"error": "no mapping/team"}
    url = f"{ESPN_BASE}/{segment[0]}/{segment[1]}/teams/{team_id}/roster"
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN roster"
    return data, prov


def parse_roster(payload: dict) -> dict[str, str]:
    """{displayName: athlete_id} from a roster payload."""
    out = {}
    for a in (payload or {}).get("athletes") or []:
        name, aid = a.get("displayName"), a.get("id")
        if name and aid:
            out[name] = str(aid)
    return out


def espn_team_schedule(sport: str, team_id: str, season: int | None = None) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment or not team_id:
        return None, {"error": "no mapping/team"}
    url = f"{ESPN_BASE}/{segment[0]}/{segment[1]}/teams/{team_id}/schedule"
    if season:
        url += f"?season={season}"
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN team schedule"
    return data, prov


def parse_schedule(payload: dict) -> list[dict]:
    """[{event_id, date, status, home_team, away_team}] from a schedule."""
    out = []
    for ev in (payload or {}).get("events") or []:
        comp = (ev.get("competitions") or [{}])[0]
        status = ((comp.get("status") or {}).get("type") or {}).get("name", "")
        sides = {}
        for c in comp.get("competitors") or []:
            t = c.get("team") or {}
            sides[c.get("homeAway")] = t.get("displayName")
        out.append({"event_id": str(ev.get("id")), "date": (ev.get("date") or "")[:10],
                    "status": status, "home_team": sides.get("home"),
                    "away_team": sides.get("away")})
    return out


def espn_game_summary(sport: str, event_id: str) -> tuple[Any | None, dict]:
    segment = SPORT_MAP.get(sport.upper())
    if not segment or not event_id:
        return None, {"error": "no mapping/event"}
    url = ESPN_SUMMARY.format(sport=segment[0], league=segment[1]) + f"?event={event_id}"
    data, prov = fetch_json(url)
    prov["tier"] = "B"; prov["provider"] = "ESPN game summary (boxscore)"
    return data, prov


def _parse_minutes(v: Any) -> float:
    s = str(v or "")
    if ":" in s:
        m, sec = s.split(":", 1)
        try:
            return float(m) + float(sec) / 60.0
        except ValueError:
            return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse_summary_player_lines(payload: dict) -> dict[str, dict]:
    """{athlete_displayName: {MIN, PTS, REB, AST, date}} from a boxscore.

    ESPN summary shape: boxscore.players[].statistics[].athletes[] with
    stats[] aligned to labels[] (e.g. ["MIN","PTS","REB","AST",...]).
    """
    out: dict[str, dict] = {}
    game_date = ""
    try:
        game_date = (payload.get("header", {}).get("competitions", [{}])[0].get("date") or "")[:10]
    except Exception:
        pass
    players = (((payload or {}).get("boxscore") or {}).get("players") or [])
    for team_block in players:
        for stat_block in team_block.get("statistics") or []:
            labels = stat_block.get("labels") or []
            for ath in stat_block.get("athletes") or []:
                name = ((ath.get("athlete") or {}).get("displayName"))
                if not name:
                    continue
                vals = dict(zip(labels, ath.get("stats") or []))
                def num(k, default=0.0):
                    try:
                        return float(str(vals.get(k, "")).replace(",", ""))
                    except ValueError:
                        return default
                out[name] = {
                    "MIN": _parse_minutes(vals.get("MIN")),
                    "PTS": num("PTS"), "REB": num("REB"), "AST": num("AST"),
                    "athlete_id": str((ath.get("athlete") or {}).get("id", "")),
                    "date": game_date}
    return out


def load_arena_coords(path: Path) -> dict[str, tuple[float, float]]:
    path = Path(path)
    out = {}
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                out[row["team"]] = (float(row["lat"]), float(row["lon"]))
            except Exception:
                continue
    return out


# ---------------------------------------------------------------------------
# News context for >=$0.10 jumps (Tier C — context links only)
# ---------------------------------------------------------------------------
def google_news_search_url(query: str) -> str:
    """A working search URL the reader can open to find coverage of a jump."""
    return "https://news.google.com/search?q=" + urllib.parse.quote(query)


def fetch_news_rss(query: str, timeout_s: float = 15.0) -> tuple[list[dict], dict]:
    import urllib.parse as up

    url = ("https://news.google.com/rss/search?q=" + up.quote(query) +
           "&hl=en-US&gl=US&ceid=US:en")
    body, prov = _fetch(url, timeout_s=timeout_s)
    prov["tier"] = "C"; prov["provider"] = "Google News RSS (context only)"
    if body is None:
        return [], prov
    text = body.decode("utf-8", "replace")
    items = []
    for m in re.finditer(r"<item>(.*?)</item>", text, re.S):
        block = m.group(1)
        title = re.search(r"<title>(.*?)</title>", block, re.S)
        link = re.search(r"<link>(.*?)</link>", block, re.S)
        pub = re.search(r"<pubDate>(.*?)</pubDate>", block, re.S)
        def clean(s):
            return re.sub(r"<!\[CDATA\[|\]\]>", "", s).strip() if s else None
        items.append({"title": clean(title.group(1)) if title else None,
                      "link": clean(link.group(1)) if link else None,
                      "published": clean(pub.group(1)) if pub else None})
    return items[:5], prov


def parse_espn_scoreboard_games(payload: dict, sport: str) -> list[dict]:
    """Parse ESPN `/scoreboard` JSON into normalized game + linescore rows
    across NBA, NFL, NCAAF, NCAAMB, and NCAWB (labeled Tier B)."""
    out: list[dict] = []
    league_label = {
        "NBA": "NBA", "NFL": "NFL", "NCAAF": "NCAA-FB",
        "NCAAMB": "NCAA-MB", "NCAWB": "NCAA-WB",
    }.get(sport.upper(), sport.upper())
    for ev in (payload or {}).get("events") or []:
        comp = (ev.get("competitions") or [{}])[0]
        comps = comp.get("competitors") or []
        if len(comps) < 2:
            continue
        home = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
        away = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
        st_type = ((comp.get("status") or {}).get("type")
                   or (ev.get("status") or {}).get("type") or {})
        completed = bool(st_type.get("completed"))
        state = str(st_type.get("state") or "").lower()
        status = "final" if completed else ("in_progress" if state == "in" else "scheduled")

        def _num_score(c):
            try:
                v = c.get("score")
                return int(float(v)) if v not in (None, "") else None
            except (TypeError, ValueError):
                return None

        def _quarters(c):
            qs = []
            for ls in (c.get("linescores") or []):
                try:
                    qs.append(int(float(ls.get("value") if ls.get("value") is not None else ls.get("displayValue"))))
                except (TypeError, ValueError):
                    pass
            return qs

        hs, as_ = _num_score(home), _num_score(away)
        qh, qa = _quarters(home), _quarters(away)
        q4_h = qh[:4] if len(qh) >= 4 else [None, None, None, None]
        q4_a = qa[:4] if len(qa) >= 4 else [None, None, None, None]
        # Regulation/total consistency check against reported final
        q_ok = (completed and hs is not None and as_ is not None
                and len(qh) >= 4 and len(qa) >= 4
                and sum(qh) == hs and sum(qa) == as_)
        ht = home.get("team") or {}
        at = away.get("team") or {}
        out.append({
            "event_id": str(ev.get("id") or ""),
            "game_id": f"ESPN-{sport.upper()}-{ev.get('id')}",
            "league": league_label,
            "date": (ev.get("date") or "")[:10],
            "tip_time": ev.get("date"),
            "home_team": ht.get("displayName") or ht.get("shortDisplayName") or "",
            "away_team": at.get("displayName") or at.get("shortDisplayName") or "",
            "home_abbrev": ht.get("abbreviation") or "",
            "away_abbrev": at.get("abbreviation") or "",
            "home_score": hs,
            "away_score": as_,
            "q1_home": q4_h[0], "q2_home": q4_h[1], "q3_home": q4_h[2], "q4_home": q4_h[3],
            "q1_away": q4_a[0], "q2_away": q4_a[1], "q3_away": q4_a[2], "q4_away": q4_a[3],
            "status": status,
            "quarter_consistent": q_ok,
            "source": "site.api.espn.com (Tier B)",
        })
    return out


def parse_espn_boxscore_logs(payload: dict, sport: str) -> list[dict]:
    """Extract normalized per-player game stat logs from ESPN `/summary?event=...`
    for basketball (PTS, REB, AST, 3PM, MIN) and football (PASS_YDS, RUSH_YDS,
    REC_YDS, REC, TD)."""
    comp = ((payload or {}).get("header") or {}).get("competitions", [{}])[0]
    event_id = str(((payload or {}).get("header") or {}).get("id") or comp.get("id") or "")
    game_date = (comp.get("date") or "")[:10]
    league_label = {
        "NBA": "NBA", "NFL": "NFL", "NCAAF": "NCAA-FB",
        "NCAAMB": "NCAA-MB", "NCAWB": "NCAA-WB",
    }.get(sport.upper(), sport.upper())
    by_player: dict[tuple[str, str], dict] = {}
    for team_block in (((payload or {}).get("boxscore") or {}).get("players") or []):
        team_info = team_block.get("team") or {}
        team_abbr = team_info.get("abbreviation") or team_info.get("displayName") or ""
        for stat_block in team_block.get("statistics") or []:
            cat_name = str(stat_block.get("name") or "").lower()
            labels = [str(l).upper() for l in (stat_block.get("labels") or [])]
            for ath in stat_block.get("athletes") or []:
                info = ath.get("athlete") or {}
                pid = str(info.get("id") or "")
                pname = info.get("displayName")
                if not pname:
                    continue
                vals = dict(zip(labels, ath.get("stats") or []))
                rec = by_player.setdefault((team_abbr, pid or pname), {
                    "game_id": f"ESPN-{sport.upper()}-{event_id}" if event_id else "",
                    "date": game_date, "league": league_label,
                    "team": team_abbr, "player_id": pid or pname, "name": pname,
                    "MIN": None, "PTS": None, "REB": None, "AST": None, "3PM": None,
                    "PASS_YDS": None, "RUSH_YDS": None, "REC_YDS": None, "REC": None, "TD": 0.0,
                })

                def _f(k):
                    v = vals.get(k)
                    if v in (None, "", "--"):
                        return None
                    try:
                        return float(str(v).replace(",", ""))
                    except ValueError:
                        return None

                if sport.upper() in ("NBA", "NCAAMB", "NCAWB"):
                    if "MIN" in vals:
                        rec["MIN"] = _parse_minutes(vals.get("MIN"))
                    for k in ("PTS", "REB", "AST"):
                        fv = _f(k)
                        if fv is not None:
                            rec[k] = fv
                    tp = vals.get("3PT") or ""
                    if "-" in str(tp):
                        try:
                            rec["3PM"] = float(str(tp).split("-", 1)[0])
                        except ValueError:
                            pass
                else:
                    yds = _f("YDS")
                    td = _f("TD") or 0.0
                    if cat_name == "passing" or "C/ATT" in vals:
                        rec["PASS_YDS"] = yds if yds is not None else rec["PASS_YDS"]
                    elif cat_name == "rushing" or "CAR" in vals:
                        rec["RUSH_YDS"] = yds if yds is not None else rec["RUSH_YDS"]
                        rec["TD"] = (rec["TD"] or 0.0) + td
                    elif cat_name == "receiving" or "REC" in vals:
                        rec["REC_YDS"] = yds if yds is not None else rec["REC_YDS"]
                        r_cnt = _f("REC")
                        if r_cnt is not None:
                            rec["REC"] = r_cnt
                        rec["TD"] = (rec["TD"] or 0.0) + td
    return list(by_player.values())
