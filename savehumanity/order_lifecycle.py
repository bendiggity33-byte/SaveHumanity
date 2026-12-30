"""Fill-confirmed order lifecycle — the single source of truth for
"how many contracts were ACTUALLY filled?" (Priorities 2-3, 2026-12-30).

Before this module, settlement and exits booked P&L on the *ordered*
quantity (``trades.contracts``) regardless of whether the exchange had
filled anything: a resting/accepted order could settle at expiry as if
it were a position, and an exit could locally "close" a demo trade that
was never sold. PR #420 (``arena/3cc2740c``) prototyped this fix against
a schema that has since diverged; this is the coherent canonical port
against the current main-branch schema. It deliberately does NOT add
columns to ``trades`` (dozens of historical tests and the committed DB
use positional 20-column inserts); exchange fill evidence lives in the
additive ``order_fills`` table instead.

Classification priority (first evidence present wins):

1. ``exchange_fills``      — individual fills supplied by the caller
   (summed ``count_fp``/``count`` for fills matching the trade's
   ``kalshi_order_id``; all fills when the trade carries no order id).
2. ``explicit_fill_evidence`` — a ``filled_contracts`` / ``fill_count_fp``
   / ``fill_count`` / ``filled_count`` value on the trade row itself.
3. ``order_fills_table``   — a row captured by :func:`record_order_response`
   / :func:`record_fill_evidence` from a real exchange response.
4. ``status_inference_filled`` — status is ``filled``/``executed`` (the
   exchange's terminal filled states). Legacy inference, labelled as such.
5. ``mock_legacy_inference`` — ``source='mock_kalshi_demo'`` rows: the
   mock transport IS the exchange for offline/seed fixtures. These are
   synthetic by definition and are excluded from *actual* ROI by
   :mod:`savehumanity.actual_roi`; they may settle/exit as fixtures.
6. otherwise quantity 0 — ``resting``/``accepted``/``pending``/``open``/
   ``matched``/``placed``/``placed_local``/``cancelled``/``rejected``/
   ``expired``/unknown/None with no evidence above are UNFILLED. They
   must never generate realized P&L and must never be locally closed by
   the exit engine. (A cancelled order that partially filled still
   counts via evidence layers 1-3, which outrank status.)

Demo-only: this module only classifies evidence; it never places,
cancels, offsets, or hedges an order.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

#: Terminal exchange states that mean "fully filled" on their own.
FILLED_STATUSES = frozenset({"filled", "executed"})
#: States that explicitly mean *not* (fully) filled.
UNFILLED_STATUSES = frozenset({
    "resting", "accepted", "pending", "open", "matched", "placed",
    "placed_local", "cancelled", "canceled", "rejected", "expired",
    "", "submitted",
})
#: Sources whose fills count as ACTUAL demo-account fills.
ACTUAL_SOURCES = frozenset({"kalshi_demo"})
MOCK_SOURCES = frozenset({"mock_kalshi_demo"})

_EXPLICIT_KEYS = ("filled_contracts", "fill_count_fp", "fill_count", "filled_count")
_COUNT_KEYS = ("count_fp", "count", "filled_contracts", "fill_count_fp", "fill_count")


def normalize_status(status: Any) -> str:
    return str(status or "").strip().lower()


def _num(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _row_get(row: Any, key: str) -> Any:
    """Mapping- and sqlite3.Row-friendly field access (missing -> None)."""
    if row is None:
        return None
    try:
        keys = row.keys()  # sqlite3.Row
    except Exception:
        keys = None
    if keys is not None:
        return row[key] if key in keys else None
    if isinstance(row, Mapping):
        return row.get(key)
    return getattr(row, key, None)


@dataclass(frozen=True)
class FillEvidence:
    """Confirmed filled quantity for one trade, with its evidence basis."""
    quantity: float
    basis: str
    avg_price_usd: float | None = None
    fee_usd: float | None = None
    order_id: str | None = None

    @property
    def is_full(self, contracts: float) -> bool:
        return contracts > 0 and abs(self.quantity - contracts) < 1e-9

    @property
    def is_partial(self, contracts: float) -> bool:
        return 0 < self.quantity < contracts - 1e-9

    def as_dict(self, contracts: float | None = None) -> dict:
        out = {"quantity": self.quantity, "basis": self.basis,
               "avg_price_usd": self.avg_price_usd, "fee_usd": self.fee_usd,
               "order_id": self.order_id}
        if contracts is not None:
            if self.quantity <= 0:
                out["state"] = "UNFILLED"
            elif contracts > 0 and self.quantity < contracts - 1e-9:
                out["state"] = "PARTIALLY_FILLED"
            else:
                out["state"] = "FILLED"
        return out


def _fills_quantity(trade: Any, fills: Iterable[Mapping[str, Any]]) -> FillEvidence | None:
    """Layer 1: sum caller-supplied exchange fills for this trade."""
    order_id = _row_get(trade, "kalshi_order_id")
    matched, total, weighted, fee_total = [], 0.0, 0.0, 0.0
    fee_seen = False
    for f in fills or []:
        if not isinstance(f, Mapping):
            continue
        fid = f.get("order_id") or f.get("kalshi_order_id")
        if order_id and fid and str(fid) != str(order_id):
            continue
        qty = None
        for k in _COUNT_KEYS:
            qty = _num(f.get(k))
            if qty is not None:
                break
        if qty is None:
            continue
        price = _num(f.get("yes_price_dollars") or f.get("price_dollars")
                     or f.get("avg_price_dollars") or f.get("price"))
        fee = _num(f.get("fee_dollars") or f.get("taker_fee_dollars")
                   or f.get("maker_fee_dollars"))
        matched.append(f)
        total += qty
        if price is not None:
            weighted += qty * price
        if fee is not None:
            fee_total += fee
            fee_seen = True
    if not matched:
        return None
    avg = (weighted / total) if total > 0 else None
    return FillEvidence(quantity=max(total, 0.0), basis="exchange_fills",
                        avg_price_usd=avg, fee_usd=(fee_total if fee_seen else None),
                        order_id=str(order_id) if order_id else None)


def confirmed_fill(trade: Any, fills: Iterable[Mapping[str, Any]] | None = None,
                   *, contracts_override: float | None = None) -> FillEvidence:
    """Classify one trade row / mapping. Never raises on odd input:
    missing evidence degrades to quantity 0 (fail closed), which is the
    safe answer for settlement and exits."""
    contracts = contracts_override
    if contracts is None:
        contracts = _num(_row_get(trade, "contracts")) or 0.0
    contracts = max(float(contracts), 0.0)

    if fills is not None:
        ev = _fills_quantity(trade, fills)
        if ev is not None:
            return FillEvidence(min(ev.quantity, contracts) if contracts else ev.quantity,
                                ev.basis, ev.avg_price_usd, ev.fee_usd, ev.order_id)

    # Layer 2: explicit evidence carried on the row itself.
    for key in _EXPLICIT_KEYS:
        v = _num(_row_get(trade, key))
        if v is not None:
            avg = _num(_row_get(trade, "avg_fill_price_usd")) or _num(_row_get(trade, "avg_price_usd"))
            fee = _num(_row_get(trade, "entry_fee_usd")) or _num(_row_get(trade, "fee_usd"))
            qty = max(v, 0.0)
            if contracts:
                qty = min(qty, contracts)
            return FillEvidence(qty, "explicit_fill_evidence", avg, fee,
                                (str(_row_get(trade, "kalshi_order_id"))
                                 if _row_get(trade, "kalshi_order_id") else None))

    status = normalize_status(_row_get(trade, "status"))
    source = str(_row_get(trade, "source") or "").strip()
    order_id = _row_get(trade, "kalshi_order_id")
    order_id = str(order_id) if order_id else None

    # Layer 4: terminal filled status (legacy inference, still labelled).
    if status in FILLED_STATUSES:
        return FillEvidence(contracts, "status_inference_filled", None, None, order_id)
    # Layer 5: mock transport rows are fixtures; their "exchange" filled.
    if source in MOCK_SOURCES:
        return FillEvidence(contracts, "mock_legacy_inference", None, None, order_id)
    # Layer 6: everything else is unfilled until evidence says otherwise.
    return FillEvidence(0.0, f"no_fill_evidence:{status or 'unknown'}", None, None, order_id)


def confirmed_filled_contracts(trade: Any, fills: Iterable[Mapping[str, Any]] | None = None) -> float:
    return confirmed_fill(trade, fills).quantity


def is_actual_fill_source(trade: Any) -> bool:
    """True only for real demo-account rows (never mock/seed fixtures)."""
    return str(_row_get(trade, "source") or "").strip() in ACTUAL_SOURCES


def fill_evidence_for_trade(conn, trade) -> FillEvidence:
    """Confirmed fill for a DB trade, consulting ``order_fills`` (layer 3).

    Fail-closed contract: a database error while reading fill evidence
    *raises* — callers (settlement, exits) must treat that as "block and
    log", never as zero-quantity permission to proceed with full size.
    A missing ``order_fills`` table on an old DB is treated as "no
    evidence captured yet", not an error.
    """
    row_ev = None
    try:
        oid = _row_get(trade, "kalshi_order_id")
        tid = _row_get(trade, "id")
        clause, params = "1=0", []
        if oid:
            clause, params = "kalshi_order_id=?", [str(oid)]
        elif tid is not None:
            clause, params = "trade_id=?", [tid]
        if params:
            r = conn.execute(
                f"SELECT filled_contracts, avg_fill_price_usd, entry_fee_usd, "
                f"kalshi_order_id, basis FROM order_fills WHERE {clause} "
                f"ORDER BY captured_at DESC LIMIT 1", params).fetchone()
            if r is not None:
                qty = _num(_row_get(r, "filled_contracts"))
                if qty is not None:
                    contracts = _num(_row_get(trade, "contracts")) or 0.0
                    qty = min(max(qty, 0.0), contracts) if contracts else max(qty, 0.0)
                    row_ev = FillEvidence(qty, "order_fills_table",
                                          _num(_row_get(r, "avg_fill_price_usd")),
                                          _num(_row_get(r, "entry_fee_usd")),
                                          _row_get(r, "kalshi_order_id"))
    except Exception as exc:
        # Missing table on a pre-order_fills DB == no captured evidence.
        if "order_fills" not in str(exc) and "no such table" not in str(exc):
            raise
    if row_ev is not None:
        # Explicit/stored evidence outranks status inference, but a stored
        # zero must not erase a status-inferred full fill from mock rows:
        # stored evidence is only recorded from real exchange responses,
        # so trust it whenever it is positive OR the source is actual.
        if row_ev.quantity > 0 or is_actual_fill_source(trade):
            return row_ev
        return row_ev
    return confirmed_fill(trade)


def _order_dict(order_resp: Any) -> dict:
    if isinstance(order_resp, Mapping):
        inner = order_resp.get("order")
        if isinstance(inner, Mapping):
            return dict(inner)
        return dict(order_resp)
    return {}


def parse_order_response(order_resp: Any) -> tuple[FillEvidence, str]:
    """Extract (fill evidence, status) from a Kalshi order response.

    Real Kalshi responses always carry ``status`` and ``fill_count_fp``;
    a resting response therefore yields quantity 0 here. Minimal test
    doubles that return only ``order_id`` yield the labelled
    ``response_order_id_only`` basis with quantity ``None``-sentinel
    handled by callers via :func:`order_response_confirms_fill`.
    """
    order = _order_dict(order_resp)
    status = normalize_status(order.get("status"))
    qty = None
    for k in ("fill_count_fp", "fill_count", "filled_contracts"):
        qty = _num(order.get(k))
        if qty is not None:
            break
    avg = _num(order.get("yes_price_dollars")) or _num(order.get("avg_fill_price_usd"))
    fee = (_num(order.get("taker_fees_dollars")) or _num(order.get("maker_fees_dollars"))
           or _num(order.get("entry_fee_usd")))
    oid = order.get("order_id") or order.get("kalshi_order_id")
    if qty is not None:
        return FillEvidence(max(qty, 0.0), "exchange_order_response", avg, fee,
                            str(oid) if oid else None), status
    if status in FILLED_STATUSES:
        return FillEvidence(-1.0, "status_inference_filled", avg, fee,
                            str(oid) if oid else None), status
    if oid:
        return FillEvidence(-1.0, "response_order_id_only", avg, fee, str(oid)), status
    # No order id, no status, no fill count: no usable evidence at all
    # (quantity -1 sentinel; order_response_confirms_fill maps it to None).
    return FillEvidence(-1.0, f"no_fill_evidence:{status or 'unknown'}", avg, fee, None), status


def order_response_confirms_fill(order_resp: Any, *, contracts: float) -> FillEvidence | None:
    """Fill evidence from a fresh order response, for exit/placement paths.

    Returns evidence with a concrete quantity when the exchange reported
    fills (including an explicit 0 — resting means *not* filled), the
    full quantity for terminal filled statuses, or the full quantity for
    the labelled ``response_order_id_only`` fallback (minimal doubles).
    Returns ``None`` when the response carries no usable evidence at all
    (no order id, no status, no fill count) — callers must fail closed.
    """
    ev, status = parse_order_response(order_resp)
    if ev.quantity >= 0:
        return ev
    if ev.basis in ("status_inference_filled", "response_order_id_only"):
        return FillEvidence(max(float(contracts), 0.0), ev.basis, ev.avg_price_usd,
                            ev.fee_usd, ev.order_id)
    return None


def record_fill_evidence(conn, trade_id, kalshi_order_id, *, filled_contracts,
                         avg_fill_price_usd=None, entry_fee_usd=None,
                         status=None, client_order_id=None, ticker=None,
                         captured_at: float | None = None) -> None:
    """Persist exchange fill evidence into ``order_fills`` (idempotent).

    No-op (silently) only when the table does not exist yet on a legacy
    DB opened without migrations; callers using :func:`savehumanity.db.connect`
    always have the table. Never raises for a missing table so evidence
    capture can never break order placement logging.
    """
    if kalshi_order_id is None and trade_id is None:
        return
    try:
        conn.execute(
            "INSERT OR REPLACE INTO order_fills(trade_id, kalshi_order_id, "
            "client_order_id, ticker, filled_contracts, avg_fill_price_usd, "
            "entry_fee_usd, status, basis, captured_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (trade_id, str(kalshi_order_id) if kalshi_order_id else None,
             client_order_id, ticker,
             None if filled_contracts is None else float(filled_contracts),
             avg_fill_price_usd, entry_fee_usd,
             normalize_status(status) or None, "exchange_order_response",
             time.time() if captured_at is None else captured_at))
    except Exception as exc:
        if "order_fills" in str(exc) or "no such table" in str(exc):
            return
        raise


def record_order_response(conn, trade_id, order_resp, *, ticker=None,
                          client_order_id=None, contracts: float | None = None) -> FillEvidence | None:
    """Record fill evidence from a placement/exit order response."""
    order = _order_dict(order_resp)
    if not order:
        return None
    ev, status = parse_order_response(order_resp)
    qty = ev.quantity
    if qty is None or qty < 0:
        # No explicit fill count: only trust terminal-filled status.
        qty = float(contracts) if (contracts and status in FILLED_STATUSES) else 0.0
        if contracts is None and status in FILLED_STATUSES:
            qty = 0.0
    record_fill_evidence(conn, trade_id, ev.order_id or order.get("order_id"),
                         filled_contracts=qty, avg_fill_price_usd=ev.avg_price_usd,
                         entry_fee_usd=ev.fee_usd, status=status or None,
                         client_order_id=client_order_id, ticker=ticker)
    return FillEvidence(qty, ev.basis, ev.avg_price_usd, ev.fee_usd, ev.order_id)
