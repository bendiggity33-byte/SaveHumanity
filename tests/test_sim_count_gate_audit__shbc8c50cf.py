"""Offline tests for the SAMPLE_MC / simulation-count audit (session arena/bc8c50cf).

The audit is read-only.  The synthetic DB is built in tmp_path; the real repo
is only scanned (never written) for workflow settings.
"""
import json
import math
import sqlite3
from pathlib import Path

import pytest

from savehumanity import sim_count_gate_audit__shbc8c50cf as audit_mod
from savehumanity.config import Config

REPO = Path(__file__).resolve().parents[1]


def test_stderr_band_matches_binomial_formula():
    # n=6000, limit 0.005: p(1-p) <= 0.15 -> p <= (1-sqrt(0.4))/2
    lo, hi = audit_mod.stderr_ok_probability_band(6000, 0.005)
    assert lo == pytest.approx((1 - math.sqrt(0.4)) / 2)
    assert hi == pytest.approx(1 - lo)
    # Point checks against the stderr formula used in simulation.py (n=6000).
    for p, expect_pass in ((0.5, False), (0.3, False), (0.2, False), (0.18, True), (0.82, True)):
        se = math.sqrt(p * (1 - p) / 6000)
        assert (se <= 0.005) is expect_pass
        assert (p <= lo or p >= hi) is expect_pass


def test_stderr_band_all_pass_at_10k_and_up():
    assert audit_mod.stderr_ok_probability_band(10_000, 0.005) == (0.0, 1.0)
    assert audit_mod.stderr_ok_probability_band(20_000, 0.005) == (0.0, 1.0)
    assert audit_mod.stderr_ok_probability_band(0, 0.005) is None


def _make_db(path: Path, *, sims_6000_fail: bool = True):
    conn = sqlite3.connect(path)
    conn.executescript("""
    CREATE TABLE simulations (id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL,
      estimator_a_home_win REAL, estimator_b_home_win REAL, estimator_c_home_win REAL,
      disagreement REAL, blended_home_win REAL, market_home_win REAL,
      final_home_win REAL, n_sims INTEGER, inj_swing REAL, notes TEXT);
    CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT,
      ticker TEXT, strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
      price_usd REAL, ev_per_contract REAL, units INTEGER,
      decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
    CREATE TABLE validation_gates (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
      gate_name TEXT, passed INTEGER NOT NULL, value TEXT, detail TEXT,
      UNIQUE(signal_id, gate_name));
    """)
    # Two identical 6000-sim sims rows (exact duplicate) + one 20000-sim row.
    row = ("G1", 1.0, 0.6, 0.5, 0.4, 0.1, 0.55, None, 0.55, 6000, 0.0, None)
    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
                 "estimator_c_home_win,disagreement,blended_home_win,market_home_win,final_home_win,"
                 "n_sims,inj_swing,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", row)
    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
                 "estimator_c_home_win,disagreement,blended_home_win,market_home_win,final_home_win,"
                 "n_sims,inj_swing,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", row)
    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
                 "estimator_c_home_win,disagreement,blended_home_win,market_home_win,final_home_win,"
                 "n_sims,inj_swing,notes) VALUES('G2',1.0,0.6,0.5,0.4,0.1,0.55,NULL,0.55,20000,0,NULL)")

    def add_signal(sid, decision, n, sample_pass, other_passes, hard_fail=None):
        conn.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,decision,created_at) "
                     "VALUES(?,?,?,?,?,?,?,?)", (sid, 1.0, "G", "T", "S", "YES", decision, 1.0))
        gates = [("SAMPLE_MC", sample_pass, f"n={n} stderr=0.0064")]
        names = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
                 "INJURY_RISK", "LIQUIDITY", "EVENT_INTEGRITY", "RISK_LIMITS"]
        for i, name in enumerate(names):
            ok = 1 if i < other_passes else 0
            if hard_fail == name:
                ok = 0
            gates.append((name, ok, "v"))
        for g, ok, v in gates:
            conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                         "VALUES(?,?,?,?,?)", (sid, g, ok, v, ""))

    # 7/10 pass with SAMPLE failing (6000 sims) and hard gates OK -> would flip upper bound.
    add_signal(1, "REJECT", 6000, 0, other_passes=6)
    # Same but PROVENANCE hard-fails -> cannot flip.
    add_signal(2, "REJECT", 6000, 0, other_passes=6, hard_fail="PROVENANCE")
    # 20000-sim signal passing SAMPLE -> not a candidate.
    add_signal(3, "BET", 20000, 1, other_passes=8)
    conn.commit()
    conn.close()


