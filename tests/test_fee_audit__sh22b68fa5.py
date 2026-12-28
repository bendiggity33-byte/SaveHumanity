"""Offline tests for the gross-vs-fee-adjusted P&L audit (sh22b68fa5).

Fixture-only: no database, no network. The end-to-end CLI is exercised on a
temporary copy of the minimal inputs so the committed reports are not touched.
"""
import json
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from savehumanity.fee_audit__sh22b68fa5 import (
    breakeven_table,
    held_exit_price,
    is_realized,
    realized_view,
    reconcile_ledger_settlements,
    resting_exposure,
    summarise_realized,
)

ROOT = Path(__file__).resolve().parents[1]


def _trade(**kw):
    base = {"id": 1, "ticker": "KXNBAGAME-X", "side": "yes", "contracts": 125,
            "price_usd": 0.02, "status": "closed", "pnl_usd": -1.25,
            "source": "kalshi_demo", "strategy_id": "S"}
    base.update(kw)
    return base


def test_held_exit_price_inverts_exit_pnl_convention():
    # exits.py: pnl = (exit - entry) x contracts  =>  exit = entry + pnl/contracts
    assert held_exit_price(_trade()) == Decimal("0.0100")
    assert held_exit_price(_trade(id=2, price_usd=0.39, contracts=6, pnl_usd=0.66)) == Decimal("0.5000")


def test_held_exit_price_rejects_impossible_exit():
    with pytest.raises(ValueError):
        held_exit_price(_trade(pnl_usd=-10.0))  # would imply exit below zero


def test_is_realized_requires_real_source_closed_status_and_pnl():
    assert is_realized(_trade())
    assert not is_realized(_trade(source="seed"))
    assert not is_realized(_trade(status="resting"))
    assert not is_realized(_trade(pnl_usd=None))


def test_realized_view_reproduces_known_demo_numbers():
    # Real demo trade #1 in data/savehumanity.db: gross -1.25; fees 0.1715 + 0.0867
    v = realized_view(_trade())
    assert v["gross_pnl_usd"] == Decimal("-1.2500")
    assert v["fees_taker_usd"] == Decimal("0.2582")
    assert v["net_taker_usd"] == Decimal("-1.5082")
    assert v["stored_matches_gross"] is True


def test_realized_view_second_trade_fees():
    v = realized_view(_trade(id=2, price_usd=0.39, contracts=6, pnl_usd=0.66))
    assert v["gross_pnl_usd"] == Decimal("0.6600")
    assert v["fees_taker_usd"] == Decimal("0.2050")
    assert v["net_taker_usd"] == Decimal("0.4550")


def test_maker_scenario_is_never_more_expensive_than_taker():
    v = realized_view(_trade(id=2, price_usd=0.39, contracts=6, pnl_usd=0.66))
    assert v["fees_maker_m1_usd"] <= v["fees_taker_usd"]


def test_summary_aggregates_costs_and_roi():
    views = [realized_view(_trade()),
             realized_view(_trade(id=2, price_usd=0.39, contracts=6, pnl_usd=0.66))]
    s = summarise_realized(views)
    assert s["n"] == 2
    assert s["cost_usd"] == Decimal("4.84")
    assert s["gross_pnl_usd"] == Decimal("-0.5900")
    assert s["net_taker_pnl_usd"] == Decimal("-1.0532")
    assert s["roi_drag_taker_pp"] < 0


def test_summary_empty_is_safe():
    s = summarise_realized([])
    assert s["n"] == 0 and s["roi_gross"] is None and s["roi_net_taker"] is None


def test_resting_exposure_only_for_unfilled_real_orders():
    r = resting_exposure({"id": 3, "ticker": "T", "price_usd": 0.36, "contracts": 6,
                          "status": "resting", "source": "kalshi_demo"})
    assert r is not None
    assert r["taker_fee_if_filled_usd"] == Decimal("0.0968")  # 0.07*6*0.36*0.64 = 0.096768 -> up
    assert resting_exposure(_trade()) is None  # realized, not resting
    assert resting_exposure({"status": "resting", "source": "seed",
                             "price_usd": 0.5, "contracts": 1, "id": 9}) is None


def _pub(pick, side, price, contracts, decision="TRADE", ticker="KXNBAGAME-26DEC26CHAATL-CHA",
         label="NBA: Charlotte @ Atlanta"):
    return pick, {"pick_id": pick, "side": side, "price_dollars": price, "contracts": contracts,
                  "decision": decision, "ticker": ticker, "event_label": label}


