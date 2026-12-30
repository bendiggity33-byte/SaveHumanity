"""Regression tests for order lifecycle, confirmed-fill accounting and
fee-aware settlement (session arena/c1b7be9a, audit Priority 2).

The reconciliation test runs against the REAL Kalshi DEMO snapshot committed
at data/sh_05e83428/live_snapshot_20261228.json (200 fills) and a temporary
copy of the canonical DB. Tracked files are never written.
"""
import json
import shutil
import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest

from savehumanity import order_accounting as oa
from savehumanity.db import connect

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "sh_05e83428" / "live_snapshot_20261228.json"
CANON_DB = ROOT / "data" / "savehumanity.db"


def _fill(**kw):
    base = {"fill_id": "f-1", "order_id": "o-1", "ticker": "KX-T", "side": "yes",
            "action": "buy", "count_fp": "10.00", "yes_price_dollars": "0.2500",
            "no_price_dollars": "0.7500", "fee_cost": "0.131300", "is_taker": True,
            "created_time": "2026-12-28T04:02:25Z"}
    base.update(kw)
    return base


# ----------------------------------------------------------- pure functions
def test_parse_fill_accepts_real_snapshot_shape_and_uses_side_price():
    f = oa.parse_fill(_fill())
    assert f["count"] == 10.0 and f["price_usd"] == 0.25 and f["fee_usd"] == 0.1313
    # a NO-side fill is priced at the no price, not the yes complement
    g = oa.parse_fill(_fill(fill_id="f-2", side="no", no_price_dollars="0.4000"))
    assert g["price_usd"] == 0.4


@pytest.mark.parametrize("raw", [
    _fill(fill_id=None),          # no id -> cannot deduplicate -> reject
    _fill(order_id=None),
    _fill(side="maybe"),
    _fill(count_fp="0.00"),
    _fill(yes_price_dollars=None, no_price_dollars=None),
])
def test_parse_fill_rejects_unusable_rows(raw):
    assert oa.parse_fill(raw) is None


@pytest.mark.parametrize("status,req,filled,rem,expected", [
    ("resting", 10, 0, 10, "resting"),
    ("resting", 10, 4, 6, "partially_filled"),
    ("executed", 10, 10, 0, "filled"),
    ("canceled", 10, 4, 6, "cancelled"),
    ("expired", 10, 0, 10, "expired"),
    ("rejected", 10, 0, 10, "rejected"),
    ("pending", 10, 0, 10, "accepted"),
    ("placed_local", 10, 0, 10, "submitted"),
    ("weird_new_status", 10, 0, 10, "accepted"),  # sent, never invent a fill
])
def test_lifecycle_state_mapping(status, req, filled, rem, expected):
    got = oa.lifecycle_state(status, Decimal(req), Decimal(filled), Decimal(rem))
    assert got == expected
    assert got in oa.ORDER_STATES


def test_net_settlement_hand_computed():
    # 10 contracts bought at $0.25, fee $0.1313
    w = oa.net_settlement(avg_price=0.25, contracts=10, won=True, fee_usd=0.1313)
    assert w["gross_pnl_usd"] == 7.5 and w["net_pnl_usd"] == 7.3687
    assert w["cost_usd"] == 2.5 and w["net_roi"] == round(7.3687 / 2.5, 6)
    l = oa.net_settlement(avg_price=0.25, contracts=10, won=False, fee_usd=0.1313)
    assert l["gross_pnl_usd"] == -2.5 and l["net_pnl_usd"] == -2.6313


def test_schedule_fee_matches_published_formula():
    # 0.07 * 10 * 0.25 * 0.75 = 0.13125 -> round up to centicent 0.1313 (real fill fee)
    assert oa.schedule_taker_fee(0.25, 10) == pytest.approx(0.1313)


# ------------------------------------------------------------ DB behaviour
@pytest.fixture()
def db(tmp_path):
    p = tmp_path / "acct.db"
    shutil.copy(CANON_DB, p)
    conn = connect(p)
    yield conn
    conn.close()


def _snapshot_fills():
    return oa.snapshot_fills_from_payload(json.loads(SNAPSHOT.read_text()))


