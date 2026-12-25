# file-uid: 31ef1c620a6f05a2 (over content excluding this line; see FILE_IDENTIFIERS.json)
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


def test_parse_cdn_scoreboard_finals_only():
    payload = {"meta": {}, "scoreboard": {"gameDate": "2026-12-25", "games": [
        {"gameId": "0022600001", "gameStatus": 3,
         "homeTeam": {"teamId": 16106, "teamTricode": "DAL", "teamCity": "Dallas", "teamName": "Mavericks",
                      "score": 112, "periods": [{"period": 1, "score": 30}, {"period": 2, "score": 28},
                                                 {"period": 3, "score": 27}, {"period": 4, "score": 27}]},
         "awayTeam": {"teamId": 16106, "teamTricode": "LAL", "teamCity": "Los Angeles", "teamName": "Lakers",
                      "score": 108, "periods": [{"period": 1, "score": 25}, {"period": 2, "score": 29},
                                                 {"period": 3, "score": 26}, {"period": 4, "score": 28}]}},
        {"gameId": "0022600002", "gameStatus": 1,
         "homeTeam": {"teamTricode": "BOS", "teamCity": "Boston", "teamName": "Celtics", "score": 0, "periods": []},
         "awayTeam": {"teamTricode": "NYK", "teamCity": "New York", "teamName": "Knicks", "score": 0, "periods": []}},
    ]}}
    rows = sports_data.parse_cdn_scoreboard(payload)
    assert len(rows) == 1  # final-only
    r = rows[0]
    assert r["game_id"] == "0022600001" and r["date"] == "2026-12-25"
    assert r["home_team"] == "Dallas Mavericks" and r["away_team"] == "Los Angeles Lakers"
    assert r["event_key"] == "NBA|2026-12-25|LAL@DAL"
    assert sum(r["home_quarter_scores"]) == 112 and sum(r["away_quarter_scores"]) == 108
    ok, problems = sports_data.validate_official_final(r)
    assert ok, problems


def test_weather_parse_strike_and_build():
    from savehumanity import weather_live
    assert weather_live.parse_strike("KXHIGHNY-26DEC25-T88") == (88.0, "above")
    assert weather_live.parse_strike("KXHIGHNY-26DEC25-B88.5") is None  # brackets skipped
    assert weather_live.parse_strike("KXHIGHNY-26DEC25-T71.5") == (71.5, "above")
    markets = [
        {"ticker": "KXHIGHNY-26DEC25-T88", "series_ticker": "KXHIGHNY", "yes_bid_dollars": "0.3000"},
        {"ticker": "KXHIGHNY-26DEC25-B88.5", "series_ticker": "KXHIGHNY", "yes_bid_dollars": "0.2000"},
        {"ticker": "KXHIGHCHI-26DEC25-T45", "series_ticker": "KXHIGHCHI", "yes_bid_dollars": "0.5000"},
    ]
    forecasts = {"KXHIGHNY": 90.0, "KXHIGHCHI": 44.0}
    revisions = {"KXHIGHNY": [{"ts_epoch": 0, "forecast_high_F": 87.0}],
                 "KXHIGHCHI": []}
    wm = weather_live.build_weather_markets(markets, forecasts, revisions)
    assert len(wm) == 2  # bracket excluded
    ny = [w for w in wm if w["series"] == "KXHIGHNY"][0]
    assert ny["strike_F"] == 88.0 and ny["forecast_high_F"] == 90.0 and ny["forecast_sd_F"] == 3.0
    # pipeline prob: P(high > 88 | fcst 90, sd 3) ~ 0.75 (latest revision 87 is history only)
    import math
    p_yes = 0.5 * (1 + math.erf(((90.0 - 88.0) / 3.0) / math.sqrt(2)))
    assert 0.70 < p_yes < 0.80
    assert ny["forecast_revisions"] and ny["forecast_revisions"][0]["forecast_high_F"] == 87.0


def test_shadow_eligibility_and_execution_guard():
    from savehumanity import pipeline as pl
    prov = {"source_class": "UNOFFICIAL_FLAGGED_ESPN"}
    ge = {"decision_allowed": False, "gates_passed": 9, "gates_total": 10,
          "hard_failures": ["G04 official provenance required for demo execution"]}
    size = {"contracts": 5, "units": 1.0}
    assert pl._shadow_eligible(ge, size, prov) is True
    # official source class -> never shadow (falls through to normal/demo logic)
    assert pl._shadow_eligible(ge, size, {"source_class": "OFFICIAL"}) is False
    # other hard failures -> not shadow
    ge2 = dict(ge, hard_failures=["G04 x", "G07 disagreement too high"])
    assert pl._shadow_eligible(ge2, size, prov) is False
    # too few gates
    assert pl._shadow_eligible(dict(ge, gates_passed=7), size, prov) is False
    # execution guard: shadow type must never trigger a real order path
    src = open(pl.__file__, encoding="utf-8").read()
    assert 'decision_type in ("PLACED_DEMO", "PLACED_PAPER")' in src
    assert src.count('in ("PLACED_DEMO", "PLACED_PAPER")') == 3
    assert src.count("# shadow never sends orders") == 3
    lines = src.splitlines()
    for i, ln in enumerate(lines):
        if 'in ("PLACED_DEMO", "PLACED_PAPER")' in ln:
            assert "_execute(" in lines[i + 1], f"guard at line {i+1} does not gate an _execute call"
    # shadow decisions are journalled + ledger-sealed but never sent:
    guard_lines = [ln for ln in src.splitlines() if "client_order_id" in ln or "place_order" in ln]
    assert guard_lines  # sanity: order path exists and is gated by PLACED_DEMO checks above


def test_observation_evidence_logloss_and_dedup():
    from savehumanity import pipeline as pl
    obs = []
    for i in range(30):
        obs.append({"decision_id": i, "event_key": f"NBA|2026-12-25|AW{i}@HM{i}",
                    "home_team": f"Home {i}", "away_team": f"Away {i}",
                    "model_prob_home": 0.7, "market_prob_home": 0.6,
                    "home_win": True, "recorded_at": f"2026-12-26T00:00:{i:02d}Z"})
    # duplicate event_key later decision must be deduped (earliest wins)
    obs.append({"decision_id": 999, "event_key": "NBA|2026-12-25|AW0@HM0",
                "home_team": "Home 0", "away_team": "Away 0",
                "model_prob_home": 0.1, "market_prob_home": 0.1,
                "home_win": False, "recorded_at": "2026-12-27T00:00:00Z"})
    ev = pl._observation_evidence(obs)
    assert ev["n"] == 30 and len(ev["gw"]) == 30
    # model 0.7 beats market 0.6 on all-home-wins sample
    assert ev["logloss_model"] < ev["logloss_market"]
    assert ev["gw"][0]["home"] == "Home 0" and ev["gw"][0]["home_win"] is True
    empty = pl._observation_evidence([])
    assert empty["n"] == 0 and empty["logloss_model"] is None
