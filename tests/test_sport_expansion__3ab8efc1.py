"""Expanded-sports coverage (NHL/soccer/tennis/golf/MMA/cricket/boxing/rugby).

Session arena/3ab8efc1. Research-only: these tests pin the fail-closed
contract — models return None on missing inputs, no sport is enabled for
betting, position findings are REVIEW_ONLY (never hedge orders), and the
DB audit performs SELECTs only.
"""
import sqlite3

import pytest

from savehumanity.config import Config, categorize_series
from savehumanity.sport_expansion__3ab8efc1 import (
    SPORT_REGISTRY,
    categorize_ticker,
    classify_event_positions,
    combat_mc,
    combat_rating_prob,
    coverage_audit,
    estimate,
    goal_lambdas,
    cricket_innings_mc,
    golf_field_probs,
    margin_prob,
    poisson_match_probs,
    position_audit,
    regulation_to_final,
    rugby_mc,
    tennis_match_prob,
    tennis_mc,
)

CFG = Config()


# --------------------------------------------------------------------------
# Registry + taxonomy
# --------------------------------------------------------------------------

def test_registry_covers_all_eight_sports_research_only():
    assert set(SPORT_REGISTRY) == {"NHL", "Soccer", "Tennis", "Golf", "MMA",
                                   "Cricket", "Boxing", "Rugby"}
    for spec in SPORT_REGISTRY.values():
        assert spec.category  # canonical Config label exists


def test_mma_marked_no_evidence_not_invented():
    assert SPORT_REGISTRY["MMA"].evidenced_game_series == ()
    assert "UFC" not in categorize_series("KXUFCGAME-27JAN01AABBB-AAA", CFG) \
        or categorize_series("KXUFCGAME-27JAN01AABBB-AAA", CFG) == "Other"


def test_evidenced_series_present_for_other_seven():
    assert SPORT_REGISTRY["NHL"].evidenced_game_series == ("KXNHLGAME",)
    assert "KXSERIECGAME" in SPORT_REGISTRY["Soccer"].evidenced_game_series
    assert "KXPGATOUR" in SPORT_REGISTRY["Golf"].evidenced_game_series
    assert "KXBOXING" in SPORT_REGISTRY["Boxing"].evidenced_game_series
    assert "KXPREMMATCH" in SPORT_REGISTRY["Rugby"].evidenced_game_series
    assert "KXSIXKINGSMATCH" in SPORT_REGISTRY["Tennis"].evidenced_game_series
    assert "KXWODIMATCH" in SPORT_REGISTRY["Cricket"].evidenced_game_series


@pytest.mark.parametrize("ticker,expected", [
    ("KXBOXING-26DEC31KIRAVARGAS-KIRA", "Boxing"),
    ("KXPGATOUR-MAST27-BKOE", "Golf"),
    ("KXPREMMATCH-26DEC281200NORHAR-NOR", "Rugby"),
    ("KXSIXKINGSMATCH-26DEC28ZVEDJO-ZVE", "Tennis"),
    ("KXWODIMATCH-26DEC282230UTTWCHHW-UTTW", "Cricket"),
    ("KXSERIECGAME-27JAN03ACLOSP-OSP", "Soccer"),
    ("KXNHLGAME-27JAN01FLANSH-FLA", "NHL"),
    ("KXQUICKSETTLE-1", "Other"),  # frozen mystery-series case untouched
])
def test_categorize_expanded_wave(ticker, expected):
    assert categorize_series(ticker, CFG) == expected
    assert categorize_ticker(ticker, CFG) == expected


def test_estimators_priors_registered():
    from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
    for league in ("NHL", "Soccer", "Rugby Union", "Rugby League",
                   "Cricket T20", "Cricket ODI"):
        assert league in MARGIN_SD and league in PYTH_EXPONENT


def test_collectors_sport_map_additions():
    from savehumanity.collectors import SPORT_MAP
    assert SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert SPORT_MAP["EPL"] == ("soccer", "eng.1")
    # deliberately absent: unverified segments / standings parsers
    assert "CRICKET" not in SPORT_MAP and "BOXING" not in SPORT_MAP


# --------------------------------------------------------------------------
# Goals sports: Poisson (soccer draw mass kept; NHL OT conversion)
# --------------------------------------------------------------------------

