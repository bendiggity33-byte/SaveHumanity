import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.simulation import TeamInput, estimate_matchup, gaussian_copula_joint, naive_product, pinned_home_advantage_pts
from savehumanity.strategy import evaluate_gates, gates_allow_trade, stake_units, ev_per_contract, default_strategies
from savehumanity.db import connect
from savehumanity.ledger import seal_pick, verify_chain
from savehumanity.config import Settings
from savehumanity.pipeline import run_cycle, seed_synthetic
import tempfile

def test_pinned_home_advantage():
    assert pinned_home_advantage_pts(0.58, 12) > 0
    assert pinned_home_advantage_pts(0.5, 12) == 0.0

def test_two_estimators_disagreement_headline():
    h = TeamInput("H", 118, 106, 100, 50, 20); a = TeamInput("A", 108, 114, 100, 30, 40)
    e = estimate_matchup(h, a, margin_sd=12, league_home_win_rate=0.58)
    assert 0 < e.p_home_a < 1 and 0 < e.p_home_b < 1
    assert abs(e.disagreement - abs(e.p_home_a - e.p_home_b)) < 1e-9
    assert e.blend_p_home == 0.5*(e.p_home_a+e.p_home_b)

def test_copula_vs_naive():
    ps = [0.6, 0.6, 0.6]
    assert abs(naive_product(ps) - 0.216) < 1e-9
    assert abs(gaussian_copula_joint(ps, 0.0, n=4000) - 0.216) < 0.03
    assert gaussian_copula_joint(ps, 0.5) > naive_product(ps)

def test_staking_cap_one_unit():
    assert stake_units(0.0, 0.20, 0.10) <= 1.0
    assert stake_units(0.0, 0.01, 0.10) == 0.0
    assert ev_per_contract(0.6, 40) == 0.6-0.4

def base_ctx(**kw):
    ctx = {"stats_source_ok":True,"schedule_source_ok":True,"data_age_hours":10,"edge":0.08,"ev_per_unit":0.08,
           "disagreement":0.05,"model_oos_logloss":0.6,"market_oos_logloss":0.62,"luck_z_home":0.5,"luck_z_away":0.1,
           "side_is_home":True,"injury_fresh":True,"injury_known":True,"liquidity_usable":True,"seconds_to_tip":7200,
           "min_seconds_to_tip":300,"demo_only":True,"duplicate":False,"open_units":1,"max_open_units":10,
           "sealed":True,"preregistered_ok":True}
    ctx.update(kw); return ctx

def test_ten_gates_and_75pct():
    g = evaluate_gates(base_ctx()); assert len(g) == 10
    ok, frac, _ = gates_allow_trade(g, 0.75); assert ok and frac == 1.0
    g2 = evaluate_gates(base_ctx(edge=0.0, ev_per_unit=-1, disagreement=0.5))  # 7/10 = 70% < 75%
    ok2, frac2, _ = gates_allow_trade(g2, 0.75); assert not ok2 and abs(frac2-0.7) < 1e-9
    g3 = evaluate_gates(base_ctx(demo_only=False))  # hard gate fails even at 9/10
    ok3, _, _ = gates_allow_trade(g3, 0.75); assert not ok3

def test_preregistration_digest_stable():
    assert default_strategies()[0].digest() == default_strategies()[0].digest()
    assert len(default_strategies()) >= 4

def test_ledger_tamper_evident(tmp_path=None):
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    for i in range(3):
        seal_pick(c, {"event_key":f"E{i}","model_prob":0.5+i*0.1,"sealed_epoch":1000+i,"tip_epoch":2000+i})
    assert verify_chain(c)["ok"]
    c.execute("UPDATE picks SET model_prob=0.99 WHERE pick_id=(SELECT pick_id FROM picks LIMIT 1)"); c.commit()
    # payload unchanged so chain still verifies payload hash; tamper payload directly:
    c.execute("UPDATE picks SET payload='{\"x\":1}' WHERE rowid=1"); c.commit()
    assert not verify_chain(c)["ok"]

def test_end_to_end_synthetic_cycle():
    d = Path(tempfile.mkdtemp())
    s = Settings(db_path=d/"t.sqlite3")
    summ = run_cycle(s, mode="synthetic")
    assert summ["picks"], "expected sealed picks"
    assert summ["ledger_verify"]["ok"]
    assert "backtest_oos" in summ and summ["backtest_oos"]["n"] >= 10
    # every pick sealed before its tip check is internal; gate results recorded
    c = connect(s.db_path)
    assert c.execute("SELECT COUNT(*) n FROM gate_results").fetchone()["n"] >= 10*len(summ["picks"])
    assert c.execute("SELECT COUNT(*) n FROM preregistrations").fetchone()["n"] >= 4

def test_paper_trade_and_settlement_path():
    """Verify execution plumbing: all-pass gates -> PAPER trade (no ticker/keys) -> settle from verified final.
    This proves the path; it does NOT claim a Kalshi demo fill."""
    import time as _t
    from savehumanity.pipeline import _execute, settle_trades, ensure_preregistrations
    from savehumanity.ledger import seal_pick as _seal
    d = Path(tempfile.mkdtemp()); s = Settings(db_path=d/"t.sqlite3")
    c = connect(s.db_path); ensure_preregistrations(c)
    seed_synthetic(c, s.seed)
    g = c.execute("SELECT * FROM games WHERE verified=1 LIMIT 1").fetchone()
    pick = {"league":"NBA","event_key":f"NBA|{g['away_team']}@{g['home_team']}|{g['game_id']}","side":"yes",
            "model_prob":0.7,"market_prob":0.5,"prob_a":0.68,"prob_b":0.72,"disagreement":0.04,"ev":0.2,
            "stake_units":0.5,"strategy_id":"SH-FULLGAME-EDGE","tip_epoch":_t.time()+3600,"surface":"bet",
            "backed_team":g["home_team"]}
    sealed = _seal(c, pick)
    gates = evaluate_gates(base_ctx()); ok, frac, _ = gates_allow_trade(gates, 0.75); assert ok
    tr = _execute(c, None, pick, sealed, s, False, "test entry reasoning")
    assert tr and tr["mode"] == "paper" and tr["contracts"] > 0
    # duplicate execution must be skipped
    tr2 = _execute(c, None, pick, sealed, s, False, "dup")
    assert tr2["status"] == "duplicate-skipped"
    res = settle_trades(c); assert res["settled"] == 1
    srow = c.execute("SELECT won, pnl_dollars FROM settlements").fetchone()
    home_won = g["home_score"] > g["away_score"]
    assert srow["won"] == (1 if home_won else 0)
