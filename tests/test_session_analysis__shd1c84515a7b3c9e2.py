"""Session d1c84515 (Issue #256) tests. SYN fixtures are labelled synthetic
and never touch the real DB except the guarded read-only smoke test."""
import sqlite3

import pytest

from savehumanity.session_analysis__shd1c84515a7b3c9e2 import (
    clear_rate,
    gaussian_copula_joint,
    gate_audit,
    parlay_9of10,
    replica_decision,
    stale_open_trades,
    time_price_stats,
)


def _mem_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        """
        CREATE TABLE signals (id INTEGER PRIMARY KEY, strategy_id TEXT, decision TEXT,
                              ev_per_contract REAL, units REAL);
        CREATE TABLE validation_gates (signal_id INTEGER, gate_name TEXT, passed INTEGER);
        CREATE TABLE trades (id INTEGER PRIMARY KEY, ticker TEXT, side TEXT, contracts INTEGER,
                             price_usd REAL, units REAL, status TEXT, pnl_usd REAL,
                             category TEXT, league TEXT, strategy_id TEXT);
        CREATE TABLE price_ticks (ticker TEXT, ts REAL, seconds_to_close REAL,
                                  yes_mid REAL, last_price REAL);
        CREATE TABLE price_moves (ticker TEXT, news_status TEXT);
        CREATE TABLE markets (ticker TEXT, retrieved_at REAL);
        CREATE TABLE simulations (game_id TEXT, ts REAL, disagreement REAL);
        CREATE TABLE weather_events (ticker TEXT, source TEXT);
        CREATE TABLE weather_revisions (ts REAL, forecast_value REAL, source TEXT);
        CREATE TABLE weather_actuals (ts REAL, value REAL);
        CREATE TABLE player_game_stats (x TEXT);
        CREATE TABLE players (x TEXT);
        CREATE TABLE ledger (seq INTEGER, ts REAL, kind TEXT, payload TEXT,
                             prev_hash TEXT, entry_hash TEXT);
        """
    )
    return conn


GATES10 = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
           "INJURY_RISK", "LIQUIDITY", "SAMPLE_MC", "CONCENTRATION", "RISK_LIMITS"]


def _seed_signal(conn, sid, decision, failed=()):
    conn.execute("INSERT INTO signals VALUES (?,?,?,?,?)",
                 (sid, "SYN-STRAT", decision, 0.05, 0.25))
    for g in GATES10:
        conn.execute("INSERT INTO validation_gates VALUES (?,?,?)",
                     (sid, g, 0 if g in failed else 1))


def test_replica_rule_threshold_and_hard_gates():
    g = {k: True for k in GATES10}
    assert replica_decision(g)[0] == "BET"
    g7 = dict(g, EDGE_EV=False, AGREEMENT=False, FRESHNESS=False)
    assert replica_decision(g7) == ("REJECT", 0.7)
    g8_hard_fail = dict(g, EDGE_EV=False, PROVENANCE=False)
    assert replica_decision(g8_hard_fail)[0] == "REJECT"  # 80% but hard gate fails
    assert replica_decision(g8_hard_fail, flip="PROVENANCE")[0] == "BET"


def test_gate_audit_replica_and_ablation_on_syn_fixture():
    conn = _mem_db()
    _seed_signal(conn, 1, "BET")
    _seed_signal(conn, 2, "REJECT", failed=("PROVENANCE",))       # 90% hard fail
    _seed_signal(conn, 3, "REJECT", failed=("EDGE_EV", "AGREEMENT", "FRESHNESS"))
    a = gate_audit(conn)
    assert a["replica_agree"] == 3 and a["signals"] == 3
    abl = {x["gate"]: x for x in a["ablation"]}
    assert abl["PROVENANCE"]["extra_bets_if_flipped_pass"] == 1
    assert abl["PROVENANCE"]["extra_bets_if_dropped"] == 0  # hard gate absent -> still REJECT
    assert a["one_away_rejects"] == [{"signal_id": 2, "sole_failed_gate": "PROVENANCE"}]


