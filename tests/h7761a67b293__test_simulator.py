"""Tests for the simulation core: dual estimators, pinned home edge, luck, props, parlay pricing."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hd671d2fff09__simulator import (
    cleared_last_10,
    home_court_point_edge,
    luck_zscore,
    parlay_price,
    player_prop_prob,
    simulate_game,
)

HOME = {"team": "BOS", "pace": 99.1, "off_rtg": 118.6, "def_rtg": 110.2, "elo": 1560.0,
        "home_wins": 24, "home_games": 38, "season_wins": 52, "season_games": 74}
AWAY = {"team": "NYK", "pace": 97.8, "off_rtg": 115.9, "def_rtg": 111.4, "elo": 1530.0,
        "home_wins": 22, "home_games": 37, "season_wins": 47, "season_games": 74}


def test_home_edge_is_pinned_to_measured_rate():
    edge_55 = home_court_point_edge(0.55)
    edge_65 = home_court_point_edge(0.65)
    assert edge_65 > edge_55 > 0
    # 0.55 home-win rate -> ~2.4 points with scale 12
    assert abs(edge_55 - 2.4) < 0.15


def test_simulation_reports_two_estimators_and_disagreement():
    r = simulate_game(HOME, AWAY, home_court_point_edge(0.575), 0.62, n_sims=3000, seed=7)
    assert 0.0 <= r["estimator_a_win_prob"] <= 1.0
    assert 0.0 <= r["estimator_b_win_prob"] <= 1.0
    assert abs(r["disagreement"] - abs(r["estimator_a_win_prob"] - r["estimator_b_win_prob"])) < 1e-9
    assert r["mc_standard_error"] > 0
    assert r["n_sims"] == 3000


def test_injury_adjustments_reduce_home_expectation():
    base = simulate_game(HOME, AWAY, 2.4, 0.62, n_sims=2000, seed=3)
    hurt = simulate_game(HOME, AWAY, 2.4, 0.62, n_sims=2000, seed=3,
                         injury_adjustments=[{"team": "BOS", "player": "x", "points_delta": -3.0}])
    assert hurt["expected_margin"] < base["expected_margin"]


def test_luck_zscore_symmetry():
    assert abs(luck_zscore(50, 50, 100)) < 1e-9
    assert luck_zscore(60, 50, 100) > 0
    assert luck_zscore(40, 50, 100) < 0
    assert luck_zscore(0, 0, 0) == 0.0


def test_player_prop_prob_is_monotone_in_line():
    p = {"name": "A", "season_mean": 27.0, "season_std": 7.0, "career_mean": 26.0, "career_std": 7.0}
    assert player_prop_prob(p, 20.0)["p_over"] > player_prop_prob(p, 30.0)["p_over"]


def test_cleared_last_10_supports_both_shapes():
    assert cleared_last_10({"last10": [True] * 9 + [False]})
    assert not cleared_last_10({"last10": [True] * 8 + [False] * 2})
    assert cleared_last_10({"line": 20, "last_10_cleared": [21, 22, 23, 24, 25, 26, 27, 28, 29, 19]})
    assert not cleared_last_10({"line": 20, "last_10_cleared": [21, 22, 19, 24, 25, 18, 27, 28, 29, 30]})


def test_parlay_rho_adjustment_is_lower_than_naive():
    p = parlay_price([0.6, 0.6, 0.6], rho=0.1)
    assert abs(p["naive_product"] - 0.216) < 1e-9
    assert p["rho_adjusted"] < p["naive_product"]
    assert parlay_price([0.6], rho=0.0)["rho_adjusted"] == parlay_price([0.6], rho=0.0)["naive_product"]
