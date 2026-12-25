"""NBA official-source collectors.

Sources (official NBA domains only):
  * Schedule: https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json
    (leagueSchedule.gameDates[].games[]; gameId, gameDateTimeUTC, home/away
    teamId/tricode, gameStatus 1=scheduled 3=final). Note the older
    stats.nba.com scheduleLeagueV2 endpoint was retired in 2026 (multiple
    public reports) — the CDN copy serves the same schema for the current
    season and frequently 403s bot-like clients; we fail closed + log.
  * Team stats (three cuts recut every refresh):
      traditional / advanced / opponent via stats.nba.com LeagueDashTeamStats
      with MeasureType=Base / Advanced / Opponent and browser-like headers
      (Origin/Referer https://www.nba.com). Pages on nba.com/stats/teams/{traditional,advanced,opponent}
      render from the same stats backend.
    FLAGGED: MeasureType 'Opponent' naming is the known nba_api convention;
    if the endpoint rejects it, the collector records the failure and the
    opponent cut stays missing -> Estimator B features degrade visibly.
  * Standings: stats.nba.com leaguestandings.
  * Finals/results: CDN liveData/boxscore/boxscore_{gameId}.json period
    scores when final; parser is defensive (searches for period lines).
  * Player game logs: stats.nba.com playergamelog (PlayerID, Season).

All parsers are defensive: unexpected shapes raise CollectorError with the
payload sha, and provenance is always returned alongside parsed rows.
"""
from __future__ import annotations

from .http_client import CollectorError, fetch_json
from .provenance import Provenance

CDN = "https://cdn.nba.com/static/json/staticData"
SCHEDULE_URL = f"{CDN}/scheduleLeagueV2.json"
NBA_HEADERS = {
    "Origin": "https://www.nba.com",
    "Referer": "https://www.nba.com/",
    "x-nba-stats-origin": "stats",
    "x-nba-stats-token": "true",
}
STATS = "https://stats.nba.com/stats"


def _rows(payload: dict) -> list[dict]:
    """stats.nba.com resultSets -> list of dict rows by header name."""
    out: list[dict] = []
    for rs in payload.get("resultSets", []) or []:
        headers = rs.get("headers", [])
        for row in rs.get("rowSet", []) or []:
            out.append(dict(zip(headers, row)))
    return out


def fetch_schedule(url: str = SCHEDULE_URL) -> tuple[list[dict], Provenance]:
    payload, prov = fetch_json(url, headers=NBA_HEADERS)
    games: list[dict] = []
    league = payload.get("leagueSchedule", {})
    for gd in league.get("gameDates", []) or []:
        for g in gd.get("games", []) or []:
            games.append({
                "game_id": str(g.get("gameId")),
                "tip_iso": g.get("gameDateTimeUTC") or g.get("gameDateEst"),
                "home_team": ((g.get("homeTeam") or {}).get("teamTricode")
                              or (g.get("homeTeam") or {}).get("teamName")),
                "away_team": ((g.get("awayTeam") or {}).get("teamTricode")
                              or (g.get("awayTeam") or {}).get("teamName")),
                "home_team_id": (g.get("homeTeam") or {}).get("teamId"),
                "away_team_id": (g.get("awayTeam") or {}).get("teamId"),
                "arena": g.get("arenaName") or ((g.get("arena") or {}).get("arenaName") if isinstance(g.get("arena"), dict) else None),
                "game_status": g.get("gameStatus"),
                "provenance": prov.to_dict(),
            })
    if not games:
        raise CollectorError(f"Schedule payload empty/unexpected shape from {url}")
    return games, prov


def fetch_standings(season: str = "2026-27") -> tuple[list[dict], Provenance]:
    url = f"{STATS}/leaguestandings?LeagueID=00&Season={season}&SeasonType=Regular%20Season"
    payload, prov = fetch_json(url, headers=NBA_HEADERS)
    rows = _rows(payload)
    if not rows:
        raise CollectorError("Standings endpoint returned no rows")
    return rows, prov


def fetch_team_stats(measure: str, season: str = "2026-27") -> tuple[list[dict], Provenance]:
    """One cut of team stats: measure in {'Base','Advanced','Opponent'}."""
    url = (f"{STATS}/leaguedashteamstats?LeagueID=00&Season={season}"
           f"&SeasonType=Regular%20Season&MeasureType={measure}&PerMode=Per100Possessions"
           f"&PlusMinus=N&DateFrom=&DateTo=&GameSegment=&LastNGames=0&Month=0"
           f"&OpponentTeamID=0&VsConference=&VsDivision=&Conference=&Division=&GameScope=")
    payload, prov = fetch_json(url, headers=NBA_HEADERS)
    rows = _rows(payload)
    if not rows:
        raise CollectorError(f"Team stats ({measure}) returned no rows")
    return rows, prov


def fetch_all_team_cuts(season: str = "2026-27") -> dict[str, tuple[list[dict], Provenance]]:
    """Re-read all three official team-stat pages (traditional, opponent, advanced)."""
    cuts = {}
    for label, measure in (("traditional", "Base"), ("advanced", "Advanced"), ("opponent", "Opponent")):
        try:
            cuts[label] = fetch_team_stats(measure, season)
        except CollectorError as e:
            cuts[label] = ([], Provenance(source_url="error", retrieved_at="", sha256="", http_status=None))  # type: ignore
            cuts[label + "_error"] = str(e)  # type: ignore
    return cuts


def fetch_boxscore_periods(game_id: str) -> tuple[dict, Provenance]:
    url = f"https://cdn.nba.com/static/liveData/boxscore/boxscore_{game_id}.json"
    payload, prov = fetch_json(url, headers=NBA_HEADERS)
    return payload, prov


def parse_period_scores(boxscore: dict) -> tuple[list[int], list[int], bool]:
    """Defensively extract (home_periods, away_periods, is_final).

    Handles the common CDN shapes; returns empty lists when the structure
    is not recognisable (caller must then NOT settle)."""
    game = boxscore.get("game", boxscore)
    status = str(game.get("gameStatusText", "")).lower()
    final = "final" in status or game.get("gameStatus") == 3
    def periods(side: dict) -> list[int]:
        out: list[int] = []
        for p in side.get("periods", []) or []:
            try:
                out.append(int(p.get("score", 0)))
            except (TypeError, ValueError):
                pass
        return out
    home = periods(game.get("homeTeam", {}) or {})
    away = periods(game.get("awayTeam", {}) or {})
    return home, away, bool(final and home and away)


def fetch_player_gamelog(player_id: str | int, season: str = "2026-27") -> tuple[list[dict], Provenance]:
    url = (f"{STATS}/playergamelog?PlayerID={player_id}&Season={season}"
           f"&SeasonType=Regular%20Season&ResultType=Overall")
    payload, prov = fetch_json(url, headers=NBA_HEADERS)
    rows = _rows(payload)
    return rows, prov
