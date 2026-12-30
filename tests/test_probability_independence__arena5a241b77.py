"""Regression tests for the 2026-12-30 critical-engineering session
(arena/5a241b77): probability independence, settlement idempotency,
event-clustered statistics, per-event MC seeds, reconciliation books.

Synthetic rows below are UNIT-TEST FIXTURES ONLY — they pin code behaviour
and are never used as evidence of profitability.
"""
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.simulation import (derive_game_seed, mc_standard_error,
                                     required_sims_for_stderr)

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Schema v2 migration
# ---------------------------------------------------------------------------
def test_v2_migration_adds_columns_to_old_db(tmp_path):
    path = tmp_path / "old.db"
    c = sqlite3.connect(str(path))
    c.executescript("""
    CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL,
      game_id TEXT, ticker TEXT, strategy_id TEXT, side TEXT,
      model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units INTEGER, decision TEXT NOT NULL,
      decision_reason TEXT, created_at REAL);
    CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT,
      signal_id INTEGER, client_order_id TEXT UNIQUE, ticker TEXT, side TEXT,
      contracts INTEGER, price_usd REAL, units INTEGER, strategy_id TEXT,
      category TEXT, league TEXT, status TEXT, entry_reason TEXT,
      exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT,
      pnl_usd REAL, kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
    CREATE TABLE settlements (id INTEGER PRIMARY KEY AUTOINCREMENT,
      trade_id INTEGER, game_id TEXT, settled_at REAL, verified_source TEXT,
      outcome TEXT, pnl_usd REAL);
    """)
    c.execute("INSERT INTO signals(ts,decision,model_prob) VALUES(1,'BET',0.6)")
    c.commit(); c.close()
    conn = dbmod.connect(path)  # migrates
    assert {"independent_prob", "blended_prob", "prob_kind"} <= dbmod.table_columns(conn, "signals")
    assert "fee_usd" in dbmod.table_columns(conn, "trades")
    row = conn.execute("SELECT independent_prob, prob_kind FROM signals WHERE id=1").fetchone()
    assert row[0] is None  # legacy row stays NULL — never back-filled with invented values
    v = conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
    assert v[0] == "2"
    conn.close()


def test_table_columns_probe_on_snapshot_db(tmp_path):
    # Read-only consumers against a pre-v2 DB must probe, not crash.
    path = tmp_path / "snap.db"
    conn = dbmod.connect(path)
    conn.execute("INSERT INTO signals(ts,decision) VALUES(1,'REJECT')")
    conn.commit(); conn.close()
    ro = dbmod.connect_readonly(path)
    assert "independent_prob" in dbmod.table_columns(ro, "signals")
    assert dbmod.table_columns(ro, "no_such_table") == set()
    ro.close()


# ---------------------------------------------------------------------------
# Per-event seeds + MC convergence helpers
# ---------------------------------------------------------------------------
def test_derive_game_seed_reproducible_and_event_specific():
    a = derive_game_seed(20261225, "GAME-A")
    assert a == derive_game_seed(20261225, "GAME-A")
    assert a != derive_game_seed(20261225, "GAME-B")
    assert a != derive_game_seed(999, "GAME-A")
    assert 0 <= a < 2**32


def test_mc_stderr_helpers():
    assert mc_standard_error(0.5, 10_000) == pytest.approx(0.005)
    assert mc_standard_error(0.5, 0) == float("inf")
    n = required_sims_for_stderr(0.5, 0.005)
    assert n == 10_000
    assert required_sims_for_stderr(0.5, 0.01) < n
    with pytest.raises(ValueError):
        required_sims_for_stderr(0.5, 0.0)


# ---------------------------------------------------------------------------
# Event-clustered statistics
# ---------------------------------------------------------------------------
def _clustered_rows(n_clusters=10, per=10):
    rows = []
    for c in range(n_clusters):
        base = 0.0 if c % 2 == 0 else 10.0  # extreme between-cluster variance
        for i in range(per):
            rows.append({"cluster": f"E{c}", "v": base + (0.01 if i else -0.01)})
    return rows


def test_cluster_summary_shows_design_effect():
    from savehumanity.stats_cluster import summarize_clustered
    s = summarize_clustered(_clustered_rows(), lambda r: r["v"])
    assert s["n"] == 100 and s["n_clusters"] == 10
    assert s["effective_n"] < 20          # ICC ~ 1: 100 signals ≈ 10 independent obs
    assert s["cluster_se"] > 3 * s["naive_se"]
    # Singleton clusters: effective_n == n exactly.
    single = summarize_clustered([{"cluster": f"E{i}", "v": float(i)} for i in range(20)],
                                 lambda r: r["v"])
    assert single["effective_n"] == pytest.approx(20, abs=0.5)


