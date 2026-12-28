"""S-40-03 — deflated Sharpe: hand-computed moments and formula identities.

These tests pin the Bailey & López de Prado arithmetic so the report's §4e
can be trusted: correct skew/kurtosis conventions (the Mertens variance
term fails by a factor of two if raw and excess kurtosis are confused),
monotone deflation in the number of trials, and event-level aggregation
that respects the D-40-06 clustering lesson.
"""
from __future__ import annotations

import math

import pytest

from kalshi40 import deflated as D


def test_moments_hand_computed():
    m = D.moments([1.0, 2.0, 3.0, 4.0])
    assert m["n"] == 4
    assert m["mean"] == pytest.approx(2.5)
    # sample sd (ddof=1) of [1,2,3,4] = sqrt(5/3)
    assert m["sd"] == pytest.approx(math.sqrt(5 / 3), abs=1e-5)
    assert m["sharpe"] == pytest.approx(2.5 / math.sqrt(5 / 3), abs=1e-5)
    # symmetric series: skew exactly 0; m4/m2^2 = 2.5625/1.5625 = 1.64 raw
    assert m["skew"] == pytest.approx(0.0, abs=1e-9)
    assert m["kurtosis"] == pytest.approx(1.64, abs=1e-6)
    assert m["kurtosis_excess"] == pytest.approx(-1.36, abs=1e-6)


def test_moments_skew_sign():
    # one huge winner, many small losers -> strongly positive skew
    m = D.moments([-0.01] * 19 + [1.0])
    assert m["skew"] > 3.0
    m2 = D.moments([0.01] * 19 + [-1.0])
    assert m2["skew"] < -3.0


def test_psr_at_benchmark_is_one_half():
    # SR == benchmark -> z == 0 regardless of skew/kurtosis/sample size
    for skew, kurt in ((0.0, 0.0), (2.0, 30.0), (-1.5, -1.0)):
        assert D.probabilistic_sharpe(0.4, 0.4, 250, skew, kurt) == pytest.approx(0.5)


def test_psr_normal_returns_identity():
    # For normal returns the Mertens denominator is sqrt(1 + SR^2/2).
    # This fails if excess kurtosis is fed where raw kurtosis belongs.
    sr, n = 0.5, 100
    expected_z = sr * math.sqrt(n - 1) / math.sqrt(1 + sr**2 / 2)
    got = D.probabilistic_sharpe(sr, 0.0, n, 0.0, 0.0)
    assert got == pytest.approx(D.norm_cdf(expected_z), abs=1e-9)
    assert got > 0.9999


def test_expected_max_sharpe_grows_with_trials_and_variance():
    assert D.expected_max_sharpe(1, 0.04) == 0.0
    vals = [D.expected_max_sharpe(n, 0.04) for n in (2, 26, 366, 5000)]
    assert vals == sorted(vals) and vals[0] > 0
    assert D.expected_max_sharpe(366, 0.16) > D.expected_max_sharpe(366, 0.04)
    # doubling the sd of trial Sharpes doubles the benchmark
    assert D.expected_max_sharpe(366, 0.16) == pytest.approx(
        2 * D.expected_max_sharpe(366, 0.04))


def test_dsr_deflates_as_search_widens():
    sr, n, skew, kurt = 0.30, 500, 0.0, 0.0
    dsrs = []
    for n_trials in (1, 26, 366, 5000):
        sr0 = D.expected_max_sharpe(n_trials, 0.04)
        dsrs.append(D.probabilistic_sharpe(sr, sr0, n, skew, kurt))
    # N=1: benchmark is 0, so DSR == PSR vs zero
    assert dsrs[0] == pytest.approx(D.probabilistic_sharpe(sr, 0.0, n, skew, kurt))
    assert dsrs == sorted(dsrs, reverse=True)
    assert dsrs[-1] < 0.01


def test_negative_sharpe_never_survives():
    assert D.probabilistic_sharpe(-0.2, 0.0, 1000, 0.0, 0.0) < 0.5
    rec = D.deflated_for_series([-1.0, 2.0, -3.0, 1.0] * 25,
                                n_trials=366, expected_max=0.5)
    assert rec["dsr"] < 0.5
    assert rec["survives_deflation"] is False