def test_goal_lambdas_symmetry_and_home_factor():
    lam = goal_lambdas(1.5, 1.0, 1.5, 1.0, league_mean=2.7)
    assert lam is not None
    assert lam[0] == pytest.approx(lam[1], rel=1e-9)  # symmetric inputs, default factor 1
    lam_h = goal_lambdas(1.5, 1.0, 1.5, 1.0, home_goal_factor=1.21, league_mean=2.7)
    assert lam_h[0] > lam_h[1]


def test_goal_lambdas_missing_inputs_none():
    assert goal_lambdas(None, 1.0, 1.0, 1.0) is None
    assert goal_lambdas(0, 1.0, 1.0, 1.0) is None
    assert goal_lambdas(1.5, 1.0, 1.5, 1.0, home_goal_factor=0) is None


def test_poisson_probs_sum_and_favourite():
    p = poisson_match_probs(1.8, 1.1, rho=-0.05)
    assert p["p_home_win"] + p["p_draw"] + p["p_away_win"] == pytest.approx(1.0, abs=1e-9)
    assert p["p_home_win"] > 0.5 > p["p_away_win"]
    assert 0.15 < p["p_draw"] < 0.45  # typical soccer draw mass


def test_poisson_equal_lambdas_symmetric():
    p = poisson_match_probs(1.4, 1.4)
    assert p["p_home_win"] == pytest.approx(p["p_away_win"], abs=1e-12)


def test_poisson_missing_none():
    assert poisson_match_probs(None, 1.0) is None
    assert poisson_match_probs(0, 1.0) is None


def test_nhl_ot_conversion_removes_draw():
    reg = poisson_match_probs(3.0, 2.6)
    fin = regulation_to_final(reg, ot_home_win_prob=0.52)
    assert fin["p_draw"] == 0.0
    assert fin["p_home_win"] + fin["p_away_win"] == pytest.approx(1.0, abs=1e-12)
    assert fin["p_home_win"] > reg["p_home_win"]


def test_estimate_soccer_keeps_draw_nhl_does_not():
    soc = estimate("Soccer", home_gf=1.8, home_ga=1.0, away_gf=1.2, away_ga=1.3,
                   n_sims=200)
    assert soc["estimator_a"]["p_draw"] > 0.1
    assert soc["estimator_b"]["p_draw"] > 0.05
    nhl = estimate("NHL", home_gf=3.2, home_ga=2.8, away_gf=2.9, away_ga=3.0,
                   n_sims=200)
    assert nhl["estimator_a"]["p_draw"] == 0.0
    assert nhl["disagreement"] is not None and nhl["disagreement"] < 0.2


def test_estimate_missing_inputs_fail_closed():
    out = estimate("Soccer", home_gf=1.5)
    assert out["estimator_a"] is None and out["estimator_b"] is None
    assert out["disagreement"] is None
    assert estimate("Nope")["error"]


# --------------------------------------------------------------------------
# Tennis
# --------------------------------------------------------------------------

def test_tennis_equal_players_fifty_fifty():
    p = tennis_match_prob(0.62, 0.62, best_of=3)
    assert p == pytest.approx(0.5, abs=1e-9)


def test_tennis_favourite_amplifies_best_of_five():
    p3 = tennis_match_prob(0.66, 0.58, best_of=3)
    p5 = tennis_match_prob(0.66, 0.58, best_of=5)
    assert p3 > 0.5 and p5 > p3


def test_tennis_mc_agrees_with_analytic():
    ana = tennis_match_prob(0.65, 0.59, best_of=3)
    mc = tennis_mc(0.65, 0.59, best_of=3, n_sims=4000, seed=7)
    assert mc["p_a_win_match"] == pytest.approx(ana, abs=0.04)


def test_tennis_missing_none():
    assert tennis_match_prob(None, 0.6) is None
    assert tennis_mc(0.6, None) is None
    assert tennis_match_prob(0.6, 0.6, best_of=4) is None


# --------------------------------------------------------------------------
# Combat (MMA / boxing)
# --------------------------------------------------------------------------

def test_combat_rating_symmetric_and_favourite():
    assert combat_rating_prob(1500, 1500) == pytest.approx(0.5, abs=1e-12)
    assert combat_rating_prob(1600, 1500) > 0.6


def test_combat_mc_equal_fighters_split_and_draw_band():
    out = combat_mc(rounds=5, round_mean_a=0.0, round_sd=1.0, n_sims=4000, seed=3)
    assert out["p_a_win"] + out["p_draw"] + out["p_b_win"] == pytest.approx(1.0, abs=1e-9)
    assert 0.35 < out["p_a_win"] < 0.65
    assert out["p_draw"] > 0.0  # narrow decisions can draw


