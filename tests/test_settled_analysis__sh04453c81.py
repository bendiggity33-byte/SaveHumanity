"""Offline tests for the pre-registered settled-market analysis (issue #280, arena/04453c81).

Synthetic data only.  Checks the frozen rules (entry, gates, strategies, split, calibration
pooling, verdict logic) and that a planted edge is detected while a null is not.
"""
from __future__ import annotations

import json
import random

import pytest

from savehumanity import settled_analysis__sh04453c81 as an
from savehumanity import settled_history__sh04453c81 as hist

OPEN = 1798000000  # arbitrary base epoch, 2026-12-21 (UTC)
DAY = 86400


def _rec(mid=0.5, spread=0.02, yes=True, volume=10.0, cat="Crypto", close=OPEN + 10 * DAY,
         life_days=5.0, entry_offset=3600, ticker=None):
    bid = round(mid - spread / 2, 4)
    ask = round(mid + spread / 2, 4)
    open_e = close - int(life_days * DAY)
    return {"ticker": ticker or f"T{close}-{mid}-{yes}", "category": cat,
            "close_epoch": close, "open_epoch": open_e, "yes": yes,
            "yes_bid": bid, "yes_ask": ask, "yes_mid": (bid + ask) / 2.0,
            "volume": volume, "entry_end_ts": close - entry_offset, "candle_period_min": 60}


# ---------- statistics helpers ----------------------------------------------------

def test_wilson_known_value():
    lo, hi = an.wilson(50, 100)
    assert lo == pytest.approx(0.4038, abs=1e-3) and hi == pytest.approx(0.5962, abs=1e-3)


def test_wilson_empty_is_none():
    assert an.wilson(0, 0) == (None, None)


def test_bootstrap_is_seeded_and_brackets_mean():
    vals = [0.2, -0.1, 0.05, -0.3, 0.4, 0.1] * 20
    a = an.bootstrap_means(vals, n_boot=500)
    b = an.bootstrap_means(vals, n_boot=500)
    assert a == b  # reproducible
    mean = sum(vals) / len(vals)
    assert an._quantile(a, 0.025) <= mean <= an._quantile(a, 0.975)


# ---------- strategies and gates ----------------------------------------------------

def test_longshot_fade_buys_no_at_executable_no_ask():
    r = _rec(mid=0.08, spread=0.02)
    side, cost = an.propose("S1_longshot_fade", r, [None] * 10)
    assert side == "NO" and cost == pytest.approx(1 - r["yes_bid"])
    assert an.propose("S1_longshot_fade", _rec(mid=0.5), [None] * 10) is None


def test_favorite_follow_buys_yes_at_ask_only_in_band():
    r = _rec(mid=0.9, spread=0.02)
    side, cost = an.propose("S2_favorite_follow", r, [None] * 10)
    assert side == "YES" and cost == pytest.approx(r["yes_ask"])
    assert an.propose("S2_favorite_follow", _rec(mid=0.99), [None] * 10) is None


def test_calibration_gap_needs_edge_and_fitted_bin():
    r = _rec(mid=0.12)
    q = [None] * 10
    assert an.propose("S3_calibration_gap", r, q) is None  # no fitted bin -> no trade
    q[1] = 0.40  # bin [0.1,0.2): q - ask = 0.40 - 0.13 = 0.27 -> buy YES
    side, _ = an.propose("S3_calibration_gap", r, q)
    assert side == "YES"
    q[1] = 0.10  # yes_bid - q = 0.11 - 0.10 = 0.01 < edge -> no NO trade
    assert an.propose("S3_calibration_gap", r, q) is None
    q[1] = 0.02  # yes_bid - q = 0.09 >= 0.05 -> buy NO
    side, cost = an.propose("S3_calibration_gap", r, q)
    assert side == "NO" and cost == pytest.approx(1 - r["yes_bid"])


