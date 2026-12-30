"""Regression tests for the order lifecycle / trade accounting corrections (session be3d297b).

Each test pins one defect found in the audit:
* accepted/resting orders were settled or sold as if they were fills;
* settlement used the requested size and the limit price, with no fees;
* a live SELL booked realized P&L before the exit fill existed;
* the same trade could be settled twice;
* fills on the exchange were never written back to the ledger.
"""
from __future__ import annotations

import json
from decimal import Decimal

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.exits import apply_exit, refresh_open_order_statuses
from savehumanity.fill_reconciliation import input_fingerprint, reconcile_fills
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
from savehumanity.ledger import verify_chain
from savehumanity.order_lifecycle import (CANCELLED_PARTIAL, CANCELLED_UNFILLED,
                                          FILLED, PARTIALLY_FILLED, REJECTED,
                                          RESTING, UNVERIFIED, aggregate_fills,
                                          classify_order, confirmed_fill,
                                          parse_order, settlement_economics)
from savehumanity.settlement import book_settlement, settle_ready_trades


# ----------------------------------------------------------------- helpers
class FakeClient:
    """Records every order call. GET listings are configurable per status."""

    def __init__(self, *, place_status="resting", executed=None, canceled=None):
        self.place_status = place_status
        self.placed: list[dict] = []
        self.executed = executed or {}
        self.canceled = canceled or {}

    def place_order(self, **kw):
        self.placed.append(kw)
        oid = f"EX-{len(self.placed)}"
        return {"order": {"order_id": oid, "client_order_id": kw["client_order_id"],
                          "status": self.place_status, "ticker": kw["ticker"],
                          "initial_count_fp": f"{kw['count']}.00", "fill_count_fp": "0.00",
                          "remaining_count_fp": f"{kw['count']}.00"}}

    def get_orders(self, *, status="resting"):
        if status == "executed":
            return {"orders": list(self.executed.values())}
        if status == "canceled":
            return {"orders": list(self.canceled.values())}
        return {"orders": []}


def _conn(tmp_path, name="t.db"):
    return dbmod.connect(tmp_path / name)


def _game(conn, gid="G1", *, hs=110, as_=100, status="final", verified=1):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,"
                 "source,verified) VALUES(?,?,?,?,?,?,?,?,?,?)",
                 (gid, "NBA", "2026-12-26", "Away", "Home", status, as_, hs, "official_test", verified))
    conn.execute("INSERT INTO markets(ticker,game_id,market_kind,side_team,source) VALUES(?,?,?,?,?)",
                 (f"MK-{gid}", gid, "moneyline", "Home", "test"))
    conn.commit()


def _trade(conn, *, ticker="MK-G1", status="executed", contracts=10, price=0.50, side="yes",
           source="kalshi_demo", oid="KOID-1", **extra):
    cols = {"client_order_id": f"coid-{ticker}-{status}-{side}", "ticker": ticker, "side": side,
            "contracts": contracts, "price_usd": price, "units": 1.0, "status": status,
            "source": source, "kalshi_order_id": oid, "strategy_id": "SH-TEST"}
    cols.update(extra)
    names = ",".join(cols)
    marks = ",".join("?" * len(cols))
    cur = conn.execute(f"INSERT INTO trades({names}) VALUES({marks})", tuple(cols.values()))
    conn.commit()
    return cur.lastrowid


def _row(conn, tid):
    return conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()


EXIT_DECISION = {"action": "EXIT", "rule": "TAKE_PROFIT", "reason": "test take profit"}


# ------------------------------------------------------- order state machine
@pytest.mark.parametrize("order,expected", [
    ({"status": "executed", "fill_count_fp": "10.00", "remaining_count_fp": "0.00", "initial_count_fp": "10.00"}, FILLED),
    ({"status": "resting", "fill_count_fp": "0.00", "remaining_count_fp": "10.00", "initial_count_fp": "10.00"}, RESTING),
    ({"status": "resting", "fill_count_fp": "3.00", "remaining_count_fp": "7.00", "initial_count_fp": "10.00"}, PARTIALLY_FILLED),
    ({"status": "canceled", "fill_count_fp": "0.00", "remaining_count_fp": "10.00", "initial_count_fp": "10.00"}, CANCELLED_UNFILLED),
    ({"status": "canceled", "fill_count_fp": "4.00", "remaining_count_fp": "6.00", "initial_count_fp": "10.00"}, CANCELLED_PARTIAL),
    ({"status": "rejected"}, REJECTED),
    ({"status": "canceled"}, UNVERIFIED),           # cancelled without a fill count: never guessed
    ({"status": "mystery", "fill_count_fp": "1.00"}, UNVERIFIED),
])
def test_classify_order_states(order, expected):
    assert classify_order(order) == expected