def test_event_level_aggregation_reduces_observations():
    rows = [
        {"event_id": "e1", "ticker": "T1", "pnl": 0.10},
        {"event_id": "e1", "ticker": "T1", "pnl": -0.04},
        {"event_id": "e2", "ticker": "T1", "pnl": 0.02},
        {"event_id": "e3", "ticker": "T2", "pnl": -0.03},
    ]
    by_event = D.event_level_pnls(rows)
    assert len(by_event) == 3
    assert sum(by_event) == pytest.approx(0.05)  # aggregation preserves total PnL
    by_ticker = D.event_level_pnls(rows, group_by_ticker=True)
    assert len(by_ticker) == 2  # settlement view: e1+e2 are one market for T1


def test_attach_deflated_sharpe_end_to_end():
    def fake(sid, values):
        return {"strategy": {"sid": sid},
                "event_return_moments": D.moments(values)}

    import random

    rng = random.Random(7)
    # One genuinely strong series among many coin-flips: with N=366 the
    # best-of-N benchmark sits around SR 0.6, so GOOD (SR~0.9, n=600) must
    # clear it while the coin-flips and the loser must not.
    results = [
        fake("GOOD", [0.05, -0.01, 0.06, 0.02, -0.01, 0.07] * 100),
        fake("BAD", [-0.02, 0.01, -0.03, -0.01, 0.02, -0.04] * 100),
    ] + [fake(f"COIN{i}", [rng.gauss(0.0, 0.02) for _ in range(200)])
         for i in range(18)]
    summary = D.attach_deflated_sharpe(results, n_trials=366)
    assert summary["n_trials"] == 366
    assert summary["expected_max_sharpe"] > 0
    good, bad = results[0]["deflated"], results[1]["deflated"]
    assert good["dsr"] > 0.95 and good["survives_deflation"] is True
    assert good["dsr"] > bad["dsr"]
    assert bad["dsr"] < 0.5
    assert all(0.0 <= r["deflated"]["dsr"] <= 1.0 for r in results[1:])
    # re-attaching with a wider search can only deflate further (CLI pass)
    D.attach_deflated_sharpe(results, n_trials=5000)
    assert results[0]["deflated"]["dsr"] <= good["dsr"]


def test_attach_ignores_results_without_moments():
    results = [{"strategy": {"sid": "OLD"}}]
    D.attach_deflated_sharpe(results, n_trials=366)
    assert "deflated" not in results[0]


def test_tournament_attaches_deflated_records():
    from kalshi40.backtest import tournament
    from kalshi40.events import build_events
    from kalshi40.strategies import build_roster
    from kalshi40.testfixtures import build_jump_market

    events = build_events(build_jump_market(), {})
    if not events:
        pytest.skip("fixture produced no events")
    roster = [s for s in build_roster()
              if s.sid in {"K40-MOM-JUMP-H5", "K40-REV-JUMP-H5"}]
    out = tournament(roster, events, n_boot=40, include_ablations=False, null_draws=5)
    assert out["deflated_sharpe"]["n_trials"] == sum(len(s.ladder) + 1 for s in roster)
    for r in out["results"]:
        assert "deflated" in r and "event_return_moments" in r
        assert 0.0 <= r["deflated"]["dsr"] <= 1.0


def test_tiny_sample_sharpe_cannot_set_the_benchmark():
    # A 2-observation Sharpe of +5 must not inflate SR0 for the whole roster:
    # V is estimated from trials with >= MIN_OBS_FOR_VARIANCE observations.
    def fake(sid, values):
        return {"strategy": {"sid": sid},
                "event_return_moments": D.moments(values)}

    base = [fake(f"S{i}", [0.01, -0.02, 0.03, -0.01] * 25) for i in range(5)]
    s1 = D.attach_deflated_sharpe([dict(r) for r in base], n_trials=366)
    with_outlier = base + [fake("TINY", [10.0, 0.0])]
    s2 = D.attach_deflated_sharpe([dict(r) for r in with_outlier], n_trials=366)
    assert s1["expected_max_sharpe"] == s2["expected_max_sharpe"]
    assert s2["variance_basis"] == f"n_obs>={D.MIN_OBS_FOR_VARIANCE}"
    assert s2["n_sharpes_in_variance"] == 5


def test_null_theory_benchmark_bounds():
    records = [{"n_obs": 1000}, {"n_obs": 500}, {"n_obs": 10}]
    sr0, var = D.null_theory_benchmark(records, n_trials=366)
    # only the two >=30-obs trials count: V = mean(1/999, 1/499)
    assert var == pytest.approx((1 / 999 + 1 / 499) / 2)
    assert 0 < sr0 < 0.5
    # far below the cross-roster SR0 whenever real losers inflate V
    assert sr0 < D.expected_max_sharpe(366, 0.198)
