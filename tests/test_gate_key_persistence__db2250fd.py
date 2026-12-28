"""DB persistence of canonical gate_key (session arena/db2250fd, issue #95).

Offline only: uses temporary SQLite files, never a live client or credential.
Covers: schema v2 column, idempotent migration of a legacy validation_gates
table, backfill from legacy display names, preservation of gate_name, ledger
chain integrity across the migration, and the writer SQL shape used by
pipeline.py and market_slate.py.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from savehumanity import db, ledger
from savehumanity.validation import canonical_gate_key

REPO = Path(__file__).resolve().parents[1]

LEGACY_VALIDATION_GATES = """
CREATE TABLE validation_gates (
  id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, gate_name TEXT,
  passed INTEGER NOT NULL, value TEXT, detail TEXT,
  UNIQUE(signal_id, gate_name));
"""


def _legacy_db(path: Path) -> None:
    """A pre-v2 database: validation_gates without gate_key, one signal, two gates."""
    conn = sqlite3.connect(str(path))
    conn.executescript(LEGACY_VALIDATION_GATES)
    conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                 "VALUES(1,'DATA_FRESHNESS',1,'ok',''),(1,'PROVENANCE',0,'tier-b','')")
    conn.commit()
    conn.close()


def _cols(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def test_fresh_schema_has_gate_key_column(tmp_path):
    conn = db.connect(tmp_path / "fresh.sqlite3")
    assert "gate_key" in _cols(conn, "validation_gates")
    assert conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0] == "2"
    conn.close()


def test_legacy_table_is_migrated_and_backfilled(tmp_path):
    path = tmp_path / "legacy.sqlite3"
    _legacy_db(path)
    conn = db.connect(path)
    assert "gate_key" in _cols(conn, "validation_gates")
    rows = {r["gate_name"]: r for r in conn.execute("SELECT * FROM validation_gates")}
    # display names are preserved; keys come from the canonical mapping
    assert set(rows) == {"DATA_FRESHNESS", "PROVENANCE"}
    assert rows["DATA_FRESHNESS"]["gate_key"] == canonical_gate_key("DATA_FRESHNESS") == "freshness"
    assert rows["PROVENANCE"]["gate_key"] == canonical_gate_key("PROVENANCE") == "provenance"
    assert rows["PROVENANCE"]["passed"] == 0 and rows["PROVENANCE"]["value"] == "tier-b"
    conn.close()


def test_migration_is_idempotent(tmp_path):
    path = tmp_path / "idem.sqlite3"
    _legacy_db(path)
    db.connect(path).close()
    conn = db.connect(path)  # second open must not fail or duplicate the column
    assert list(_cols(conn, "validation_gates")).count("gate_key") == 1
    assert conn.execute("SELECT COUNT(*) FROM validation_gates").fetchone()[0] == 2
    conn.close()


def test_backfill_does_not_overwrite_existing_keys(tmp_path):
    path = tmp_path / "keep.sqlite3"
    _legacy_db(path)
    conn = sqlite3.connect(str(path))
    conn.execute("ALTER TABLE validation_gates ADD COLUMN gate_key TEXT")
    conn.execute("UPDATE validation_gates SET gate_key='custom_key' WHERE gate_name='PROVENANCE'")
    conn.commit()
    conn.close()
    conn = db.connect(path)
    key = conn.execute("SELECT gate_key FROM validation_gates WHERE gate_name='PROVENANCE'").fetchone()[0]
    assert key == "custom_key"  # only NULL keys are backfilled
    conn.close()


def test_ledger_chain_verifies_across_migration(tmp_path):
    path = tmp_path / "ledger.sqlite3"
    _legacy_db(path)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.executescript("CREATE TABLE IF NOT EXISTS ledger (seq INTEGER PRIMARY KEY AUTOINCREMENT, "
                       "ts REAL NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL, "
                       "prev_hash TEXT NOT NULL, entry_hash TEXT NOT NULL UNIQUE);")
    ledger.append_entry(conn, "pick", {"pick_sha256": "abc", "signal_id": 1}, ts=1.0)
    conn.commit()
    before = ledger.verify_chain(conn)
    conn.close()

    conn = db.connect(path)  # migration + backfill
    after = ledger.verify_chain(conn)
    conn.close()
    assert before["ok"] is True and before["entries"] == 1
    assert after["ok"] is True and after["entries"] == 1


def test_writers_persist_gate_key_explicitly():
    """Both writers must name gate_key in the INSERT and supply a canonical fallback."""
    for rel in ("savehumanity/pipeline.py", "savehumanity/market_slate.py"):
        src = (REPO / rel).read_text(encoding="utf-8")
        m = re.search(r"INSERT OR REPLACE INTO validation_gates\(([^)]*)\)", src)
        assert m, rel
        assert "gate_key" in m.group(1).split(","), rel
        assert "canonical_gate_key(g[\"gate_name\"])" in src, rel


def test_gate_key_insert_shape_works_on_migrated_db(tmp_path):
    """The exact column list used by the writers succeeds on a migrated legacy DB."""
    path = tmp_path / "write.sqlite3"
    _legacy_db(path)
    conn = db.connect(path)
    g = {"gate_name": "LIQUIDITY", "passed": True, "value": "1", "detail": "d"}
    conn.execute("INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail,gate_key) "
                 "VALUES(?,?,?,?,?,?)", (2, g["gate_name"], 1, g["value"], g["detail"],
                                       g.get("gate_key") or canonical_gate_key(g["gate_name"])))
    row = conn.execute("SELECT gate_key FROM validation_gates WHERE signal_id=2").fetchone()
    assert row["gate_key"] == canonical_gate_key("LIQUIDITY")
    conn.close()
