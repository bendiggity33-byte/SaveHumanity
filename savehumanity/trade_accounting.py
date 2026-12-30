"""Trade accounting: order lifecycle, fill evidence, fees, reconciliation.

2026-12-30 audit (arena/0b42067a), Priority 2. Before this module the
codebase had exactly one undifferentiated notion of a "trade": a local
``trades`` row whose ``pnl_usd`` (for settled rows) was computed GROSS of
fees by ``settlement.settle_ready_trades`` while every ROI consumer
(``analysis.trade_pnl``, ``signal_roi``) treated PnL as net. Hypothetical
(mock) rows, resting-but-unfilled orders and confirmed fills were also
counted in the same exposure/ROI buckets.

This module is the canonical vocabulary. It is stdlib-only and, except
for :func:`reconcile` (SELECTs only), pure functions over row dicts:

* :func:`normalize_order_status` maps raw Kalshi/local statuses onto the
  lifecycle the dashboard must report separately:
  ``submitted, accepted, resting, partially_filled, filled, rejected,
  cancelled, expired, settled, closed_exited, unknown``.
* :func:`fill_contracts_from_order` extracts filled quantity from a
  Kalshi order payload (legacy ``fill_count`` and V2 fixed-point
  ``fill_count_fp`` spellings) — an order is only a position to the
  extent it filled.
* :func:`classify_trade` returns the book a row belongs to
  (``actual_demo`` only for ``source='kalshi_demo'`` rows; mock rows are
  ``mock`` and can never enter actual demo ROI), whether it carries
  confirmed-fill evidence, and whether it may count as an executed
  position / realized PnL in *actual* reporting.
* :func:`settlement_economics` computes gross PnL, the published Kalshi
  taker fee (``kalshi_fees__sh22b68fa5.taker_fee_usd``, centicent
  round-up) and NET PnL for a held-to-settlement position. ``pnl_usd``
  stored by the settler is NET from 2026-12-30 onward; legacy rows
  stored gross, which :func:`reconcile` flags as discrepancies (the
  recomputation here is the reference, never silently "fixed" in the
  DB by a read-only report).
* :func:`reconcile` produces the discrepancy list the authoritative
  report publishes: settled trades without a settlements row, duplicate
  settlement rows, duplicate client_order_ids, stored-PnL vs recomputed
  mismatches, mock rows inside the demo book, realized rows with no
  fill evidence, and open exposure split by lifecycle/book.
"""
from __future__ import annotations

import sqlite3

# --- lifecycle vocabulary ---------------------------------------------------
LIFECYCLE_ORDER = (
    "submitted", "accepted", "resting", "partially_filled", "filled",
    "rejected", "cancelled", "expired", "settled", "closed_exited", "unknown",
)

_RAW_MAP = {
    "": "submitted",
    "placed": "submitted",
    "placed_local": "submitted",
    "pending": "submitted",
    "accepted": "accepted",
    "open": "resting",
    "resting": "resting",
    "matched": "accepted",
    "executed": "filled",
    "filled": "filled",
    "rejected": "rejected",
    "canceled": "cancelled",
    "cancelled": "cancelled",
    "expired": "expired",
    "settled": "settled",
    "closed": "closed_exited",
}

#: Raw statuses that, on their own, are exchange evidence of a fill.
_CONFIRMED_FILL_RAW = {"executed", "filled"}

#: Lifecycle states that represent a working (not yet filled) order.
WORKING_ORDER_LIFECYCLES = {"submitted", "accepted", "resting"}


def normalize_order_status(raw: str | None, *, filled_contracts: float | None = None,
                           submitted_contracts: float | None = None) -> str:
    """Map a raw stored/exchange status to the lifecycle vocabulary.

    A working order with a recorded partial fill is
    ``partially_filled`` — the only lifecycle state a partially matched
    order may occupy; full ownership requires the fill to cover the
    submitted quantity.
    """
    st = str(raw or "").strip().lower()
    base = _RAW_MAP.get(st, "unknown")
    if filled_contracts is not None:
        filled = float(filled_contracts)
        if filled > 0:
            if submitted_contracts and filled >= float(submitted_contracts):
                return "filled"
            return "partially_filled"
    return base


