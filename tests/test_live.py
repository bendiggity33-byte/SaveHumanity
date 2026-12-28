# file-uid: 8494ee7705265750 (over content excluding this line; see FILE_IDENTIFIERS.json)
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


def test_parse_prop_ticker_documented_shape():
    # Shape verified against Kalshi public API recon (2026-11-22): SERIES-DATE+AWAYHOME-TEAM+PLAYER+JERSEY-STRIKE
    p = sports_data.parse_prop_ticker("KXNBAPTS-26NOV22DETATL-DETDJENKINS24-20")
    assert p is not None
    assert p["series"] == "KXNBAPTS" and p["stat"] == "points"
    assert p["date"] == "2026-11-22" and p["away_code"] == "DET" and p["home_code"] == "ATL"
    assert p["team"] == "DET" and p["player_code"] == "DJENKINS" and p["jersey"] == 24
    assert p["strike"] == 20.0 and p["floor_strike"] == 19.5
    assert sports_data.parse_prop_ticker("KXNBAGAME-26DEC25LALBOS") is None
    assert sports_data.parse_prop_ticker("not-a-ticker") is None
    assert sports_data.parse_prop_ticker("") is None


def test_parse_prop_market_uses_api_fields():
    m = {"ticker": "KXNBAREB-26DEC25BOSNYK-BOSJTATUM0-10", "series_ticker": "KXNBAREB",
         "floor_strike": 9.5, "strike_type": "greater", "yes_bid_dollars": "0.4200",
         "subtitle": "Tatum 10+ rebounds?"}
    p = sports_data.parse_prop_market(m)
    assert p["stat"] == "rebounds" and p["floor_strike"] == 9.5 and p["strike_type"] == "greater"
    assert p["yes_price_usd"] == 0.42 and p["away_code"] == "BOS" and p["home_code"] == "NYK"


def test_attach_prop_markets_nba_games_only():
    games = [
        {"league": "NBA", "away": {"code": "DAL"}, "home": {"code": "LAL"}, "raw_prop_markets": []},
        {"league": "NFL", "away": {"code": "DAL"}, "home": {"code": "LAL"}, "raw_prop_markets": []},
    ]
    markets = [
        {"ticker": "KXNBAPTS-26DEC26DALLAL-LALLJAMES23-25", "yes_bid_dollars": "0.5100"},
        {"ticker": "KXNBAREB-26DEC26DALLAL-DALLUKADON77-8", "yes_bid_dollars": "0.3300"},
        {"ticker": "GARBAGE-TICKER", "yes_bid_dollars": "0.1000"},
        {"ticker": "KXNBAPTS-26DEC26PHXDEN-DENJOKIC15-30", "yes_bid_dollars": "0.6000"},
    ]
    diag = live_slate.attach_prop_markets(games, markets)
    assert diag["parsed"] == 3 and diag["attached"] == 2 and diag["unmatched"] == 1
    assert len(games[0]["raw_prop_markets"]) == 2
    assert games[1]["raw_prop_markets"] == []  # NFL game with same codes untouched


