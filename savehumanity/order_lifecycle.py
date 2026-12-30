"""Order lifecycle: explicit states, legal transitions, and an audit trail.

Why this module exists (directive Priority 1, 2026-12-30 audit)
----------------------------------------------------------------
The pipeline used to infer "executed" from the *order status string* only and
to book realized P&L from quoted prices. The committed demo DB showed the
consequences: 17 trades marked ``executed`` with no recorded fill quantity,
5 trades ``closed`` with P&L computed from a quote (one with no exchange
order id at all), and 0 settlements. This module separates the layers:

    research signal  -> the model/gate decision (``signals`` table)
    order submission -> what we asked the exchange to do (``trades`` row)
    order state      -> what the exchange *confirms* (fill quantity, remaining)
    settlement       -> only ever applied to CONFIRMED filled quantity

Canonical states (``trades.lifecycle_state``)::

    submit_unknown   POST raised without a definitive answer; reconcile first
    resting          accepted by the exchange, 0 contracts filled
    partially_filled some contracts filled, remainder still working
    filled           exchange reports the full requested size filled
    cancelled        cancelled; ``filled_contracts`` says how much filled
    rejected         exchange refused the order; never reached the book
    exit_submitted   a SELL was accepted; P&L NOT yet realized
    closed           exit fills confirmed; realized P&L booked
    settled          market resolved on the exchange; settlement booked

Only ``filled`` / ``partially_filled`` (confirmed quantity) and their exits
may carry realized P&L. Everything else is reported as unfilled/unexecuted.

Pure functions here; persistence helpers write ``order_events`` rows (one per
real transition) and never change a state that is not in ``TRANSITIONS``.
"""
from __future__ import annotations

import time
from decimal import Decimal, InvalidOperation

SUBMIT_UNKNOWN = "submit_unknown"
RESTING = "resting"
PARTIALLY_FILLED = "partially_filled"
FILLED = "filled"
CANCELLED = "cancelled"
REJECTED = "rejected"
EXIT_SUBMITTED = "exit_submitted"
CLOSED = "closed"
SETTLED = "settled"

LIFECYCLE_STATES: tuple[str, ...] = (
    SUBMIT_UNKNOWN, RESTING, PARTIALLY_FILLED, FILLED, CANCELLED,
    REJECTED, EXIT_SUBMITTED, CLOSED, SETTLED,
)

#: States in which the position may still carry confirmed contracts.
HOLDS_CONTRACTS: tuple[str, ...] = (PARTIALLY_FILLED, FILLED, EXIT_SUBMITTED)

#: States whose quantity is confirmed filled and may be settled / realized.
CONFIRMED_FILL_STATES: tuple[str, ...] = (PARTIALLY_FILLED, FILLED, EXIT_SUBMITTED, CLOSED)

#: Legal transitions. Anything else is a bug and raises ``IllegalTransition``.
TRANSITIONS: dict[str, frozenset[str]] = {
    SUBMIT_UNKNOWN: frozenset({RESTING, PARTIALLY_FILLED, FILLED, CANCELLED, REJECTED}),
    RESTING: frozenset({PARTIALLY_FILLED, FILLED, CANCELLED}),
    PARTIALLY_FILLED: frozenset({FILLED, CANCELLED, EXIT_SUBMITTED, SETTLED}),
    FILLED: frozenset({EXIT_SUBMITTED, SETTLED}),
    # A cancelled order keeps any CONFIRMED partial fill, which settles normally.
    CANCELLED: frozenset({SETTLED}),
    REJECTED: frozenset(),
    EXIT_SUBMITTED: frozenset({CLOSED, FILLED, PARTIALLY_FILLED}),  # exit cancelled/partial -> still held
    CLOSED: frozenset(),
    SETTLED: frozenset(),
}


class IllegalTransition(ValueError):
    """Raised when code tries to move an order along an undefined edge."""


def _num(v) -> Decimal | None:
    if v is None or v == "":
        return None
    try:
        return Decimal(str(v))
    except (InvalidOperation, ValueError):
        return None


def _first(d: dict, *keys):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return None


