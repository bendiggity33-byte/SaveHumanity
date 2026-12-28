"""Stored-category backfill + dead-book mid repair (session sh_4b843912).

Two durable-store repairs, both recomputable from preserved raw fields:

1. ``backfill_categories`` — markets.category was stamped at ingest time.
   Categories added to Config.series_categories after a row was ingested
   never reached it (the upsert refreshes only on RE-ingest of that
   ticker), leaving 11,500 of 33,472 demo markets (34.3%) in "Other" even
   though categorize_series already classified most of them. Recompute
   from the stored series_ticker; raw payload fields are untouched.

2. ``repair_dead_book_mids`` — markets.yes_mid (and pre-fix price_ticks)
   stored the average of EMPTY books: bid 0/ask 0 -> $0.00 (24,593 rows),
   bid 0/ask 100 -> $0.50 (6,091 rows). yes_mid is a derived column; raw
   bid/ask/last_price are preserved, so recomputing it under the live-book
   rule (price_tracker.live_book_mid) is a correction, not a rewrite of
   history. Consumers independently recompute via usable_yes_price.

Both operations are idempotent and report before/after counts. CLI:
    python -m savehumanity.category_audit --db data/savehumanity.db [--apply]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path

from .config import Config, categorize_series
from .price_tracker import live_book_mid


def backfill_categories(conn, cfg: Config | None = None, *, apply: bool = False) -> dict:
    cfg = cfg or Config()
    rows = conn.execute(
        "SELECT ticker, series_ticker, category FROM markets").fetchall()
    changes: Counter = Counter()
    other_before = sum(1 for r in rows if r["category"] == "Other")
    updates = []
    for r in rows:
        new_cat = categorize_series(r["series_ticker"] or r["ticker"], cfg)
        if new_cat != r["category"]:
            changes[(r["category"], new_cat)] += 1
            updates.append((new_cat, r["ticker"]))
    if apply and updates:
        conn.executemany("UPDATE markets SET category=? WHERE ticker=?", updates)
        conn.commit()
    other_after = other_before - sum(
        n for (_old, new), n in changes.items() if _old == "Other") + sum(
        n for (old, _new), n in changes.items() if _new == "Other" and old != "Other")
    return {"rows": len(rows), "changed": len(updates), "applied": apply,
            "other_before": other_before, "other_after": other_after,
            "changes": {f"{o}->{n}": c for (o, n), c in changes.most_common()}}


def repair_dead_book_mids(conn, *, apply: bool = False) -> dict:
    out = {"applied": apply}
    for table in ("markets", "price_ticks"):
        rows = conn.execute(
            f"SELECT rowid AS _rid, yes_bid, yes_ask, yes_mid FROM {table} "
            f"WHERE yes_bid IS NOT NULL AND yes_ask IS NOT NULL").fetchall()
        fixed = 0
        for r in rows:
            correct = live_book_mid(r["yes_bid"], r["yes_ask"])
            if correct != r["yes_mid"] and not (correct is None and r["yes_mid"] is None):
                # Only rewrite when a stored mid contradicts the book rule
                # (dead book with a number, or live book with a wrong one).
                if r["yes_mid"] is not None or correct is not None:
                    fixed += 1
                    if apply:
                        conn.execute(f"UPDATE {table} SET yes_mid=? WHERE rowid=?",
                                     (correct, r["_rid"]))
        if apply:
            conn.commit()
        out[f"{table}_rows_with_book"] = len(rows)
        out[f"{table}_mid_fixed"] = fixed
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Category backfill + dead-book mid repair")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--apply", action="store_true",
                    help="write changes (default: dry-run report only)")
    args = ap.parse_args(argv)
    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    result = {"categories": backfill_categories(conn, apply=args.apply),
              "mids": repair_dead_book_mids(conn, apply=args.apply)}
    print(json.dumps(result, indent=2))
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