def test_parse_order_legacy_cents_cost_gives_avg_fill_price():
    po = parse_order({"status": "executed", "fill_count": 10, "taker_fill_cost": 250,
                      "taker_fees": 10, "initial_count": 10})
    assert po["avg_fill_price"] == Decimal("0.2500")
    assert po["fees_usd"] == Decimal("0.10")
    assert classify_order(po) == FILLED


def test_aggregate_fills_is_count_weighted_and_side_aware():
    fills = [
        {"order_id": "A", "count_fp": "10.00", "yes_price_dollars": "0.2500", "fee_cost": "0.1000", "is_taker": True},
        {"order_id": "A", "count_fp": "5.00", "yes_price_dollars": "0.2700", "fee_cost": "0.0500", "is_taker": True},
        {"order_id": "B", "count_fp": "4.00", "no_price_dollars": "0.6000", "fee_cost": "0.0000", "is_taker": False,
         "outcome_side": "no"},
        {"order_id": "C", "count_fp": "0.00", "yes_price_dollars": "0.5000"},   # zero-count fill ignored
    ]
    agg = aggregate_fills(fills)
    assert agg["A"]["count"] == Decimal("15.00")
    assert agg["A"]["avg_price"] == Decimal("0.2567")  # (2.50+1.35)/15
    assert agg["A"]["fees_usd"] == Decimal("0.15")
    assert agg["B"]["avg_price"] == Decimal("0.6000") and agg["B"]["maker_fills"] == 1
    assert "C" not in agg


# ------------------------------------------------- confirmed quantity rules
def test_resting_order_has_no_confirmed_quantity(tmp_path):
    conn = _conn(tmp_path)
    t = _row(conn, _trade(conn, status="resting"))
    assert confirmed_fill(t)["qty"] == 0


def test_executed_kalshi_order_confirms_full_quantity(tmp_path):
    conn = _conn(tmp_path)
    t = _row(conn, _trade(conn, status="executed", contracts=6))
    c = confirmed_fill(t)
    assert c["qty"] == 6 and c["basis"] == "exchange_status_executed"


def test_unknown_source_never_confirms(tmp_path):
    conn = _conn(tmp_path)
    t = _row(conn, _trade(conn, status="filled", source="test"))
    assert confirmed_fill(t)["qty"] == 0


def test_stored_exchange_fill_quantity_overrides_status(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="resting", contracts=125, price=0.02,
                 filled_contracts=125, fill_price_usd=0.01, fill_basis="exchange_fills",
                 entry_fee_usd=0.0867)
    c = confirmed_fill(_row(conn, tid))
    assert c == {"qty": 125, "basis": "exchange_fills", "price_usd": 0.01, "entry_fee_usd": 0.0867}


# ------------------------------------------------------- settlement economics
def test_settlement_economics_won_and_lost_net_of_taker_fee():
    won = settlement_economics(side="yes", qty=10, entry_price=0.60, won=True)
    assert won["gross_pnl_usd"] == pytest.approx(4.00)
    assert won["fees_usd"] == pytest.approx(0.168)
    assert won["pnl_usd"] == pytest.approx(3.832)
    lost = settlement_economics(side="yes", qty=10, entry_price=0.50, won=False)
    assert lost["pnl_usd"] == pytest.approx(-5.0 - 0.175)
    assert settlement_economics(side="yes", qty=0, entry_price=0.5, won=True)["pnl_usd"] == 0.0


def test_settlement_uses_exchange_fee_when_reported():
    e = settlement_economics(side="yes", qty=10, entry_price=0.50, won=True, entry_fee_usd=0.05)
    assert e["fees_usd"] == pytest.approx(0.05) and e["fee_basis"] == "exchange_fill_fee"


