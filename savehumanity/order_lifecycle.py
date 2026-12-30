"""Order lifecycle + confirmed-fill accounting (Priority 1).

The trades table historically stored ONE status string and the ordered
``contracts`` count. Settlement/exit code treated every open status
(``pending``/``accepted``/``resting``/``placed_local``/...) as a fully
filled position, so an accepted-but-unfilled demo order could book
realized P&L at full ordered size — exactly the fictitious-profit class
the ``#109`` guard only partially closed (it proved an order was SENT,
never that it FILLED).

This module is the single source of truth for:

* order-state classification (signal / submitted / accepted / resting /
  partially filled / fully filled / rejected / cancelled / settled);
* **confirmed filled contracts** — from explicit fill records
  (``order_fills`` table, written from the exchange order response,
  the fills endpoint, or the mock transport), falling back to the
  legacy inference that a pre-fill-tracking ``executed``/``filled``
  status meant a full fill;
* exchange-reported fees (``fee_cost`` per fill) when the exchange
  provides them. Fees are NEVER invented here: a legacy row with no
  fill records reports ``fees_known_usd = 0.0`` with a ``basis`` that
  says so, and fee-scenario math lives in the reporting layer.

Settlement and live exits must settle/sell ONLY
:func:`effective_fill` quantities. An order with zero confirmed fills
produces zero realized P&L no matter what the market did.
"""
from __future__ import annotations

import time

# Kalshi V2 order statuses seen on the wire + local recorder statuses.
# ``matched`` is treated as UNFILLED unless fill records prove otherwise:
# a match notification is not a fill record, and the fill count on the
# order object is the authority.
UNFILLED_OPEN_STATUSES: tuple[str, ...] = (
    "pending", "accepted", "open", "resting", "matched", "placed", "placed_local",
)
FILLED_STATUSES: tuple[str, ...] = ("executed", "filled")
CANCELLED_STATUSES: tuple[str, ...] = ("canceled", "cancelled")
REJECTED_STATUSES: tuple[str, ...] = ("rejected",)
TERMINAL_UNFILLED_STATUSES: tuple[str, ...] = (
    "canceled", "cancelled", "rejected", "expired",
)


def normalize_status(status) -> str:
    return str(status or "").strip().lower()


def _num(v) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def order_fill_snapshot(order: dict | None) -> dict | None:
    """Extract a cumulative fill snapshot from a Kalshi order object.

    Returns ``{"filled_contracts", "price_usd", "fee_usd", "status"}``
    or None when the order carries no fill-count field at all (the
    caller then falls back to status-based legacy inference instead of
    recording a zero snapshot that would be indistinguishable from an
    explicit unfilled answer).

    Field spellings accepted (V2 fixed-point ``*_fp`` preferred):
    ``fill_count_fp`` / ``fill_count``, ``yes_price_dollars`` /
    ``no_price_dollars`` is NOT used here (price basis is ambiguous
    bid/ask); ``taker_fees_dollars`` + ``maker_fees_dollars`` summed
    when present.
    """
    if not isinstance(order, dict):
        return None
    filled = None
    for key in ("fill_count_fp", "fill_count", "filled_count", "fill_count_fp".replace("_fp", "")):
        if key in order:
            filled = _num(order.get(key))
            break
    if filled is None and "remaining_count_fp" in order and "count_fp" in order:
        count = _num(order.get("count_fp"))
        remaining = _num(order.get("remaining_count_fp"))
        if count is not None and remaining is not None:
            filled = count - remaining
    if filled is None:
        return None
    fees = 0.0
    fee_known = False
    for key in ("taker_fees_dollars", "maker_fees_dollars", "fee_cost", "fees_dollars"):
        v = _num(order.get(key))
        if v is not None:
            fees += v
            fee_known = True
    price = None
    for key in ("avg_price_dollars", "fill_price_dollars"):
        price = _num(order.get(key))
        if price is not None:
            break
    return {
        "filled_contracts": max(filled, 0.0),
        "price_usd": price,
        "fee_usd": fees if fee_known else None,
        "status": normalize_status(order.get("status")),
    }


def _fill_rows(conn, trade_id) -> list[dict]:
    """Fill rows for a trade, or [] when the fills table is absent
    (pre-migration DB opened without db.connect's schema pass)."""
    try:
        rows = conn.execute(
            "SELECT * FROM order_fills WHERE trade_id=? ORDER BY id", (trade_id,)
        ).fetchall()
    except Exception:
        return []
    return [dict(r) for r in rows]


