"""Regression tests for savehumanity.event_stats (session arena/e1d5d193).

Every expected value below is computed by hand in the comments, so a future
change to the statistics must either reproduce the arithmetic or update the
documented reasoning explicitly.
"""
import math

import pytest

from savehumanity import event_stats as es


def test_event_key_groups_both_sides_of_one_game():
    a = es.event_key_from_ticker("KXNBAGAME-26DEC25PHILAL-LAL")
    b = es.event_key_from_ticker("KXNBAGAME-26DEC25PHILAL-PHI")
    assert a == b == "KXNBAGAME-26DEC25PHILAL"
    assert es.event_key_from_ticker("SINGLETON") == "SINGLETON"
    assert es.event_key_from_ticker(None) == "UNKNOWN"


def test_event_key_prefers_explicit_event_ticker():
    row = {"ticker": "KXNBAGAME-26DEC25PHILAL-LAL", "event_ticker": "EVT-X"}
    assert es.event_key(row) == "EVT-X"


def test_count_unique_separates_signals_markets_events():
    rows = [
        {"ticker": "KXA-1-X"}, {"ticker": "KXA-1-X"}, {"ticker": "KXA-1-Y"},
        {"ticker": "KXA-2-Z"},
    ]
    c = es.count_unique(rows)
    assert c == {"signals": 4, "unique_markets": 3, "unique_events": 2}


def test_first_per_market_keeps_earliest_and_is_deterministic():
    rows = [
        {"id": 2, "ts": 20.0, "ticker": "M1", "model_prob": 0.9},
        {"id": 1, "ts": 10.0, "ticker": "M1", "model_prob": 0.4},
        {"id": 3, "ts": 5.0, "ticker": "M2", "model_prob": 0.6},
    ]
    kept = es.first_per_market(rows)
    assert {r["ticker"]: r["model_prob"] for r in kept} == {"M1": 0.4, "M2": 0.6}


def _resolved(ticker, pnl, stake):
    return {"ticker": ticker, "event_ticker": None, "pnl_usd": pnl, "stake_usd": stake}


def test_clustered_t_is_smaller_than_naive_t_when_signals_repeat():
    # Event A: 3 signals each +1 PnL, stake 2.  Event B: 1 signal -1, stake 2.
    # Event-level PnL = [3, -1]: mean 1, sd sqrt(8)=2.8284, t = 1/(2.8284/sqrt(2)) = 0.5
    # Signal-level PnL = [1,1,1,-1]: mean 0.5, sd 1.0, t = 0.5/(1/2) = 1.0
    rows = [_resolved("KXA-1-X", 1.0, 2.0), _resolved("KXA-1-Y", 1.0, 2.0),
            _resolved("KXA-1-Z", 1.0, 2.0), _resolved("KXB-9-W", -1.0, 2.0)]
    out = es.clustered_roi(rows, resamples=0)
    assert out["unique_events"] == 2
    assert out["signals"] == 4
    assert out["t_stat"] == pytest.approx(0.5, abs=1e-3)
    assert out["roi"] == pytest.approx(2.0 / 8.0, abs=1e-4)
    # Exact Student-t: naive t=1.0 with df=3 -> p=0.3910; clustered t=0.5 with df=1 -> p=0.7048
    # (df=1 is the Cauchy case, closed form 1 - 2/pi*atan(0.5)).
    assert out["naive_p_value"] == pytest.approx(0.3910, abs=1e-4)
    assert out["p_value"] == pytest.approx(1 - 2 / math.pi * math.atan(0.5), abs=1e-5)
    assert out["p_value"] > out["naive_p_value"]  # clustering weakens the claim here


def test_bootstrap_is_reproducible_and_brackets_point_estimate():
    rows = [_resolved(f"KX{i}-E{i}-X", (1.0 if i % 3 else -1.0), 2.0) for i in range(12)]
    a = es.clustered_roi(rows, resamples=300)
    b = es.clustered_roi(rows, resamples=300)
    assert a == b
    lo, hi = a["roi_ci95"]
    assert lo <= a["roi"] <= hi


