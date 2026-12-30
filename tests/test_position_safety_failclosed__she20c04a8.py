"""Priority-3 safety regressions (session arena/e20c04a8, 2026-12-30).

Defects pinned:

* ``position_block_reason`` failed OPEN: a DB error (missing table, broken
  connection) returned ``None`` = "not blocked", so the cross-agent
  duplicate/opposing-position guard silently opened exactly when the DB
  was unreadable. It must FAIL CLOSED (return a block reason) on any
  database error; callers treat non-None as "refuse the new order".
* ``ledger.append_entry`` read the chain tip and inserted without holding
  the write lock: two concurrent writers could read the same prev_hash
  and fork the tamper-evident chain. Appends are now serialized with
  BEGIN IMMEDIATE (+ busy_timeout on connect).
* Concurrent settlement of the same trade by two writers must produce
  exactly one settlement (atomic claim) and must not fork the ledger.

No network, no credentials; file-backed tmp DBs only.
"""
from __future__ import annotations

import sqlite3
import threading
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.ledger import append_entry, verify_chain
from savehumanity.settlement import settle_ready_trades
from savehumanity.sports_coverage import position_block_reason

TICKER = "KXNBAGAME-26DEC26CHAATL-CHA"


# ------------------------------------------------------------ fail-closed
def test_position_guard_blocks_when_trades_table_missing(tmp_path):
    conn = dbmod.connect(tmp_path / "p.db")
    conn.execute("DROP TABLE trades")
    conn.commit()
    reason = position_block_reason(conn, TICKER, "yes")
    assert reason is not None and "FAILED CLOSED" in reason
    conn.close()


def test_position_guard_blocks_when_markets_table_missing(tmp_path):
    conn = dbmod.connect(tmp_path / "p.db")
    conn.execute("DROP TABLE markets")
    conn.commit()
    reason = position_block_reason(conn, TICKER, "yes")
    assert reason is not None and "FAILED CLOSED" in reason
    conn.close()


def test_position_guard_blocks_on_closed_connection(tmp_path):
    conn = dbmod.connect(tmp_path / "p.db")
    conn.close()
    reason = position_block_reason(conn, TICKER, "yes")
    assert reason is not None and "FAILED CLOSED" in reason


def test_position_guard_allows_on_clean_empty_db(tmp_path):
    conn = dbmod.connect(tmp_path / "p.db")
    assert position_block_reason(conn, TICKER, "yes") is None
    conn.close()


# ------------------------------------------------------------ uniqueness
def test_client_order_id_unique(tmp_path):
    conn = dbmod.connect(tmp_path / "p.db")
    sql = ("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
           "status,source,placed_at) VALUES('dup-coid','T','yes',1,0.5,"
           "'resting','kalshi_demo',?)")
    conn.execute(sql, (time.time(),))
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, (time.time(),))
        conn.commit()
    conn.rollback()
    conn.close()


# ------------------------------------------------------------ concurrency
def _settle_world(db_path) -> int:
    conn = dbmod.connect(db_path)
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,source,verified) VALUES('G1','NBA','2026-12-26',"
        "'AWY','HOM','final',100,110,'official.nba.com',1)")
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,close_time,game_id,market_kind,side_team,source,"
        "retrieved_at) VALUES('T1','t','NBA','NBA',0.58,0.62,0.60,0.60,1000,"
        "'2026-12-27T00:00:00Z','G1','moneyline','HOM','kalshi_demo',?)",
        (time.time(),))
    conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
        "market_prob,price_usd,decision,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (time.time() - 100, "G1", "T1", "SH-TEST", "yes", 0.7, 0.6, 0.60,
         "BET", time.time() - 100))
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,strategy_id,category,league,status,placed_at,source,"
        "kalshi_order_id,filled_contracts) VALUES(1,'coid-race','T1','yes',10,"
        "0.60,'SH-TEST','NBA','NBA','accepted',?, 'kalshi_demo','KOID-1',10)",
        (time.time() - 50,))
    conn.commit()
    conn.close()
    return cur.lastrowid


def _run_with_locked_retries(fn, attempts=40):
    for i in range(attempts):
        try:
            return fn()
        except sqlite3.OperationalError as e:
            if "locked" not in str(e).lower() or i == attempts - 1:
                raise
            time.sleep(0.05 * (i + 1))


def test_concurrent_settlers_produce_exactly_one_settlement(tmp_path):
    db_path = tmp_path / "race.db"
    tid = _settle_world(db_path)
    results: list[list] = []
    errors: list[BaseException] = []

    def worker():
        try:
            conn = dbmod.connect(db_path)
            try:
                out = _run_with_locked_retries(lambda: settle_ready_trades(conn))
                results.append(out)
            finally:
                conn.close()
        except BaseException as e:  # noqa: BLE001 - collected and asserted
            errors.append(e)

    threads = [threading.Thread(target=worker) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    assert not errors, errors
    total_settled = sum(len(r) for r in results)
    assert total_settled == 1, results
    conn = dbmod.connect(db_path)
    assert conn.execute(
        "SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)
    ).fetchone()[0] == 1
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["status"] == "settled" and row["pnl_usd"] is not None
    assert verify_chain(conn)["ok"]
    conn.close()


def test_concurrent_ledger_appends_do_not_fork_chain(tmp_path):
    db_path = tmp_path / "ledger.db"
    dbmod.connect(db_path).close()
    errors: list[BaseException] = []

    def worker(tag: str):
        try:
            conn = dbmod.connect(db_path)
            try:
                for i in range(25):
                    _run_with_locked_retries(
                        lambda i=i: append_entry(conn, "concurrency_probe",
                                                 {"tag": tag, "i": i}))
            finally:
                conn.close()
        except BaseException as e:  # noqa: BLE001 - collected and asserted
            errors.append(e)

    threads = [threading.Thread(target=worker, args=(f"w{n}",)) for n in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    assert not errors, errors
    conn = dbmod.connect(db_path)
    n = conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
    assert n == 50
    chain = verify_chain(conn)
    assert chain["ok"], chain
    conn.close()
