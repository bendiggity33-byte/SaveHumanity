"""Session sh_4b843912: dead-book mid fix (markets ingest + exits pricing)
and the gate-configuration tournament / strategy leaderboard.

Offline only: synthetic DB rows + fixtures, no network.
"""
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.category_audit import backfill_categories, repair_dead_book_mids
from savehumanity.config import Config, categorize_series
from savehumanity.gate_tournament import (
    GateConfig, ablation_configs, build_leaderboard, emitting_config,
    evaluate_config, load_signals, render_markdown, signal_qualifies, sweep_grid)
from savehumanity.kalshi_markets import row_from_market
from savehumanity.price_tracker import usable_yes_price

CFG = Config()


# ---------------------------------------------------------------- dead-book
def test_row_from_market_dead_book_has_no_mid():
    m = {"ticker": "KXTEST-1", "series_ticker": "KXNBA",
         "yes_bid_dollars": "0.0000", "yes_ask_dollars": "1.0000",
         "last_price_dollars": "0.0100"}
    r = row_from_market(m, CFG, retrieved_at=1000.0)
    assert r["yes_mid"] is None            # was: fictitious 0.50
    assert r["last_price"] == 0.01

def test_row_from_market_live_book_mid_unchanged():
    m = {"ticker": "KXTEST-2", "series_ticker": "KXNBA",
         "yes_bid_dollars": "0.5500", "yes_ask_dollars": "0.6100"}
    r = row_from_market(m, CFG, retrieved_at=1000.0)
    assert r["yes_mid"] == 0.58

def test_usable_price_prefers_last_on_dead_book():
    # Trade 7/8 pattern: stored mid 0.50 from a 0/100 book, decided last.
    assert usable_yes_price(0.0, 1.0, 0.5, 0.99) == (0.99, "last_price_dead_book")
    assert usable_yes_price(0.0, 1.0, 0.5, 0.01) == (0.01, "last_price_dead_book")
    assert usable_yes_price(0.0, 0.0, 0.0, None) == (None, "none")
    assert usable_yes_price(0.55, 0.61, 0.5, 0.60) == (0.58, "live_book_mid")  # stored wrong mid ignored

def test_category_backfill_and_mid_repair(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    conn.execute("INSERT INTO markets(ticker,series_ticker,category,yes_bid,yes_ask,yes_mid,last_price,source,retrieved_at) "
                 "VALUES('KXXRP-26DEC26-1','KXXRP','Other',0,1,0.5,0.99,'kalshi_demo',1)")
    conn.execute("INSERT INTO markets(ticker,series_ticker,category,yes_bid,yes_ask,yes_mid,last_price,source,retrieved_at) "
                 "VALUES('KXUSDZARAH-1','KXUSDZARAH','Other',0.4,0.42,0.41,0.41,'kalshi_demo',1)")
    conn.commit()
    dry = backfill_categories(conn, CFG, apply=False)
    assert dry["other_before"] == 2 and dry["other_after"] == 0
    assert conn.execute("SELECT category FROM markets WHERE ticker='KXXRP-26DEC26-1'").fetchone()[0] == "Other"
    backfill_categories(conn, CFG, apply=True)
    cats = dict(conn.execute("SELECT ticker, category FROM markets").fetchall())
    assert cats["KXXRP-26DEC26-1"] == "Crypto" and cats["KXUSDZARAH-1"] == "Economics"
    rep = repair_dead_book_mids(conn, apply=True)
    assert rep["markets_mid_fixed"] >= 1
    m = conn.execute("SELECT yes_mid FROM markets WHERE ticker='KXXRP-26DEC26-1'").fetchone()[0]
    assert m is None
    conn.close()

def test_new_category_prefixes_title_evidenced():
    assert categorize_series("KXUSDZARAH", CFG) == "Economics"
    assert categorize_series("KXQUICKSETTLE", CFG) == "Other"  # frozen mystery-series decision (see config)
    assert categorize_series("KXTEMPLAXHS", CFG) == "Weather"
    assert categorize_series("KX1SONGMEXICO", CFG) == "Culture"
    assert categorize_series("KXTRUEV", CFG) == "Commodities"


# ---------------------------------------------------------------- exits path
def test_exits_use_last_price_on_dead_book_not_fictitious_mid(tmp_path):
    from savehumanity.exits import evaluate_open_exits
    conn = dbmod.connect(tmp_path / "t2.db")
    now = 1798437600.0
    conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,yes_bid,yes_ask,yes_mid,last_price,game_id,market_kind,source,retrieved_at) "
                 "VALUES('KXNBAGAME-26DEC27CHAMIA-CHA','KXNBAGAME-26DEC27CHAMIA','KXNBAGAME','t','NBA',0,1,0.5,0.99,'MK-1','moneyline','kalshi_demo',?)", (now,))
    conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,yes_bid,yes_ask,yes_mid,last_price,game_id,market_kind,source,retrieved_at) "
                 "VALUES('KXNBAGAME-26DEC27MILORL-MIL','KXNBAGAME-26DEC27MILORL','KXNBAGAME','t','NBA',0,1,0.5,0.01,'MK-2','moneyline','kalshi_demo',?)", (now,))
    for tid, mid_, ticker, entry in ((1, "g1", "KXNBAGAME-26DEC27CHAMIA-CHA", 0.35),
                                     (2, "g2", "KXNBAGAME-26DEC27MILORL-MIL", 0.27)):
        conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,units,strategy_id,status,placed_at,source) "
                     "VALUES(?,?,?,?,?,0.25,'SH-STRAT-005-market-slate-neutral-fullgame-v1','resting',?,'kalshi_demo')",
                     (tid, ticker, "yes", 10, entry, now))
    conn.commit()
    outcomes = evaluate_open_exits(conn, CFG, mode="seed")
    by_trade = {o["trade_id"]: o for o in outcomes}
    # Winner at last 0.99 -> TAKE_PROFIT at the TRUE price (not mid 0.50 hold).
    assert by_trade[1]["rule"] == "TAKE_PROFIT" and by_trade[1]["price_source"] == "last_price_dead_book"
    # Loser at last 0.01 -> HARD_STOP (fictitious 0.50 would have HELD it).
    assert by_trade[2]["rule"] == "HARD_STOP"
    conn.close()


