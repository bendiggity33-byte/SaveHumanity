"""Audit Priority 1 + 3 regression tests: probability independence, event-clustered
statistics, lookahead exclusion and sample-size gating (session arena/c1b7be9a).

All DBs here are temporary; the canonical DB is never written.
"""
import json
import math
import random

import pytest

from savehumanity import eval_stats as es
from savehumanity import prob_audit as pa
from savehumanity.db import connect


# ------------------------------------------------------------- proper scores
def test_brier_and_log_loss_known_values():
    assert es.brier(0.8, 1) == pytest.approx(0.04)
    assert es.brier(0.8, 0) == pytest.approx(0.64)
    assert es.log_loss(0.5, 1) == pytest.approx(math.log(2))
    # clipping keeps log loss finite at the boundary
    assert math.isfinite(es.log_loss(1.0, 0))


def test_wilson_interval_known_value():
    lo, hi = es.wilson_ci(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-3)
    assert hi == pytest.approx(0.7634, abs=1e-3)
    assert es.wilson_ci(0, 0) == (None, None)


def test_calibration_table_bins_cover_all_rows():
    probs = [0.05, 0.15, 0.55, 0.95, 0.99]
    ys = [0, 0, 1, 1, 1]
    tab = es.calibration_table(probs, ys, 5)
    assert sum(r["n"] for r in tab) == len(probs)
    assert all(0 <= r["mean_forecast"] <= 1 for r in tab if r["n"])


# ----------------------------------------------- event clustering vs repetition
def _repeated_signal_sample(n_events=12, copies=8, seed=7):
    """Each event has `copies` identical signals with a real per-event loss gap."""
    rng = random.Random(seed)
    a, b, clusters = [], [], []
    for e in range(n_events):
        base_a = 0.2 + 0.05 * rng.random()
        base_b = 0.3 + 0.05 * rng.random()
        for _ in range(copies):
            a.append(base_a)
            b.append(base_b)
            clusters.append(f"event-{e}")
    return a, b, clusters


def test_repeated_signals_do_not_inflate_significance():
    """Naive per-signal resampling of 8 copies per event shows a tight CI that is
    an artefact of duplication. Event-clustered resampling must be wider."""
    a, b, clusters = _repeated_signal_sample()
    clustered = es.cluster_bootstrap_mean_diff(a, b, clusters, n_boot=2000, seed=1)
    naive = es.cluster_bootstrap_mean_diff(a, b, [str(i) for i in range(len(a))], n_boot=2000, seed=1)
    w_cl = clustered["ci95"][1] - clustered["ci95"][0]
    w_nv = naive["ci95"][1] - naive["ci95"][0]
    assert clustered["n_events"] == 12 and clustered["n_obs"] == 96
    assert w_cl > w_nv * 1.5  # duplication no longer shrinks the interval


def test_cluster_bootstrap_is_deterministic_and_signed():
    a, b, clusters = _repeated_signal_sample()
    r1 = es.cluster_bootstrap_mean_diff(a, b, clusters, n_boot=500)
    r2 = es.cluster_bootstrap_mean_diff(a, b, clusters, n_boot=500)
    assert r1 == r2  # seed derived from the data, so reruns are identical
    assert r1["diff"] < 0  # a has lower loss in this construction


def test_unique_events_counts_events_not_signals():
    assert es.unique_events(["A", "A", "B", "C", "C", "C"]) == 3


def test_walk_forward_folds_are_disjoint_and_chronological():
    rows = [{"id": i, "ts": float(i)} for i in range(30)]
    folds = es.walk_forward_folds(rows, n_folds=3)
    tests = [r for f in folds for r in f["test"]]
    assert len({r["id"] for r in tests}) == len(tests)  # disjoint
    srt = sorted(rows, key=lambda r: r["ts"])
    for f in folds:
        if f["train_n"] > 0:  # every test row is strictly later than the training prefix
            assert min(r["ts"] for r in f["test"]) > srt[f["train_n"] - 1]["ts"]


# -------------------------------------------------- probability-independence audit
def _mk_db(path):
    conn = connect(path)
    conn.execute("INSERT INTO markets(ticker,event_ticker,title,category,league,yes_bid,yes_ask,source,retrieved_at) "
                 "VALUES('KXA-1-AAA','KXA-1','t','Sports','NBA',0.4,0.42,'kalshi_demo',1)")
    conn.execute("INSERT INTO markets(ticker,event_ticker,title,category,league,yes_bid,yes_ask,source,retrieved_at) "
                 "VALUES('SEEDX-1','SEEDX','t','Sports','NBA',0.4,0.42,'SEED_SYNTHETIC',1)")
    return conn


def _resolve(conn, ticker, result, settlement_ts):
    conn.execute("INSERT OR REPLACE INTO market_resolutions(ticker,series_ticker,category,title,result,"
                 "close_time,settlement_ts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
                 (ticker, "S", "Sports", "t", result, "2026-12-29T00:00:00Z", settlement_ts,
                  "kalshi_demo", 1))


