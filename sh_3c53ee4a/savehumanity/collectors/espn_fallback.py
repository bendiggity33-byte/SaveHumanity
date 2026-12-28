"""ESPN scoreboard FALLBACK (non-league-official; projections only).

Context (Actions findings 2026-12-25): cdn.nba.com and official.nba.com
return HTTP 403 to GitHub-hosted runners. When the official NBA feed is
unreachable we fall back to ESPN's public scoreboard JSON so the slate
still has fixtures/finals for PROJECTION purposes. Provenance for these
rows is official=False: gate G1 (provenance) fails closed for betting and
settlement requires verified=True official rows — ESPN rows are written
with verified=False. This fallback never silently upgrades itself.

Endpoint (public site API, undocumented — FLAGGED unverified-stable):
  https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=YYYYMMDD
Shape: events[].{id, date, status.type.{completed,name}, competitions[].competitors[]
       [{homeAway, team.abbreviation, score, linescores[] (completed games only)}] }
Turn-13 probe verified linescores presence on runner-fetched payloads.
"""
from __future__ import annotations

from datetime import datetime, timezone

from .http_client import CollectorError, fetch_json
from .provenance import Provenance

ESPN_NBA_SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"


def parse_espn_scoreboard(payload: dict, prov: Provenance) -> tuple[list[dict], list[dict]]:
    """Return (games, finals). Finals carry verified=False (non-official)."""
    games: list[dict] = []
    finals: list[dict] = []
    prov_dict = {**prov.to_dict(), "official": False,
                 "note": "ESPN fallback (NBA official feed 403) — projections only, never settlement"}
    for ev in payload.get("events", []) or []:
        comps = ev.get("competitions") or [{}]
        competitors = comps[0].get("competitors", []) if comps else []
        home = next((c for c in competitors if c.get("homeAway") == "home"), {})
        away = next((c for c in competitors if c.get("homeAway") == "away"), {})
        def abbr(c):
            return ((c.get("team") or {}).get("abbreviation")
                    or (c.get("team") or {}).get("displayName"))
        def score(c):
            try:
                return int(c.get("score"))
            except (TypeError, ValueError):
                return None
        def periods(c):
            # Turn-13 runner probe (run 52240521409): completed-game
            # competitors carry linescores [{"value": 25.0}, ...] in the
            # scoreboard payload; upcoming games omit the key entirely.
            ls = c.get("linescores")
            if not isinstance(ls, list) or not ls:
                return []
            out = []
            for x in ls:
                v = x.get("value") if isinstance(x, dict) else x
                try:
                    out.append(int(float(v)))
                except (TypeError, ValueError):
                    return []  # partial periods would mislead; all-or-nothing
            return out
        stype = ((ev.get("status") or {}).get("type") or {})
        game = {
            "game_id": f"ESPN-{ev.get('id')}",
            "tip_iso": ev.get("date"),
            "home_team": abbr(home), "away_team": abbr(away),
            "game_status": 3 if stype.get("completed") else 1,
            "provenance": prov_dict,
        }
        games.append(game)
        hs, as_ = score(home), score(away)
        if stype.get("completed") and hs is not None and as_ is not None:
            finals.append({
                "game_id": game["game_id"], "league": "NBA",
                "date_iso": ev.get("date", ""),
                "home_team": game["home_team"], "away_team": game["away_team"],
                "home_score": hs, "away_score": as_,
                "home_periods": periods(home), "away_periods": periods(away),
                "verified": False,  # ESPN is not the official finals source
                "provenance": prov_dict,
            })
    return games, finals


def fetch_espn_day(when: datetime | None = None) -> tuple[list[dict], list[dict], Provenance]:
    when = when or datetime.now(timezone.utc)
    url = f"{ESPN_NBA_SCOREBOARD}?dates={when.strftime('%Y%m%d')}"
    payload, prov = fetch_json(url)
    games, finals = parse_espn_scoreboard(payload, prov)
    if not games and not finals:
        raise CollectorError(f"ESPN scoreboard empty for {url}")
    return games, finals, prov
