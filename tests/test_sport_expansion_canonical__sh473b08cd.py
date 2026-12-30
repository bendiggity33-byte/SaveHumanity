"""Canonical 8-sport prerequisites (session arena/473b08cd, issue #401).

Pins the evidenced mappings/wiring landed on main so the parallel
coverage lanes (#390/#391/#392/#394) dedupe against one source of truth:
series categorization, league prefixes, full-game fetch/resolution
series, ESPN Tier-B segments, estimator priors, geo-block labels,
draw-aware settlement, and the pipeline event-level duplicate guard.
No network, no credentials, no orders.
"""
from savehumanity import collectors, db as dbmod, pipeline
from savehumanity.category_gates import GEO_BLOCKED_CATEGORIES
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT, estimator_a
from savehumanity.kalshi_markets import (
    LEAGUE_PREFIXES, RESEARCH_RESOLUTION_SERIES, SPORTS_FULLGAME_SERIES,
    league_for)
from savehumanity.settlement import _side_won

CFG = Config()


# --------------------------------------------------------------- categorize
def test_sixth_wave_series_categorize_by_verified_titles():
    expected = {
        "KXPGATOUR-MAST27-BKOE": "Golf",          # "Masters: Koepka wins"
        "KXPREMMATCH-26DEC281200NORHAR-NOR": "Rugby",
        "KXBOXING-26DEC31KIRAVARGAS-VARGAS": "Boxing",
        "KXSIXKINGSMATCH-26DEC28ZVEDJO-ZVE": "Tennis",
        "KXWODIMATCH-26DEC282230UTTWCHHW-UTTW": "Cricket",
        "KXSERIECGAME-26DEC27X-Y": "Soccer",      # 3-leg incl. -TIE
        "KXMYSLGAME-26DEC27X-Y": "Soccer",
        "KXINDSLGAME-26DEC27X-Y": "Soccer",
        "KXHKPLGAME-26DEC27X-Y": "Soccer",
        "KXNHLGAME-27JAN01FLANSH-NSH": "NHL",     # pre-existing prefix
    }
    for ticker, cat in expected.items():
        assert categorize_series(ticker, CFG) == cat, ticker


def test_frozen_guards_survive_expansion():
    # GOLD (commodity) must never become Golf; GT20 is cricket, not WTA;
    # the frozen mystery series stays Other; Lowe's stays Companies.
    assert categorize_series("KXGOLD-26DEC31", CFG) == "Commodities"
    assert categorize_series("KXWT20MATCH-26DEC25X-Y", CFG) == "Cricket"
    assert categorize_series("KXQUICKSETTLE-X", CFG) == "Other"
    assert categorize_series("KXLOWE-26DEC31", CFG) == "Companies"
    assert categorize_series("KXINDSNOWM", CFG) == "Weather"  # snow, not soccer


def test_sport_token_heuristics_exact_segments_only():
    assert categorize_series("KXUFC-26DEC31X-Y", CFG) == "MMA"
    assert categorize_series("OTHER-MMA-MATCH", CFG) == "MMA"
    assert categorize_series("OTHER-GOLF-OPEN", CFG) == "Golf"
    assert categorize_series("OTHER-ATP-FINAL", CFG) == "Tennis"
    assert categorize_series("OTHER-BOXING-BOUT", CFG) == "Boxing"
    assert categorize_series("OTHER-RUGBY-UNION", CFG) == "Rugby"
    # glued series names are NOT token-matched (prefix map is authoritative)
    assert categorize_series("KXUFCMATCH-26", CFG) == "Other"


# ------------------------------------------------------------- league map
def test_league_prefixes_evidenced_only():
    assert league_for("KXNHLGAME", "KXNHLGAME-27JAN01FLANSH-NSH") == "NHL"
    assert league_for("KXSERIECGAME", "KXSERIECGAME-26DEC27X-Y") == "Soccer"
    assert league_for("KXPGATOUR", "KXPGATOUR-MAST27-BKOE") == "PGA Tour"
    assert league_for("KXBOXING", "KXBOXING-26DEC31X-Y") == "Boxing"
    # Indianapolis snow must not be labelled soccer via KXINDSLGAME:
    assert league_for("KXINDSNOWM", "KXINDSNOWM-X") is None
    # MMA has zero evidenced series: no prefix invented.
    assert league_for("KXUFC", "KXUFC-26-X") is None
    assert not any(v.startswith("MMA") for v in LEAGUE_PREFIXES.values())


