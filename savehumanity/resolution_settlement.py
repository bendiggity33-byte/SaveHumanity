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
from .settlement import was_order_sent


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
    from .order_lifecycle import classify_order, settlement_pnl
    # Explicit fill columns may not exist on a DB that has not been through
    # db.connect()'s migration (read-only planner used on raw files).
    _cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    _fill_sql = ", t.filled_contracts" if "filled_contracts" in _cols else ", NULL AS filled_contracts"
    rows = conn.execute(
        "SELECT t.id, t.ticker, t.side, t.contracts, t.price_usd, t.source, "
        "t.kalshi_order_id, t.status, t.placed_at, r.result, r.settlement_ts"
        + _fill_sql +
        " FROM trades t JOIN market_resolutions r ON r.ticker = t.ticker "
        "WHERE (" + open_status_sql("t.status") +
        " OR (t.status IN ('canceled','cancelled','expired') "
        "AND COALESCE(t.filled_contracts,0) > 0)) AND r.result IN ('yes','no')",
        OPEN_TRADE_STATUSES).fetchall()
    plan = []
    for t in rows:
        if not was_order_sent(t):
            plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SKIP_UNSENT"})
            continue
        # Priority 1: an accepted-but-unfilled order settles NOTHING. The
        # planner surfaces it as SKIP_UNFILLED so pipeline summaries count
        # it instead of silently booking hypothetical PnL.
        _cls = classify_order(t)
        if _cls["filled_contracts"] <= 0:
            plan.append({"trade_id": t["id"], "ticker": t["ticker"],
                         "action": "SKIP_UNFILLED", "lifecycle": _cls["lifecycle"],
                         "status": _cls["status"],
                         "ordered_contracts": _cls["ordered_contracts"],
                         "fill_basis": _cls["fill_basis"]})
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
        # Settle the CONFIRMED FILLED quantity only (Priority 1); the
        # full-order counterfactual is derivable from ordered_contracts.
        filled_qty = _cls["filled_contracts"]
        price = float(t["price_usd"] or 0)
        # Economics on the CONFIRMED FILLED quantity, NET of the taker fee
        # (2026-12-30 accounting fix); gross/fees travel alongside so the
        # decomposition stays auditable.
        from .trade_accounting import settlement_economics as _econ
        _e = _econ(price=price, contracts=filled_qty, won=won)
        plan.append({"trade_id": t["id"], "ticker": t["ticker"], "action": "SETTLE",
                     "result": result, "side": side, "won": won,
                     "outcome": "win" if won else "loss",
                     "pnl_usd": round(_e["net_pnl_usd"], 2),
                     "gross_pnl_usd": _e["gross_pnl_usd"],
                     "fees_usd": _e["fees_usd"],
                     "filled_contracts": filled_qty,
                     "ordered_contracts": _cls["ordered_contracts"],
                     "fill_basis": _cls["fill_basis"],
                     "partial_fill": filled_qty < _cls["ordered_contracts"],
                     "status": _cls["status"],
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
        from .settlement import _already_settled
        _tcols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
        _scols = {r[1] for r in conn.execute("PRAGMA table_info(settlements)")}
        for item in plan:
            if item["action"] != "SETTLE":
                continue
            if _already_settled(conn, item["trade_id"]):
                continue  # never book the same trade twice
            # Atomic claim on the as-read status: a concurrent writer that
            # already settled this trade wins; we never insert a duplicate.
            _exit_reason = (f"settled from Kalshi demo resolution result={item['result']} "
                            f"(exchange-settled; official-final settlement unchanged); "
                            f"filled {item['filled_contracts']:g}/{item['ordered_contracts']:g} "
                            f"({item['fill_basis']})"
                            + ("; PARTIAL fill" if item["partial_fill"] else ""))
            if {"gross_pnl_usd", "fees_usd"} <= _tcols:
                cur = conn.execute(
                    "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                    "exit_reason=?, gross_pnl_usd=?, fees_usd=? WHERE id=? AND status=?",
                    (now_ts, item["outcome"], item["pnl_usd"], _exit_reason,
                     item.get("gross_pnl_usd"), item.get("fees_usd"),
                     item["trade_id"], item["status"]))
            else:
                cur = conn.execute(
                    "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                    "exit_reason=? WHERE id=? AND status=?",
                    (now_ts, item["outcome"], item["pnl_usd"], _exit_reason,
                     item["trade_id"], item["status"]))
            if cur.rowcount != 1:
                continue  # another writer settled it first; never duplicate
            if {"gross_pnl_usd", "fees_usd"} <= _scols:
                conn.execute(
                    "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,"
                    "pnl_usd,gross_pnl_usd,fees_usd) VALUES(?,?,?,?,?,?,?,?)",
                    (item["trade_id"], None, now_ts, "kalshi_demo_resolution",
                     item["outcome"], item["pnl_usd"], item.get("gross_pnl_usd"),
                     item.get("fees_usd")))
            else:
                conn.execute(
                    "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
                    "VALUES(?,?,?,?,?,?)",
                    (item["trade_id"], None, now_ts, "kalshi_demo_resolution",
                     item["outcome"], item["pnl_usd"]))
            append_entry(conn, "resolution_settlement",
                         {"trade_id": item["trade_id"], "ticker": item["ticker"],
                          "result": item["result"], "outcome": item["outcome"],
                          "pnl_usd": item["pnl_usd"],
                          "filled_contracts": item["filled_contracts"],
                          "ordered_contracts": item["ordered_contracts"],
                          "fill_basis": item["fill_basis"],
                          "verified_source": "kalshi_demo_resolution"}, ts=now_ts)
            settled.append(item)
        conn.commit()
    return {"dry_run": dry_run, "planned": plan, "settled": settled}