def test_gates_are_cumulative_and_individually_checked():
    wide = _rec(mid=0.5, spread=0.10)
    assert an.gates_pass(wide, 0.5, 60, 0) is True
    assert an.gates_pass(wide, 0.5, 60, 1) is False          # G1 spread
    illiquid = _rec(mid=0.5, spread=0.02, volume=0.0)
    assert an.gates_pass(illiquid, 0.5, 60, 1) is True
    assert an.gates_pass(illiquid, 0.5, 60, 2) is False      # G2 traded
    assert an.gates_pass(_rec(mid=0.5), 0.02, 60, 3) is False  # G3 price band
    young = _rec(mid=0.5, life_days=1 / 24)                  # 1-hour life < 2h horizon? life=1h
    assert an.gates_pass(young, 0.5, 60, 4) is False         # G4 life


def test_gate_levels_are_nested():
    """A trade that passes k gates must pass every lower k (cumulative definition)."""
    rng = random.Random(7)
    for _ in range(300):
        r = _rec(mid=rng.random() * 0.98 + 0.01, spread=rng.choice([0.01, 0.05, 0.2]),
                 volume=rng.choice([0.0, 5.0]), life_days=rng.choice([0.04, 1.0, 5.0]))
        cost = r["yes_ask"]
        passes = [an.gates_pass(r, cost, 60, k) for k in range(5)]
        for k in range(1, 5):
            assert (not passes[k]) or passes[k - 1]


# ---------- split and calibration pooling -------------------------------------------

def test_split_is_chronological_60_40():
    recs = [_rec(close=OPEN + i, ticker=f"X{i}") for i in range(10)]
    train, test = an.split_train_test(recs)
    assert len(train) == 6 and len(test) == 4
    assert max(r["close_epoch"] for r in train) < min(r["close_epoch"] for r in test)


def test_calibration_pools_sparse_bins_outward_until_min_n():
    train = []
    for i in range(40):  # 40 markets in bin 5 (mid 0.5-0.6), half YES
        train.append(_rec(mid=0.55, yes=(i % 2 == 0), ticker=f"a{i}"))
    for i in range(3):   # 3 markets in bin 4 -> must pool with bin 5 or 3 to reach 30
        train.append(_rec(mid=0.45, yes=True, ticker=f"b{i}"))
    q, counts = an.fit_calibration(train)
    assert counts[5] == 40 and counts[4] == 3
    assert q[5] == pytest.approx(0.5)
    assert q[4] is not None and 0.0 <= q[4] <= 1.0  # pooled, not the raw 3-sample rate
    # Empty bin 0 pools outward (1,2,3,4,5) until n >= 30: n=43 (3 bin-4 + 40 bin-5), YES=3+20.
    assert q[0] == pytest.approx(23 / 43)
    # Too little data overall -> no fitted rate at all.
    assert an.fit_calibration(train[:2])[0][5] is None


# ---------- end-to-end on synthetic store ------------------------------------------

def _write_store(root, markets, entries):
    hist._write_gz_jsonl(str(root / hist.MARKETS_PATH), markets)
    hist._write_gz_jsonl(str(root / hist.ENTRIES_PATH), entries)


def _synthetic(root, n, p_yes_fn, mids, seed=20261228):
    rng = random.Random(seed)
    markets, entries = [], []
    for i in range(n):
        close = OPEN + i * 3600
        mid = mids[i % len(mids)]
        spread = 0.02
        bid, ask = round(mid - spread / 2, 4), round(mid + spread / 2, 4)
        yes = rng.random() < p_yes_fn(mid)
        ticker = f"KXSYN-{i:05d}"
        markets.append({"ticker": ticker, "category": "Crypto", "result": "yes" if yes else "no",
                        "open_epoch": close - 5 * DAY, "close_epoch": close,
                        "volume": 10.0, "market_type": "binary"})
        entries.append({"ticker": ticker, "horizon_min": 60, "status": "ok", "reason": "",
                        "candle_period_min": 60, "category": "Crypto",
                        "entry": {"end_ts": close - 3600, "yes_bid": bid, "yes_ask": ask,
                                  "age_s": 0, "two_sided": True}})
    _write_store(root, markets, entries)