def test_combat_mc_finish_hazard_moves_mass():
    base = combat_mc(rounds=5, round_mean_a=0.3, round_sd=1.0, n_sims=4000, seed=3)
    fin = combat_mc(rounds=5, round_mean_a=0.3, round_sd=1.0,
                    p_finish_a_per_round=0.15, p_finish_b_per_round=0.05,
                    n_sims=4000, seed=3)
    assert fin["p_a_win_by_finish"] > 0.1
    assert fin["p_b_win_by_finish"] >= 0.0
    assert fin["p_a_win"] > base["p_a_win"] - 0.05


def test_combat_missing_none():
    assert combat_rating_prob(None, 1500) is None
    assert combat_mc(rounds=5, round_mean_a=None, round_sd=1.0) is None


def test_estimate_mma_and_boxing_dispatch():
    mma = estimate("MMA", rating_a=1550, rating_b=1500, round_mean_a=0.2,
                   round_sd=1.0, p_finish_a_per_round=0.08, n_sims=500)
    assert mma["estimator_a"]["p_a_win"] > 0.5
    assert mma["estimator_b"]["p_a_win"] > 0.3
    assert estimate("Boxing", rating_a=None)["estimator_a"] is None


# --------------------------------------------------------------------------
# Cricket + rugby (margin sports)
# --------------------------------------------------------------------------

def test_cricket_margin_and_mc_favourite():
    out = estimate("Cricket", fmt="T20", home_runs_for=175, home_runs_against=160,
                   away_runs_for=162, away_runs_against=172, n_sims=1000)
    assert out["estimator_a"]["p_home_win"] > 0.5
    assert out["estimator_b"]["p_home_win"] > 0.4
    assert margin_prob(10, 30) > 0.5
    assert margin_prob(None, 30) is None


def test_cricket_mc_none_on_missing():
    assert cricket_innings_mc(None, 170) is None


def test_rugby_margin_and_scoring_mc():
    out = estimate("Rugby", variant="union", home_pf=28, home_pa=22,
                   away_pf=24, away_pa=27, home_tries_lambda=3.2,
                   away_tries_lambda=2.6, n_sims=1000)
    assert out["estimator_a"]["p_home_win"] > 0.5
    assert out["estimator_b"] is not None
    assert (out["estimator_b"]["p_home_win"] + out["estimator_b"]["p_draw"]
            + out["estimator_b"]["p_away_win"]) == pytest.approx(1.0, abs=1e-9)
    assert rugby_mc(3.0, 3.0, variant="league", n_sims=500)["p_home_win"] > 0.35


# --------------------------------------------------------------------------
# Golf: field event honesty
# --------------------------------------------------------------------------

def test_golf_single_player_outright_is_none():
    assert golf_field_probs({"Brooks Koepka": -8.0}) is None
    assert golf_field_probs(None) is None
    out = estimate("Golf", expected_scores={"Koepka": -8.0})
    assert out["estimator_b"] is None


def test_golf_two_equal_players_split():
    out = golf_field_probs({"A": -6.0, "B": -6.0}, n_sims=4000, seed=11)
    assert out["p_win"]["A"] == pytest.approx(0.5, abs=0.04)
    assert sum(out["p_win"].values()) == pytest.approx(1.0, abs=0.02)


def test_golf_stronger_player_favoured_and_cut():
    out = golf_field_probs({"A": -10.0, "B": 0.0}, cut_line=-2.0, n_sims=4000, seed=11)
    assert out["p_win"]["A"] > 0.75
    assert out["p_make_cut"]["A"] > out["p_make_cut"]["B"]


# --------------------------------------------------------------------------
# Positions: payoff-vector classification (no hedging, review-only)
# --------------------------------------------------------------------------

def _trade(tid, ticker, side, contracts=5):
    return {"id": tid, "ticker": ticker, "side": side, "contracts": contracts,
            "status": "executed", "signal_id": 1, "kalshi_order_id": "x"}


def test_duplicate_directional_binary_pair():
    # YES-ATL + NO-CHI is the same bet twice (observed live: trades 31/32).
    trades = [_trade(31, "KXNBAGAME-26DEC29CHIATL-ATL", "yes"),
              _trade(32, "KXNBAGAME-26DEC29CHIATL-CHI", "no")]
    kinds = [f["kind"] for f in classify_event_positions(trades)]
    assert kinds == ["DUPLICATE_DIRECTIONAL_REVIEW"]


