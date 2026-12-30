"""Order lifecycle and fill-confirmed accounting (Priority 1, session arena/454d39a0).

Why this module exists
----------------------
Before this module the ``trades`` table recorded a *requested* contract count
and a raw exchange status string, and every downstream step (settlement,
exits, resolution settlement, reports) multiplied the REQUESTED count by the
price. An order the exchange only ``accepted`` (resting, zero fills) was
therefore booked as a full-size held position, settled for full P&L, and
counted as realized demo ROI. Verified against the committed demo DB on
2026-12-30: 10 ``resting`` trades (0 confirmed fills) and 5 ``closed`` trades
whose realized P&L ($5.95) came from exit orders that were never confirmed
filled (one exit booked $8.96 at a 0.99 print with no fill evidence; one
exit had no order id at all).

Model
-----
Every order moves through one normalized state (``ORDER_STATES``). Only
**confirmed fill quantity** may be settled or realized:

* ``filled_contracts``   contracts confirmed filled by the exchange (or the
                         synthetic mock fill, labelled in ``fill_basis``).
* ``order_state``        normalized lifecycle state (see ``classify``).
* ``avg_fill_price_usd`` exchange average fill price when reported.
* ``fees_usd``           exchange-reported fees when reported.
* ``order_events``       append-only audit table: one row per state change.

Legacy rows (written before the columns existed) have ``filled_contracts``
NULL; :func:`confirmed_fill` infers the fill with an explicit ``fill_basis``
label, never silently:

* ``legacy_exchange_status_executed``  status was ``executed``/``filled`` with
  an order id -> Kalshi reports ``executed`` only for fully filled orders.
* ``synthetic_mock_full_fill``         ``mock_kalshi_demo`` rows: the offline
  transport is the exchange; labelled synthetic everywhere.
* ``unconfirmed``                       everything else -> 0 contracts.

Kalshi order payloads (v2) use fixed-point strings (``fill_count_fp``,
``remaining_count_fp``, ``initial_count_fp``); legacy numeric fields are
accepted too. Parsing is pure and offline-testable.
"""
from __future__ import annotations

import time
from typing import Any

# --- normalized order states -------------------------------------------------
SUBMITTED = "submitted"            # sent or local; no exchange answer yet
ACCEPTED = "accepted"              # resting on the book, zero fills
PARTIALLY_FILLED = "partially_filled"
FILLED = "filled"                  # fully executed
CANCELLED = "cancelled"            # cancelled (may carry a partial fill)
EXPIRED = "expired"                # expired (may carry a partial fill)
REJECTED = "rejected"              # exchange refused; never held
UNKNOWN = "unknown"
ORDER_STATES = (SUBMITTED, ACCEPTED, PARTIALLY_FILLED, FILLED, CANCELLED,
                EXPIRED, REJECTED, UNKNOWN)

# Exchange statuses that mean "still working on the book".
_WORKING = {"pending", "accepted", "open", "resting", "matched", "submitted", "placed"}

# Fill-basis labels (kept on the row so reports can separate evidence classes).
BASIS_COLUMN = "exchange_column"
BASIS_LEGACY_EXECUTED = "legacy_exchange_status_executed"
BASIS_SYNTHETIC_MOCK = "synthetic_mock_full_fill"
BASIS_UNCONFIRMED = "unconfirmed"
BASIS_CANCEL_UNREPORTED = "cancel_fill_unreported_stored_kept"


