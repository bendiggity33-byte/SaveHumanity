"""Fail-closed order preflight — Priority 3 test matrix (session arena/d814528d).

The directive is explicit: database errors, missing tables, unknown events and
incomplete exposure information must BLOCK new orders, and every
position-protection check must fail closed. This file tries to break the gate:

* database failures (missing table, closed connection, locked/broken schema);
* missing and non-BET signals, REJECT-linked signals;
* duplicate, opposing and event-correlated positions;
* unknown submission states (timeouts) and duplicate client order ids;
* unknown exposure / unknown bankroll / missing cap;
* concurrent submissions — two writers racing the same order.
"""
from __future__ import annotations

import sqlite3
import threading

import pytest

from savehumanity import db as dbmod
from savehumanity.order_safety import (OrderBlocked, _event_base, evaluate_preflight,
                                       preflight)


# ---------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------
@pytest.fixture()
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "safety.db")
    c.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source)"
              " VALUES('G1','NBA','2026-12-26','AWY','HOM','scheduled','x')")
    c.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
              "last_price,open_interest,close_time,game_id,event_ticker,market_kind,"
              "side_team,source,retrieved_at) VALUES"
              "('KXNBAGAME-26DEC26HOM', 't','NBA','NBA',0.45,0.50,0.475,0.47,500,"
              "'2026-12-27T00:00:00Z','G1','KXNBAGAME-26DEC26','moneyline','HOM','kalshi_demo',0)")
    c.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
              "last_price,open_interest,close_time,game_id,event_ticker,market_kind,"
              "side_team,source,retrieved_at) VALUES"
              "('KXNBAGAME-27DEC26HOM', 't','NBA','NBA',0.45,0.50,0.475,0.47,500,"
              "'2026-12-28T00:00:00Z','G2','KXNBAGAME-27DEC26','moneyline','HOM','kalshi_demo',0)")
    c.commit()
    yield c
    c.close()


def _signal(conn, decision="BET", ticker="KXNBAGAME-26DEC26HOM"):
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
        "price_usd,ev_per_contract,units,decision,created_at) "
        "VALUES(1,'G1',?,'S','yes',0.6,0.5,0.5,0.05,1,?,1)", (ticker, decision))
    conn.commit()
    return cur.lastrowid


def _open_trade(conn, ticker, side="yes", status="resting", coid=None):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,placed_at,kalshi_order_id,source) VALUES(?,?,?,10,0.5,1,'S',?,1,'oid','kalshi_demo')",
        (coid, ticker, side, status))
    conn.commit()
    return cur.lastrowid


def _pf(conn, ticker="KXNBAGAME-26DEC26HOM", **kw):
    args = dict(ticker=ticker, side="yes", contracts=5, signal_id=None,
                cost_usd=2.5, bankroll_usd=1000.0, max_open_exposure_fraction=0.2)
    args.update(kw)
    return preflight(conn, **args)


# ---------------------------------------------------------------------------
# database health: fail closed
# ---------------------------------------------------------------------------
def test_missing_tables_block_everything():
    bare = sqlite3.connect(":memory:")
    decision = preflight(bare, ticker="KXNBAGAME-26DEC26HOM", contracts=1,
                         signal_id=1, cost_usd=1, bankroll_usd=1000,
                         max_open_exposure_fraction=0.2)
    assert decision.allowed is False and decision.code == "db_missing_tables"
    bare.close()


def test_closed_connection_blocks_instead_of_allowing(conn):
    sid = _signal(conn)
    conn.close()
    decision = preflight(conn, ticker="KXNBAGAME-26DEC26HOM", contracts=1,
                         signal_id=sid, cost_usd=1, bankroll_usd=1000,
                         max_open_exposure_fraction=0.2)
    assert decision.allowed is False
    assert decision.code in ("db_error", "db_missing_tables")


def test_db_error_input_blocks():
    d = evaluate_preflight(ticker="T", side="yes", contracts=1, signal=None,
                           signal_id=1, client_order_id=None, open_trades=None,
                           event_key=None, open_exposure_usd=None, new_cost_usd=None,
                           bankroll_usd=1000, max_open_exposure_fraction=0.2,
                           db_error="disk I/O error")
    assert d.code == "db_error" and not d.allowed


# ---------------------------------------------------------------------------
# signal eligibility: BET only
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("decision,code", [("REJECT", "signal_not_bet"),
                                           ("SKIP", "signal_not_bet"),
                                           ("", "signal_not_bet")])
def test_only_bet_signals_may_be_ordered(conn, decision, code):
    sid = _signal(conn, decision=decision)
    d = _pf(conn, signal_id=sid)
    assert d.allowed is False and d.code == code


