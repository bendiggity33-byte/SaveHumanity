"""Kalshi 4.0 research module (session shd41d9813): implied settlement,
calibration and gate ablation against the canonical DB + fetched snapshot."""
import shutil
import sqlite3
from pathlib import Path

import pytest

from savehumanity.kalshi4_research__shd41d9813 import (
    build_report, event_winners, leg_outcome, load_snapshot, settle_trades,
)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
SNAP = ROOT / "data" / "kalshi4_0_snapshot__shd41d9813.json"

pytestmark = pytest.mark.skipif(not (DB.exists() and SNAP.exists()),
                                reason="canonical DB/snapshot not present")


@pytest.fixture()
def snap():
    return load_snapshot(SNAP)


def test_event_winners_and_leg_outcomes(snap):
    winners = event_winners(snap)
    assert winners["KXNBAGAME-26DEC26CHAATL"]["winner_ticker"].endswith("-CHA")
    # directly fetched leg
    assert leg_outcome("KXNBAGAME-26DEC26CHAATL-CHA", snap, winners) == 1
    assert leg_outcome("KXNBAGAME-26DEC26PHXDAL-PHX", snap, winners) == 0
    # opponent leg inferred from the binary event winner
    assert leg_outcome("KXNBAGAME-26DEC26CHAATL-ATL", snap, winners) == 0
    assert leg_outcome("KXNBAGAME-26DEC26PHXDAL-DAL", snap, winners) == 1
    # still-active legs are unknown
    assert leg_outcome("KXNBAGAME-26DEC29MIADAL-MIA", snap, winners) is None


def test_settled_trades_match_hand_computed_pnl(snap):
    conn = sqlite3.connect(str(DB))
    try:
        out = settle_trades(conn, snap)
    finally:
        conn.close()
    s = out["settled_executed"]
    assert s["n"] == 7 and s["wins"] == 3
    assert s["cost_usd"] == 16.4
    assert s["gross_pnl_usd"] == 4.6          # 3 wins / 4 losses, hand-checked
    assert s["net_pnl_usd"] == pytest.approx(3.8074)
    assert s["fees_usd"] == pytest.approx(0.7926)
    # early-closed counterfactuals: trade 1 would have lost more held;
    # trade 2's thesis exit gave up a win
    by_id = {t["trade_id"]: t for t in out["trades"]}
    assert by_id[1]["hold_to_settlement_net_usd"] < by_id[1]["net_pnl_usd"]
    assert by_id[2]["hold_to_settlement_net_usd"] > by_id[2]["net_pnl_usd"]
    # resting trades never enter settled totals
    assert by_id[18]["kind"].startswith("resting")
    assert by_id[19]["kind"].startswith("resting")


def test_gate_ablation_direction(snap):
    md, payload, leaderboard = build_report(str(DB), snap)
    gates = payload["signals"]["by_gates_passed_all"]
    # Robust directional invariants on the realized snapshot (exact means
    # move as more legs finalize; the ordering claims are the frozen ones):
    assert float(gates["8"]["mean_realized_ev"]) > float(gates["7"]["mean_realized_ev"])
    assert float(gates["9"]["mean_realized_ev"]) > 0
    bets = payload["signals"]["by_decision_all"]["BET"]
    rejects = payload["signals"]["by_decision_all"]["REJECT"]
    assert float(bets["mean_realized_ev"]) > float(rejects["mean_realized_ev"])
    assert leaderboard[0]["strategy_id"].endswith("-v1")
    assert "read_endpoint_moved" in md or "410" in md


def test_report_is_read_only_on_db(snap, tmp_path):
    """build_report must not mutate trades (owner settlement flag stays off)."""
    copy = tmp_path / "copy.db"
    shutil.copy(DB, copy)
    build_report(str(copy), snap)
    conn = sqlite3.connect(str(copy))
    try:
        n_settled = conn.execute(
            "SELECT COUNT(*) FROM trades WHERE status='settled'").fetchone()[0]
    finally:
        conn.close()
    assert n_settled == 0
