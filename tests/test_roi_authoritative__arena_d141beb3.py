"""Priority 2 regression tests (session arena/d141beb3): the authoritative ROI
report must keep its evidence sections separate and reconcile its counts."""
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_authoritative__arena_d141beb3 as ra

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"


# the real production DDL, so the test exercises the shipped schema
def _real_fills_ddl():
    from savehumanity import db as shdb
    src = Path(shdb.__file__).read_text()
    start = src.index("CREATE TABLE IF NOT EXISTS trade_fills")
    return src[start:src.index(");", start) + 2].replace("CREATE TABLE IF NOT EXISTS", "CREATE TABLE")


_FILLS_DDL = _real_fills_ddl()


def _mem_db(extra=()):
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE trades (id INTEGER PRIMARY KEY, status TEXT)")
    for stmt in extra:
        c.execute(stmt)
    return c


def test_unfilled_orders_never_count_as_exchange_confirmed():
    c = _mem_db([
        _FILLS_DDL,
        "INSERT INTO trades VALUES (1,'resting'),(2,'executed')",
        # resting order: 0 filled, must not contribute contracts or P&L
        "INSERT INTO trade_fills (trade_id, initial_contracts, filled_contracts, fees_usd) "
        "VALUES (1,2,0,0)",
        # confirmed filled and settled: 2 contracts @0.40, +0.60 each realized
        "INSERT INTO trade_fills (trade_id, initial_contracts, filled_contracts, "
        "avg_fill_price_usd, fees_usd, exit_realized_usd) VALUES (2,2,2,0.40,0.02,1.18)",
    ])
    out = ra.exchange_confirmed(c)
    assert out["contracts_filled"] == 2
    assert out["realized_trades"] == 1
    assert out["realized_pnl_usd"] == pytest.approx(1.18)


def test_missing_fill_table_states_no_confirmed_pnl_instead_of_guessing():
    out = ra.exchange_confirmed(_mem_db())
    assert out["realized_pnl_usd"] is None and out["roi"] is None
    assert "absent" in out["note"]


def test_order_outcomes_groups_by_lifecycle_status():
    c = _mem_db(["INSERT INTO trades VALUES (1,'resting'),(2,'executed'),(3,'resting')"])
    assert ra.order_outcomes(c)["by_status"] == {"resting": 2, "executed": 1}


@pytest.mark.skipif(not DB.exists(), reason="canonical DB not present")
def test_committed_db_reconciles_and_sections_are_disjoint():
    payload = ra.build(str(DB))
    rec = payload["reconciliation"]
    assert rec["sums_to_total"]
    assert rec["accepted_plus_rejected_equals_resolved"]
    assert rec["resolved"] + rec["pending"] + rec["excluded_synthetic"] \
        + rec["excluded_lookahead"] + rec["excluded_bad_data"] == rec["signals_total"]
    # the counterfactual sections must be hypothetical and labelled as such
    assert "HYPOTHETICAL" in " ".join(payload["warnings"]) or payload["A_exchange_confirmed"]["realized_trades"] > 0
    assert payload["B_accepted_counterfactual_hypothetical"]["n"] == rec["accepted_resolved"]
    assert payload["C_rejected_counterfactual_hypothetical"]["n"] == rec["rejected_resolved"]