def test_snapshot_contains_200_unique_fills():
    fills = _snapshot_fills()
    assert len(fills) == 200
    assert len({f["fill_id"] for f in fills}) == 200


def test_import_is_idempotent(db):
    fills = _snapshot_fills()
    first = oa.import_fills(db, fills, source="test", source_sha256="abc")
    second = oa.import_fills(db, fills, source="test", source_sha256="abc")
    assert first["inserted"] + first["duplicate"] == 200
    assert second["inserted"] == 0 and second["duplicate"] == 200
    n = db.execute("SELECT COUNT(*) FROM order_fills").fetchone()[0]
    assert n == db.execute("SELECT COUNT(DISTINCT fill_id) FROM order_fills").fetchone()[0]


def test_reconciliation_against_real_demo_fills(db):
    """10 canonical trades overlap the real fills. Intended price is NOT the
    fill price for trade 1 (intended $0.02, filled $0.01) — the bug this fixes."""
    oa.import_fills(db, _snapshot_fills(), source="snapshot", source_sha256="x")
    summary = oa.reconcile_all(db)
    assert summary["exchange_fills"] == 10
    t1 = db.execute("SELECT * FROM trades WHERE id=1").fetchone()
    assert t1["fill_source"] == "exchange_fills"
    assert t1["price_usd"] == pytest.approx(0.02)            # intended, untouched
    assert t1["avg_fill_price_usd"] == pytest.approx(0.01)   # confirmed execution
    assert t1["filled_contracts"] == pytest.approx(125.0)
    assert t1["fees_usd"] == pytest.approx(0.0867, abs=1e-4)
    t4 = db.execute("SELECT * FROM trades WHERE id=4").fetchone()
    assert t4["filled_contracts"] == pytest.approx(10.0)
    assert t4["avg_fill_price_usd"] == pytest.approx(0.25)
    assert t4["fees_usd"] == pytest.approx(0.1313, abs=1e-4)
    assert t4["lifecycle_state"] == "filled"
    # trades with no fills stay unverified and are never promoted
    unv = db.execute("SELECT fill_source, filled_contracts FROM trades WHERE id=32").fetchone()
    assert unv["fill_source"] == "intended_unverified" and unv["filled_contracts"] is None


def test_side_mismatch_refuses_to_count_a_position(db):
    oa.import_fills(db, [_fill(order_id="ORD-X", fill_id="fx", side="no", no_price_dollars="0.75",
                               yes_price_dollars="0.25")], source="t")
    db.execute("INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
               "strategy_id,status,placed_at,kalshi_order_id,source) "
               "VALUES(NULL,'c-x','KX-T','yes',10,0.25,1,'S','resting',0,'ORD-X','kalshi_demo')")
    tid = db.execute("SELECT id FROM trades WHERE client_order_id='c-x'").fetchone()[0]
    res = oa.reconcile_trade(db, tid)
    assert res["side_mismatch"] is True and res["fill_source"] == "intended_unverified"


def test_settle_once_is_idempotent_and_net_of_fees(db):
    oa.import_fills(db, _snapshot_fills(), source="snapshot")
    oa.reconcile_all(db)
    rec = oa.settle_trade_once(db, 4, won=True, settled_at=1.0, outcome_source="test")
    assert rec["basis"] == "exchange_fill"
    assert rec["gross_pnl_usd"] == pytest.approx(7.5)
    assert rec["net_pnl_usd"] == pytest.approx(7.5 - 0.1313, abs=1e-4)
    # second settlement attempt is a no-op: no double count
    assert oa.settle_trade_once(db, 4, won=True, settled_at=2.0, outcome_source="test") is None
    assert db.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=4").fetchone()[0] == 1


def test_settlements_table_rejects_duplicate_trade_rows(db):
    db.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) "
               "VALUES(5,1,'t','loss',-1)")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) "
                   "VALUES(5,2,'t','win',1)")


