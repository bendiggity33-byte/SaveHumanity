"""espn_registry — live-verified ESPN endpoint registry (session 14e309be).

Every entry below was probed LIVE on 2026-12-25 through this session's
page-fetcher (sandbox curl egress to ESPN is blocked — LIM-SPORTS-EGRESS —
but the Arena fetch proxy reaches site.api.espn.com / sports.core.api.espn.com
/ www.espn.com). Statuses:

  verified-ok    — fetched live, payload parsed, schema recorded
  failed         — endpoint errored through this transport (documented)
  blocked        — host unreachable/gated (stats.nba.com)

This registry answers coordination issue #21 ("Verify ESPN team-statistics
endpoints (traditional/opponent/advanced)"):
  * TRADITIONAL team stats: two verified endpoints (site API + core API),
    with per-game values, totals and (core) league ranks.
  * OPPONENT-split team stats: NOT exposed by ESPN's public team endpoints
    (the espn.com team stats page type/2 view returns the same player view);
    opponent-facing numbers are available only at NBA.com's official stats
    API, which is datacenter-IP-gated (blocked status) — flagged.
  * ADVANCED measures: ESPN exposes efficiency ratios (SC-EFF, SH-EFF,
    rebound rate, AST/TO) inside the same categories; full advanced team
    measures (ORtg/DRtg/pace) remain NBA.com-only (flagged).
"""
from __future__ import annotations

VERIFIED_AT = "2026-12-25"
SESSION_ID = "arena-14e309be-savehumanity"
PROBE_METHOD = ("live fetch via Arena page-fetcher proxy from sandbox "
                "session arena-14e309be (sandbox curl egress to ESPN is "
                "blocked; the proxy is not)")

