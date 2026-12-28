"""Copy-only, archive-preserving remediation for duplicate simulation rows.

Issue #277 / complementary to PR #285 (sh292edc48).  PR #285 prevents some
future identical pipeline inserts; this module addresses the existing rows
without editing that canonical pipeline or the canonical database.

The public entry point is ``migrate_database(source, output)``.  It opens the
source with SQLite ``mode=ro``, copies it with the backup API, and only writes
the new output database.  There is deliberately no in-place/apply option.

Migration policy
----------------
* Every original row is copied to ``simulations_archive`` before any delete.
* The row with the greatest ``(ts, id)`` is retained for each non-empty
  ``game_id``.  NULL/blank game IDs are rejected rather than guessed.
* Numeric model fields (all columns except ``id``, ``ts``, and ``notes``)
  must be identical within a game group.  Notes may gain provenance metadata
  over time; all note variants remain archived.  Conflicting numeric payloads
  abort unless ``allow_conflicting=True`` is explicitly requested.
* A trigger archives older rows and removes them when a later simulation is
  inserted for the same game.  This keeps future inserts from recreating
  duplicates even when the pipeline has not yet been converted to an upsert.
* A manifest table and optional external JSON manifest record row hashes,
  retained IDs, counts, and the migration policy.  Trigger-created archive
  rows have a NULL row hash because SQLite cannot call the Python hash helper.

The migration is idempotent when ``migrate_connection`` is called again on an
already migrated connection.  ``verify_migration`` independently compares the
source and migrated copies read-only.  ``impact_report`` additionally quantifies
row-count reduction and numeric-payload preservation without an ROI claim.

No network, credentials, Kalshi orders, or canonical DB writes are involved.
Session: arena/e7cf33b9-savehumanity; GitHub claim #293.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sqlite3
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

MIGRATION_ID = "sh-e7cf33b9-sim-dedup-v1"
ARCHIVE_TABLE = "simulations_archive"
MANIFEST_TABLE = "simulation_dedup_manifest"
TRIGGER_NAME = "simulations_archive_replace__sh_e7cf33b9"
METADATA_COLUMNS = ("archived_at", "migration_id", "source_row_sha256", "archive_reason")


class MigrationError(Exception):
    """A migration invariant or source-safety check failed."""


def _quote_identifier(name: str) -> str:
    return '"' + str(name).replace('"', '""') + '"'


def _canonical_value(value: Any) -> Any:
    """JSON-safe, type-preserving representation for deterministic hashes."""
    if value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        if math.isnan(value):
            return {"float": "nan"}
        if math.isinf(value):
            return {"float": "inf" if value > 0 else "-inf"}
        return {"float": value.hex()}
    if isinstance(value, bytes):
        return {"bytes": value.hex()}
    return {"repr": repr(value)}


def _json_text(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _row_signature(row: dict, columns: list[str]) -> str:
    return _json_text({column: _canonical_value(row[column]) for column in columns})


def _row_hash(row: dict, columns: list[str]) -> str:
    return _sha256_text(_row_signature(row, columns))


def _readonly_connection(path: str | Path) -> sqlite3.Connection:
    p = Path(path).resolve()
    uri = f"file:{quote(p.as_posix(), safe='/')}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _writable_connection(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def _object_exists(conn: sqlite3.Connection, kind: str, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type=? AND name=?", (kind, name)
    ).fetchone() is not None


def _columns(conn: sqlite3.Connection, table: str = "simulations") -> list[dict]:
    if not _table_exists(conn, table):
        raise MigrationError(f"required table {table!r} does not exist")
    rows = [dict(r) for r in conn.execute(f"PRAGMA table_info({_quote_identifier(table)})")]
    if not rows or "id" not in {r["name"] for r in rows} or "game_id" not in {r["name"] for r in rows}:
        raise MigrationError(f"table {table!r} lacks required id/game_id columns")
    return rows


def _analysis(conn: sqlite3.Connection) -> dict:
    """Analyze groups without changing anything; never expose raw row payloads."""
    column_info = _columns(conn)
    columns = [c["name"] for c in column_info]
    model_columns = [c for c in columns if c not in {"id", "ts", "notes"}]
    rows = [dict(r) for r in conn.execute("SELECT * FROM simulations ORDER BY game_id, id")]
    grouped: dict[str, list[dict]] = {}
    invalid: list[dict] = []
    for row in rows:
        game_id = row.get("game_id")
        if not isinstance(game_id, str) or not game_id.strip():
            invalid.append({"id": row.get("id"), "reason": "NULL/blank game_id"})
            continue
        grouped.setdefault(game_id, []).append(row)

    groups = []
    conflicts = []
    for game_id in sorted(grouped):
        members = sorted(grouped[game_id], key=lambda r: (r["id"]))
        signatures = {_row_signature(r, model_columns) for r in members}
        note_signatures = {_json_text(_canonical_value(r.get("notes"))) for r in members}
        # None sorts before every real timestamp; id breaks exact timestamp ties.
        keep = max(members, key=lambda r: (
            float(r["ts"]) if r.get("ts") is not None else float("-inf"), int(r["id"])))
        archived = [r["id"] for r in members if r["id"] != keep["id"]]
        group = {
            "game_id": game_id,
            "row_ids": [r["id"] for r in members],
            "keep_id": keep["id"],
            "archived_ids": archived,
            "numeric_variants": len(signatures),
            "notes_variants": len(note_signatures),
            "conflicting_numeric": len(signatures) > 1,
            "row_sha256": {str(r["id"]): _row_hash(r, columns) for r in members},
        }
        groups.append(group)
        if len(signatures) > 1:
            conflicts.append({"game_id": game_id, "numeric_variants": len(signatures)})

    return {
        "valid": not invalid,
        "invalid_game_ids": invalid,
        "conflicting_numeric": conflicts,
        "rows": len(rows),
        "games": len(grouped),
        "duplicate_rows": sum(len(g["row_ids"]) - 1 for g in groups),
        "groups": groups,
        "columns": columns,
        "model_columns": model_columns,
        "_rows": rows,
    }


def inspect_connection(conn: sqlite3.Connection) -> dict:
    """Read-only duplicate/conflict inspection for an open SQLite connection."""
    analysis = _analysis(conn)
    return {k: v for k, v in analysis.items() if not k.startswith("_")}


def inspect_database(path: str | Path) -> dict:
    conn = _readonly_connection(path)
    try:
        result = inspect_connection(conn)
        result.update({"db_path": str(path), "db_sha256": sha256_file(path)})
        return result
    finally:
        conn.close()


def _archive_create_sql(columns: list[dict]) -> str:
    if any(column["name"] == "archive_id" for column in columns):
        raise MigrationError("simulations already has an archive_id column")
    definitions = ["archive_id INTEGER PRIMARY KEY AUTOINCREMENT"]
    for column in columns:
        name = column["name"]
        # Original IDs are values, not archive-event keys: a current row can be
        # archived once during migration and again after a later replacement.
        definitions.append(f"{_quote_identifier(name)} {column['type'] or 'BLOB'}")
    definitions.extend([
        "archived_at REAL NOT NULL",
        "migration_id TEXT NOT NULL",
        "source_row_sha256 TEXT",
        "archive_reason TEXT NOT NULL",
    ])
    return f"CREATE TABLE {ARCHIVE_TABLE} ({', '.join(definitions)})"


def _insert_archive(conn: sqlite3.Connection, row: dict, columns: list[str],
                    archived_at: float, migration_id: str, reason: str,
                    row_hash: str | None) -> None:
    names = columns + list(METADATA_COLUMNS)
    values = [row[c] for c in columns] + [
        archived_at, migration_id, row_hash, reason,
    ]
    conn.execute(
        f"INSERT INTO {ARCHIVE_TABLE} ({', '.join(_quote_identifier(c) for c in names)}) "
        f"VALUES ({', '.join('?' for _ in names)})",
        values,
    )


def _trigger_sql(columns: list[str], migration_id: str) -> str:
    names = columns + list(METADATA_COLUMNS)
    archive_columns = ", ".join(_quote_identifier(c) for c in names)
    select_columns = ", ".join(
        [_quote_identifier(c) for c in columns]
        + [
            "CAST(strftime('%s','now') AS REAL)",
            "'" + migration_id.replace("'", "''") + "'",
            "NULL",
            "'automatic_replace'",
        ]
    )
    # IS is intentional: it gives NULL game IDs deterministic trigger behavior
    # if a caller bypasses the migration's initial validation later.
    return f"""
