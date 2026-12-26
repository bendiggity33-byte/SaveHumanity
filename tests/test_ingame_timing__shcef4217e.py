"""Within-game win-probability dynamics and injury timing (session cef4217e).

`simulation.simulate_game` reports an injury trajectory that spreads the impact
uniformly across quarters, which hides the question the brief actually asks:
does the *timing* of an injury change the game? These tests pin the
normal-approximation path, the onset scenarios, and the seeded game-flow stats.
"""
import pytest

from savehumanity.ingame import (analyse_game, comeback_risk, injury_timing_scenarios,
                                 pregame_win_prob, win_prob_at, win_prob_path)


def test_pregame_prob_is_symmetric_and_bounded():
    assert pregame_win_prob(0.0, 12.0) == pytest.approx(0.5)
    assert pregame_win_prob(24.0, 12.0) > 0.95
    assert pregame_win_prob(-24.0, 12.0) < 0.05


def test_same_lead_is_worth_more_late():
    # +6 margin with 3/4 of the game left vs 1/4 left
    early = win_prob_at(6.0, 12.0, 0.75)
    late = win_prob_at(6.0, 12.0, 0.25)
    assert early < late < 1.0
    assert win_prob_at(6.0, 12.0, 0.0) == 1.0, "at the whistle a lead is decisive"
    assert win_prob_at(-6.0, 12.0, 0.0) == 0.0


def test_path_starts_at_a_coin_flip_and_ends_at_the_pregame_prob():
    path = win_prob_path(mu_home=4.0, sd_full=12.0)
    assert path[0]["home_win_prob"] == pytest.approx(0.5)
    assert path[-1]["checkpoint"].startswith("final")
    # the path rounds to 4 dp for display
    assert path[-1]["home_win_prob"] == pytest.approx(pregame_win_prob(4.0, 12.0), abs=1e-4)
    assert path[0]["expected_margin"] == 0.0 and str(path[0]["expected_margin"]) == "0.0"


def test_later_injury_is_worth_less():
    """The same injury hurts more at tip-off than at the start of Q4."""
    res = injury_timing_scenarios(home_exp_healthy=112.0, away_exp_healthy=108.0,
                                 home_exp_injured=104.0, away_exp_injured=108.0,
                                 sd_full=12.0)
    probs = {s["onset"]: s["home_win_prob"] for s in res["scenarios"]}
    assert probs["tip-off"] < probs["halftime"] < probs["start of Q4"]
    assert res["healthy_win_prob"] > probs["start of Q4"], "no injury beats every onset"
    assert res["win_prob_spread_across_onsets"] == pytest.approx(
        max(probs.values()) - min(probs.values()), abs=1e-4)


def test_comeback_risk_is_seeded_and_reproducible():
    a = comeback_risk(mu_home=4.0, sd_full=12.0, n_games=2000, seed=7)
    b = comeback_risk(mu_home=4.0, sd_full=12.0, n_games=2000, seed=7)
    assert a == b, "seeded MC must be reproducible for CI"
    assert 0.0 < a["halftime_lead_lost_share"] < 1.0
    assert a["max_abs_half_to_final_swing"] >= a["mean_abs_half_to_final_swing"]


def test_analyse_game_covers_both_paths_and_labels_itself():
    res = analyse_game(home_exp_healthy=114.0, away_exp_healthy=110.0,
                       home_exp_injured=110.0, away_exp_injured=110.0,
                       sd_full=12.0, n_games=1000)
    assert len(res["healthy_path"]) == len(res["injured_path"]) == 5
    assert res["healthy_path"][-1]["home_win_prob"] > res["injured_path"][-1]["home_win_prob"]
    assert "model" in res["model_note"] and "not measured" in res["model_note"]