def test_cluster_bootstrap_resamples_events():
    from savehumanity.stats_cluster import cluster_bootstrap_ci
    rows = _clustered_rows()
    b = cluster_bootstrap_ci(rows, lambda r: r["v"], n_boot=500, seed=7)
    assert b["n_clusters"] == 10
    assert b["ci_low"] is not None and b["ci_high"] > b["ci_low"]
    assert b["ci_low"] <= b["estimate"] <= b["ci_high"] or abs(b["estimate"] - 5.0) < 0.5
    # Deterministic given seed.
    b2 = cluster_bootstrap_ci(rows, lambda r: r["v"], n_boot=500, seed=7)
    assert b == b2
    # One cluster: no fake zero-width CI.
    one = cluster_bootstrap_ci([{"cluster": "E", "v": 1.0}] * 5, lambda r: r["v"])
    assert one["ci_low"] is None and one["n_clusters"] == 1


# ---------------------------------------------------------------------------
# Probability audit on a synthetic-but-structured DB
# ---------------------------------------------------------------------------
def _iso(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _audit_db(tmp_path):
    path = tmp_path / "audit.db"
    conn = dbmod.connect(path)
    conn.execute("INSERT INTO games(game_id,league,date,home_team,away_team,status,source,verified) "
                 "VALUES('G1','NBA','2026-12-31','Home','Away','scheduled','test',0)")
    conn.execute("INSERT INTO markets(ticker,event_ticker,category,side_team,game_id,market_kind,yes_bid,yes_ask)"
                 " VALUES('T1','E1','NBA','Home','G1','moneyline',0.48,0.52)")
    conn.execute("INSERT INTO markets(ticker,event_ticker,category,side_team,game_id,market_kind)"
                 " VALUES('T2','E2','NBA','Home','G1','moneyline')")
    # As-of sim at ts=100 (A=.8 B=.6 C=.7 blend=.7 mkt=.5 final=.6); future sim .1s must be ignored.
    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
                 "estimator_c_home_win,disagreement,blended_home_win,market_home_win,final_home_win,n_sims)"
                 " VALUES('G1',100,0.8,0.6,0.7,0.2,0.7,0.5,0.6,10000)")
    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
                 "estimator_c_home_win,disagreement,blended_home_win,market_home_win,final_home_win,n_sims)"
                 " VALUES('G1',300,0.1,0.1,0.1,0.0,0.1,0.5,0.1,10000)")
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,decision,independent_prob,blended_prob,prob_kind)"
                 " VALUES(200,'G1','T1','S','yes',0.62,0.5,0.5,'BET',0.7,0.62,'moneyline_market_anchored')")
    # Lookahead: resolution evidence (ts=50) predates the signal (ts=200) -> excluded.
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,decision,independent_prob,blended_prob,prob_kind)"
                 " VALUES(200,'G1','T2','S','yes',0.9,0.5,0.5,'BET',0.9,0.9,'moneyline_market_anchored')")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts) VALUES('T1','yes',?)",
                 (_iso(400),))
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts) VALUES('T2','yes',?)",
                 (_iso(50),))
    conn.commit(); conn.close()
    return path


def test_probability_audit_separates_sources_and_guards_leakage(tmp_path):
    from savehumanity.probability_audit import build
    payload = build(_audit_db(tmp_path))
    assert payload["counters"]["lookahead_excluded"] == 1
    assert payload["n_resolved_signals"] == 1
    sc = payload["scores"]
    # independent from signals.independent_prob (0.7), NOT the blend (0.62).
    assert sc["independent_model"]["brier"] == pytest.approx((0.7 - 1) ** 2, abs=1e-6)
    assert sc["blended_final"]["brier"] == pytest.approx((0.62 - 1) ** 2, abs=1e-6)
    # Estimator A from the AS-OF sim (0.8), never the future sim (0.1).
    assert sc["estimator_a"]["brier"] == pytest.approx((0.8 - 1) ** 2, abs=1e-6)
    assert sc["estimator_b"]["n"] == 1
    md = __import__("savehumanity.probability_audit", fromlist=["render_markdown"]).render_markdown(payload)
    assert "CONTAMINATED" in md


