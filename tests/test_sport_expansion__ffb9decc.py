"""Sport-expansion tests (session ffb9decc): NHL/soccer/tennis/golf/MMA/
cricket/boxing/rugby coverage.

Pins: (1) the league registry is the single wiring source and every
derived dict stays consistent; (2) soccer Poisson 1X2 + record estimator
math; (3) Elo-pair / cricket / golf research models; (4) draw-aware
settlement (a draw must NOT pay the away leg); (5) NHL 2-leg and soccer
3-leg market-slate builds emitting under SH-STRAT-007; (6) the
position audit (correlating position + no-hedge guard). All offline:
fetchers are injected, ratings are synthetic fixtures, tickers follow
the shapes verified in data/savehumanity.db (2026-12-30 audit).
"""
import datetime as _dt
import time

import pytest

from savehumanity import category_gates, db as dbmod
from savehumanity import kalshi_markets as km
from savehumanity import market_slate as ms
from savehumanity import sport_leagues as sl
from savehumanity import sport_models as sm
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD
from savehumanity.settlement import _side_won
from savehumanity.sports_data import fetch_espn_league_tierb, record_ingestion, upsert_team_abbreviations
from savehumanity.strategies import (STRATEGY_ID_MARKET_SLATE_V2,
                                     STRATEGY_ID_SPORT_EXPANSION_SLATE,
                                     default_strategies, slate_strategy_id_for_league)


# ---------------------------------------------------------------- registry
def test_registry_derivations_consistent():
    from savehumanity.collectors import SPORT_MAP
    from savehumanity.sports_data import ESPN_TIERB_LEAGUES
    # Legacy five preserved verbatim in every derived structure.
    assert SPORT_MAP["NBA"] == ("basketball", "nba")
    assert ESPN_TIERB_LEAGUES["NBA"] == "NBA"
    assert ms.GAME_SERIES_LEAGUE["KXNBAGAME"] == "NBA"
    assert ms.CODE_FEED_SPORT["NCAA Football"] == "NCAAF"
    assert km.SPORTS_FULLGAME_SERIES[:5] == (
        "KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME", "KXNCAAWBGAME")
    # Every slate league has an ESPN segment + code feed; every Tier-B
    # league label resolves in SPORT_MAP (the NCAA code-feed bug class).
    for league in sl.SLATE_LEAGUES:
        assert ms.CODE_FEED_SPORT[league] in SPORT_MAP
        spec = sl.spec_for_league(league)
        assert spec.espn_segment is not None
    for league, sport_key in ESPN_TIERB_LEAGUES.items():
        assert SPORT_MAP[sport_key] == sl.spec_for_league(league).espn_segment
    # Expansion slate leagues + research leagues are where we claim.
    for lg in ("NHL", "Premier League", "Bundesliga", "Serie A", "La Liga",
               "Scottish Premiership"):
        assert lg in sl.SLATE_LEAGUES
    for lg in ("Cricket", "ITF Tennis", "MMA", "Boxing", "Golf", "Premiership Rugby"):
        assert lg in sl.RESEARCH_LEAGUES
        assert lg not in sl.SLATE_LEAGUES
    # Research series never enter the slate map; soccer draw-capable.
    assert not (set(km.EXPANSION_RESEARCH_SERIES) & set(ms.GAME_SERIES_LEAGUE))
    assert {"Premier League", "Bundesliga", "NHL"} <= set(sl.SLATE_LEAGUES)
    assert "Bundesliga" in sl.DRAW_CAPABLE_LEAGUES
    assert "NHL" not in sl.DRAW_CAPABLE_LEAGUES
    # Fetch + resolution sweeps include the evidenced series.
    assert "KXNHLGAME" in km.SPORTS_FULLGAME_SERIES
    assert "KXBUNDESLIGAGAME" in km.SPORTS_FULLGAME_SERIES
    for s in ("KXT20MATCH", "KXITFMATCH", "KXBOXING", "KXPGATOUR", "KXPREMMATCH"):
        assert s in km.EXPANSION_RESEARCH_SERIES
        assert s in km.RESEARCH_RESOLUTION_SERIES


