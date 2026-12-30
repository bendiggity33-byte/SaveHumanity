"""Canonical order-lifecycle / fill accounting (Priority 1).

The trades table historically conflated three different things in one row:
a *submitted order* (quantity requested), a *filled position* (quantity the
exchange actually executed), and a *realized trade* (PnL booked at exit or
settlement). Settlement multiplied the ORDERED quantity by the outcome even
when the exchange had only accepted the order ("resting", zero fills), and
exits booked realized PnL from a market-price snapshot after merely
*submitting* a sell. This module is the single place that decides, from a
trade row and/or an exchange order/fill payload, how much is genuinely
confirmed-filled. Every settlement/exit/report path must go through it.

Terminology (kept distinct everywhere, per the Priority-1 directive):

  signal            a stored model recommendation (signals table). No order.
  submitted order   sent to the exchange, order_id known, fill unconfirmed.
  accepted order    exchange answered pending/accepted/open/resting.
  unfilled order    accepted but confirmed fill quantity == 0.
  partially filled  0 < confirmed fill < ordered quantity.
  fully filled      confirmed fill == ordered quantity.
  rejected/cancelled  exchange refused / withdrew the order (filled portion,
                    if any, is still a real position).
  settled position  filled quantity resolved at expiry (status 'settled').
  exited position   filled quantity sold before expiry (status 'closed').

Fill evidence, strongest first:
  1. explicit ``filled_contracts`` column on the trade row (written from the
     exchange order/fill payload at placement or refresh time);
  2. a fill_count / filled quantity on a live exchange order payload
     (``order_fill_contracts``);
  3. status inference for LEGACY rows: exchange statuses executed/filled
     imply a full fill (that is what those statuses meant when written);
     settled/closed legacy rows imply the quantity that was realized.
     Everything else (pending/accepted/open/resting/matched/placed*)
     implies ZERO confirmed fill. Inference is reported as its basis so
     audits can separate exchange-confirmed fills from inferred ones.

Mock sources: the mock transport IS the exchange in offline runs, and its
orders are born 'resting' with no fill reporting — treating mock acceptance
as a fill would re-create the original bug inside the test harness. Mock
rows therefore follow the same rule: only an explicit filled quantity or
an executed/filled status counts (MockKalshiTransport(immediate_fill=True)
provides the latter for tests that need a filled mock position).
"""
from __future__ import annotations

# Exchange/local statuses that mean "order is alive but NO fill is proven".
UNFILLED_STATUSES = frozenset({
    "pending", "accepted", "open", "resting", "matched",
    "placed", "placed_local", "submitted",
})
# Statuses whose plain meaning is "the exchange executed this order".
FILLED_STATUSES = frozenset({"executed", "filled"})
REJECTED_STATUSES = frozenset({"rejected"})
CANCELLED_STATUSES = frozenset({"canceled", "cancelled", "expired"})
REALIZED_STATUSES = frozenset({"settled", "closed"})

# Lifecycle buckets returned by classify_order().
LIFECYCLE_REJECTED = "REJECTED"
LIFECYCLE_CANCELLED_UNFILLED = "CANCELLED_UNFILLED"
LIFECYCLE_CANCELLED_PARTIAL = "CANCELLED_PARTIALLY_FILLED"
LIFECYCLE_SUBMITTED_UNFILLED = "SUBMITTED_UNFILLED"
LIFECYCLE_PARTIALLY_FILLED = "PARTIALLY_FILLED_OPEN"
LIFECYCLE_FILLED_OPEN = "FILLED_OPEN"
LIFECYCLE_SETTLED = "SETTLED"
LIFECYCLE_EXITED = "EXITED_CLOSED"
LIFECYCLE_UNKNOWN = "UNKNOWN"


def _f(v):
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def normalize_status(status) -> str:
    """Canonical lowercase status; US 'canceled' folds to 'cancelled' for
    CLASSIFICATION only (stored values are left as written)."""
    s = str(status or "").strip().lower()
    return "cancelled" if s == "canceled" else s


def _row_dict(trade) -> dict:
    if trade is None:
        return {}
    if isinstance(trade, dict):
        return trade
    try:
        return dict(trade)
    except Exception:
        keys = getattr(trade, "keys", None)
        if callable(keys):
            return {k: trade[k] for k in keys()}
        return {}


def order_fill_contracts(order) -> float | None:
    """Confirmed filled quantity from a Kalshi order payload, or None.

    Handles the shapes seen on the wire: V2 fixed-point strings
    (``fill_count`` / ``remaining_count`` / ``count``), plain numbers, and
    flat vs ``{"order": {...}}``-wrapped responses. A payload with no fill
    fields returns None (unknown), never 0-by-assumption — except that a
    bare status of executed/filled with count fields present implies the
    full count filled.
    """
    if not isinstance(order, dict):
        return None
    o = order.get("order") if isinstance(order.get("order"), dict) else order
    if not isinstance(o, dict):
        return None
    for key in ("fill_count", "filled_count", "executed_count",
                "filled_contracts", "fill_quantity"):
        v = _f(o.get(key))
        if v is not None:
            return max(0.0, v)
    remaining = _f(o.get("remaining_count"))
    count = _f(o.get("count"))
    if remaining is not None and count is not None:
        return max(0.0, min(count, count - remaining))
    status = normalize_status(o.get("status"))
    if status in FILLED_STATUSES and count is not None:
        return count
    return None


