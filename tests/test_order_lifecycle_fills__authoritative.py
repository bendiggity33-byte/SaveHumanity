"""Priority 1 regression tests: confirmed-fill accounting.

Pins the corrected order lifecycle:
  signal -> submitted -> accepted/resting (UNFILLED, zero P&L) ->
  partially/fully filled (settles/sells filled qty only) ->
  settled (exactly once, never duplicated).
Fees are deducted only when exchange-reported in fill records.
"""
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.exits import apply_exit, evaluate_exit, refresh_open_order_statuses
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.order_lifecycle import (
    classify_trade,
    effective_fill,
    order_fill_snapshot,
    record_fill,
    record_fill_snapshot,
)
from savehumanity.resolution_settlement import settle_from_resolutions
from savehumanity.settlement import settle_ready_trades


def _game_market(conn, gid="G1", hs=110, as_=100):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,"
        "q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,source,verified) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (gid, "NBA", "2026-12-20", "Away", "Home", "final", as_, hs,
         25, 25, 25, 25, 28, 27, 28, 27, "official_test", 1))
    conn.execute(
        "INSERT INTO markets(ticker,game_id,market_kind,side_team,source) VALUES(?,?,?,?,?)",
        (f"MK-{gid}", gid, "moneyline", "Home", "test"))
    conn.commit()


def _trade(conn, gid="G1", *, status="resting", contracts=10, price=0.50,
           oid="KOID-1", source="kalshi_demo", side="yes"):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,status,"
        "source,kalshi_order_id,placed_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (f"c-{gid}-{status}-{oid}", f"MK-{gid}", side, contracts, price, 1, status,
         source, oid, time.time() - 100))
    conn.commit()
    return cur.lastrowid


# ---------------------------------------------------------------- classification
@pytest.mark.parametrize("status,expected_filled,expected_label", [
    ("pending", 0, "unfilled"), ("accepted", 0, "unfilled"), ("open", 0, "unfilled"),
    ("resting", 0, "unfilled"), ("matched", 0, "unfilled"), ("placed_local", 0, "unfilled"),
    ("executed", 10, "fully_filled"), ("filled", 10, "fully_filled"),
    ("canceled", 0, "cancelled_unfilled"), ("rejected", 0, "rejected"),
])
def test_status_classification_without_fill_records(status, expected_filled, expected_label):
    trade = {"status": status, "contracts": 10}
    c = classify_trade(trade)
    assert c["filled_contracts"] == expected_filled
    assert c["lifecycle"] == expected_label


def test_partial_fill_snapshot_classifies_and_clamps():
    trade = {"status": "resting", "contracts": 10}
    rows = [{"fill_id": "f1", "contracts": 4.0, "price_usd": 0.5, "fee_usd": 0.10},
            {"fill_id": "f2", "contracts": 3.0, "price_usd": 0.5, "fee_usd": None}]
    eff = effective_fill(trade, rows)
    assert eff["filled_contracts"] == 7 and eff["fill_basis"] == "individual_fills"
    assert eff["fees_known_usd"] == pytest.approx(0.10)
    assert classify_trade(trade, rows)["lifecycle"] == "partially_filled"
    # over-reported fills clamp to ordered quantity
    eff2 = effective_fill(trade, [{"fill_id": "x", "contracts": 99.0, "price_usd": 0.5, "fee_usd": None}])
    assert eff2["filled_contracts"] == 10


def test_order_fill_snapshot_parsing():
    assert order_fill_snapshot({"status": "executed", "fill_count_fp": "12.00"})["filled_contracts"] == 12
    assert order_fill_snapshot({"status": "resting"}) is None  # no field -> legacy inference, no zero invention
    s = order_fill_snapshot({"count_fp": "10.00", "remaining_count_fp": "7.00",
                             "taker_fees_dollars": "0.1000", "maker_fees_dollars": "0.0250"})
    assert s["filled_contracts"] == 3 and s["fee_usd"] == pytest.approx(0.125)


