"""Exchange-resolution settlement planner/applier (session sh_4b843912).

Kalshi's own settled-market ``result`` (yes/no) is stored by
kalshi_markets.ingest_resolutions into market_resolutions — but until now
NOTHING consumed it: trades whose events have no verified official final
(market-slate events by construction) could never settle, so realized demo
ROI stayed exactly 0 while 8 positions rested past their events.

This module closes that loop HONESTLY and separately from official-final
settlement (settlement.py, unchanged):
* outcome comes from the EXCHANGE's settlement result for that ticker —
  the authority that actually pays demo contracts;
* every applied row is labeled ``kalshi_demo_resolution`` in
  settlements.verified_source and in the trade's exit_reason, so
  official-final settlements and exchange-resolution settlements are
  never conflated in reports;
* dry-run is the default planner: pipeline live mode reports what WOULD
  settle; writes require Config.settle_from_kalshi_resolutions=True
  (owner policy decision, default OFF — frozen specs promise
  official-final settlement; see LIMITATIONS / Issue #97 family).
* was_order_sent guard applies (never settle an order never sent).
"""
from __future__ import annotations

import time
from datetime import datetime, timezone

from .ledger import append_entry
from .order_lifecycle import effective_fill, fills_map
from .settlement import _already_settled, _settlement_pnl, was_order_sent


def _evidence_epoch(v) -> float | None:
    """settlement_ts is stored as ISO-8601 text (e.g.
    '2026-12-28T07:02:19.041592Z'), not epoch float — the same latent
    crash class fixed in the session sh5b82e809 replay (`_to_epoch`).
    Returns epoch seconds or None when absent/unparseable."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _plan_rows(conn, now_ts: float) -> list[dict]:
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    rows = conn.execute(
        "SELECT t.id, t.ticker, t.side, t.contracts, t.price_usd, t.source, "
        "t.kalshi_order_id, t.status, t.placed_at, r.result, r.settlement_ts "
        "FROM trades t JOIN market_resolutions r ON r.ticker = t.ticker "
        "WHERE " + open_status_sql("t.status") + " AND r.result IN ('yes','no')",
        OPEN_TRADE_STATUSES).fetchall()
    fmap = fills_map(conn, [t["id"] for t in rows])
    plan = []
    for t in rows:
        if _already_settled(conn, t["id"]):
            plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SKIP_ALREADY_SETTLED"})
            continue
        if not was_order_sent(t):
            plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SKIP_UNSENT"})
            continue
        # SENT != FILLED: an accepted/resting order with zero confirmed
        # fills holds nothing to settle (Priority 1). Partial fills
        # settle their filled quantity only.
        _td = {k: t[k] for k in t.keys()}
        eff = effective_fill(_td, fmap.get(t["id"]))
        if eff["filled_contracts"] <= 0:
            plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SKIP_UNFILLED",
                         "db_status": t["status"], "fill_basis": eff["fill_basis"],
                         "ordered_contracts": t["contracts"]})
            continue
        # Lookahead guard (session sh5b82e809): resolution evidence that
        # predates order placement can never settle this trade (stale or
        # mismatched row). Missing/unparseable evidence keeps prior
        # behavior — result presence from the exchange is itself evidence
        # of settlement, and Kalshi cannot settle before close.
        ev_ts = _evidence_epoch(t["settlement_ts"])
        placed = _evidence_epoch(t["placed_at"])
        if ev_ts is not None and placed is not None and ev_ts <= placed:
            plan.append({"trade_id": t["id"], "ticker": t["ticker"],
                         "action": "SKIP_PREDATES_ORDER",
                         "evidence_ts": ev_ts, "placed_at": placed})
            continue
        result = str(t["result"]).lower()
        side = (t["side"] or "yes").lower()
        won = (result == "yes") == (side == "yes")
        contracts = int(t["contracts"] or 0)
        price = float(t["price_usd"] or 0)
        money = _settlement_pnl(won=won, price=price,
                                filled_contracts=float(eff["filled_contracts"]),
                                fees_known_usd=eff["fees_known_usd"])
        plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SETTLE",
                     "result": result, "side": side, "won": won,
                     "outcome": "win" if won else "loss",
                     "pnl_usd": money["pnl_usd"], "gross_pnl_usd": money["gross_pnl_usd"],
                     "fees_usd_known": money["fees_usd"], "fee_basis": eff["fee_basis"],
                     "filled_contracts": float(eff["filled_contracts"]),
                     "ordered_contracts": contracts, "fill_basis": eff["fill_basis"],
                     "settlement_ts": t["settlement_ts"]})
    return plan


def settle_from_resolutions(conn, *, dry_run: bool = True,
                            now_ts: float | None = None) -> dict:
    """Plan (dry_run) or apply exchange-resolution settlements for open trades.

    Returns {"dry_run": bool, "planned": [...], "settled": [...]}. In
    dry-run mode NOTHING is written. Applied settlements update the trade,
    insert a settlements row (verified_source='kalshi_demo_resolution'),
    and append a hash-chained ledger entry."""
    now_ts = time.time() if now_ts is None else float(now_ts)
    plan = _plan_rows(conn, now_ts)
    settled = []
    if not dry_run:
        for item in plan:
            if item["action"] != "SETTLE":
                continue
            if _already_settled(conn, item["trade_id"]):
                continue  # never double-settle (Priority 1)
            cur = conn.execute(
                "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                "exit_reason=? WHERE id=? AND status IN "
                "('pending','accepted','open','resting','matched','executed','filled','placed','placed_local')",
                (now_ts, item["outcome"], item["pnl_usd"],
                 f"settled {item['filled_contracts']:g} confirmed-filled of "
                 f"{item['ordered_contracts']} ordered contracts from Kalshi demo "
                 f"resolution result={item['result']} "
                 f"(exchange-settled; official-final settlement unchanged)", item["trade_id"]))
            if cur.rowcount != 1:
                continue
            conn.execute(
                "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
                "VALUES(?,?,?,?,?,?)",
                (item["trade_id"], None, now_ts, "kalshi_demo_resolution",
                 item["outcome"], item["pnl_usd"]))
            append_entry(conn, "resolution_settlement",
                         {"trade_id": item["trade_id"], "ticker": item["ticker"],
                          "result": item["result"], "outcome": item["outcome"],
                          "pnl_usd": item["pnl_usd"], "gross_pnl_usd": item["gross_pnl_usd"],
                          "fees_usd_known": item["fees_usd_known"], "fee_basis": item["fee_basis"],
                          "filled_contracts": item["filled_contracts"],
                          "ordered_contracts": item["ordered_contracts"],
                          "fill_basis": item["fill_basis"],
                          "verified_source": "kalshi_demo_resolution"}, ts=now_ts)
            settled.append(item)
        conn.commit()
    return {"dry_run": dry_run, "planned": plan, "settled": settled}