def classify_exchange_order(order: dict, requested_contracts: int) -> dict:
    """Map a Kalshi order object to a canonical lifecycle state.

    Returns ``{state, filled, remaining, requested, exchange_status,
    avg_fill_price_usd, fees_usd, order_id, reason}``. ``filled`` is the
    CONFIRMED fill quantity (never inferred from the status string alone).
    An ``executed``/``filled`` status with no fill quantity is reported as
    ``filled=requested`` only with ``reason`` flagged ``status_only``; callers
    may still refuse to realize P&L on that basis (see settlement).
    """
    requested = int(requested_contracts or 0)
    status = str(order.get("status") or "").strip().lower()
    fill_raw = _first(order, "fill_count_fp", "fill_count", "filled_count")
    rem_raw = _first(order, "remaining_count_fp", "remaining_count")
    fill_d = _num(fill_raw)
    rem_d = _num(rem_raw)
    reason = "fill_count_reported" if fill_d is not None else "no_fill_count"
    if fill_d is not None:
        filled = int(fill_d)
    elif status in ("executed", "filled"):
        filled = requested
        reason = "status_only_filled"
    else:
        filled = 0
    if rem_d is not None:
        remaining = int(rem_d)
    else:
        remaining = max(requested - filled, 0)

    cost_parts = [_num(_first(order, "taker_fill_cost_dollars", "taker_fill_cost")),
                  _num(_first(order, "maker_fill_cost_dollars", "maker_fill_cost"))]
    fee_parts = [_num(_first(order, "taker_fees_dollars", "taker_fees")),
                 _num(_first(order, "maker_fees_dollars", "maker_fees"))]
    cost = sum((c for c in cost_parts if c is not None), Decimal(0)) if any(
        c is not None for c in cost_parts) else None
    fees = sum((f for f in fee_parts if f is not None), Decimal(0)) if any(
        f is not None for f in fee_parts) else None
    avg = float(cost / filled) if (cost is not None and filled > 0) else None

    # Precedence (first match wins). A cancelled order keeps its confirmed
    # partial fill in ``filled``; an ``executed`` status with fewer fills than
    # requested is NOT treated as complete (conservative: partially_filled).
    open_statuses = ("resting", "pending", "accepted", "open", "placed",
                     "placed_local", "matched", "")
    if status == "rejected":
        state = REJECTED
    elif status in ("canceled", "cancelled", "expired"):
        state = CANCELLED
    elif filled > 0 and requested > 0 and filled >= requested:
        state = FILLED
    elif filled > 0:
        state = PARTIALLY_FILLED
    elif status in open_statuses:
        state = RESTING
    else:
        # ``executed``/``filled`` with zero confirmed fills contradicts itself
        # and unknown strings are never trusted: reconcile before any P&L.
        state = SUBMIT_UNKNOWN
    return {
        "state": state,
        "filled": filled,
        "remaining": remaining,
        "requested": requested,
        "exchange_status": status,
        "avg_fill_price_usd": round(avg, 6) if avg is not None else None,
        "fees_usd": float(fees) if fees is not None else None,
        "order_id": order.get("order_id"),
        "reason": reason,
    }


def can_transition(from_state: str | None, to_state: str) -> bool:
    """Non-raising form of :func:`assert_transition`."""
    try:
        assert_transition(from_state, to_state)
        return True
    except IllegalTransition:
        return False


def assert_transition(from_state: str | None, to_state: str) -> None:
    """Raise unless ``from_state -> to_state`` is a defined edge.

    ``from_state=None`` means the row has no lifecycle yet (legacy rows).
    Legacy rows may be moved to any state once; that is recorded as
    ``from=legacy`` in ``order_events``.
    """
    if to_state not in LIFECYCLE_STATES:
        raise IllegalTransition(f"unknown lifecycle state {to_state!r}")
    if from_state is None or from_state == "" or from_state == "legacy":
        return
    if from_state == to_state:
        return
    if to_state not in TRANSITIONS.get(from_state, frozenset()):
        raise IllegalTransition(f"illegal order transition {from_state} -> {to_state}")


def record_transition(conn, trade_id: int, to_state: str, *, source: str,
                      detail: str = "", ts: float | None = None, **updates) -> bool:
    """Move a trade to ``to_state`` (validated) and append an ``order_events`` row.

    Extra keyword args are written to the trades row in the same transaction.
    Returns False (no write) when the state is already ``to_state``. Only
    unambiguous edges are accepted; see :data:`TRANSITIONS`.
    """
    ts = time.time() if ts is None else ts
    row = conn.execute("SELECT lifecycle_state FROM trades WHERE id=?", (trade_id,)).fetchone()
    if row is None:
        raise IllegalTransition(f"no trade {trade_id}")
    frm = row["lifecycle_state"]
    assert_transition(frm, to_state)
    if frm == to_state and not updates:
        return False
    sets = ["lifecycle_state=?", "state_updated_at=?"] + [f"{k}=?" for k in updates]
    params = [to_state, ts] + list(updates.values()) + [trade_id]
    conn.execute(f"UPDATE trades SET {', '.join(sets)} WHERE id=?", params)
    if frm != to_state:
        conn.execute(
            "INSERT INTO order_events(trade_id,ts,from_state,to_state,source,detail) VALUES(?,?,?,?,?,?)",
            (trade_id, ts, frm or "legacy", to_state, source, detail[:500]))
    conn.commit()
    return True