def fills_map(conn, trade_ids) -> dict[int, list[dict]]:
    """Batch-load fill rows for many trades (one query)."""
    ids = [int(t) for t in trade_ids if t is not None]
    if not ids:
        return {}
    try:
        rows = conn.execute(
            "SELECT * FROM order_fills WHERE trade_id IN (%s) ORDER BY id"
            % ",".join("?" * len(ids)),
            ids,
        ).fetchall()
    except Exception:
        return {}
    out: dict[int, list[dict]] = {}
    for r in rows:
        d = dict(r)
        out.setdefault(int(d["trade_id"]), []).append(d)
    return out


def effective_fill(trade, fill_rows: list[dict] | None = None) -> dict:
    """Confirmed filled quantity + known fees for one trade row/dict.

    Precedence (highest authority first):
      1. individual fill records (``fill_id`` rows from the fills
         endpoint / mock transport) — summed;
      2. a cumulative snapshot row (``fill_id IS NULL`` order-response
         snapshot) recorded by :func:`record_fill_snapshot`;
      3. an explicit ``filled_contracts`` key on the trade mapping;
      4. legacy inference: status ``executed``/``filled`` => full fill
         (this was the only signal pre-fill-tracking rows carry), or a
         terminal ``settled``/``closed`` status => full fill ASSUMED
         for reporting historical rows (settlement itself only ever
         sees open trades, so this branch cannot create new P&L);
      5. otherwise zero.

    Result is clamped to ``[0, ordered contracts]``. ``fees_known_usd``
    sums only exchange-reported fees; unknown fees stay 0 with
    ``fee_basis='unknown_not_invented'``.
    """
    contracts = _num(trade.get("contracts") if hasattr(trade, "get") else trade["contracts"]) or 0.0
    status = normalize_status(trade.get("status") if hasattr(trade, "get") else trade["status"])

    def _clamp(qty: float) -> float:
        return min(max(qty, 0.0), contracts) if contracts > 0 else 0.0

    if fill_rows:
        individual = [r for r in fill_rows if r.get("fill_id")]
        pool = individual if individual else list(fill_rows)
        qty = sum(float(r.get("contracts") or 0) for r in pool)
        fees = sum(float(r.get("fee_usd") or 0) for r in pool if r.get("fee_usd") is not None)
        any_fee = any(r.get("fee_usd") is not None for r in pool)
        prices = [float(r["price_usd"]) for r in pool if r.get("price_usd") is not None]
        return {
            "filled_contracts": _clamp(qty),
            "ordered_contracts": contracts,
            "fees_known_usd": round(fees, 6) if any_fee else 0.0,
            "fee_basis": "exchange_reported" if any_fee else "unknown_not_invented",
            "fill_basis": "individual_fills" if individual else "order_snapshot",
            "fill_price_usd": (sum(prices) / len(prices)) if prices else None,
            "status": status,
        }
    explicit = _num(trade.get("filled_contracts")) if hasattr(trade, "get") else None
    if explicit is not None:
        return {
            "filled_contracts": _clamp(explicit),
            "ordered_contracts": contracts,
            "fees_known_usd": 0.0,
            "fee_basis": "unknown_not_invented",
            "fill_basis": "explicit_trade_field",
            "fill_price_usd": None,
            "status": status,
        }
    if status in FILLED_STATUSES:
        basis = "legacy_executed_status"
    elif status in ("settled", "closed"):
        basis = "legacy_terminal_assumed"
    else:
        basis = "none"
    qty = contracts if basis != "none" else 0.0
    return {
        "filled_contracts": _clamp(qty),
        "ordered_contracts": contracts,
        "fees_known_usd": 0.0,
        "fee_basis": "unknown_not_invented",
        "fill_basis": basis,
        "fill_price_usd": None,
        "status": status,
    }


def classify_trade(trade, fill_rows: list[dict] | None = None) -> dict:
    """Lifecycle label for one trade: unfilled / partially_filled /
    fully_filled / settled / closed / cancelled_unfilled / rejected.

    A cancelled order WITH confirmed fills is ``cancelled_partially_filled``
    (the filled part is a real position that still settles/exits).
    """
    eff = effective_fill(trade, fill_rows)
    status = eff["status"]
    filled = eff["filled_contracts"]
    ordered = eff["ordered_contracts"]
    if status == "settled":
        label = "settled"
    elif status == "closed":
        label = "closed"
    elif status in REJECTED_STATUSES:
        label = "rejected"
    elif status in CANCELLED_STATUSES or status == "expired":
        label = "cancelled_partially_filled" if filled > 0 else "cancelled_unfilled"
    elif filled <= 0:
        label = "unfilled"
    elif ordered > 0 and filled < ordered:
        label = "partially_filled"
    else:
        label = "fully_filled"
    return {**eff, "lifecycle": label}