# ---------------------------------------------------------------------------
# pipeline._emit_signal persists independent vs blended
# ---------------------------------------------------------------------------
def test_emit_signal_stores_independent_and_blended(tmp_path):
    from savehumanity import pipeline
    conn = dbmod.connect(tmp_path / "emit.db")
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": []}
    pipeline._emit_signal(
        conn, Config(), game={"game_id": "G9", "league": "NBA",
                              "home_team": "H", "away_team": "A"},
        ticker="T9", strategy_id="S-TEST", side="yes", p_final=0.62,
        market_p=0.50, price=0.50, disagreement=0.10, luck_z=0.0,
        n_sims=10000, mc_stderr=0.005, injury_swing=0.0, relied_out=False,
        spread=0.02, open_interest=1000, freshness={}, provenance_ok=False,
        kalshi_client=None, summary=summary, mode="seed", sim={},
        p_independent=0.71, prob_kind="moneyline_market_anchored")
    r = conn.execute("SELECT independent_prob, blended_prob, model_prob, prob_kind "
                     "FROM signals WHERE ticker='T9'").fetchone()
    assert r["independent_prob"] == pytest.approx(0.71)
    assert r["blended_prob"] == pytest.approx(0.62)
    assert r["model_prob"] == pytest.approx(0.62)  # legacy semantics kept, labelled
    assert r["prob_kind"] == "moneyline_market_anchored"
    conn.close()


def test_emit_signal_legacy_caller_labelled(tmp_path):
    from savehumanity import pipeline
    conn = dbmod.connect(tmp_path / "emit2.db")
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": []}
    pipeline._emit_signal(
        conn, Config(), game={"game_id": "G8", "league": "NBA",
                              "home_team": "H", "away_team": "A"},
        ticker="T8", strategy_id="S-TEST", side="yes", p_final=0.60,
        market_p=0.50, price=0.50, disagreement=0.10, luck_z=0.0,
        n_sims=10000, mc_stderr=0.005, injury_swing=0.0, relied_out=False,
        spread=0.02, open_interest=1000, freshness={}, provenance_ok=False,
        kalshi_client=None, summary=summary, mode="seed", sim={})
    r = conn.execute("SELECT independent_prob, prob_kind FROM signals WHERE ticker='T8'").fetchone()
    assert r["independent_prob"] == pytest.approx(0.60)
    assert r["prob_kind"] == "legacy_p_final_only"
    conn.close()


# ---------------------------------------------------------------------------
# Market slate persists independent prob + structured simulation row
# ---------------------------------------------------------------------------
def test_slate_emit_persists_independent_and_simulation(tmp_path):
    from savehumanity import market_slate as ms
    from savehumanity.sports_data import record_ingestion
    conn = dbmod.connect(tmp_path / "slate.db")
    ts = time.time()
    record_ingestion(conn, "kalshi_demo",
                     "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                     b'{"markets": []}', "kalshi_demo_markets", 1, "test batch",
                     retrieved_at=ts)
    for team, pf, pa in (("Buffalo Bills", 27.4, 21.0), ("Denver Broncos", 22.1, 24.8)):
        conn.execute("INSERT INTO team_stats(league,team,season,games_played,wins,losses,"
                     "points_for,points_against,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                     ("NFL", team, "2026", 15, 11, 4, pf * 15, pa * 15, "test", ts))
    conn.commit()
    cfg = Config()
    cfg.n_simulations = 2000
    cfg.min_simulations = 2000
    game = {"game_id": "SLATE-G1", "league": "NFL",
            "home_team": "Buffalo Bills", "away_team": "Denver Broncos"}
    leg = {"ticker": "SLATE-T-BUF", "event_ticker": "SLATE-E", "yes_ask": 0.40,
           "yes_bid": 0.38, "yes_mid": 0.39, "last_price": 0.40,
           "open_interest": 500, "retrieved_at": ts,
           "close_time": "2099-01-01T00:00:00Z", "source": "kalshi_demo"}
    other = {"ticker": "SLATE-T-DEN", "event_ticker": "SLATE-E", "yes_ask": 0.62,
             "yes_bid": 0.60, "yes_mid": 0.61, "last_price": 0.62,
             "open_interest": 500, "retrieved_at": ts,
             "close_time": "2099-01-01T00:00:00Z", "source": "kalshi_demo"}
    summary = {"signals": 0, "rejections": 0, "bets": 0, "errors": []}
    ms.emit_signal(conn, cfg, game=game, leg=leg, other=other,
                   team="Buffalo Bills", opp_team="Denver Broncos",
                   ratings_ok=True, ratings_reasons=[], ratings_age=0.0,
                   kalshi_client=None, mode="mock", summary=summary,
                   model_ll=0.60, market_ll=0.60)
    r = conn.execute("SELECT independent_prob, blended_prob, prob_kind FROM signals "
                     "WHERE ticker='SLATE-T-BUF'").fetchone()
    assert r is not None
    assert 0.0 < r["independent_prob"] < 1.0 and 0.0 < r["blended_prob"] < 1.0
    assert r["prob_kind"] == "slate_market_anchored"
    sim = conn.execute("SELECT estimator_a_home_win, estimator_b_home_win, final_home_win "
                       "FROM simulations WHERE game_id='SLATE-G1'").fetchone()
    assert sim is not None and sim["estimator_a_home_win"] is not None
    conn.close()


# ---------------------------------------------------------------------------
# Settlement idempotency + recorded fee
# ---------------------------------------------------------------------------
def _settlement_db(tmp_path):
    conn = dbmod.connect(tmp_path / "settle.db")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,"
                 "away_score,home_score,q1_away,q2_away,q3_away,q4_away,"
                 "q1_home,q2_home,q3_home,q4_home,source,verified)"
                 " VALUES('G1','NBA','2026-12-31','Away','Home','final',100,110,"
                 "25,25,25,25,28,28,27,27,'test',1)")
    conn.execute("INSERT INTO markets(ticker,event_ticker,market_kind,side_team,game_id)"
                 " VALUES('T1','E1','moneyline','Home','G1')")
    conn.execute("INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
                 "price_usd,status,placed_at,source) VALUES(NULL,'c1','T1','yes',10,0.5,"
                 "'open',?, 'mock_kalshi_demo')", (time.time(),))
    conn.commit()
    return conn