def test_settlement_prices_at_exchange_fill_not_limit(tmp_path):
    """The PHILAL defect: DB limit 0.02, Kalshi filled the buy at 0.01 (fee 0.0867)."""
    conn = _conn(tmp_path)
    _game(conn)
    tid = _trade(conn, status="executed", contracts=125, price=0.02, filled_contracts=125,
                 fill_price_usd=0.01, fill_basis="exchange_fills", entry_fee_usd=0.0867)
    out = settle_ready_trades(conn)
    assert len(out) == 1 and out[0]["fees_usd"] == pytest.approx(0.0867)
    expected = (1 - 0.01) * 125 - 0.0867
    assert _row(conn, tid)["pnl_usd"] == pytest.approx(expected, abs=1e-4)
    srow = conn.execute("SELECT filled_contracts,price_basis,gross_pnl_usd,fees_usd FROM settlements").fetchone()
    assert srow["filled_contracts"] == 125 and srow["price_basis"] == "exchange_fills"
    assert srow["gross_pnl_usd"] == pytest.approx((1 - 0.01) * 125, abs=1e-4)


def test_limit_price_is_flagged_when_fill_price_unknown(tmp_path):
    conn = _conn(tmp_path)
    _game(conn)
    _trade(conn, status="executed", contracts=10, price=0.50)
    settle_ready_trades(conn)
    assert conn.execute("SELECT price_basis FROM settlements").fetchone()[0] == "limit_unconfirmed"


def test_unconfirmed_resting_trade_never_settles(tmp_path):
    conn = _conn(tmp_path)
    _game(conn)
    tid = _trade(conn, status="resting", contracts=10, price=0.50)
    assert settle_ready_trades(conn) == []
    assert _row(conn, tid)["pnl_usd"] is None
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 0


def test_settlement_is_idempotent_even_when_called_directly(tmp_path):
    conn = _conn(tmp_path)
    _game(conn)
    tid = _trade(conn, status="executed", contracts=10, price=0.50)
    t = _row(conn, tid)
    first = book_settlement(conn, t, won=True, now_ts=1.0, verified_source="official_test", reason="x")
    second = book_settlement(conn, _row(conn, tid), won=True, now_ts=2.0, verified_source="official_test", reason="x")
    assert first is not None and second is None
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1
    assert settle_ready_trades(conn) == []


def test_unique_index_blocks_duplicate_settlement_rows(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=1, price=0.5)
    conn.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) VALUES(?,?,?,?,?)",
                 (tid, 1.0, "x", "win", 0.5))
    with pytest.raises(Exception):
        conn.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) VALUES(?,?,?,?,?)",
                     (tid, 2.0, "x", "win", 0.5))


def test_migration_is_idempotent(tmp_path):
    p = tmp_path / "m.db"
    dbmod.connect(p).close()
    conn = dbmod.connect(p)  # second open re-runs every ALTER-guard
    cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    for col, _ in dbmod.TRADE_LIFECYCLE_COLUMNS:
        assert col in cols


def test_exchange_resolution_path_skips_unconfirmed_and_books_fees(tmp_path):
    from savehumanity.resolution_settlement import settle_from_resolutions
    conn = _conn(tmp_path)
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,source,retrieved_at) "
                 "VALUES('KX-A','yes','2026-12-27T00:00:00Z','kalshi_demo',1)")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,source,retrieved_at) "
                 "VALUES('KX-B','yes','2026-12-27T00:00:00Z','kalshi_demo',1)")
    a = _trade(conn, ticker="KX-A", status="resting", contracts=10, price=0.5, oid="OA")
    b = _trade(conn, ticker="KX-B", status="executed", contracts=10, price=0.5, oid="OB")
    res = settle_from_resolutions(conn, dry_run=False, now_ts=1.0)
    actions = {p["trade_id"]: p["action"] for p in res["planned"]}
    assert actions[a] == "SKIP_UNCONFIRMED"
    assert actions[b] == "SETTLE"
    assert _row(conn, a)["pnl_usd"] is None
    assert _row(conn, b)["pnl_usd"] == pytest.approx(5.0 - 0.175)
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (b,)).fetchone()[0] == 1
    # second pass: nothing re-settles
    res2 = settle_from_resolutions(conn, dry_run=False, now_ts=2.0)
    assert res2["settled"] == []


# ------------------------------------------------------------- exit lifecycle
def test_live_sell_is_submitted_not_realized(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=10, price=0.40)
    client = FakeClient(place_status="resting")
    out = apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.72, client=client, mode="live")
    assert out["action"] == "EXIT_SUBMITTED"
    row = _row(conn, tid)
    assert row["status"] == "exit_submitted" and row["pnl_usd"] is None and row["settled_at"] is None
    assert row["exit_order_id"] == "EX-1" and row["exit_attempts"] == 1
    assert len(client.placed) == 1


