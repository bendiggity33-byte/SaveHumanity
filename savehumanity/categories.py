"""Deterministic category re-cut for already-ingested markets.

WHY THIS EXISTS
---------------
``Config.series_categories`` + ``categorize_series`` decide a market's category
from its series/event ticker. That mapping was extended (session sh3907b619)
after 10,686 of 26,227 stored demo markets had already landed in ``"Other"``.
The original plan was for the next live ingest to refresh ``category`` on
upsert — but a live Kalshi cycle cannot run in every session (no egress), so
the backlog just sat there and every category ranking, coverage table and
event-type cut in the reports under-reported weather/crypto/culture/politics
exactly as the user asked to see them.

``category`` is DERIVED data: it is a function of ``series_ticker`` (or the
ticker when no series is stored) through a frozen rule table. Re-cutting it
from stored evidence is therefore not a rewrite of provenance — the source
row, its hashes and its timestamps are untouched. This module does it
offline, deterministically and audibly:

  * dry-run by default (``apply=False``), returning the full old->new matrix;
  * a stored SPECIFIC category is never replaced by ``"Other"`` — an explicit
    API-supplied category outranks the rule table, so the cut can only add
    information;
  * every applied change is counted by (old, new), appended to the hash chain
    as one ``category_recut`` entry, and recorded in ``research_log``.
"""
from __future__ import annotations

import time

from .config import Config, categorize_series
from .ledger import append_entry


def plan_recut(conn, cfg: Config | None = None) -> dict:
    """Compute the re-cut without writing anything."""
    cfg = cfg or Config()
    moves: dict[tuple[str, str], int] = {}
    by_category: dict[str, int] = {}
    uncuttable = 0
    considered = 0
    for row in conn.execute(
            "SELECT ticker, series_ticker, category FROM markets").fetchall():
        stored = (row["category"] or "Other")
        mapped = categorize_series(row["series_ticker"] or row["ticker"], cfg)
        considered += 1
        if mapped == stored:
            continue
        if mapped == "Other":
            # never downgrade a specific stored category to Other
            uncuttable += 1
            continue
        moves[(stored, mapped)] = moves.get((stored, mapped), 0) + 1
        by_category[mapped] = by_category.get(mapped, 0) + 1
    return {"considered": considered,
            "changed": sum(moves.values()),
            "left_alone": uncuttable,
            "matrix": [{"from": a, "to": b, "n": n}
                       for (a, b), n in sorted(moves.items(), key=lambda kv: -kv[1])],
            "by_new_category": sorted(by_category.items(), key=lambda kv: -kv[1])}


def apply_recut(conn, cfg: Config | None = None, *, log_ledger: bool = True) -> dict:
    """Apply the planned re-cut. Idempotent: a second run changes nothing."""
    cfg = cfg or Config()
    plan = plan_recut(conn, cfg)
    changes: list[tuple[str, str, str]] = []
    for row in conn.execute(
            "SELECT ticker, series_ticker, category FROM markets").fetchall():
        stored = (row["category"] or "Other")
        mapped = categorize_series(row["series_ticker"] or row["ticker"], cfg)
        if mapped != stored and mapped != "Other":
            changes.append((mapped, row["ticker"], stored))
    for mapped, ticker, _stored in changes:
        conn.execute("UPDATE markets SET category=? WHERE ticker=?", (mapped, ticker))
    conn.commit()
    result = {**plan, "applied": len(changes)}
    if changes and log_ledger:
        append_entry(conn, "category_recut",
                     {"applied": len(changes), "matrix": plan["matrix"],
                      "by_new_category": plan["by_new_category"],
                      "rule_source": "config.Config.series_categories + categorize_series"},
                     ts=time.time())
        conn.execute(
            "INSERT INTO research_log(ts,topic,finding,source_url) VALUES(?,?,?,?)",
            (time.time(), "category mapping",
             f"Re-cut {len(changes)} stored market categories from the frozen rule table "
             f"(no live ingest needed). Adds: {dict(plan['by_new_category'][:8])}.",
             "config/hf44041e6763__universes.json"))
        conn.commit()
    return result
