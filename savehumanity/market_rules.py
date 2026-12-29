"""Import collected contract rules into `markets` (UID h7b2e5c93a1d4).

The collector (``scripts/h8d4f2b61a7__collect_market_rules.py``) fetches rule text
read-only from the demo market payload and writes a small JSONL; this module
applies it to the DB at the start of the category pass. Keeping collection and
application apart is what lets the collector stay safe under concurrent sessions
(it never writes the binary DB).

Rules applied here:
* Only ever SET a rule field; never clear one that is already on file.
* Never touch prices, volume, category or linkage.
* A ticker with no stored market row is skipped (the rule is still useful later,
  but we do not invent a market row from rule text alone).
"""
from __future__ import annotations

import json
from pathlib import Path


def import_rules_jsonl(conn, path) -> dict:
    p = Path(path)
    stats = {"rows": 0, "applied": 0, "missing_market": 0, "already_set": 0}
    if not p.exists():
        return stats
    cols = {r[1] for r in conn.execute("PRAGMA table_info(markets)")}
    if not cols:
        return stats
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        stats["rows"] += 1
        ticker = r.get("ticker")
        if not ticker:
            continue
        existing = conn.execute(
            "SELECT rules_primary, rules_secondary, result, expiration_value "
            "FROM markets WHERE ticker=?", (ticker,)).fetchone()
        if existing is None:
            stats["missing_market"] += 1
            continue
        if existing["rules_primary"] and r.get("rules_primary") == existing["rules_primary"]:
            stats["already_set"] += 1
            continue
        conn.execute(
            "UPDATE markets SET rules_primary=COALESCE(rules_primary, ?), "
            "rules_secondary=COALESCE(rules_secondary, ?), "
            "market_status=COALESCE(market_status, ?), "
            "result=COALESCE(result, ?), expiration_value=COALESCE(expiration_value, ?), "
            "settlement_sources=COALESCE(settlement_sources, ?) WHERE ticker=?",
            (r.get("rules_primary"), r.get("rules_secondary"), r.get("status"),
             r.get("result"), r.get("expiration_value"), r.get("settlement_sources"),
             ticker))
        stats["applied"] += 1
    conn.commit()
    return stats


def settled_rule_universe(conn) -> dict:
    """How many contracts can now be interpreted, by category.

    Reported in the run summary so 'we have no interpretable contracts' is a
    visible number rather than an inference from silence.
    """
    rows = conn.execute(
        "SELECT category, COUNT(*) n, SUM(CASE WHEN rules_primary IS NOT NULL "
        "AND TRIM(rules_primary) != '' THEN 1 ELSE 0 END) with_rules "
        "FROM markets GROUP BY category ORDER BY n DESC LIMIT 20").fetchall()
    return {r["category"]: {"markets": r["n"], "with_rules": r["with_rules"] or 0}
            for r in rows}