def _order_qty(order: dict, *keys: str) -> float | None:
    for k in keys:
        v = order.get(k)
        if v is None:
            continue
        try:
            return float(str(v))
        except (TypeError, ValueError):
            continue
    return None


def fill_contracts_from_order(order: dict) -> float | None:
    """Filled quantity from a Kalshi order payload, or None if unreported.

    Field spellings seen in the wild: legacy ``fill_count`` (integer-ish),
    V2 fixed-point strings ``fill_count_fp`` / ``remaining_count_fp``.
    ``remaining`` alone implies ``initial - remaining`` only when the
    initial count is also present; otherwise we report None rather than
    guessing.
    """
    if not isinstance(order, dict):
        return None
    direct = _order_qty(order, "fill_count", "fill_count_fp", "filled_count",
                        "filled_contracts")
    if direct is not None:
        return direct
    initial = _order_qty(order, "initial_count_fp", "initial_count", "count")
    remaining = _order_qty(order, "remaining_count_fp", "remaining_count")
    if initial is not None and remaining is not None:
        return max(initial - remaining, 0.0)
    return None


def taker_fee(price: float, contracts: float) -> float:
    """Published-schedule taker fee for one fill (dollars, 4dp).

    Delegates to the primary-source implementation; falls back to the
    unrounded ``0.07 * C * P * (1-P)`` approximation for degenerate
    prices (0/1) where the schedule validator refuses — a zero-price or
    settled-at-parity row cannot carry a real fee anyway.
    """
    try:
        from .kalshi_fees__sh22b68fa5 import taker_fee_usd
        return float(taker_fee_usd(round(float(price), 4), float(contracts)))
    except Exception:
        try:
            p, c = float(price), float(contracts)
        except (TypeError, ValueError):
            return 0.0
        if not (0.0 < p < 1.0) or c <= 0:
            return 0.0
        return round(0.07 * c * p * (1.0 - p), 4)


def settlement_economics(*, price: float, contracts: float, won: bool) -> dict:
    """Gross / fee / net PnL for a long binary held to settlement."""
    p, c = float(price or 0.0), float(contracts or 0.0)
    gross = ((1.0 - p) * c) if won else (-p * c)
    fees = taker_fee(p, c) if c > 0 and 0.0 < p < 1.0 else 0.0
    return {"gross_pnl_usd": round(gross, 4), "fees_usd": round(fees, 4),
            "net_pnl_usd": round(gross - fees, 4),
            "cost_usd": round(p * c, 4),
            "stake_incl_fees_usd": round(p * c + fees, 4)}


def exit_economics(*, entry_price: float, exit_price: float,
                   contracts: float) -> dict:
    """Gross / fee / net PnL for a position exited before settlement.

    Both fills are taker-side unless the caller knows better: the entry
    order crosses at placement in this system and exits are marketable
    sells. Maker concessions are never assumed.
    """
    p, q, c = float(entry_price or 0.0), float(exit_price or 0.0), float(contracts or 0.0)
    gross = (q - p) * c
    fees = (taker_fee(p, c) if c > 0 and 0.0 < p < 1.0 else 0.0) \
        + (taker_fee(q, c) if c > 0 and 0.0 < q < 1.0 else 0.0)
    return {"gross_pnl_usd": round(gross, 4), "fees_usd": round(fees, 4),
            "net_pnl_usd": round(gross - fees, 4),
            "cost_usd": round(p * c, 4),
            "stake_incl_fees_usd": round(p * c + (taker_fee(p, c) if c > 0 and 0.0 < p < 1.0 else 0.0), 4)}


def _row_get(row, key, default=None):
    try:
        v = row[key]
    except Exception:
        v = getattr(row, key, default) if not isinstance(row, dict) else default
    return default if v is None else v


