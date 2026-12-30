"""Trade accounting: lifecycle taxonomy, fill evidence, fee-net PnL,
duplicate guards (arena/0b42067a, Priority 2).

Schema note: these tests use the REAL v2 ``trades``/``settlements``
columns (price_usd, source, kalshi_order_id, outcome) — the same names
``trade_accounting`` reads in production.
"""
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.trade_accounting import (
    LIFECYCLE_ORDER, classify_trade, exit_economics,
    fill_contracts_from_order, normalize_order_status,
    realized_row_economics, reconcile, settlement_economics, taker_fee)


def test_lifecycle_vocabulary_covers_specified_states():
    for state in ("submitted", "accepted", "resting", "partially_filled",
                  "filled", "rejected", "cancelled", "expired", "settled"):
        assert state in LIFECYCLE_ORDER


@pytest.mark.parametrize("raw,expected", [
    ("resting", "resting"), ("RESTING", "resting"),
    ("open", "resting"), ("matched", "accepted"),
    ("executed", "filled"), ("filled", "filled"),
    ("canceled", "cancelled"), ("cancelled", "cancelled"),
    ("expired", "expired"), ("rejected", "rejected"),
    ("placed_local", "submitted"), ("closed", "closed_exited"),
    ("unknown-thing", "unknown"),
])
def test_normalize_order_status(raw, expected):
    assert normalize_order_status(raw) == expected


def test_normalize_partial_fill_rule():
    assert normalize_order_status("resting", filled_contracts=3,
                                  submitted_contracts=10) == "partially_filled"
    assert normalize_order_status("resting", filled_contracts=10,
                                  submitted_contracts=10) == "filled"
    assert normalize_order_status("resting", filled_contracts=0,
                                  submitted_contracts=10) == "resting"


def test_fill_contracts_parsing_v2_and_legacy_spellings():
    assert fill_contracts_from_order({"fill_count_fp": "3.00"}) == 3.0
    assert fill_contracts_from_order({"fill_count": 2}) == 2.0
    assert fill_contracts_from_order({"fill_count_fp": "0.00"}) == 0.0
    assert fill_contracts_from_order({}) is None
    assert fill_contracts_from_order(
        {"initial_count_fp": "10", "remaining_count_fp": "7"}) == 3.0


def test_fee_net_settlement_economics():
    e = settlement_economics(price=0.50, contracts=10, won=True)
    assert e["gross_pnl_usd"] == pytest.approx(5.0)
    assert e["fees_usd"] == pytest.approx(0.175)
    assert e["net_pnl_usd"] == pytest.approx(4.825)
    assert e["cost_usd"] == pytest.approx(5.0)
    assert e["stake_incl_fees_usd"] == pytest.approx(5.175)
    loss = settlement_economics(price=0.50, contracts=10, won=False)
    assert loss["gross_pnl_usd"] == pytest.approx(-5.0)
    assert loss["net_pnl_usd"] == pytest.approx(-5.175)


def test_exit_economics_include_both_fees():
    e = exit_economics(entry_price=0.60, exit_price=0.40, contracts=10)
    assert e["gross_pnl_usd"] == pytest.approx(-2.0)
    assert e["fees_usd"] == pytest.approx(2 * taker_fee(0.60, 10))
    assert e["net_pnl_usd"] == pytest.approx(-2.0 - e["fees_usd"])


def _cls_row(**over):
    row = {"source": "kalshi_demo", "status": "resting", "contracts": 10,
           "kalshi_order_id": "K1", "ticker": "TK", "filled_contracts": None,
           "fill_evidence": None, "pnl_usd": None}
    row.update(over)
    return row


def test_classify_trade_books_and_evidence():
    resting = classify_trade(_cls_row())
    assert resting["book"] == "actual_demo"
    assert resting["fill_evidence"] == "order_id_only"
    assert resting["confirmed_fill"] is False  # resting != filled
    assert resting["counts_as_position"] is False

    filled = classify_trade(_cls_row(status="executed", filled_contracts=4))
    assert filled["fill_evidence"] == "recorded_fill"
    assert filled["confirmed_fill"] is True
    assert filled["counts_as_position"] is True

    exch = classify_trade(_cls_row(status="executed"))
    assert exch["fill_evidence"] == "exchange_filled_status"
    assert exch["confirmed_fill"] is True

    mock = classify_trade(_cls_row(source="mock", status="closed",
                                   pnl_usd=1.0))
    assert mock["book"] == "mock"
    assert mock["counts_as_realized_actual"] is False

    local = classify_trade(_cls_row(status="placed_local",
                                    kalshi_order_id=None))
    assert local["fill_evidence"] == "none"
    assert local["confirmed_fill"] is False
    assert local["counts_as_position"] is False


def _econ_row(**over):
    row = {"status": "settled", "outcome": "win", "price_usd": 0.5,
           "contracts": 10, "pnl_usd": 5.0, "gross_pnl_usd": None,
           "fees_usd": None}
    row.update(over)
    return row