def test_refresh_finals_records_cdn_error(monkeypatch, tmp_path):
    import importlib.util
    root = os.path.join(os.path.dirname(__file__), "..")
    spec = importlib.util.spec_from_file_location("refresh_official", os.path.join(root, "tools/refresh_official.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.LIVE = tmp_path / "live"

    def boom(*a, **k):
        raise RuntimeError("HTTP Error 403: Forbidden")

    monkeypatch.setattr(sports_data, "fetch_json", boom)
    monkeypatch.setattr(sports_data, "fetch_json_retry", boom)
    res = mod.refresh_finals()
    assert res["cdn_ok"] is False and "403" in res["cdn_error"]
    assert res["official_finals_rows"] == 0


def test_report_props_section_lists_markets(tmp_path):
    from savehumanity import reports
    pm = [{"ticker": "KXNBAPTS-26DEC26DALLAL-LALLJAMES23-25", "series": "KXNBAPTS", "stat": "points",
           "date": "2026-12-26", "away_code": "DAL", "home_code": "LAL",
           "player_code": "LJAMES", "jersey": 23, "team": "LAL", "strike": 25.0,
           "yes_price_usd": 0.51}]
    path = reports.build_report(decisions=[], settled=[], prop_markets=pm, out_dir=tmp_path)
    text = path.read_text(encoding="utf-8")
    assert "Today's player props" in text
    assert "KXNBAPTS-26DEC26DALLAL-LALLJAMES23-25" in text and "$0.51" in text
    assert "UNPRICED" in text


def test_refresh_record_merges_existing_keys(tmp_path):
    import importlib.util
    root = os.path.join(os.path.dirname(__file__), "..")
    spec = importlib.util.spec_from_file_location("refresh_official", os.path.join(root, "tools/refresh_official.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.LIVE = tmp_path / "live"
    mod.LIVE.mkdir(parents=True)
    (mod.LIVE / "refresh_result.json").write_text(
        json.dumps({"schedule_file": "sched.json", "injuries_file": "inj.pdf", "recorded_at_utc": "old"}),
        encoding="utf-8")
    mod._record({"cdn_ok": True, "official_finals_rows": 3})
    merged = json.loads((mod.LIVE / "refresh_result.json").read_text(encoding="utf-8"))
    assert merged["schedule_file"] == "sched.json"  # 6h keys survive 10-min records
    assert merged["cdn_ok"] is True and merged["official_finals_rows"] == 3
    assert merged["recorded_at_utc"] != "old"


def _gamelog_payload():
    names = ["minutes", "totalRebounds", "assists",
             "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "points"]
    games = [("2026-12-20", "30:00", 8, 5, "2-6", 22),
             ("2026-12-22", "34:00", 11, 7, "3-7", 28),
             ("2026-12-24", "28:00", 6, 9, "1-5", 19),
             ("2026-12-25", "36:00", 10, 6, "4-9", 31)]
    events, cats = {}, []
    for i, (date, mins, reb, ast, tpm, pts) in enumerate(games):
        eid = str(4000 + i)
        events[eid] = {"gameDate": f"{date}T00:00Z", "opponent": {"abbreviation": "DAL"},
                       "atVs": "@", "gameResult": "W"}
        cats.append({"eventId": eid, "stats": [mins, reb, ast, tpm, pts]})
    return {"names": names, "events": events,
            "seasonTypes": [{"displayName": "2026-27 Regular Season", "categories": [{"events": cats}]}]}


def test_parse_espn_gamelog_and_prop_inputs():
    rows = sports_data.parse_espn_gamelog(_gamelog_payload())
    assert len(rows) == 4 and rows[0]["_date"] == "2026-12-25"  # newest first
    pts = sports_data.player_prop_inputs(rows, "points")
    assert pts["season_avg"] == 25.0 and pts["last10_values"] == [31.0, 19.0, 28.0, 22.0]
    assert pts["season_minutes"] == 32.0 and pts["minutes"] == 32.0
    threes = sports_data.player_prop_inputs(rows, "threes")  # combined "made-att" columns
    assert threes["season_avg"] == 2.5
    pra = sports_data.player_prop_inputs(rows, "points+rebounds+assists")
    assert pra["season_avg"] == 25.0 + 8.75 + 6.75
    assert sports_data.player_prop_inputs(rows[:2], "points") is None  # <3 games -> None


def test_parse_espn_roster_and_team_ids():
    teams = {"sports": [{"leagues": [{"teams": [
        {"team": {"id": "13", "abbreviation": "LAL"}},
        {"team": {"id": "8", "abbreviation": "DAL"}}]}]}]}
    assert sports_data.parse_espn_team_ids(teams) == {"LAL": "13", "DAL": "8"}
    roster = {"athletes": [{"id": 1966, "displayName": "LeBron James", "jersey": "23"},
                           {"id": 443, "displayName": "Anthony Davis", "jersey": "3"}]}
    parsed = sports_data.parse_espn_roster(roster)
    assert parsed[0] == {"id": "1966", "name": "LeBron James", "jersey": 23}


def test_parse_espn_boxscore():
    payload = {"boxscore": {"players": [
        {"team": {"id": "13"}, "statistics": [
            {"names": ["minutes", "totalRebounds", "assists", "points"],
             "athletes": [{"athlete": {"displayName": "LeBron James"}, "stats": ["36:12", "12", "9", "30"]},
                          {"athlete": {"displayName": "Austin Reaves"}, "stats": ["30:00", "4", "6", "18"]}]}]}]}}
    box = sports_data.parse_espn_boxscore(payload)
    assert box["LeBron James"]["points"] == 30.0
    assert sports_data._stat_series([box["LeBron James"]], "points+rebounds") == [42.0]
    assert sports_data._stat_series([box["Austin Reaves"]], "assists") == [6.0]


def test_parse_prop_ticker_no_jersey_variant():
    p = sports_data.parse_prop_ticker("KXNBAPTS-26DEC26DETCHI-DETKHUERTERSF-5")
    assert p is not None and p["jersey"] is None and p["strike"] == 5.0
    p2 = sports_data.parse_prop_ticker("KXNBAPTS-26DEC26DALLAL-LALLJAMES23-25")
    assert p2["jersey"] == 23 and p2["player_code"] == "LJAMES"


def test_load_price_ticks_normalizes_archive(tmp_path, monkeypatch):
    from savehumanity import pipeline as pl
    monkeypatch.setattr(pl, "DATA", tmp_path)
    (tmp_path / "price_ticks.jsonl").write_text(
        json.dumps({"ticker": "KXBTCD-1", "price_usd": 0.5, "ts_iso": "2026-12-26T21:00:00+00:00", "source": "x"}) + "\n"
        + json.dumps({"ticker": "KXBTCD-1", "price_usd": 0.65, "ts_iso": "2026-12-26T21:10:00Z", "source": "x"}) + "\n"
        + "not json\n", encoding="utf-8")
    ticks = pl._load_price_ticks()
    assert len(ticks) == 2 and ticks[1]["ts_epoch_sec"] > ticks[0]["ts_epoch_sec"]
    from savehumanity import tracker
    jumps = tracker.detect_jumps(ticks)
    assert len(jumps) == 1 and jumps[0]["change_usd"] == 0.15
    assert "google" in jumps[0]["news_links"]["google_news"].lower()


def test_kalshi_client_retries_transient_429(monkeypatch):
    from savehumanity import kalshi_client as kc
    monkeypatch.setattr(kc.time, "sleep", lambda _s: None)
    calls = {"n": 0}

    def flaky(method, url, headers, body):
        calls["n"] += 1
        if calls["n"] == 1:
            return 429, {"error": "rate limited"}
        return 200, {"markets": [{"ticker": "X"}]}

    client = kc.KalshiDemoClient(signer=None, transport=flaky)
    out = client.list_markets(series_ticker="KXNBAPTS")
    assert out["markets"][0]["ticker"] == "X" and calls["n"] == 2


def test_kalshi_client_no_retry_on_write_5xx(monkeypatch):
    from savehumanity import kalshi_client as kc
    monkeypatch.setattr(kc.time, "sleep", lambda _s: None)
    calls = {"n": 0}

    def boom(method, url, headers, body):
        calls["n"] += 1
        return 500, {"error": "server error"}

    client = kc.KalshiDemoClient(signer=kc.KalshiSigner("k", bytes(range(32))), transport=boom)
    try:
        client._request("POST", "/portfolio/events/orders", body={"ticker": "X"})
        raise AssertionError("expected KalshiError")
    except kc.KalshiError:
        pass
    assert calls["n"] == 1  # writes never auto-retried on 5xx


def test_append_nfl_games_flagged(monkeypatch):
    from savehumanity import pipeline as pl

    def fake_fetch(url, source_class="OFFICIAL", timeout=30, headers=None):
        if "football/nfl/scoreboard" in url:
            payload = {"events": [{
                "id": "401871001", "date": "2026-12-27T18:00Z",
                "status": {"type": {"completed": False}},
                "competitions": [{"competitors": [
                    {"homeAway": "away", "team": {"abbreviation": "KC", "displayName": "Kansas City Chiefs"}, "linescores": []},
                    {"homeAway": "home", "team": {"abbreviation": "DAL", "displayName": "Dallas Cowboys"}, "linescores": []}]}]}]}
        elif "football/nfl/standings" in url:
            def entry(abbr, name, pf, pa):
                return {"team": {"abbreviation": abbr, "displayName": name},
                        "stats": [{"name": "wins", "value": 11}, {"name": "losses", "value": 4},
                                  {"name": "pointsFor", "value": pf}, {"name": "pointsAgainst", "value": pa}]}
            payload = {"entries": [entry("KC", "Kansas City Chiefs", 390, 300),
                                   entry("DAL", "Dallas Cowboys", 360, 330)]}
        else:
            raise AssertionError(url)
        return payload, {}

    monkeypatch.setattr(sports_data, "fetch_json", fake_fetch)

    class FakeClient:
        def list_markets(self, series_ticker=None, status="open", limit=100):
            assert series_ticker == "KXNFLGAME"
            return {"markets": [{"ticker": "KXNFLGAME-26DEC27KCDAL", "event_ticker": "KXNFLGAME-26DEC27KCDAL",
                                 "subtitle": "Chiefs vs Cowboys", "yes_bid_dollars": "0.5500"}]}

    slate = {"games": []}
    diag = pl._append_nfl_games(slate, FakeClient())
    assert diag["teams_rated"] == 2 and diag["games_built"] == 1
    g = slate["games"][0]
    assert g["league"] == "NFL" and g["event_key"] == "NFL|2026-12-27|KC@DAL"
    assert g["market"]["home_price_usd"] == 0.55


def test_record_weather_outcomes_dedup(tmp_path, monkeypatch):
    from savehumanity import pipeline as pl
    monkeypatch.setattr(pl, "DATA", tmp_path)

    class FakeJournal:
        def all_decisions(self):
            return [{"category": "weather", "market_ticker": "KXHIGHNY-26DEC25-T88",
                     "model_prob": 0.3, "market_price_usd": 0.4, "decision": "REJECTED"},
                    {"category": "sports", "market_ticker": "X", "model_prob": 0.5}]

    class FakeClient:
        def get_market(self, ticker):
            return {"market": {"ticker": ticker, "result": "yes", "status": "settled"}}

    out = pl._record_weather_outcomes(FakeJournal(), FakeClient())
    assert len(out) == 1 and out[0]["result"] == "yes" and out[0]["strike_F"] == 88.0
    out2 = pl._record_weather_outcomes(FakeJournal(), FakeClient())
    assert len(out2) == 1  # deduped by ticker
    assert (tmp_path / "live" / "weather_outcomes.jsonl").exists()


def test_parse_nfl_prop_ticker_and_protected():
    p = sports_data.parse_prop_ticker("KXNFLRECYDS-26NOV22JACNYG-JACPWASHINGTON11-50")
    assert p["league"] == "NFL" and p["stat"] == "receiving yards" and p["protected"] is False
    assert p["away_code"] == "JAX" and p["home_code"] == "NYG" and p["date"] == "2026-11-22"  # Kalshi JAC -> ESPN JAX
    prot = sports_data.parse_prop_ticker("KXNFLRSHYDSPROT-26NOV22JACNYG-JACPWASHINGTON11-50")
    assert prot["protected"] is True and prot["stat"] == "rushing yards"
    rec = sports_data.parse_prop_ticker("KXNFLREC-26OCT25MIANYJ-MIATYREEK10-5")
    assert rec["stat"] == "receptions" and rec["series"] == "KXNFLREC"  # REC != RECYDS prefix trap


def test_nfl_gamelog_stat_keys():
    rows = [{"receivingYards": 80, "receptions": 6, "minutes": None},
            {"receivingYards": 45, "receptions": 4},
            {"receivingYards": 102, "receptions": 9},
            {"receivingYards": 67, "receptions": 5}]
    inp = sports_data.player_prop_inputs(rows, "receiving yards")
    assert inp["season_avg"] == 73.5 and inp["last10_values"][0] == 80.0
    assert inp["season_minutes"] == 30.0  # no minutes column -> safe default factor 1.0


def test_attach_nfl_prop_and_subtitle_match():
    games = [{"league": "NFL", "away": {"code": "JAX"}, "home": {"code": "NYG"}, "raw_prop_markets": []},
             {"league": "NBA", "away": {"code": "JAX"}, "home": {"code": "NYG"}, "raw_prop_markets": []},
             {"league": "NFL", "away": {"code": "TB"}, "home": {"code": "ATL"}, "raw_prop_markets": []}]
    markets = [{"ticker": "KXNFLRECYDS-26NOV22JACNYG-JACPWASHINGTON11-50",
                "series_ticker": "KXNFLRECYDS", "yes_bid_dollars": "0.4800",
                "subtitle": "Parker Washington: 50+ receiving yards"}]
    diag = live_slate.attach_prop_markets(games, markets)
    assert diag["attached"] == 1 and len(games[0]["raw_prop_markets"]) == 1 and not games[1]["raw_prop_markets"] and not games[2]["raw_prop_markets"]
    from savehumanity import pipeline as pl
    idx = {("name", "parker washington"): {"id": "1", "name": "Parker Washington", "jersey": 11},
           ("jersey", 11): {"id": "1", "name": "Parker Washington", "jersey": 11}}
    a = pl._match_athlete(idx, "PWASHINGTON", 11, "Parker Washington")
    assert a["name"] == "Parker Washington"
    assert pl._subtitle_player_name(markets[0]) == "Parker Washington"


def test_parse_nfl_two_letter_team_codes():
    # TB@ATL: fixed 3+3 split misparses ("TBA"/"TL"); dictionary split must win.
    p = sports_data.parse_prop_ticker("KXNFLPASSYDS-26DEC27TBATL-TBBMAYFIELD6-350")
    assert p["away_code"] == "TB" and p["home_code"] == "ATL" and p["team"] == "TB"
    assert p["player_code"] == "BMAYFIELD" and p["jersey"] == 6 and p["stat"] == "passing yards"
    q = sports_data.parse_prop_ticker("KXNFLRSHYDS-26DEC27KCDAL-KCISIAHPP-10")
    assert q["away_code"] == "KC" and q["home_code"] == "DAL" and q["team"] == "KC" and q["jersey"] is None


def test_append_ncaa_mbb_flagged(monkeypatch):
    from savehumanity import pipeline as pl

    def fake_fetch(url, source_class="OFFICIAL", timeout=30, headers=None):
        if "mens-college-basketball/scoreboard" in url:
            payload = {"events": [{
                "id": "401812001", "date": "2026-12-28T19:00Z",
                "status": {"type": {"completed": False}},
                "competitions": [{"competitors": [
                    {"homeAway": "away", "team": {"abbreviation": "UNC", "displayName": "North Carolina Tar Heels"}, "linescores": []},
                    {"homeAway": "home", "team": {"abbreviation": "DUKE", "displayName": "Duke Blue Devils"}, "linescores": []}]}]}]}
        elif "mens-college-basketball/standings" in url:
            def entry(abbr, name, pf, pa):
                return {"team": {"abbreviation": abbr, "displayName": name},
                        "stats": [{"name": "wins", "value": 12}, {"name": "losses", "value": 2},
                                  {"name": "pointsFor", "value": pf}, {"name": "pointsAgainst", "value": pa}]}
            payload = {"entries": [entry("UNC", "North Carolina Tar Heels", 1176, 1008),
                                   entry("DUKE", "Duke Blue Devils", 1260, 980)]}
        else:
            raise AssertionError(url)
        return payload, {}

    monkeypatch.setattr(sports_data, "fetch_json", fake_fetch)

    class FakeClient:
        def list_markets(self, series_ticker=None, status="open", limit=100):
            assert series_ticker == "KXNCAAMBGAME"
            return {"markets": [{"ticker": "KXNCAAMBGAME-26DEC28UNCDUKE-DUKE",
                                 "event_ticker": "KXNCAAMBGAME-26DEC28UNCDUKE",
                                 "subtitle": "North Carolina vs Duke", "yes_bid_dollars": "0.6200"}]}

    slate = {"games": []}
    diag = pl._append_flagged_league(
        slate, FakeClient(), label="MBB", scoreboard_url=sports_data.ESPN_MBB_SCOREBOARD_URL,
        standings_url=sports_data.ESPN_MBB_STANDINGS_URL, kalshi_series="KXNCAAMBGAME",
        league="NCAA-MB", max_games=25, market_limit=500)
    assert diag["teams_rated"] == 2 and diag["games_built"] == 1 and diag["scoreboard_games"] == 1
    g = slate["games"][0]
    assert g["league"] == "NCAA-MB" and g["event_key"] == "NCAA-MB|2026-12-28|UNC@DUKE"
    assert g["market"]["home_price_usd"] == 0.62


def test_append_league_standings_url_fallback(monkeypatch):
    from savehumanity import pipeline as pl

    def fake_fetch(url, source_class="OFFICIAL", timeout=30, headers=None):
        if "scoreboard" in url:
            return {"events": [{
                "id": "401812002", "date": "2026-12-28T19:00Z",
                "status": {"type": {"completed": False}},
                "competitions": [{"competitors": [
                    {"homeAway": "away", "team": {"abbreviation": "UCONN", "displayName": "UConn Huskies"}, "linescores": []},
                    {"homeAway": "home", "team": {"abbreviation": "SC", "displayName": "South Carolina Gamecocks"}, "linescores": []}]}]}]}, {}
        if url.endswith("standings-primary"):
            raise RuntimeError("HTTP Error 404: Not Found")
        if url.endswith("standings-alt"):
            def entry(abbr, name, pf, pa):
                return {"team": {"abbreviation": abbr, "displayName": name},
                        "stats": [{"name": "wins", "value": 12}, {"name": "losses", "value": 2},
                                  {"name": "pointsFor", "value": pf}, {"name": "pointsAgainst", "value": pa}]}
            return {"entries": [entry("UCONN", "UConn Huskies", 1176, 1008),
                                entry("SC", "South Carolina Gamecocks", 1120, 1050)]}, {}
        raise AssertionError(url)

    monkeypatch.setattr(sports_data, "fetch_json", fake_fetch)

    class FakeClient:
        def list_markets(self, series_ticker=None, status="open", limit=100):
            return {"markets": [{"ticker": "KXNCAAWBGAME-26DEC28UCONNSC-SC",
                                 "event_ticker": "KXNCAAWBGAME-26DEC28UCONNSC",
                                 "subtitle": "UConn vs South Carolina", "yes_bid_dollars": "0.4800"}]}

    slate = {"games": []}
    diag = pl._append_flagged_league(
        slate, FakeClient(), label="WBB", scoreboard_url="https://x/scoreboard",
        standings_url=("https://x/standings-primary", "https://x/standings-alt"),
        kalshi_series="KXNCAAWBGAME", league="NCAA-WB")
    assert diag["teams_rated"] == 2 and diag["games_built"] == 1
    assert diag["standings_url_used"].endswith("standings-alt")
    assert slate["games"][0]["event_key"] == "NCAA-WB|2026-12-28|UCONN@SC"


def test_append_league_dates_ahead_merges_tomorrow(monkeypatch):
    from savehumanity import pipeline as pl

    def game(gid, date, done):
        return {"id": gid, "date": date, "status": {"type": {"completed": done}},
                "competitions": [{"competitors": [
                    {"homeAway": "away", "team": {"abbreviation": "KU", "displayName": "Kansas Jayhawks"}, "linescores": []},
                    {"homeAway": "home", "team": {"abbreviation": "ISU", "displayName": "Iowa State Cyclones"}, "linescores": []}]}]}

    def fake_fetch(url, source_class="OFFICIAL", timeout=30, headers=None):
        if "dates=" in url:  # tomorrow: scheduled
            return {"events": [game("401812101", "2026-12-29T01:00Z", False)]}, {}
        if "scoreboard" in url:  # today: already final
            return {"events": [game("401812100", "2026-12-28T01:00Z", True)]}, {}
        if "standings" in url:
            def entry(abbr, name, pf, pa):
                return {"team": {"abbreviation": abbr, "displayName": name},
                        "stats": [{"name": "wins", "value": 11}, {"name": "losses", "value": 3},
                                  {"name": "pointsFor", "value": pf}, {"name": "pointsAgainst", "value": pa}]}
            return {"entries": [entry("KU", "Kansas Jayhawks", 1176, 1008),
                                entry("ISU", "Iowa State Cyclones", 1120, 1050)]}, {}
        raise AssertionError(url)

    monkeypatch.setattr(sports_data, "fetch_json", fake_fetch)

    class FakeClient:
        def list_markets(self, series_ticker=None, status="open", limit=100):
            return {"markets": [{"ticker": "KXNCAAMBGAME-26DEC29KU-ISU-ISU",
                                 "event_ticker": "KXNCAAMBGAME-26DEC29KU-ISU",
                                 "subtitle": "Kansas vs Iowa State", "yes_bid_dollars": "0.5100"}]}

    slate = {"games": []}
    diag = pl._append_flagged_league(
        slate, FakeClient(), label="MBB", scoreboard_url="https://x/scoreboard",
        standings_url="https://x/standings", kalshi_series="KXNCAAMBGAME",
        league="NCAA-MB", dates_ahead=1)
    assert diag["dates_fetched"] == 2 and diag["scoreboard_games"] == 2
    assert diag["games_built"] == 1 and slate["games"][0]["event_key"].startswith("NCAA-MB|2026-12-29|")


def test_espn_finals_rows_league_param():
    games = [{"game_id": "ESPN-401871777", "date": "2026-12-27", "final": True,
              "home_code": "KC", "away_code": "DEN", "home_name": "Kansas City Chiefs",
              "away_name": "Denver Broncos", "home_score": 24, "away_score": 17,
              "home_quarter_scores": [7, 10, 0, 7], "away_quarter_scores": [3, 7, 7, 0]}]
    nfl = sports_data.espn_finals_to_rows(games, league="NFL")
    assert len(nfl) == 1 and nfl[0]["league"] == "NFL"
    assert nfl[0]["event_key"] == "NFL|2026-12-27|DEN@KC"
    nba = sports_data.espn_finals_to_rows(games)  # default preserves NBA behavior
    assert nba[0]["league"] == "NBA" and nba[0]["event_key"] == "NBA|2026-12-27|DEN@KC"
    ok, problems = sports_data.validate_official_final(nfl[0])
    assert ok, problems


def test_append_flagged_league_injuries_attach(monkeypatch):
    from savehumanity import pipeline as pl

    def fake_fetch(url, source_class="OFFICIAL", timeout=30, headers=None):
        if "injuries" in url:
            return {"injuries": [
                {"team": {"displayName": "Kansas City Chiefs", "abbreviation": "KC"},
                 "injuries": [{"status": "Questionable",
                               "athlete": {"displayName": "Isiah Pacheco"}, "type": "Ankle"}]},
                {"team": {"displayName": "Dallas Cowboys", "abbreviation": "DAL"},
                 "injuries": [{"status": "Out",
                               "athlete": {"displayName": "Trevon Diggs"}, "type": "Knee"}]}]}, {}
        if "scoreboard" in url:
            return {"events": [{
                "id": "401871002", "date": "2026-12-27T18:00Z",
                "status": {"type": {"completed": False}},
                "competitions": [{"competitors": [
                    {"homeAway": "away", "team": {"abbreviation": "KC", "displayName": "Kansas City Chiefs"}, "linescores": []},
                    {"homeAway": "home", "team": {"abbreviation": "DAL", "displayName": "Dallas Cowboys"}, "linescores": []}]}]}]}, {}
        if "standings" in url:
            def entry(abbr, name, pf, pa):
                return {"team": {"abbreviation": abbr, "displayName": name},
                        "stats": [{"name": "wins", "value": 11}, {"name": "losses", "value": 4},
                                  {"name": "pointsFor", "value": pf}, {"name": "pointsAgainst", "value": pa}]}
            return {"entries": [entry("KC", "Kansas City Chiefs", 390, 300),
                               entry("DAL", "Dallas Cowboys", 360, 330)]}, {}
        raise AssertionError(url)

    monkeypatch.setattr(sports_data, "fetch_json", fake_fetch)

    class FakeClient:
        def list_markets(self, series_ticker=None, status="open", limit=100):
            return {"markets": [{"ticker": "KXNFLGAME-26DEC27KCDAL", "event_ticker": "KXNFLGAME-26DEC27KCDAL",
                                 "subtitle": "Chiefs vs Cowboys", "yes_bid_dollars": "0.5500"}]}

    slate = {"games": []}
    diag = pl._append_flagged_league(
        slate, FakeClient(), label="NFL", scoreboard_url="https://x/scoreboard",
        standings_url="https://x/standings", kalshi_series="KXNFLGAME", league="NFL",
        injury_url="https://x/injuries")
    assert diag["injury_rows"] == 2 and diag["games_built"] == 1
    g = slate["games"][0]
    assert [i["player"] for i in g["away"]["injuries"]] == ["Isiah Pacheco"]
    assert [i["player"] for i in g["home"]["injuries"]] == ["Trevon Diggs"]
    assert g["away"]["injuries"][0]["status"] == "Questionable"


def test_summary_url_for_league_guard():
    from savehumanity import pipeline as pl
    assert pl._summary_url_for("NBA", "401909097").endswith("basketball/nba/summary?event=401909097")
    assert pl._summary_url_for("NFL", "401871002").endswith("football/nfl/summary?event=401871002")
    assert pl._summary_url_for("NCAA-MB", "401812001") is None
    assert sports_data.ESPN_MBB_INJURIES_URL.endswith("mens-college-basketball/injuries")
    assert sports_data.ESPN_CFB_INJURIES_URL.endswith("college-football/injuries")


def test_journal_dedupes_open_placed_positions(tmp_path):
    from savehumanity.journal import TradeJournal
    j = TradeJournal(tmp_path / "j.sqlite3")
    kw = dict(event_key="NBA|2026-12-30|MIA@DAL", strategy_id="STRAT-FULLGAME-SIM",
              league="NBA", category="sports", market_ticker="T",
              selection="Dallas Mavericks (YES)", model_prob=0.55, market_price_usd=0.46,
              edge=0.09, ev_per_contract=0.09, gate_results=[{"status": "PASS"}],
              hard_fail="G04", decision="PLACED_PAPER_SHADOW", units=3.0,
              contracts=65, unit_usd=10.0, reasoning="x")
    a = j.record_decision(**kw)
    b = j.record_decision(**kw)  # same open position re-decided next cycle
    assert a == b
    c = j.record_decision(**{**kw, "decision": "REJECTED"})
    d = j.record_decision(**{**kw, "decision": "REJECTED"})
    assert c != d  # non-placed considerations always recorded (audit trail)
    j.record_outcome(a, "WIN", 35.1, "test settlement")
    e = j.record_decision(**kw)  # settled -> fresh PLACED may record again
    assert e != a
    j.close()


def test_rehydrate_drops_duplicate_placed_rows(tmp_path, monkeypatch):
    import json as _json
    from savehumanity import pipeline as pl
    from savehumanity.journal import TradeJournal

    def row(rid, decision):
        return {"kind": "decision", "id": rid, "created_at": "2026-12-28T05:31:54Z",
                "event_key": "NBA|2026-12-30|MIA@DAL", "strategy_id": "STRAT-FULLGAME-SIM",
                "league": "NBA", "category": "sports", "market_ticker": "T",
                "selection": "Dallas Mavericks (YES)", "model_prob": 0.5485,
                "market_price_usd": 0.46, "edge": 0.0885, "ev_per_contract": 0.05,
                "gate_results": [{"gate": "G01_EDGE", "status": "PASS"}],
                "gate_pass_fraction": 0.8, "gates_passed": 8, "gates_total": 10,
                "hard_fail": "G04", "decision": decision, "units": 3.0, "contracts": 65,
                "unit_usd": 10.0, "reasoning": "x", "decision_hash": f"h{rid}",
                "provenance": {}}

    export = tmp_path / "journal_export.jsonl"
    export.write_text("\n".join(_json.dumps(r) for r in (
        row(2543, "PLACED_PAPER_SHADOW"), row(2616, "PLACED_PAPER_SHADOW"),
        row(2617, "REJECTED"))) + "\n", encoding="utf-8")
    monkeypatch.setattr(pl, "JOURNAL_EXPORT", export)
    j = TradeJournal(tmp_path / "j2.sqlite3")
    pl._rehydrate_journal(j)
    placed = [r for r in j.all_decisions() if r["decision"] == "PLACED_PAPER_SHADOW"]
    assert len(placed) == 1 and placed[0]["id"] == 2543  # first wins
    assert len(j.all_decisions()) == 2  # REJECTED consideration preserved
    j.close()