def test_registry_margin_priors_only_for_margin_sports():
    assert MARGIN_SD["NHL"] == pytest.approx(1.75)
    assert MARGIN_SD["Bundesliga"] == pytest.approx(1.35)
    assert MARGIN_SD["Premiership Rugby"] == pytest.approx(14.0)
    for lg in ("ITF Tennis", "MMA", "Boxing", "Golf", "Cricket"):
        assert lg not in MARGIN_SD  # Elo/field/runs models, never a silent default


def test_categorize_and_league_prefixes_new_sports():
    cfg = Config()
    assert categorize_series("KXBOXING-26DEC31KIRA", cfg) == "Boxing"
    assert categorize_series("KXPGATOUR-MAST27-BKOE", cfg) == "Golf"
    assert categorize_series("KXPREMMATCH-26DEC281200NORHAR", cfg) == "Rugby"
    assert categorize_series("KXWODIMATCH-26DEC28", cfg) == "Cricket"
    assert categorize_series("KXUFC", cfg) == "MMA"  # token path, no series evidenced
    assert categorize_series("KXNHLGAME-27JAN01FLANSH", cfg) == "NHL"
    assert categorize_series("KXEPLGAME-27JAN01ARSCHE", cfg) == "Soccer"
    assert km.league_for("KXNHLGAME", "KXNHLGAME-X") == "NHL"
    assert km.league_for("KXT20MATCH", "KXT20MATCH-X") == "Cricket"
    assert km.league_for("KXBOXING", "KXBOXING-X") == "Boxing"
    assert km.league_for("KXPGATOUR", "KXPGATOUR-X") == "Golf"
    assert km.league_for("KXNCAAFGAME", "KXNCAAFGAME-X") == "NCAA-FB"  # legacy label kept


def test_geo_blocked_includes_new_sports():
    for cat in ("Boxing", "Golf", "MMA", "Rugby", "NHL", "Soccer", "Tennis", "Cricket"):
        assert cat in category_gates.GEO_BLOCKED_CATEGORIES


def test_strategy_007_frozen_and_routed():
    specs = {s["strategy_id"]: s for s in default_strategies(Config())}
    assert STRATEGY_ID_SPORT_EXPANSION_SLATE in specs
    universe = specs[STRATEGY_ID_SPORT_EXPANSION_SLATE]["universe"]
    assert "NHL" in universe and "Bundesliga" in universe
    assert "NBA" not in universe  # legacy universe untouched (frozen 005-v2)
    assert slate_strategy_id_for_league("NBA") == STRATEGY_ID_MARKET_SLATE_V2
    assert slate_strategy_id_for_league("NHL") == STRATEGY_ID_SPORT_EXPANSION_SLATE
    assert slate_strategy_id_for_league("Serie A") == STRATEGY_ID_SPORT_EXPANSION_SLATE


# ------------------------------------------------------------------- models
def test_poisson_1x2_sums_and_monotone():
    even = sm.poisson_1x2(1.4, 1.4)
    assert even is not None
    assert even["p_home"] + even["p_draw"] + even["p_away"] == pytest.approx(1.0, abs=1e-9)
    assert 0.20 < even["p_draw"] < 0.32
    assert even["grid_mass"] > 0.999
    strong = sm.poisson_1x2(2.6, 0.8)
    assert strong["p_home"] > even["p_home"] + 0.15
    assert strong["p_away"] < even["p_away"] - 0.05
    assert sm.poisson_1x2(None, 1.0) is None
    assert sm.poisson_1x2(0, 1.0) is None
    assert sm.poisson_1x2(1.0, -1.0) is None


def test_poisson_mc_matches_analytic_seed():
    mc = sm.simulate_poisson_1x2(1.4, 1.4, n_sims=8000, seed=7)
    assert mc["n_sims"] == 8000
    assert mc["p_home"] + mc["p_draw"] + mc["p_away"] == pytest.approx(1.0)
    assert 0.20 < mc["p_draw"] < 0.32
    assert mc["mc_stderr_home"] < 0.01
    again = sm.simulate_poisson_1x2(1.4, 1.4, n_sims=8000, seed=7)
    assert again["p_home"] == mc["p_home"]  # seeded: reproducible


def test_match_lambdas_attack_defense():
    home = {"points_for": 43.5, "points_against": 13.5, "games_played": 15}   # 2.9/0.9 pg
    away = {"points_for": 31.5, "points_against": 22.5, "games_played": 15}   # 2.1/1.5 pg
    lam = sm.match_lambdas(home, away, home_goal_factor=1.0)
    assert lam["home_lambda"] > lam["away_lambda"] * 2  # strong home attack vs weak away defense
    assert sm.match_lambdas(home, {"points_for": None}) is None
    assert sm.match_lambdas({}, away) is None


