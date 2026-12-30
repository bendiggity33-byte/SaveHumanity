"""Isolated regressions (session b682dfa8, claim #377): event-direction
duplicate/hedge guard + trades↔positions correlation audit.

Reproduces the tracked-DB evidence of 2026-12-29: event
KXNBAGAME-26DEC29MIADAL stacked YES-MIA + YES-MIA + NO-DAL because the
duplicate check was keyed on client_order_id (strategy+ticker+side) only.
NO-DAL ≡ YES-MIA directionally; YES-A + YES-B would be a true hedge.

Offline only: synthetic sqlite DBs + mock transport. No network, no orders
to Kalshi, no writes to the tracked DB.
"""
from __future__ import annotations

import pytest

from savehumanity import db as dbmod
from savehumanity import pipeline
from savehumanity.config import Config
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.position_guard_b682dfa8 import (
    audit_trades, classify_candidate, event_direction_blocked)

EV = "KXNBAGAME-26DEC29MIADAL"
MIA = "KXNBAGAME-26DEC29MIADAL-MIA"
DAL = "KXNBAGAME-26DEC29MIADAL-DAL"


def _market(conn, ticker, event=EV):
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league) "
        "VALUES(?,?,?,?,?,?)", (ticker, event, "KXNBAGAME", ticker, "NBA", "NBA"))
    conn.commit()


def _signal(conn, ticker, side="yes", decision="BET", units=0.5, strategy_id="S1"):
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
        "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
        "created_at) VALUES(1,'G',?,'S1',?,?,?,0.5,0.1,?,?,'fixture',1)"
        .replace("'S1'", f"'{strategy_id}'"),
        (ticker, side, 0.7, 0.5, units, decision))
    conn.commit()
    return cur.lastrowid


def _trade(conn, signal_id, ticker, side="yes", status="executed", units=0.5,
           strategy_id="S1", source="kalshi_demo", order_id="OID-1"):
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,category,league,status,placed_at,"
        "kalshi_order_id,source) VALUES(?,?,?,?,10,0.5,?,?,?,?,?,1,?,?)",
        (signal_id, f"cid-{ticker}-{side}-{signal_id}-{status}-{order_id}",
         ticker, side, units, strategy_id, "NBA", "NBA", status, order_id, source))
    conn.commit()
    return cur.lastrowid


@pytest.fixture()
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "guard.db")
    _market(c, MIA)
    _market(c, DAL)
    yield c
    c.close()


# ---------------------------------------------------------- classification
def test_no_open_position_is_clear(conn):
    r = classify_candidate(conn, EV, MIA, "yes")
    assert r["blocked"] is False and r["verdict"] == "CLEAR"


def test_yes_a_open_blocks_no_b_as_same_direction(conn):
    sid = _signal(conn, MIA)
    _trade(conn, sid, MIA, "yes")
    r = classify_candidate(conn, EV, DAL, "no")  # NO-DAL ≡ YES-MIA
    assert r["blocked"] is True
    assert r["verdict"] == "DUPLICATE_SAME_DIRECTION"


def test_yes_a_open_blocks_yes_b_as_hedge(conn):
    sid = _signal(conn, MIA)
    _trade(conn, sid, MIA, "yes")
    r = classify_candidate(conn, EV, DAL, "yes")  # both teams covered = hedge
    assert r["blocked"] is True
    assert r["verdict"] == "HEDGE_OPPOSITE"


def test_same_ticker_same_and_opposite_side_blocked(conn):
    sid = _signal(conn, MIA)
    _trade(conn, sid, MIA, "yes")
    assert classify_candidate(conn, EV, MIA, "yes")["verdict"] == "DUPLICATE_SAME_DIRECTION"
    assert classify_candidate(conn, EV, MIA, "no")["verdict"] == "HEDGE_OPPOSITE"


def test_nonbinary_event_blocks_any_second_position(conn, tmp_path):
    c = dbmod.connect(tmp_path / "nb.db")
    for t in ("KXEPLGAME-26DEC28ARSCHE-ARS", "KXEPLGAME-26DEC28ARSCHE-CHE",
              "KXEPLGAME-26DEC28ARSCHE-DRAW"):
        _market(c, t, event="KXEPLGAME-26DEC28ARSCHE")
    sid = _signal(c, "KXEPLGAME-26DEC28ARSCHE-ARS")
    _trade(c, sid, "KXEPLGAME-26DEC28ARSCHE-ARS", "yes")
    r = classify_candidate(c, "KXEPLGAME-26DEC28ARSCHE",
                           "KXEPLGAME-26DEC28ARSCHE-DRAW", "yes")
    assert r["blocked"] is True and r["verdict"] == "EVENT_OCCUPIED_NONBINARY"
    c.close()


