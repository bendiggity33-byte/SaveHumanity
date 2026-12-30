"""Reconcile ledger trades with actual Kalshi demo fills and orders (session be3d297b).

Why: the ledger recorded the *requested* size and the *limit* price, and the first
exchange status. Checked against the committed demo fills
(``research/arena-22b68fa5/fills_fee_check``), 8 rows marked ``resting`` were fully
filled and one entry price was wrong (limit 0.02, fill 0.01). This module writes the
exchange's own record of executed quantity, fill price and fee onto each trade, so
settlement and P&L only ever use confirmed executed quantity.

Safety:
* ``dry_run=True`` is the default and writes NOTHING.
* Only GET endpoints are used (``/portfolio/fills`` and order listings); no order
  can be placed, amended or cancelled by this module.
* Every applied change is recorded in the hash-chained ledger as one
  ``fill_reconciliation`` entry (with the input fingerprint), so the correction is
  auditable and reproducible.
* A trade is only promoted to a confirmed quantity when the exchange evidence says
  so. Disagreements are reported, never silently overwritten.
"""
from __future__ import annotations

import hashlib
import json
import time

from .ledger import append_entry
from .order_lifecycle import (CANCELLED_UNFILLED, FILLED, aggregate_fills,
                              reconcile_trade)


def fetch_fills(client, *, max_pages: int = 50, page_limit: int = 200) -> list[dict]:
    """Paginate GET /portfolio/fills (read-only). Raises on transport failure so the
    caller never mistakes a failed listing for 'no fills'."""
    out: list[dict] = []
    cursor = None
    for _ in range(max_pages):
        path = f"/portfolio/fills?limit={page_limit}"
        if cursor:
            path += f"&cursor={cursor}"
        resp = client.request("GET", path) or {}
        out.extend(resp.get("fills") or [])
        cursor = resp.get("cursor") or None
        if not cursor:
            return out
    raise RuntimeError(f"fills pagination exceeded {max_pages} pages; listing incomplete")


def fetch_orders(client, *, statuses=("resting", "executed", "canceled"),
                 max_pages: int = 50) -> list[dict]:
    """Order listings for each status (read-only)."""
    out: list[dict] = []
    seen: set[str] = set()
    for st in statuses:
        resp = client.get_orders(status=st) or {}
        for o in (resp.get("orders") or []) if isinstance(resp, dict) else []:
            oid = o.get("order_id") if isinstance(o, dict) else None
            if oid and oid not in seen:
                seen.add(oid)
                out.append(o)
    return out