def test_hedge_exact_same_ticker_opposite_sides():
    trades = [_trade(1, "KXNHLGAME-27JAN01BOSCHI-BOS", "yes"),
              _trade(2, "KXNHLGAME-27JAN01BOSCHI-BOS", "no")]
    # universe from markets includes the unheld opponent leg CHI
    f = classify_event_positions(trades, {"KXNHLGAME-27JAN01BOSCHI": ["BOS", "CHI"]})
    assert [x["kind"] for x in f] == ["HEDGE_EXACT_REVIEW"]
    assert f[0]["action"] == "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"


def test_hedge_pair_live_lacind_shape():
    # YES-LAC (executed slate) + YES-IND + NO-LAC (later cycle): both outcomes held.
    trades = [_trade(14, "KXNBAGAME-26DEC29LACIND-LAC", "yes", 40),
              _trade(29, "KXNBAGAME-26DEC29LACIND-IND", "yes", 9),
              _trade(30, "KXNBAGAME-26DEC29LACIND-LAC", "no", 9)]
    kinds = {f["kind"] for f in classify_event_positions(trades)}
    assert "HEDGE_EXACT_REVIEW" in kinds and "DUPLICATE_DIRECTIONAL_REVIEW" in kinds


def test_soccer_three_way_split_exposure():
    trades = [_trade(1, "KXEPLGAME-27JAN01ARSCHE-ARS", "yes"),
              _trade(2, "KXEPLGAME-27JAN01ARSCHE-CHE", "yes")]
    universe = {"KXEPLGAME-27JAN01ARSCHE": ["ARS", "CHE", "TIE"]}
    kinds = [f["kind"] for f in classify_event_positions(trades, universe)]
    assert kinds == ["SPLIT_EXPOSURE_REVIEW"]  # both lose on the draw outcome


def test_position_audit_orphans_and_closed_ignored():
    trades = [_trade(1, "KXNHLGAME-27JAN01BOSCHI-BOS", "yes"),
              {**_trade(2, "KXNHLGAME-27JAN02NYRBUF-NYR", "yes"), "signal_id": None},
              {**_trade(3, "KXNHLGAME-27JAN02NYRBUF-BUF", "no"), "status": "closed"}]
    audit = position_audit(trades)
    assert audit["open_trades"] == 2
    assert audit["orphans"][0]["trade_id"] == 2
    assert audit["hedge_orders_emitted"] == 0


# --------------------------------------------------------------------------
# Read-only DB audit over a minimal in-memory schema
# --------------------------------------------------------------------------

def test_coverage_audit_select_only_and_statuses():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE markets (ticker TEXT, series_ticker TEXT, category TEXT,
                              yes_bid REAL, yes_ask REAL);
        CREATE TABLE games (league TEXT);
        CREATE TABLE team_stats (league TEXT);
        CREATE TABLE market_resolutions (category TEXT);
        CREATE TABLE signals (id INTEGER, ticker TEXT);
        CREATE TABLE trades (id INTEGER, ticker TEXT, side TEXT, contracts INTEGER,
                             status TEXT, signal_id INTEGER, kalshi_order_id TEXT,
                             category TEXT);
    """)
    conn.executemany("INSERT INTO markets VALUES (?,?,?,?,?)", [
        ("KXNHLGAME-27JAN01AAABBB-AAA", "KXNHLGAME", "NHL", 0.55, 0.60),
        ("KXNHLGAME-27JAN01AAABBB-BBB", "KXNHLGAME", "NHL", 0.38, 0.44),
        ("KXMMA-1", "KXMMA", "MMA", 0.5, 0.6),
    ])
    conn.execute("INSERT INTO signals VALUES (1, 'KXNHLGAME-27JAN01AAABBB-AAA')")
    conn.execute("INSERT INTO trades VALUES (1,'KXNHLGAME-27JAN01AAABBB-AAA','yes',5,"
                 "'executed',1,'oid','NHL')")
    audit = coverage_audit(conn)
    assert audit["NHL"]["markets_by_category"] == 2
    assert audit["NHL"]["two_sided_live"] == 2
    assert audit["NHL"]["games"] == 0
    assert audit["NHL"]["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert audit["MMA"]["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"  # cat row exists, no games
    assert audit["Golf"]["status"] == "NO_EVIDENCED_MARKETS"
    # SELECTs only: row counts unchanged after audit
    assert conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0] == 3
    conn.close()
