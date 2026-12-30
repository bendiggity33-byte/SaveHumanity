"""Accounting reconciliation for the Kalshi DEMO account (session arena/e1d5d193, Priority 2).

Three different things are reported, and they are never added together:

1. **Actual demo-account activity** — rows in ``trades`` that were actually sent
   to the Kalshi demo API (``kalshi_order_id`` present). Realized P&L is what the
   pipeline recorded; fees are *estimated* from the published schedule and shown
   separately, because the recorded P&L is gross of fees (see finding A2).
2. **Counterfactual signal ROI** — every stored signal held to settlement at one
   contract. Imported from ``signal_roi``; it is a research metric, not money.
3. **Backtest ROI** — produced by the backtest tournament, outside this module.

Lifecycle states (mapped from the values the code really writes):

    placed_local  – row written before/without a successful exchange send
    resting       – exchange accepted, not filled
    executed      – exchange reports filled; contracts held
    closed        – exited (sell booked) ; pnl recorded
    settled       – held to a verified result ; pnl recorded
    canceled      – unfilled order canceled (pnl 0)
    rejected/expired/cancelled – exchange refused or expired before a fill

Integrity checks return counts and the offending ids so that a reader can open
each one. Read-only: the database is opened ``mode=ro``.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .kalshi_fees__sh22b68fa5 import taker_fee_usd

LIFECYCLE_ORDER = ["placed_local", "resting", "executed", "closed", "settled", "canceled",
                   "rejected", "expired", "cancelled"]
CLOSED_LIKE = ("closed", "settled")
DEFAULT_DB = Path("data/savehumanity.db")
OUT_JSON = Path("data/audit/accounting_reconciliation_latest.json")
OUT_MD = Path("reports/ACCOUNTING_RECONCILIATION.md")


def _fee(price: float, contracts: int) -> float:
    if not contracts or not (0.0 < price < 1.0):
        return 0.0
    return float(taker_fee_usd(round(float(price), 4), int(contracts)))


def lifecycle(conn: sqlite3.Connection) -> dict:
    """Counts and capital by status, from the trades table only."""
    rows = conn.execute(
        "SELECT status, COUNT(*) n, COALESCE(SUM(contracts),0) c, "
        "COALESCE(SUM(contracts*price_usd),0) notional, "
        "COALESCE(SUM(CASE WHEN pnl_usd IS NOT NULL THEN pnl_usd ELSE 0 END),0) pnl "
        "FROM trades GROUP BY status").fetchall()
    by = {str(r[0]): {"trades": r[1], "contracts": int(r[2]), "notional_usd": round(float(r[3]), 4),
                      "recorded_pnl_usd": round(float(r[4]), 4)} for r in rows}
    ordered = {k: by.get(k, {"trades": 0, "contracts": 0, "notional_usd": 0.0, "recorded_pnl_usd": 0.0})
               for k in LIFECYCLE_ORDER}
    for k, v in by.items():
        if k not in ordered:
            ordered[k] = v
    return ordered


def _trade_rows(conn: sqlite3.Connection) -> list[dict]:
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]


def actual_activity(conn: sqlite3.Connection) -> dict:
    trades = _trade_rows(conn)
    sent = [t for t in trades if t.get("kalshi_order_id")]
    filled = [t for t in sent if t["status"] in ("executed",) + CLOSED_LIKE]
    closed = [t for t in trades if t["status"] in CLOSED_LIKE and t.get("pnl_usd") is not None]
    closed.sort(key=lambda t: (t.get("settled_at") or 0.0, t["id"]))

    recorded = sum(float(t["pnl_usd"]) for t in closed)
    # Fees are split by basis so realized net never mixes in unrealized costs.
    realized_fee = 0.0   # entry + exit fees on CLOSED trades (matches recorded pnl)
    open_entry_fee = 0.0  # entry fees on positions still held (unrealized cost)
    for t in trades:
        c = int(t["contracts"] or 0)
        px = float(t["price_usd"] or 0)
        if t["status"] in CLOSED_LIKE and t.get("pnl_usd") is not None:
            realized_fee += _fee(px, c)
            if t["status"] == "closed" and c:
                exit_px = px + float(t["pnl_usd"]) / c
                if 0.0 < exit_px < 1.0:
                    realized_fee += _fee(exit_px, c)
        elif t["status"] == "executed" and t.get("kalshi_order_id"):
            open_entry_fee += _fee(px, c)
    est_fee = realized_fee
    capital_open = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0)
                       for t in trades if t["status"] == "executed")
    reserved_resting = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0)
                           for t in trades if t["status"] == "resting")
    # drawdown over realized (recorded) P&L in settlement order
    peak = cum = worst = 0.0
    for t in closed:
        cum += float(t["pnl_usd"])
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    n_closed = len(closed)
    wins = sum(1 for t in closed if float(t["pnl_usd"]) > 0)
    return {
        "trades_total": len(trades),
        "sent_to_exchange": len(sent),
        "filled_or_exited": len(filled),
        "closed_or_settled_with_pnl": n_closed,
        "wins": wins,
        "recorded_realized_pnl_usd_gross_of_fees": round(recorded, 4),
        "estimated_fees_usd": round(est_fee, 4),
        "estimated_net_pnl_usd": round(recorded - est_fee, 4),
        "estimated_entry_fees_on_open_positions_usd": round(open_entry_fee, 4),
        "realized_roi_on_notional_closed": (round(recorded / sum(float(t["contracts"]) * float(t["price_usd"]) for t in closed), 4)
                                            if closed and sum(float(t["contracts"]) * float(t["price_usd"]) for t in closed) > 0 else None),
        "open_filled_cost_basis_usd": round(capital_open, 4),
        "resting_reserved_usd": round(reserved_resting, 4),
        "max_drawdown_realized_usd": round(worst, 4),
        "pnl_basis_note": ("recorded pnl is computed by the pipeline from quoted/settled prices, "
                           "not from exchange fill prices, and excludes fees; estimated fees use the "
                           "published taker schedule on entry and exit fills (assumption)."),
    }


def integrity_checks(conn: sqlite3.Connection) -> list[dict]:
    trades = _trade_rows(conn)
    checks = []

    def add(cid, text, ids, severity="FLAG"):
        checks.append({"id": cid, "check": text, "violations": len(ids),
                       "ids": sorted(ids)[:25],
                       "status": "PASS" if not ids else severity})

    dup_coid = {}
    for t in trades:
        dup_coid.setdefault(t["client_order_id"], []).append(t["id"])
    add("D1", "duplicate client_order_id (double-send risk)",
        [i for v in dup_coid.values() if len(v) > 1 for i in v], "FAIL")

    dup_oid = {}
    for t in trades:
        if t.get("kalshi_order_id"):
            dup_oid.setdefault(t["kalshi_order_id"], []).append(t["id"])
    add("D2", "duplicate kalshi_order_id (one exchange order recorded twice)",
        [i for v in dup_oid.values() if len(v) > 1 for i in v], "FAIL")

    open_by_event: dict[str, list[int]] = {}
    for t in trades:
        if t["status"] in ("executed", "resting"):
            ev = (t.get("ticker") or "").rsplit("-", 1)[0]
            open_by_event.setdefault(ev, []).append(t["id"])
    add("D3", "more than one open position on the same game (one-position-per-event rule)",
        [i for v in open_by_event.values() if len(v) > 1 for i in v], "FAIL")

    add("D4", "closed/settled rows without recorded pnl (unreconciled)",
        [t["id"] for t in trades if t["status"] in CLOSED_LIKE and t.get("pnl_usd") is None])

    add("D5", "placed_local rows that carry an exchange order id (inconsistent state)",
        [t["id"] for t in trades if t["status"] == "placed_local" and t.get("kalshi_order_id")], "FAIL")

    add("D6", "exited (closed) by quoted price with no confirmed sell fill (fill price not reconciled)",
        [t["id"] for t in trades if t["status"] == "closed" and t.get("exit_reason")
         and "exit_coid=" in str(t["exit_reason"])],
        "FLAG")

    settled_ids = {int(r[0]) for r in conn.execute(
        "SELECT trade_id FROM settlements WHERE trade_id IS NOT NULL")}
    unsettled_resolved = []
    for t in trades:
        if t["status"] == "executed" and t["id"] not in settled_ids:
            unsettled_resolved.append(t["id"])
    add("D7", "executed positions with no settlement row (settlement reconciliation pending)",
        unsettled_resolved)

    sig_ids = {int(r[0]) for r in conn.execute("SELECT id FROM signals")}
    add("D8", "trades whose signal_id does not exist (orphan)",
        [t["id"] for t in trades if t.get("signal_id") is not None and int(t["signal_id"]) not in sig_ids], "FAIL")

    add("D9", "invalid contracts or price (must be >0 contracts and 0<price<1)",
        [t["id"] for t in trades if not (int(t["contracts"] or 0) > 0 and 0.0 < float(t["price_usd"] or 0) < 1.0)],
        "FAIL")

    n_settlements = conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0]
    n_settled_status = sum(1 for t in trades if t["status"] == "settled")
    add("D10", "settled trades vs settlements-table rows (must match)",
        [] if n_settlements == n_settled_status else [0], "FLAG")
    checks[-1]["detail"] = {"settlements_rows": int(n_settlements), "settled_status_rows": n_settled_status}
    return checks


def build(conn: sqlite3.Connection, signal_roi_totals: dict | None = None) -> dict:
    conn.row_factory = sqlite3.Row
    payload = {
        "lifecycle": lifecycle(conn),
        "actual_demo_account": actual_activity(conn),
        "integrity": integrity_checks(conn),
        "counterfactual_signal_roi": None,
        "labels": {
            "actual_demo_account": "Real demo-API orders in the trades table. Money-like, but DEMO.",
            "counterfactual_signal_roi": "Every stored signal at one contract, held to settlement. Research metric, NOT trades.",
            "backtest_roi": "Produced by the backtest tournament; never mixed with either of the above.",
        },
    }
    if signal_roi_totals:
        payload["counterfactual_signal_roi"] = {
            k: signal_roi_totals.get(k) for k in
            ("n", "unique_events", "unique_markets", "roi", "pnl_usd", "stake_usd", "p_value",
             "naive_p_value", "roi_ci95_event_bootstrap")}
    return payload


def render_markdown(p: dict) -> str:
    a = p["actual_demo_account"]
    L = ["# Accounting reconciliation — Kalshi DEMO account", "",
         "_Generated by `python -m savehumanity.accounting_reconciliation`. Read-only over the canonical DB. "
         "Three sources are shown separately and must never be summed._", "",
         "## 1. Actual demo-account activity (orders sent to the Kalshi demo API)", "",
         f"* Trades recorded: **{a['trades_total']}**; sent to the exchange: **{a['sent_to_exchange']}**; "
         f"filled or exited: **{a['filled_or_exited']}**.",
         f"* Closed/settled with a recorded P&L: **{a['closed_or_settled_with_pnl']}** "
         f"(wins {a['wins']}).",
         f"* Recorded realized P&L (**gross of fees**): **${a['recorded_realized_pnl_usd_gross_of_fees']:.2f}**.",
         f"* Estimated fees on entry/exit fills (published taker schedule, assumption): **${a['estimated_fees_usd']:.2f}**.",
         f"* Estimated net realized P&L (closed trades only): **${a['estimated_net_pnl_usd']:.2f}**.",
         f"* Estimated entry fees on still-open positions (unrealized cost, not in the figures above): "
         f"**${a['estimated_entry_fees_on_open_positions_usd']:.2f}**.",
         f"* Open filled cost basis: **${a['open_filled_cost_basis_usd']:.2f}**; resting (unfilled, reserved): "
         f"**${a['resting_reserved_usd']:.2f}**.",
         f"* Max realized drawdown: **${a['max_drawdown_realized_usd']:.2f}**.",
         f"* Note: {a['pnl_basis_note']}", "",
         "### Lifecycle by status", "",
         "| status | trades | contracts | notional $ | recorded pnl $ |", "|---|---|---|---|---|"]
    for k, v in p["lifecycle"].items():
        L.append(f"| {k} | {v['trades']} | {v['contracts']} | {v['notional_usd']:.2f} | {v['recorded_pnl_usd']:.2f} |")
    L += ["", "## 2. Integrity checks", "",
          "| id | check | violations | status | ids (first 25) |", "|---|---|---|---|---|"]
    for c in p["integrity"]:
        L.append(f"| {c['id']} | {c['check']} | {c['violations']} | {c['status']} | "
                 f"{', '.join(str(i) for i in c['ids']) or '—'} |")
    cf = p.get("counterfactual_signal_roi")
    L += ["", "## 3. Counterfactual signal ROI (research metric, NOT demo-account money)", ""]
    if cf:
        def _p(x):
            return "n/a" if x is None else f"{x:.3g}"
        ci = cf.get("roi_ci95_event_bootstrap")
        ci_s = "n/a" if not ci else f"[{ci[0]*100:+.1f}%, {ci[1]*100:+.1f}%]"
        roi_s = "n/a" if cf.get("roi") is None else f"{cf['roi']*100:+.1f}%"
        L.append(f"* {cf['n']} signals on {cf['unique_events']} unique games; ROI {roi_s}; "
                 f"game-clustered p {_p(cf['p_value'])}; naive signal-level p {_p(cf['naive_p_value'])}; "
                 f"ROI 95% CI (game bootstrap) {ci_s}.")
    else:
        L.append("* Not computed in this run.")
    L += ["", "## 4. Backtest ROI", "", "* Reported only by the backtest tournament; never combined with the figures above.", ""]
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--print", action="store_true")
    a = ap.parse_args(argv)
    conn = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        totals = None
        try:
            from . import signal_roi as sr
            totals = sr.build(a.db, sr.DEFAULT_FINALS_DB, conn=conn)["totals"]
        except Exception:
            totals = None
        payload = build(conn, totals)
    finally:
        conn.close()
    if a.print:
        print(render_markdown(payload))
    else:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
        OUT_MD.parent.mkdir(parents=True, exist_ok=True)
        OUT_MD.write_text(render_markdown(payload))
        print(f"wrote {OUT_JSON} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
