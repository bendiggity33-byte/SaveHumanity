"""Simulation: pinned HCA, estimator independence, unit sizing, parlay, luck."""
import math
import statistics

import pytest

from sh_arena8804f45e.simulation import (TeamStats, estimator_a_margin, estimator_b_margin,
                                     home_advantage_points, simulate_game, luck_z,
                                     parlay_price, legs_clearing_rate,
                                     blend_with_market, confidence_units, LEAGUE,
                                     norm_cdf)


def team(name="BOS", off=118.4, de=110.9, pace=99.1, base=116.3, n=12,
         wins=21, losses=8, seed=1):
    import random
    rng = random.Random(seed)
    return TeamStats(team=name, league="NBA", off_rating=off, def_rating=de, pace=pace,
                     pts_for=[round(base + rng.gauss(0, 9), 1) for _ in range(n)],
                     pts_against=[round(base + rng.gauss(0, 9), 1) for _ in range(n)],
                     wins=wins, losses=losses, games_played=wins + losses,
                     source_url="https://www.nba.com/stats/teams/boxscores-traditional")


def test_hca_is_pinned_to_measured_home_win_rate():
    for lg, cfg in LEAGUE.items():
        hca = home_advantage_points(lg)
        z = statistics.NormalDist().inv_cdf(cfg["home_win_rate"])
        assert hca == pytest.approx(z * cfg["sigma_margin"], abs=1e-3)
    # NBA sanity: ~1.5 points, not a free parameter
    assert 1.0 < home_advantage_points("NBA") < 2.2


def test_estimator_b_ignores_efficiency_ratings():
    a1 = estimator_b_margin(team(off=118, de=111), team("MIA", 111, 112, seed=2))
    a2 = estimator_b_margin(team(off=90, de=140), team("MIA", 111, 112, seed=2))
    assert a1["margin"] == pytest.approx(a2["margin"])   # B uses raw scores only
    b1 = estimator_a_margin(team(off=118, de=111), team("MIA", 111, 112))
    b2 = estimator_a_margin(team(off=90, de=140), team("MIA", 111, 112))
    assert b1 != b2


def test_simulation_reports_disagreement_as_headline_field():
    sim = simulate_game(team(), team("MIA", 110.9, 111.6, seed=3), "2026-12-25",
                        {"home": {}, "away": {}}, {})
    assert sim.disagreement == pytest.approx(abs(sim.est_a_margin - sim.est_b_margin), abs=1e-6)
    assert 0.01 <= sim.home_win_prob <= 0.99
    assert sim.fair_price_home + sim.fair_price_away == pytest.approx(1.0, abs=1e-6)


def test_rest_and_injury_adjustments_move_the_blend():
    base = simulate_game(team(), team("MIA", 110.9, 111.6, seed=3),
                         "2026-12-25", {"home": {}, "away": {}}, {})
    b2b = simulate_game(team(), team("MIA", 110.9, 111.6, seed=3),
                        "2026-12-25", {"home": {"b2b": True}, "away": {}}, {})
    assert b2b.blend_margin < base.blend_margin


def test_confidence_units_reference_is_one():
    cu = confidence_units(0.06, 0.0, 12.5)
    # reference edge with perfect agreement normalises to ~1 unit (capped at 3)
    assert 0.9 <= cu["units"] <= 3.0
    small = confidence_units(0.01, 5.0, 12.5)
    assert small["units"] < cu["units"]
    assert confidence_units(0.5, 0.0, 12.5)["units"] <= 3.0


def test_parlay_prints_naive_and_rho():
    out = parlay_price([0.7, 0.65, 0.6], 0.11, "points_same_team")
    assert out["naive_product"] == pytest.approx(0.7 * 0.65 * 0.6, abs=1e-9)
    assert out["rho_priced"] != out["naive_product"]
    assert 0.0 <= out["rho_priced"] <= 1.0
    neg = parlay_price([0.7, 0.65], -0.2, "opponent")
    assert neg["rho_priced"] < neg["naive_product"]


def test_cleared_9_of_10_detection():
    assert legs_clearing_rate([25, 26, 27, 28, 24, 30, 31, 22, 29, 26], 20)["cleared_9_of_10"]
    assert not legs_clearing_rate([25, 19, 27, 18, 24, 30, 17, 22, 16, 26], 20)["cleared_9_of_10"]


def test_luck_z_flags_outliers():
    # .500 underlying scoring, 24-5 record -> far above expectation
    lucky = team(base=112, wins=24, losses=5)
    lk = luck_z(lucky, "NBA")
    assert lk["z"] is not None and lk["z"] > 2 and lk["outside_noise_band"]
    # record matching expectation -> inside the noise band
    normal = team(base=112, wins=15, losses=14)
    nk = luck_z(normal, "NBA")
    assert abs(nk["z"]) < 2 and not nk["outside_noise_band"]


def test_market_prior_weights_use_logloss():
    out = blend_with_market(0.60, 0.55, model_logloss=0.60, market_logloss=0.60)
    assert out["weight_model"] == pytest.approx(0.5, abs=1e-6)
    better = blend_with_market(0.60, 0.55, model_logloss=0.50, market_logloss=0.62)
    assert better["weight_model"] > 0.5
    assert better["blended_prob"] > 0.55


def test_norm_cdf_symmetry():
    assert norm_cdf(0) == pytest.approx(0.5)
    assert norm_cdf(2) > 0.97