def test_realized_row_economics_restates_legacy_gross_fees():
    e = realized_row_economics(_econ_row())
    assert e["basis"] == "recomputed_net_legacy_gross_restated"
    assert e["net_pnl_usd"] == pytest.approx(4.825)
    assert e["fees_usd"] == pytest.approx(0.175)
    assert e["cost_incl_fees_usd"] == pytest.approx(5.175)


def test_realized_row_economics_keeps_stored_net_unchanged():
    e = realized_row_economics(_econ_row(pnl_usd=4.825, gross_pnl_usd=5.0,
                                         fees_usd=0.175))
    assert e["basis"] == "stored_net"
    assert e["net_pnl_usd"] == pytest.approx(4.825)
    # Legacy closed row: entry fee subtracted, exit fee unknown.
    closed = realized_row_economics(_econ_row(status="closed", outcome=None,
                                              price_usd=0.6, pnl_usd=-2.0))
    assert closed["basis"] == "legacy_closed_entry_fee_only_exit_fee_unknown"
    assert closed["net_pnl_usd"] == pytest.approx(-2.0 - taker_fee(0.6, 10))
    # Non-realized rows carry no economics.
    assert realized_row_economics(_econ_row(status="resting")) is None


def test_reconcile_flags_duplicates_and_fill_evidence_gaps(tmp_path):
    # Legacy-style trades table WITHOUT the v2 UNIQUE(client_order_id):
    # reconcile() is the defense-in-depth that catches duplicates in
    # pre-v2 DBs (on v2 the constraint refuses the second insert).
    path = str(tmp_path / "rec.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        "CREATE TABLE trades (id INTEGER PRIMARY KEY, ticker TEXT,"
        " side TEXT, contracts REAL, price_usd REAL, status TEXT,"
        " outcome TEXT, pnl_usd REAL, gross_pnl_usd REAL, fees_usd REAL,"
        " filled_contracts REAL, fill_evidence TEXT, kalshi_order_id TEXT,"
        " client_order_id TEXT, source TEXT)")
    conn.execute("CREATE TABLE settlements (id INTEGER PRIMARY KEY,"
                 " trade_id INTEGER)")
    base = {"side": "yes", "contracts": 10, "price_usd": 0.5,
            "source": "kalshi_demo", "ticker": "TK1"}
    conn.execute(
        "INSERT INTO trades (ticker, side, contracts, price_usd, status,"
        " outcome, pnl_usd, kalshi_order_id, client_order_id, source)"
        " VALUES (:ticker,:side,:contracts,:price_usd,'settled','win',5.0,"
        " 'K1','dup','kalshi_demo')", base)
    r2 = dict(base, contracts=5, price_usd=0.4)
    conn.execute(
        "INSERT INTO trades (ticker, side, contracts, price_usd, status,"
        " kalshi_order_id, client_order_id, source)"
        " VALUES (:ticker,:side,:contracts,:price_usd,'executed','K2','dup',"
        " 'kalshi_demo')", r2)
    conn.execute(
        "INSERT INTO trades (ticker, side, contracts, price_usd, status,"
        " outcome, pnl_usd, gross_pnl_usd, fees_usd, filled_contracts,"
        " fill_evidence, kalshi_order_id, client_order_id, source)"
        " VALUES (:ticker,:side,:contracts,:price_usd,'settled','win',4.825,"
        " 5.0,0.175,10,'recorded_fill','K3','c3','kalshi_demo')", base)
    conn.commit()
    rec = reconcile(conn)
    kinds = {d["kind"] for d in rec["discrepancies"]}
    assert "duplicate_client_order_id" in kinds
    # Row 1: settled, actual book, order-id-only evidence -> flagged.
    # Row 3: recorded_fill -> NOT flagged.
    flagged = {d["trade_id"] for d in rec["discrepancies"]
               if d["kind"] == "realized_actual_without_fill_evidence"}
    assert flagged == {1}
    assert "legacy_gross_pnl_stored_net_recomputed" in kinds
    assert "settled_trade_without_settlement_row" in kinds
    conn.close()


def test_duplicate_settlement_guard_and_partial_unique_index(tmp_path):
    path = str(tmp_path / "t.db")
    conn = dbmod.connect(path)
    # dbmod.connect() already runs SCHEMA + migration
    from savehumanity.settlement import _already_settled
    assert not _already_settled(conn, 999)
    conn.execute("INSERT INTO settlements (trade_id, outcome, pnl_usd)"
                 " VALUES (999,'win',1.0)")
    conn.commit()
    assert _already_settled(conn, 999)
    # Partial unique index refuses a second settlement row for the trade.
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO settlements (trade_id, outcome, pnl_usd)"
                     " VALUES (999,'win',1.0)")
        conn.commit()
    conn.rollback()
    idx = conn.execute("SELECT name FROM sqlite_master WHERE type='index'"
                       " AND name='idx_settlements_trade_unique'").fetchone()
    assert idx is not None
    conn.close()