def test_unverified_trade_uses_intended_order_and_labels_basis(db):
    # trade 32 has no fills: intended 4 @ 0.54, schedule-estimated fee
    rec = oa.settle_trade_once(db, 32, won=False, settled_at=1.0, outcome_source="t")
    assert rec["basis"] == "intended_unverified" and rec["fee_basis"] == "schedule_estimate"
    assert rec["qty"] == 4 and rec["avg_price"] == pytest.approx(0.54)
    assert rec["gross_pnl_usd"] == pytest.approx(-2.16)


def test_book_summary_never_blends_actual_with_intended(db):
    oa.import_fills(db, _snapshot_fills(), source="snapshot")
    oa.reconcile_all(db)
    oa.settle_trade_once(db, 4, won=True, settled_at=1.0, outcome_source="t")
    oa.settle_trade_once(db, 32, won=False, settled_at=1.0, outcome_source="t")
    b = oa.book_summary(db)
    actual_ids = {r[0] for r in db.execute(
        "SELECT id FROM trades WHERE status IN ('settled','closed') AND pnl_basis='exchange_fill'")}
    assert actual_ids == {1, 4}  # trade 1: exchange exit restated; trade 4: settled on fills
    assert b["actual_demo"]["n"] == 2
    unverified_n = db.execute(
        "SELECT COUNT(*) FROM trades WHERE status IN ('settled','closed') "
        "AND (pnl_basis IS NULL OR pnl_basis!='exchange_fill')").fetchone()[0]
    assert b["unverified_intended"]["n"] == unverified_n
    assert unverified_n == 5  # trades 2, 11, 21, 24 (closed) and 32 (settled)
    unv_gross = db.execute(
        "SELECT SUM(pnl_usd) FROM trades WHERE status IN ('settled','closed') "
        "AND (pnl_basis IS NULL OR pnl_basis!='exchange_fill')").fetchone()[0]
    assert b["unverified_intended"]["gross_pnl_usd"] == pytest.approx(unv_gross, abs=1e-3)
    assert b["actual_demo"]["net_pnl_usd"] == pytest.approx(7.3687 - 0.0867, abs=1e-3)


def test_executed_status_without_fills_is_not_labelled_filled(db):
    """Trade 25 has exchange status 'executed' but no stored fills: it must be
    'accepted' (sent, fill unconfirmed), not 'filled'."""
    oa.reconcile_all(db)
    row = db.execute("SELECT status, fill_source, lifecycle_state FROM trades WHERE id=25").fetchone()
    assert row["status"] == "executed"
    assert row["fill_source"] == "intended_unverified"
    assert row["lifecycle_state"] == "accepted"


def test_migration_upgrades_pre_existing_order_fills_table(tmp_path):
    """A DB created before yes/no price columns existed must migrate in place
    and backfill the complementary quote exactly."""
    p = tmp_path / "old.db"
    raw = sqlite3.connect(p)
    raw.executescript("""
      CREATE TABLE order_fills (fill_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, ticker TEXT,
        side TEXT NOT NULL, action TEXT, count REAL NOT NULL, price_usd REAL NOT NULL,
        fee_usd REAL, is_taker INTEGER, created_time TEXT, source TEXT NOT NULL,
        source_sha256 TEXT, retrieved_at REAL NOT NULL);
      INSERT INTO order_fills VALUES ('a','o','K','no','sell',10,0.99,0,0,'t','s',NULL,1);
      INSERT INTO order_fills VALUES ('b','o2','K','yes','buy',5,0.40,0.1,1,'t','s',NULL,1);
    """)
    raw.commit()
    raw.close()
    conn = connect(p)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(order_fills)")}
    assert {"yes_price_usd", "no_price_usd"} <= cols
    a = conn.execute("SELECT yes_price_usd, no_price_usd FROM order_fills WHERE fill_id='a'").fetchone()
    assert a["yes_price_usd"] == pytest.approx(0.01) and a["no_price_usd"] == pytest.approx(0.99)
    b = conn.execute("SELECT yes_price_usd, no_price_usd FROM order_fills WHERE fill_id='b'").fetchone()
    assert b["yes_price_usd"] == pytest.approx(0.40) and b["no_price_usd"] == pytest.approx(0.60)