def classify_trade(row) -> dict:
    """Classify one ``trades`` row for accounting/reporting.

    Returns {book, lifecycle, fill_evidence, confirmed_fill,
    counts_as_position, counts_as_realized_actual, is_synthetic}.

    Books: ``actual_demo`` (source kalshi_demo), ``mock`` (mock transport
    — a perfect local exchange stand-in, still not the demo account),
    ``other``. Fill evidence, strongest first: ``filled_contracts``
    column > 0 (``recorded_fill``), raw status executed/filled
    (``exchange_filled_status``), an exchange order id on a live source
    (``order_id_only`` — accepted by the settler historically, but NOT
    proof of a fill), otherwise ``none``. ``counts_as_realized_actual``
    requires the actual_demo book AND a realized lifecycle AND stored
    PnL; mock/synthetic realized rows stay in their own books forever.
    """
    source = str(_row_get(row, "source", "") or "")
    raw_status = str(_row_get(row, "status", "") or "")
    contracts = _row_get(row, "contracts", 0) or 0
    filled = _row_get(row, "filled_contracts", None)
    stored_evidence = _row_get(row, "fill_evidence", None)
    lifecycle = normalize_order_status(raw_status, filled_contracts=filled,
                                       submitted_contracts=contracts)
    is_mock = "mock" in source.lower()
    book = "mock" if is_mock else ("actual_demo" if source == "kalshi_demo" else "other")
    ticker = str(_row_get(row, "ticker", "") or "")
    is_synthetic = _row_get(row, "synthetic", False) or "-SEED-" in ticker.upper() \
        or "-SYN-" in ticker.upper()
    if stored_evidence:
        evidence = str(stored_evidence)
    elif filled is not None and float(filled) > 0:
        evidence = "recorded_fill"
    elif raw_status.strip().lower() in _CONFIRMED_FILL_RAW:
        evidence = "exchange_filled_status"
    elif book == "actual_demo" and _row_get(row, "kalshi_order_id", None):
        evidence = "order_id_only"
    elif book == "mock":
        evidence = "mock_assumed_fill"
    else:
        evidence = "none"
    confirmed = evidence in ("recorded_fill", "exchange_filled_status") \
        or (filled is not None and float(filled) > 0)
    realized_lifecycle = lifecycle in ("settled", "closed_exited")
    counts_position = bool(confirmed or lifecycle in
                           ("partially_filled", "filled", "settled", "closed_exited")
                           or (filled is not None and float(filled) > 0))
    return {
        "book": book,
        "source": source,
        "raw_status": raw_status,
        "lifecycle": lifecycle,
        "fill_evidence": evidence,
        "confirmed_fill": bool(confirmed),
        "counts_as_position": counts_position,
        "counts_as_realized_actual": bool(
            book == "actual_demo" and realized_lifecycle
            and _row_get(row, "pnl_usd", None) is not None and not is_synthetic),
        "is_synthetic": bool(is_synthetic),
    }


def recomputed_net_pnl(row) -> dict | None:
    """Reference NET PnL for a settled row (won inferred from outcome).

    Returns None when the row is not a settlement-type realized row
    (closed-by-exit rows keep their stored net going forward; legacy
    closed rows are flagged by :func:`reconcile` instead of being
    silently restated here).
    """
    status = str(_row_get(row, "status", "") or "")
    outcome = str(_row_get(row, "outcome", "") or "")
    if status != "settled" or outcome not in ("win", "loss"):
        return None
    # Legacy gross-stored rows: recompute on the CONFIRMED FILLED quantity
    # when recorded (partial fills), else the ordered quantity (the only
    # quantity a pre-fill-recording row can have settled).
    _qty = _row_get(row, "filled_contracts", None)
    if _qty is None or float(_qty) <= 0:
        _qty = _row_get(row, "contracts", 0) or 0
    return settlement_economics(price=float(_row_get(row, "price_usd", 0) or 0),
                                contracts=float(_qty),
                                won=(outcome == "win"))


