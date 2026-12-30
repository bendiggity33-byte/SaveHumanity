"""Regression tests: probability independence, clustered stats, simulation.

Session arena/f0b5f8d9 (2026-12-30). The core defect under test:
``signals.model_prob`` used to store the MARKET-ANCHORED BLEND, so every
"model vs market" score compared the market partly to itself.
"""
from __future__ import annotations

import pytest

from savehumanity.probability_independence import (
    ProbabilityDecomposition,
    backfill_legacy_independent_probs,
    decompose_probabilities,
    event_cluster_bootstrap_ci,
    fit_blend_weight,
    reconstruct_legacy_components,
    score_predictions,
    validate_decomposition,
    walk_forward_blend_evaluation,
    walk_forward_splits,
)


# ---------------------------------------------------------------------------
# Decomposition integrity
# ---------------------------------------------------------------------------
def test_independent_prob_is_estimator_mean_not_market_blend():
    d = decompose_probabilities(estimator_a=0.70, estimator_b=0.50,
                                market_prob=0.90, blend_weight_model=0.5)
    assert d.independent_model_prob == pytest.approx(0.60)
    assert d.market_anchored_prob == pytest.approx(0.75)
    assert validate_decomposition(d) == []


def test_validation_catches_market_leaked_into_independent():
    # Independent prob tampered toward the market: must be flagged.
    d = ProbabilityDecomposition(estimator_a=0.70, estimator_b=0.50,
                                 independent_model_prob=0.80, market_prob=0.90)
    problems = validate_decomposition(d)
    assert any("independent" in p for p in problems)


def test_validation_catches_blended_presented_without_estimators():
    d = ProbabilityDecomposition(independent_model_prob=0.60, market_prob=0.55)
    assert validate_decomposition(d), "no estimators -> independence unprovable"


# ---------------------------------------------------------------------------
# Scoring: identical rows, leakage exclusion, dedupe
# ---------------------------------------------------------------------------
def _row(event, ts, y, p_ind, p_mkt, outcome_ts=10_000):
    return {"event_id": event, "ts": ts, "outcome_ts": outcome_ts, "y": y,
            "p_independent": p_ind, "p_market": p_mkt, "p_blended": 0.5 * (p_ind + p_mkt)}


def test_score_predictions_paired_diff_sign():
    rows = [_row("E1", 1, 1, 0.9, 0.5), _row("E2", 2, 0, 0.1, 0.5),
            _row("E3", 3, 1, 0.8, 0.5)]
    out = score_predictions(rows)
    assert out["sources"]["independent"]["brier"] < out["sources"]["market"]["brier"]
    assert out["paired_diff"]["brier_independent_minus_market"] < 0
    assert out["n_events"] == 3


def test_leakage_rows_excluded_and_counted():
    rows = [_row("E1", 1, 1, 0.9, 0.5),
            _row("E2", 20_000, 1, 0.9, 0.5),          # predicted after outcome
            _row("E3", None, 1, 0.9, 0.5)]            # unplaceable ts
    out = score_predictions(rows)
    assert out["n"] == 1
    assert out["leakage"]["prediction_at_or_after_outcome"] == 1
    assert out["leakage"]["missing_prediction_ts"] == 1


def test_dedupe_first_per_event():
    rows = [_row("E1", 5, 1, 0.9, 0.5), _row("E1", 1, 0, 0.1, 0.5),
            _row("E2", 2, 1, 0.9, 0.5)]
    out = score_predictions(rows, dedupe="first")
    assert out["n"] == 2 and out["n_events"] == 2


def test_cluster_bootstrap_one_event_never_significant():
    rows = [_row("E1", i, 1, 0.99, 0.50) for i in range(50)]  # 50 signals, ONE event
    ci = event_cluster_bootstrap_ci(
        rows, lambda s: sum((r["p_independent"] - r["y"]) ** 2 for r in s) / len(s))
    assert ci["n_events"] == 1
    assert ci["ci95"] is None


def test_walk_forward_no_event_straddles_and_weights_fit_past_only():
    rows = []
    for e in range(12):
        for j in range(3):  # repeated signals per event
            rows.append(_row(f"E{e}", 100 * e + j, e % 2,
                             0.9 if e % 2 else 0.1, 0.55))
    splits = walk_forward_splits(rows, n_splits=3)
    assert splits
    for train, test in splits:
        train_events = {r["event_id"] for r in train}
        test_events = {r["event_id"] for r in test}
        assert not (train_events & test_events)
        assert max(r["ts"] for r in train) < min(r["ts"] for r in test)


def test_fit_blend_weight_recovers_market_when_model_is_noise():
    rows = []
    for i in range(200):
        y = i % 2
        rows.append({"y": y, "p_independent": 0.99 if y == 0 else 0.01,
                     "p_market": 0.9 if y else 0.1})
    fit = fit_blend_weight(rows)
    assert fit["w_model"] == pytest.approx(0.0, abs=0.02)


def test_walk_forward_blend_uses_train_weights_only():
    rows = []
    for e in range(30):
        y = 1 if e % 2 else 0
        rows.append(_row(f"E{e}", 100 * e, y, 0.85 if y else 0.15, 0.6 if y else 0.4))
    out = walk_forward_blend_evaluation(rows, n_splits=3)
    assert out["n_folds"] == 3
    pooled = out["pooled_out_of_sample"]
    assert pooled["independent"]["n"] == pooled["blended_train_weighted"]["n"] > 0
    assert pooled["independent"]["brier"] < pooled["market"]["brier"]


