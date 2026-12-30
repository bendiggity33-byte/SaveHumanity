"""Draw-aware trades<->positions auditor (session arena/473b08cd, #401).

Synthetic-DB tests pinning the #389 defect classes: REJECT-linked trades,
side flips, orphans, stacking vs opposing exposure on binary events, and
the 3-leg '-TIE' soccer rule that NO equivalence may be inferred.
The auditor is read-only and never emits hedge/offset orders.
"""
from savehumanity import db as dbmod
from savehumanity.trade_position_audit__sh473b08cd import (
    audit_db, audit_trades, normalized_winner)


def _db(tmp_path):
    return dbmod.connect(tmp_path / "audit.db")


def _signal(conn, ticker, side="yes", decision="BET"):
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,decision,"
        "created_at) VALUES(0,'G',?,'SH-TEST',?,?,0)", (ticker, side, decision))
    return cur.lastrowid


def _market(conn, ticker, event):
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,source)"
        " VALUES(?,?,?, 'kalshi_demo')", (ticker, event, ticker.split("-")[0]))


def _trade(conn, *, signal_id, ticker, side, status="executed",
           oid="OID-1", units=1.0, strategy="SH-TEST"):
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,status,kalshi_order_id,source) "
        "VALUES(?,?,?,?,10,0.5,?,?,?,?, 'kalshi_demo')",
        (signal_id, f"coid-{ticker}-{side}-{status}-{oid}", ticker, side,
         units, strategy, status, oid))
    return cur.lastrowid


def _codes(result):
    return [(f["level"], f["code"]) for f in result["findings"]]