def realized_row_economics(row) -> dict | None:
    """Reference NET economics for one realized (settled/closed) row.

    Post-fix rows (fees_usd recorded) are taken as stored. Legacy
    settled rows stored GROSS pnl_usd: recomputed from price/contracts/
    outcome. Legacy closed rows stored gross exit PnL: entry fee
    subtracted, exit fee flagged unknown (the trade row does not store
    the exit price). Returns None for non-realized rows.
    """
    status = str(_row_get(row, "status", "") or "")
    if status not in ("settled", "closed"):
        return None
    contracts = float(_row_get(row, "contracts", 0) or 0)
    price = float(_row_get(row, "price_usd", 0) or 0)
    stored_pnl = _row_get(row, "pnl_usd", None)
    stored_fees = _row_get(row, "fees_usd", None)
    stored_gross = _row_get(row, "gross_pnl_usd", None)
    outcome = str(_row_get(row, "outcome", "") or "")
    if stored_fees is not None and stored_pnl is not None:
        return {"gross_pnl_usd": float(stored_gross) if stored_gross is not None else round(float(stored_pnl) + float(stored_fees), 4),
                "fees_usd": float(stored_fees), "net_pnl_usd": float(stored_pnl),
                "cost_incl_fees_usd": round(contracts * price + float(stored_fees), 4),
                "basis": "stored_net"}
    if status == "settled" and outcome in ("win", "loss"):
        _qty = _row_get(row, "filled_contracts", None)
        if _qty is None or float(_qty) <= 0:
            _qty = contracts
        e = settlement_economics(price=price, contracts=float(_qty), won=(outcome == "win"))
        return {"gross_pnl_usd": e["gross_pnl_usd"], "fees_usd": e["fees_usd"],
                "net_pnl_usd": e["net_pnl_usd"],
                "cost_incl_fees_usd": e["stake_incl_fees_usd"],
                "basis": "recomputed_net_legacy_gross_restated"}
    fee = taker_fee(price, contracts)
    return {"gross_pnl_usd": round(float(stored_pnl or 0), 4),
            "fees_usd": fee, "net_pnl_usd": round(float(stored_pnl or 0) - fee, 4),
            "cost_incl_fees_usd": round(contracts * price + fee, 4),
            "basis": "legacy_closed_entry_fee_only_exit_fee_unknown"}