def test_clear_rate_9_of_10():
    rate, hits = clear_rate([30, 28, 26, 24, 25, 27, 29, 31, 24, 26], 23.5, "over")
    assert (rate, hits) == (1.0, 10)
    rate, hits = clear_rate([10, 12, 30, 28, 26, 24, 25, 27, 29, 31], 23.5, "over")
    assert (hits, rate) == (8, 0.8)
    assert clear_rate([], 23.5) == (None, 0)


def test_copula_rho0_equals_naive_and_rho_positive_lifts_joint():
    probs = [0.7, 0.6, 0.8]
    naive = 0.7 * 0.6 * 0.8
    assert gaussian_copula_joint(probs, rho=0.0) == pytest.approx(naive)
    lifted = gaussian_copula_joint(probs, rho=0.5, n_sims=40000, seed=7)
    assert lifted > naive + 0.02  # positive correlation -> all-clear more likely


def test_parlay_9of10_dual_reporting():
    legs = [
        {"player": "SYN-A", "line": 23.5, "side": "over",
         "last_values": [30, 28, 26, 24, 25, 27, 29, 31, 24, 26]},   # 10/10
        {"player": "SYN-B", "line": 10.5, "side": "over",
         "last_values": [12] * 9 + [5]},                              # 9/10
        {"player": "SYN-C", "line": 10.5, "side": "over",
         "last_values": [12] * 5 + [5] * 5},                          # 5/10
    ]
    out = parlay_9of10(legs, rho=0.0)
    assert [r["eligible_9of10"] for r in out["legs"]] == [True, True, False]
    assert out["naive_product"] == pytest.approx(1.0 * 0.9 * 0.5)
    assert out["rho_adjusted_joint"] == pytest.approx(out["naive_product"])


def test_stale_guard_flags_past_close_and_pinned_mark():
    trades = [
        {"id": 1, "ticker": "SYN-A", "status": "resting",
         "market_close_time": "2026-12-27T00:00:00Z", "mark_price": 0.5},
        {"id": 2, "ticker": "SYN-B", "status": "resting",
         "market_close_time": "2026-12-30T00:00:00Z", "mark_price": 0.01},
        {"id": 3, "ticker": "SYN-C", "status": "resting",
         "market_close_time": "2026-12-30T00:00:00Z", "mark_price": 0.55},
        {"id": 4, "ticker": "SYN-D", "status": "closed",
         "market_close_time": "2026-12-27T00:00:00Z", "mark_price": 0.5},
        {"id": 5, "ticker": "KXNBAGAME-26DEC26AAA-BBB", "status": "resting",
         "market_close_time": "2026-12-30T00:00:00Z", "mark_price": 0.55},
        {"id": 6, "ticker": "SYN-F", "status": "resting",
         "market_close_time": "2026-12-30T00:00:00Z", "mark_price": 0.55,
         "market_last_held": 0.99},
    ]
    flagged = stale_open_trades(trades, "2026-12-28T05:53:43Z")
    assert [f["trade_id"] for f in flagged] == [1, 2, 5, 6]


def test_time_price_stats_on_syn_ticks():
    conn = _mem_db()
    # price rises as seconds_to_close falls -> corr(price, sec) strongly negative
    for i in range(6):
        conn.execute("INSERT INTO price_ticks VALUES (?,?,?,?,?)",
                     ("SYN-T", 1000.0 + i * 100, 5000 - i * 100, 0.30 + i * 0.05, None))
    conn.execute("INSERT INTO price_ticks VALUES ('SYN-THIN',1,1,0.5,NULL)")
    s = time_price_stats(conn, min_ticks=5)
    assert s["distinct_tickers"] == 2 and s["tickers_ge_min"] == 1
    top = s["top_by_jumps"][0]
    assert top["ticker"] == "SYN-T" and top["drift_usd"] == pytest.approx(0.25)
    assert top["corr_price_seconds_to_close"] == pytest.approx(-1.0)


def test_real_db_smoke_read_only():
    import os
    from pathlib import Path
    from savehumanity.session_analysis__shd1c84515a7b3c9e2 import build_analysis
    db = Path("data/savehumanity.db")
    if not db.exists() or os.environ.get("SH_SKIP_DB_SMOKE"):
        pytest.skip("snapshot DB not present")
    a = build_analysis(str(db))
    assert a["gates"]["signals"] > 0
    assert a["gates"]["replica_agreement"] >= 0.95
    assert a["slate"]["latest_markets_total"] > 1000
