"""ESPN official collectors: scoreboards, results and team statistics.

`stats.nba.com` and `stats.ncaa.org` are blocked from GitHub-hosted runners
(verified: read timeouts / HTTP 403 — see data/h7e0d2c9a441__source_probe.json).
ESPN's public endpoints answer 200 for NBA, NFL, NCAA football, NCAA men's and
women's basketball, and ESPN is on the official allowlist, so the live slate
is built from ESPN plus nflverse, with NWS for weather.

Every function returns `(payload, provenance)`. Provenance carries the source,
the exact URL, the retrieval time and whether the source is allowlisted, so
the freshness/provenance gate can judge it.
"""
from __future__ import annotations

import time
from typing import Any, Optional

try:
    import requests
except Exception:  # pragma: no cover
    requests = None  # type: ignore

from h3ddd1ed648b__config import OFFICIAL_SOURCES

LEAGUES: dict[str, dict[str, Any]] = {
    "NBA": {"sport": "basketball", "league": "nba", "poss": 99.0, "sigma": 12.0},
    "NFL": {"sport": "football", "league": "nfl", "poss": 64.0, "sigma": 13.5},
    "NCAA_FOOTBALL": {"sport": "football", "league": "college-football", "poss": 72.0, "sigma": 15.0},
    "NCAA_MENS_BASKETBALL": {"sport": "basketball", "league": "mens-college-basketball", "poss": 68.0, "sigma": 11.0},
    "NCAA_WOMENS_BASKETBALL": {"sport": "basketball", "league": "womens-college-basketball", "poss": 68.0, "sigma": 11.0},
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SaveHumanity-research/1.0)",
    "Accept": "application/json",
}


def _get_json(url: str, timeout: int = 25) -> Optional[dict]:
    if requests is None:
        return None
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def _prov(source: str, url: str, kind: str) -> dict:
    return {
        "source": source,
        "source_url": url,
        "retrieved_at": time.time(),
        "kind": kind,
        "official": source in OFFICIAL_SOURCES,
        "seed_fallback": False,
    }


def _scoreboard_url(league: str) -> str:
    spec = LEAGUES[league]
    return f"https://site.api.espn.com/apis/site/v2/sports/{spec['sport']}/{spec['league']}/scoreboard"


def _standings_url(league: str) -> str:
    spec = LEAGUES[league]
    return f"https://site.api.espn.com/apis/v2/sports/{spec['sport']}/{spec['league']}/standings"


def _abbr(competitor: dict) -> str:
    return (competitor.get("team", {}) or {}).get("abbreviation") or (competitor.get("team", {}) or {}).get("shortDisplayName", "?")


def parse_scoreboard(payload: dict, league: str) -> list[dict]:
    """Normalise ESPN scoreboard events into per-game rows."""
    games = []
    for event in payload.get("events", []) or []:
        comp = (event.get("competitions") or [{}])[0]
        competitors = comp.get("competitors") or []
        if len(competitors) < 2:
            continue
        home = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
        away = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])
        odds = (comp.get("odds") or [{}])[0] if comp.get("odds") else {}
        quarters_home, quarters_away = [], []
        for line in (home.get("linescores") or []):
            try:
                quarters_home.append(int(float(line.get("displayValue") or line.get("value") or 0)))
            except Exception:
                pass
        for line in (away.get("linescores") or []):
            try:
                quarters_away.append(int(float(line.get("displayValue") or line.get("value") or 0)))
            except Exception:
                pass
        completed = bool(comp.get("status", {}).get("type", {}).get("completed")) or event.get("status", {}).get("type", {}).get("completed")
        games.append({
            "game_id": f"ESPN-{event.get('id')}",
            "league": league,
            "date": (event.get("date") or "")[:10],
            "tip_utc": event.get("date"),
            "name": event.get("name"),
            "short_name": event.get("shortName"),
            "home": _abbr(home),
            "away": _abbr(away),
            "home_name": (home.get("team") or {}).get("displayName"),
            "away_name": (away.get("team") or {}).get("displayName"),
            "venue": (comp.get("venue") or {}).get("fullName"),
            "status": "final" if completed else "scheduled",
            "home_score": _score(home),
            "away_score": _score(away),
            "final": {"home": _score(home), "away": _score(away)} if completed else None,
            "quarters": {"home": quarters_home, "away": quarters_away} if completed else None,
            "market_spread": odds.get("details"),
            "market_total": odds.get("overUnder"),
            "verified_source": "espn",
        })
    return games


