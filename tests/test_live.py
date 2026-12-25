# file-uid: bb4872deebefea28 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Live-enrichment unit tests (synthetic payloads mirroring official schemas).

No network: fetchers are injected fakes. These prove the parsing/matching/
provenance logic that GitHub Actions will exercise against the real endpoints.
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from savehumanity import ed25519_sign, live_slate, sports_data

ROOT = os.path.join(os.path.dirname(__file__), "..")
ARENAS = os.path.join(ROOT, "data", "arena_coordinates.csv")


def _stats_payload(headers, rows):
    return {"resultSets": [{"headers": headers, "rowSet": rows}]}


def test_key_normalization_escaped_newlines():
    pem = ("-----BEGIN PRIVATE KEY-----\\nMC4CAQAwBQYDK2VwBCIEI"
           "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\\n-----END PRIVATE KEY-----")
    t = ed25519_sign.normalize_key_text(pem)
    assert "\\n" not in t and "\n" in t
    seed = ed25519_sign.seed_from_pem(t)
    assert len(seed) == 32


def test_ratings_from_three_cuts():
    code_map = sports_data.team_code_map(ARENAS)
    assert code_map["boston celtics"] == "BOS"
    trad = sports_data._stats_rows(_stats_payload(["TEAM_NAME", "PTS", "GP"], [["Boston Celtics", 121.5, 40], ["New York Knicks", 118.0, 40]]))
    opp = sports_data._stats_rows(_stats_payload(["TEAM_NAME", "PTS", "GP"], [["Boston Celtics", 109.0, 40], ["New York Knicks", 112.0, 40]]))
    adv = sports_data._stats_rows(_stats_payload(["TEAM_NAME", "OFF_RATING", "DEF_RATING", "PACE", "GP"],
                                                 [["Boston Celtics", 122.0, 108.5, 99.5, 40], ["New York Knicks", 119.0, 111.0, 98.0, 40]]))
    ratings = sports_data.ratings_from_stat_cuts(trad, opp, adv, code_map)
    assert ratings["BOS"]["off_rating"] == 122.0 and ratings["BOS"]["def_rating"] == 108.5
    assert ratings["BOS"]["pace"] == 99.5 and ratings["BOS"]["games_played"] == 40
    assert ratings["NYK"]["def_rating"] == 111.0


def _schedule_payload():
    return {"leagueSchedule": {"gameDates": [{"gameDate": "2026-12-26", "games": [
        {"gameId": "0022600001", "gameStatus": 1, "gameDateTimeUTC": "2026-12-26T19:30:00Z",
         "homeTeam": {"teamTricode": "BOS", "teamName": "Boston Celtics"},
         "awayTeam": {"teamTricode": "NYK", "teamName": "New York Knicks"}},
        {"gameId": "0022600002", "gameStatus": 3, "gameDateTimeUTC": "2026-12-26T22:00:00Z",
         "homeTeam": {"teamTricode": "DAL", "teamName": "Dallas Mavericks"},
         "awayTeam": {"teamTricode": "LAL", "teamName": "Los Angeles Lakers"}},
    ]}]}}


def test_build_live_slate_matches_market_and_injury():
    ratings = {"BOS": {"off_rating": 122.0, "def_rating": 108.5, "pace": 99.5, "games_played": 40},
               "NYK": {"off_rating": 119.0, "def_rating": 111.0, "pace": 98.0, "games_played": 40}}
    markets = [{"ticker": "KXNBAGAME-26DEC26NYKBOS-BOS", "event_ticker": "KXNBAGAME-26DEC26NYKBOS",
                "subtitle": "New York Knicks at Boston Celtics", "yes_bid_dollars": "0.6100",
                "yes_ask_dollars": "0.6400", "volume_fp": "1250.00", "series_ticker": "KXNBAGAME"}]
    injuries = [{"player": "Tatum, Jayson", "team": "Boston Celtics", "status": "Questionable", "reason": "Ankle"}]
    slate, meta = live_slate.build_live_slate(
        schedule_payload=_schedule_payload(), ratings=ratings,
        standings={"BOS": {"wins": 30, "losses": 10, "games_played": 40}},
        injury_rows=injuries, kalshi_markets=markets)
    assert meta["games_built"] == 1  # final-status DAL/LAL game excluded
    g = slate["games"][0]
    assert g["event_key"] == "NBA|2026-12-26|NYK@BOS"
    assert g["market"]["home_price_usd"] == 0.61 and abs(g["market"]["spread_usd"] - 0.03) < 1e-9
    assert g["home"]["games_played"] == 40
    assert g["home"]["injuries"][0]["status"] == "Questionable"
    assert g["home"]["schedule_dates"] == ["2026-12-26"]


