"""Regression tests for savehumanity.inference (event-clustered statistics).

Each test is hand-checkable. The key regression: repeated signals on one event
must not shrink the confidence interval the way independent rows would.
"""
import math
import random

import pytest

from savehumanity.inference import (brier, calibration_bins, cluster_bootstrap_mean,
                                    cluster_bootstrap_paired_diff, log_loss, max_drawdown,
                                    wilson_interval)


def test_brier_and_log_loss_hand_values():
    assert brier(0.8, 1) == pytest.approx(0.04)
    assert brier(0.8, 0) == pytest.approx(0.64)
    assert log_loss(0.5, 1) == pytest.approx(math.log(2))


def test_log_loss_is_finite_at_certainty():
    # A 0/1 forecast that is wrong must give a large but finite loss.
    assert math.isfinite(log_loss(1.0, 0))
    assert math.isfinite(log_loss(0.0, 1))


def test_wilson_interval_known_value():
    lo, hi = wilson_interval(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-3)
    assert hi == pytest.approx(0.7634, abs=1e-3)
    assert wilson_interval(0, 0) == (None, None)


def test_calibration_ece_zero_when_forecast_matches_rate():
    ps = [0.2] * 10
    ys = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]  # observed rate 0.1 vs mean forecast 0.2
    cal = calibration_bins(ps, ys, n_bins=5)
    assert cal["ece"] == pytest.approx(0.1, abs=1e-9)
    ys2 = [1, 0, 0, 0, 0] * 2  # observed rate 0.2 == forecast
    assert calibration_bins(ps, ys2, n_bins=5)["ece"] == pytest.approx(0.0, abs=1e-9)


def test_cluster_bootstrap_is_deterministic_for_a_seed():
    vals = [0.1, 0.4, -0.2, 0.3, 0.0, 0.5]
    cl = ["a", "a", "b", "c", "c", "d"]
    r1 = cluster_bootstrap_mean(vals, cl, n_boot=500, seed=7)
    r2 = cluster_bootstrap_mean(vals, cl, n_boot=500, seed=7)
    assert r1 == r2
    assert r1["n"] == 6 and r1["n_events"] == 4


def test_repeated_signals_on_one_event_do_not_inflate_significance():
    rng = random.Random(1)
    events = [f"g{i}" for i in range(20)]
    base = {e: rng.gauss(0.0, 1.0) for e in events}
    vals, cl = [], []
    for e in events:
        vals.append(base[e])
        cl.append(e)
    once = cluster_bootstrap_mean(vals, cl, n_boot=2000, seed=3)
    # the same 20 outcomes repeated 10x per event: 200 "signals", 20 events
    rep_vals, rep_cl = [], []
    for e, v in zip(events, vals):
        for _ in range(10):
            rep_vals.append(v)
            rep_cl.append(e)
    rep = cluster_bootstrap_mean(rep_vals, rep_cl, n_boot=2000, seed=3)
    assert rep["n"] == 200 and rep["n_events"] == 20
    width_once = once["ci_hi"] - once["ci_lo"]
    width_rep = rep["ci_hi"] - rep["ci_lo"]
    # Clustered CI is essentially unchanged by repetition...
    assert width_rep == pytest.approx(width_once, rel=0.15)
    # ...whereas a naive i.i.d. interval over the 200 rows would be ~sqrt(10) narrower.
    n = len(rep_vals)
    mean = sum(rep_vals) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in rep_vals) / (n - 1))
    naive_width = 2 * 1.96 * sd / math.sqrt(n)
    assert naive_width < 0.5 * width_rep


def test_single_event_gives_no_interval():
    r = cluster_bootstrap_mean([0.1, 0.2, 0.3], ["x", "x", "x"], n_boot=50)
    assert r["ci_lo"] is None and r["n_events"] == 1


def test_paired_diff_of_identical_series_is_zero():
    a = [0.2, 0.4, 0.6, 0.8]
    r = cluster_bootstrap_paired_diff(a, a, ["1", "2", "3", "4"], n_boot=200)
    assert r["mean"] == 0.0
    assert r["p_two_sided"] == pytest.approx(1.0)


def test_paired_diff_detects_a_consistently_better_series():
    a = [0.1] * 12
    b = [0.4] * 12
    cl = [f"e{i}" for i in range(12)]
    r = cluster_bootstrap_paired_diff(a, b, cl, n_boot=400)
    assert r["mean"] == pytest.approx(-0.3)
    assert r["ci_hi"] < 0
    assert r["p_two_sided"] < 0.05


def test_paired_diff_rejects_misaligned_inputs():
    with pytest.raises(ValueError):
        cluster_bootstrap_paired_diff([0.1, 0.2], [0.1], ["a", "b"])


def test_max_drawdown():
    # cumulative sums 1, -1, 2, 1. Running peaks 1, 1, 2, 2 give drawdowns
    # 0, 2, 0, 1, so the largest peak-to-trough fall is 2 (from 1 to -1).
    assert max_drawdown([1, -2, 3, -1]) == pytest.approx(2.0)
    assert max_drawdown([1, 1, 1]) == 0.0