def test_record_three_way_shrunk_and_missing():
    strong = {"wins": 12, "losses": 2, "games_played": 15}   # 1 draw derived
    weak = {"wins": 3, "losses": 9, "games_played": 15}      # 3 draws derived
    p = sm.record_three_way(strong, weak)
    assert p["p_home"] > p["p_away"] > 0.05
    assert p["p_home"] + p["p_draw"] + p["p_away"] == pytest.approx(1.0, abs=1e-9)
    assert sm.record_three_way(strong, {"wins": 5}) is None  # unusable record -> no opinion
    assert sm.record_three_way({}, weak) is None


def test_market_implied_3way():
    p = sm.market_implied_3way(0.60, 0.30, 0.28)
    assert p["p_home"] > p["p_away"] > p["p_draw"] > 0
    assert p["p_home"] + p["p_draw"] + p["p_away"] == pytest.approx(1.0)
    p2 = sm.market_implied_3way(0.60, 0.30, None)
    assert p2["method"] == "asks_2way_draw_residual_floored"
    assert sm.market_implied_3way(None, 0.30, 0.28) is None
    assert sm.market_implied_3way(1.0, 0.30, 0.28) is None


def test_elo_pair_and_davidson():
    assert sm.elo_win_prob(1500, 1500) == pytest.approx(0.5)
    assert sm.elo_win_prob(1900, 1500) == pytest.approx(0.909, abs=0.01)
    assert sm.elo_win_prob(None, 1500) is None
    d = sm.elo_three_way(1500, 1500)
    assert d["p_home"] == pytest.approx(d["p_away"], abs=1e-9)
    assert 0.15 < d["p_draw"] < 0.30
    assert d["p_home"] + d["p_draw"] + d["p_away"] == pytest.approx(1.0, abs=1e-9)


def test_cricket_and_golf_models():
    strong = {"points_for": 1700, "points_against": 1500, "games_played": 10}
    weak = {"points_for": 1450, "points_against": 1650, "games_played": 10}
    p = sm.cricket_win_prob(strong, weak, format="t20")
    assert p["p_home"] > 0.5
    assert sm.cricket_win_prob(strong, weak, format="baseball") is None
    assert sm.cricket_win_prob({}, weak) is None
    field = sm.field_outright_probs({"Koepka": 2.0, "Scheffler": 3.0, "Field": 0.0})
    assert abs(sum(field.values()) - 1.0) < 1e-9
    assert field["Scheffler"] > field["Koepka"] > field["Field"]
    assert sm.field_outright_probs({"Solo": 1.0}) is None


# --------------------------------------------------------------- settlement
def _game(league, hs, as_):
    return {"league": league, "home_team": "FCB", "away_team": "BVB",
            "home_score": hs, "away_score": as_, "game_id": "g1"}


def _ml_trade(side_team, side="yes"):
    return {"market_kind": "moneyline", "side_team": side_team, "side": side,
            "market_line": None}


def test_settlement_draw_aware_soccer():
    draw = _game("Bundesliga", 1, 1)
    assert _side_won(_ml_trade("FCB"), draw) is False        # home YES loses on draw
    assert _side_won(_ml_trade("BVB"), draw) is False        # away YES loses on draw (old bug paid this)
    assert _side_won(_ml_trade("Draw"), draw) is True        # draw leg pays on draw
    assert _side_won(_ml_trade("FCB", side="no"), draw) is True
    home_win = _game("Bundesliga", 2, 1)
    assert _side_won(_ml_trade("FCB"), home_win) is True
    assert _side_won(_ml_trade("Draw"), home_win) is False
    assert _side_won(_ml_trade(None), draw) is None          # ambiguous YES in 3-way -> wait


def test_settlement_legacy_binary_unchanged():
    nba = {"league": "NBA", "home_team": "FCB", "away_team": "BVB",
           "home_score": 100, "away_score": 90, "game_id": "g2"}
    assert _side_won(_ml_trade(None), nba) is True           # seed convention kept
    assert _side_won(_ml_trade("BVB"), nba) is False