def test_build_live_slate_skips_unmatched_market():
    ratings = {"BOS": {"off_rating": 122.0, "def_rating": 108.5, "pace": 99.5, "games_played": 40},
               "NYK": {"off_rating": 119.0, "def_rating": 111.0, "pace": 98.0, "games_played": 40}}
    slate, meta = live_slate.build_live_slate(
        schedule_payload=_schedule_payload(), ratings=ratings, kalshi_markets=[])
    assert slate["games"] == [] and meta["skipped"]


def test_parse_official_finals_scoreboard():
    payload = {"resultSets": [
        {"headers": ["GAME_ID", "GAME_DATE", "HOME_TEAM_CODE", "AWAY_TEAM_CODE", "HOME_TEAM_NAME", "AWAY_TEAM_NAME", "GAME_STATUS_TEXT"],
         "rowSet": [["0022600001", "2026-12-25", "BOS", "NYK", "Boston Celtics", "New York Knicks", "Final"],
                    ["0022600002", "2026-12-25", "DAL", "LAL", "Dallas Mavericks", "Los Angeles Lakers", "1st Qtr"]]},
        {"headers": ["GAME_ID", "TEAM_CODE", "PTS", "PTS_QTR1", "PTS_QTR2", "PTS_QTR3", "PTS_QTR4"],
         "rowSet": [["0022600001", "BOS", 112, 30, 28, 27, 27],
                    ["0022600001", "NYK", 108, 26, 27, 28, 27],
                    ["0022600002", "DAL", 20, 20, 0, 0, 0],
                    ["0022600002", "LAL", 18, 18, 0, 0, 0]]},
    ]}
    rows = sports_data.parse_official_finals_scoreboard(payload)
    assert len(rows) == 1  # non-final excluded
    r = rows[0]
    assert r["home_score"] == 112 and r["event_key"] == "NBA|2026-12-25|NYK@BOS"
    assert sum(r["home_quarter_scores"]) == 112


def test_fetch_team_stats_all_requires_three_cuts():
    calls = []

    def fake_fetcher(url, source_class="OFFICIAL", timeout=25, headers=None):
        calls.append(url)
        if "MeasureType=Advanced" in url:
            p = _stats_payload(["TEAM_NAME", "OFF_RATING", "DEF_RATING", "PACE", "GP"],
                               [["Boston Celtics", 122.0, 108.5, 99.5, 40]])
        elif "MeasureType=Opponent" in url:
            p = _stats_payload(["TEAM_NAME", "PTS", "GP"], [["Boston Celtics", 109.0, 40]])
        else:
            p = _stats_payload(["TEAM_NAME", "PTS", "GP"], [["Boston Celtics", 121.5, 40]])
        return p, sports_data.envelope(url, source_class, json.dumps(p).encode(), 200)

    ratings, meta = sports_data.fetch_team_stats_all("2026-27", ARENAS, fetcher=fake_fetcher)
    assert len(calls) == 3 and meta["complete"] is True
    assert ratings["BOS"]["off_rating"] == 122.0


def test_parse_injury_rows_team_context():
    text = ("Boston Celtics\nTatum, Jayson | Questionable | Injury/Illness - Ankle\n"
            "New York Knicks\nBrunson, Jalen | Probable | Injury/Illness - Knee")
    rows = sports_data.parse_injury_rows(text)
    assert len(rows) == 2
    assert rows[0]["team"] == "Boston Celtics" and rows[0]["status"] == "Questionable"
    assert rows[1]["team"] == "New York Knicks"