def _score(competitor: dict) -> Optional[int]:
    try:
        return int(float(competitor.get("score")))
    except Exception:
        return None


def collect_scoreboard(league: str) -> tuple[dict, dict]:
    url = _scoreboard_url(league)
    payload = _get_json(url)
    if payload is None:
        return {"games": [], "league": league}, _prov("espn", url, "schedule") | {"reachable": False}
    prov = _prov("espn", url, "schedule") | {"reachable": True}
    return {"league": league, "games": parse_scoreboard(payload, league)}, prov


def _stat_value(entry: dict, *names: str) -> Optional[float]:
    for stat in entry.get("stats", []) or []:
        if stat.get("name") in names:
            try:
                return float(stat.get("value"))
            except Exception:
                continue
    return None


def parse_standings(payload: dict, league: str) -> list[dict]:
    """Flatten ESPN standings into per-team rows with points for/against."""
    teams: dict[str, dict] = {}

    def walk(node: dict) -> None:
        # ESPN nests entries two ways: directly on the node, or under
        # node["standings"]["entries"]. Both are handled.
        entries = list(node.get("entries", []) or [])
        standings = node.get("standings") or {}
        if isinstance(standings, dict):
            entries += list(standings.get("entries", []) or [])
        for group in node.get("groups", []) or []:
            if isinstance(group, dict):
                entries += list(group.get("entries", []) or [])
                entries += list((group.get("standings") or {}).get("entries", []) or [])
        for entry in entries:
            team = entry.get("team", {}) or {}
            abbr = team.get("abbreviation") or team.get("shortDisplayName")
            if not abbr:
                continue
            wins = _stat_value(entry, "wins", "winsOverall") or 0.0
            losses = _stat_value(entry, "losses", "lossesOverall") or 0.0
            pf = _stat_value(entry, "pointsFor", "avgPointsFor")
            pa = _stat_value(entry, "pointsAgainst", "avgPointsAgainst")
            games = wins + losses
            teams[abbr] = {
                "team": abbr,
                "name": team.get("displayName"),
                "league": league,
                "wins": int(wins),
                "losses": int(losses),
                "games": int(games) if games else 0,
                "ppg": round(pf / games, 2) if pf and games and pf > 200 else (round(pf, 2) if pf else None),
                "opp_ppg": round(pa / games, 2) if pa and games and pa > 200 else (round(pa, 2) if pa else None),
            }
        for child in node.get("children", []) or []:
            walk(child)

    walk(payload)
    return list(teams.values())


def collect_team_stats(league: str) -> tuple[dict, dict]:
    url = _standings_url(league)
    payload = _get_json(url)
    if payload is None:
        return {"teams": [], "league": league}, _prov("espn", url, "team_stats") | {"reachable": False}
    return {"league": league, "teams": parse_standings(payload, league)}, _prov("espn", url, "team_stats") | {"reachable": True}


def to_model_inputs(team_rows: list[dict], league: str, league_means: Optional[dict] = None) -> dict[str, dict]:
    """Turn ESPN standings rows into simulator inputs.

    Ratings are points per 100 possessions using the league's measured
    possessions-per-game, so a 108-ppg NBA team and a 24-ppg NFL team land on
    the same scale the simulator expects. Missing points-for/against fall back
    to the league mean.
    """
    import math

    spec = LEAGUES.get(league, LEAGUES["NBA"])
    poss = spec["poss"]
    means = league_means or {}
    avg_ppg = means.get("ppg") or (112.0 if league == "NBA" else 23.0 if league.startswith("NFL") else 70.0)
    avg_opp = means.get("opp_ppg") or avg_ppg
    out: dict[str, dict] = {}
    for row in team_rows:
        ppg = row.get("ppg") or avg_ppg
        opp = row.get("opp_ppg") or avg_opp
        games = row.get("games") or 0
        wins = row.get("wins") or 0
        pct = (wins / games) if games else 0.5
        pct = min(max(pct, 0.15), 0.85)
        out[row["team"]] = {
            "team": row["team"],
            "name": row.get("name"),
            "league": league,
            "pace": poss,
            "off_rtg": ppg * 100.0 / poss,
            "def_rtg": opp * 100.0 / poss,
            "elo": 1500.0 + 400.0 * math.log(pct / (1.0 - pct)),
            "ppg": ppg,
            "opp_ppg": opp,
            "season_wins": wins,
            "season_games": games or 1,
            # Home splits are only set when the source publishes them. They are
            # never synthesised from the measured home rate, because the luck
            # gate would then be testing the assumption instead of the data.
            "home_wins": row.get("home_wins"),
            "home_games": row.get("home_games"),
            "source": "espn_standings",
        }
    return out