def test_missing_signal_row_blocks(conn):
    d = _pf(conn, signal_id=999999)
    assert d.allowed is False and d.code == "signal_missing"


def test_order_without_signal_link_blocks(conn):
    d = _pf(conn, signal_id=None)
    assert d.allowed is False and d.code == "no_signal_link"


# ---------------------------------------------------------------------------
# positions: duplicates, opposing, event correlation
# ---------------------------------------------------------------------------
def test_duplicate_position_blocks(conn):
    sid = _signal(conn)
    _open_trade(conn, "KXNBAGAME-26DEC26HOM", "yes")
    d = _pf(conn, signal_id=sid)
    assert d.allowed is False and d.code == "duplicate_position"


def test_opposing_position_blocks(conn):
    sid = _signal(conn)
    _open_trade(conn, "KXNBAGAME-26DEC26HOM", "no")
    d = _pf(conn, signal_id=sid)
    assert d.allowed is False and d.code == "opposing_position"


def test_other_leg_of_same_event_blocks(conn):
    """The other leg of the same event must also block (no hedging/doubling)."""
    sid = _signal(conn)
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,last_price,"
        "open_interest,close_time,game_id,event_ticker,market_kind,side_team,source,retrieved_at)"
        " VALUES('KXNBAGAME-26DEC26AWY','t','NBA','NBA',0.45,0.50,0.475,0.47,500,"
        "'2026-12-27T00:00:00Z','G1','KXNBAGAME-26DEC26','moneyline','AWY','kalshi_demo',0)")
    conn.commit()
    _open_trade(conn, "KXNBAGAME-26DEC26AWY", "yes")
    d = _pf(conn, signal_id=sid)
    assert d.allowed is False and d.code == "event_already_open"


def test_closed_position_does_not_block(conn):
    sid = _signal(conn)
    _open_trade(conn, "KXNBAGAME-26DEC26HOM", "yes", status="settled")
    d = _pf(conn, signal_id=sid)
    assert d.allowed is True, d.reason


# ---------------------------------------------------------------------------
# unknown submission states and idempotency
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("status", ["unknown", "submitted_unknown", "submission_timeout"])
def test_unresolved_submission_state_blocks(conn, status):
    sid = _signal(conn)
    _open_trade(conn, "KXNBAGAME-26DEC26HOM", "yes", status=status)
    d = _pf(conn, signal_id=sid)
    assert d.allowed is False and d.code == "unresolved_submission"


def test_duplicate_client_order_id_blocks(conn):
    sid = _signal(conn)
    _open_trade(conn, "KXNBAGAME-27DEC26HOM", "yes", status="settled", coid="coid-1")
    d = _pf(conn, signal_id=sid, client_order_id="coid-1")
    assert d.allowed is False and d.code == "duplicate_order"


# ---------------------------------------------------------------------------
# exposure knowledge
# ---------------------------------------------------------------------------
def test_unknown_exposure_blocks():
    d = evaluate_preflight(ticker="T-1", side="yes", contracts=1, signal={"decision": "BET"},
                           signal_id=1, client_order_id=None, open_trades=[],
                           event_key="T-1", open_exposure_usd=None, new_cost_usd=1.0,
                           bankroll_usd=1000, max_open_exposure_fraction=0.2)
    assert d.allowed is False and d.code == "unknown_exposure"


def test_unknown_event_blocks():
    d = evaluate_preflight(ticker="NODASH", side="yes", contracts=1,
                           signal={"decision": "BET"}, signal_id=1, client_order_id=None,
                           open_trades=[], event_key=None, open_exposure_usd=0.0,
                           new_cost_usd=1.0, bankroll_usd=1000,
                           max_open_exposure_fraction=0.2)
    assert d.allowed is False and d.code == "unknown_event"


def test_exposure_cap_blocks_and_permits_within_cap():
    base = dict(ticker="T-1", side="yes", contracts=1, signal={"decision": "BET"},
                signal_id=1, client_order_id=None, open_trades=[], event_key="T-1",
                bankroll_usd=1000, max_open_exposure_fraction=0.2)
    assert evaluate_preflight(open_exposure_usd=190.0, new_cost_usd=2.0, **base).allowed
    over = evaluate_preflight(open_exposure_usd=199.0, new_cost_usd=10.0, **base)
    assert over.allowed is False and over.code == "exposure_cap"


@pytest.mark.parametrize("bankroll,cap,code", [(0.0, 0.2, "unknown_bankroll"),
                                               (1000.0, None, "unknown_exposure_cap")])
