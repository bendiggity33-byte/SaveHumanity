"""Regression tests: DB concurrency safety (busy_timeout, immediate_tx).

T-007: The canonical cycle and scheduled writers share the SQLite DB.
Concurrent writers previously could hit SQLITE_BUSY instantly (no busy
timeout) or deadlock on deferred lock upgrade (read-then-write). These
tests pin the corrected contract:

* connect() sets a 30s busy_timeout so a concurrent writer makes reads
  wait instead of failing instantly;
* connect_autocommit() + immediate_tx() provide BEGIN IMMEDIATE
  semantics for new multi-statement write paths (lock acquired upfront);
* immediate_tx rolls back on exception.
"""
from __future__ import annotations

import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from savehumanity.db import (connect, connect_autocommit, immediate_tx,
                             SCHEMA)


class TestConnectBusyTimeout(unittest.TestCase):
    def test_connect_sets_busy_timeout(self):
        with TemporaryDirectory() as td:
            db = Path(td) / "test.db"
            conn = connect(db)
            try:
                # PRAGMA busy_timeout returns the value in ms.
                row = conn.execute("PRAGMA busy_timeout").fetchone()
                self.assertEqual(row[0], 30000)
            finally:
                conn.close()

    def test_connect_autocommit_sets_busy_timeout(self):
        with TemporaryDirectory() as td:
            db = Path(td) / "test.db"
            conn = connect_autocommit(db)
            try:
                row = conn.execute("PRAGMA busy_timeout").fetchone()
                self.assertEqual(row[0], 30000)
                # Autocommit: isolation_level is None.
                self.assertIsNone(conn.isolation_level)
            finally:
                conn.close()


class TestImmediateTx(unittest.TestCase):
    def setUp(self):
        self.td = TemporaryDirectory()
        self.db = Path(self.td.name) / "test.db"
        # Initialize schema.
        conn = connect(self.db)
        conn.close()

    def tearDown(self):
        self.td.cleanup()

    def test_immediate_tx_commits_on_success(self):
        conn = connect_autocommit(self.db)
        try:
            with immediate_tx(conn):
                conn.execute(
                    "INSERT INTO meta(key,value) VALUES('test_key','test_value')")
            row = conn.execute(
                "SELECT value FROM meta WHERE key='test_key'").fetchone()
            self.assertEqual(row[0], "test_value")
        finally:
            conn.close()

    def test_immediate_tx_rolls_back_on_exception(self):
        conn = connect_autocommit(self.db)
        try:
            with self.assertRaises(ValueError):
                with immediate_tx(conn):
                    conn.execute(
                        "INSERT INTO meta(key,value) VALUES('test_key','test_value')")
                    raise ValueError("simulated failure")
            # The insert must NOT have been committed.
            row = conn.execute(
                "SELECT value FROM meta WHERE key='test_key'").fetchone()
            self.assertIsNone(row)
        finally:
            conn.close()

    def test_immediate_tx_serializes_concurrent_writers(self):
        """Two autocommit connections with BEGIN IMMEDIATE serialize.

        The second writer's BEGIN IMMEDIATE blocks until the first
        commits (busy_timeout), then proceeds — no deadlock, no
        SQLITE_BUSY error within the timeout window.
        """
        import threading

        results = []

        def writer(name):
            conn = connect_autocommit(self.db)
            try:
                with immediate_tx(conn):
                    conn.execute(
                        "INSERT INTO meta(key,value) VALUES(?,?)",
                        (f"key_{name}", name))
                results.append(name)
            except Exception as e:
                results.append(f"error: {e}")
            finally:
                conn.close()

        t1 = threading.Thread(target=writer, args=("A",))
        t2 = threading.Thread(target=writer, args=("B",))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        self.assertEqual(sorted(results), ["A", "B"])

        # Both keys must be present.
        conn = connect_autocommit(self.db)
        try:
            rows = conn.execute(
                "SELECT key FROM meta WHERE key LIKE 'key_%' ORDER BY key").fetchall()
            self.assertEqual([r[0] for r in rows], ["key_A", "key_B"])
        finally:
            conn.close()


class TestConnectDefaultIsolation(unittest.TestCase):
    """connect() preserves the default isolation level for backward compat."""

    def test_connect_uses_default_isolation(self):
        with TemporaryDirectory() as td:
            db = Path(td) / "test.db"
            conn = connect(db)
            try:
                # Default isolation_level is "" (deferred), not None.
                self.assertEqual(conn.isolation_level, "")
            finally:
                conn.close()

    def test_connect_still_commits_explicitly(self):
        """Existing code pattern: execute + conn.commit() still works."""
        with TemporaryDirectory() as td:
            db = Path(td) / "test.db"
            conn = connect(db)
            try:
                conn.execute(
                    "INSERT INTO meta(key,value) VALUES('k','v')")
                conn.commit()
                row = conn.execute(
                    "SELECT value FROM meta WHERE key='k'").fetchone()
                self.assertEqual(row[0], "v")
            finally:
                conn.close()


if __name__ == "__main__":
    unittest.main()