def test_unknown_ticker_is_not_blocked_by_guard(conn):
    # Seed flows without a stored market row: client_order_id check still applies.
    assert event_direction_blocked(conn, "KXUNKNOWN-1", "yes") is False


# ------------------------------------------------------------------- audit
def test_audit_clean_db_has_no_error_or_warn(conn):
    sid = _signal(conn, MIA)
    _trade(conn, sid, MIA, "yes")
    rep = audit_trades(conn)
    assert not rep["finding_counts_by_level"].get("ERROR")
    assert not rep["finding_counts_by_level"].get("WARN")


def test_audit_flags_mia_style_stacking_and_reject_mismatch(conn):
    sid_ok = _signal(conn, MIA, "yes", "BET", 0.5)
    _trade(conn, sid_ok, MIA, "yes", "executed", 0.5)
    # Parallel-cycle pattern from the real DB: REJECT signal, flipped side.
    sid_bad = _signal(conn, DAL, "yes", "REJECT", 0.0, strategy_id="OTHER")
    _trade(conn, sid_bad, DAL, "no", "resting", 0.25,
           strategy_id="OTHER", order_id="OID-2")
    rep = audit_trades(conn)
    codes = {(f["level"], f["code"]) for f in rep["findings"]}
    assert ("ERROR", "SIGNAL_MISMATCH") in codes
    assert ("WARN", "DUPLICATE_EXPOSURE") in codes  # YES-MIA + NO-DAL same direction
    assert ("ERROR", "HEDGE_PAIR") not in codes     # same direction is not a hedge


def test_audit_flags_true_hedge_pair(conn):
    s1 = _signal(conn, MIA)
    _trade(conn, s1, MIA, "yes", order_id="H1")
    s2 = _signal(conn, DAL)
    _trade(conn, s2, DAL, "yes", order_id="H2")
    codes = {(f["level"], f["code"]) for f in audit_trades(conn)["findings"]}
    assert ("ERROR", "HEDGE_PAIR") in codes


def test_audit_flags_orphan_trade(conn):
    _trade(conn, 999999, MIA, "yes")  # signal does not exist
    codes = {(f["level"], f["code"]) for f in audit_trades(conn)["findings"]}
    assert ("ERROR", "ORPHAN_TRADE") in codes


def test_audit_bet_without_trade_is_info_only(conn):
    _signal(conn, MIA)  # BET, order never placed (failed attempt pattern)
    rep = audit_trades(conn)
    assert rep["finding_counts_by_level"].get("INFO", 0) == 1
    assert not rep["finding_counts_by_level"].get("ERROR")
    assert not rep["finding_counts_by_level"].get("WARN")


# ------------------------------------------------------- pipeline wiring
def _emit(conn, client, summary, ticker, side, gid):
    pipeline._emit_signal(
        conn, Config(),
        game={"game_id": gid, "league": "NBA", "home_team": "H", "away_team": "A"},
        ticker=ticker, strategy_id="SH-TEST-B682DF8", side=side, p_final=0.70,
        market_p=0.50, price=0.50, disagreement=0.01, luck_z=0.0, n_sims=10000,
        mc_stderr=0.001, injury_swing=0.0, relied_out=False, spread=0.02,
        open_interest=1000, freshness={}, provenance_ok=True,
        kalshi_client=client, summary=summary, mode="live", sim={})


def test_pipeline_guard_blocks_equivalent_second_order(conn, monkeypatch):
    dup_seen: list[bool] = []

    def fake_gates(**kw):
        dup_seen.append(bool(kw.get("duplicate_open_order")))
        return [{"gate_name": f"G{i:02d}", "passed": not kw.get("duplicate_open_order"),
                 "value": None, "detail": "fixture"} for i in range(10)]

    def fake_decision(gates, cfg):
        ok = all(g["passed"] for g in gates)
        return {"decision": "BET" if ok else "REJECT", "n_pass": 10 if ok else 9,
                "reason": "fixture"}

    monkeypatch.setattr(pipeline, "evaluate_gates", fake_gates)
    monkeypatch.setattr(pipeline, "decision_from_gates", fake_decision)

    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "mode": "live"}

    _emit(conn, client, summary, MIA, "yes", "G-MIA-1")
    assert dup_seen[-1] is False
    assert summary["bets"] == 1

    posts_before = sum(1 for c in transport.calls if c[0] == "POST")
    _emit(conn, client, summary, DAL, "no", "G-MIA-2")  # NO-DAL ≡ YES-MIA
    assert dup_seen[-1] is True, "event-direction guard must feed duplicate_open_order"
    assert sum(1 for c in transport.calls if c[0] == "POST") == posts_before
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 1
