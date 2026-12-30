"""Priority-1/2 regression suite (session arena/3cc2740c, 2026-12-30).

Audit findings encoded here:
  * accepted/resting orders were settled and exited at FULL quantity —
    realized PnL booked from orders the exchange never filled;
  * seed-mode exits closed kalshi_demo trades at snapshot prices with no
    exchange sell (trade 2: +$0.66, exit kalshi_order_id NULL);
  * two ROI implementations reported hypothetical signal value with no
    actual-vs-counterfactual separation, and neither looked at fills.

These tests pin the corrected contract: only CONFIRMED FILLED quantity
settles/exits/realizes; partial fills settle partially; duplicate
settlements are structurally prevented; the authoritative ROI report
keeps actuals and counterfactuals in separate labelled sections.
No network, no credentials.
"""
import json
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.db import checkpoint_db
from savehumanity.exits import apply_exit, evaluate_exit, refresh_open_order_statuses
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.order_lifecycle import (classify_order, confirmed_fill_contracts,
                                          order_fill_contracts, settlement_pnl,
                                          taker_fee_estimate)
from savehumanity.resolution_settlement import settle_from_resolutions
from savehumanity.settlement import settle_ready_trades
from savehumanity.trade_accounting import exit_economics, settlement_economics
from savehumanity.simulation import derived_seed, simulate_game


# ---------------------------------------------------------------- lifecycle
def test_resting_accepted_is_unfilled_and_unsettleable():
    cls = classify_order({"status": "resting", "contracts": 10})
    assert cls["filled_contracts"] == 0 and not cls["is_settleable"]
    assert cls["lifecycle"] == "SUBMITTED_UNFILLED"
    cls = classify_order({"status": "accepted", "contracts": 10})
    assert cls["filled_contracts"] == 0 and cls["lifecycle"] == "SUBMITTED_UNFILLED"


def test_executed_status_infers_full_fill_for_legacy_rows():
    cls = classify_order({"status": "executed", "contracts": 10})
    assert cls["filled_contracts"] == 10
    assert cls["fill_basis"] == "status_inference_filled"
    assert cls["lifecycle"] == "FILLED_OPEN"


def test_explicit_fill_count_beats_status_inference_partial():
    order = {"order": {"status": "executed", "fill_count": "4.00",
                       "remaining_count": "6.00", "count": "10.00"}}
    assert order_fill_contracts(order) == 4.0
    cls = classify_order({"status": "executed", "contracts": 10,
                          "filled_contracts": 4.0})
    assert cls["filled_contracts"] == 4.0
    assert cls["lifecycle"] == "PARTIALLY_FILLED_OPEN"
    assert settlement_pnl(0.60, cls["filled_contracts"], True) == pytest.approx(1.6)


def test_cancelled_partial_fill_remains_settleable():
    cls = classify_order({"status": "canceled", "contracts": 10,
                          "filled_contracts": 3.0})
    assert cls["lifecycle"] == "CANCELLED_PARTIALLY_FILLED"
    assert cls["is_settleable"] and cls["filled_contracts"] == 3.0
    cls = classify_order({"status": "cancelled", "contracts": 10})
    assert cls["filled_contracts"] == 0 and not cls["is_settleable"]


def test_rejected_never_counts_as_fill():
    qty, _basis = confirmed_fill_contracts({"status": "rejected", "contracts": 5})
    assert qty == 0
    qty, _basis = confirmed_fill_contracts({"status": "accepted", "contracts": 5})
    assert qty == 0


def test_fee_estimate_zero_for_unfilled_and_positive_for_fills():
    assert taker_fee_estimate(0.50, 0) == 0.0
    assert taker_fee_estimate(0.50, 100) > 0
    assert taker_fee_estimate(0.50, 100) == pytest.approx(
        taker_fee_estimate(0.50, 100.0))