def _num(v: Any) -> float | None:
    """Parse Kalshi numeric / fixed-point / string values; None when absent."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def classify(status: str | None, fill: float | None, initial: float | None) -> str:
    """Map an exchange status + fill quantity to one normalized state.

    ``executed``/``filled`` are fully filled. Working statuses with a fill
    below the initial count are partially filled. Cancelled/expired orders
    keep their fill quantity in ``filled_contracts`` (the held part is real).
    """
    st = str(status or "").strip().lower()
    f = fill or 0.0
    if st in ("executed", "filled"):
        return FILLED
    if st in ("canceled", "cancelled"):
        return CANCELLED
    if st == "expired":
        return EXPIRED
    if st == "rejected":
        return REJECTED
    if st in _WORKING:
        if f > 0 and initial is not None and f >= initial:
            return FILLED
        if f > 0:
            return PARTIALLY_FILLED
        return ACCEPTED if st not in ("pending", "submitted", "placed") else SUBMITTED
    return UNKNOWN


def parse_order(order: dict | None) -> dict:
    """Normalize one Kalshi order object (v2 ``*_fp`` or legacy fields).

    Returns ``{order_id, client_order_id, status, state, initial_count,
    fill_count, remaining_count, avg_fill_price_usd, fees_usd}``. Missing
    quantities stay ``None`` (unknown), never zero.
    """
    o = order or {}
    initial = _num(o.get("initial_count_fp", o.get("initial_count", o.get("count_fp", o.get("count")))))
    fill = _num(o.get("fill_count_fp", o.get("fill_count")))
    remaining = _num(o.get("remaining_count_fp", o.get("remaining_count")))
    if fill is None and initial is not None and remaining is not None:
        fill = max(0.0, initial - remaining)
    if remaining is None and initial is not None and fill is not None:
        remaining = max(0.0, initial - fill)
    status = str(o.get("status") or "").strip().lower()
    cost = None
    taker_cost = _num(o.get("taker_fill_cost_dollars"))
    maker_cost = _num(o.get("maker_fill_cost_dollars"))
    if taker_cost is not None or maker_cost is not None:
        cost = (taker_cost or 0.0) + (maker_cost or 0.0)
    avg = round(cost / fill, 6) if (cost is not None and fill) else None
    fee_parts = [_num(o.get("taker_fees_dollars")), _num(o.get("maker_fees_dollars"))]
    fees = round(sum(x for x in fee_parts if x is not None), 6) if any(x is not None for x in fee_parts) else None
    return {
        "order_id": o.get("order_id"),
        "client_order_id": o.get("client_order_id") or None,
        "status": status,
        "state": classify(status, fill, initial),
        "initial_count": initial,
        "fill_count": fill,
        "remaining_count": remaining,
        "avg_fill_price_usd": avg,
        "fees_usd": fees,
    }


def legacy_status_for(state: str, fill: float) -> str:
    """Legacy ``trades.status`` value for a normalized state.

    Kept so existing readers (OPEN/CLOSED status lists, dashboards) keep
    working: working orders stay ``resting`` (open), anything with a held fill
    becomes ``executed`` (open), and only zero-fill terminal orders close.
    """
    if state == FILLED or (state in (CANCELLED, EXPIRED) and fill > 0):
        return "executed"
    if state in (ACCEPTED, SUBMITTED, PARTIALLY_FILLED):
        return "resting"
    if state == CANCELLED:
        return "canceled"
    if state == EXPIRED:
        return "expired"
    if state == REJECTED:
        return "rejected"
    return "resting"


def _legacy_state(status: str) -> str:
    st = (status or "").lower()
    if st in ("executed", "filled", "matched"):
        return FILLED
    if st in ("canceled", "cancelled"):
        return CANCELLED
    if st == "expired":
        return EXPIRED
    if st == "rejected":
        return REJECTED
    if st in ("placed_local",):
        return SUBMITTED
    if st in ("placed", "pending"):
        return SUBMITTED
    if st in ("resting", "accepted", "open"):
        return ACCEPTED
    return UNKNOWN


def fill_basis(row) -> str:
    """Which evidence supports the fill quantity of this trade row."""
    keys = set(row.keys()) if hasattr(row, "keys") else set()
    if "filled_contracts" in keys and row["filled_contracts"] is not None:
        return BASIS_COLUMN
    src = str(row["source"] or "") if "source" in keys else ""
    status = str(row["status"] or "") if "status" in keys else ""
    oid = row["kalshi_order_id"] if "kalshi_order_id" in keys else None
    if src == "mock_kalshi_demo":
        return BASIS_SYNTHETIC_MOCK
    if status in ("executed", "filled") and oid:
        return BASIS_LEGACY_EXECUTED
    return BASIS_UNCONFIRMED


def confirmed_fill(row) -> float:
    """Contracts that are CONFIRMED held for this trade (0 when unknown).

    This is the only quantity settlement, exits and realized P&L may use.
    A position whose exit sell is working (``exit_pending``) has its contracts
    committed to that sell: they are NOT settleable at expiry until the sell
    resolves, otherwise the same contracts could be paid out and sold twice.
    Exposure is unaffected (it counts by status, not by this quantity).
    """
    keys = set(row.keys()) if hasattr(row, "keys") else set()
    if "status" in keys and str(row["status"] or "") == "exit_pending":
        return 0.0
    basis = fill_basis(row)
    if basis == BASIS_COLUMN:
        return float(row["filled_contracts"] or 0.0)
    contracts = float(int(row["contracts"] or 0)) if "contracts" in keys else 0.0
    if basis in (BASIS_SYNTHETIC_MOCK, BASIS_LEGACY_EXECUTED):
        return contracts
    return 0.0


def order_state_of(row) -> str:
    """Normalized state of a stored trade row (legacy rows inferred)."""
    keys = set(row.keys()) if hasattr(row, "keys") else set()
    if "order_state" in keys and row["order_state"]:
        return str(row["order_state"])
    return _legacy_state(str(row["status"] or "") if "status" in keys else "")


def assert_bet_signal(conn, signal_id) -> None:
    """Defense in depth: an order may only be booked for a BET signal.

    Verified gap (2026-12-30): 18 committed demo trades point at signals whose
    decision is REJECT. The live gate path already refuses non-BET signals;
    this check makes the accounting layer refuse them too.
    """
    if signal_id is None:
        raise ValueError("trade has no linked signal; refusing to book an order without a gate decision")
    row = conn.execute("SELECT decision FROM signals WHERE id=?", (signal_id,)).fetchone()
    if row is None:
        raise ValueError(f"signal {signal_id} not found; refusing to book an order")
    if str(row[0] or "").upper() != "BET":
        raise ValueError(f"signal {signal_id} decision={row[0]!r}; only BET signals may be ordered")


def log_event(conn, trade_id: int, from_state: str | None, to_state: str, *,
              fill_count: float | None, source: str, detail: str = "",
              kalshi_order_id: str | None = None, ts: float | None = None) -> int:
    """Append one state transition to ``order_events`` (no ledger write)."""
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO order_events(trade_id,ts,from_state,to_state,fill_count,source,detail,kalshi_order_id) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (trade_id, ts, from_state, to_state, fill_count, source, detail, kalshi_order_id))
    return cur.lastrowid


def apply_snapshot(conn, trade, parsed: dict, *, source: str, ts: float | None = None) -> dict | None:
    """Apply one exchange order snapshot to a stored trade.

    Returns the change record, or None when nothing changed. Idempotent: the
    same snapshot applied twice produces one event. Terminal trades
    (``closed``/``settled``) are never modified. A zero-fill cancel/expiry is
    recorded as ``unfilled`` with ``pnl_usd`` NULL (not 0.0: no P&L is claimed
    for an order that never executed).
    """
    from .ledger import append_entry  # local import: avoid cycle at module load

    ts = time.time() if ts is None else ts
    tid = trade["id"]
    cur = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    if cur is None or str(cur["status"] or "") in ("closed", "settled"):
        return None
    initial = parsed.get("initial_count")
    new_state = parsed["state"]
    fill_field = parsed.get("fill_count")
    basis = BASIS_COLUMN
    old_fill = cur["filled_contracts"]
    old_fill_f = float(old_fill) if old_fill is not None else confirmed_fill(cur)
    if fill_field is None:
        if new_state == FILLED:
            # 'executed' means fully filled on Kalshi: the fill is the full size,
            # labelled as inferred from status.
            fill_field = float(cur["contracts"] or 0) if initial is None else float(initial)
            basis = BASIS_LEGACY_EXECUTED
        elif new_state in (CANCELLED, EXPIRED):
            # Cancel/expiry without a fill field: keep the stored confirmed fill
            # (never assume a fill that was not confirmed, never erase one).
            fill_field = old_fill_f
            basis = BASIS_CANCEL_UNREPORTED
        else:
            return None  # working state without a fill field: nothing to record
    fill = float(fill_field or 0.0)
    new_status = legacy_status_for(new_state, fill)
    old_state = order_state_of(cur)
    if (new_state == old_state and abs(fill - old_fill_f) < 1e-9
            and new_status == str(cur["status"] or "")):
        return None
    outcome = cur["outcome"]
    pnl = cur["pnl_usd"]
    exit_reason = cur["exit_reason"]
    if new_state in (CANCELLED, EXPIRED) and fill <= 0:
        outcome = "unfilled_" + ("canceled" if new_state == CANCELLED else "expired")
        pnl = None  # no P&L from an order that never executed
        exit_reason = f"exchange reported {parsed['status'] or new_state} with zero fills"
    remaining = parsed.get("remaining_count")
    if remaining is None and initial is not None:
        remaining = max(0.0, float(initial) - fill)
    conn.execute(
        "UPDATE trades SET order_state=?, filled_contracts=?, remaining_contracts=?, "
        "avg_fill_price_usd=COALESCE(?, avg_fill_price_usd), fees_usd=COALESCE(?, fees_usd), "
        "fill_basis=?, status=?, outcome=?, pnl_usd=?, exit_reason=?, last_synced_at=? WHERE id=?",
        (new_state, fill, remaining, parsed.get("avg_fill_price_usd"), parsed.get("fees_usd"),
         basis, new_status, outcome, pnl, exit_reason, ts, tid))
    log_event(conn, tid, old_state, new_state, fill_count=fill, source=source,
              detail=f"exchange status={parsed.get('status')!r} fill={fill} initial={initial}",
              kalshi_order_id=parsed.get("order_id"), ts=ts)
    rec = {"trade_id": tid, "ticker": cur["ticker"], "from_state": old_state,
           "to_state": new_state, "from": str(cur["status"] or ""), "to": new_status,
           "fill_count": fill, "fill_basis": basis, "status": new_status}
    append_entry(conn, "order_transition", rec, ts=ts)
    return rec


def record_placement(conn, trade_id: int, *, state: str, fill: float, contracts: int,
                     fill_source: str, kalshi_order_id: str | None, ts: float | None = None) -> None:
    """Stamp the placement-time state on a freshly inserted trade row."""
    ts = time.time() if ts is None else ts
    conn.execute(
        "UPDATE trades SET order_state=?, filled_contracts=?, remaining_contracts=?, fill_basis=?, "
        "last_synced_at=? WHERE id=?",
        (state, float(fill), float(max(0, contracts - fill)),
         BASIS_SYNTHETIC_MOCK if fill_source == "synthetic" else BASIS_COLUMN, ts, trade_id))
    log_event(conn, trade_id, None, state, fill_count=float(fill), source="place",
              detail=f"placement fill_source={fill_source}", kalshi_order_id=kalshi_order_id, ts=ts)


def stamp_live_placement(conn, trade_id: int, order: dict | None, contracts: int, ts: float | None = None) -> dict:
    """Record the placement response for a LIVE order on its trade row.

    Stores the normalized state always. Stores fill quantities only when the
    exchange reported them: a fill field of 0 means zero fills; ``executed``
    without a fill field is a full fill (labelled inferred). Working orders
    without a fill field keep NULL fills (confirmed fills are 0 by inference
    until the exchange reports otherwise). Never invents a fill.
    """
    ts = time.time() if ts is None else ts
    p = parse_order(order)
    fill = p["fill_count"]
    basis = BASIS_COLUMN
    if fill is None and p["state"] == FILLED:
        fill, basis = float(contracts), BASIS_LEGACY_EXECUTED
    if fill is None:
        conn.execute("UPDATE trades SET order_state=?, last_synced_at=? WHERE id=?",
                     (p["state"], ts, trade_id))
    else:
        conn.execute(
            "UPDATE trades SET order_state=?, filled_contracts=?, remaining_contracts=?, "
            "avg_fill_price_usd=COALESCE(?, avg_fill_price_usd), fees_usd=COALESCE(?, fees_usd), "
            "fill_basis=?, last_synced_at=? WHERE id=?",
            (p["state"], fill, max(0.0, float(contracts) - fill), p["avg_fill_price_usd"],
             p["fees_usd"], basis, ts, trade_id))
    log_event(conn, trade_id, None, p["state"], fill_count=fill, source="place",
              detail=f"placement status={p['status']!r} fill={fill}",
              kalshi_order_id=p["order_id"], ts=ts)
    return p