def test_single_event_gets_no_bootstrap_interval():
    rows = [_resolved("KXA-1-X", 1.0, 2.0), _resolved("KXA-1-Y", 1.0, 2.0)]
    out = es.clustered_roi(rows, resamples=100)
    assert out["unique_events"] == 1
    assert out["roi_ci95"] == [None, None]
    assert out["p_value"] is None  # one event cannot estimate a variance


def test_empty_input_is_no_data_not_zero():
    out = es.clustered_roi([])
    assert out["roi"] is None and out["unique_events"] == 0 and out["signals"] == 0


def test_score_paired_perfect_model_vs_coinflip_market():
    # Each event has one market. Model A is essentially perfect; market B says 0.5.
    # Brier(B)=0.25 for every row, so the paired diff A-B is -0.25 on every
    # resample -> the 95% CI collapses to exactly [-0.25, -0.25].
    rows = []
    for i, y in enumerate([1, 0, 1, 1, 0, 0, 1, 0]):
        rows.append({"ticker": f"KXT{i}-EV{i}-A", "pa": float(y), "pb": 0.5, "y": y})
    out = es.score_paired(rows, "pa", "pb", "y", resamples=200)
    assert out["n_markets"] == 8
    assert out["unique_events"] == 8
    assert out["brier_b"] == pytest.approx(0.25, abs=1e-9)
    assert out["brier_a"] < 1e-9
    assert out["brier_diff_ci95"][0] == pytest.approx(-0.25, abs=1e-9)
    assert out["brier_diff_ci95"][1] == pytest.approx(-0.25, abs=1e-9)
    assert out["accuracy_a"] == 1.0
    # 4 YES / 4 NO outcomes; p=0.5 is read as YES (p>=0.5), so B is right on the 4 YES rows only.
    assert out["accuracy_b"] == pytest.approx(0.5, abs=1e-9)


def test_score_paired_clusters_repeats_of_one_event():
    # Event X has 5 correlated markets all answered perfectly by A; event Y has
    # 1 market that A gets wrong. Clustering means n_events=2, not 6.
    rows = [{"ticker": f"KXX-GAME1-M{i}", "pa": 0.9, "pb": 0.5, "y": 1} for i in range(5)]
    rows.append({"ticker": "KXY-GAME2-M0", "pa": 0.9, "pb": 0.5, "y": 0})
    out = es.score_paired(rows, "pa", "pb", "y", key=es.event_key, resamples=100)
    assert out["n_markets"] == 6
    assert out["unique_events"] == 2


def test_calibration_bins_and_ece():
    rows = [{"p": 0.1, "y": 0}, {"p": 0.15, "y": 0}, {"p": 0.9, "y": 1}, {"p": 0.95, "y": 0}]
    bins = es.calibration_bins(rows, "p", "y", bins=5)
    assert sum(b["n"] for b in bins) == 4
    ece = es.expected_calibration_error(bins)
    # bin 0.0-0.2: n=2 mean_pred 0.125 obs 0 gap -0.125 ; bin 0.8-1.0: n=2 mean 0.925 obs 0.5 gap -0.425
    assert ece == pytest.approx((2 / 4) * 0.125 + (2 / 4) * 0.425, abs=1e-4)


def test_describe_sample_uses_events_not_signals():
    assert es.describe_sample(0) == "NO DATA"
    assert es.describe_sample(5).startswith("NO EVIDENCE")
    assert es.describe_sample(20).startswith("DIRECTIONAL ONLY")
    assert es.describe_sample(31).startswith("TESTABLE")


def test_t_p_value_matches_closed_forms_and_critical_values():
    # df=1 is Cauchy: P(|T|>=t) = 1 - (2/pi) atan(t)
    for t in (0.5, 2.0, 10.0):
        assert es.t_two_sided_p(t, 1) == pytest.approx(1 - 2 / math.pi * math.atan(t), abs=1e-5)
    # textbook 5% critical values
    assert es.t_two_sided_p(2.228, 10) == pytest.approx(0.05, abs=2e-4)
    assert es.t_two_sided_p(2.042, 30) == pytest.approx(0.05, abs=2e-4)


def test_tiny_p_values_keep_significant_digits():
    p = es.t_two_sided_p(-10.262, 15)
    assert 0 < p < 1e-6  # must not collapse to 0.0 at fixed decimal rounding