# ---------------------------------------------------------------- settlement
def test_unfilled_resting_never_settles_but_executed_does(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _game_market(conn)
    t_rest = _trade(conn, status="resting", oid="oid-rest")
    t_exec = _trade(conn, status="executed", oid="oid-exec")
    out = settle_ready_trades(conn)
    assert [o["trade_id"] for o in out] == [t_exec]
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (t_rest,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None
    assert conn.execute(
        "SELECT COUNT(*) FROM limitations_log WHERE area='settlement_fill'").fetchone()[0] == 1
    conn.close()


def test_partial_fill_settles_filled_qty_minus_known_fees_only(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _game_market(conn)  # home won
    tid = _trade(conn, status="resting", contracts=10, price=0.50)
    record_fill(conn, tid, fill_id="fill-1", contracts=4, price_usd=0.50,
                fee_usd=0.07, is_taker=True, kalshi_order_id="KOID-1")
    out = settle_ready_trades(conn)
    assert len(out) == 1
    # gross on 4 filled: (1-0.5)*4 = 2.00; minus exchange-reported fee 0.07
    assert out[0]["pnl_usd"] == pytest.approx(1.93)
    assert out[0]["filled_contracts"] == 4 and out[0]["ordered_contracts"] == 10
    row = conn.execute("SELECT pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["pnl_usd"] == pytest.approx(1.93)
    conn.close()


def test_duplicate_settlement_impossible(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _game_market(conn)
    tid = _trade(conn, status="executed")
    assert len(settle_ready_trades(conn)) == 1
    assert settle_ready_trades(conn) == []
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1
    # even a manual status reset must not double-book P&L
    conn.execute("UPDATE trades SET status='executed', pnl_usd=NULL WHERE id=?", (tid,))
    conn.commit()
    assert settle_ready_trades(conn) == []
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1
    conn.close()


def test_resolution_planner_skips_unfilled_and_settles_partial(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    t1 = _trade(conn, "G1", status="resting", oid="oid-1")
    conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) "
                 "VALUES('MK-G1','yes','kalshi_demo',1)")
    conn.commit()
    plan = settle_from_resolutions(conn, dry_run=True, now_ts=time.time())
    assert plan["planned"][0]["action"] == "SKIP_UNFILLED"
    record_fill_snapshot(conn, t1, filled_contracts=6, price_usd=0.50, fee_usd=0.05,
                         kalshi_order_id="oid-1")
    applied = settle_from_resolutions(conn, dry_run=False, now_ts=time.time())
    assert len(applied["settled"]) == 1
    assert applied["settled"][0]["filled_contracts"] == 6
    assert applied["settled"][0]["pnl_usd"] == pytest.approx(3.0 - 0.05)
    assert settle_from_resolutions(conn, dry_run=False, now_ts=time.time())["settled"] == []
    conn.close()


# ---------------------------------------------------------------- exits
def test_live_exit_sells_only_filled_quantity(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    tid = _trade(conn, status="resting", contracts=20, price=0.40, oid="oid-x")
    record_fill_snapshot(conn, tid, filled_contracts=5, price_usd=0.40, kalshi_order_id="oid-x")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.40, current_price=0.72, model_prob_now=0.8, cfg=Config())
    client = KalshiClient(transport=MockKalshiTransport())
    applied = apply_exit(conn, trade, dec, current_held_price=0.72, client=client, mode="live")
    assert applied["action"] == "EXIT" and applied["filled_contracts"] == 5
    assert applied["realized_pnl_usd"] == pytest.approx(round((0.72 - 0.40) * 5, 2))
    sells = [b for (_m, _u, _h, b) in client.transport.calls if b]
    assert sells and b'"count": "5.00"' in sells[0]
    conn.close()


def test_live_exit_without_client_books_no_pnl(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    tid = _trade(conn, status="executed", contracts=10, price=0.40)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.40, current_price=0.72, model_prob_now=0.8, cfg=Config())
    applied = apply_exit(conn, trade, dec, current_held_price=0.72, client=None, mode="live")
    assert applied["action"] == "EXIT_DEFERRED_NO_CLIENT"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "executed" and row["pnl_usd"] is None
    conn.close()


def test_refresh_records_partial_snapshot_and_keeps_position_open(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    tid = _trade(conn, status="resting", contracts=10, price=0.40, oid="oid-p")

    class PartialClient:
        def get_orders(self, status="resting"):
            if status == "executed":
                return {"orders": []}
            if status == "canceled":
                return {"orders": [{"order_id": "oid-p", "status": "canceled",
                                    "fill_count_fp": "3.00"}]}
            return {"orders": []}

    changed = refresh_open_order_statuses(conn, client=PartialClient(), mode="live")
    assert changed and changed[0]["to"] == "partially_filled"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None  # filled part stays a live position
    # snapshot recorded in order_fills (effective_fill via DB rows):
    from savehumanity.order_lifecycle import fills_map
    eff2 = effective_fill(dict(conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()),
                          fills_map(conn, [tid]).get(tid))
    assert eff2["filled_contracts"] == 3 and eff2["fill_basis"] == "order_snapshot"
    conn.close()