def test_exit_in_flight_is_never_resold(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=10, price=0.40)
    client = FakeClient(place_status="resting")
    apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.72, client=client, mode="live")
    again = apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.72, client=client, mode="live")
    assert again is None and len(client.placed) == 1


def test_exit_fill_confirmed_then_booked_net_of_fees(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=10, price=0.40)
    client = FakeClient(place_status="resting")
    apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.72, client=client, mode="live")
    # exchange later reports the exit order executed at 0.72
    client.executed["EX-1"] = {"order_id": "EX-1", "status": "executed", "ticker": "MK-G1",
                               "fill_count_fp": "10.00", "remaining_count_fp": "0.00",
                               "initial_count_fp": "10.00", "taker_fill_cost_dollars": "7.20",
                               "taker_fees_dollars": "0.1412"}
    changed = refresh_open_order_statuses(conn, client=client, mode="live")
    assert changed and changed[0]["to"] == "closed"
    row = _row(conn, tid)
    assert row["status"] == "closed" and row["exit_status"] == "filled"
    expected = Decimal("3.20") - taker_fee_usd(Decimal("0.4"), 10) - Decimal("0.1412")
    assert row["pnl_usd"] == pytest.approx(float(expected), abs=1e-4)
    assert row["exit_fill_price_usd"] == pytest.approx(0.72)
    assert verify_chain(conn)["ok"] is True


def test_cancelled_unfilled_exit_returns_position_and_retries_with_new_id(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=10, price=0.40)
    client = FakeClient(place_status="resting")
    apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.72, client=client, mode="live")
    client.canceled["EX-1"] = {"order_id": "EX-1", "status": "canceled", "fill_count_fp": "0.00",
                               "remaining_count_fp": "10.00", "initial_count_fp": "10.00"}
    refresh_open_order_statuses(conn, client=client, mode="live")
    row = _row(conn, tid)
    assert row["status"] == "executed" and row["exit_status"] == "cancelled_unfilled"
    assert row["pnl_usd"] is None
    apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.70, client=client, mode="live")
    assert len(client.placed) == 2
    assert client.placed[0]["client_order_id"] != client.placed[1]["client_order_id"]


def test_accepted_order_is_not_sold_or_closed(tmp_path):
    """Never classify an accepted/submitted order as an executed position."""
    conn = _conn(tmp_path)
    tid = _trade(conn, status="accepted", contracts=10, price=0.40)
    client = FakeClient()
    out = apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.10, client=client, mode="live")
    assert out["action"] == "EXIT_DEFERRED_UNFILLED"
    assert client.placed == []
    assert _row(conn, tid)["status"] == "accepted"


def test_paper_exit_includes_fees(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="executed", contracts=20, price=0.60)
    out = apply_exit(conn, _row(conn, tid), EXIT_DECISION, current_held_price=0.49, mode="seed")
    assert out["action"] == "EXIT" and out["basis"] == "paper_no_exchange"
    assert out["realized_pnl_usd"] < -2.2  # gross -2.20 minus both fee legs


# ------------------------------------------------------ fill reconciliation
def _philal_fixture(conn):
    tid = _trade(conn, ticker="KXNBAGAME-26DEC25PHILAL-LAL", status="resting", contracts=125,
                 price=0.02, oid="OID-PHILAL")
    fills = [{"order_id": "OID-PHILAL", "count_fp": "125.00", "yes_price_dollars": "0.0100",
              "fee_cost": "0.0867", "is_taker": True, "outcome_side": "yes",
              "fill_id": "f1", "ticker": "KXNBAGAME-26DEC25PHILAL-LAL"}]
    orders = [{"order_id": "OID-PHILAL", "status": "executed", "fill_count_fp": "125.00",
               "remaining_count_fp": "0.00", "initial_count_fp": "125.00"}]
    return tid, fills, orders


def test_reconcile_dry_run_writes_nothing(tmp_path):
    conn = _conn(tmp_path)
    tid, fills, orders = _philal_fixture(conn)
    before = dict(_row(conn, tid))
    rep = reconcile_fills(conn, fills=fills, orders=orders, dry_run=True, now_ts=1.0)
    assert rep["summary"]["n_changes"] == 1 and rep["summary"]["dry_run"] is True
    assert dict(_row(conn, tid)) == before
    assert conn.execute("SELECT COUNT(*) FROM ledger WHERE kind='fill_reconciliation'").fetchone()[0] == 0


