"""Schema v2 migration (arena/0b42067a, Priorities 1+2).

A pre-v2 DB must open cleanly: v2 columns are added, simulations
aliases are backfilled from the honestly-labelled legacy columns,
legacy signals keep NULL basis (= unknown, never relabelled), and a
legacy DB with duplicate settlement rows still opens (the unique
index is created only when it can be; reconcile reports the dupes).
"""
import sqlite3

from savehumanity import db as dbmod


def _v1_db(path):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE simulations (
          id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL,
          estimator_a_home_win REAL, estimator_b_home_win REAL,
          disagreement REAL, blended_home_win REAL, market_home_win REAL,
          final_home_win REAL, n_sims INTEGER, inj_swing REAL, notes TEXT);
        CREATE TABLE signals (
          id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT,
          ticker TEXT, strategy_id TEXT, side TEXT, model_prob REAL,
          market_prob REAL, price_usd REAL, ev_per_contract REAL,
          units INTEGER, decision TEXT NOT NULL, decision_reason TEXT,
          created_at REAL);
        CREATE TABLE trades (
          id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, side TEXT,
          contracts INTEGER, price_usd REAL, status TEXT, pnl_usd REAL,
          kalshi_order_id TEXT, client_order_id TEXT);
        CREATE TABLE settlements (
          id INTEGER PRIMARY KEY AUTOINCREMENT, trade_id INTEGER,
          game_id TEXT, settled_at REAL, verified_source TEXT,
          outcome TEXT, pnl_usd REAL);
        """
    )
    conn.execute("INSERT INTO simulations (game_id, blended_home_win,"
                 " final_home_win) VALUES ('G1', 0.70, 0.63)")
    conn.execute("INSERT INTO signals (ts, game_id, ticker, side,"
                 " model_prob, market_prob, price_usd, decision)"
                 " VALUES (1.0,'G1','TK','yes',0.66,0.60,0.60,'BET')")
    conn.execute("INSERT INTO trades (ticker, client_order_id) VALUES"
                 " ('TK','c1')")
    # Legacy duplicate settlement rows for trade 999 (index must not
    # be created over them, and connect() must not crash).
    conn.execute("INSERT INTO settlements (trade_id, pnl_usd) VALUES (999, 1.0)")
    conn.execute("INSERT INTO settlements (trade_id, pnl_usd) VALUES (999, 1.0)")
    conn.commit()
    conn.close()


def test_v1_db_migrates_with_honest_labelling(tmp_path):
    path = str(tmp_path / "v1.db")
    _v1_db(path)
    conn = dbmod.connect(path)  # runs SCHEMA + _migrate
    sim_cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    assert {"independent_model_home_win",
            "market_anchored_home_win"} <= sim_cols
    sim = conn.execute("SELECT independent_model_home_win,"
                       " market_anchored_home_win FROM simulations").fetchone()
    assert sim["independent_model_home_win"] == 0.70   # = old blended (pre-market)
    assert sim["market_anchored_home_win"] == 0.63     # = old final (anchored)
    sig_cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    assert {"independent_model_prob", "probability_basis"} <= sig_cols
    sig = conn.execute("SELECT independent_model_prob, probability_basis"
                       " FROM signals").fetchone()
    # Legacy signals are NEVER relabelled: unknown basis stays NULL.
    assert sig["independent_model_prob"] is None
    assert sig["probability_basis"] is None
    trade_cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    assert {"filled_contracts", "gross_pnl_usd", "fees_usd",
            "fill_evidence"} <= trade_cols
    # Duplicate legacy settlements did not block opening the DB.
    assert conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 2
    conn.close()


def test_unique_settlement_index_created_once_duplicates_removed(tmp_path):
    path = str(tmp_path / "v1.db")
    _v1_db(path)
    conn = dbmod.connect(path)
    conn.execute("DELETE FROM settlements WHERE id = (SELECT MAX(id) FROM settlements)")
    conn.commit()
    conn.close()
    conn = dbmod.connect(path)  # idempotent re-migration creates the index
    idx = conn.execute("SELECT name FROM sqlite_master WHERE type='index'"
                       " AND name='idx_settlements_trade_unique'").fetchone()
    assert idx is not None
    conn.close()


def test_fresh_db_is_v2_and_migration_idempotent(tmp_path):
    path = str(tmp_path / "fresh.db")
    c1 = dbmod.connect(path)
    v = c1.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
    assert v["value"] == str(dbmod.SCHEMA_VERSION) == "2"
    c1.close()
    c2 = dbmod.connect(path)  # second open: no errors, version stable
    assert c2.execute("SELECT value FROM meta WHERE key='schema_version'"
                      ).fetchone()["value"] == "2"
    c2.close()
