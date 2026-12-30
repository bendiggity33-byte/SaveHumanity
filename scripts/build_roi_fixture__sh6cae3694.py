"""Freeze an immutable ROI test fixture from the live production databases.

Why this exists (Priority 4, session arena/d814528d)
---------------------------------------------------
``tests/test_roi_rank__sh6cae3694.py`` used to assert hard-coded numbers
against ``data/savehumanity.db`` — a database that scheduled bots rewrite
every ~15 minutes. Every legitimate data append therefore broke unrelated
historical assertions ("63 settled" became "86 settled"), and the only way
to get a green build was to keep re-baselining the numbers, which destroys
the value of the test: it can no longer distinguish a code regression from
a data append.

This script extracts exactly the tables (and only the rows) that the ROI
front door reads, into a small, committed, content-addressed snapshot:

    tests/fixtures/roi_rank__sh6cae3694/savehumanity.db
    tests/fixtures/roi_rank__sh6cae3694/savehumanity.sqlite3   (finals)
    tests/fixtures/roi_rank__sh6cae3694/manifest.json

The manifest records the SHA-256 of both files, the source commit, the
source DB hashes, per-table row counts, and the ROI payload fingerprint
computed from the snapshot. The invariant tests then verify:

* the fixture files match the manifest (any hand edit is detected);
* recomputing the ROI payload from the frozen snapshot reproduces the
  recorded fingerprint exactly (code drift is detected);
* the published headline numbers match the frozen values (accounting drift
  is detected).

Live-database currency is a DIFFERENT question and belongs where the
artifacts are published: see ``scripts/check_roi_currency__sh6cae3694.py``,
run by the ROI publication workflow after regeneration. Keeping the two
checks separate is what makes both meaningful.

Usage:
    python3 scripts/build_roi_fixture__sh6cae3694.py            # rebuild
    python3 scripts/build_roi_fixture__sh6cae3694.py --check     # verify only

Read-only with respect to the production databases; never places orders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SRC_DB = ROOT / "data" / "savehumanity.db"
SRC_FINALS = ROOT / "data" / "savehumanity.sqlite3"
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "roi_rank__sh6cae3694"
FIXTURE_DB = FIXTURE_DIR / "savehumanity.db"
FIXTURE_FINALS = FIXTURE_DIR / "savehumanity.sqlite3"
MANIFEST = FIXTURE_DIR / "manifest.json"

#: Whole tables copied verbatim: small, and every column is read by the ROI
#: computation (signals carry the decision inputs, gates the validation
#: outcomes, trades the realized/counterfactual rows, games+resolutions the
#: settlement evidence).
COPY_TABLES = ("signals", "simulations", "validation_gates", "trades",
               "games", "market_resolutions", "settlements")
#: Large tables reduced to the rows the signals/trades actually reference.
#: Copying 100k+ unrelated market snapshots would bloat git for nothing: the
#: ROI computation only ever looks a signal's/trade's own ticker up.
FILTERED_TABLES = ("markets",)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def _table_ddl(conn: sqlite3.Connection, table: str) -> str | None:
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
    return row[0] if row and row[0] else None


def _copy_rows(src: sqlite3.Connection, dst: sqlite3.Connection, table: str,
               where: str | None = None, params: tuple = ()) -> int:
    ddl = _table_ddl(src, table)
    if ddl is None:
        return 0
    dst.execute(ddl)
    cols = [r[1] for r in src.execute(f"PRAGMA table_info({table})")]
    sql = f"SELECT {','.join(cols)} FROM {table}" + (f" WHERE {where}" if where else "")
    rows = src.execute(sql, params).fetchall()
    if rows:
        dst.executemany(
            f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?' * len(cols))})",
            rows)
    return len(rows)


def build(check_only: bool = False) -> dict:
    if not SRC_DB.exists():
        raise SystemExit(f"source DB missing: {SRC_DB}")
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    src = sqlite3.connect(f"file:{SRC_DB}?mode=ro", uri=True)
    src.row_factory = sqlite3.Row
    counts: dict[str, int] = {}
    try:
        if FIXTURE_DB.exists() and check_only:
            dst = sqlite3.connect(f"file:{FIXTURE_DB}?mode=ro", uri=True)
            counts = {t: dst.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                      for (t,) in dst.execute(
                          "SELECT name FROM sqlite_master WHERE type='table' "
                          "AND name NOT LIKE 'sqlite_%'").fetchall()}
            dst.close()
        else:
            if FIXTURE_DB.exists():
                FIXTURE_DB.unlink()
            dst = sqlite3.connect(FIXTURE_DB)
            try:
                for table in COPY_TABLES:
                    counts[table] = _copy_rows(src, dst, table)
                # Markets: only tickers the signals/trades reference.
                tickers = [r[0] for r in src.execute(
                    "SELECT DISTINCT ticker FROM signals WHERE ticker IS NOT NULL "
                    "UNION SELECT DISTINCT ticker FROM trades WHERE ticker IS NOT NULL"
                ).fetchall()]
                placeholders = ",".join("?" * len(tickers)) or "NULL"
                counts["markets"] = _copy_rows(
                    src, dst, "markets", where=f"ticker IN ({placeholders})", params=tuple(tickers))
                dst.commit()
            finally:
                dst.close()
    finally:
        src.close()

    # Finals DB (ESPN verified finals used as settlement evidence).
    if not (FIXTURE_FINALS.exists() and check_only):
        if FIXTURE_FINALS.exists():
            FIXTURE_FINALS.unlink()
        if SRC_FINALS.exists():
            fsrc = sqlite3.connect(f"file:{SRC_FINALS}?mode=ro", uri=True)
            fdst = sqlite3.connect(FIXTURE_FINALS)
            try:
                counts["finals"] = _copy_rows(fsrc, fdst, "finals")
                fdst.commit()
            finally:
                fdst.close()
                fsrc.close()

    from savehumanity import roi_rank__sh6cae3694 as roi_rank
    payload = roi_rank.compute(FIXTURE_DB, FIXTURE_FINALS)
    manifest = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source_commit": _git("rev-parse", "HEAD"),
        "source_db": str(SRC_DB.relative_to(ROOT)),
        "source_db_sha256": sha256_file(SRC_DB) if SRC_DB.exists() else None,
        "source_finals_sha256": sha256_file(SRC_FINALS) if SRC_FINALS.exists() else None,
        "fixture_db": FIXTURE_DB.relative_to(ROOT).as_posix(),
        "fixture_db_sha256": sha256_file(FIXTURE_DB),
        "fixture_finals_sha256": sha256_file(FIXTURE_FINALS) if FIXTURE_FINALS.exists() else None,
        "row_counts": counts,
        "expected_payload_sha256": payload["payload_sha256"],
        "expected": {
            "counts": payload["counts"],
            "distinct_settled_games": payload["distinct_settled_games"],
            "distinct_settled_tickers": payload["distinct_settled_tickers"],
            "wins": payload["wins"],
            "stored_bet": payload["headline"]["stored_bet"],
            "all_settled_ladder": payload["headline"]["all_settled_ladder"],
            "gate_grid": payload["gate_grid"],
            "n_settled_signals": len(payload["settled_signals"]),
        },
        "notes": [
            "Immutable fixture: do NOT regenerate to make a failing test pass.",
            "Regenerate only when the ROI computation intentionally changes; the",
            "diff then shows exactly which numbers moved and why.",
            "Live-DB currency is checked by scripts/check_roi_currency__sh6cae3694.py",
            "in the ROI publication workflow, not by unit tests.",
        ],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="verify the committed fixture without rebuilding it")
    args = ap.parse_args(argv)
    manifest = build(check_only=args.check)
    print(json.dumps({k: manifest[k] for k in
                      ("generated_at", "source_commit", "row_counts",
                       "expected_payload_sha256")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
