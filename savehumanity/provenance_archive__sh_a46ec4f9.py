"""Durable, hashed export of provenance inputs for session sh_a46ec4f9.

The exporter is read-only with respect to the canonical DB.  It archives the
current retained rows needed by the signal audit (plus their relevant market
ticks), computes a row JSON hash for every record, and writes a manifest with
the archive and source-DB hashes.  It does not claim to recover rows that were
already overwritten; that limitation is recorded in the manifest and report.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from .provenance_policy__sh_a46ec4f9 import (
        DB_PATH,
        ROOT,
        assess_record,
        classify_source,
        open_readonly,
        sanitize_url,
        sha256_file,
        snapshot_timestamp,
    )
except ImportError:  # direct script execution
    repo_root = Path(__file__).resolve().parents[1]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from savehumanity.provenance_policy__sh_a46ec4f9 import (
        DB_PATH,
        ROOT,
        assess_record,
        classify_source,
        open_readonly,
        sanitize_url,
        sha256_file,
        snapshot_timestamp,
    )

SESSION_ID = "sh_a46ec4f9"
ARCHIVE_PATH = ROOT / "data" / "provenance_input_archive__sh_a46ec4f9.jsonl"
MANIFEST_PATH = ROOT / "data" / "provenance_input_archive_manifest__sh_a46ec4f9.json"
REPORT_PATH = ROOT / "reports" / "PROVENANCE_ARCHIVE__sh_a46ec4f9.md"


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")


def _row_hash(row: dict) -> str:
    return hashlib.sha256(_canonical_json(row)).hexdigest()


def _sanitize(value: Any, key: str | None = None) -> Any:
    if isinstance(value, dict):
        return {k: _sanitize(v, k) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v, key) for v in value]
    if key and (key == "source_url" or key.endswith("_url")) and isinstance(value, str):
        return sanitize_url(value)
    return value


def _key(table: str, row: dict) -> str:
    if table == "games":
        return str(row.get("game_id"))
    if table == "markets":
        return str(row.get("ticker"))
    if table == "players":
        return str(row.get("player_id"))
    if table == "team_stats":
        return "|".join(str(row.get(k)) for k in ("league", "team", "season", "id"))
    return str(row.get("id") or row.get("ticker") or row.get("game_id") or "unknown")


def _signal_markets_sql() -> str:
    return """ticker IN (SELECT ticker FROM signals)
       OR game_id IN (SELECT DISTINCT game_id FROM signals WHERE game_id IS NOT NULL)"""


def _rows_for_archive(conn: sqlite3.Connection) -> list[tuple[str, dict]]:
    """Select a compact but signal-relevant, durable input universe."""
    selected: list[tuple[str, dict]] = []
    for table in ("ingestions", "games", "team_stats", "players", "injuries"):
        for row in conn.execute(f"SELECT * FROM {table} ORDER BY rowid"):
            selected.append((table, dict(row)))
    market_where = _signal_markets_sql()
    for row in conn.execute(f"SELECT * FROM markets WHERE {market_where} ORDER BY ticker"):
        selected.append(("markets", dict(row)))
    # Preserve the actual time-series evidence for the signal universe and all
    # complementary legs of signal games.  Ticks have ts rather than
    # retrieved_at, so they are hashed as raw rows but not assigned a fake
    # ingestion timestamp.
    tick_where = """ticker IN (
        SELECT ticker FROM signals
        UNION SELECT ticker FROM markets WHERE game_id IN
        (SELECT DISTINCT game_id FROM signals WHERE game_id IS NOT NULL)
    )"""
    for row in conn.execute(f"SELECT * FROM price_ticks WHERE {tick_where} ORDER BY ticker, ts, id"):
        selected.append(("price_ticks", dict(row)))
    return selected


def export_archive(db_path: str | Path = DB_PATH,
                   archive_path: str | Path = ARCHIVE_PATH,
                   manifest_path: str | Path = MANIFEST_PATH) -> dict[str, Any]:
    db_path = Path(db_path)
    archive_path = Path(archive_path)
    manifest_path = Path(manifest_path)
    before = sha256_file(db_path)
    conn = open_readonly(db_path)
    reference_ts = snapshot_timestamp(conn)
    # Reuse the exact ingestion matcher without writing or migrating anything.
    from savehumanity.provenance_policy__sh_a46ec4f9 import IngestionIndex
    index = IngestionIndex(conn)
    records = []
    table_counts: Counter[str] = Counter()
    for table, row in _rows_for_archive(conn):
        clean = _sanitize(row)
        record: dict[str, Any] = {
            "table": table,
            "key": _key(table, clean),
            "row_sha256": _row_hash(clean),
            "row": clean,
        }
        if table in ("games", "team_stats", "players", "injuries", "markets"):
            record["provenance"] = assess_record(conn, table, clean, index, reference_ts)
        elif table == "price_ticks":
            record["source_tier"] = classify_source(clean.get("source"))
            record["provenance_note"] = "raw tick row; ts is not an ingestion retrieval timestamp"
        records.append(record)
        table_counts[table] += 1
    conn.close()
    after = sha256_file(db_path)
    if before != after:
        raise RuntimeError("source DB changed during read-only archive export")

    archive_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    archive_path.write_text(
        "".join(json.dumps(r, sort_keys=True, ensure_ascii=False, default=str) + "\n" for r in records),
        encoding="utf-8",
    )
    archive_sha = sha256_file(archive_path)
    manifest = {
        "session_id": SESSION_ID,
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_db": "data/savehumanity.db",
        "source_db_sha256_before": before,
        "source_db_sha256_after": after,
        "source_snapshot_ts": reference_ts,
        "archive": str(archive_path.relative_to(ROOT)) if archive_path.is_relative_to(ROOT) else str(archive_path),
        "archive_sha256": archive_sha,
        "record_count": len(records),
        "table_counts": dict(sorted(table_counts.items())),
        "row_hash_algorithm": "sha256(canonical JSON of sanitized row)",
        "archive_hash_algorithm": "sha256(JSONL bytes)",
        "scope": "Current retained ingestions, games, team stats, players, injuries, signal-relevant markets, and their relevant price ticks.",
        "limitations": [
            "This archive preserves currently retained rows only; it cannot reconstruct overwritten historical rows.",
            "Price-tick rows are hashed as raw rows but are not assigned an invented ingestion retrieval time or batch hash.",
            "Source URLs are sanitized to scheme/host/path; no credentials or query tokens are exported.",
            "The canonical DB was opened read-only and its SHA-256 was unchanged during export.",
        ],
        "verification": "Run verify_archive() or the module's --verify mode before relying on the archive.",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def verify_archive(archive_path: str | Path = ARCHIVE_PATH,
                   manifest_path: str | Path = MANIFEST_PATH) -> dict[str, Any]:
    archive_path = Path(archive_path)
    manifest_path = Path(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual_archive_sha = sha256_file(archive_path)
    rows = [json.loads(line) for line in archive_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    bad_rows = []
    for i, record in enumerate(rows, 1):
        if record.get("row_sha256") != _row_hash(record.get("row")):
            bad_rows.append(i)
    ok = (
        actual_archive_sha == manifest.get("archive_sha256")
        and len(rows) == manifest.get("record_count")
        and not bad_rows
    )
    return {
        "ok": ok,
        "archive_sha256": actual_archive_sha,
        "manifest_archive_sha256": manifest.get("archive_sha256"),
        "record_count": len(rows),
        "manifest_record_count": manifest.get("record_count"),
        "bad_row_lines": bad_rows[:20],
        "table_counts": dict(Counter(r.get("table") for r in rows)),
    }


def render_report(manifest: dict[str, Any], verification: dict[str, Any]) -> str:
    counts = manifest["table_counts"]
    return f"""# PROVENANCE INPUT ARCHIVE — `sh_a46ec4f9`

