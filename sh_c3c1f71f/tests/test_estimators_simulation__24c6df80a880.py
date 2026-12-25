import math

from sh_c3c1f71f import sportsdata
from sh_c3c1f71f.estimators import (MarketAnchoredEstimator, PowerEstimator,
                                     blend, disagreement, log_loss_weights,
                                     norm_cdf, norm_ppf)
from sh_c3c1f71f.model_core import GameResult
from sh_c3c1f71f.pipeline import _to_game_results
from sh_c3c1f71f.simulation import (simulate_game, simulate_prop,
                                    simulate_weather, value_vs_market)


def _results():
    rows = sportsdata.load_fixture("results-history")["games"]
    return _to_game_results(rows)


def _teams():
    return sportsdata.load_fixture("teams")["teams"]


def test_estimator_a_fit_and_pinned_hca():
    est = PowerEstimator()
    info = est.fit(_results())
    assert info["games"] > 100
    # HCA pinned to the measured home-win rate, not fitted per team
    hwr = est.home_win_rate
    hca = est.pinned_hca_points()
    assert 0.4 < hwr < 0.7
    expected = norm_ppf(hwr) * est.margin_sigma
    assert abs(hca - expected) < 1e-9


def test_estimator_a_predict_uses_context():
    est = PowerEstimator()
    results = _results()
    est.fit(results)
    out = est.predict("OKC", "PHX", "2026-12-25", results)
    assert 0.0 < out["prob_home"] < 1.0
    ctx = out["context"]["home"]
    assert "rest_days" in ctx and "travel_km" in ctx and "b2b" in ctx


def test_estimator_b_market_anchored_independent():
    eb = MarketAnchoredEstimator()
    eb.set_team_stats(_teams())
    out = eb.predict("OKC", "PHX", 60)
    assert 0.03 <= out["prob"] <= 0.97
    # anchored near the devigged market with a bounded stat adjustment
    assert abs(out["prob"] - out["p_market_devig"]) <= eb.STAT_WEIGHT + 1e-9
    away = eb.predict("OKC", "PHX", 60, is_home_side=False)
    assert away["stat_z"] == -out["stat_z"]


def test_disagreement_is_headline_blend_underneath():
    d = disagreement(0.62, 0.55)
    assert abs(d - 0.07) < 1e-9
    w = log_loss_weights(0.2, 0.3)
    assert abs(sum(w) - 1.0) < 1e-9
    assert w[0] > w[1]  # better (lower-brier) estimator gets more weight
    assert abs(blend(0.6, 0.4, 0.5, 0.5) - 0.5) < 1e-12


def test_luck_zscores_structure():
    est = PowerEstimator()
    results = _results()[:120]
    est.fit(results)
    z = est.luck_zscores(results)
    assert z and all(-5 < v["z"] < 5 for v in z.values())
    assert all("expected_wins" in v for v in z.values())


def test_simulate_game_sane():
    stats = {t["team"]: t for lg in _teams().values() for t in lg}
    out = simulate_game("OKC", "PHX", "NBA", stats, n_sims=1500, seed=7)
    assert out["n_sims"] == 1500
    assert 0.45 < out["p_home"] < 0.95  # OKC >> PHX
    assert out["expected_score"]["home"] > out["expected_score"]["away"] - 15
    out2 = simulate_game("PHX", "OKC", "NBA", stats, n_sims=1500, seed=8)
    assert out2["p_home"] < 0.55


def test_simulate_game_injury_adjustment():
    stats = {t["team"]: t for lg in _teams().values() for t in lg}
    base = simulate_game("OKC", "PHX", "NBA", stats, n_sims=1200, seed=3)
    hurt = simulate_game("OKC", "PHX", "NBA", stats, n_sims=1200, seed=3,
                         rating_adj={"OKC": -12.0})
    assert hurt["p_home"] < base["p_home"]


def test_simulate_prop_and_minutes_factor():
    out = simulate_prop("P", "points", 20.0, 24.0, 22.0, 6.0, n_sims=3000, seed=1)
    assert 0.6 < out["p_over"] < 0.85
    out_out = simulate_prop("P", "points", 20.0, 24.0, 22.0, 6.0,
                            minutes_factor=0.0, n_sims=100, seed=1)
    assert out_out["p_over"] == 0.0 and out_out["skipped"]


def test_simulate_weather_matches_analytic():
    out = simulate_weather("NYC", 45.0, 45.0, 3.0, n_sims=20000, seed=2)
    assert abs(out["p_over"] - 0.5) < 0.02
    assert abs(out["analytic_p_over"] - 0.5) < 1e-6
    lo = simulate_weather("NYC", 45.0, 41.0, 3.0, n_sims=20000, seed=3)
    assert lo["p_over"] < 0.15


def test_value_vs_market_fees():
    v = value_vs_market(0.60, 50)
    # ev = 0.60 - 0.50 - 0.07*0.5*0.5 = 0.0825
    assert abs(v["ev"] - 0.0825) < 1e-9
    assert v["edge_c"] == 10.0


def test_norm_roundtrip():
    for p in (0.05, 0.25, 0.5, 0.75, 0.95):
        assert abs(norm_cdf(norm_ppf(p)) - p) < 1e-3
