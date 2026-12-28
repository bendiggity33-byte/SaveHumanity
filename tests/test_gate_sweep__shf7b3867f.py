"""Tests for the gate-config sweep (session shf7b3867f).

Core selection logic is tested on synthetic signals; the committed DB is
only read (mode=ro) in the guarded integration test, with a byte-hash
assertion that the sweep never mutates it.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity.config import Config
from savehumanity.gate_sweep__shf7b3867f import (
    HARD_SETS,
    _shift_date,
    _won_from_final,
    bootstrap_ci,
    config_metrics,
    load_deduped_signals,
    outcome_pnl,
    parse_disagreement,
    select_signals,
    time_price_study,
    verify_prereg,
    ws_time_price_study,
)
from savehumanity.validation import EXECUTION_PROFILE_GATES

ROOT = Path(__file__).resolve().parents[1]
MARKET = EXECUTION_PROFILE_GATES["market_slate"]
SPORTS = EXECUTION_PROFILE_GATES["sports"]


def mk_signal(sid=1, *, profile="market_slate", n_pass=10, fail=(),
              market_prob=0.40, model_prob=0.50, price=0.40, ev=0.10,
              disagreement=0.02, ticker="KXTEST-1"):
    roster = EXECUTION_PROFILE_GATES[profile]
    gates = {}
    passed_keys = [k for k in roster if k not in fail]
    for i, k in enumerate(roster):
        gates[k] = {"passed": k in passed_keys and i < n_pass,
                    "value": str(disagreement) if k == "agreement" else "x",
                    "detail": ""}
    return {"id": sid, "ts": float(sid), "game_id": "G1", "ticker": ticker,
            "strategy_id": "S1", "side": "yes", "model_prob": model_prob,
            "market_prob": market_prob, "price_usd": price,
            "ev_per_contract": ev, "units": 0.25, "decision": "REJECT",
            "decision_reason": "", "gates": gates, "profile": profile,
            "disagreement": disagreement}


def test_threshold_monotonic_nonincreasing():
    sigs = [mk_signal(i + 1, n_pass=p) for i, p in enumerate((5, 6, 7, 8, 9, 10))]
    counts = [len(select_signals(sigs, min_pass=m, hard_gates=()))
              for m in (5, 6, 7, 8, 9, 10)]
    assert counts == sorted(counts, reverse=True)
    assert counts[0] >= counts[-1] >= 1


def test_hard_gate_blocks_even_above_threshold():
    # 9/10 passing but PROVENANCE (a hard gate) is the failure.
    s = mk_signal(fail=("provenance",))
    assert select_signals([s], min_pass=8) == []
    assert len(select_signals([s], min_pass=8, hard_gates=())) == 1


def test_hard_gate_absent_from_roster_is_ineligible_not_passed():
    # Sports roster has no edge_vs_market: MARKET_STRICT can never select it.
    s = mk_signal(profile="sports")
    assert "edge_vs_market" not in s["gates"]
    assert select_signals([s], min_pass=8,
                          hard_gates=HARD_SETS["MARKET_STRICT"]) == []
    assert len(select_signals([s], min_pass=8,
                              hard_gates=HARD_SETS["FROZEN_SPORTS"])) == 1


def test_ev_floor_filters():
    sigs = [mk_signal(1, ev=0.01), mk_signal(2, ev=0.06, ticker="KXTEST-2")]
    assert len(select_signals(sigs, min_pass=8, ev_floor=0.0)) == 2
    assert len(select_signals(sigs, min_pass=8, ev_floor=0.05)) == 1


def test_leave_one_gate_out_unlocks_only_dropped_failure():
    s = mk_signal(fail=("provenance",))  # 9/10, hard gate failing
    assert select_signals([s], min_pass=8) == []
    sel = select_signals([s], min_pass=7, hard_gates=("risk_limits",),
                         drop_gate="provenance")
    assert len(sel) == 1 and sel[0]["roster_n"] == 9
    # Dropping a different gate does not rescue a provenance failure.
    assert select_signals([s], min_pass=7, hard_gates=HARD_SETS["FROZEN_SPORTS"],
                          drop_gate="liquidity") == []


def test_parse_disagreement_variants():
    g = {"agreement": {"value": "0.5215", "passed": False, "detail": ""}}
    assert parse_disagreement(g) == pytest.approx(0.5215)
    assert parse_disagreement({"agreement": {"value": "n=20000"}}) == 0.15
    assert parse_disagreement({}) == 0.15
    assert parse_disagreement({"agreement": {"value": "1.7"}}) == 0.15


def test_outcome_pnl_arithmetic():
    win = outcome_pnl(price=0.39, contracts=6, won=True)
    assert win["pnl_gross"] == pytest.approx(3.66)
    assert win["fees_est"] == pytest.approx(0.07 * 6 * 0.39 * 0.61, abs=0.01)
    assert win["pnl_net"] == pytest.approx(win["pnl_gross"] - win["fees_est"])
    loss = outcome_pnl(price=0.39, contracts=6, won=False)
    assert loss["pnl_gross"] == pytest.approx(-2.34)


def test_bootstrap_deterministic_and_degenerate():
    vals = [0.05, 0.10, 0.15, 0.20]
    assert bootstrap_ci(vals) == bootstrap_ci(vals, seed=20261228)
    assert bootstrap_ci([0.07]) == (0.07, 0.07)
    assert bootstrap_ci([]) is None


def test_config_metrics_expected_profit():
    sel = select_signals([mk_signal()], min_pass=8)
    m = config_metrics(sel, universe_n=10, cfg=Config())
    assert m["n_selected"] == 1
    # 1.0 High unit (disagreement 0.02, EV 0.10) * $10 * 0.10/0.40 = $2.50
    assert m["units_total"] == 1.0
    assert m["expected_profit_usd"] == pytest.approx(2.50)


def test_won_from_final_and_date_shift():
    final = {"home_team": "Charlotte Hornets", "away_team": "Atlanta Hawks"}
    game = {"market_side_team": "Charlotte Hornets"}
    trade = {"side": "yes", "ticker": "X-CHA"}
    # Side team IS the home team here: YES wins iff home won.
    assert _won_from_final(trade, game, final, home_won=True) is True
    assert _won_from_final(trade, game, final, home_won=False) is False
    assert _won_from_final({**trade, "side": "no"}, game, final, True) is False
    assert _won_from_final({**trade, "side": "no"}, game, final, False) is True
    assert _won_from_final(trade, {"market_side_team": "Nowhere"}, final, True) is None
    assert _shift_date("2026-12-31", 1) == "2027-01-01"
    assert _shift_date("2026-12-27", -1) == "2026-12-26"


def test_time_price_excludes_series_init():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT,"
                " ts REAL, seconds_to_close REAL, yes_mid REAL)")
    rows = [("A", 1, 100, 0.0), ("A", 2, 90, 0.50), ("A", 3, 80, 0.60),
            ("A", 4, 70, 0.60), ("A", 5, 60, 0.65)]
    con.executemany("INSERT INTO price_ticks VALUES (NULL,?,?,?,?)", rows)
    out = time_price_study(con)
    assert out["init_ticks_excluded"] == 1  # 0.00 -> 0.50 is not a move
    assert out["total_moves_counted"] == 3  # .50->.60 jump, .60->.60, .60->.65
    bucket = next(b for b in out["buckets"] if b["bucket"] == "[60,300)")
    assert bucket["jumps_ge_010"] == 1


def test_ws_study_excludes_identical_prices(tmp_path):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE markets (ticker TEXT, close_time TEXT)")
    con.execute("INSERT INTO markets VALUES ('X-1', '2027-01-01T00:00:00Z')")
    close_ts = 1798761600.0  # 2027-01-01T00:00:00Z
    path = tmp_path / "ws.jsonl"
    lines = []
    for i, (dt, px) in enumerate([(3600, 0.50), (3500, 0.50), (3400, 0.62),
                                  (3300, 0.62), (3200, 0.55)]):
        lines.append(json.dumps({"ticker": "X-1", "ts": close_ts - dt,
                                 "price_usd": px}))
    path.write_text("\n".join(lines))
    out = ws_time_price_study(con, path)
    assert out["identical_price_excluded"] == 2
    assert out["total_moves_counted"] == 2
    bucket = next(b for b in out["buckets"] if b["bucket"] == "[300,900)")
    assert bucket["moves"] == 0  # all ticks are >3000s to close


def _mini_db():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE signals (id INTEGER, ts REAL, game_id TEXT,"
                " ticker TEXT, strategy_id TEXT, side TEXT, model_prob REAL,"
                " market_prob REAL, price_usd REAL, ev_per_contract REAL,"
                " units REAL, decision TEXT, decision_reason TEXT)")
    con.execute("CREATE TABLE validation_gates (signal_id INTEGER,"
                " gate_name TEXT, passed INTEGER, value TEXT, detail TEXT)")
    return con


def test_load_deduped_keeps_latest_per_key():
    con = _mini_db()
    for sid, ts, ev in ((1, 100.0, 0.01), (2, 200.0, 0.09)):
        con.execute("INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (sid, ts, "G", "T", "S", "yes", 0.5, 0.4, 0.4, ev, 0.25,
                     "REJECT", ""))
        for gname in MARKET:
            con.execute("INSERT INTO validation_gates VALUES (?,?,?,?,?)",
                        (sid, gname.upper(), 1,
                         "0.02" if gname == "agreement" else "x", ""))
    deduped = load_deduped_signals(con)
    assert len(deduped) == 1
    assert deduped[0]["id"] == 2 and deduped[0]["profile"] == "market_slate"
    assert deduped[0]["disagreement"] == pytest.approx(0.02)


def test_prereg_hash_matches_sidecar():
    prereg = ROOT / "strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json"
    digest = verify_prereg(prereg)
    assert digest == hashlib.sha256(prereg.read_bytes()).hexdigest()


def test_real_db_readonly_and_sweep_rows():
    db = ROOT / "data/savehumanity.db"
    if not db.exists():
        pytest.skip("committed DB not present")
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        from savehumanity.gate_sweep__shf7b3867f import run_sweeps
        sigs = load_deduped_signals(con)
        assert len(sigs) >= 1
        rows = run_sweeps(sigs, Config())
        # 5 hard sets * 6 thresholds + 2 EV floors + 1 LOO per stored gate
        assert len(rows) == 30 + 2 + 12
        frozen = next(r for r in rows if r["config"] == "thr8__FROZEN_SPORTS")
        assert 0 <= frozen["n_selected"] <= len(sigs)
        tp = time_price_study(con)
        assert tp["total_moves_counted"] >= 0
    finally:
        con.close()
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before