# ---------------------------------------------------------------- collectors
def test_parse_espn_soccer_and_nhl_lines():
    from savehumanity.collectors import parse_espn_team_lines
    soccer = {"children": [{"standings": {"entries": [
        {"team": {"id": 1, "displayName": "Arsenal"},
         "stats": [{"name": "gamesPlayed", "value": 15}, {"name": "wins", "value": 12},
                   {"name": "draws", "value": 2}, {"name": "losses", "value": 1},
                   {"name": "avgGoalsFor", "value": 2.87},
                   {"name": "avgGoalsAgainst", "value": 0.93}]},
        {"team": {"id": 2, "displayName": "Chelsea"},
         "stats": [{"name": "wins", "value": 8}, {"name": "draws", "value": 3},
                   {"name": "losses", "value": 4},
                   {"name": "totalGoalsFor", "value": 30},
                   {"name": "totalGoalsAgainst", "value": 21}]},
    ]}}]}
    lines = parse_espn_team_lines(soccer, "EPL")
    assert lines["Arsenal"]["pf"] == pytest.approx(2.87)
    assert lines["Arsenal"]["draws"] == 2
    assert lines["Chelsea"]["games"] == 15                 # W+D+L derivation
    assert lines["Chelsea"]["pf"] == pytest.approx(2.0)    # totals fallback
    assert "p_two_pt_make" not in lines["Arsenal"]         # basketball defaults never stamped

    nhl = {"standings": {"entries": [
        {"team": {"id": 10, "displayName": "Florida Panthers"},
         "stats": [{"name": "gamesPlayed", "value": 60}, {"name": "wins", "value": 38},
                   {"name": "losses", "value": 22},
                   {"name": "goalsFor", "value": 198}, {"name": "goalsAgainst", "value": 162}]},
    ]}}
    lines2 = parse_espn_team_lines(nhl, "NHL")
    # flat (non-children) shape + totals fallback: 198/60
    assert lines2["Florida Panthers"]["pf"] == pytest.approx(3.3)

    nba = {"standings": {"entries": [
        {"team": {"id": 13, "displayName": "Los Angeles Lakers"},
         "stats": [{"name": "gamesPlayed", "value": 40},
                   {"name": "avgPointsFor", "value": 115.0},
                   {"name": "avgPointsAgainst", "value": 110.0}]},
    ]}}
    lines3 = parse_espn_team_lines(nba, "NBA")
    assert lines3["Los Angeles Lakers"]["p_two_pt_make"] == pytest.approx(0.36)  # basketball only


def test_tierb_fetch_soccer_with_injected_feeders(tmp_path):
    conn = dbmod.connect(tmp_path / "tierb.db")

    def fake_standings(sport_key, season):
        assert sport_key == "EPL"
        payload = {"children": [{"standings": {"entries": [
            {"team": {"id": 359, "displayName": "Arsenal"},
             "stats": [{"name": "gamesPlayed", "value": 15}, {"name": "wins", "value": 12},
                       {"name": "losses", "value": 1}, {"name": "draws", "value": 2},
                       {"name": "avgGoalsFor", "value": 2.87},
                       {"name": "avgGoalsAgainst", "value": 0.93}]},
            {"team": {"id": 363, "displayName": "Chelsea"},
             "stats": [{"name": "gamesPlayed", "value": 15}, {"name": "wins", "value": 8},
                       {"name": "losses", "value": 4}, {"name": "draws", "value": 3},
                       {"name": "avgGoalsFor", "value": 2.0},
                       {"name": "avgGoalsAgainst", "value": 1.4}]},
        ]}}]}
        return payload, {"error": None, "source_url": "https://x/standings"}

    def fake_scoreboard(sport_key, yyyymmdd):
        payload = {"events": [{
            "id": "1", "date": "2026-12-27T00:00:00Z",
            "status": {"type": {"state": "post"}},
            "competitions": [{"competitors": [
                {"team": {"displayName": "Arsenal"}, "homeAway": "home", "score": "2"},
                {"team": {"displayName": "Chelsea"}, "homeAway": "away", "score": "1"}]}]}]}
        return payload, {"error": None, "source_url": "https://x/scoreboard"}

    out = fetch_espn_league_tierb(conn, "Premier League", season_year=2026,
                                  dates_iso=["2026-12-27"],
                                  standings_fetcher=fake_standings,
                                  scoreboard_fetcher=fake_scoreboard)
    assert out["team_rows"] == 2 and out["games_stored"] == 1 and out["finals"] == 1
    row = conn.execute("SELECT league, points_for, points_against "
                       "FROM team_stats WHERE team='Arsenal'").fetchone()
    assert row[0] == "Premier League"
    assert row[1] == pytest.approx(2.87 * 15)  # goals stored in pf/pa columns; Tier-B verified=0 on games below
    game = conn.execute("SELECT status, home_score, verified FROM games WHERE league='Premier League'").fetchone()
    assert game[0] == "final" and game[1] == 2 and game[2] == 0
    conn.close()


