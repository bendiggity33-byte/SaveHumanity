"""Order lifecycle model: what an order *is* at each step, and what it earned.

Session arena/be3d297b (Priority 1). The pipeline used to write a trade row with
the *requested* contract count and the first exchange status, then settle
``contracts`` at the *limit* price with no fees. Verified against the committed
Kalshi demo fills (``research/arena-22b68fa5/fills_fee_check``):

* 8 trade rows recorded as ``resting`` were fully filled on the exchange;
* trade 1 recorded entry 0.02 but the exchange filled the buy at 0.01;
* fills exist for only 10 of the 1,176 order ids on the shared demo account.

This module is the single place that decides:

1. the lifecycle state of an order (``classify_order``), and
2. how many contracts are *confirmed* as executed (``confirmed_fill``), and
3. what a settled position earned net of fees (``settlement_economics``).

Every settlement path (official-final, weather, exchange-resolution) calls
``settlement_economics`` so no path can book P&L on unexecuted quantity or
ignore the published taker fee.

Pure functions, Decimal arithmetic, no network, no DB writes here.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any, Mapping, Optional

from .kalshi_fees__sh22b68fa5 import taker_fee_usd

ZERO = Decimal("0")

# --- lifecycle states -------------------------------------------------------
#: Research signal only; no order was ever sent. Never counted as a trade.
SIGNAL_ONLY = "signal_only"
#: Order request sent; no exchange answer recorded yet.
SUBMITTED = "submitted"
#: Exchange accepted the order; nothing filled yet.
RESTING = "resting"
#: Exchange reports some contracts filled, the rest still working.
PARTIALLY_FILLED = "partially_filled"
#: Exchange reports the full requested quantity filled.
FILLED = "filled"
#: Cancelled/expired with zero fills. Never a position, never P&L.
CANCELLED_UNFILLED = "cancelled_unfilled"
#: Cancelled/expired after a partial fill. Only the filled part is a position.
CANCELLED_PARTIAL = "cancelled_partial"
#: Exchange rejected the order. Never a position, never P&L.
REJECTED = "rejected"
#: Exit (sell) order submitted; the entry position is still held until the
#: exit fill is confirmed.
EXIT_SUBMITTED = "exit_submitted"
#: Position closed by a confirmed exit fill.
EXITED = "exited"
#: Position resolved by settlement (official final or exchange result).
SETTLED = "settled"
#: Exchange state could not be interpreted; needs review, never P&L.
UNVERIFIED = "unverified"

LIFECYCLE_STATES = (SIGNAL_ONLY, SUBMITTED, RESTING, PARTIALLY_FILLED, FILLED,
                    CANCELLED_UNFILLED, CANCELLED_PARTIAL, REJECTED,
                    EXIT_SUBMITTED, EXITED, SETTLED, UNVERIFIED)

#: States in which a fill quantity can be a held position.
POSITION_STATES = (PARTIALLY_FILLED, FILLED, CANCELLED_PARTIAL, EXIT_SUBMITTED)

#: Local (pre-exchange-answer) status strings the pipeline writes.
_LOCAL_ONLY_STATUSES = ("placed_local", "placed", "")


def to_dec(value: Any) -> Optional[Decimal]:
    """Parse a number-like exchange field (str/float/int/Decimal). None if absent."""
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except Exception:  # noqa: BLE001 - malformed field => treat as absent
        return None


def _first(d: Mapping, *keys: str) -> Any:
    for k in keys:
        if d.get(k) is not None:
            return d.get(k)
    return None


def parse_order(order: Mapping) -> dict:
    """Normalize a Kalshi order object (V2 ``*_fp``/``*_dollars`` or legacy fields).

    Returns Decimal quantities; ``None`` means the exchange did not report the field
    (never silently treated as zero).
    """
    initial = to_dec(_first(order, "initial_count_fp", "initial_count", "count_fp", "count"))
    fill = to_dec(_first(order, "fill_count_fp", "fill_count"))
    remaining = to_dec(_first(order, "remaining_count_fp", "remaining_count"))
    if initial is None and fill is not None and remaining is not None:
        initial = fill + remaining
    # Average fill price in dollars from the cost fields when the exchange reports them.
    cost = to_dec(_first(order, "taker_fill_cost_dollars", "maker_fill_cost_dollars"))
    if cost is None:
        cents = to_dec(_first(order, "taker_fill_cost", "maker_fill_cost"))
        cost = cents / Decimal(100) if cents is not None else None
    if cost is None:
        # Some payloads carry a single combined cost field.
        combined = to_dec(order.get("fill_cost_dollars"))
        cost = combined
    avg_price = None
    if cost is not None and fill and fill > 0:
        avg_price = (cost / fill).quantize(Decimal("0.0001"))
    fees = None
    for key in ("taker_fees_dollars", "maker_fees_dollars", "fees_dollars"):
        v = to_dec(order.get(key))
        if v is not None:
            fees = (fees or ZERO) + v
    if fees is None:
        cents = to_dec(order.get("taker_fees") or order.get("maker_fees"))
        if cents is not None:
            fees = cents / Decimal(100)
    limit = to_dec(_first(order, "yes_price_dollars", "no_price_dollars", "limit_price"))
    return {
        "order_id": order.get("order_id") or order.get("id"),
        "client_order_id": order.get("client_order_id"),
        "ticker": order.get("ticker"),
        "status_raw": str(order.get("status") or "").strip().lower(),
        "initial_count": initial,
        "fill_count": fill,
        "remaining_count": remaining,
        "avg_fill_price": avg_price,
        "fees_usd": fees,
        "limit_price": limit,
    }


def classify_order(order: Mapping) -> str:
    """Lifecycle state of an exchange order object. Conservative: any field that is
    needed but missing yields UNVERIFIED rather than a guessed state."""
    o = order if "status_raw" in order else parse_order(order)
    st = o["status_raw"]
    fill = o["fill_count"]
    rem = o["remaining_count"]
    init = o["initial_count"]
    if st == "rejected":
        return REJECTED
    if st in ("executed", "filled"):
        # Kalshi reports fully-executed orders as 'executed'. Require no remainder
        # when the exchange reports one; otherwise a fill is confirmed by status.
        if rem is not None and rem > 0:
            return PARTIALLY_FILLED
        return FILLED
    if st in ("canceled", "cancelled", "expired"):
        if fill is None:
            return UNVERIFIED
        return CANCELLED_PARTIAL if fill > 0 else CANCELLED_UNFILLED
    if st in ("resting", "pending", "accepted", "open", "placed"):
        if fill is not None and fill > 0:
            if init is not None and fill >= init:
                return FILLED
            return PARTIALLY_FILLED
        return RESTING
    return UNVERIFIED


def aggregate_fills(fills, *, action: Optional[str] = "buy") -> dict:
    """Group fills by order id for one action ('buy' = entry, 'sell' = exit; None = both).

    Returns {order_id: {count, notional_usd, fees_usd, avg_price, n_fills,
    taker_fills, maker_fills}}. Accepts both the raw Kalshi fill schema
    (``count_fp``, ``yes_price_dollars``/``no_price_dollars``, ``fee_cost``) and the
    sanitized committed export (``count``, ``price_dollars`` = price of the traded side,
    ``fee_cost_observed``). An unpriced fill is excluded rather than guessed.
    """
    agg: dict[str, dict] = {}
    for f in fills or []:
        if not isinstance(f, Mapping):
            continue
        if action is not None and str(f.get("action") or "buy").lower() != action:
            continue
        oid = f.get("order_id")
        n = to_dec(_first(f, "count_fp", "count"))
        if not oid or n is None or n <= 0:
            continue
        side = str(_first(f, "outcome_side", "side") or "yes").lower()
        px = to_dec(f.get("no_price_dollars" if side == "no" else "yes_price_dollars"))
        if px is None:
            px = to_dec(f.get("price_dollars"))
        if px is None:
            continue  # unpriced fill cannot be valued; it is excluded, not guessed
        fee = to_dec(_first(f, "fee_cost", "fee_cost_observed")) or ZERO
        a = agg.setdefault(oid, {"count": ZERO, "notional_usd": ZERO, "fees_usd": ZERO,
                                 "n_fills": 0, "taker_fills": 0, "maker_fills": 0})
        a["count"] += n
        a["notional_usd"] += n * px
        a["fees_usd"] += fee
        a["n_fills"] += 1
        if f.get("is_taker") is True:
            a["taker_fills"] += 1
        elif f.get("is_taker") is False:
            a["maker_fills"] += 1
    for a in agg.values():
        a["avg_price"] = (a["notional_usd"] / a["count"]).quantize(Decimal("0.0001")) if a["count"] else None
    return agg


def _get(row: Mapping, key: str):
    try:
        return row[key]
    except (KeyError, IndexError):
        return None


def confirmed_fill(trade: Mapping) -> dict:
    """How many contracts of a trade are CONFIRMED executed, and at what price/fee.

    Basis rules (first match wins):
    * ``fill_basis`` set by fill reconciliation (``exchange_fills``) -> the stored
      ``filled_contracts`` / ``fill_price_usd`` / ``entry_fee_usd``.
    * source ``kalshi_demo`` + exchange status ``executed``/``filled`` + order id
      -> full ``contracts`` (Kalshi 'executed' means fully filled; checked against
      the committed fills: all 17 'executed' rows matched their full count).
    * source ``mock_kalshi_demo`` -> ``contracts`` at the paper price, basis
      ``mock_transport_paper`` (never presented as exchange P&L).
    * anything else (resting, placed_local, unknown) -> 0 confirmed.
    """
    status = str(_get(trade, "status") or "").lower()
    source = str(_get(trade, "source") or "")
    contracts = int(_get(trade, "contracts") or 0)
    stored_basis = _get(trade, "fill_basis")
    stored_qty = _get(trade, "filled_contracts")
    if stored_basis and str(stored_basis).startswith("exchange_fills") and stored_qty is not None:
        qty = int(round(float(stored_qty)))
        price = _get(trade, "fill_price_usd")
        fee = _get(trade, "entry_fee_usd")
        return {"qty": max(0, qty), "basis": str(stored_basis),
                "price_usd": float(price) if price is not None else None,
                "entry_fee_usd": float(fee) if fee is not None else None}
    if source == "kalshi_demo":
        if status in ("executed", "filled") and _get(trade, "kalshi_order_id"):
            return {"qty": contracts, "basis": "exchange_status_executed",
                    "price_usd": None, "entry_fee_usd": None}
        return {"qty": 0, "basis": f"unconfirmed_status_{status or 'none'}",
                "price_usd": None, "entry_fee_usd": None}
    if source == "mock_kalshi_demo":
        return {"qty": contracts, "basis": "mock_transport_paper",
                "price_usd": None, "entry_fee_usd": None}
    return {"qty": 0, "basis": f"unconfirmed_source_{source or 'none'}",
            "price_usd": None, "entry_fee_usd": None}


def settlement_economics(*, side: str, qty: int, entry_price: float, won: bool,
                         entry_fee_usd: Optional[float] = None) -> dict:
    """Net P&L of a held-to-settlement binary position.

    gross = (1 - p) * q if the held side won, else -p * q.
    fee   = stored entry fee if the exchange reported one, else the published
            taker formula (conservative: the higher of the two fee classes).
    No settlement fee exists in the published schedule.

    ``side`` is accepted for audit output; the caller resolves ``won`` already.
    """
    q = int(qty)
    p = Decimal(str(entry_price))
    if q <= 0:
        return {"qty": 0, "gross_pnl_usd": 0.0, "fees_usd": 0.0, "pnl_usd": 0.0,
                "fee_basis": "no_confirmed_quantity"}
    gross = ((Decimal(1) - p) * q) if won else (-p * q)
    if entry_fee_usd is not None:
        fee = Decimal(str(entry_fee_usd))
        fee_basis = "exchange_fill_fee"
    else:
        fee = taker_fee_usd(p, q)
        fee_basis = "taker_formula_estimate"
    net = gross - fee
    return {"qty": q, "side": side, "won": bool(won),
            "gross_pnl_usd": round(float(gross), 4), "fees_usd": round(float(fee), 4),
            "pnl_usd": round(float(net), 4), "fee_basis": fee_basis}


def reconcile_trade(trade: Mapping, order: Optional[Mapping], fills_agg: Optional[Mapping]) -> dict:
    """Compare one DB trade with exchange evidence. Pure; returns the proposed update.

    Evidence precedence: per-fill aggregate > order payload > none. A trade is only
    promoted to a confirmed quantity when the evidence says so; otherwise the stored
    row is returned unchanged with the discrepancy named.
    """
    out = {"trade_id": _get(trade, "id"), "ticker": _get(trade, "ticker"),
           "db_status": _get(trade, "status"), "db_contracts": int(_get(trade, "contracts") or 0),
           "db_limit_price": _get(trade, "price_usd"), "issues": []}
    oid = _get(trade, "kalshi_order_id")
    if not oid:
        out["lifecycle_state"] = SIGNAL_ONLY if not _get(trade, "source") else SUBMITTED
        out["issues"].append("no exchange order id")
        return out
    state = classify_order(parse_order(order)) if order else UNVERIFIED
    out["exchange_state"] = state
    qty = None
    price = None
    fee = None
    basis = None
    if fills_agg and oid in fills_agg:
        a = fills_agg[oid]
        qty = int(a["count"])
        price = float(a["avg_price"]) if a["avg_price"] is not None else None
        fee = float(a["fees_usd"])
        basis = "exchange_fills"
    elif order is not None and state in (FILLED, PARTIALLY_FILLED, CANCELLED_PARTIAL):
        po = parse_order(order)
        if po["fill_count"] is not None:
            qty = int(po["fill_count"])
            price = float(po["avg_fill_price"]) if po["avg_fill_price"] is not None else None
            fee = float(po["fees_usd"]) if po["fees_usd"] is not None else None
            basis = "exchange_order_payload"
    if order is None and qty is not None:
        # Fill evidence without an order listing: the fills are authoritative for quantity.
        # A complete fill count means the order is filled; less means it is partial/unknown.
        state = FILLED if qty >= out["db_contracts"] else PARTIALLY_FILLED
        out["exchange_state"] = state
        out["state_source"] = "inferred_from_fill_count"
    if qty is None:
        # No exchange quantity evidence: report the state, never a quantity. The caller must
        # not write anything for this trade (has_evidence=False).
        out["has_evidence"] = False
        out["lifecycle_state"] = state if state in (RESTING, REJECTED, CANCELLED_UNFILLED) else UNVERIFIED
        if state == FILLED:
            out["issues"].append("exchange says filled but no fill count available")
        return out
    out["has_evidence"] = True
    if qty > out["db_contracts"]:
        out["issues"].append(f"exchange fill {qty} exceeds requested {out['db_contracts']}")
    out["confirmed_qty"] = qty
    out["fill_price_usd"] = price
    out["entry_fee_usd"] = fee
    out["fill_basis"] = basis
    out["lifecycle_state"] = state
    if price is not None and out["db_limit_price"] is not None:
        out["price_delta_vs_db"] = round(price - float(out["db_limit_price"]), 4)
        if abs(price - float(out["db_limit_price"])) > 1e-9:
            out["issues"].append("db price differs from exchange fill price (db stores limit)")
    if qty < out["db_contracts"] and state in (FILLED,):
        out["issues"].append("filled status with fewer fills than requested")
    if out["db_status"] in ("executed", "resting") and qty and out["db_status"] == "resting":
        out["issues"].append("db status resting but exchange shows fills")
    return out