def record_fill_snapshot(conn, trade_id: int, *, filled_contracts: float,
                         price_usd: float | None = None, fee_usd: float | None = None,
                         kalshi_order_id: str | None = None,
                         source: str = "exchange_order_snapshot",
                         ts: float | None = None) -> dict:
    """Upsert the cumulative snapshot row for a trade (idempotent).

    Repeated refreshes of the same order UPDATE the single snapshot row
    instead of appending duplicates. Individual fill rows (fill_id set)
    are never touched. Returns the stored row.
    """
    ts = time.time() if ts is None else ts
    existing = None
    try:
        existing = conn.execute(
            "SELECT id FROM order_fills WHERE trade_id=? AND fill_id IS NULL AND source=? "
            "ORDER BY id DESC LIMIT 1", (trade_id, source)).fetchone()
    except Exception:
        return {"trade_id": trade_id, "filled_contracts": filled_contracts, "recorded": False}
    if existing:
        conn.execute(
            "UPDATE order_fills SET contracts=?, price_usd=?, fee_usd=?, "
            "kalshi_order_id=COALESCE(?, kalshi_order_id), retrieved_at=? WHERE id=?",
            (float(filled_contracts), price_usd, fee_usd, kalshi_order_id, ts, existing[0]))
        row_id = existing[0]
    else:
        cur = conn.execute(
            "INSERT INTO order_fills(trade_id,kalshi_order_id,fill_id,contracts,price_usd,"
            "fee_usd,is_taker,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (trade_id, kalshi_order_id, None, float(filled_contracts), price_usd,
             fee_usd, None, source, ts))
        row_id = cur.lastrowid
    conn.commit()
    return {"trade_id": trade_id, "fill_row_id": row_id, "filled_contracts": float(filled_contracts),
            "source": source, "recorded": True}


def record_fill(conn, trade_id: int, *, fill_id: str | None = None,
                contracts: float, price_usd: float | None = None,
                fee_usd: float | None = None, is_taker: bool | None = None,
                kalshi_order_id: str | None = None,
                source: str = "exchange_fills_endpoint", ts: float | None = None) -> dict:
    """Record one individual fill (idempotent on ``fill_id``)."""
    ts = time.time() if ts is None else ts
    if fill_id:
        try:
            dup = conn.execute(
                "SELECT id FROM order_fills WHERE fill_id=?", (fill_id,)).fetchone()
        except Exception:
            dup = None
        if dup:
            return {"trade_id": trade_id, "fill_row_id": dup[0], "recorded": False, "duplicate": True}
    try:
        cur = conn.execute(
            "INSERT INTO order_fills(trade_id,kalshi_order_id,fill_id,contracts,price_usd,"
            "fee_usd,is_taker,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (trade_id, kalshi_order_id, fill_id, float(contracts), price_usd, fee_usd,
             None if is_taker is None else (1 if is_taker else 0), source, ts))
    except Exception:
        return {"trade_id": trade_id, "recorded": False}
    conn.commit()
    return {"trade_id": trade_id, "fill_row_id": cur.lastrowid, "recorded": True}


def record_order_response_fill(conn, trade_id: int, order_resp, *,
                               kalshi_order_id: str | None = None,
                               fallback_price_usd: float | None = None) -> dict | None:
    """Persist the fill snapshot carried by a place-order response.

    Returns the snapshot dict (with ``recorded`` flag) or None when the
    response carries no fill-count field — callers then rely on the
    status-based legacy inference, never on an invented fill.
    """
    order = (order_resp or {}).get("order") if isinstance(order_resp, dict) else None
    snap = order_fill_snapshot(order)
    if snap is None:
        return None
    price = snap["price_usd"] if snap["price_usd"] is not None else fallback_price_usd
    rec = record_fill_snapshot(conn, trade_id, filled_contracts=snap["filled_contracts"],
                               price_usd=price, fee_usd=snap["fee_usd"],
                               kalshi_order_id=kalshi_order_id or (order or {}).get("order_id"))
    return {**snap, "price_usd": price, **rec}


def load_effective_fills(conn, trades) -> dict[int, dict]:
    """``{trade_id: effective_fill(...)}`` for a batch of trade rows."""
    rows = [dict(t) if not isinstance(t, dict) else t for t in trades]
    fmap = fills_map(conn, [r.get("id") for r in rows])
    return {int(r["id"]): effective_fill(r, fmap.get(int(r["id"]))) for r in rows if r.get("id") is not None}