def test_reconcile_apply_promotes_resting_fill_and_records_price(tmp_path):
    conn = _conn(tmp_path)
    tid, fills, orders = _philal_fixture(conn)
    rep = reconcile_fills(conn, fills=fills, orders=orders, dry_run=False, now_ts=1.0)
    row = _row(conn, tid)
    assert row["status"] == "executed"
    assert row["filled_contracts"] == 125 and row["fill_price_usd"] == pytest.approx(0.01)
    assert row["entry_fee_usd"] == pytest.approx(0.0867) and row["fill_basis"] == "exchange_fills"
    assert row["lifecycle_state"] == FILLED
    issues = " ".join(i for d in rep["discrepancies"] for i in d["issues"])
    assert "db price differs" in issues  # the 0.02 limit vs 0.01 fill is surfaced, not hidden
    assert verify_chain(conn)["ok"] is True
    assert conn.execute("SELECT COUNT(*) FROM ledger WHERE kind='fill_reconciliation'").fetchone()[0] == 1


def test_reconcile_is_deterministic_and_order_independent(tmp_path):
    fills = [{"order_id": "A", "count_fp": "1.00", "yes_price_dollars": "0.5"},
             {"order_id": "B", "count_fp": "2.00", "yes_price_dollars": "0.4"}]
    assert input_fingerprint(fills, []) == input_fingerprint(list(reversed(fills)), [])
    conn1, conn2 = _conn(tmp_path, "a.db"), _conn(tmp_path, "b.db")
    t1, f1, o1 = _philal_fixture(conn1)
    t2, f2, o2 = _philal_fixture(conn2)
    r1 = reconcile_fills(conn1, fills=f1, orders=o1, dry_run=True, now_ts=1.0)
    r2 = reconcile_fills(conn2, fills=f2, orders=o2, dry_run=True, now_ts=1.0)
    assert r1["summary"]["input_fingerprint"] == r2["summary"]["input_fingerprint"]
    assert r1["changes"] == r2["changes"]


def test_closed_trade_with_pnl_but_no_exchange_evidence_is_flagged(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, ticker="KXNBAGAME-OKCMIN", status="closed", contracts=6, price=0.39, oid="OID-NOFILL",
                 pnl_usd=0.66)
    before = dict(_row(conn, tid))
    rep = reconcile_fills(conn, fills=[], orders=[], dry_run=False)
    assert rep["summary"]["n_closed_without_evidence"] == 1
    assert rep["closed_without_evidence"][0]["db_pnl_usd"] == pytest.approx(0.66)
    # missing evidence must never overwrite the ledger
    assert dict(_row(conn, tid)) == before
    assert rep["summary"]["n_changes"] == 0


def test_reconcile_never_reports_more_fills_than_requested_silently(tmp_path):
    conn = _conn(tmp_path)
    tid = _trade(conn, status="resting", contracts=5, price=0.5, oid="OID-X")
    fills = [{"order_id": "OID-X", "count_fp": "9.00", "yes_price_dollars": "0.5"}]
    rep = reconcile_fills(conn, fills=fills, orders=[], dry_run=True)
    assert any("exceeds requested" in i for d in rep["discrepancies"] for i in d["issues"])


def test_aggregate_output_is_json_serialisable_for_reports(tmp_path):
    agg = aggregate_fills([{"order_id": "A", "count_fp": "2.00", "yes_price_dollars": "0.5", "fee_cost": "0.01"}])
    json.dumps({k: {kk: str(vv) for kk, vv in v.items()} for k, v in agg.items()})


def test_status_lists_include_exit_in_flight_as_open():
    assert "exit_submitted" in dbmod.OPEN_TRADE_STATUSES
    assert "canceled" in dbmod.CLOSED_TRADE_STATUSES
    assert set(dbmod.OPEN_TRADE_STATUSES).isdisjoint(dbmod.CLOSED_TRADE_STATUSES)


def test_exposure_counts_exit_in_flight(tmp_path):
    from savehumanity.pipeline import _open_exposure
    conn = _conn(tmp_path)
    _trade(conn, status="exit_submitted", contracts=10, price=0.5, oid="OID-E")
    assert _open_exposure(conn, Config()) > 0