def test_settlement_idempotent_and_fee_recorded(tmp_path):
    from savehumanity.settlement import settle_ready_trades
    conn = _settlement_db(tmp_path)
    out = settle_ready_trades(conn)
    assert len(out) == 1 and out[0]["outcome"] == "win"
    t = conn.execute("SELECT pnl_usd, fee_usd, status FROM trades WHERE id=1").fetchone()
    assert t["pnl_usd"] == pytest.approx(5.0)      # gross semantics unchanged
    assert t["fee_usd"] == pytest.approx(0.18)     # ceil(0.07*10*.5*.5 *100)/100
    assert settle_ready_trades(conn) == []          # second cycle books nothing
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 1
    conn.close()


def test_resolution_settlement_idempotent(tmp_path):
    from savehumanity.resolution_settlement import settle_from_resolutions
    conn = dbmod.connect(tmp_path / "res.db")
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
                 "status,placed_at,kalshi_order_id,source) VALUES('c2','T9','yes',4,0.25,"
                 "'resting',1000,'oid-1','kalshi_demo')")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts) "
                 "VALUES('T9','yes',?)", (_iso(2000),))
    conn.commit()
    r1 = settle_from_resolutions(conn, dry_run=False, now_ts=3000.0)
    assert len(r1["settled"]) == 1
    r2 = settle_from_resolutions(conn, dry_run=False, now_ts=3001.0)
    assert r2["settled"] == []
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 1
    t = conn.execute("SELECT pnl_usd, fee_usd FROM trades WHERE id=1").fetchone()
    assert t["pnl_usd"] == pytest.approx(3.0)
    assert t["fee_usd"] is not None and t["fee_usd"] > 0
    conn.close()


