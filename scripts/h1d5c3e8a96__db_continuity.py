#!/usr/bin/env python3
"""DB continuity: detect and repair settlement rows lost to concurrent bot commits.

Why this exists
---------------
`data/savehumanity.db` is a **binary** file committed by several automation jobs.
Each job does `git pull --rebase --autostash` and pushes the whole file, so when two
jobs overlap the later push replaces the earlier job's rows wholesale: the rows are
not merged, they disappear. On 2026-12-29 the ROI backfill wrote four official
`kalshi_demo` settlements for `KXNBAGAME-26DEC28MINDEN-{MIN,DEN}`; a later commit
carried a DB without them, so the published ranking silently fell from 63 resolved
signals to 57 while the total resolution count *grew* (no alarm fired anywhere).

`market_resolutions`, `price_ticks`, `signals` and `markets` are append-only facts:
a shrinking row count is never legitimate.

    # what did the last commit cost us?
    python scripts/h1d5c3e8a96__db_continuity.py check --against HEAD~1:data/savehumanity.db

    # put lost settlement rows back (dry run, then --apply)
    python scripts/h1d5c3e8a96__db_continuity.py union --from /tmp/older.db --into data/savehumanity.db
    python scripts/h1d5c3e8a96__db_continuity.py union --from /tmp/older.db --into data/savehumanity.db --apply

`check` exits 1 when an append-only table shrank — that is the alarm. `union` only
ever INSERTs rows that are absent, and only for `market_resolutions`, keyed by
ticker, so it cannot overwrite a newer verdict for the same ticker.

The durable fix is not this script: stop committing one mutable binary DB from
several writers (single-writer job, or append-only per-run JSON/JSONL that is
unioned on read). See LIMITATIONS_AND_FLAGGED_REVIEW.md R10.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

APPEND_ONLY = ("market_resolutions", "price_ticks", "signals", "markets", "ledger")
# table -> natural key. market_resolutions is keyed by ticker (a PK, so INSERT OR
# IGNORE is safe); price_ticks has no unique index, so the key is checked by hand
# before inserting or the repair itself would duplicate rows.
NATURAL_KEY = {
    "market_resolutions": ("ticker",),
    "price_ticks": ("ticker", "ts"),
}


def _materialize(spec: str) -> Path:
    """Accept `path/to.db` or `REV:path/to.db` (blob read out of git)."""
    if ":" in spec and not Path(spec).exists():
        rev, _, path = spec.partition(":")
        blob = subprocess.run(["git", "show", f"{rev}:{path}"],
                              capture_output=True, check=True).stdout
        tmp = Path(tempfile.mkdtemp()) / "snapshot.db"
        tmp.write_bytes(blob)
        return tmp
    return Path(spec)


def _counts(db: Path) -> dict[str, int]:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        out = {}
        for tbl in APPEND_ONLY:
            try:
                out[tbl] = conn.execute(f"select count(*) from {tbl}").fetchone()[0]
            except sqlite3.OperationalError:
                continue
        return out
    finally:
        conn.close()


def check(against: str, db: str) -> dict:
    base, cur = _materialize(against), Path(db)
    old, new = _counts(base), _counts(cur)
    rows = []
    lost = []
    for tbl, before in sorted(old.items()):
        after = new.get(tbl, 0)
        delta = after - before
        rows.append({"table": tbl, "before": before, "after": after, "delta": delta})
        if delta < 0:
            lost.append(tbl)
    return {"ok": not lost, "lost_tables": lost, "tables": rows}


def _insert_columns(conn: sqlite3.Connection, table: str) -> list[str]:
    """Column names to copy, minus an INTEGER PRIMARY KEY (autoincrement) id.

    `price_ticks.id` is AUTOINCREMENT: copying the donor's id would collide with a
    row the target already has, so the id is left for the target to assign.
    """
    skip = set()
    for row in conn.execute(f"pragma table_info({table})"):
        if row[5] and (row[2] or "").upper() == "INTEGER":   # pk + INTEGER
            skip.add(row[1])
    return [r[1] for r in conn.execute(f"pragma table_info({table})") if r[1] not in skip]


def union(donor: str, into: str, apply: bool) -> dict:
    """Re-insert settlement rows the target is missing. Insert-only, never update."""
    src = sqlite3.connect(f"file:{_materialize(donor)}?mode=ro", uri=True)
    src.row_factory = sqlite3.Row
    dst = sqlite3.connect(into)
    dst.row_factory = sqlite3.Row
    cols_for = {t: _insert_columns(dst, t) for t in NATURAL_KEY
                if dst.execute("select 1 from sqlite_master where type='table' and name=?",
                               (t,)).fetchone()}
    missing = []
    for table, key in NATURAL_KEY.items():
        if table not in cols_for:
            continue
        where = " and ".join(f"{k}=?" for k in key)
        try:
            rows = list(src.execute(f"select * from {table}"))
        except sqlite3.OperationalError:
            continue
        for row in rows:
            vals = tuple(row[k] for k in key)
            if dst.execute(f"select 1 from {table} where {where}", vals).fetchone():
                continue
            missing.append({"table": table, "key": vals, "row": dict(row)})
            if apply:
                drop = set(row.keys()) - set(cols_for[table])
                payload = {k: v for k, v in dict(row).items() if k not in drop}
                names = ",".join(payload)
                qs = ",".join("?" for _ in payload)
                dst.execute(f"insert into {table} ({names}) values ({qs})",
                            tuple(payload.values()))
    if apply and missing:
        dst.commit()
    dst.close()
    src.close()
    by_table: dict[str, int] = {}
    for m in missing:
        by_table[m["table"]] = by_table.get(m["table"], 0) + 1
    return {"apply": apply, "missing": len(missing),
            "inserted": len(missing) if apply else 0,
            "by_table": by_table,
            "keys": [m["key"] for m in missing]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="exit 1 if an append-only table shrank")
    c.add_argument("--against", required=True, help="db path or REV:path")
    c.add_argument("--db", default="data/savehumanity.db")
    c.add_argument("--json", action="store_true")

    u = sub.add_parser("union", help="re-insert missing settlement rows (insert-only)")
    u.add_argument("--from", dest="donor", required=True, help="db path or REV:path")
    u.add_argument("--into", dest="into", default="data/savehumanity.db")
    u.add_argument("--apply", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "check":
        rep = check(args.against, args.db)
        if args.json:
            print(json.dumps(rep, indent=2, sort_keys=True))
        else:
            print(f"{'table':22}{'before':>10}{'after':>10}{'delta':>9}")
            for r in rep["tables"]:
                flag = "  <-- LOST ROWS" if r["delta"] < 0 else ""
                print(f"{r['table']:22}{r['before']:>10}{r['after']:>10}{r['delta']:>+9}{flag}")
            print("\nRESULT:", "OK (no append-only table shrank)" if rep["ok"]
                  else f"REGRESSION in {', '.join(rep['lost_tables'])}")
        return 0 if rep["ok"] else 1

    rep = union(args.donor, args.into, args.apply)
    verb = "inserted" if rep["apply"] else "would insert"
    print(f"{verb} {rep['missing']} missing append-only row(s)")
    for table, n in sorted(rep["by_table"].items()):
        print(f"    {table:22}{n:>6}")
    for t in rep["keys"][:20]:
        print("   ", t)
    if len(rep["keys"]) > 20:
        print(f"    … and {len(rep['keys']) - 20} more")
    if not rep["apply"] and rep["missing"]:
        print("\n(dry run — pass --apply to write)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
