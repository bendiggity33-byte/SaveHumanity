"""Regression tests for the schema v2 migration in savehumanity/db.py.

Each test copies a fresh database into pytest's tmp_path, so the live
data/savehumanity.db is never opened for writing.
"""
import sqlite3

import pytest

from savehumanity import db


V2_SIGNAL_COLS = {"model_prob_independent", "estimator_a", "estimator_b", "market_price_yes",
                  "blend_prob_market_anchored", "prob_schema_version"}
V2_TRADE_COLS = {"canonical_state", "filled_contracts", "remaining_contracts",
                 "avg_fill_price_usd", "fees_usd", "fill_checked_at"}


def _cols(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def _legacy_db(path):
    """A minimal v1-style DB: signals/trades/settlements without v2 columns."""
    c = sqlite3.connect(path)
    c.executescript("""
        CREATE TABLE signals (id INTEGER PRIMARY KEY, model_prob REAL);
        CREATE TABLE trades (id INTEGER PRIMARY KEY, status TEXT);
        CREATE TABLE settlements (id INTEGER PRIMARY KEY AUTOINCREMENT, trade_id INTEGER, game_id TEXT, settled_at REAL, verified_source TEXT, outcome TEXT, pnl_usd REAL);
        CREATE TABLE markets (ticker TEXT);
        CREATE TABLE simulations (id INTEGER PRIMARY KEY);
        CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
    """)
    c.execute("INSERT INTO trades(id,status) VALUES(1,'closed')")
    c.execute("INSERT INTO signals(id,model_prob) VALUES(1,0.61)")
    c.commit()
    c.close()


def test_migration_adds_v2_columns_and_keeps_legacy_rows(tmp_path):
    p = tmp_path / "legacy.db"
    _legacy_db(p)
    conn = db.connect(p)
    assert V2_SIGNAL_COLS <= _cols(conn, "signals")
    assert V2_TRADE_COLS <= _cols(conn, "trades")
    # Legacy row survives untouched; new columns are NULL, not invented.
    row = conn.execute("SELECT model_prob, model_prob_independent FROM signals WHERE id=1").fetchone()
    assert row["model_prob"] == pytest.approx(0.61)
    assert row["model_prob_independent"] is None
    assert conn.execute("SELECT status, canonical_state FROM trades WHERE id=1").fetchone()["canonical_state"] is None
    conn.close()


def test_migration_is_idempotent_and_records_schema_version(tmp_path):
    p = tmp_path / "legacy.db"
    _legacy_db(p)
    db.connect(p).close()
    conn = db.connect(p)  # second run must not raise "duplicate column"
    v = conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0]
    assert v == str(db.SCHEMA_VERSION) == "2"
    conn.close()


def test_order_events_is_append_only(tmp_path):
    conn = db.connect(tmp_path / "fresh.db")
    conn.execute("INSERT INTO order_events(trade_id, ts, source, canonical_state) "
                 "VALUES (1, 1.0, 'test', 'filled')")
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        conn.execute("UPDATE order_events SET canonical_state='settled' WHERE trade_id=1")
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        conn.execute("DELETE FROM order_events WHERE trade_id=1")
    conn.close()


def test_settlement_unique_index_blocks_double_pnl(tmp_path):
    conn = db.connect(tmp_path / "fresh.db")
    conn.execute("INSERT INTO settlements(trade_id, pnl_usd) VALUES (7, 1.0)")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO settlements(trade_id, pnl_usd) VALUES (7, 1.0)")
    conn.close()


def test_migration_tolerates_existing_duplicate_settlements(tmp_path):
    """Pre-existing duplicate settlement rows must not crash connect(); they are left for audit."""
    p = tmp_path / "dup.db"
    _legacy_db(p)
    c = sqlite3.connect(p)
    c.execute("INSERT INTO settlements(trade_id,pnl_usd) VALUES (1,1.0)")
    c.execute("INSERT INTO settlements(trade_id,pnl_usd) VALUES (1,1.0)")
    c.commit()
    c.close()
    conn = db.connect(p)  # must not raise
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=1").fetchone()[0] == 2
    conn.close()
