"""Regression tests for the 2026-12-30 Priority 1-4 fixes (session shc85fe04c).

Pins, with tests that fail on the pre-fix code:

* P1 live-tracker crash: ``record.get("pnl", {})`` on an explicit
  ``pnl=None`` (both the legacy ``savehumanity_534a81c9`` pipeline that the
  live-tracker workflow runs and the canonical ``savehumanity.analysis``);
  empty/missing TRACKED_TICKERS never reaches the API as an empty ticker.
* P2 fill-confirmed accounting: resting/accepted orders never settle or
  exit; partial fills settle only the confirmed quantity; duplicate
  settlements are structurally impossible; DB errors fail closed.
* P3 fail-closed position protection: ``position_block_reason`` blocks
  (does not wave through) when the DB is unreadable.
* P2 authoritative ROI: actual / uncertain-legacy / REJECT-linked /
  counterfactual sections are never blended.
"""
from __future__ import annotations

import pytest

# --------------------------------------------------------------------------
# P1: null-pnl handling + empty tickers (legacy live-tracker pipeline)
# --------------------------------------------------------------------------


def test_pnl_helpers_tolerate_none_missing_and_non_dict():
    from savehumanity_534a81c9.pipeline import pnl_dict, pnl_is_settled
    assert pnl_dict({"pnl": None}) == {}
    assert pnl_dict({}) == {}
    assert pnl_dict({"pnl": "junk"}) == {}
    assert pnl_dict(None) == {}
    assert pnl_is_settled({"pnl": None}) is False
    assert pnl_is_settled({}) is False
    assert pnl_is_settled({"pnl": {"settled": True}}) is True
    assert pnl_is_settled({"pnl": {"settled": False}}) is False


def test_canonical_analysis_tolerates_null_pnl_records():
    from savehumanity.analysis import analyse_trades
    records = [
        {"strategy_id": "S1", "event_label": "E1", "pnl": None, "contracts": 10,
         "price_dollars": 0.50, "ev_per_contract": 0.05, "model_prob": 0.60,
         "market_prob": 0.50, "side": "yes", "decision": "TRADE"},
        {"strategy_id": "S1", "event_label": "E1",
         "pnl": {"settled": True, "pnl_dollars": 1.25, "roi": 0.25},
         "contracts": 10, "price_dollars": 0.50, "ev_per_contract": 0.05,
         "model_prob": 0.60, "market_prob": 0.50, "side": "yes", "decision": "TRADE"},
        {"strategy_id": "S1", "event_label": "E2", "contracts": 5,
         "price_dollars": 0.40, "ev_per_contract": 0.0, "model_prob": 0.50,
         "market_prob": 0.45, "side": "no", "decision": "TRADE"},  # no pnl key at all
    ]
    out = analyse_trades(records)  # pre-fix: AttributeError on None.get
    assert out["settled"] == 1


def test_normalize_tickers_empty_inputs():
    from savehumanity_534a81c9.pipeline import normalize_tickers
    assert normalize_tickers(None) == []
    assert normalize_tickers("") == []
    assert normalize_tickers("   ") == []
    assert normalize_tickers([]) == []
    assert normalize_tickers("KXA-1 KXB-2") == ["KXA-1", "KXB-2"]
    assert normalize_tickers("KXA-1,KXB-2,, KXA-1 ") == ["KXA-1", "KXB-2"]
    assert normalize_tickers(["KXA-1", "", "  ", "KXB-2", "KXA-1"]) == ["KXA-1", "KXB-2"]


def test_poll_market_once_refuses_empty_ticker_without_api_call(tmp_path):
    from savehumanity_534a81c9.tracking import poll_market_once

    class CountingClient:
        calls = 0

        def get_market(self, ticker):  # pragma: no cover - must not be reached
            CountingClient.calls += 1
            raise AssertionError("API must not be called for an empty ticker")

    with pytest.raises(ValueError, match="empty ticker"):
        poll_market_once(CountingClient(), "", tmp_path)
    with pytest.raises(ValueError, match="empty ticker"):
        poll_market_once(CountingClient(), "   ", tmp_path)
    assert CountingClient.calls == 0