# ---------------------------------------------------------------------------
# Legacy reconstruction
# ---------------------------------------------------------------------------
def test_v1_algebraic_reconstruction_recovers_estimator_a():
    # v1: p_model_v1 = 0.5*(pA + m); p_final = w*p_model_v1 + (1-w)*m, m=0.40,
    # pA=0.80, w=0.5 -> p_model_v1=0.60, p_final=0.50; disagreement=|0.8-0.4|=0.4
    sig = {"strategy_id": "SH-STRAT-005-market-slate-neutral-fullgame-v1",
           "model_prob": 0.50, "market_prob": 0.40,
           "decision_reason": "tier=Low disagreement=0.4000 EV=$0.1"}
    comp = reconstruct_legacy_components(sig)
    assert comp["source"] == "v1_algebraic_from_disagreement"
    assert comp["estimator_a"] == pytest.approx(0.80)
    assert comp["independent"] is None, "v1 has no market-free model prob"


def test_v2_reason_rounded_reconstruction():
    sig = {"strategy_id": "SH-STRAT-005-market-slate-neutral-fullgame-v2",
           "model_prob": 0.55, "market_prob": 0.50,
           "decision_reason": "estA=0.468 estB=0.471 (winpct) disagreement=0.003"}
    comp = reconstruct_legacy_components(sig)
    assert comp["source"] == "reason_rounded_estA_estB"
    assert comp["independent"] == pytest.approx(0.4695)


def test_prop_identity_reconstruction():
    sig = {"strategy_id": "SH-STRAT-002-player-prop-edge-z-v2", "model_prob": 0.73}
    comp = reconstruct_legacy_components(sig)
    assert comp["source"] == "prop_identity"
    assert comp["independent"] == 0.73


def test_unreconstructable_when_no_evidence():
    sig = {"strategy_id": "SH-STRAT-005-whatever", "model_prob": 0.6,
           "market_prob": 0.5, "decision_reason": "no useful text"}
    comp = reconstruct_legacy_components(sig)
    assert comp["independent"] is None and comp["estimator_a"] is None
    assert comp["source"] == "unreconstructable"


# ---------------------------------------------------------------------------
# DB: emission + migration + backfill (real pipeline, tmp DB only)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def seed_db(tmp_path_factory):
    from savehumanity.config import Config
    from savehumanity.pipeline import ROOT, run_pipeline
    base = tmp_path_factory.mktemp("indep")
    dbp = base / "t.db"
    cfg = Config()
    cfg.n_simulations = 1500
    run_pipeline(mode="seed", db_path=dbp, cfg=cfg, artifact_root=base / "art")
    return dbp


def test_emitted_signals_store_independent_separately(seed_db):
    import sqlite3
    from savehumanity.db import connect_readonly
    conn = connect_readonly(seed_db)
    try:
        rows = [dict(r) for r in conn.execute(
            "SELECT * FROM signals WHERE strategy_id LIKE '%SH-STRAT-001%'")]
        assert rows
        for r in rows:
            assert r["prob_kind"] == "emitted_v2"
            assert r["model_prob"] == pytest.approx(r["independent_model_prob"])
            assert r["independent_model_prob"] == pytest.approx(
                0.5 * (r["estimator_a_prob"] + r["estimator_b_prob"]), abs=1e-12)
            assert r["blended_prob"] is not None
        # at least one moneyline signal actually blends toward the market
        assert any(abs(r["blended_prob"] - r["independent_model_prob"]) > 1e-9
                   for r in rows)
        sims = [dict(r) for r in conn.execute("SELECT * FROM simulations")]
        for s in sims:
            assert s["independent_model_home_win"] == pytest.approx(s["blended_home_win"])
            assert s["market_anchored_home_win"] == pytest.approx(s["final_home_win"])
    finally:
        conn.close()


def test_migration_and_backfill_on_legacy_rows(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "legacy.db")
    # legacy-style row: model_prob holds the blend; agreement gate present
    conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
        "price_usd,ev_per_contract,units,decision,created_at) VALUES "
        "(100,'MKG1','KXNBAGAME-26JAN01AAA-BBB','SH-STRAT-005-market-slate-neutral-fullgame-v1',"
        "'yes',0.50,0.40,0.42,0.05,1,'REJECT',100)")
    sid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                 "VALUES(?,?,?,?,?)", (sid, "AGREEMENT", 0, "0.4", ""))
    conn.commit()
    # reconnect: the v2 migration runs in connect() and preserves the blend
    conn.close()
    conn = connect(tmp_path / "legacy.db")
    row = dict(conn.execute("SELECT * FROM signals WHERE id=?", (sid,)).fetchone())
    assert row["blended_prob"] == pytest.approx(0.50)
    assert row["prob_kind"] == "legacy_market_blended"
    counts = backfill_legacy_independent_probs(conn)
    assert counts["v1_algebraic_from_disagreement"] == 1
    row = dict(conn.execute("SELECT * FROM signals WHERE id=?", (sid,)).fetchone())
    assert row["estimator_a_prob"] == pytest.approx(0.80)
    assert row["independent_model_prob"] is None
    assert row["model_prob"] == pytest.approx(0.50), "historical value untouched"
    # idempotent
    counts2 = backfill_legacy_independent_probs(conn)
    assert counts2["examined"] == 0
    conn.close()


def test_duplicate_settlement_blocked_by_unique_index(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "s.db")
    conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,"
                 "outcome,pnl_usd) VALUES(7,'G',0,'t','win',1.0)")
    with pytest.raises(Exception):
        conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,"
                     "verified_source,outcome,pnl_usd) VALUES(7,'G',0,'t','win',1.0)")
    conn.rollback()
    conn.close()