# ------------------------------------------------------------------- fixtures
def _world(conn, *, status="resting", filled=None, contracts=10, price=0.60,
           source="kalshi_demo", decision="BET", final=True):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,source,verified) VALUES('G1','NBA','2026-12-26',"
        "'AWY','HOM',?,?,?, 'official.nba.com',?)",
        ("final" if final else "scheduled", 100 if final else None,
         110 if final else None, 1 if final else 0))
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,close_time,game_id,market_kind,side_team,source,"
        "retrieved_at) VALUES('T1','t','NBA','NBA',0.58,0.62,0.60,0.60,1000,"
        "'2026-12-27T00:00:00Z','G1','moneyline','HOM','kalshi_demo',?)",
        (time.time(),))
    conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
        "market_prob,price_usd,decision,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (time.time() - 100, "G1", "T1", "SH-TEST", "yes", 0.7, 0.6, price,
         decision, time.time() - 100))
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,strategy_id,category,league,status,placed_at,source,"
        "kalshi_order_id,filled_contracts) VALUES(1,'coid-1','T1','yes',?,?,?,?,"
        "?,?,?,?, 'KOID-1',?)",
        (contracts, price, "SH-TEST", "NBA", "NBA", status, time.time() - 50,
         source, filled))
    conn.commit()
    return cur.lastrowid


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "p1.db")
    yield c
    c.close()


# ----------------------------------------------------------------- settlement
def test_resting_trade_never_settles_and_is_audit_logged(conn):
    tid = _world(conn, status="resting")
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 0
    assert conn.execute(
        "SELECT COUNT(*) FROM ledger WHERE kind='settlement_blocked_unfilled'"
    ).fetchone()[0] == 1