def test_settle_from_feed_tolerates_null_pnl_return(monkeypatch):
    """Mirrors the live-tracker crash site: a settle attempt returns a
    record whose pnl is None (blocked/merged state); counting it must not
    raise AttributeError."""
    from savehumanity_534a81c9 import pipeline as legacy_pipeline

    class FakeLedger:
        entries: list = []

        def evaluations(self):
            return [{"decision": "TRADE", "pick_id": "p1", "event_label": "H v A"}]

    monkeypatch.setattr(legacy_pipeline, "match_final_row",
                        lambda *a, **k: {"home_team": "H", "away_team": "A",
                                         "home_score": 10, "away_score": 5,
                                         "source_url": "https://example.invalid/final"})
    monkeypatch.setattr(legacy_pipeline, "_settle_record",
                        lambda *a, **k: {"settlement_eligible": True, "pnl": None})
    n = legacy_pipeline.settle_from_feed(FakeLedger(), object(), [])
    assert n == 0  # pnl None is not settled — counted as 0, no crash


# --------------------------------------------------------------------------
# P2: order lifecycle classification
# --------------------------------------------------------------------------

from savehumanity.order_lifecycle import (  # noqa: E402
    confirmed_fill,
    confirmed_filled_contracts,
    order_response_confirms_fill,
)


def _trade(**kw):
    base = {"contracts": 10, "status": "resting", "source": "kalshi_demo",
            "kalshi_order_id": "OID-1"}
    base.update(kw)
    return base


@pytest.mark.parametrize("status", ["resting", "accepted", "pending", "open",
                                    "matched", "placed", "placed_local",
                                    "rejected", "cancelled", "expired", "", None])
def test_unfilled_statuses_have_zero_confirmed_fill(status):
    ev = confirmed_fill(_trade(status=status))
    assert ev.quantity == 0.0
    assert ev.basis.startswith("no_fill_evidence")


@pytest.mark.parametrize("status", ["filled", "executed"])
def test_filled_statuses_infer_full_quantity_labelled(status):
    ev = confirmed_fill(_trade(status=status))
    assert ev.quantity == 10.0
    assert ev.basis == "status_inference_filled"  # labelled inference, not proof


def test_mock_rows_infer_full_but_are_not_actual():
    from savehumanity.order_lifecycle import is_actual_fill_source
    t = _trade(status="placed_local", source="mock_kalshi_demo")
    ev = confirmed_fill(t)
    assert ev.quantity == 10.0 and ev.basis == "mock_legacy_inference"
    assert is_actual_fill_source(t) is False
    assert is_actual_fill_source(_trade()) is True


def test_explicit_and_exchange_fill_evidence_win_over_status():
    ev = confirmed_fill(_trade(status="resting", filled_contracts=4))
    assert ev.quantity == 4.0 and ev.basis == "explicit_fill_evidence"
    fills = [{"order_id": "OID-1", "count_fp": "3.00"},
             {"order_id": "OID-1", "count_fp": "2.00"},
             {"order_id": "OTHER", "count_fp": "99.00"}]
    ev2 = confirmed_fill(_trade(status="cancelled"), fills)
    assert ev2.quantity == 5.0 and ev2.basis == "exchange_fills"
    # clamp: evidence can never exceed ordered contracts
    assert confirmed_filled_contracts(_trade(filled_contracts=999)) == 10.0


def test_order_response_resting_sell_is_not_a_fill():
    resting = {"order": {"order_id": "s1", "status": "resting", "fill_count_fp": "0.00"}}
    ev = order_response_confirms_fill(resting, contracts=10)
    assert ev is not None and ev.quantity == 0.0
    filled = {"order": {"order_id": "s2", "status": "executed", "fill_count_fp": "10.00"}}
    assert order_response_confirms_fill(filled, contracts=10).quantity == 10.0
    partial = {"order": {"order_id": "s3", "status": "executed", "fill_count_fp": "4.00"}}
    assert order_response_confirms_fill(partial, contracts=10).quantity == 4.0
    assert order_response_confirms_fill({}, contracts=10) is None


# --------------------------------------------------------------------------
# P2/P3: settlement + exits against a real (temp) DB
# --------------------------------------------------------------------------

def _db_with_final(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,"
        "q3_home,q4_home,source,verified) VALUES"
        "('G1','NBA','2026-12-26','Away','Home','final',100,110,"
        "25,25,25,25,28,28,27,27,'stats.nba.com',1)")
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,close_time,game_id,market_kind,side_team,line,"
        "source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("T1", "t", "NBA", "NBA", 0.58, 0.62, 0.60, 0.60, 500,
         "2026-12-29T00:00:00Z", "G1", "moneyline", "Home", None,
         "kalshi_demo", 1766793600.0))
    conn.commit()
    return conn