def _run(tmp_path, monkeypatch):
    monkeypatch.setattr(an, "BOOTSTRAP_N", 300)
    return an.run_analysis(str(tmp_path))


def test_null_market_is_not_supported(tmp_path, monkeypatch):
    """Fair prices, outcomes drawn at the price: no configuration may be SUPPORTED."""
    _synthetic(tmp_path, 1500, lambda mid: mid, mids=[0.08, 0.2, 0.5, 0.7, 0.9])
    res = _run(tmp_path, monkeypatch)
    assert res["horizons"]["60"]["universe_n"] > 0
    assert all(v["verdict"] == "NOT SUPPORTED" for v in res["verdicts"])
    assert len(res["verdicts"]) == 20


def test_planted_underpricing_is_detected_by_control(tmp_path, monkeypatch):
    """Longshots (mid 0.10) actually resolve YES 30% of the time: buying YES at ask has edge."""
    _synthetic(tmp_path, 3000, lambda mid: 0.30 if mid < 0.2 else mid, mids=[0.10, 0.10, 0.10, 0.6])
    res = _run(tmp_path, monkeypatch)
    s0 = res["horizons"]["60"]["sweep"]["S0_always_yes_control"]["0"]["test"]
    assert s0["n"] >= 200
    assert s0["mean_return"] > 0
    # S1 (buy NO on longshots) must lose money on the same planted world
    s1 = res["horizons"]["60"]["sweep"]["S1_longshot_fade"]["0"]["test"]
    assert s1["mean_return"] < 0


def test_report_renders_all_sections(tmp_path, monkeypatch):
    _synthetic(tmp_path, 400, lambda mid: mid, mids=[0.2, 0.5, 0.8])
    res = _run(tmp_path, monkeypatch)
    md = an.render_report(res)
    for needle in ["Data coverage", "Calibration of entry mids", "Verdicts", "Sweep detail",
                   "H4 gate monotonicity", "Limitations", "break-even", "H1 calibration",
                   "H5 base rate", "Universe by sampler version"]:
        assert needle in md
    jpath, rpath = an.write_outputs(res, str(tmp_path))
    assert json.load(open(jpath))["verdicts"]
    assert open(rpath).read().startswith("# Settled-market gate sweep")


def test_base_rates_use_only_traded_decided_rows(tmp_path, monkeypatch):
    markets = [
        {"ticker": "A1", "category": "Crypto", "result": "yes", "volume": 5.0, "series_ticker": "KXA",
         "open_epoch": 0, "close_epoch": 10},
        {"ticker": "A2", "category": "Crypto", "result": "no", "volume": 1.0, "series_ticker": "KXA",
         "open_epoch": 0, "close_epoch": 20},
        {"ticker": "B1", "category": "Sports", "result": "no", "volume": 0.0, "series_ticker": "KXB",
         "open_epoch": 0, "close_epoch": 30},  # untraded: must not count
    ]
    hist._write_gz_jsonl(str(tmp_path / hist.MARKETS_PATH), markets)
    hist._write_gz_jsonl(str(tmp_path / hist.ENTRIES_PATH), [])
    br = an.base_rates(str(tmp_path))
    assert br["n_traded_decided"] == 2
    crypto = [r for r in br["by_category"] if r["key"] == "Crypto"][0]
    assert crypto["n"] == 2 and crypto["yes"] == 1 and crypto["yes_rate"] == 0.5


def test_empty_store_produces_zero_universe_without_crashing(tmp_path, monkeypatch):
    _write_store(tmp_path, [], [])
    res = _run(tmp_path, monkeypatch)
    assert res["horizons"]["60"]["universe_n"] == 0
    assert all(v["n_test"] == 0 for v in res["verdicts"])
    assert "Verdicts" in an.render_report(res)