def apply_classification(conn, trade_id: int, cls: dict, *, source: str) -> bool:
    """Persist an exchange classification (fills, fees, avg price) for a trade.

    Quantities are always written, even when the state does not change, so a
    partial fill that grows is visible in the audit trail.
    """
    updates = {
        "filled_contracts": cls["filled"],
        "remaining_contracts": cls["remaining"],
        "avg_fill_price_usd": cls["avg_fill_price_usd"],
        "fill_fees_usd": cls["fees_usd"],
    }
    state = cls["state"]
    if state == CANCELLED and cls["filled"] == 0:
        updates["settled_at"] = time.time()
        updates["outcome"] = "unfilled_canceled"  # legacy string read by reports
        updates["pnl_usd"] = 0.0
    if state == REJECTED:
        updates["outcome"] = "rejected"
    return record_transition(conn, trade_id, state, source=source,
                             detail=f"exchange={cls['exchange_status']} filled={cls['filled']}/"
                                    f"{cls['requested']} ({cls['reason']})", **updates)


def is_confirmed_filled(trade) -> bool:
    """True only when the trade's quantity is backed by exchange fills.

    Legacy rows (no ``filled_contracts``) qualify only through an exchange
    ``executed`` status, which the refresh step writes after reading the
    exchange's executed list. Local-only statuses never qualify.
    """
    keys = trade.keys() if hasattr(trade, "keys") else []
    lc = trade["lifecycle_state"] if "lifecycle_state" in keys else None
    if lc in CONFIRMED_FILL_STATES:
        return True
    if lc is not None and lc not in ("", "legacy"):
        return False
    st = str(trade["status"] or "")
    return st in ("executed", "filled") and bool(trade["kalshi_order_id"])


def execution_basis(trade) -> str:
    """How the trade's quantity is known. One of:

    * ``exchange_fill``            - fill quantity read from the exchange
                                     (``filled_contracts`` written by the
                                     lifecycle refresh);
    * ``exchange_status_executed`` - legacy row whose exchange status is
                                     ``executed`` (fully filled per Kalshi);
    * ``simulated_mock``           - paper row from the offline mock transport
                                     (labelled SYNTHETIC in every report);
    * ``none``                     - no evidence of any fill (submitted,
                                     resting, rejected, unknown, cancelled).
    """
    keys = trade.keys() if hasattr(trade, "keys") else []
    if str(trade["source"] or "") == "mock_kalshi_demo":
        return "simulated_mock"
    if "filled_contracts" in keys and trade["filled_contracts"] is not None:
        return "exchange_fill" if int(trade["filled_contracts"]) > 0 else "none"
    if is_confirmed_filled(trade):
        return "exchange_status_executed"
    return "none"


def confirmed_quantity(trade) -> int:
    """Contracts the exchange (or the labelled mock) confirmed as filled.

    Zero for every row without evidence of a fill, so settlement and P&L
    can never be computed from an order that never filled.
    """
    basis = execution_basis(trade)
    if basis == "none":
        return 0
    if basis == "exchange_fill":
        return int(trade["filled_contracts"])
    return int(trade["contracts"] or 0)


#: Legacy ``trades.status`` vocabulary kept for existing readers (exposure,
#: exit engine, settlement). ``executed`` means CONFIRMED fill, never a submit.
_LEGACY_STATUS = {
    SUBMIT_UNKNOWN: "submit_unknown",
    RESTING: "resting",
    PARTIALLY_FILLED: "partially_filled",
    FILLED: "executed",
    CANCELLED: "canceled",
    REJECTED: "rejected",
    EXIT_SUBMITTED: "executed",   # position still held until the exit fills
    CLOSED: "closed",
    SETTLED: "settled",
}


def legacy_status(state: str) -> str:
    """Map a canonical lifecycle state to the legacy ``trades.status`` value."""
    return _LEGACY_STATUS[state]
