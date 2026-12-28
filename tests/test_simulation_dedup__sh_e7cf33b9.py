"""Offline tests for the copy-only simulation deduplication migration."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.simulation_dedup__sh_e7cf33b9 import (
    ARCHIVE_TABLE,
    MIGRATION_ID,
    TRIGGER_NAME,
    MigrationError,
    impact_report,
    inspect_database,
    migrate_connection,
    migrate_database,
    sha256_file,
    verify_migration,
)


def _insert(conn, game_id, ts, value=0.6, notes="initial"):
    conn.execute(
        "INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
        "disagreement,blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (game_id, ts, value, 0.5, abs(value - 0.5), value, 0.55, value,
         1000, 0.0, notes),
    )
    conn.commit()


def _source_with_duplicates(path: Path) -> str:
    conn = connect(path)
    _insert(conn, "G1", 1.0, value=0.6, notes="old")
    _insert(conn, "G1", 2.0, value=0.6, notes="middle")
    _insert(conn, "G1", 3.0, value=0.6, notes="latest")
    _insert(conn, "G2", 1.0, value=0.4)
    conn.close()
    return sha256_file(path)


def _rows(path: Path, table: str = "simulations"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        order = "archive_id" if table == ARCHIVE_TABLE else "id"
        return [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY {order}")]
    finally:
        conn.close()


def test_copy_migration_archives_all_rows_and_preserves_source(tmp_path):
    source = tmp_path / "source.db"
    output = tmp_path / "migrated.db"
    manifest = tmp_path / "manifest.json"
    source_hash = _source_with_duplicates(source)

    before = inspect_database(source)
    assert before["rows"] == 4
    assert before["games"] == 2
    assert before["duplicate_rows"] == 2

    result = migrate_database(source, output, manifest_path=manifest)
    assert result["manifest"]["source_rows"] == 4
    assert result["manifest"]["current_rows"] == 2
    assert result["manifest"]["archived_rows"] == 2
    assert sha256_file(source) == source_hash
    assert output.exists() and manifest.exists()

    current = _rows(output)
    archived = _rows(output, ARCHIVE_TABLE)
    assert [r["id"] for r in current] == [3, 4]
    assert current[0]["notes"] == "latest"
    assert len(archived) == 4
    assert {r["notes"] for r in archived if r["game_id"] == "G1"} == {
        "old", "middle", "latest"
    }
    assert all(r["source_row_sha256"] for r in archived)
    assert json.loads(manifest.read_text())["migration"]["manifest"]["migration_id"] == MIGRATION_ID

    verification = verify_migration(source, output)
    assert verification["ok"] is True, verification["errors"]
    impact = impact_report(source, output)
    assert impact["ok"] is True
    assert impact["source_rows"] == 4
    assert impact["current_rows"] == 2
    assert impact["duplicate_rows_removed"] == 2
    assert impact["numeric_payloads_preserved"] is True
    assert all(row["numeric_payload_preserved"] for row in impact["per_game"])

    # A second call on the migrated connection is a no-op, not another delete or
    # archive pass.
    conn = sqlite3.connect(output)
    conn.row_factory = sqlite3.Row
    again = migrate_connection(conn)
    conn.close()
    assert again["status"] == "already_applied"
    assert len(_rows(output)) == 2
    assert len(_rows(output, ARCHIVE_TABLE)) == 4


def test_replace_trigger_archives_previous_current_row(tmp_path):
    source = tmp_path / "source.db"
    output = tmp_path / "migrated.db"
    _source_with_duplicates(source)
    migrate_database(source, output)

    conn = sqlite3.connect(output)
    conn.row_factory = sqlite3.Row
    conn.execute(
        "INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,"
        "disagreement,blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes) "
        "VALUES('G1',4.0,0.9,0.5,0.4,0.7,0.55,0.9,1000,0.0,'changed')"
    )
    conn.commit()
    current = [dict(r) for r in conn.execute("SELECT * FROM simulations WHERE game_id='G1'")]
    archived = [dict(r) for r in conn.execute(
        f"SELECT * FROM {ARCHIVE_TABLE} WHERE game_id='G1' ORDER BY id")]
    assert len(current) == 1
    assert current[0]["notes"] == "changed"
    assert len(archived) == 4  # three original G1 rows plus the replaced current row
    assert archived[-1]["id"] == 3
    assert archived[-1]["archive_reason"] == "automatic_replace"
    assert archived[-1]["source_row_sha256"] is None
    assert conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='trigger' AND name=?", (TRIGGER_NAME,)
    ).fetchone()
    conn.close()


def test_numeric_conflict_is_refused_without_output_or_source_write(tmp_path):
    source = tmp_path / "source.db"
    output = tmp_path / "migrated.db"
    conn = connect(source)
    _insert(conn, "G1", 1.0, value=0.6)
    _insert(conn, "G1", 2.0, value=0.7)
    conn.close()
    before = sha256_file(source)

    with pytest.raises(MigrationError, match="conflicting numeric"):
        migrate_database(source, output)
    assert not output.exists()
    assert sha256_file(source) == before

    # The explicit escape hatch is available only for a copy and records the
    # conflict in the manifest rather than hiding it.
    result = migrate_database(source, output, allow_conflicting=True)
    assert result["manifest"]["policy"]["conflicting_numeric_allowed"] is True
    assert result["manifest"]["groups"][0]["conflicting_numeric"] is True
    assert len(_rows(output)) == 1
    assert len(_rows(output, ARCHIVE_TABLE)) == 2


def test_blank_game_id_and_existing_output_are_refused(tmp_path):
    source = tmp_path / "source.db"
    output = tmp_path / "migrated.db"
    conn = connect(source)
    _insert(conn, None, 1.0)
    conn.close()
    with pytest.raises(MigrationError, match="invalid game IDs"):
        migrate_database(source, output)
    assert not output.exists()

    valid = tmp_path / "valid.db"
    _source_with_duplicates(valid)
    output.write_text("do not overwrite")
    with pytest.raises(MigrationError, match="output already exists"):
        migrate_database(valid, output)
    assert output.read_text() == "do not overwrite"


def test_cli_inspect_and_verify_are_read_only(tmp_path, capsys):
    from savehumanity.simulation_dedup__sh_e7cf33b9 import main

    source = tmp_path / "source.db"
    output = tmp_path / "migrated.db"
    _source_with_duplicates(source)
    before = sha256_file(source)
    assert main(["inspect", "--db", str(source)]) == 0
    inspected = json.loads(capsys.readouterr().out)
    assert inspected["duplicate_rows"] == 2
    assert main(["migrate", "--source", str(source), "--output", str(output)]) == 0
    capsys.readouterr()
    assert main(["verify", "--source", str(source), "--migrated", str(output)]) == 0
    verified = json.loads(capsys.readouterr().out)
    assert verified["ok"] is True
    assert main(["impact", "--source", str(source), "--migrated", str(output)]) == 0
    impact = json.loads(capsys.readouterr().out)
    assert impact["ok"] is True
    assert impact["duplicate_rows_removed"] == 2
    assert sha256_file(source) == before
