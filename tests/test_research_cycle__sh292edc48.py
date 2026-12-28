"""Issue #275 (sh292edc48): gate ablation, MC rerun, integrity audit, ROI."""
import math
import sqlite3
from pathlib import Path

import pytest

from savehumanity.research_cycle__sh292edc48 import (
    ALLOW_REAL_MONEY, CANONICAL_HARD, accepts, ablation_table,
    bootstrap_mean_ci, candidate_preregistration, duplicate_signal_clusters,
    estimator_b_v2, mc_margin_prob, run_research,
)
from savehumanity.estimators import norm_cdf

DB = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
GATES10 = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "SAMPLE_MC",
           "LIQUIDITY", "LUCK_BAND", "INJURY_RISK", "CONCENTRATION", "RISK_LIMITS"]


def _sig(i, n_pass, ev, hard_ok=True, decision="REJECT"):
    gates = {g: (idx < n_pass) for idx, g in enumerate(GATES10)}
    if not hard_ok:
        gates["RISK_LIMITS"] = False
    return {"id": i, "ticker": f"T{i}", "strategy_id": "SH-STRAT-001-x", "side": "yes",
            "model_prob": 0.6, "market_prob": 0.5, "price_usd": 0.5,
            "ev_per_contract": ev, "units": 0, "decision": decision,
            "gates": gates, "n_gates": 10, "n_pass": sum(gates.values())}


def test_real_money_hard_disabled():
    assert ALLOW_REAL_MONEY is False


def test_accepts_hard_gate_missing_fails():
    g = {k: True for k in GATES10}
    g["PROVENANCE"] = False
    assert accepts(g, 8) is False           # hard fail beats 9/10 passes
    assert accepts(g, 8, hard=frozenset()) is True
    del g["PROVENANCE"]
    assert accepts(g, 8) is False           # missing hard gate != pass


def test_accepts_drop_gate_excludes_from_denominator():
    g = {k: True for k in GATES10}
    g["LIQUIDITY"] = False
    assert accepts(g, 10) is False          # 9/10 passes
    assert accepts(g, 9, drop=frozenset({"LIQUIDITY"})) is True  # 9/9 remaining


def test_ablation_flat_when_hard_gates_bind():
    sigs = [_sig(i, 10, 0.10) for i in range(5)] + [_sig(9, 3, -0.05, hard_ok=False)]
    rows = ablation_table(sigs)
    assert [r["min_passes"] for r in rows] == list(range(11))
    assert rows[0]["n_accepted"] == rows[8]["n_accepted"] == 5
    assert rows[10]["n_accepted"] == 5
    rows_none = ablation_table(sigs, hard=frozenset(), label="none")
    assert rows_none[0]["n_accepted"] == 6  # hard_ok=False signal admitted at k=0


def test_bootstrap_deterministic_and_sane():
    xs = [0.1] * 50
    a = bootstrap_mean_ci(xs, n_iter=200, seed=1)
    b = bootstrap_mean_ci(xs, n_iter=200, seed=1)
    assert a == b and a["mean"] == 0.1 and a["ci_low"] == a["ci_high"] == 0.1


def test_candidate_selection_tiebreaks_to_strictest():
    rows = [{"config": "canonical-hard", "min_passes": k, "n_accepted": 12,
             "ev_ci_low": 0.05} for k in (5, 8)] + \
           [{"config": "canonical-hard", "min_passes": 9, "n_accepted": 4, "ev_ci_low": 0.06}]
    spec = candidate_preregistration(rows)
    assert spec["chosen_min_passes_of_10"] == 8   # n>=10 pool, strictest at max CI-low
    assert spec["selection_fallback_used"] is True
    assert len(spec["payload_sha256"]) == 64
    assert ALLOW_REAL_MONEY is False


def test_estimator_b_v2_shrinkage_math():
    home = {"wins": 60, "games_played": 82}
    away = {"wins": 20, "games_played": 82}
    ph, pa = 62 / 86, 22 / 86
    assert estimator_b_v2(home, away) == pytest.approx(0.5 + 0.5 * (ph - pa), abs=1e-6)
    assert estimator_b_v2(away, home) == pytest.approx(0.5 - 0.5 * (ph - pa), abs=1e-6)


def test_mc_agrees_with_analytic_normal():
    mc = mc_margin_prob(3.0, 12.0, n_sims=20000, seed=7)
    assert mc["p_mc"] == pytest.approx(norm_cdf(3.0 / 12.0), abs=0.02)
    assert mc["stderr"] == pytest.approx(math.sqrt(norm_cdf(0.25) * (1 - norm_cdf(0.25)) / 20000), abs=0.001)


def test_duplicate_clusters_detect_reruns():
    sigs = [_sig(1, 9, 0.1), _sig(2, 9, 0.1), _sig(3, 9, 0.1)]
    sigs[1]["ticker"] = sigs[0]["ticker"]
    sigs[2]["ticker"] = sigs[0]["ticker"]
    d = duplicate_signal_clusters(sigs)
    assert d["n_duplicate_keys"] == 1 and d["extra_emissions"] == 2


@pytest.mark.skipif(not DB.exists(), reason="canonical DB not present")
def test_real_db_payload_matches_independent_sql():
    p = run_research(str(DB))
    assert p["signals_n"] >= 193
    assert p["integrity"]["settlements_rows"] == 0
    assert p["integrity"]["markets_quote_classes"]["both_zero_dead"] > 0
    assert p["calibration"]["settlements_n"] == p["integrity"]["settlements_rows"]
    assert p["calibration"]["market_resolutions_n"] == p["integrity"]["market_resolutions_rows"]
    # independent closed-trade ROI recomputation
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    pnl, stake = conn.execute(
        "SELECT COALESCE(SUM(pnl_usd),0), COALESCE(SUM(contracts*price_usd),0) "
        "FROM trades WHERE status='closed' AND pnl_usd IS NOT NULL").fetchone()
    conn.close()
    assert p["realized_roi"]["closed_pnl_usd"] == pytest.approx(round(pnl, 4))
    assert p["realized_roi"]["closed_roi"] == pytest.approx(round(pnl / stake, 4), abs=1e-4)
    assert len(p["ablation"]["canonical_hard"]) == 11
    assert len(p["slate_mc_rerun"]) >= 20
    assert p["candidate_preregistration"]["chosen_min_passes_of_10"] is not None


def test_pipeline_seed_rerun_is_idempotent_sh292edc48(tmp_path):
    """Regression (Issue #275): rerunning seed inserted exact duplicates
    (48 redundant simulation rows, 98 redundant signals in canonical DB)."""
    from savehumanity import pipeline
    db = str(tmp_path / "t.db")
    pipeline.run_pipeline(mode="seed", db_path=db, artifact_root=str(tmp_path))
    conn = sqlite3.connect(db)
    n1 = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
    m1 = conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0]
    conn.close()
    s2 = pipeline.run_pipeline(mode="seed", db_path=db, artifact_root=str(tmp_path))
    conn = sqlite3.connect(db)
    n2 = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
    m2 = conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0]
    conn.close()
    assert n1 > 0 and m1 > 0
    assert (n2, m2) == (n1, m1)
    assert s2.get("duplicate_signals_skipped", 0) >= 1
    assert s2.get("duplicate_simulations_skipped", 0) >= 1
