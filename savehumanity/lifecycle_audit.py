"""Read-only trade-lifecycle audit (Priority 1, session arena/d141beb3).

Applies the corrected accounting rules to an existing SQLite DB WITHOUT
writing to it (the DB is opened ``mode=ro``) and reports:

* every open/closed trade's status, ordered vs confirmed-held contracts and
  the basis on which the confirmed quantity was established;
* open exposure that has NO confirmed fill (reserved, not yet a position);
* realized P&L that rests on an unconfirmed basis (legacy inference);
* duplicate settlements, settled trades without a settlement row, and
  ledger hash-chain integrity;
* the latest demo reconciliation artifact, if present, for comparison.

Usage::

    python3 -m savehumanity.lifecycle_audit --db data/savehumanity.db \
        --out data/audit/lifecycle_audit_latest.json

Exit code 0 always when the audit ran; the JSON's ``verdict`` carries the
judgement. Nothing here places, cancels or settles an order.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

from .db import OPEN_TRADE_STATUSES
from .ledger import verify_chain
from .order_lifecycle import CLOSED, CONFIRMED_BASES, legacy_quantity

_OPEN_DEFAULT = OPEN_TRADE_STATUSES


def _open_db(path: str | Path) -> sqlite3.Connection:
    p = Path(path).resolve()
    conn = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _has_table(conn, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


def audit(conn: sqlite3.Connection, reconcile_path: str | Path | None = None) -> dict:
    trades = conn.execute("SELECT * FROM trades ORDER BY id").fetchall()
    has_fills = _has_table(conn, "trade_fills")
    fills = {}
    if has_fills:
        fills = {r["trade_id"]: r for r in conn.execute("SELECT * FROM trade_fills").fetchall()}

    by_status: dict[str, dict] = {}
    rows = []
    for t in trades:
        fr = fills.get(t["id"])
        if fr is not None:
            held = int(fr["filled_contracts"] or 0) - int(fr["exit_filled_contracts"] or 0)
            held = max(0, held)
            basis = str(fr["fill_basis"] or "exchange_fill_count")
        else:
            held, basis = legacy_quantity(t)
        bucket = by_status.setdefault(t["status"] or "", {"trades": 0, "ordered": 0, "confirmed_held": 0})
        bucket["trades"] += 1
        bucket["ordered"] += int(t["contracts"] or 0)
        bucket["confirmed_held"] += held
        rows.append({
            "trade_id": t["id"], "ticker": t["ticker"], "status": t["status"], "source": t["source"],
            "ordered_contracts": int(t["contracts"] or 0), "held_contracts": held,
            "confirmed": basis in CONFIRMED_BASES, "fill_basis": basis,
            "pnl_usd": t["pnl_usd"], "outcome": t["outcome"],
            "kalshi_order_id": t["kalshi_order_id"],
        })

    open_rows = [r for r in rows if r["status"] in _OPEN_DEFAULT]
    unconfirmed_open = [r for r in open_rows if not r["confirmed"] and r["ordered_contracts"] > 0]
    closed_rows = [r for r in rows if r["status"] in (CLOSED, "settled")]
    unconfirmed_pnl = [r for r in closed_rows if r["pnl_usd"] is not None and not r["confirmed"]]

    settlements_per_trade = {}
    if _has_table(conn, "settlements"):
        for r in conn.execute("SELECT trade_id, COUNT(*) AS n FROM settlements GROUP BY trade_id"):
            settlements_per_trade[r["trade_id"]] = r["n"]
    duplicate_settlements = sorted(k for k, v in settlements_per_trade.items() if v > 1)
    settled_without_row = sorted(r["trade_id"] for r in rows
                                 if r["status"] == "settled" and settlements_per_trade.get(r["trade_id"], 0) == 0)

    chain = verify_chain(conn) if _has_table(conn, "ledger") else {"ok": None, "reason": "no ledger"}

    reconcile = None
    if reconcile_path and Path(reconcile_path).exists():
        reconcile = json.loads(Path(reconcile_path).read_text())

    issues = []
    if duplicate_settlements:
        issues.append(f"{len(duplicate_settlements)} trades have more than one settlement row")
    if settled_without_row:
        issues.append(f"{len(settled_without_row)} settled trades lack a settlement row")
    if chain.get("ok") is False:
        issues.append(f"ledger hash chain broken: {chain.get('reason')}")
    if unconfirmed_pnl:
        issues.append(f"{len(unconfirmed_pnl)} closed/settled trades carry P&L on an unconfirmed basis")
    if unconfirmed_open:
        issues.append(f"{len(unconfirmed_open)} open trades have no confirmed fill (not counted as held)")
    if reconcile and reconcile.get("mismatch"):
        issues.append("latest demo reconciliation reports a DB/exchange mismatch")

    verdict = "CLEAN" if not issues else "ISSUES_FOUND"
    if not has_fills:
        verdict = "LEGACY_SCHEMA_INFERRED"
    payload = {
        "verdict": verdict,
        "issues": issues,
        "trade_count": len(rows),
        "by_status": by_status,
        "open_trades": len(open_rows),
        "open_unconfirmed": len(unconfirmed_open),
        "open_unconfirmed_ordered_contracts": sum(r["ordered_contracts"] for r in unconfirmed_open),
        "closed_or_settled_unconfirmed_pnl": len(unconfirmed_pnl),
        "unconfirmed_pnl_sum_usd": round(sum(float(r["pnl_usd"] or 0) for r in unconfirmed_pnl), 2),
        "confirmed_pnl_sum_usd": round(sum(float(r["pnl_usd"] or 0) for r in closed_rows if r["confirmed"]), 2),
        "duplicate_settlements": duplicate_settlements,
        "settled_without_settlement_row": settled_without_row,
        "ledger": chain,
        "reconciliation_artifact": {"path": str(reconcile_path), "mismatch": reconcile.get("mismatch"),
                                    "demo_orders": reconcile.get("demo_orders"),
                                    "db_open_trades": reconcile.get("db_open_trades")} if reconcile else None,
        "trades": rows,
    }
    body = json.dumps(payload, sort_keys=True, default=str)
    payload["payload_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return payload


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--reconcile", default="data/auth_checks/reconcile_latest.json")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)
    conn = _open_db(args.db)
    try:
        payload = audit(conn, args.reconcile)
    finally:
        conn.close()
    text = json.dumps(payload, indent=2, sort_keys=True, default=str)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n")
    summary = {k: payload[k] for k in ("verdict", "trade_count", "by_status", "open_unconfirmed",
                                       "open_unconfirmed_ordered_contracts",
                                       "closed_or_settled_unconfirmed_pnl",
                                       "unconfirmed_pnl_sum_usd", "confirmed_pnl_sum_usd", "issues")}
    print(json.dumps(summary, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