def test_audit_counts_duplicates_gates_and_flips(tmp_path):
    db = tmp_path / "t.db"
    _make_db(db)
    res = audit_mod.audit(str(db), min_simulations=10_000, max_mc_stderr=0.005)
    assert res["simulation_rows"] == 3
    assert res["exact_duplicate_groups_simulations"] == 1
    assert res["redundant_duplicate_rows_simulations"] == 1
    by_n = {r["n_sims"]: r for r in res["sample_mc_by_n"]}
    assert by_n[6000]["pass_rate"] == 0.0 and by_n[6000]["below_sample_floor"] is True
    assert by_n[20000]["pass_rate"] == 1.0
    cands = {c["signal_id"]: c for c in res["flip_candidates_n_below_floor"]}
    assert set(cands) == {1, 2}
    assert cands[1]["fraction_now"] == 0.6 and cands[1]["fraction_if_sample_ok"] == 0.7
    # 0.7 < 0.75 -> still not flipping even without the hard-gate problem.
    assert cands[1]["would_flip_upper_bound"] is False
    assert cands[2]["hard_gates_ok"] is False


def test_audit_is_read_only(tmp_path):
    db = tmp_path / "ro.db"
    _make_db(db)
    before = db.read_bytes()
    audit_mod.audit(str(db))
    assert db.read_bytes() == before


def test_real_repo_workflows_are_scanned():
    settings = audit_mod.workflow_sim_settings(REPO)
    assert settings, "expected at least one simulation-count setting in .github/workflows"
    assert all(isinstance(s["n_sims"], int) and s["n_sims"] > 0 for s in settings)


def test_committed_db_audit_runs_read_only():
    db = REPO / "data" / "savehumanity.db"
    if not db.exists():
        pytest.skip("canonical DB not present")
    res = audit_mod.audit(str(db), min_simulations=Config().min_simulations,
                          max_mc_stderr=Config().max_mc_stderr, repo_root=str(REPO))
    # Structural invariant: every SAMPLE_MC value string carries an n= field.
    assert res["signals_total"] >= 1
    assert all(r["n_sims"] >= 0 for r in res["sample_mc_by_n"])


@pytest.mark.xfail(strict=True, reason=(
    "Known defect (session arena/bc8c50cf): canonical workflows set simulation count 6000 "
    "while Config.min_simulations is 10000, so SAMPLE_MC can never pass for them. "
    "Fix needs an owner decision (workflow count, or gate-set version) recorded as a new version, "
    "not an in-place edit. Strict xfail: remove the marker once the owner decision lands."))
def test_workflow_sim_counts_meet_sample_floor():
    cfg = Config()
    too_low = [s for s in audit_mod.workflow_sim_settings(REPO) if s["n_sims"] < cfg.min_simulations]
    assert too_low == []


def test_cli_writes_json(tmp_path, monkeypatch):
    db = tmp_path / "cli.db"
    _make_db(db)
    out = tmp_path / "out.json"
    rc = audit_mod.main(["--db", str(db), "--out", str(out), "--root", str(REPO)])
    assert rc == 0
    data = json.loads(out.read_text())
    assert data["simulation_rows"] == 3
