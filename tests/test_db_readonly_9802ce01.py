"""Tests for the central read-only DB opener and content-hash helpers.

Session arena/9802ce01-savehumanity. Research/audit passes are expected to
prove they cannot mutate evidence: ``db.connect_readonly`` must open SQLite
with ``mode=ro``, refuse a missing file rather than creating an empty DB, and
survive mundane-but-hostile path characters in the SQLite URI.
"""
from __future__ import annotations

import hashlib
import sqlite3

import pytest

from savehumanity import db
from savehumanity.deep_analysis import connect_ro


def _seed_db(path):
    conn = db.connect(path)
    conn.execute(
        "INSERT INTO meta(key, value) VALUES('session', '9802ce01')"
    )
    conn.commit()
    conn.close()
    return path


def test_connect_readonly_reads_existing_db(tmp_path):
    path = _seed_db(tmp_path / "store.db")

    conn = db.connect_readonly(path)
    try:
        rows = db.rows(conn, "SELECT value FROM meta WHERE key='session'")
    finally:
        conn.close()

    assert rows == [{"value": "9802ce01"}]


def test_connect_readonly_rejects_writes_at_sqlite_layer(tmp_path):
    path = _seed_db(tmp_path / "store.db")
    conn = db.connect_readonly(path)
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute(
                "INSERT INTO meta(key, value) VALUES('mutation', 'nope')"
            )
    finally:
        conn.close()

    check = db.connect(path)
    try:
        assert db.rows(check, "SELECT key FROM meta WHERE key='mutation'") == []
    finally:
        check.close()


def test_connect_readonly_missing_file_is_not_created(tmp_path):
    missing = tmp_path / "does-not-exist.db"

    with pytest.raises(FileNotFoundError, match="does not exist"):
        db.connect_readonly(missing)

    assert not missing.exists()


def test_connect_readonly_handles_spaces_hash_and_question_mark(tmp_path):
    path = _seed_db(tmp_path / "store #1?.db")

    conn = db.connect_readonly(path)
    try:
        assert conn.execute("SELECT 1").fetchone()[0] == 1
    finally:
        conn.close()


def test_deep_analysis_connect_ro_delegates_to_readonly_helper(tmp_path):
    path = _seed_db(tmp_path / "store.db")

    conn = connect_ro(path)
    try:
        assert conn.execute("SELECT COUNT(*) FROM meta").fetchone()[0] >= 1
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM meta")
    finally:
        conn.close()


def test_sha256_helpers_are_stable_and_key_order_independent(tmp_path):
    assert db.sha256_bytes(b"abc") == hashlib.sha256(b"abc").hexdigest()
    assert db.sha256_obj({"b": 2, "a": 1}) == db.sha256_obj({"a": 1, "b": 2})

    path = tmp_path / "payload.bin"
    path.write_bytes(b"streamed-content" * 10)
    assert db.sha256_file(path) == hashlib.sha256(path.read_bytes()).hexdigest()