def _insert_signal(conn, *, ticker, ts, a, b, blend, mkt_impl, ask, reason_ab=None, v2=True):
    reason = f"gates 5/10; estA={a:.3f} estB={b:.3f} (test)"
    if v2:
        conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
            "ev_per_contract,units,decision,decision_reason,created_at,p_estimator_a,p_estimator_b,"
            "p_indep_model,p_market_implied,p_blend_market_anchored,prob_schema,prob_observed_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ts, "G", ticker, "S", "yes", blend, mkt_impl, ask, 0.0, 1, "REJECT", reason, ts,
             a, b, 0.5 * (a + b), mkt_impl, blend, "v2_independent", ts))
    else:
        conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
            "ev_per_contract,units,decision,decision_reason,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ts, "G", ticker, "S", "yes", blend, mkt_impl, ask, 0.0, 1, "REJECT", reason, ts))


def test_stored_blend_is_recognised_as_market_anchored(tmp_path):
    conn = _mk_db(tmp_path / "p.db")
    # independent model 0.60/0.62 -> indep 0.61; market implied 0.40, ask 0.42 -> blend = 0.5*0.61+0.5*0.40
    for i in range(3):
        t = f"KXA-{i}-AAA"
        _insert_signal(conn, ticker=t, ts=1000.0 + i, a=0.60, b=0.62, blend=0.505, mkt_impl=0.40, ask=0.42)
        _resolve(conn, t, "yes", "2026-12-30T00:00:00Z")
    conn.commit()
    conn.close()
    doc = pa.build(tmp_path / "p.db", n_boot=200)
    bw = doc["blend_weight_diagnostic"]
    assert bw["n"] == 3 and bw["median_market_weight"] == pytest.approx(0.5, abs=1e-3)
    obs = pa.load_observations(tmp_path / "p.db")["observations"]
    assert all(o["p_indep"] == pytest.approx(0.61) for o in obs)  # never the blend
    assert all(o["p_blend"] == pytest.approx(0.505) for o in obs)
    assert all(o["provenance"] == "stored_column" for o in obs)


def test_synthetic_and_lookahead_rows_are_excluded(tmp_path):
    conn = _mk_db(tmp_path / "x.db")
    _insert_signal(conn, ticker="SEEDX-1", ts=1000.0, a=0.6, b=0.6, blend=0.5, mkt_impl=0.4, ask=0.42)
    _resolve(conn, "SEEDX-1", "yes", "2026-12-30T00:00:00Z")
    # outcome evidence predates the forecast -> lookahead, must not be scored
    from datetime import datetime, timezone
    signal_ts = datetime(2026, 12, 30, tzinfo=timezone.utc).timestamp()
    _insert_signal(conn, ticker="KXA-9-AAA", ts=signal_ts, a=0.6, b=0.6, blend=0.5, mkt_impl=0.4, ask=0.42)
    conn.execute("INSERT INTO markets(ticker,event_ticker,title,category,league,source,retrieved_at) "
                 "VALUES('KXA-9-AAA','KXA-9','t','Sports','NBA','kalshi_demo',1)")
    _resolve(conn, "KXA-9-AAA", "yes", "2026-12-29T00:00:00Z")
    conn.commit()
    conn.close()
    ex = pa.load_observations(tmp_path / "x.db")["exclusions"]
    assert ex["synthetic"] == 1
    assert ex["lookahead_outcome_before_signal"] == 1
    assert ex["included"] == 0


def test_legacy_rows_are_parsed_with_provenance_and_small_sample_is_insufficient(tmp_path):
    conn = _mk_db(tmp_path / "l.db")
    _insert_signal(conn, ticker="KXA-1-AAA", ts=1000.0, a=0.7, b=0.5, blend=0.55, mkt_impl=0.4,
                   ask=0.42, v2=False)
    _resolve(conn, "KXA-1-AAA", "no", "2026-12-30T00:00:00Z")
    conn.commit()
    conn.close()
    obs = pa.load_observations(tmp_path / "l.db")["observations"]
    assert len(obs) == 1 and obs[0]["provenance"] == "parsed_decision_reason"
    assert obs[0]["p_indep"] == pytest.approx(0.6)
    doc = pa.build(tmp_path / "l.db", n_boot=100)
    md = pa.render_markdown(doc)
    assert "INSUFFICIENT_DATA" in md


def test_audit_output_is_byte_reproducible(tmp_path):
    conn = _mk_db(tmp_path / "r.db")
    for i in range(4):
        t = f"KXA-{i}-AAA"
        _insert_signal(conn, ticker=t, ts=1000.0 + i, a=0.55 + 0.01 * i, b=0.5, blend=0.5, mkt_impl=0.45,
                       ask=0.46)
        _resolve(conn, t, "yes" if i % 2 else "no", "2026-12-30T00:00:00Z")
    conn.commit()
    conn.close()
    d1 = json.dumps(pa.build(tmp_path / "r.db", n_boot=300), sort_keys=True, default=str)
    d2 = json.dumps(pa.build(tmp_path / "r.db", n_boot=300), sort_keys=True, default=str)
    assert d1 == d2


def test_audit_is_read_only(tmp_path):
    conn = _mk_db(tmp_path / "ro.db")
    conn.commit()
    conn.close()
    before = (tmp_path / "ro.db").read_bytes()
    pa.build(tmp_path / "ro.db", n_boot=50)
    assert (tmp_path / "ro.db").read_bytes() == before


def test_market_slate_writes_independent_columns_schema():
    """The active market-slate insert must name the v2 provenance columns."""
    import inspect
    from savehumanity import market_slate
    src = inspect.getsource(market_slate.emit_signal)
    assert "p_indep_model" in src and "v2_independent" in src
    assert "p_blend_market_anchored" in src