def explicit_fill_contracts(trade) -> float | None:
    """Fill quantity recorded on the trade row itself, or None."""
    row = _row_dict(trade)
    for key in ("filled_contracts", "fill_count", "executed_contracts"):
        v = _f(row.get(key))
        if v is not None:
            return v
    return None


def confirmed_fill_contracts(trade, *, order=None) -> tuple[float, str]:
    """(quantity, basis) — how many contracts are CONFIRMED filled.

    Never exceeds the ordered quantity. Basis is one of:
    'explicit_column', 'exchange_fill_count', 'status_inference_filled',
    'legacy_realized_status', 'unfilled_status', 'unknown_status'.
    """
    row = _row_dict(trade)
    ordered = _f(row.get("contracts")) or 0.0
    ordered = max(0.0, ordered)
    # 1) explicit column written from exchange evidence.
    v = explicit_fill_contracts(row)
    if v is not None:
        return min(max(0.0, v), ordered), "explicit_column"
    # 2) live exchange payload.
    v = order_fill_contracts(order) if order is not None else None
    if v is not None:
        return min(max(0.0, v), ordered), "exchange_fill_count"
    # 3) status inference (legacy rows only — new writes record columns).
    status = normalize_status(row.get("status"))
    if status in FILLED_STATUSES:
        return ordered, "status_inference_filled"
    if status in REALIZED_STATUSES:
        return ordered, "legacy_realized_status"
    if status in UNFILLED_STATUSES or status in CANCELLED_STATUSES \
            or status in REJECTED_STATUSES or status == "":
        return 0.0, "unfilled_status"
    return 0.0, "unknown_status"


def classify_order(trade, *, order=None) -> dict:
    """Full lifecycle classification for one trade row.

    Returns {lifecycle, status, ordered_contracts, filled_contracts,
    fill_basis, unfilled_contracts, is_settleable, is_realized_candidate}.
    ``is_settleable`` means: a filled quantity exists that has not yet been
    settled/exited (open filled/partial positions, incl. the filled portion
    of a cancelled order). Realized PnL may ONLY be booked against
    filled_contracts of a settleable/exitable position.
    """
    row = _row_dict(trade)
    ordered = max(0.0, _f(row.get("contracts")) or 0.0)
    filled, basis = confirmed_fill_contracts(row, order=order)
    if filled > ordered:  # defensive; confirmed_fill_contracts clamps
        filled = ordered
    status = normalize_status(row.get("status"))
    if status in REALIZED_STATUSES:
        lifecycle = LIFECYCLE_SETTLED if status == "settled" else LIFECYCLE_EXITED
    elif status in REJECTED_STATUSES:
        lifecycle = LIFECYCLE_REJECTED
    elif status in CANCELLED_STATUSES:
        lifecycle = (LIFECYCLE_CANCELLED_PARTIAL if filled > 0
                     else LIFECYCLE_CANCELLED_UNFILLED)
    elif filled <= 0:
        lifecycle = LIFECYCLE_SUBMITTED_UNFILLED
    elif filled < ordered:
        lifecycle = LIFECYCLE_PARTIALLY_FILLED
    elif status in FILLED_STATUSES or filled >= ordered:
        lifecycle = LIFECYCLE_FILLED_OPEN
    else:
        lifecycle = LIFECYCLE_UNKNOWN
    settleable = filled > 0 and status not in REALIZED_STATUSES \
        and status not in REJECTED_STATUSES
    return {
        "lifecycle": lifecycle,
        "status": status,
        "ordered_contracts": ordered,
        "filled_contracts": filled,
        "fill_basis": basis,
        "unfilled_contracts": max(0.0, ordered - filled),
        "is_settleable": settleable,
        "is_realized_candidate": bool(settleable),
        "source": str(row.get("source") or ""),
    }


def settlement_quantity(trade, *, order=None) -> float:
    """Quantity that may be settled right now (0 for unfilled orders)."""
    c = classify_order(trade, order=order)
    return c["filled_contracts"] if c["is_settleable"] else 0.0


def taker_fee_estimate(price_usd, contracts, *, maker: bool = False) -> float:
    """Estimated entry/exit fee for a FILLED quantity (published schedule).

    Uses the primary-source implementation (kalshi_fees__sh22b68fa5):
    taker 0.07*C*P*(1-P) rounded up to the centicent; maker default
    multiplier 0 (most series charge no maker fee). The result is an
    ESTIMATE labelled as such by callers — the exchange fill record is the
    authority and is not stored historically. Zero or invalid inputs
    (unfilled) cost exactly zero."""
    qty = _f(contracts) or 0.0
    price = _f(price_usd)
    if qty <= 0 or price is None or not (0.0 < price < 1.0):
        return 0.0
    try:
        from .kalshi_fees__sh22b68fa5 import fill_fee_usd
        return float(fill_fee_usd(price, qty, maker=maker))
    except Exception:
        return 0.0


def settlement_pnl(price_usd, filled_contracts, won: bool) -> float:
    """Gross settlement PnL on the CONFIRMED FILLED quantity only."""
    price = _f(price_usd) or 0.0
    qty = max(0.0, _f(filled_contracts) or 0.0)
    gross = ((1.0 - price) * qty) if won else (-price * qty)
    return round(gross, 2)