def test_fullgame_series_fetched_and_swept_but_not_slate_routed():
    for s in ("KXNHLGAME", "KXBUNDESLIGAGAME", "KXSERIECGAME", "KXSERIEAGAME",
              "KXLALIGAGAME", "KXSCOTTISHPREMGAME", "KXMYSLGAME",
              "KXINDSLGAME", "KXHKPLGAME", "KXISRNLGAME"):
        assert s in SPORTS_FULLGAME_SERIES, s
        assert s in RESEARCH_RESOLUTION_SERIES, s
    # Unevidenced ticker (0 rows in tracked DB) is never polled:
    assert "KXEPLGAME" not in SPORTS_FULLGAME_SERIES
    # Slate/order routing stays frozen to the legacy five leagues:
    from savehumanity.market_slate import GAME_SERIES_LEAGUE
    assert not (set(GAME_SERIES_LEAGUE) & {"KXNHLGAME", "KXBUNDESLIGAGAME"})


# ------------------------------------------------------------------- ESPN
def test_espn_sport_map_expanded_segments_failsoft():
    for key in ("NHL", "EPL", "BUNDESLIGA", "ATP", "WTA", "PGA", "UFC"):
        assert key in collectors.SPORT_MAP, key
    # Boxing/rugby/cricket: no verified segment -> absent by design.
    for key in ("BOXING", "RUGBY", "CRICKET"):
        assert key not in collectors.SPORT_MAP
    data, prov = collectors.espn_scoreboard("NO_SUCH_SPORT", "20261230")
    assert data is None and "No ESPN mapping" in prov["error"]


def _standings(pf, pa):
    return {"entries": [{"team": {"displayName": "Team A", "id": "1"},
                         "stats": [{"name": "wins", "value": 3},
                                   {"name": "losses", "value": 1},
                                   {"name": "avgPointsFor", "value": pf},
                                   {"name": "avgPointsAgainst", "value": pa}]}]}


def test_no_basketball_shooting_defaults_on_non_basketball_lines():
    nba = collectors.parse_espn_team_lines(_standings(120.0, 110.0), "NBA")
    assert nba["Team A"]["p_two_pt_make"] == 0.36  # basketball keeps defaults
    nhl = collectors.parse_espn_team_lines(_standings(3.2, 2.8), "NHL")
    assert nhl["Team A"]["pf"] == 3.2
    assert "p_two_pt_make" not in nhl["Team A"]       # no fabricated profile
    assert "possessions_per_game" not in nhl["Team A"]


# -------------------------------------------------------------- estimators
def test_expanded_priors_present_legacy_unchanged():
    assert MARGIN_SD["NBA"] == 12.0 and PYTH_EXPONENT["NBA"] == 13.91
    for league in ("NHL", "Soccer", "Rugby Union", "Cricket T20", "Cricket ODI"):
        assert league in MARGIN_SD and league in PYTH_EXPONENT
    est = estimator_a({"points_for": 320, "points_against": 280,
                       "games_played": 100},
                      {"points_for": 290, "points_against": 300,
                       "games_played": 100},
                      "NHL", 0.55)
    assert est["sd"] == MARGIN_SD["NHL"] == 1.9  # goals, not the 12.0 default
    assert 0.0 < est["home_win_prob"] < 1.0


def test_new_sports_geo_blocked_research_only():
    for cat in ("Golf", "MMA", "Boxing", "Rugby", "NHL", "Soccer"):
        assert cat in GEO_BLOCKED_CATEGORIES


# ------------------------------------------------------------- settlement
def _won(side_team, side, hs, aws, ht="HomeFC", at="AwayFC"):
    trade = {"market_kind": "moneyline", "side_team": side_team, "side": side}
    game = {"home_score": hs, "away_score": aws,
            "home_team": ht, "away_team": at}
    return _side_won(trade, game)


