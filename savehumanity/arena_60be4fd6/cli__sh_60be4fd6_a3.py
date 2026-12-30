"""CLI for the read-only session audit.

Example:
    python -m savehumanity.arena_60be4fd6 \
        --db data/savehumanity.db --out arena_60be4fd6/reports

The source is hashed before and after the run.  Any hash change is an error;
no attempt is made to repair or reconcile the database in this CLI.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit__sh_60be4fd6_a1 import _sha256_file, audit_database, open_read_only
from .report__sh_60be4fd6_a2 import write_artifacts

ROOT = Path(__file__).resolve().parents[2]


def _now(value: str | None):
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        from datetime import datetime, timezone
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"),
                        help="SQLite source; opened mode=ro and never migrated")
    parser.add_argument("--out", default=str(ROOT / "arena_60be4fd6" / "reports"),
                        help="session-scoped output directory")
    parser.add_argument("--now", help="optional epoch seconds or ISO UTC timestamp for reproducible audits")
    args = parser.parse_args(argv)
    db_path = Path(args.db).resolve()
    before = _sha256_file(db_path)
    try:
        display_path = db_path.relative_to(ROOT).as_posix()
    except ValueError:
        display_path = str(db_path)
    conn = open_read_only(db_path)
    try:
        result = audit_database(conn, now_ts=_now(args.now), source_path=display_path,
                                source_sha256=before)
    finally:
        conn.close()
    after = _sha256_file(db_path)
    if before != after:
        raise RuntimeError("source database changed during read-only audit; refusing to publish artifacts")
    result["source"]["sha256_after"] = after
    result["source"]["unchanged_during_audit"] = before == after
    paths = write_artifacts(result, args.out)
    print(json.dumps({
        "status": "flagged_for_review" if any(c["count"] and c["severity"] != "info" for c in result["checks"]) else "pass",
        "source_unchanged": before == after,
        "findings": len(result["findings"]),
        "high_severity_findings": sum(1 for c in result["checks"] if c["count"] and c["severity"] == "high"),
        "markdown": paths["markdown"],
        "json": paths["json"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