# ---------------------------------------------------------------- tournament
def _sig(i, *, passes, ev=None, price=0.40, model=0.55, dis=0.05, hard=True, ts=None):
    gates = {k: (k in passes) for k in
             ["freshness", "provenance", "edge_ev", "agreement", "luck_band",
              "sample_mc", "injury_risk", "liquidity", "concentration", "risk_limits"]}
    if not hard:
        gates["provenance"] = False
    return {"id": i, "ts": ts if ts is not None else 1000.0 + i, "ticker": f"T{i}",
            "strategy_id": "S1", "game_id": f"G{i}", "side": "yes",
            "model_prob": model, "market_prob": price, "price_usd": price,
            "ev_per_contract": ev, "units": 0.25, "decision": "REJECT",
            "gates": gates, "disagreement": dis, "mtm_held_price": price}

ALL10 = ["freshness", "provenance", "edge_ev", "agreement", "luck_band",
         "sample_mc", "injury_risk", "liquidity", "concentration", "risk_limits"]

def test_signal_qualifies_respects_k_hard_ev_disagreement():
    s = _sig(1, passes=ALL10)
    assert signal_qualifies(s, GateConfig(name="t", required_passes=8))
    s7 = _sig(2, passes=[g for g in ALL10 if g not in ("liquidity", "concentration", "luck_band")])  # 7 passes, both hard included
    assert not signal_qualifies(s7, GateConfig(name="t", required_passes=8))
    assert signal_qualifies(s7, GateConfig(name="t", required_passes=7))
    s_hard = _sig(3, passes=ALL10, hard=False)
    assert not signal_qualifies(s_hard, GateConfig(name="t", required_passes=5))  # hard blocks at any k
    s_hi_dis = _sig(4, passes=ALL10, dis=0.40)
    assert not signal_qualifies(s_hi_dis, GateConfig(name="t", required_passes=8, max_disagreement=0.15))
    assert signal_qualifies(s_hi_dis, GateConfig(name="t", required_passes=8, max_disagreement=None))

def test_evaluate_config_staking_and_stability():
    sigs = [_sig(i, passes=ALL10, ts=1000.0 + i) for i in range(12)]
    r = evaluate_config(sigs, emitting_config(CFG), CFG)
    assert r["n_bets"] == 12 and r["stable"] and r["model_implied_pnl_usd"] > 0
    assert all(b["units"] <= 1.0 for b in r["bets"])  # 1-unit cap binds

def test_sweep_shape_and_ablation_never_drops_hard_gates():
    grid = sweep_grid()
    # Priority 8 (2026-12-30): the grid now covers gate counts 1..10 (was
    # 5..10 / 432) — 10 counts x 3 hard variants x 4 EV floors x 3
    # disagreement caps x 2 price floors.
    assert len(grid) == 720
    ks = {c.required_passes for c in grid}
    assert ks == set(range(1, 11))
    assert emitting_config(CFG).required_passes == 8
    for c in ablation_configs():
        assert "provenance" not in c.drop_gates and "risk_limits" not in c.drop_gates

def test_build_leaderboard_from_tmp_db(tmp_path):
    conn = dbmod.connect(tmp_path / "t3.db")
    for i in range(3):
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (2000.0 + i, f"G{i}", f"KXNBAGAME-T{i}", "SH-STRAT-001-fullgame-dual-estimator-v2",
             "yes", 0.6, 0.5, 0.5, 0.08, 0.5, "REJECT", "x", 2000.0 + i))
        sid = cur.lastrowid
        for gname in ALL10:
            disp = {"freshness": "FRESHNESS", "provenance": "PROVENANCE", "edge_ev": "EDGE_EV",
                    "agreement": "AGREEMENT", "luck_band": "LUCK_BAND", "sample_mc": "SAMPLE_MC",
                    "injury_risk": "INJURY_RISK", "liquidity": "LIQUIDITY",
                    "concentration": "CONCENTRATION", "risk_limits": "RISK_LIMITS"}[gname]
            conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?,?)",
                         (sid, disp, 1, "0.05" if gname == "agreement" else "1", "d"))
        conn.execute("INSERT INTO simulations(game_id,ts,disagreement) VALUES(?,?,?)", (f"G{i}", 1999.0 + i, 0.05))
    conn.commit()
    payload = build_leaderboard(conn, CFG)
    assert payload["n_signals"] == 3 and payload["settled_trades"] == 0
    assert payload["leaderboard"] and payload["emitting"]["n_bets"] == 3
    md = render_markdown(payload)
    assert "STRATEGY LEADERBOARD" in md and "model-implied" in md
    conn.close()