def test_partial_fill_settles_partial_only_and_never_duplicates(conn):
    tid = _world(conn, status="accepted", filled=4)
    out = settle_ready_trades(conn)
    assert len(out) == 1 and out[0]["filled_contracts"] == 4
    # Canonical fee-net storage (arena/0b42067a integration): pnl_usd is
    # NET of the taker fee; the gross amount is preserved in gross_pnl_usd.
    _econ = settlement_economics(price=0.60, contracts=4, won=True)
    assert out[0]["pnl_usd"] == pytest.approx(round(_econ["net_pnl_usd"], 2))
    assert out[0]["gross_pnl_usd"] == pytest.approx(4 * 0.40)
    assert out[0]["fees_usd"] == pytest.approx(_econ["fees_usd"])
    assert settle_ready_trades(conn) == []  # idempotent
    assert conn.execute(
        "SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1


def test_duplicate_settlement_index_exists_on_fresh_db(conn):
    idx = {r[1] for r in conn.execute("PRAGMA index_list(settlements)")}
    assert "idx_settlements_trade_unique" in idx


def test_resolution_settlement_skips_unfilled_and_settles_partial(conn):
    _world(conn, status="resting")
    conn.execute(
        "INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time) "
        "VALUES('T1','yes','2027-01-01T01:00:00Z','2027-01-01T00:00:00Z')")
    conn.commit()
    out = settle_from_resolutions(conn, dry_run=True)
    assert out["planned"] and out["planned"][0]["action"] == "SKIP_UNFILLED"
    conn.execute("UPDATE trades SET filled_contracts=3")
    conn.commit()
    out = settle_from_resolutions(conn, dry_run=False)
    settled = out["settled"]
    assert len(settled) == 1 and settled[0]["filled_contracts"] == 3
    _econ = settlement_economics(price=0.60, contracts=3, won=True)
    assert settled[0]["pnl_usd"] == pytest.approx(round(_econ["net_pnl_usd"], 2))
    assert settled[0]["gross_pnl_usd"] == pytest.approx(3 * 0.40)
    assert settle_from_resolutions(conn, dry_run=False)["settled"] == []  # no dupes


# ----------------------------------------------------------------------- exits
CFG = Config()


def _exit_decision(entry=0.60, now=0.49):
    return evaluate_exit(entry_price=entry, current_price=now,
                         model_prob_now=0.55, cfg=CFG)


def test_exit_defers_unfilled_entry_in_every_mode(conn):
    tid = _world(conn, status="resting", final=False)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    for mode in ("seed", "live", "collect"):
        res = apply_exit(conn, trade, _exit_decision(), current_held_price=0.49,
                         client=None, mode=mode)
        assert res["action"] == "EXIT_DEFERRED_UNFILLED", mode
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None


def test_seed_mode_cannot_close_kalshi_demo_position(conn):
    """The trade-2 defect: seed mode booked +$0.66 with no exchange sell."""
    tid = _world(conn, status="executed", filled=10, final=False)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    res = apply_exit(conn, trade, _exit_decision(), current_held_price=0.49, mode="seed")
    assert res["action"] == "EXIT_DEFERRED_NO_CLIENT"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "executed" and row["pnl_usd"] is None


def test_live_sell_must_confirm_fill_before_pnl(conn):
    tid = _world(conn, status="executed", filled=10, final=False)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    resting_client = KalshiClient(transport=MockKalshiTransport())  # sells rest unfilled
    res = apply_exit(conn, trade, _exit_decision(), current_held_price=0.49,
                     client=resting_client, mode="live")
    assert res["action"] == "EXIT_SUBMITTED_UNFILLED"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "executed" and row["pnl_usd"] is None
    filled_client = KalshiClient(transport=MockKalshiTransport(immediate_fill=True))
    res = apply_exit(conn, trade, _exit_decision(), current_held_price=0.49,
                     client=filled_client, mode="live")
    assert res["action"] == "EXIT" and res["kalshi_order_id"]
    _econ = exit_economics(entry_price=0.60, exit_price=0.49, contracts=10)
    assert res["realized_pnl_usd"] == pytest.approx(round(_econ["net_pnl_usd"], 2))
    _row = conn.execute("SELECT pnl_usd,gross_pnl_usd,fees_usd FROM trades WHERE id=?",
                        (tid,)).fetchone()
    assert _row["pnl_usd"] == pytest.approx(round(_econ["net_pnl_usd"], 2))
    assert _row["gross_pnl_usd"] == pytest.approx((0.49 - 0.60) * 10)
    assert _row["fees_usd"] == pytest.approx(_econ["fees_usd"])


class _StubOrdersClient:
    def __init__(self, orders):
        self._orders = orders

    def get_orders(self, status=None):
        return {"orders": self._orders}


def test_status_refresh_records_partial_fill_and_keeps_position(conn):
    tid = _world(conn, status="resting", final=False)
    client = _StubOrdersClient([
        {"order_id": "KOID-1", "status": "executed",
         "fill_count": "4.00", "remaining_count": "6.00", "count": "10.00"}])
    changed = refresh_open_order_statuses(conn, client=client, mode="live")
    assert changed and changed[0]["filled_contracts"] == 4.0
    row = conn.execute("SELECT status,filled_contracts FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["filled_contracts"] == 4.0 and row["status"] == "resting"


def test_status_refresh_cancelled_partial_is_not_written_off(conn):
    tid = _world(conn, status="resting", final=False)
    client = _StubOrdersClient([
        {"order_id": "KOID-1", "status": "canceled",
         "fill_count": "3.00", "remaining_count": "7.00", "count": "10.00"}])
    refresh_open_order_statuses(conn, client=client, mode="live")
    row = conn.execute("SELECT status,outcome,pnl_usd,filled_contracts FROM trades "
                       "WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "canceled" and row["filled_contracts"] == 3.0
    assert row["outcome"] is None and row["pnl_usd"] is None  # settleable, not voided


# ------------------------------------------------------------- reproducibility
def test_derived_seed_is_deterministic_and_per_game():
    assert derived_seed(42, "NBA", "G1") == derived_seed(42, "NBA", "G1")
    assert derived_seed(42, "NBA", "G1") != derived_seed(42, "NBA", "G2")
    assert derived_seed(42, "NBA", "G1") != derived_seed(43, "NBA", "G1")
    assert 0 <= derived_seed(42, "NBA", "G1") < 2 ** 31


def test_zero_simulations_is_an_error_not_a_fake_probability():
    from savehumanity.simulator import simulate_player_prop, PlayerSeasonLine
    from savehumanity.models import price_parlay_copula
    with pytest.raises(ValueError):
        simulate_game(league="NBA", home_players=[], away_players=[],
                      home_base_ppg=110.0, away_base_ppg=108.0, exp_margin_a=2.0,
                      injuries={}, home_rest={}, away_rest={}, n_sims=0, seed=1)
    with pytest.raises(ValueError):
        price_parlay_copula([0.5], [[1.0]], n_sims=0)
    line = PlayerSeasonLine(name="P", team="T", pts_per_game=20.0, reb_per_game=5.0)
    with pytest.raises(ValueError):
        simulate_player_prop(line, "pts", 20.5, n_sims=0)


def test_checkpoint_db_verifies_counts_and_ledger(tmp_path):
    src = tmp_path / "src.db"
    c = dbmod.connect(src)
    _world(c, status="executed", filled=10)
    c.close()
    dst = tmp_path / "ckpt.db"
    info = checkpoint_db(src, dst)
    assert info["row_counts"]["trades"] == 1
    assert info["ledger_verify"]["ok"]


# ------------------------------------------------------------------ actual ROI
def _roi_world(tmp_path):
    path = tmp_path / "roi.db"
    c = dbmod.connect(path)
    now = time.time()
    # BET signal, resolved YES (held yes wins) + a filled settled trade.
    c.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,"
              "market_prob,price_usd,decision,created_at) VALUES(1,?,'G','TBET-1','S1',"
              "'yes',0.7,0.6,0.60,'BET',?)", (now - 5000, now - 5000))
    c.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,"
              "market_prob,price_usd,decision,created_at) VALUES(2,?,'G','TREF-1','S1',"
              "'yes',0.7,0.6,0.60,'REJECT',?)", (now - 5000, now - 5000))
    c.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time) "
              "VALUES('TBET-1','yes','2999-01-01T00:00:00Z','2999-01-01T00:00:00Z')")
    c.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time) "
              "VALUES('TREF-1','no','2999-01-01T00:00:00Z','2999-01-01T00:00:00Z')")
    c.execute("INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,"
              "price_usd,strategy_id,category,league,status,placed_at,source,"
              "kalshi_order_id,filled_contracts,outcome,pnl_usd,settled_at) VALUES"
              "(1,1,'c1','TBET-1','yes',10,0.60,'S1','NBA','NBA','settled',?,'kalshi_demo',"
              "'O1',10,'win',4.0,?)", (now - 4000, now - 1000))
    c.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) "
              "VALUES(1,?,'test','win',4.0)", (now - 1000,))
    # Unfilled resting trade: must contribute NOTHING to actuals.
    c.execute("INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,"
              "price_usd,strategy_id,category,league,status,placed_at,source,"
              "kalshi_order_id,filled_contracts) VALUES"
              "(2,1,'c2','TBET-1','yes',10,0.60,'S1','NBA','NBA','resting',?,'kalshi_demo','O2',0)",
              (now - 4000,))
    c.commit()
    c.close()
    return path