def _insert_trade(conn, *, status, source="kalshi_demo", contracts=10, price=0.50,
                  order_id="OID-T1", ticker="T1"):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"coid-{ticker}-{status}-{source}-{order_id}", ticker, "yes", contracts,
         price, 1.0, "S", status, "test", 1766793600.0, order_id, source))
    conn.commit()
    return cur.lastrowid


def test_resting_trade_never_settles_and_logs_once(tmp_path):
    from savehumanity.settlement import settle_ready_trades
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="resting")
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 0
    settle_ready_trades(conn)  # second cycle: still blocked, not re-logged
    n = conn.execute(
        "SELECT COUNT(*) FROM limitations_log WHERE area='settlement' AND issue LIKE '%no confirmed fill%'"
    ).fetchone()[0]
    assert n == 1
    conn.close()


def test_filled_trade_settles_exactly_once(tmp_path):
    from savehumanity.settlement import settle_ready_trades
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="filled")
    out = settle_ready_trades(conn)
    assert [o["trade_id"] for o in out] == [tid]
    assert out[0]["pnl_usd"] == pytest.approx(10 * (1.0 - 0.50))
    assert settle_ready_trades(conn) == []  # idempotent
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1
    # structural backstop: a second settlement row for the same trade is refused
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
            "VALUES(?,?,?,?,?,?)", (tid, "G1", 0, "dup", "win", 1.0))
        conn.commit()
    conn.close()


def test_partial_fill_settles_only_confirmed_quantity(tmp_path):
    from savehumanity.order_lifecycle import record_fill_evidence
    from savehumanity.settlement import settle_ready_trades
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="resting")  # resting BUT 4/10 confirmed filled
    record_fill_evidence(conn, tid, "OID-T1", filled_contracts=4)
    conn.commit()
    out = settle_ready_trades(conn)
    assert len(out) == 1
    assert out[0]["filled_contracts"] == 4.0
    assert out[0]["pnl_usd"] == pytest.approx(4 * (1.0 - 0.50))  # not 10 contracts
    conn.close()


def test_settlement_fails_closed_on_unreadable_fill_evidence(tmp_path):
    from savehumanity.settlement import settle_ready_trades
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="filled")
    # corrupt the evidence schema: reads raise OperationalError -> block
    conn.execute("DROP TABLE order_fills")
    conn.execute("CREATE TABLE order_fills (bogus TEXT)")
    conn.commit()
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "filled"  # untouched, waiting for readable evidence
    conn.close()


def test_exit_defers_unfilled_in_seed_mode(tmp_path):
    from savehumanity.config import Config
    from savehumanity.exits import apply_exit, evaluate_exit
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="resting")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.50, current_price=0.20, model_prob_now=0.5, cfg=Config())
    assert dec["action"] == "EXIT"
    out = apply_exit(conn, trade, dec, current_held_price=0.20, mode="seed")
    assert out["action"] == "EXIT_DEFERRED_UNFILLED"
    assert conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()[0] == "resting"
    conn.close()


def test_exit_live_resting_sell_response_leaves_trade_open(tmp_path):
    from savehumanity.config import Config
    from savehumanity.exits import apply_exit, evaluate_exit
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="executed")

    class RestingSellClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

        def place_order(self, **kw):
            return {"order": {"order_id": "sell-1", "status": "resting",
                              "fill_count_fp": "0.00"}}

    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.50, current_price=0.20, model_prob_now=0.5, cfg=Config())
    out = apply_exit(conn, trade, dec, current_held_price=0.20,
                     client=RestingSellClient(), mode="live")
    assert out["action"] == "EXIT_DEFERRED_UNFILLED"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "executed" and row["pnl_usd"] is None  # never locally closed
    conn.close()


def test_exit_live_filled_sell_response_closes(tmp_path):
    from savehumanity.config import Config
    from savehumanity.exits import apply_exit, evaluate_exit
    conn = _db_with_final(tmp_path)
    tid = _insert_trade(conn, status="executed")

    class FilledSellClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

        def place_order(self, **kw):
            return {"order": {"order_id": "sell-2", "status": "executed",
                              "fill_count_fp": "10.00"}}

    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.50, current_price=0.20, model_prob_now=0.5, cfg=Config())
    out = apply_exit(conn, trade, dec, current_held_price=0.20,
                     client=FilledSellClient(), mode="live")
    assert out["action"] == "EXIT"
    assert out["realized_pnl_usd"] == pytest.approx((0.20 - 0.50) * 10)
    assert conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()[0] == "closed"
    conn.close()


# --------------------------------------------------------------------------
# P3: fail-closed position protection + checkpoint
# --------------------------------------------------------------------------