def test_draw_does_not_pay_the_away_leg():
    # The pre-fix bug: a 1-1 draw scored as an AWAY win.
    assert _won("AwayFC", "yes", 1, 1) is False
    assert _won("HomeFC", "yes", 1, 1) is False
    assert _won(None, "yes", 1, 1) is False       # YES==home-win convention
    assert _won("AwayFC", "no", 1, 1) is True     # NO flips, as always


def test_draw_leg_pays_only_on_a_draw():
    assert _won("Draw", "yes", 1, 1) is True
    assert _won("tie", "yes", 0, 0) is True
    assert _won("Draw", "yes", 2, 1) is False
    assert _won("Draw", "yes", 1, 2) is False    # old code paid this as away
    assert _won("Draw", "no", 1, 1) is False


def test_decisive_results_unchanged():
    assert _won("HomeFC", "yes", 2, 1) is True
    assert _won("AwayFC", "yes", 1, 2) is True
    assert _won("AwayFC", "yes", 2, 1) is False
    assert _won(None, "yes", 2, 1) is True
    assert _won("HomeFC", "no", 1, 2) is True


# ------------------------------------------------------- pipeline dup guard
def _emit_capture_dup(conn, monkeypatch, ticker):
    captured = {}

    def fake_gates(**kw):
        captured.update(kw)
        return [{"gate_name": f"G{i}", "passed": True,
                 "value": None, "detail": "fixture"} for i in range(10)]

    monkeypatch.setattr(pipeline, "evaluate_gates", fake_gates)
    monkeypatch.setattr(
        pipeline, "decision_from_gates",
        lambda gates, cfg: {"decision": "REJECT", "n_pass": 10,
                            "reason": "fixture"})
    summary = {"signals": 0, "rejections": 0, "bets": 0, "errors": []}
    pipeline._emit_signal(
        conn, CFG, game={"game_id": "G1", "league": "NBA",
                         "home_team": "H", "away_team": "A"},
        ticker=ticker, strategy_id="SH-TEST-473B08CD", side="yes",
        p_final=0.70, market_p=0.50, price=0.50, disagreement=0.01,
        luck_z=0.0, n_sims=10000, mc_stderr=0.001, injury_swing=0.0,
        relied_out=False, spread=0.02, open_interest=1000, freshness={},
        provenance_ok=True, kalshi_client=None, summary=summary,
        mode="seed", sim={})
    return captured["duplicate_open_order"]


def _seed_event(conn, *, with_open_trade):
    ev = "KXNBAGAME-26DEC29LACIND"
    for tk in (f"{ev}-LAC", f"{ev}-IND"):
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,source)"
            " VALUES(?,?,?, 'kalshi_demo')", (tk, ev, "KXNBAGAME"))
    if with_open_trade:
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,"
            "decision,created_at) VALUES(0,'G0',?,'SH-OTHER','yes','BET',0)",
            (f"{ev}-LAC",))
        conn.execute(
            "INSERT INTO trades(signal_id,client_order_id,ticker,side,"
            "contracts,price_usd,units,strategy_id,status,kalshi_order_id,"
            "source) VALUES(?,?,?,?,1,0.5,1.0,'SH-OTHER','executed','OID-1',"
            "'kalshi_demo')",
            (cur.lastrowid, "other-coid-1", f"{ev}-LAC", "yes"))
    conn.commit()
    return f"{ev}-IND"


def test_pipeline_event_guard_blocks_second_position_in_event(tmp_path, monkeypatch):
    conn = dbmod.connect(tmp_path / "guard.db")
    ind = _seed_event(conn, with_open_trade=True)
    # Different ticker AND effectively opposite direction vs the open LAC
    # position — the old client_order_id-only check would have passed it.
    assert _emit_capture_dup(conn, monkeypatch, ind) is True
    conn.close()


def test_pipeline_event_guard_clear_when_event_empty(tmp_path, monkeypatch):
    conn = dbmod.connect(tmp_path / "clear.db")
    ind = _seed_event(conn, with_open_trade=False)
    assert _emit_capture_dup(conn, monkeypatch, ind) is False
    conn.close()