def test_espn_standings_and_ratings():
    payload = {"children": [{"standings": {"entries": [
        {"team": {"abbreviation": "BOS", "displayName": "Boston Celtics"},
         "stats": [{"name": "wins", "value": 30}, {"name": "losses", "value": 10},
                   {"name": "pointsFor", "value": 4840}, {"name": "pointsAgainst", "value": 4360}]},
        {"team": {"abbreviation": "NYK", "displayName": "New York Knicks"},
         "stats": [{"name": "wins", "value": 28}, {"name": "losses", "value": 12},
                   {"name": "pointsFor", "value": 4720}, {"name": "pointsAgainst", "value": 4480}]},
    ]}}]}
    teams = sports_data.parse_espn_standings(payload)
    assert teams["BOS"]["games_played"] == 40 and teams["BOS"]["ppg"] == 121.0
    ratings = sports_data.espn_ratings_from_standings(teams)
    assert ratings["BOS"]["off_rating"] == 121.0 and ratings["BOS"]["pace"] == 100.0


def _espn_event(eid, date, home, away, hs, as_, final=False):
    def comp(code, name, ha, score, qs):
        return {"homeAway": ha, "team": {"abbreviation": code, "displayName": name},
                "score": str(score), "linescores": [{"displayValue": str(q)} for q in qs]}
    return {"id": eid, "date": date, "name": f"{away} at {home}",
            "status": {"type": {"completed": final}},
            "competitions": [{"status": {"type": {"completed": final}},
                              "competitors": [comp(home[0], home[1], "home", hs, [30, 28, 27, 27] if final else []),
                                              comp(away[0], away[1], "away", as_, [26, 27, 28, 27] if final else [])]}]}


def test_espn_scoreboard_transform_and_finals():
    payload = {"events": [
        _espn_event("1", "2026-12-26T00:00Z", ("BOS", "Boston Celtics"), ("NYK", "New York Knicks"), 0, 0),
        _espn_event("2", "2026-12-25T00:00Z", ("DAL", "Dallas Mavericks"), ("LAL", "Los Angeles Lakers"), 112, 108, final=True)]}
    games = sports_data.parse_espn_scoreboard(payload)
    assert len(games) == 2
    sched = sports_data.espn_games_to_schedule_payload(games)
    assert sched["leagueSchedule"]["gameDates"][0]["games"][0]["homeTeam"]["teamTricode"] == "BOS"
    rows = sports_data.espn_finals_to_rows(games)
    assert len(rows) == 1 and rows[0]["event_key"] == "NBA|2026-12-25|LAL@DAL"
    assert sum(rows[0]["home_quarter_scores"]) == 112 and rows[0]["home_score"] == 112


def test_espn_injury_rows_status_mapping():
    payload = {"injuries": [
        {"team": {"abbreviation": "BOS", "displayName": "Boston Celtics"},
         "injuries": [{"athlete": {"displayName": "Jayson Tatum"}, "status": "Day-To-Day", "type": "Ankle"},
                      {"athlete": {"displayName": "Kristaps Porzingis"}, "status": "Out", "type": "Calf"}]},
        {"team": {"abbreviation": "NYK", "displayName": "New York Knicks"},
         "injuries": [{"athlete": {"displayName": "Jalen Brunson"}, "status": "Probable", "type": "Knee"}]}]}
    rows = sports_data.parse_espn_injuries(payload)
    by_name = {r["player"]: r for r in rows}
    assert by_name["Jayson Tatum"]["status"] == "Questionable"
    assert by_name["Kristaps Porzingis"]["status"] == "Out"
    assert by_name["Jalen Brunson"]["team"] == "New York Knicks"


def test_nba_stats_headers_include_origin():
    assert sports_data._BROWSER_HEADERS["Origin"] == "https://www.nba.com"
    assert sports_data._BROWSER_HEADERS["x-nba-stats-token"] == "true"


def test_match_market_concatenated_ticker_and_mascot():
    markets = [
        {"ticker": "KXNBAGAME-26DEC26BOSNYK", "event_ticker": "KXNBAGAME-26DEC26BOSNYK",
         "subtitle": "", "yes_bid_dollars": "0.6100"},
        {"ticker": "KXNBAGAME-26DEC26LALGSW", "subtitle": "Lakers vs Warriors",
         "yes_bid_dollars": "0.4500"},
    ]
    m1 = live_slate.match_market("BOS", "NYK", "Boston Celtics", "New York Knicks", markets)
    assert m1 is not None and m1["ticker"].endswith("BOSNYK")
    m2 = live_slate.match_market("GSW", "LAL", "Golden State Warriors", "Los Angeles Lakers", markets)
    assert m2 is not None and m2["ticker"].endswith("LALGSW")
    assert live_slate.match_market("DAL", "MIA", "Dallas Mavericks", "Miami Heat", markets) is None