def test_reconcile_matches_when_ledger_uses_official_rule():
    pid, pub = _pub("p1", "yes", 0.58, 17, ticker="KXNBAGAME-SYN-BOS-HIST0",
                    label="New York (SYN) @ Boston (SYN)")
    settled = [{"pick_id": "p1", "outcome_yes": True,
                "pnl": {"fees_estimate": 0.2899, "pnl_dollars": 6.8501}}]
    r = reconcile_ledger_settlements({pid: pub}, settled)
    assert r["n_trade_settled"] == 1 and r["n_synthetic"] == 1
    assert r["n_fee_mismatch"] == 0 and r["n_pnl_mismatch"] == 0


def test_reconcile_flags_a_wrong_pnl_and_separates_paper_real_tickers():
    pid, pub = _pub("p2", "no", 0.365, 27)
    settled = [{"pick_id": "p2", "outcome_yes": False,
                "pnl": {"fees_estimate": 0.4381, "pnl_dollars": 99.0}}]
    r = reconcile_ledger_settlements({pid: pub}, settled)
    assert r["n_real_ticker_paper"] == 1
    assert r["n_pnl_mismatch"] == 1
    assert r["mismatches"][0]["pick_id"] == "p2"


def test_reconcile_ignores_no_trade_and_counts_unmatched():
    pid, pub = _pub("p3", "yes", 0.5, 5, decision="NO_TRADE")
    r = reconcile_ledger_settlements({pid: pub},
                                     [{"pick_id": "p3", "outcome_yes": True, "pnl": {}},
                                      {"pick_id": "ghost", "outcome_yes": True, "pnl": {}}])
    assert r["n_trade_settled"] == 0
    assert r["unmatched_pick_ids"] == 1


def test_breakeven_rises_with_price_and_fee_share_falls():
    rows = breakeven_table(("0.05", "0.50", "0.95"))
    be = [r["breakeven_win_prob"] for r in rows]
    share = [r["fee_share_of_stake_pct"] for r in rows]
    assert be[0] < be[1] < be[2]
    assert share[0] > share[1] > share[2]
    assert rows[1]["breakeven_win_prob"] == Decimal("0.5175")


def test_cli_writes_reports_into_a_temp_root(tmp_path, monkeypatch):
    # Build a minimal fake repo root with a DB and a ledger.
    root = tmp_path / "repo"
    (root / "data").mkdir(parents=True)
    con = sqlite3.connect(root / "data" / "savehumanity.db")
    con.execute("CREATE TABLE trades (id INTEGER, ticker TEXT, side TEXT, contracts INTEGER, "
                "price_usd REAL, status TEXT, pnl_usd REAL, source TEXT, strategy_id TEXT, "
                "kalshi_order_id TEXT, placed_at REAL, settled_at REAL)")
    con.execute("INSERT INTO trades VALUES (1,'KXNBAGAME-X','yes',125,0.02,'closed',-1.25,"
                "'kalshi_demo','S','oid',1.0,2.0)")
    con.execute("INSERT INTO trades VALUES (2,'KXNBAGAME-Y','yes',6,0.36,'resting',NULL,"
                "'kalshi_demo','S','oid2',1.0,NULL)")
    con.commit()
    con.close()
    (root / "data" / "LEDGER.jsonl").write_text(
        json.dumps({"type": "PICK_PUBLISHED", "payload": {"pick_id": "a", "side": "yes",
                    "price_dollars": 0.58, "contracts": 17, "decision": "TRADE",
                    "ticker": "KXNBAGAME-SYN-BOS-HIST0", "event_label": "X (SYN)"}}) + "\n"
        + json.dumps({"type": "PICK_SETTLED", "payload": {"pick_id": "a", "outcome_yes": True,
                      "pnl": {"fees_estimate": 0.2899, "pnl_dollars": 6.8501}}}) + "\n",
        encoding="utf-8")
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import importlib
        mod = importlib.import_module("fee_pnl_audit__sh22b68fa5")
        rc = mod.main(["--root", str(root), "--out-dir", str(root / "out")])
    finally:
        sys.path.remove(str(ROOT / "scripts"))
    assert rc == 0
    doc = json.loads((root / "out" / "FEE_PNL_AUDIT__sh22b68fa5.json").read_text())
    assert doc["real_realized"]["summary"]["n"] == 1
    assert doc["real_realized"]["summary"]["net_taker_pnl_usd"] == "-1.5082"
    assert len(doc["real_resting"]) == 1
    assert doc["ledger_reconciliation"]["n_fee_mismatch"] == 0
    md = (root / "out" / "FEE_PNL_AUDIT__sh22b68fa5.md").read_text()
    assert "Kalshi DEMO only" in md and "fee-adjusted taker P&L" in md