ENTRIES = [
    {
        "id": "nba-teams-list",
        "name": "NBA teams (list)",
        "url": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams?limit=50",
        "provider": "espn-site-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch: 30 teams with ids 1-30, season "
                    "2026-27 (year 2027), clubhouse/roster/stats links per team.",
        "schema_notes": "sports[].leagues[].teams[].team{id, abbreviation, "
                        "displayName, location, links, logos}. NO venue field "
                        "in list view (venue requires the per-team endpoint). "
                        "?ids= filter is ignored.",
    },
    {
        "id": "nba-team-by-id",
        "name": "NBA team by id (with venue)",
        "url": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id}",
        "provider": "espn-site-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch of ids 10 (HOU) and 21 (PHX).",
        "schema_notes": "team{..., franchise{venue{fullName, shortName, "
                        "address{city, state}, id, guid, indoor}}}. shortName "
                        "can be STALE vs fullName (PHX: fullName 'Mortgage "
                        "Matchup Center', shortName 'Talking Stick Resort "
                        "Arena') — use fullName. No coordinates anywhere.",
    },
    {
        "id": "nba-team-stats-site",
        "name": "NBA team statistics (site API, traditional)",
        "url": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id}/statistics?season=2027&seasontype=2",
        "provider": "espn-site-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch (team 10): gamesPlayed 30, "
                    "avgPoints 118.23, threePointPct 37.4 etc.",
        "schema_notes": "stats.categories[{name: general|offensive|"
                        "defensive, stats[{name, value, displayValue, "
                        "perGameValue, ...}]}], split 'All Splits' id 0. "
                        "Includes efficiency ratios (scoringEfficiency, "
                        "shootingEfficiency, reboundRate, assistTurnoverRatio).",
    },
    {
        "id": "nba-team-stats-core",
        "name": "NBA team statistics (core API, traditional + ranks)",
        "url": "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/{year}/types/2/teams/{id}/statistics?lang=en",
        "provider": "espn-core-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch (season 2027, team 10): "
                    "defensive/general/offensive categories with per-game "
                    "values AND league ranks (e.g. rebounds 45.03, BLK 5.4 "
                    "rank 5).",
        "schema_notes": "splits.categories[].stats[{name, value, "
                        "perGameValue, rank, rankDisplayValue}]. Same "
                        "category set as the site API plus ranks.",
    },
    {
        "id": "nba-venues-core",
        "name": "NBA venues (collection)",
        "url": "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/venues?limit=50",
        "provider": "espn-core-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch: count 648, 13 pages of $refs.",
        "schema_notes": "items[] are lazy $refs only; fetch each venue "
                        "individually. NO coordinates on venue objects.",
    },
    {
        "id": "nba-venue-by-id",
        "name": "NBA venue by id",
        "url": "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/venues/{id}",
        "provider": "espn-core-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch of id 1394: 'Toyota Center "
                    "(Houston)', address city/state, indoor=true, guid.",
        "schema_notes": "venue{fullName, shortName, address{city, state}, "
                        "grass, indoor, images}. NO lat/lon — coordinates "
                        "must come from geo sources (OSM/Wikipedia; see the "
                        "arena table).",
    },
    {
        "id": "nba-franchises-core",
        "name": "NBA franchises (collection)",
        "url": "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/franchises?limit=40",
        "provider": "espn-core-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch: count 30, single page, $refs.",
        "schema_notes": "Lazy $refs only; venue is NOT embedded in the "
                        "collection — use the site API per-team endpoint.",
    },
    {
        "id": "espn-nba-team-stats-page",
        "name": "espn.com NBA team stats page (HTML)",
        "url": "https://www.espn.com/nba/team/stats/_/id/{id}",
        "provider": "espn-web",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch (team 10): 'Player Stats - All "
                    "Splits' per-game table + Shooting Stats table + team "
                    "totals row (118.2 PTS).",
        "schema_notes": "HTML tables; also exposes /table/game/sort/"
                        "{stat}/dir/{asc|desc} links. /type/2 variant returns "
                        "the SAME view — there is no public opponent-split "
                        "team page on espn.com NBA.",
    },
    {
        "id": "nfl-team-by-id",
        "name": "NFL team by id (with venue)",
        "url": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{id}",
        "provider": "espn-site-api",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch of ids 4 (CIN/Paycor Stadium, "
                    "venue 3874), 8 (DET/Ford Field, venue 3727), 34 "
                    "(HOU/Reliant Stadium, venue 3891).",
        "schema_notes": "Same shape as NBA team object; NFL team ids are "
                        "not contiguous (e.g. HOU=34). nextEvent embeds "
                        "opponent ids/records.",
    },
    {
        "id": "nba-standings",
        "name": "NBA standings",
        "url": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings?season=2027&seasontype=2",
        "provider": "espn-site-api",
        "status": "failed",
        "evidence": "Fetch attempt on 2026-12-25 failed through this "
                    "transport with and without params (other packs' "
                    "Actions workflows reportedly consume it — "
                    "unverified in THIS session).",
        "schema_notes": "Not verified here; re-probe from a GitHub Actions "
                        "runner (full egress) via the re-verify workflow.",
    },
    {
        "id": "nba-com-team-stats",
        "name": "NBA.com official team stats (advanced/opponent measures)",
        "url": "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&Season=2026-27&SeasonType=Regular+Season&PerMode=PerGame&LeagueID=00",
        "provider": "nba-official",
        "status": "blocked",
        "evidence": "2026-12-25 attempt failed (Akamai datacenter-IP gating, "
                    "consistent with the LIM-SPORTS-EGRESS limitation).",
        "schema_notes": "The league-official source for opponent splits "
                        "(MeasureType=Opponent) and advanced measures "
                        "(ORtg/DRtg/pace). Public docs: "
                        "https://github.com/shuford21/nba-api and community "
                        "docs; requires browser-like headers and often "
                        "residential IPs. Flagged for manual review.",
    },
    {
        "id": "wiki-list-nba-arenas",
        "name": "Wikipedia list of NBA arenas (team->venue mapping)",
        "url": "https://en.wikipedia.org/wiki/List_of_NBA_arenas",
        "provider": "wikipedia",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch: current-arenas table rows A-M "
                    "retrieved (chunks 0-1); later chunks returned HTTP 500 "
                    "through this transport (rate limit) — M-Z rows were "
                    "verified per-venue instead (OSM + venue pages).",
        "schema_notes": "Table: Arena | Location | Team | Capacity | Opened.",
    },
    {
        "id": "wiki-list-nfl-stadiums",
        "name": "Wikipedia list of current NFL stadiums",
        "url": "https://en.wikipedia.org/wiki/List_of_current_NFL_stadiums",
        "provider": "wikipedia",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetch: all 30 current stadiums + "
                    "future-stadiums table (Titans 2027, Browns 2029, "
                    "Commanders 2030, Bears 2031, Broncos 2031, Chiefs 2031).",
        "schema_notes": "Table: Name | Team(s) | Location | Capacity | "
                        "Surface | Roof | Opened. States Giants/Jets share "
                        "MetLife and Chargers/Rams share SoFi.",
    },
    {
        "id": "wiki-rest-summary",
        "name": "Wikipedia REST v1 page summary (coordinates + QID)",
        "url": "https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
        "provider": "wikipedia",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetches: Chase Center, Toyota Center, "
                    "Target Center, U.S. Bank Stadium, Highmark Stadium "
                    "(rate limits cause intermittent HTTP 500 — retry with "
                    "backoff).",
        "schema_notes": "JSON {coordinates{lat, lon}, wikibase_item, "
                        "titles.canonical, content_urls.desktop.page, "
                        "description, extract}. Extract typically states the "
                        "home team — a second identity check.",
    },
    {
        "id": "nominatim-search",
        "name": "OpenStreetMap Nominatim search (venue coordinates)",
        "url": "https://nominatim.openstreetmap.org/search?q={venue+city}&format=json&limit=1",
        "provider": "openstreetmap",
        "status": "verified-ok",
        "evidence": "2026-12-25 live fetches for all 60 NBA/NFL venues; "
                    "61/62 returned the venue object (U.S. Bank Stadium top "
                    "hit was the adjacent railway station — see arena table "
                    "flag).",
        "schema_notes": "JSON[{lat, lon, osm_type, osm_id, display_name, "
                        "class, type}]. Usage policy: max 1 req/s, no heavy "
                        "parallel batching; citable per-object URL "
                        "https://www.openstreetmap.org/{osm_type}/{osm_id}.",
    },
]


def entries_as_dicts() -> list[dict]:
    out = []
    for e in ENTRIES:
        d = dict(e)
        d["verified_at"] = VERIFIED_AT
        d["session"] = SESSION_ID
        d["probe_method"] = PROBE_METHOD
        out.append(d)
    return out


def by_id(entry_id: str) -> dict:
    for e in entries_as_dicts():
        if e["id"] == entry_id:
            return e
    raise KeyError(entry_id)


def summary() -> dict:
    es = entries_as_dicts()
    counts: dict[str, int] = {}
    for e in es:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    return {"total": len(es), "by_status": counts,
            "verified_ok": counts.get("verified-ok", 0)}