# ------------------------------------------------------------- slate builds
def _future_event(series, a, b):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    d = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=3)
    return f"{series}-{d:%y}{months[d.month - 1]}{d:%d}{a}{b}"


def _slate_cfg():
    cfg = Config()
    cfg.n_simulations = 4000
    cfg.min_simulations = 2000
    cfg.max_mc_stderr = 0.02
    cfg.bankroll_usd = 1000.0
    return cfg


def _seeded_conn(tmp_path, teams, league, ts):
    """Hashed demo batch + hashed ratings batch + ratings rows, mirroring
    tests/test_market_slate_signals__sh685652bf.py's provenance pattern."""
    conn = dbmod.connect(tmp_path / f"slate_{league}.db")
    record_ingestion(conn, "kalshi_demo",
                     "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                     b'{"markets": []}', "kalshi_demo_markets", 100, "demo batch",
                     retrieved_at=ts)
    ratings = record_ingestion(conn, "site.api.espn.com",
                               "https://site.api.espn.com/apis/v2/sports/standings",
                               b'{"children": []}', "espn_standings_tierb", len(teams),
                               "Tier-B", retrieved_at=ts)
    for team, pf_pg, pa_pg, w, l in teams:
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,wins,losses,"
            "points_for,points_against,source,retrieved_at,payload_sha256) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (league, team, "2026", 50, w, l, pf_pg * 50, pa_pg * 50,
             "site.api.espn.com (Tier B)", ts, ratings["sha256"]))
    conn.commit()
    return conn


def _insert_market(conn, ticker, event, series, league, bid, ask, ts):
    conn.execute(
        "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,league,"
        "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,"
        "market_kind,side_team,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, event, series, ticker, league, bid, ask, (bid + ask) / 2, ask,
         500, 1500, "2099-01-01T00:00:00Z", None, None, None, None,
         "kalshi_demo", ts))
    conn.commit()


NHL_CODES = {"FLA": "Florida Panthers", "NSH": "Nashville Predators",
             "BOS": "Boston Bruins", "CHI": "Chicago Blackhawks",
             "NYR": "New York Rangers", "DET": "Detroit Red Wings",
             "ANA": "Anaheim Ducks", "COL": "Colorado Avalanche"}


def test_nhl_slate_builds_and_emits_under_007(tmp_path):
    ts = time.time()
    conn = _seeded_conn(tmp_path, [
        ("Florida Panthers", 3.4, 2.6, 32, 18),
        ("Nashville Predators", 2.6, 3.4, 18, 32),
    ], "NHL", ts)
    upsert_team_abbreviations(conn, NHL_CODES, "NHL", "site.api.espn.com", ts)
    ev = _future_event("KXNHLGAME", "NSH", "FLA")  # away=NSH, home=FLA (ticker order)
    _insert_market(conn, f"{ev}-NSH", ev, "KXNHLGAME", "NHL", 0.45, 0.48, ts)
    _insert_market(conn, f"{ev}-FLA", ev, "KXNHLGAME", "NHL", 0.51, 0.54, ts)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "slate": {}}
    cfg = _slate_cfg()
    ms.evaluate_market_slate(conn, cfg, kalshi_client=None, mode="mock",
                             summary=summary)
    game = conn.execute("SELECT league, away_team, home_team FROM games "
                        "WHERE source='kalshi_demo_event_ticker'").fetchone()
    assert game is not None and game[0] == "NHL"
    assert game[1] == "Nashville Predators" and game[2] == "Florida Panthers"
    sigs = conn.execute("SELECT ticker, strategy_id FROM signals").fetchall()
    assert sigs, "NHL slate emitted no signal"
    assert all(s[1] == STRATEGY_ID_SPORT_EXPANSION_SLATE for s in sigs)
    conn.close()