def test_unknown_bankroll_or_cap_blocks(bankroll, cap, code):
    d = evaluate_preflight(ticker="T-1", side="yes", contracts=1,
                           signal={"decision": "BET"}, signal_id=1, client_order_id=None,
                           open_trades=[], event_key="T-1", open_exposure_usd=0.0,
                           new_cost_usd=1.0, bankroll_usd=bankroll,
                           max_open_exposure_fraction=cap)
    assert d.allowed is False and d.code == code


# ---------------------------------------------------------------------------
# raise mode + event identity
# ---------------------------------------------------------------------------
def test_raise_on_block_raises_typed_error(conn):
    with pytest.raises(OrderBlocked) as exc:
        preflight(conn, ticker="KXNBAGAME-26DEC26HOM", side="yes", contracts=1,
                  signal_id=None, cost_usd=1, bankroll_usd=1000,
                  max_open_exposure_fraction=0.2, raise_on_block=True)
    assert exc.value.code == "no_signal_link"


@pytest.mark.parametrize("ticker,expected", [
    # leg suffix -> event key
    ("KXNBAGAME-26DEC29MIADAL-MIA", "KXNBAGAME-26DEC29MIADAL"),
    ("KXHIGHNY-26DEC26-T45", "KXHIGHNY-26DEC26"),
    # no leg suffix: the market ticker IS its own event identity
    ("KXNBAGAME-26DEC26HOM", "KXNBAGAME-26DEC26HOM"),
    # not a usable identity -> caller blocks
    ("NODASH", None),
    ("SERIES-NOTADATE", None),
    ("", None),
    (None, None),
])
def test_event_base(ticker, expected):
    assert _event_base(ticker) == expected


# ---------------------------------------------------------------------------
# concurrency: two writers, one order
# ---------------------------------------------------------------------------
def test_concurrent_submissions_only_one_wins(tmp_path):
    """Two threads preflight the SAME deterministic order; exactly one may pass.

    The gate is read-only, so the serialisation comes from the caller's atomic
    insert on ``client_order_id`` (UNIQUE). This test asserts the combination:
    the preflight agrees for both when the row is absent, and the database
    accepts exactly one insert.
    """
    path = tmp_path / "race.db"
    setup = dbmod.connect(path)
    setup.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source)"
                  " VALUES('G1','NBA','2026-12-26','AWY','HOM','scheduled','x')")
    setup.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
                  "last_price,open_interest,close_time,game_id,event_ticker,market_kind,"
                  "side_team,source,retrieved_at) VALUES('KXNBAGAME-26DEC26HOM','t','NBA','NBA',"
                  "0.45,0.50,0.475,0.47,500,'2026-12-27T00:00:00Z','G1','KXNBAGAME-26DEC26',"
                  "'moneyline','HOM','kalshi_demo',0)")
    cur = setup.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
                        "market_prob,price_usd,ev_per_contract,units,decision,created_at)"
                        " VALUES(1,'G1','KXNBAGAME-26DEC26HOM','S','yes',0.6,0.5,0.5,0.05,1,"
                        "'BET',1)")
    sid = cur.lastrowid
    setup.commit()
    setup.close()

    results, errors = [], []

    def worker():
        c = sqlite3.connect(str(path), timeout=10, isolation_level=None)
        c.row_factory = sqlite3.Row
        try:
            d = preflight(c, ticker="KXNBAGAME-26DEC26HOM", side="yes", contracts=5,
                          signal_id=sid, client_order_id="race-coid", cost_usd=2.5,
                          bankroll_usd=1000.0, max_open_exposure_fraction=0.2)
            if not d.allowed:
                results.append("blocked:" + d.code)
                return
            try:
                c.execute("BEGIN IMMEDIATE")
                c.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
                          "units,strategy_id,status,placed_at,source) VALUES"
                          "('race-coid','KXNBAGAME-26DEC26HOM','yes',5,0.5,1,'S','resting',1,"
                          "'kalshi_demo')")
                c.execute("COMMIT")
                results.append("inserted")
            except sqlite3.IntegrityError:
                c.execute("ROLLBACK")
                results.append("duplicate_rejected")
        except Exception as exc:  # pragma: no cover - surfaced via assertion below
            errors.append(repr(exc))
        finally:
            c.close()

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    check = sqlite3.connect(str(path))
    try:
        n = check.execute("SELECT COUNT(*) FROM trades WHERE client_order_id='race-coid'").fetchone()[0]
    finally:
        check.close()
    assert errors == []
    assert n == 1, f"exactly one order must exist, got {n} ({results})"
    assert "inserted" in results