def test_clean_correlated_trade_has_no_findings(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-AAA", "EV"); _market(conn, "EV-BBB", "EV")
    sid = _signal(conn, "EV-AAA")
    _trade(conn, signal_id=sid, ticker="EV-AAA", side="yes")
    conn.commit()
    r = audit_trades(conn)
    assert r["hedge_orders_emitted"] == 0 and r["orders_emitted"] == 0
    assert r["finding_counts_by_level"].get("ERROR", 0) == 0
    conn.close()


def test_reject_linked_and_side_flipped_trade_flagged(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-AAA", "EV"); _market(conn, "EV-BBB", "EV")
    sid = _signal(conn, "EV-AAA", side="yes", decision="REJECT")
    _trade(conn, signal_id=sid, ticker="EV-AAA", side="no", status="resting")
    conn.commit()
    r = audit_trades(conn)
    assert ("ERROR", "SIGNAL_MISMATCH") in _codes(r)
    f = [x for x in r["findings"] if x["code"] == "SIGNAL_MISMATCH"][0]
    assert f["disposition"] == "REVIEW_ONLY_NO_AUTOMATIC_HEDGE_OR_CANCEL"
    conn.close()


def test_closed_reject_linked_trade_downgraded_to_warn(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-AAA", "EV"); _market(conn, "EV-BBB", "EV")
    sid = _signal(conn, "EV-AAA", decision="REJECT")
    _trade(conn, signal_id=sid, ticker="EV-AAA", side="yes", status="closed")
    conn.commit()
    codes = _codes(audit_trades(conn))
    assert ("WARN", "SIGNAL_MISMATCH") in codes
    assert ("ERROR", "SIGNAL_MISMATCH") not in codes
    conn.close()


def test_orphan_and_unconfirmed_trades_flagged(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-AAA", "EV"); _market(conn, "EV-BBB", "EV")
    _trade(conn, signal_id=None, ticker="EV-AAA", side="yes", oid="OID-9")
    sid = _signal(conn, "EV-BBB")
    _trade(conn, signal_id=sid, ticker="EV-BBB", side="yes",
           status="resting", oid=None)
    conn.commit()
    codes = _codes(audit_trades(conn))
    assert ("ERROR", "ORPHAN_TRADE") in codes
    assert ("WARN", "UNCONFIRMED_EXCHANGE_ORDER") in codes
    conn.close()


def test_binary_opposing_exposure_is_hedge_review_not_hedged(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-LAC", "EV"); _market(conn, "EV-IND", "EV")
    s1 = _signal(conn, "EV-LAC")
    _trade(conn, signal_id=s1, ticker="EV-LAC", side="yes", oid="OID-1")
    s2 = _signal(conn, "EV-IND")
    _trade(conn, signal_id=s2, ticker="EV-IND", side="yes",
           status="resting", oid="OID-2")
    conn.commit()
    r = audit_trades(conn)
    assert ("ERROR", "HEDGE_OPPOSITE_REVIEW") in _codes(r)
    assert r["hedge_orders_emitted"] == 0
    conn.close()


def test_binary_no_a_equals_yes_b_stacking_is_duplicate(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-LAC", "EV"); _market(conn, "EV-IND", "EV")
    s1 = _signal(conn, "EV-LAC")
    _trade(conn, signal_id=s1, ticker="EV-LAC", side="yes", oid="OID-1")
    s2 = _signal(conn, "EV-IND", side="no")
    _trade(conn, signal_id=s2, ticker="EV-IND", side="no",
           status="resting", oid="OID-2")  # NO-IND == YES-LAC economically
    conn.commit()
    codes = _codes(audit_trades(conn))
    assert ("WARN", "DUPLICATE_EXPOSURE") in codes
    assert ("ERROR", "HEDGE_OPPOSITE_REVIEW") not in codes
    conn.close()


def test_same_ticker_yes_and_no_is_exact_complement(tmp_path):
    conn = _db(tmp_path)
    _market(conn, "EV-LAC", "EV"); _market(conn, "EV-IND", "EV")
    s1 = _signal(conn, "EV-LAC")
    _trade(conn, signal_id=s1, ticker="EV-LAC", side="yes", oid="OID-1")
    s2 = _signal(conn, "EV-LAC", side="no")
    _trade(conn, signal_id=s2, ticker="EV-LAC", side="no",
           status="resting", oid="OID-2")
    conn.commit()
    assert ("ERROR", "SAME_TICKER_OPPOSITE_SIDE") in _codes(audit_trades(conn))
    conn.close()


def test_three_way_tie_event_gets_no_inferred_equivalence(tmp_path):
    conn = _db(tmp_path)
    for tk in ("SOCCER-HOME", "SOCCER-TIE", "SOCCER-AWAY"):
        _market(conn, tk, "SOCCER")
    s1 = _signal(conn, "SOCCER-HOME")
    _trade(conn, signal_id=s1, ticker="SOCCER-HOME", side="yes", oid="OID-1")
    s2 = _signal(conn, "SOCCER-AWAY", side="no")
    # NO-AWAY pays on home-win OR draw — it is NOT "the same bet" as
    # YES-HOME, and NOT a proven hedge either. Stack, review only.
    _trade(conn, signal_id=s2, ticker="SOCCER-AWAY", side="no",
           status="resting", oid="OID-2")
    conn.commit()
    codes = _codes(audit_trades(conn))
    assert ("WARN", "EVENT_STACK_NONBINARY") in codes
    assert ("ERROR", "HEDGE_OPPOSITE_REVIEW") not in codes
    assert ("WARN", "DUPLICATE_EXPOSURE") not in codes
    # pure helper pins the same rule:
    assert normalized_winner(
        "SOCCER-AWAY", "no",
        ["SOCCER-HOME", "SOCCER-TIE", "SOCCER-AWAY"]) is None
    assert normalized_winner(
        "EV-IND", "no", ["EV-LAC", "EV-IND"]) == "LAC"
    conn.close()


def test_audit_db_opens_readonly(tmp_path):
    path = tmp_path / "ro.db"
    conn = dbmod.connect(path)
    _market(conn, "EV-AAA", "EV"); _market(conn, "EV-BBB", "EV")
    sid = _signal(conn, "EV-AAA")
    _trade(conn, signal_id=sid, ticker="EV-AAA", side="yes")
    conn.commit(); conn.close()
    r = audit_db(path)
    assert r["trades_total"] == 1
    # read-only handle refuses writes at the sqlite layer:
    import pytest
    ro = dbmod.connect_readonly(path)
    with pytest.raises(Exception):
        ro.execute("DELETE FROM trades")
    ro.close()