BUNDES_CODES = {"BVB": "Borussia Dortmund", "FCB": "Bayern Munich",
                "LEV": "Bayer Leverkusen", "RBL": "RB Leipzig",
                "WOB": "VfL Wolfsburg", "GLA": "Borussia Monchengladbach",
                "FRA": "Eintracht Frankfurt", "STU": "VfB Stuttgart"}


def test_bundesliga_3way_slate_builds_draw_leg_and_emits(tmp_path):
    ts = time.time()
    conn = _seeded_conn(tmp_path, [
        ("Bayern Munich", 2.9, 0.9, 13, 1),
        ("Borussia Dortmund", 2.1, 1.5, 9, 4),
    ], "Bundesliga", ts)
    conn.execute("UPDATE team_stats SET games_played=15, points_for=points_for/50*15, "
                 "points_against=points_against/50*15 WHERE league='Bundesliga'")
    conn.commit()
    upsert_team_abbreviations(conn, BUNDES_CODES, "Bundesliga", "site.api.espn.com", ts)
    ev = _future_event("KXBUNDESLIGAGAME", "BVB", "FCB")  # away BVB, home FCB
    _insert_market(conn, f"{ev}-BVB", ev, "KXBUNDESLIGAGAME", "Bundesliga", 0.27, 0.30, ts)
    _insert_market(conn, f"{ev}-FCB", ev, "KXBUNDESLIGAGAME", "Bundesliga", 0.52, 0.55, ts)
    _insert_market(conn, f"{ev}-TIE", ev, "KXBUNDESLIGAGAME", "Bundesliga", 0.24, 0.27, ts)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "slate": {}}
    cfg = _slate_cfg()
    ms.evaluate_market_slate(conn, cfg, kalshi_client=None, mode="mock",
                             summary=summary)
    game = conn.execute("SELECT league FROM games WHERE source='kalshi_demo_event_ticker'").fetchone()
    assert game is not None and game[0] == "Bundesliga"
    legs = conn.execute("SELECT ticker, side_team FROM markets WHERE game_id IS NOT NULL "
                        "ORDER BY ticker").fetchall()
    assert len(legs) == 3
    assert any(l[1] == "Draw" for l in legs)
    sigs = conn.execute("SELECT ticker, strategy_id, model_prob FROM signals").fetchall()
    assert len(sigs) == 3, f"expected one signal per leg, got {sigs}"
    assert all(s[1] == STRATEGY_ID_SPORT_EXPANSION_SLATE for s in sigs)
    draw_sig = [s for s in sigs if s[0].endswith("-TIE")][0]
    assert 0.05 < draw_sig[2] < 0.45  # Poisson draw mass, not a coin flip
    home_sig = [s for s in sigs if s[0].endswith("-FCB")][0]
    assert home_sig[2] > 0.55  # strong lambda edge over Dortmund
    conn.close()


def test_slate_refuses_wrong_leg_shapes(tmp_path):
    ts = time.time()
    conn = _seeded_conn(tmp_path, [("Florida Panthers", 3.4, 2.6, 32, 18),
                                   ("Nashville Predators", 2.6, 3.4, 18, 32)],
                        "NHL", ts)
    upsert_team_abbreviations(conn, NHL_CODES, "NHL", "site.api.espn.com", ts)
    # NHL (2-way) event carrying a spurious TIE leg -> refused, never guessed.
    ev = _future_event("KXNHLGAME", "NSH", "FLA")
    _insert_market(conn, f"{ev}-NSH", ev, "KXNHLGAME", "NHL", 0.45, 0.48, ts)
    _insert_market(conn, f"{ev}-FLA", ev, "KXNHLGAME", "NHL", 0.51, 0.54, ts)
    _insert_market(conn, f"{ev}-TIE", ev, "KXNHLGAME", "NHL", 0.20, 0.23, ts)
    out = ms.build_market_slate(conn, _slate_cfg())
    assert out["created"] == 0
    conn.close()

    conn2 = _seeded_conn(tmp_path, [("Bayern Munich", 2.9, 0.9, 13, 1),
                                    ("Borussia Dortmund", 2.1, 1.5, 9, 4)],
                         "Bundesliga", ts)
    upsert_team_abbreviations(conn2, BUNDES_CODES, "Bundesliga", "site.api.espn.com", ts)
    # Bundesliga (3-way) event missing its draw leg -> refused.
    ev2 = _future_event("KXBUNDESLIGAGAME", "BVB", "FCB")
    _insert_market(conn2, f"{ev2}-BVB", ev2, "KXBUNDESLIGAGAME", "Bundesliga", 0.27, 0.30, ts)
    _insert_market(conn2, f"{ev2}-FCB", ev2, "KXBUNDESLIGAGAME", "Bundesliga", 0.52, 0.55, ts)
    out2 = ms.build_market_slate(conn2, _slate_cfg())
    assert out2["created"] == 0
    conn2.close()


