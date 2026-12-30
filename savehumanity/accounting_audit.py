"""Read-only accounting audit: classify every trade's P&L by evidence (session 454d39a0).

Purpose (Priority 1, directive): never present unfilled or unconfirmed orders as
trades, and never mix actual, synthetic, legacy-inferred and counterfactual
numbers into one profitability figure. This module reads the trade ledger and
assigns each trade exactly one evidence class. It never writes to the DB; the
database is opened ``mode=ro`` so the audit cannot change what it measures.

Evidence classes (``pnl_class``):

* ``EXCHANGE_CONFIRMED_EXIT``   exit sell confirmed filled by the exchange (new path).
* ``EXCHANGE_CONFIRMED_FILL``   settled on a confirmed exchange fill field.
* ``LEGACY_STATUS_INFERRED``    settled/held; exchange status 'executed' with an order id,
                                fill quantity inferred from the requested size.
* ``SYNTHETIC_MOCK``            offline mock source; never actual performance.
* ``UNCONFIRMED_EXIT_PNL``      realized P&L booked from an exit with no fill confirmation
                                (legacy exit path). EXCLUDED from actual ROI.
* ``UNCONFIRMED_SETTLEMENT``    settled without any fill evidence. EXCLUDED; should not exist.
* ``NO_REALIZED_PNL``           open, unfilled or cancelled-unfilled: no P&L claimed.

Counterfactual signal ROI is NOT computed here; see ``signal_roi.py`` and keep
it in its own labelled section.
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from .order_lifecycle import (BASIS_COLUMN, BASIS_LEGACY_EXECUTED, BASIS_SYNTHETIC_MOCK,
                              confirmed_fill, fill_basis, order_state_of)

CLASSES = ("EXCHANGE_CONFIRMED_EXIT", "EXCHANGE_CONFIRMED_FILL", "LEGACY_STATUS_INFERRED",
           "SYNTHETIC_MOCK", "UNCONFIRMED_EXIT_PNL", "UNCONFIRMED_SETTLEMENT", "NO_REALIZED_PNL")
ACTUAL_CLASSES = ("EXCHANGE_CONFIRMED_EXIT", "EXCHANGE_CONFIRMED_FILL", "LEGACY_STATUS_INFERRED")


def open_readonly(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{Path(path)}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _has_column(conn, table: str, col: str) -> bool:
    return any(r[1] == col for r in conn.execute(f"PRAGMA table_info({table})"))


def classify_trade(row) -> dict:
    keys = set(row.keys())
    status = str(row["status"] or "")
    pnl = row["pnl_usd"]
    basis = fill_basis(row)
    confirmed = confirmed_fill(row)
    exit_reason = str(row["exit_reason"] or "") if "exit_reason" in keys else ""
    if pnl is None:
        cls = "NO_REALIZED_PNL"
    elif status == "closed":
        cls = ("EXCHANGE_CONFIRMED_EXIT" if "exit confirmed filled" in exit_reason
               else "UNCONFIRMED_EXIT_PNL")
    elif status == "settled":
        if basis == BASIS_SYNTHETIC_MOCK:
            cls = "SYNTHETIC_MOCK"
        elif basis == BASIS_COLUMN:
            cls = "EXCHANGE_CONFIRMED_FILL"
        elif basis == BASIS_LEGACY_EXECUTED:
            cls = "LEGACY_STATUS_INFERRED"
        else:
            cls = "UNCONFIRMED_SETTLEMENT"
    else:
        cls = "NO_REALIZED_PNL"
    return {
        "trade_id": row["id"], "ticker": row["ticker"], "status": status,
        "order_state": order_state_of(row), "fill_basis": basis,
        "requested_contracts": row["contracts"], "confirmed_contracts": confirmed,
        "price_usd": row["price_usd"], "pnl_usd": pnl, "pnl_class": cls,
        "strategy_id": row["strategy_id"], "source": row["source"],
        "kalshi_order_id": row["kalshi_order_id"],
        "signal_decision": row["signal_decision"] if "signal_decision" in keys else None,
    }


def audit(db_path: str | Path) -> dict:
    conn = open_readonly(db_path)
    try:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
        extra = [c for c in ("order_state", "filled_contracts", "fill_basis", "exit_reason")
                 if c in cols]
        select = ("SELECT t.*, s.decision AS signal_decision FROM trades t "
                  "LEFT JOIN signals s ON s.id = t.signal_id ORDER BY t.id")
        rows = conn.execute(select).fetchall()
        trades = [classify_trade(r) for r in rows]
        by_class = Counter(t["pnl_class"] for t in trades)
        pnl_by_class = defaultdict(float)
        for t in trades:
            if t["pnl_usd"] is not None:
                pnl_by_class[t["pnl_class"]] += float(t["pnl_usd"])
        status_counts = Counter(t["status"] for t in trades)
        unfilled_requested = sum(t["requested_contracts"] or 0 for t in trades
                                 if t["confirmed_contracts"] == 0 and t["status"] not in ("settled", "closed"))
        dup_orders = conn.execute(
            "SELECT COUNT(*) FROM (SELECT kalshi_order_id FROM trades WHERE kalshi_order_id IS NOT NULL "
            "GROUP BY kalshi_order_id HAVING COUNT(*)>1)").fetchone()[0]
        dup_settle = conn.execute(
            "SELECT COUNT(*) FROM (SELECT trade_id FROM settlements WHERE trade_id IS NOT NULL "
            "GROUP BY trade_id HAVING COUNT(*)>1)").fetchone()[0]
        resolved_but_open = conn.execute(
            "SELECT COUNT(*) FROM trades t JOIN market_resolutions r ON r.ticker=t.ticker "
            "WHERE t.status IN ('executed','resting','exit_pending') AND r.result IN ('yes','no')").fetchone()[0]
        bet_mismatch = [t["trade_id"] for t in trades if t["signal_decision"] != "BET"]
        actual_pnl = round(sum(pnl_by_class[c] for c in ACTUAL_CLASSES), 2)
        return {
            "module": "accounting-audit-v1",
            "db": str(db_path),
            "trade_count": len(trades),
            "status_counts": dict(status_counts),
            "class_counts": {c: by_class.get(c, 0) for c in CLASSES},
            "pnl_by_class_usd": {c: round(pnl_by_class[c], 2) for c in CLASSES},
            "actual_realized_pnl_usd": actual_pnl,
            "actual_realized_basis": "EXCHANGE_CONFIRMED_* and LEGACY_STATUS_INFERRED only",
            "unfilled_requested_contracts_not_held": unfilled_requested,
            "resolved_but_still_open": resolved_but_open,
            "duplicate_exchange_order_ids": dup_orders,
            "duplicate_settlements": dup_settle,
            "trades_not_linked_to_bet_signal": bet_mismatch,
            "trades": trades,
            "extra_columns_present": extra,
        }
    finally:
        conn.close()


def render_markdown(a: dict) -> str:
    L = []
    L.append("# Accounting audit (evidence-classified P&L)\n")
    L.append("Generated by `savehumanity/accounting_audit.py` (module `accounting-audit-v1`), "
             f"read-only against `{a['db']}`. Session `arena/454d39a0-savehumanity`.\n")
    L.append("## Headline (actual exchange-linked only)\n")
    L.append(f"- Trades recorded: **{a['trade_count']}** by status: {a['status_counts']}")
    L.append(f"- Actual realized P&L (exchange-confirmed or status-inferred, see classes): "
             f"**${a['actual_realized_pnl_usd']:.2f}**")
    L.append(f"- Requested contracts on orders NOT held (resting/unfilled): "
             f"**{a['unfilled_requested_contracts_not_held']}** (not trades; not settled)")
    L.append(f"- Resolved on the exchange but still open: **{a['resolved_but_still_open']}** "
             "(settlement has not applied; resolution settlement is default-OFF by policy)")
    L.append(f"- Duplicate exchange order ids: {a['duplicate_exchange_order_ids']}; "
             f"duplicate settlements: {a['duplicate_settlements']}")
    L.append(f"- Trades linked to a non-BET signal: {len(a['trades_not_linked_to_bet_signal'])} "
             f"{a['trades_not_linked_to_bet_signal']}\n")
    L.append("## Evidence classes\n")
    L.append("| class | trades | booked P&L (USD) | in actual ROI? |")
    L.append("|---|---:|---:|---|")
    actual = set(ACTUAL_CLASSES)
    for c in CLASSES:
        L.append(f"| {c} | {a['class_counts'][c]} | {a['pnl_by_class_usd'][c]:.2f} | "
                 f"{'yes' if c in actual else 'NO'} |")
    L.append("")
    L.append("`UNCONFIRMED_EXIT_PNL` is realized P&L written by the pre-fix exit path, which "
             "closed a position from a full-size SELL with no fill confirmation. It is kept "
             "(historical record, not deleted) and excluded from actual ROI.\n")
    L.append("## Per trade\n")
    L.append("| id | ticker | status | order state | fill basis | requested | confirmed | P&L | class | signal |")
    L.append("|---:|---|---|---|---|---:|---:|---:|---|---|")
    for t in a["trades"]:
        pnl = "" if t["pnl_usd"] is None else f"{t['pnl_usd']:.2f}"
        L.append(f"| {t['trade_id']} | {t['ticker']} | {t['status']} | {t['order_state']} | "
                 f"{t['fill_basis']} | {t['requested_contracts']} | {t['confirmed_contracts']:g} | "
                 f"{pnl} | {t['pnl_class']} | {t['signal_decision']} |")
    L.append("")
    L.append("Not included here: counterfactual signal ROI (see `reports/SIGNAL_ROI_RANKING.md`) "
             "and synthetic/backtest results. They are never merged with the figures above.\n")
    return "\n".join(L)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"))
    ap.add_argument("--json", default=None)
    ap.add_argument("--md", default=None)
    args = ap.parse_args(argv)
    a = audit(args.db)
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(a, indent=2, default=str), encoding="utf-8")
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(render_markdown(a), encoding="utf-8")
    print(json.dumps({k: a[k] for k in ("trade_count", "class_counts", "actual_realized_pnl_usd")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