CREATE TRIGGER {TRIGGER_NAME}
AFTER INSERT ON simulations
WHEN EXISTS (
  SELECT 1 FROM simulations AS old
  WHERE old.game_id IS NEW.game_id AND old.id <> NEW.id
)
BEGIN
  INSERT INTO {ARCHIVE_TABLE} ({archive_columns})
  SELECT {select_columns}
  FROM simulations AS old
  WHERE old.game_id IS NEW.game_id AND old.id <> NEW.id;
  DELETE FROM simulations
  WHERE game_id IS NEW.game_id AND id <> NEW.id;
END
"""


def _manifest_payload(analysis: dict, *, migration_id: str, created_at: float,
                      allow_conflicting: bool) -> dict:
    return {
        "version": 1,
        "migration_id": migration_id,
        "created_at": created_at,
        "policy": {
            "keep": "latest_by_ts_then_id",
            "numeric_identity_columns": analysis["model_columns"],
            "notes_policy": "all variants archived; latest row retained",
            "conflicting_numeric_allowed": allow_conflicting,
            "invalid_game_ids": "refused",
        },
        "source_rows": analysis["rows"],
        "current_rows": analysis["games"],
        "archived_rows": analysis["duplicate_rows"],
        "archive_table": ARCHIVE_TABLE,
        "trigger": TRIGGER_NAME,
        "trigger_row_hash": None,
        "groups": analysis["groups"],
    }


def _verify_migrated_connection(conn: sqlite3.Connection, original_rows: list[dict],
                                columns: list[str], expected: dict) -> dict:
    errors: list[str] = []
    current = [dict(r) for r in conn.execute("SELECT * FROM simulations ORDER BY id")]
    archived = [dict(r) for r in conn.execute(f"SELECT * FROM {ARCHIVE_TABLE} ORDER BY archive_id")]
    if len(current) != expected["current_rows"]:
        errors.append(f"current row count {len(current)} != {expected['current_rows']}")
    initial = [r for r in archived if r.get("archive_reason") == "initial_migration"]
    if len(archived) < len(original_rows):
        errors.append(f"archive row count {len(archived)} < original {len(original_rows)}")
    if len(initial) != len(original_rows):
        errors.append(f"initial archive count {len(initial)} != original {len(original_rows)}")
    archive_by_id = {r["id"]: r for r in initial}
    for row in original_rows:
        saved = archive_by_id.get(row["id"])
        if saved is None:
            errors.append(f"original id {row['id']} missing from archive")
            continue
        if _row_signature(row, columns) != _row_signature(saved, columns):
            errors.append(f"original id {row['id']} changed in archive")
    expected_keep = {g["keep_id"] for g in expected["groups"]}
    actual_keep = {r["id"] for r in current}
    if actual_keep != expected_keep:
        errors.append(f"retained IDs {sorted(actual_keep)} != expected {sorted(expected_keep)}")
    if not _object_exists(conn, "trigger", TRIGGER_NAME):
        errors.append("archive-on-replace trigger is missing")
    return {"ok": not errors, "errors": errors, "current_rows": len(current),
            "archived_rows": len(archived)}


def migrate_connection(conn: sqlite3.Connection, *, migration_id: str = MIGRATION_ID,
                       archived_at: float | None = None,
                       allow_conflicting: bool = False) -> dict:
    """Migrate an open destination connection transactionally and idempotently."""
    conn.row_factory = sqlite3.Row
    if conn.in_transaction:
        raise MigrationError("destination connection already has an open transaction")
    if _table_exists(conn, MANIFEST_TABLE):
        existing = conn.execute(
            f"SELECT payload FROM {MANIFEST_TABLE} WHERE migration_id=?", (migration_id,)
        ).fetchone()
        if existing is not None:
            return {"status": "already_applied", "manifest": json.loads(existing["payload"])}
        raise MigrationError("manifest table belongs to a different or incomplete migration")
    if _table_exists(conn, ARCHIVE_TABLE) or _object_exists(conn, "trigger", TRIGGER_NAME):
        raise MigrationError("archive/trigger exists without a matching manifest; refusing overwrite")

    # Analyze before beginning so invalid input does not create a partial copy.
    analysis = _analysis(conn)
    if analysis["invalid_game_ids"]:
        raise MigrationError(f"invalid game IDs: {analysis['invalid_game_ids']}")
    if analysis["conflicting_numeric"] and not allow_conflicting:
        raise MigrationError(f"conflicting numeric simulation payloads: {analysis['conflicting_numeric']}")
    created_at = time.time() if archived_at is None else float(archived_at)
    manifest = _manifest_payload(analysis, migration_id=migration_id,
                                 created_at=created_at, allow_conflicting=allow_conflicting)
    columns = analysis["columns"]
    original_rows = analysis["_rows"]

    try:
        conn.execute("BEGIN IMMEDIATE")
        # Re-read inside the write transaction; destination callers must not
        # rely on a stale pre-transaction snapshot.
        analysis = _analysis(conn)
        if analysis["invalid_game_ids"] or (analysis["conflicting_numeric"] and not allow_conflicting):
            raise MigrationError("simulation input changed or is unsafe inside migration transaction")
        original_rows = analysis["_rows"]
        columns = analysis["columns"]
        manifest = _manifest_payload(analysis, migration_id=migration_id,
                                     created_at=created_at, allow_conflicting=allow_conflicting)
        conn.execute(_archive_create_sql(_columns(conn)))
        conn.execute(
            f"CREATE TABLE {MANIFEST_TABLE} (migration_id TEXT PRIMARY KEY, "
            "created_at REAL NOT NULL, payload TEXT NOT NULL)"
        )
        for row in original_rows:
            _insert_archive(conn, row, columns, created_at, migration_id,
                            "initial_migration", _row_hash(row, columns))
        for group in analysis["groups"]:
            for row_id in group["archived_ids"]:
                conn.execute("DELETE FROM simulations WHERE id=?", (row_id,))
        conn.execute(_trigger_sql(columns, migration_id))
        conn.execute(
            f"INSERT INTO {MANIFEST_TABLE}(migration_id,created_at,payload) VALUES(?,?,?)",
            (migration_id, created_at, _json_text(manifest)),
        )
        verification = _verify_migrated_connection(conn, original_rows, columns, manifest)
        if not verification["ok"]:
            raise MigrationError(f"post-migration verification failed: {verification['errors']}")
        conn.commit()
    except Exception as exc:
        conn.rollback()
        if isinstance(exc, MigrationError):
            raise
        raise MigrationError(f"SQLite migration failed: {type(exc).__name__}: {exc}") from exc
    return {"status": "migrated", "manifest": manifest, "verification": verification}


def _atomic_write_json(path: str | Path, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=target.name + ".", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(value, fh, indent=2, sort_keys=True, default=str)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def migrate_database(source: str | Path, output: str | Path, *,
                     manifest_path: str | Path | None = None,
                     allow_conflicting: bool = False) -> dict:
    """Copy ``source`` to a new ``output`` and migrate only that copy.

    The source is opened read-only and hashed before/after.  Existing output or
    manifest paths are refused, and a failed migration removes only the newly
    created output copy.
    """
    source_path = Path(source).resolve()
    output_path = Path(output).resolve()
    if not source_path.is_file():
        raise MigrationError(f"source DB does not exist: {source_path}")
    if source_path == output_path:
        raise MigrationError("source and output must be different files; in-place migration is disabled")
    if output_path.exists():
        raise MigrationError(f"output already exists; refusing overwrite: {output_path}")
    manifest_target = Path(manifest_path).resolve() if manifest_path else None
    if manifest_target in {source_path, output_path}:
        raise MigrationError("manifest path cannot overwrite the source or output DB")
    if manifest_target and manifest_target.exists():
        raise MigrationError(f"manifest already exists; refusing overwrite: {manifest_target}")

    source_hash_before = sha256_file(source_path)
    source_conn = _readonly_connection(source_path)
    output_conn = None
    output_created = False
    try:
        # Fail before creating an output if the source has unsafe groups.
        source_analysis = _analysis(source_conn)
        if source_analysis["invalid_game_ids"]:
            raise MigrationError(f"invalid game IDs: {source_analysis['invalid_game_ids']}")
        if source_analysis["conflicting_numeric"] and not allow_conflicting:
            raise MigrationError(
                f"conflicting numeric simulation payloads: {source_analysis['conflicting_numeric']}")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_conn = _writable_connection(output_path)
        output_created = True
        source_conn.backup(output_conn)
        output_conn.close()
        output_conn = _writable_connection(output_path)
        result = migrate_connection(output_conn, allow_conflicting=allow_conflicting)
        output_conn.close()
        output_conn = None
        source_hash_after = sha256_file(source_path)
        if source_hash_after != source_hash_before:
            raise MigrationError("source DB hash changed during migration; output discarded")
        result["source"] = str(source_path)
        result["output"] = str(output_path)
        result["source_sha256_before"] = source_hash_before
        result["source_sha256_after"] = source_hash_after
        result["output_sha256"] = sha256_file(output_path)
        if manifest_target:
            manifest_document = {
                "migration": result,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
            _atomic_write_json(manifest_target, manifest_document)
            result["manifest_path"] = str(manifest_target)
        return result
    except Exception:
        if output_conn is not None:
            output_conn.close()
        if output_created and output_path.exists():
            output_path.unlink()
        raise
    finally:
        source_conn.close()
        if output_conn is not None:
            output_conn.close()


def verify_migration(source: str | Path, migrated: str | Path) -> dict:
    """Read-only verification of source rows against a migrated DB copy."""
    source_conn = _readonly_connection(source)
    migrated_conn = _readonly_connection(migrated)
    try:
        if not _table_exists(migrated_conn, MANIFEST_TABLE):
            return {"ok": False, "errors": ["migration manifest table missing"]}
        row = migrated_conn.execute(
            f"SELECT payload FROM {MANIFEST_TABLE} WHERE migration_id=?", (MIGRATION_ID,)
        ).fetchone()
        if row is None:
            return {"ok": False, "errors": ["migration manifest row missing"]}
        manifest = json.loads(row["payload"])
        source_analysis = _analysis(source_conn)
        columns = source_analysis["columns"]
        original_rows = source_analysis["_rows"]
        verification = _verify_migrated_connection(migrated_conn, original_rows, columns, manifest)
        source_hash = sha256_file(source)
        return {
            "ok": verification["ok"],
            "errors": verification["errors"],
            "source": str(source),
            "migrated": str(migrated),
            "source_sha256": source_hash,
            "migrated_sha256": sha256_file(migrated),
            "manifest": manifest,
            "verification": verification,
        }
    finally:
        source_conn.close()
        migrated_conn.close()


def impact_report(source: str | Path, migrated: str | Path) -> dict:
    """Compare source/current row counts and numeric payload preservation read-only."""
    source_conn = _readonly_connection(source)
    migrated_conn = _readonly_connection(migrated)
    try:
        analysis = _analysis(source_conn)
        columns = analysis["columns"]
        model_columns = analysis["model_columns"]
        current = [dict(r) for r in migrated_conn.execute(
            "SELECT * FROM simulations ORDER BY game_id, id")]
        current_by_game: dict[str, list[dict]] = {}
        for row in current:
            current_by_game.setdefault(row.get("game_id"), []).append(row)
        source_by_game: dict[str, list[dict]] = {}
        for row in analysis["_rows"]:
            source_by_game.setdefault(row.get("game_id"), []).append(row)
        per_game = []
        numeric_ok = True
        for group in analysis["groups"]:
            game_id = group["game_id"]
            current_rows = current_by_game.get(game_id, [])
            source_rows = source_by_game.get(game_id, [])
            source_signatures = {_row_signature(r, model_columns) for r in source_rows}
            preserved = len(current_rows) == 1 and _row_signature(
                current_rows[0], model_columns) in source_signatures
            numeric_ok = numeric_ok and preserved
            per_game.append({
                "game_id": game_id,
                "source_rows": len(source_rows),
                "current_rows": len(current_rows),
                "keep_id": group["keep_id"],
                "numeric_variants": group["numeric_variants"],
                "notes_variants": group["notes_variants"],
                "numeric_payload_preserved": preserved,
            })
        initial_archive_count = migrated_conn.execute(
            f"SELECT COUNT(*) FROM {ARCHIVE_TABLE} WHERE archive_reason='initial_migration'"
        ).fetchone()[0]
        archive_count = migrated_conn.execute(
            f"SELECT COUNT(*) FROM {ARCHIVE_TABLE}").fetchone()[0]
        invalid = bool(analysis["invalid_game_ids"])
        ok = bool(
            not invalid
            and len(current) == analysis["games"]
            and len(per_game) == analysis["games"]
            and all(row["current_rows"] == 1 for row in per_game)
            and initial_archive_count == analysis["rows"]
            and numeric_ok
        )
        return {
            "ok": ok,
            "source": str(source),
            "migrated": str(migrated),
            "source_rows": analysis["rows"],
            "source_games": analysis["games"],
            "current_rows": len(current),
            "duplicate_rows_removed": analysis["rows"] - len(current),
            "initial_archive_rows": initial_archive_count,
            "archive_events": archive_count,
            "numeric_payloads_preserved": numeric_ok,
            "invalid_game_ids": analysis["invalid_game_ids"],
            "per_game": per_game,
            "interpretation": "row-count and payload-preservation audit only; not an ROI or outcome-quality claim",
        }
    finally:
        source_conn.close()
        migrated_conn.close()


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect_parser = sub.add_parser("inspect", help="read-only duplicate/conflict inspection")
    inspect_parser.add_argument("--db", required=True)
    migrate_parser = sub.add_parser("migrate", help="copy and migrate a DB; source is never written")
    migrate_parser.add_argument("--source", required=True)
    migrate_parser.add_argument("--output", required=True)
    migrate_parser.add_argument("--manifest")
    migrate_parser.add_argument("--allow-conflicting", action="store_true",
                                help="explicitly retain latest despite numeric model conflicts")
    verify_parser = sub.add_parser("verify", help="read-only source/migrated-copy verification")
    verify_parser.add_argument("--source", required=True)
    verify_parser.add_argument("--migrated", required=True)
    impact_parser = sub.add_parser("impact", help="read-only row-count/payload impact report")
    impact_parser.add_argument("--source", required=True)
    impact_parser.add_argument("--migrated", required=True)
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.command == "inspect":
        result = inspect_database(args.db)
    elif args.command == "migrate":
        result = migrate_database(args.source, args.output, manifest_path=args.manifest,
                                  allow_conflicting=args.allow_conflicting)
    elif args.command == "impact":
        result = impact_report(args.source, args.migrated)
    else:
        result = verify_migration(args.source, args.migrated)
    print(json.dumps(result, indent=2, sort_keys=True, default=str))
    if args.command in {"verify", "impact"} and not result.get("ok"):
        return 2
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised through CLI tests
    raise SystemExit(main())