- **Source DB:** `{manifest['source_db']}` (read-only; SHA-256 unchanged: **{manifest['source_db_sha256_before'] == manifest['source_db_sha256_after']}**)
- **Snapshot:** `{manifest['source_snapshot_ts']}`
- **Archive:** `{manifest['archive']}`
- **Archive SHA-256:** `{manifest['archive_sha256']}`
- **Records:** **{manifest['record_count']:,}**
- **Verification:** **{verification['ok']}** ({verification['record_count']:,} rows; bad row lines: {verification['bad_row_lines'] or 'none'})

## Archived tables

| Table | Rows |
|---|---:|
""" + "\n".join(f"| `{table}` | {count:,} |" for table, count in counts.items()) + f"""

## Scope and limitations

{manifest['scope']}

""" + "\n".join(f"- {item}" for item in manifest["limitations"]) + """

## SUGGESTIONS & IMPROVEMENTS

1. Keep this archive beside future signal audits so current retained inputs can be reproduced without relying on temporary workflow storage.
2. Add immutable raw-payload storage or row-level hashes for players, games, and markets; a timestamp alone is not row-level proof.
3. Do not describe this archive as recovery of overwritten history. Re-ingest verified sources and archive each future batch before upserts can discard prior rows.
4. Re-run `verify_archive()` after every export and preserve unsuccessful/tampered exports as audit evidence.

## FLAGGED FOR REVIEW

- No network calls, credentials, orders, settlements, or real-money actions were performed.
- The archive contains sanitized source links and database rows, not raw external payload blobs.
- Verification proves internal archive integrity, not the truth or completeness of the original external feeds.

## Verification command

```bash
python3 savehumanity/provenance_archive__sh_a46ec4f9.py --verify
```
"""


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DB_PATH))
    parser.add_argument("--archive", default=str(ARCHIVE_PATH))
    parser.add_argument("--manifest", default=str(MANIFEST_PATH))
    parser.add_argument("--report", default=str(REPORT_PATH))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    if args.verify:
        result = verify_archive(args.archive, args.manifest)
        print(json.dumps(result, indent=2, default=str))
        if not result["ok"]:
            raise SystemExit(1)
        return
    manifest = export_archive(args.db, args.archive, args.manifest)
    verification = verify_archive(args.archive, args.manifest)
    Path(args.report).write_text(render_report(manifest, verification), encoding="utf-8")
    print(json.dumps({"manifest": manifest, "verification": verification}, indent=2, default=str))
    if not verification["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
