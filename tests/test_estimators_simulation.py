import math
import pytest
from savehumanity.estimators import (adjusted_player_minutes, estimator_a,
                                     haversine_miles, luck_zscore, norm_cdf,
                                     norm_ppf, pinned_home_court_points,
                                     rest_profile)
from savehumanity.simulation import log_loss, simulate_game, blend_with_market


def test_norm_roundtrip():
    for p in (0.1, 0.3, 0.5, 0.7, 0.9):
        assert abs(norm_cdf(norm_ppf(p)) - p) < 1e-6


def test_pinned_hca_monotonic_in_home_win_rate():
    assert pinned_home_court_points(0.65, "NBA") > pinned_home_court_points(0.55, "NBA") > 0


def _team(pf_pg, pa_pg, gp=20, wins=12):
    return {"points_for": pf_pg * gp, "points_against": pa_pg * gp,
            "games_played": gp, "wins": wins, "losses": gp - wins}


def test_estimator_a_favours_better_team():
    r = estimator_a(_team(115, 108), _team(108, 115), "NBA", 0.59)
    assert r["home_win_prob"] > 0.5


def test_luck_zscore_sign():
    lucky = _team(100, 100, gp=40, wins=28)   # .700 wins on even points
    unlucky = _team(100, 100, gp=40, wins=12)
    assert luck_zscore(lucky, "NBA") > 2
    assert luck_zscore(unlucky, "NBA") < -2
    assert abs(luck_zscore(_team(110, 100, gp=40, wins=26), "NBA")) < 3


def test_rest_profile_b2b_and_3in4():
    sched = ["2026-12-20", "2026-12-22", "2026-12-23"]
    r = rest_profile(sched, "2026-12-24")
    assert r["back_to_back"] is True and r["three_in_four"] is True
    r2 = rest_profile(["2026-12-20"], "2026-12-24")
    assert r2["days_rest"] == 4 and r2["back_to_back"] is False


def test_haversine():
    assert haversine_miles(40.71, -74.0, 40.71, -74.0) == 0.0
    d = haversine_miles(41.88, -87.63, 47.61, -122.33)  # Chicago->Seattle
    assert 1500 < d < 1900


def test_injury_minutes_redistribution():
    players = [
        {"player_id": "P1", "team": "T", "name": "Star", "season_ppg": 30.0, "minutes_share": 0.30},
        {"player_id": "P2", "team": "T", "name": "Mate", "season_ppg": 15.0, "minutes_share": 0.25},
    ]
    out = adjusted_player_minutes(players, {"Star": "OUT"})
    star = next(p for p in out if p["player_id"] == "P1")
    mate = next(p for p in out if p["player_id"] == "P2")
    assert star["adj_expected_points"] == 0.0
    assert mate["adj_minutes_share"] > 0.25  # absorbed lost minutes


def _squad(prefix, base):
    shares = [0.28, 0.24, 0.20, 0.16, 0.12]  # sums to 1.0; ppgs sum to `base`
    ppgs = [base * s for s in shares]
    return [{"player_id": f"{prefix}{i}", "team": prefix, "name": f"{prefix} Player {i}",
             "season_ppg": round(ppg, 1), "season_sd": 4.0, "minutes_share": s}
            for i, (s, ppg) in enumerate(zip(shares, ppgs))]


def _sim(**kw):
    args = dict(league="NBA", home_players=_squad("H", 112), away_players=_squad("A", 108),
                home_base_ppg=112.0, away_base_ppg=108.0, exp_margin_a=4.0, injuries={},
                home_rest={"days_rest": 2, "back_to_back": False, "three_in_four": False},
                away_rest={"days_rest": 2, "back_to_back": False, "three_in_four": False},
                n_sims=4000, seed=7,
                prop_lines=[{"player_id": "H0", "line": 28.5, "side": "over"},
                            {"player_id": "H1", "line": 24.5, "side": "over"}])
    args.update(kw)
    return simulate_game(**args)


def test_simulation_deterministic_and_sane():
    r1, r2 = _sim(), _sim()
    assert r1["estimator_b_home_win"] == r2["estimator_b_home_win"]
    assert 0.4 < r1["estimator_b_home_win"] < 0.75
    assert r1["props"]["H0"]["edge_z"] == pytest.approx(
        (r1["props"]["H0"]["sim_mean"] - 28.5) / r1["props"]["H0"]["sim_sd"])
    assert 0.0 <= r1["props"]["H0"]["prob"] <= 1.0


def test_parlay_joint_vs_naive_printed():
    r = _sim()
    assert r["parlay"] is not None
    assert "naive_prob" in r["parlay"] and "measured_prob" in r["parlay"]
    # shared pace factor => joint differs from naive product (positively correlated here)
    assert r["parlay"]["measured_prob"] != r["parlay"]["naive_prob"]


def test_injury_swing_positive():
    healthy = _sim(injuries={})
    hurt = _sim(injuries={"H Player 0": "OUT"})
    assert hurt["injury_swing_home_win"] > 0.02
    assert hurt["expected_home_points"] < healthy["expected_home_points"]


def test_log_loss_and_blend():
    assert log_loss(0.9, 1) < log_loss(0.5, 1) < log_loss(0.1, 1)
    b = blend_with_market(0.7, 0.6, model_logloss=0.5, market_logloss=0.6)
    assert b["weights"]["model"] > b["weights"]["market"]  # better log-loss weighs more
    assert 0.6 < b["final_prob"] < 0.7
    assert blend_with_market(0.7, None, 0.5, 0.6)["final_prob"] == 0.7