def test_position_block_reason_fails_closed_on_db_error():
    from savehumanity.db import connect
    from savehumanity.sports_coverage import position_block_reason
    conn = connect(":memory:")
    # healthy empty DB: nothing held -> no block
    assert position_block_reason(conn, "KXNBAGAME-26DEC31AAAAAA-AAA", "yes") is None
    # unreadable trades table: must BLOCK, not wave through
    conn.execute("DROP TABLE trades")
    reason = position_block_reason(conn, "KXNBAGAME-26DEC31AAAAAA-AAA", "yes")
    assert reason is not None and "FAILED CLOSED" in reason
    conn.close()


def test_checkpoint_db_verified_backup(tmp_path):
    from savehumanity.db import checkpoint_db, connect
    src = tmp_path / "live.db"
    conn = connect(src)
    conn.execute("INSERT INTO meta(key,value) VALUES('k','v')")
    conn.commit()
    conn.close()
    out = checkpoint_db(src, tmp_path / "backups" / "live-backup.db")
    assert out["integrity"] == "ok"
    assert len(out["sha256"]) == 64
    assert out["tables"]["trades"] == 0


# --------------------------------------------------------------------------
# P2: authoritative ROI separation
# --------------------------------------------------------------------------


def test_actual_roi_separates_actual_uncertain_reject_and_counterfactual(tmp_path):
    from savehumanity.actual_roi import compute_actual_roi
    from savehumanity.db import connect
    from savehumanity.order_lifecycle import record_fill_evidence
    db_path = tmp_path / "roi.db"
    conn = connect(db_path)
    # signals: 1 BET (T1), 2 REJECT (T2)
    for sid, tk, dec in [(1, "T1", "BET"), (2, "T2", "REJECT")]:
        conn.execute(
            "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,"
            "market_prob,price_usd,decision) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (sid, 1766793600.0, f"G{sid}", tk, "S", "yes", 0.6, 0.5, 0.50, dec))
    for tk, res in [("T1", "yes"), ("T2", "no")]:
        conn.execute("INSERT INTO market_resolutions(ticker,result) VALUES(?,?)", (tk, res))
    # actual confirmed: BET-linked, filled, settled, pnl +2.00 (10 @ .50 win) -> use stored pnl 2.0.
    # Confirmed = captured exchange fill evidence (order_fills); 'settled'
    # status alone is NOT fill proof (the old settler settled resting rows).
    a = _insert_trade(conn, status="filled", ticker="T1", order_id="OID-A")
    record_fill_evidence(conn, a, "OID-A", filled_contracts=10)
    conn.execute("UPDATE trades SET signal_id=1,status='settled',pnl_usd=2.0 WHERE id=?", (a,))
    # uncertain legacy: closed kalshi_demo, no fill evidence, pnl +5.00 -> excluded
    u = _insert_trade(conn, status="closed", ticker="T9", order_id="OID-U")
    conn.execute("UPDATE trades SET pnl_usd=5.0 WHERE id=?", (u,))
    # REJECT-linked realised: pnl -1.00 -> anomaly, excluded from actual
    r = _insert_trade(conn, status="filled", ticker="T2", order_id="OID-R")
    conn.execute("UPDATE trades SET signal_id=2,status='settled',pnl_usd=-1.0 WHERE id=?", (r,))
    # mock settled: excluded entirely
    m = _insert_trade(conn, status="settled", source="mock_kalshi_demo", ticker="T8", order_id=None)
    conn.execute("UPDATE trades SET pnl_usd=9.0 WHERE id=?", (m,))
    # open resting: unfilled bucket, zero PnL
    _insert_trade(conn, status="resting", ticker="T7", order_id="OID-O")
    conn.commit()
    payload = compute_actual_roi(db_path)
    conn.close()
    assert payload["actual_confirmed"]["n"] == 1
    assert payload["actual_confirmed"]["recorded_pnl_usd"] == pytest.approx(2.0)
    assert payload["actual_uncertain_legacy"]["n"] == 1
    assert payload["actual_uncertain_legacy"]["recorded_pnl_usd_excluded_from_actual"] == pytest.approx(5.0)
    assert payload["anomalies"]["reject_linked_realised"]["n"] == 1
    assert payload["anomalies"]["mock_or_seed_trades_excluded"] == 1
    assert payload["open_unfilled"]["n"] == 1
    assert payload["counterfactual_accepted_BET"]["n_tickers"] == 1
    assert payload["counterfactual_rejected_REJECT"]["n_tickers"] == 1
    assert "NO EVIDENCE" in payload["verdict"]