def test_actual_roi_separates_actual_from_counterfactuals(tmp_path):
    from savehumanity.actual_roi import build_report, render_markdown
    path = _roi_world(tmp_path)
    rep = build_report(path, generated_at="2026-12-30T00:00:00+00:00")
    actual = rep["actual_exchange_confirmed"]["all_fill_confirmed"]
    assert actual["n"] == 1 and actual["gross_pnl_usd"] == pytest.approx(4.0)
    # resting trade 2 contributes zero actuals (fill-confirmed only)
    assert rep["reconciliation"]["lifecycle_counts_real_trades"].get("SUBMITTED_UNFILLED") == 1
    cf_bet = rep["counterfactual_accepted_signals"]["aggregate"]
    cf_rej = rep["counterfactual_rejected_signals"]["aggregate"]
    assert cf_bet["n"] == 1 and cf_bet["gross_pnl_usd"] == pytest.approx(0.40)
    assert cf_rej["n"] == 1 and cf_rej["gross_pnl_usd"] == pytest.approx(-0.60)
    md = render_markdown(rep)
    for banner in ("ACTUAL — exchange-confirmed", "COUNTERFACTUAL — accepted",
                   "COUNTERFACTUAL — rejected", "EXECUTION-ADJUSTED", "RECONCILIATION"):
        assert banner in md
    # determinism: identical DB + fixed as-of -> identical JSON bytes
    b1 = json.dumps(build_report(path, generated_at="X"), sort_keys=True)
    b2 = json.dumps(build_report(path, generated_at="X"), sort_keys=True)
    assert b1 == b2


def test_actual_roi_flags_reject_linked_and_missing_settlement_row(tmp_path):
    from savehumanity.actual_roi import build_report
    path = _roi_world(tmp_path)
    c = dbmod.connect(path)
    c.execute("UPDATE settlements SET trade_id=999 WHERE trade_id=1")  # orphan row
    c.commit()
    c.close()
    rep = build_report(path, generated_at="X")
    trades = rep["actual_exchange_confirmed"]["trades"]
    assert trades and "NO_SETTLEMENT_ROW" in trades[0]["flags"]


def test_mock_transport_default_is_honest_resting_not_filled():
    client = KalshiClient(transport=MockKalshiTransport())
    resp = client.place_order(ticker="T", action="buy", side="yes", count=5,
                              yes_price_dollars=0.50, client_order_id="c-mock-1")
    order = resp["order"]
    assert order["status"] == "resting"
    assert order_fill_contracts(resp) == 0.0
    live = KalshiClient(transport=MockKalshiTransport(immediate_fill=True))
    resp = live.place_order(ticker="T", action="buy", side="yes", count=5,
                            yes_price_dollars=0.50, client_order_id="c-mock-2")
    assert order_fill_contracts(resp) == 5.0
