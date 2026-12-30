"""Regression tests for savehumanity.accounting_report (directive P1/P2).

The report must: (a) keep exchange-confirmed results separate from paper,
unexecuted and counterfactual results; (b) never value an unfilled order as
P&L; (c) apply the canonical synthetic-fixture rule; (d) be deterministic;
(e) open the DB read-only.
"""
from __future__ import annotations

import json
import time

import pytest

from savehumanity import accounting_report as ar
from savehumanity import db as dbmod


def _market(conn, ticker, game_id=None):
    conn.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,last_price,"
                 "open_interest,close_time,game_id,market_kind,side_team,source,retrieved_at) "
                 "VALUES(?,'t','NBA','NBA',0.5,0.52,0.51,0.51,500,'2026-12-30T00:00:00Z',?,"
                 "'moneyline','Home','kalshi_demo',?)", (ticker, game_id, time.time()))


def _signal(conn, sid, ticker, *, decision="BET", side="yes", price=0.40, model=0.55, market=0.40,
            strategy="SH-STRAT-TEST", game_id=None):
    conn.execute("INSERT INTO signals(id,ts,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
                 "decision,game_id) VALUES(?,?,?,?,?,?,?,?,?,?)",
                 (sid, time.time(), ticker, strategy, side, model, market, price, decision, game_id))


def _resolve(conn, ticker, result):
    conn.execute("INSERT INTO market_resolutions(ticker,result) VALUES(?,?)", (ticker, result))


def _trade(conn, *, status, contracts=10, price=0.40, pnl=None, source="kalshi_demo",
           lifecycle=None, filled=None, oid="OID"):
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,status,"
                 "entry_reason,placed_at,kalshi_order_id,source,pnl_usd,lifecycle_state,filled_contracts) "
                 "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (f"c-{time.time_ns()}", "KXA", "yes", contracts, price, 1.0, "SH-TEST", status, "t",
                  time.time(), oid, source, pnl, lifecycle, filled))


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "acct.db"
    conn = dbmod.connect(path)
    # trades: one fill-confirmed realized, one unfilled resting, one closed-without-evidence,
    # one paper closed, one status-only executed open.
    _trade(conn, status="closed", pnl=2.0, lifecycle="closed", filled=10, oid="OID-R")
    _trade(conn, status="resting", contracts=10, price=0.30)
    _trade(conn, status="closed", pnl=5.95, oid=None)                  # no fill evidence
    _trade(conn, status="closed", pnl=1.0, source="mock_kalshi_demo", oid=None)
    _trade(conn, status="executed", contracts=5, price=0.50, oid="OID-E")
    # signals: real resolved (BET + REJECT), one game-linked synthetic, one ticker synthetic, one pending.
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
                 "VALUES('GS','NBA','2026-12-30','A','B','final','SEED_SYNTHETIC',1)")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
                 "VALUES('GR','NBA','2026-12-30','A','B','final','stats.nba.com',1)")
    for tk in ("KXR-1", "KXR-2", "KXGS-1", "KXS-SEED-9", "KXP-1"):
        _market(conn, tk, game_id="GS" if tk == "KXGS-1" else "GR")
    _signal(conn, 1, "KXR-1", decision="BET", side="yes", price=0.40, game_id="GR")
    _signal(conn, 2, "KXR-2", decision="REJECT", side="yes", price=0.60, game_id="GR")
    _signal(conn, 3, "KXGS-1", decision="BET", game_id="GS")             # game-linked synthetic
    _signal(conn, 4, "KXS-SEED-9", decision="BET", game_id="GR")         # ticker synthetic
    _signal(conn, 5, "KXP-1", decision="BET", game_id="GR")              # unresolved -> pending
    _resolve(conn, "KXR-1", "yes")
    _resolve(conn, "KXR-2", "no")
    _resolve(conn, "KXGS-1", "yes")
    conn.commit()
    conn.close()
    return path


def test_unfilled_orders_are_never_valued_as_pnl(db):
    rep = ar.build_report(db)
    sec = rep["trade_sections"]
    un = sec["C_unexecuted_never_valued"]["submitted_unfilled"]
    assert un["n"] == 1 and un["pnl_usd"] == 0
    assert un["limit_notional_usd"] == pytest.approx(3.0)        # 10 x 0.30 exposure, not P&L
    assert un["cost_usd"] == 0                                  # no confirmed contracts
    # no unexecuted row leaks into the actual realized total
    assert sec["A_exchange_confirmed"]["realized"]["pnl_usd"] == pytest.approx(2.0)