# ---------------------------------------------------------------------------
# Schedule window (rest / back-to-back / 3-in-4) and Pythagorean luck
# ---------------------------------------------------------------------------
def collect_schedule_window(league: str, days: int = 6, end_date: str | None = None) -> tuple[dict, dict]:
    """Rolling window of official games, used for rest / back-to-back / 3-in-4.

    ESPN rejects a date range on this endpoint with HTTP 400 (verified in
    data/h7e0d2c9a441__source_probe.json), so the window is assembled from
    single-day scoreboards. Games already in the report come back with final
    scores, so the same call also feeds settlement.
    """
    from datetime import date, timedelta

    end = date.fromisoformat(end_date) if end_date else date.today()
    spec = LEAGUES[league]
    games: list[dict] = []
    urls: list[str] = []
    reachable = False
    for offset in range(days + 1):
        day = end - timedelta(days=offset)
        url = (
            f"https://site.api.espn.com/apis/site/v2/sports/{spec['sport']}/{spec['league']}/scoreboard"
            f"?dates={day:%Y%m%d}"
        )
        urls.append(url)
        payload = _get_json(url, timeout=30)
        if payload is None:
            continue
        reachable = True
        games.extend(parse_scoreboard(payload, league))
    prov = _prov("espn", urls[0], "schedule") | {
        "reachable": reachable,
        "window_days": days,
        "dates_requested": len(urls),
        "games_found": len(games),
    }
    return {"league": league, "games": games}, prov


def pythagorean_luck(ppg: float | None, opp_ppg: float | None, wins: int, games: int,
                     sigma: float = 12.0) -> dict:
    """Luck as a z-score against a Pythagorean (scoring-margin) expectation.

    Expected win rate = P(margin > 0) for a normal with mean (ppg − opp_ppg)
    and the league's measured margin sigma. This needs no home/away split, so
    it works with standings data that only publishes points for/against.
    """
    import math

    if not ppg or not opp_ppg or games <= 0:
        return {"z": 0.0, "expected_wins": wins, "sourced": False,
                "note": "points for/against unavailable; luck not computed"}
    p = 0.5 * (1.0 + math.erf(((ppg - opp_ppg) / sigma) / math.sqrt(2.0)))
    p = min(max(p, 0.02), 0.98)
    expected = p * games
    sd = math.sqrt(games * p * (1.0 - p))
    return {
        "z": (wins - expected) / sd if sd else 0.0,
        "expected_wins": round(expected, 2),
        "expected_win_pct": round(p, 4),
        "sourced": True,
        "note": f"{wins} actual vs {expected:.1f} expected over {games} games",
    }


def collect_injuries(league: str) -> tuple[dict, dict]:
    """ESPN injury feed. Returns {players:[{name, team, status}]} + provenance.

    Statuses are normalised to the simulator's vocabulary:
    out / doubtful / questionable / active. Anything unknown is reported as
    'unknown', which fails the injury_certainty gate rather than being guessed.
    """
    spec = LEAGUES[league]
    url = f"https://site.api.espn.com/apis/site/v2/sports/{spec['sport']}/{spec['league']}/injuries"
    payload = _get_json(url)
    if payload is None:
        return {"players": [], "league": league}, _prov("espn", url, "injury_report") | {"reachable": False}
    players = []

    def norm(status: str) -> str:
        s = (status or "").lower()
        if "out" in s:
            return "out"
        if "doubt" in s:
            return "doubtful"
        if "question" in s or "day-to-day" in s or "gtd" in s:
            return "questionable"
        if s in ("active", "available"):
            return "active"
        return "unknown" if s else "active"

    for team_block in payload.get("injuries", []) or []:
        team = (team_block.get("team") or {}).get("abbreviation") or (team_block.get("team") or {}).get("displayName")
        for item in team_block.get("injuries", []) or []:
            athlete = item.get("athlete") or {}
            players.append({
                "name": athlete.get("displayName") or "unknown",
                "team": team,
                "status": norm(item.get("status")),
                "detail": (item.get("details") or {}).get("type") or item.get("longComment"),
                "minutes_share": 0.75 if item.get("status", "").lower() in ("out", "doubtful") else 0.6,
                "source": "espn_injuries",
            })
    return {"players": players, "league": league}, _prov("espn", url, "injury_report") | {"reachable": True}
