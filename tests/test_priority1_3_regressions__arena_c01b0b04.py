"""Regression tests for the 2026-12-30 Priority-1/3 defects
(session arena/c01b0b04-savehumanity):

* Live-tracker crash: ``r.get("pnl", {}).get("settled")`` raises
  AttributeError when a merged ledger row carries ``"pnl": null``
  (runs 52781712007 / 52772505490, workflow "Live tracker — price x time
  polling", legacy savehumanity_534a81c9 pipeline). The canonical
  analysis must treat null/missing/non-dict pnl as unsettled, never crash.
* Position-protection fail-open: ``position_block_reason`` returned None
  when the trades table was unreadable, letting new orders through with
  unknown exposure. Protection checks must FAIL CLOSED.
* Empty TRACKED_TICKERS: the live-tracker workflow interpolated the repo
  variable unquoted into the shell line, so an empty value produced an
  invalid CLI invocation / silent auto-discovery. The workflow must use
  the canonical package, pass tickers via env, guard the empty case
  without making any API request, and serialize with other writers.
"""
import sqlite3
from pathlib import Path

from savehumanity.analysis import analyse_trades, pnl_or_empty, pnl_settled
from savehumanity.sports_coverage import position_block_reason

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- null pnl
def test_pnl_helpers_tolerate_null_missing_and_garbage():
    assert pnl_or_empty({"pnl": None}) == {}
    assert pnl_or_empty({}) == {}
    assert pnl_or_empty({"pnl": "garbage"}) == {}
    assert pnl_or_empty({"pnl": {"settled": True}}) == {"settled": True}
    assert pnl_settled({"pnl": None}) is False
    assert pnl_settled({"pnl": {"settled": True}}) is True


def test_analyse_trades_with_null_pnl_rows_does_not_crash():
    records = [
        {"decision": "TRADE", "side": "yes", "strategy_id": "S1",
         "event_family": "nba", "pnl": None, "contracts": 10,
         "price_dollars": 0.5, "ev_per_contract": 0.01},
        {"decision": "TRADE", "side": "yes", "strategy_id": "S1",
         "event_family": "nba", "contracts": 10, "price_dollars": 0.5,
         "ev_per_contract": 0.01},  # pnl key absent entirely
        {"decision": "TRADE", "side": "yes", "strategy_id": "S1",
         "event_family": "nba", "pnl": {"settled": True, "pnl_dollars": 2.0, "roi": 0.4},
         "contracts": 10, "price_dollars": 0.5, "ev_per_contract": 0.01},
    ]
    out = analyse_trades(records)
    assert out["settled"] == 1
    assert out["by_strategy"]["S1"]["settled"] == 1


def test_legacy_pipeline_has_no_null_pnl_deref():
    text = (ROOT / "savehumanity_534a81c9" / "pipeline.py").read_text(encoding="utf-8")
    assert '.get("pnl", {}).get' not in text
    assert ".get('pnl', {}).get" not in text


# ------------------------------------------------------- fail-closed guard
def test_position_block_reason_fails_closed_on_unreadable_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    reason = position_block_reason(conn, "KXNBAGAME-26JAN01ABCXYZ-ABC", "yes")
    assert reason is not None
    assert "fail-closed" in reason


def test_position_block_reason_none_only_when_db_readable_and_no_conflict():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE trades (id INTEGER PRIMARY KEY, ticker TEXT,"
                 " side TEXT, status TEXT, strategy_id TEXT)")
    conn.execute("CREATE TABLE markets (ticker TEXT, event_ticker TEXT)")
    conn.commit()
    assert position_block_reason(conn, "KXNBAGAME-26JAN01ABCXYZ-ABC", "yes") is None


# ---------------------------------------------------------------- workflow
def test_live_tracker_workflow_canonical_and_empty_guarded():
    text = (ROOT / ".github" / "workflows" / "live-tracker.yml").read_text(encoding="utf-8")
    # canonical code path, not the legacy copy whose null-pnl deref crashed
    assert "savehumanity_534a81c9" not in text.split("2026-12-30 repair")[1].split("on:")[0] or \
        "savehumanity.arena_d6aa.cli track" in text
    assert "savehumanity.arena_d6aa.cli track" in text
    # tickers via env, explicit empty guard with no API request
    assert "TRACKED_TICKERS: ${{ vars.TRACKED_TICKERS }}" in text
    assert "NO_TICKERS_CONFIGURED" in text
    assert "git pull" not in text or "-X ours" not in "\n".join(l for l in text.splitlines() if "git pull" in l)
    assert "--tickers ${{ vars.TRACKED_TICKERS }}" not in text