# ------------------------------------------------------------ position audit
def _audit_conn(tmp_path):
    conn = dbmod.connect(tmp_path / "audit.db")
    ts = time.time()
    for ticker, event in (("EV1-A", "EV1"), ("EV1-B", "EV1"), ("EV2-A", "EV2")):
        conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,source,retrieved_at) "
                     "VALUES(?,?,?,?,?)", (ticker, event, "KXTEST", "kalshi_demo", ts))
    conn.execute("INSERT INTO signals(id,ts,ticker,strategy_id,side,decision) "
                 "VALUES(1,?,?,?,?,'BET')", (ts, "EV1-A", "S1", "yes"))
    conn.execute("INSERT INTO signals(id,ts,ticker,strategy_id,side,decision) "
                 "VALUES(2,?,?,?,?,'BET')", (ts, "EV1-B", "S1", "no"))
    conn.commit()
    return conn


def _trade(conn, tid, ticker, side, *, status="executed", oid="oid-1",
           source="kalshi_demo", signal_id=1, placed_at=1798000000.0):
    conn.execute(
        "INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,status,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (tid, signal_id, f"coid-{tid}", ticker, side, 10, 0.50, 0.25, "S1",
         status, placed_at, oid, source))
    conn.commit()


def test_position_audit_clean_single(tmp_path):
    from savehumanity.position_audit import audit_open_positions
    conn = _audit_conn(tmp_path)
    _trade(conn, 1, "EV1-A", "yes")
    report = audit_open_positions(conn)
    assert report["ok"] and report["open_trades"] == 1
    conn.close()


def test_position_audit_detects_hedge_duplicate_orphan_dangling(tmp_path):
    from savehumanity.position_audit import (audit_open_positions,
                                             event_has_open_position,
                                             ticker_has_open_event_position)
    conn = _audit_conn(tmp_path)
    _trade(conn, 1, "EV1-A", "yes", oid="oid-1")
    _trade(conn, 2, "EV1-B", "no", oid="oid-2", signal_id=2)   # complementary leg = hedge
    _trade(conn, 3, "EV2-A", "yes", oid="oid-3")
    _trade(conn, 4, "EV2-A", "yes", oid="oid-4")               # stacked duplicate
    _trade(conn, 5, "GHOST-X", "yes", status="placed_local", oid=None, placed_at=None)  # orphan+dangling
    report = audit_open_positions(conn)
    assert not report["ok"]
    assert report["finding_counts"]["hedged_events"] == 1
    assert report["hedged_events"][0]["event_ticker"] == "EV1"
    assert report["finding_counts"]["duplicate_positions"] == 1
    assert report["finding_counts"]["orphan_unsent"] >= 1
    assert any(d["trade_id"] == 5 for d in report["dangling_market"])
    # Guards: any open position blocks the whole event, whichever leg asks.
    assert event_has_open_position(conn, "EV1")
    assert ticker_has_open_event_position(conn, "EV1-B")
    assert not event_has_open_position(conn, "EV-OTHER")
    conn.close()


def test_position_audit_exchange_correlation(tmp_path):
    from savehumanity.position_audit import audit_open_positions
    conn = _audit_conn(tmp_path)
    _trade(conn, 1, "EV1-A", "yes", oid="oid-real")
    exchange = {"orders_by_status": {"resting": [{"order_id": "oid-real"}],
                                     "executed": [], "canceled": []},
                "positions": []}
    report = audit_open_positions(conn, exchange=exchange)
    assert report["finding_counts"]["uncorrelated_exchange"] == 0
    empty = {"orders_by_status": {"resting": [], "executed": [], "canceled": []},
             "positions": []}
    report2 = audit_open_positions(conn, exchange=empty)
    assert report2["finding_counts"]["uncorrelated_exchange"] == 1
    conn.close()