def test_closed_rows_without_fill_evidence_are_flagged_not_counted(db):
    rep = ar.build_report(db)
    x = rep["trade_sections"]["X_integrity_flags"]
    assert x["closed_without_fill_evidence"]["n"] == 1
    assert x["closed_without_fill_evidence"]["pnl_usd"] == pytest.approx(5.95)
    assert rep["trade_sections"]["A_exchange_confirmed"]["realized"]["n"] == 1   # only the fill-confirmed one


def test_paper_trades_are_isolated_and_labelled(db):
    b = ar.build_report(db)["trade_sections"]["B_paper_simulated_SYNTHETIC"]
    assert b["closed"]["n"] == 1 and b["closed"]["pnl_usd"] == pytest.approx(1.0)


def test_status_only_executed_is_split_from_fill_confirmed(db):
    ob = ar.build_report(db)["trade_sections"]["A_exchange_confirmed"]["open_by_evidence"]
    assert ob["fill_quantity_confirmed"]["n"] == 0
    assert ob["status_only_executed_no_fill_fields"]["n"] == 1
    assert ob["status_only_executed_no_fill_fields"]["confirmed_contracts"] == 5


def test_seed_rule_is_canonical_ticker_or_game_source(db):
    conn = dbmod.connect_readonly(db)
    try:
        counts = ar.seed_rule_counts(conn)
    finally:
        conn.close()
    assert counts["signals_total"] == 5
    assert counts["seed_by_ticker_only"] == 1          # KXS-SEED-9
    assert counts["seed_by_ticker_or_game_source"] == 2  # + KXGS-1 via SEED_SYNTHETIC game


def test_counterfactual_excludes_synthetic_and_unresolved(db):
    sig = ar.build_report(db)["signal_sections"]
    bet = sig["D_counterfactual_BET_accepted"]["all_rows"]
    rej = sig["D_counterfactual_REJECT_refused"]["all_rows"]
    assert bet["n"] == 1 and rej["n"] == 1          # KXR-1 BET, KXR-2 REJECT; synthetic + pending excluded
    # KXR-1: buy yes at 0.40, resolves yes -> 1-0.40 minus published taker fee on one contract
    fee = ar._taker_fee(0.40, 1)
    assert bet["net_pnl_usd"] == pytest.approx(round(0.60 - fee, 4))
    # KXR-2: buy yes at 0.60, resolves no -> -0.60 minus fee
    assert rej["net_pnl_usd"] == pytest.approx(round(-0.60 - ar._taker_fee(0.60, 1), 4))


def test_wilson_and_bootstrap_are_sane_and_deterministic():
    lo, hi = ar.wilson_interval(5, 12)
    assert 0 <= lo < 5 / 12 < hi <= 1
    vals = [0.1, -0.2, 0.3, -0.1, 0.05]
    assert ar.bootstrap_mean_ci(vals) == ar.bootstrap_mean_ci(vals)
    assert ar.bootstrap_mean_ci([0.1]) == (None, None)


def test_report_is_byte_deterministic(db):
    a = ar.render_markdown(ar.build_report(db))
    b = ar.render_markdown(ar.build_report(db))
    assert a == b
    assert ar._canonical_json(ar.build_report(db)) == ar._canonical_json(ar.build_report(db))


def test_report_opens_db_read_only(db, tmp_path):
    before = db.read_bytes()
    ar.build_report(db)
    assert db.read_bytes() == before


def test_cli_writes_then_check_passes_and_detects_staleness(db, tmp_path):
    md, js = tmp_path / "r.md", tmp_path / "r.json"
    assert ar.main(["--db", str(db), "--md", str(md), "--json", str(js)]) == 0
    assert ar.main(["--db", str(db), "--md", str(md), "--json", str(js), "--check"]) == 0
    md.write_text(md.read_text() + "tamper\n", encoding="utf-8")
    assert ar.main(["--db", str(db), "--md", str(md), "--json", str(js), "--check"]) == 1
    assert json.loads(js.read_text())["schema"] == "accounting-report-v1"
