"""Bounded price-tick retention with a hash manifest (push-safety).

WHY
---
``price_ticks`` grows by one row per market per cycle. The committed DB reached
85 MB / 573k ticks, and ``LIMITATIONS`` records a real incident (PR #99): the
database crossed GitHub's 100 MB hard limit and the push was declined, forcing
an emergency prune of the oldest 80,000 rows with no record of what was lost.
The scheduled collect cycle (every 15 minutes) would re-cross that line within
days, so retention has to be a designed, auditable step rather than an
emergency.

WHAT IS KEPT (and why that is still enough for research)
--------------------------------------------------------
* the newest ``keep_quoted`` **quoted** ticks per ticker (mid strictly inside
  (0,1)). The time-price study buckets by seconds-to-close and the convergence
  check uses first/last tick, so a bounded recent window is what the analysis
  actually consumes — not the full history.
* a small sample (``keep_unquoted``) of **unquoted** ticks per ticker: they are
  the record of "this market had an empty book", which is exactly the state
  that corrupted the old move detector. Keeping a sample preserves that audit
  fact without storing 400k copies of it.

WHAT IS RECORDED INSTEAD OF THE BYTES
-------------------------------------
One ``tick_retention`` ledger entry per run carrying: rows before/after,
deleted counts split by quoted/unquoted, the SHA-256 of the canonical
``ticker|ts|mid`` lines that were removed (so any claim about the pruned slice
can be checked against git history), and the time range removed. Nothing is
deleted silently and the digest chain still verifies.

A dry run (``apply=False``) returns the same plan without touching the DB.
"""
from __future__ import annotations

import hashlib
import time

from .ledger import append_entry

DEFAULT_KEEP_QUOTED = 200
DEFAULT_KEEP_UNQUOTED = 3


def _quoted(mid) -> bool:
    try:
        return mid is not None and 0.0 < float(mid) < 1.0
    except (TypeError, ValueError):
        return False


def _plan(conn, keep_quoted: int, keep_unquoted: int) -> dict:
    """Decide which tick ids to keep. Pure read: no writes."""
    keep: set[int] = set()
    per_ticker: dict[str, list[tuple[int, float, object]]] = {}
    cur = conn.execute("SELECT id, ticker, ts, yes_mid FROM price_ticks ORDER BY ticker, ts DESC")
    for row in cur:
        per_ticker.setdefault(row["ticker"], []).append(
            (row["id"], row["ts"], row["yes_mid"]))
    deleted_quoted = 0
    deleted_unquoted = 0
    for ticks in per_ticker.values():
        q = u = 0
        for tick_id, _ts, mid in ticks:  # newest first
            if _quoted(mid):
                q += 1
                if q <= keep_quoted:
                    keep.add(tick_id)
                else:
                    deleted_quoted += 1
            else:
                u += 1
                if u <= keep_unquoted:
                    keep.add(tick_id)
                else:
                    deleted_unquoted += 1
    return {"keep_ids": keep, "tickers": len(per_ticker),
            "deleted_quoted": deleted_quoted, "deleted_unquoted": deleted_unquoted}


def plan_retention(conn, *, keep_quoted: int = DEFAULT_KEEP_QUOTED,
                   keep_unquoted: int = DEFAULT_KEEP_UNQUOTED) -> dict:
    total = conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
    p = _plan(conn, keep_quoted, keep_unquoted)
    kept = len(p["keep_ids"])
    return {"rows_before": total, "rows_kept": kept, "rows_deleted": total - kept,
            "keep_quoted_per_ticker": keep_quoted,
            "keep_unquoted_per_ticker": keep_unquoted,
            "tickers": p["tickers"],
            "deleted_quoted": p["deleted_quoted"],
            "deleted_unquoted": p["deleted_unquoted"]}


def apply_retention(conn, *, keep_quoted: int = DEFAULT_KEEP_QUOTED,
                    keep_unquoted: int = DEFAULT_KEEP_UNQUOTED,
                    vacuum: bool = True, log_ledger: bool = True) -> dict:
    """Prune ticks beyond the retention window and record a hash manifest."""
    total = conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
    p = _plan(conn, keep_quoted, keep_unquoted)
    keep = p["keep_ids"]
    if not keep or len(keep) >= total:
        plan = plan_retention(conn, keep_quoted=keep_quoted, keep_unquoted=keep_unquoted)
        return {**plan, "rows_after": plan["rows_before"], "applied": 0,
                "archive_sha256": None}
    # Manifest of exactly what is going: canonical ticker|ts|mid lines.
    digest = hashlib.sha256()
    removed = 0
    ts_min = ts_max = None
    cur = conn.execute("SELECT id, ticker, ts, yes_mid FROM price_ticks ORDER BY ticker, ts")
    doomed: list[int] = []
    for row in cur:
        if row["id"] in keep:
            continue
        removed += 1
        doomed.append(row["id"])
        digest.update(f"{row['ticker']}|{row['ts']:.6f}|{row['yes_mid']}\n".encode())
        ts_min = row["ts"] if ts_min is None else min(ts_min, row["ts"])
        ts_max = row["ts"] if ts_max is None else max(ts_max, row["ts"])
    for i in range(0, len(doomed), 900):
        chunk = doomed[i:i + 900]
        conn.execute(f"DELETE FROM price_ticks WHERE id IN ({','.join('?' * len(chunk))})", chunk)
    conn.commit()
    if vacuum:
        conn.execute("VACUUM")
    manifest = {"rows_before": total, "rows_deleted": removed,
                "rows_after": total - removed,
                "deleted_quoted": p["deleted_quoted"],
                "deleted_unquoted": p["deleted_unquoted"],
                "removed_ts_min": ts_min, "removed_ts_max": ts_max,
                "archive_sha256": digest.hexdigest(),
                "keep_quoted_per_ticker": keep_quoted,
                "keep_unquoted_per_ticker": keep_unquoted}
    if log_ledger:
        append_entry(conn, "tick_retention", manifest, ts=time.time())
        conn.commit()
    return {**plan_retention(conn, keep_quoted=keep_quoted,
                             keep_unquoted=keep_unquoted), "applied": removed, **manifest}