# ---------------------------------------------------------------------------
# Reconciliation books separate correctly
# ---------------------------------------------------------------------------
def test_reconciliation_books_and_discrepancies(tmp_path):
    from savehumanity.reconciliation import build
    path = tmp_path / "rec.db"
    conn = dbmod.connect(path)
    # One settled sent demo trade (win): contracts 10 @ .5 -> gross +5.0
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
                 "status,pnl_usd,placed_at,settled_at,kalshi_order_id,source)"
                 " VALUES('a','TA','yes',10,0.5,'settled',5.0,100,200,'oid-a','kalshi_demo')")
    # One resting UNSENT anomaly (kalshi_demo, local status, no oid, no placed_at)
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
                 "status,source) VALUES('b','TB','yes',5,0.5,'placed_local','kalshi_demo')")
    # One resting sent trade whose market already resolved -> discrepancy
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
                 "status,placed_at,kalshi_order_id,source) VALUES('c','TC','no',5,0.5,"
                 "'resting',100,'oid-c','kalshi_demo')")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts) "
                 "VALUES('TC','yes',?)", (_iso(500),))
    # One resolved signal for the counterfactual book
    conn.execute("INSERT INTO markets(ticker,event_ticker,category,side_team) "
                 "VALUES('TA','EA','NBA','Home')")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts) "
                 "VALUES('TA','yes',?)", (_iso(500),))
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
                 "market_prob,price_usd,decision) VALUES(10,'G','TA','S','yes',0.6,0.5,0.5,'BET')")
    conn.commit(); conn.close()
    p = build(path)
    assert p["buckets"].get("settled_realized") == 1
    assert p["buckets"].get("submitted_unsent") == 1
    assert p["buckets"].get("open_resting") == 1
    demo = p["demo_account_book"]
    assert demo["n_trades"] == 1 and demo["gross_pnl_usd"] == pytest.approx(5.0)
    kinds = {d["kind"] for d in p["discrepancies"]}
    assert "open_after_resolution" in kinds
    cf = p["counterfactual_signal_book"]
    assert cf["n_signals"] == 1 and cf["net_pnl_usd"] > 0  # won at .5 net of fee


# ---------------------------------------------------------------------------
# Calibration consumers prefer independent_prob
# ---------------------------------------------------------------------------
def test_signal_roi_calibration_prefers_independent():
    from savehumanity.signal_roi import calibration
    rows = [{"model_prob": 0.05, "independent_prob": 0.95, "market_prob": 0.5, "won": True}]
    c = calibration(rows)
    assert c["brier_model"] == pytest.approx((0.95 - 1) ** 2, abs=1e-4)
    assert c["prob_source_counts"] == {"independent_prob": 1}
    assert c["model_prob_contaminated"] is False
    legacy = calibration([{"model_prob": 0.05, "market_prob": 0.5, "won": True}])
    assert legacy["model_prob_contaminated"] is True


def test_analysis_calibration_prefers_independent():
    from savehumanity.analysis import analyse_trades
    rec = {"strategy_id": "S", "event_family": "E", "decision": "TRADE", "side": "yes",
           "model_prob": 0.05, "independent_prob": 0.95, "outcome_yes": True,
           "contracts": 10, "price_dollars": 0.5, "ev_per_contract": 0.4,
           "gate_pass_fraction": 0.9,
           "pnl": {"settled": True, "pnl_dollars": 5.0, "roi": 1.0}}
    out = analyse_trades([rec])
    assert out["calibration"]["prob_source_counts"] == {"independent_prob": 1}
    assert out["calibration"]["mean_predicted"] == pytest.approx(0.95)


# ---------------------------------------------------------------------------
# Realized gate tournament (authoritative) scores outcomes, not model EV
# ---------------------------------------------------------------------------
def test_realized_tournament_uses_realized_pnl():
    from savehumanity.authoritative_report import realized_tournament
    gates = {k: True for k in
             ("provenance", "risk_limits", "agreement", "edge_ev", "edge_vs_market")}
    rows, by_id = [], {}
    for i in range(4):
        rows.append({"signal_id": i + 1, "cluster": f"E{i}", "ts": float(i),
                     "won": i < 2, "cf_pnl": 0.4 if i < 2 else -0.6, "cf_stake": 0.6,
                     "independent_model": 0.9, "price_usd": 0.5})
        by_id[i + 1] = {"gates": dict(gates), "disagreement": 0.05, "ev_per_contract": 0.3}
    res = realized_tournament(rows, by_id)
    all_bets = next(r for r in res if r["config"] == "k>=1|none (research)")
    assert all_bets["n_bets"] == 4
    assert all_bets["net_pnl_usd"] == pytest.approx(-0.4)   # 2*(+.4) + 2*(-.6)
    assert all_bets["roi_net"] == pytest.approx(-0.4 / 2.4, abs=1e-4)


# ---------------------------------------------------------------------------
# Workflow safety guards (Priority 7)
# ---------------------------------------------------------------------------
CANONICAL_WORKFLOWS = ["cycle.yml", "daily-settle-and-pages.yml",
                       "daily-slate-refresh.yml", "market-price-collector.yml",
                       "pipeline.yml", "settle-and-report.yml"]


def test_ci_runs_on_pull_requests():
    text = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "pull_request:" in text


def test_canonical_workflows_no_ours_merge_shortcut():
    for name in CANONICAL_WORKFLOWS:
        text = (ROOT / ".github/workflows" / name).read_text()
        assert "-X ours" not in text, f"{name} still discards remote DB commits via -X ours"