def input_fingerprint(fills, orders) -> str:
    """Stable digest of the exchange evidence consumed (order-independent)."""
    canon = json.dumps({"fills": sorted((json.dumps(f, sort_keys=True, default=str) for f in fills or [])),
                        "orders": sorted((json.dumps(o, sort_keys=True, default=str) for o in orders or []))},
                       sort_keys=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def _status_for(state: str, db_status: str) -> str | None:
    """Status to write, or None to leave the DB status alone.

    Only the unambiguous transitions are made: a resting trade that the exchange shows
    fully filled becomes 'executed'; a resting trade cancelled with no fill becomes
    'cancelled' (no position). Partial fills keep the trade open ('resting'), with the
    confirmed quantity recorded separately."""
    if db_status == "resting" and state == FILLED:
        return "executed"
    if db_status == "resting" and state == CANCELLED_UNFILLED:
        return "cancelled"
    return None


def sell_fill_tickers(fills) -> set[str]:
    """Tickers with at least one sell fill. The single exit-evidence rule shared by the
    reconciler and the accounting report (ticker-level: fills carry no client order id)."""
    return {str(f.get("ticker")) for f in fills or []
            if isinstance(f, dict) and str(f.get("action") or "").lower() == "sell"}


def reconcile_fills(conn, *, fills, orders, dry_run: bool = True,
                    now_ts: float | None = None) -> dict:
    """Compare every order-bearing trade with exchange evidence; apply if not dry_run."""
    now_ts = time.time() if now_ts is None else float(now_ts)
    agg = aggregate_fills(fills)
    order_by_id = {o["order_id"]: o for o in orders or [] if isinstance(o, dict) and o.get("order_id")}
    rows = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    # Exit evidence: sell fills per ticker (an exit order id on the trade also counts).
    sell_tickers = sell_fill_tickers(fills)
    changes, unchanged, discrepancies, unmatched_closed = [], [], [], []
    for t in rows:
        if not t.get("kalshi_order_id"):
            continue
        rec = reconcile_trade(t, order_by_id.get(t["kalshi_order_id"]), agg)
        if str(t.get("status") or "") == "closed" and t.get("pnl_usd") is not None:
            if not (t.get("exit_order_id") or str(t.get("ticker")) in sell_tickers):
                # A 'closed' P&L with no exit evidence is a claim, not a fact: flag it.
                unmatched_closed.append({
                    "trade_id": t["id"], "ticker": t["ticker"], "status": t["status"],
                    "db_pnl_usd": t["pnl_usd"],
                    "note": "closed with realized P&L but no exit order or sell fill found for this ticker"})
        if not rec.get("has_evidence"):
            # No exchange quantity evidence for this order: report, never write.
            unchanged.append({"trade_id": t["id"], "ticker": t["ticker"], "db_status": t["status"],
                              "lifecycle_state": rec.get("lifecycle_state"), "issues": rec.get("issues", [])})
            continue
        new_status = _status_for(rec.get("exchange_state", ""), str(t.get("status") or ""))
        upd = {
            "filled_contracts": rec["confirmed_qty"],
            "fill_price_usd": rec.get("fill_price_usd"),
            "fill_basis": rec.get("fill_basis"),
            "entry_fee_usd": rec.get("entry_fee_usd"),
            "lifecycle_state": rec.get("lifecycle_state"),
        }
        if new_status:
            upd["status"] = new_status
        diff = {k: {"from": t.get(k), "to": v} for k, v in upd.items()
                if t.get(k) != v and not (isinstance(v, float) and t.get(k) is not None
                                          and abs(float(t.get(k)) - v) < 1e-9)}
        if rec.get("issues"):
            discrepancies.append({"trade_id": t["id"], "ticker": t["ticker"], "issues": rec["issues"],
                                  "exchange_state": rec.get("exchange_state")})
        if not diff:
            unchanged.append({"trade_id": t["id"], "ticker": t["ticker"], "db_status": t["status"],
                              "lifecycle_state": rec.get("lifecycle_state")})
            continue
        changes.append({"trade_id": t["id"], "ticker": t["ticker"], "order_id": t["kalshi_order_id"],
                        "exchange_state": rec.get("exchange_state"), "diff": diff})
        if not dry_run:
            sets = ", ".join(f"{k}=?" for k in upd)
            conn.execute(f"UPDATE trades SET {sets} WHERE id=?", (*upd.values(), t["id"]))
    fp = input_fingerprint(fills, orders)
    summary = {"dry_run": bool(dry_run), "input_fingerprint": fp, "n_fills": len(fills or []),
               "n_orders": len(orders or []), "n_trades_with_order": sum(1 for t in rows if t.get("kalshi_order_id")),
               "n_changes": len(changes), "n_unchanged": len(unchanged),
               "n_discrepancies": len(discrepancies), "n_closed_without_evidence": len(unmatched_closed)}
    if not dry_run and changes:
        conn.commit()
        append_entry(conn, "fill_reconciliation",
                     {"input_fingerprint": fp, "n_changes": len(changes),
                      "trade_ids": [c["trade_id"] for c in changes]}, ts=now_ts)
    return {"summary": summary, "changes": changes, "discrepancies": discrepancies,
            "closed_without_evidence": unmatched_closed, "unchanged": unchanged}


def reconcile_live(conn, client, *, dry_run: bool = True) -> dict:
    """Live path: fetch fills + orders from the DEMO client (GET only), then reconcile."""
    fills = fetch_fills(client)
    orders = fetch_orders(client)
    return reconcile_fills(conn, fills=fills, orders=orders, dry_run=dry_run)