def reconcile(conn) -> dict:
    """Read-only reconciliation of orders/fills/settlements/balances.

    Balances are reconciled internally (stored PnL vs recomputed net);
    exchange balances require the live client and are reported by the
    cycle's auth/reconcile steps, never invented here.
    """
    conn.row_factory = sqlite3.Row
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    settlements = []
    try:
        settlements = [dict(r) for r in conn.execute("SELECT * FROM settlements ORDER BY id")]
    except sqlite3.Error:
        settlements = []
    discrepancies: list[dict] = []

    by_lifecycle: dict[str, int] = {}
    by_book: dict[str, int] = {}
    open_exposure: dict[str, float] = {}
    trades_by_id = {}
    coid_seen: dict[str, int] = {}
    for t in trades:
        trades_by_id[t["id"]] = t
        cls = classify_trade(t)
        t["_classify"] = cls
        by_lifecycle[cls["lifecycle"]] = by_lifecycle.get(cls["lifecycle"], 0) + 1
        by_book[cls["book"]] = by_book.get(cls["book"], 0) + 1
        if cls["lifecycle"] in WORKING_ORDER_LIFECYCLES or cls["lifecycle"] == "partially_filled":
            key = cls["book"]
            open_exposure[key] = open_exposure.get(key, 0.0) + float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)
        coid = t.get("client_order_id")
        if coid:
            if coid in coid_seen:
                discrepancies.append({"kind": "duplicate_client_order_id",
                                      "client_order_id": coid,
                                      "trade_ids": [coid_seen[coid], t["id"]]})
            else:
                coid_seen[coid] = t["id"]

    sett_by_trade: dict[int, list[dict]] = {}
    for s in settlements:
        if s.get("trade_id") is not None:
            sett_by_trade.setdefault(int(s["trade_id"]), []).append(s)
    for tid, rows_ in sett_by_trade.items():
        if len(rows_) > 1:
            discrepancies.append({"kind": "duplicate_settlement_rows",
                                  "trade_id": tid, "settlement_ids": [r["id"] for r in rows_]})
        if tid not in trades_by_id:
            discrepancies.append({"kind": "settlement_without_trade",
                                  "trade_id": tid,
                                  "settlement_ids": [r["id"] for r in rows_]})

    n_settled_no_row = 0
    n_pnl_mismatch = 0
    n_realized_no_fill_evidence = 0
    for t in trades:
        cls = t["_classify"]
        if t.get("status") == "settled":
            if t["id"] not in sett_by_trade:
                n_settled_no_row += 1
                discrepancies.append({"kind": "settled_trade_without_settlement_row",
                                      "trade_id": t["id"], "ticker": t.get("ticker")})
            rec = recomputed_net_pnl(t)
            stored_fees = t.get("fees_usd")
            if rec is not None and t.get("pnl_usd") is not None:
                # Net-stored rows agree with the reference; legacy gross
                # rows differ by exactly the fee and are flagged, not
                # rewritten.
                if stored_fees is None and abs(float(t["pnl_usd"]) - rec["gross_pnl_usd"]) <= 0.011 \
                        and rec["fees_usd"] > 0.011:
                    n_pnl_mismatch += 1
                    discrepancies.append({"kind": "legacy_gross_pnl_stored_net_recomputed",
                                          "trade_id": t["id"],
                                          "stored_pnl_usd": t.get("pnl_usd"),
                                          "gross_pnl_usd": rec["gross_pnl_usd"],
                                          "fees_usd": rec["fees_usd"],
                                          "net_pnl_usd": rec["net_pnl_usd"]})
                elif stored_fees is None and abs(float(t["pnl_usd"]) - rec["net_pnl_usd"]) > 0.011:
                    n_pnl_mismatch += 1
                    discrepancies.append({"kind": "pnl_mismatch_vs_recomputed_net",
                                          "trade_id": t["id"],
                                          "stored_pnl_usd": t.get("pnl_usd"),
                                          "net_pnl_usd": rec["net_pnl_usd"]})
        if cls["counts_as_realized_actual"] and cls["fill_evidence"] in ("order_id_only", "none"):
            n_realized_no_fill_evidence += 1
            discrepancies.append({"kind": "realized_actual_without_fill_evidence",
                                  "trade_id": t["id"], "ticker": t.get("ticker"),
                                  "fill_evidence": cls["fill_evidence"],
                                  "note": "settled/closed with an order id only; "
                                          "fill must be confirmed from exchange fills before "
                                          "this PnL is called confirmed"})
        if cls["book"] == "mock" and t.get("status") in ("settled", "closed"):
            discrepancies.append({"kind": "mock_row_with_realized_status",
                                  "trade_id": t["id"], "ticker": t.get("ticker"),
                                  "note": "mock book; excluded from actual demo ROI"})

    return {
        "n_trades": len(trades),
        "n_settlements": len(settlements),
        "by_lifecycle": {k: by_lifecycle.get(k, 0) for k in LIFECYCLE_ORDER},
        "by_book": by_book,
        "open_exposure_by_book_usd": {k: round(v, 2) for k, v in sorted(open_exposure.items())},
        "summary": {
            "settled_trades_without_settlement_row": n_settled_no_row,
            "pnl_mismatches": n_pnl_mismatch,
            "realized_actual_without_fill_evidence": n_realized_no_fill_evidence,
            "duplicate_client_order_ids": sum(1 for d in discrepancies if d["kind"] == "duplicate_client_order_id"),
            "duplicate_settlement_trades": sum(1 for d in discrepancies if d["kind"] == "duplicate_settlement_rows"),
            "mock_realized_rows": sum(1 for d in discrepancies if d["kind"] == "mock_row_with_realized_status"),
        },
        "discrepancies": discrepancies,
    }
