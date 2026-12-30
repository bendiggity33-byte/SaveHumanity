"""Order lifecycle: the single authority for turning exchange order state
into trade state (Priority 1 accounting, session arena/d141beb3).

Lifecycle states (trade ``status`` values, all stored in ``trades``):

    research signal   -> no row in ``trades`` (signals table only)
    placed_local      -> order intent recorded locally, no exchange answer yet
    resting           -> ACCEPTED by the exchange, 0 confirmed fills (NOT a position)
    partially_filled  -> accepted, 0 < filled < ordered, still working
    executed          -> fully filled (filled == ordered)
    partial_canceled  -> cancelled with some confirmed fills (open exposure)
    canceled          -> cancelled with 0 fills (outcome ``unfilled_canceled``, P&L 0)
    rejected          -> refused by the exchange with 0 fills (P&L 0)
    closed            -> position exited (realized P&L on confirmed exit fills)
    settled           -> position resolved at expiry (realized P&L on confirmed fills)

Invariants enforced here and relied on by settlement / exits / reports:

* Only CONFIRMED fills create exposure. ``filled_contracts`` (table
  ``trade_fills``) is the quantity that settles, exits and earns P&L. The
  ordered count on ``trades.contracts`` is an intent, never an execution.
* An accepted (``resting``) order with no fills is never classified as
  executed and never produces realized P&L.
* A trade in a terminal state (``settled``, ``closed``, ``rejected``) is
  never moved back to an open state by a later sync.
* Every state transition that changes a trade is appended to the
  hash-chained ledger (``order_state`` / ``exit_state`` kinds), so the audit
  trail shows each decision and each exchange-observed transition.
* Legacy rows (written before ``trade_fills`` existed) are interpreted by
  ``settled_quantity`` with an explicit ``fill_basis`` label; nothing is
  silently assumed to be filled.
"""
from __future__ import annotations

import time

from .ledger import append_entry

# --- status vocabulary ----------------------------------------------------
PLACED_LOCAL = "placed_local"
RESTING = "resting"
PARTIALLY_FILLED = "partially_filled"
EXECUTED = "executed"
PARTIAL_CANCELED = "partial_canceled"
CANCELED = "canceled"
REJECTED = "rejected"
EXIT_PENDING = "exit_pending"
CLOSED = "closed"
SETTLED = "settled"

TERMINAL_STATUSES = (CLOSED, SETTLED, REJECTED)
_CANCEL_STATES = ("canceled", "cancelled", "expired")
# Fill bases that are EXCHANGE evidence. mock/simulated/legacy-closed bases are
# labelled assumptions and must never be presented as confirmed fills.
CONFIRMED_BASES = frozenset({"exchange_fill_count", "exchange_remaining_count",
                             "exchange_status_executed", "legacy_status_executed"})


# --- parsing ----------------------------------------------------------------
def _qty(*values):
    """First parseable whole-contract quantity among ``values`` (Kalshi sends
    fixed-point strings like ``"3.00"``; legacy payloads send ints)."""
    for v in values:
        if v is None or isinstance(v, bool):
            continue
        try:
            f = float(str(v).strip())
        except (TypeError, ValueError):
            continue
        if f != f or f < 0:  # NaN / negative
            continue
        return int(round(f))
    return None


def _dollars(*values):
    for v in values:
        if v is None or isinstance(v, bool):
            continue
        try:
            f = float(str(v).strip())
        except (TypeError, ValueError):
            continue
        if f == f and f >= 0:
            return f
    return None


def normalize_order(order: dict | None, requested_count: int | None = None) -> dict:
    """Canonical view of one exchange order payload.

    Returns ``exchange_status``, ``initial_count``, ``filled_contracts``,
    ``remaining_contracts``, ``avg_fill_price_usd`` (None when the exchange
    did not report a cost), ``fees_usd`` (None when not reported),
    ``fill_basis`` (how the fill quantity was established) and ``anomaly``
    (a human-readable flag when the payload is internally inconsistent).
    """
    o = order if isinstance(order, dict) else {}
    exch = str(o.get("status") or "").strip().lower()
    initial = _qty(o.get("initial_count_fp"), o.get("initial_count"), requested_count)
    fill = _qty(o.get("fill_count_fp"), o.get("fill_count"))
    remaining = _qty(o.get("remaining_count_fp"), o.get("remaining_count"))
    anomaly = None
    if fill is not None:
        basis = "exchange_fill_count"
    elif remaining is not None and initial is not None:
        fill = max(0, initial - remaining)
        basis = "exchange_remaining_count"
    elif exch == "executed" and initial:
        # Kalshi reports 'executed' only for fully filled orders; with no
        # quantity field at all we accept the status as the fill evidence.
        fill = initial
        basis = "exchange_status_executed"
    else:
        fill = 0
        basis = "no_fill_evidence"
    if initial is not None and fill > initial:
        anomaly = f"filled {fill} exceeds ordered {initial}"
    if remaining is None and initial is not None:
        remaining = max(0, initial - fill)

    cost = _dollars(o.get("taker_fill_cost_dollars"), o.get("taker_fill_cost"))
    maker_cost = _dollars(o.get("maker_fill_cost_dollars"), o.get("maker_fill_cost"))
    if cost is not None or maker_cost is not None:
        total_cost = (cost or 0.0) + (maker_cost or 0.0)
        avg = round(total_cost / fill, 6) if fill > 0 else None
    else:
        avg = None
    tf = _dollars(o.get("taker_fees_dollars"), o.get("taker_fees"))
    mf = _dollars(o.get("maker_fees_dollars"), o.get("maker_fees"))
    fees = round((tf or 0.0) + (mf or 0.0), 6) if (tf is not None or mf is not None) else None
    return {
        "order_id": o.get("order_id") or o.get("id"),
        "exchange_status": exch,
        "initial_count": initial,
        "filled_contracts": int(fill),
        "remaining_contracts": remaining,
        "avg_fill_price_usd": avg,
        "fees_usd": fees,
        "fill_basis": basis,
        "anomaly": anomaly,
    }


def target_status(norm: dict) -> str:
    """Trade status implied by a normalized exchange order."""
    ex = norm["exchange_status"]
    f = int(norm["filled_contracts"] or 0)
    init = norm["initial_count"]
    if ex in _CANCEL_STATES:
        return PARTIAL_CANCELED if f > 0 else CANCELED
    if ex == "rejected":
        return PARTIAL_CANCELED if f > 0 else REJECTED
    if f > 0 and init is not None and f >= init:
        return EXECUTED
    if ex == "executed" and f > 0:
        return EXECUTED
    if f > 0:
        return PARTIALLY_FILLED
    return RESTING


# --- quantities & prices for trades ----------------------------------------
def _fill_row(conn, trade_id: int):
    return conn.execute("SELECT * FROM trade_fills WHERE trade_id=?", (trade_id,)).fetchone()


def legacy_quantity(trade) -> tuple[int, str]:
    """Quantity inferred from a trade row alone (no ``trade_fills`` record).

    Used for rows written before fill tracking existed. Every inference is
    labelled; only the labels in :data:`CONFIRMED_BASES` are exchange evidence.
    """
    contracts = int(trade["contracts"] or 0)
    status = str(trade["status"] or "")
    if status in (CANCELED, REJECTED):
        return 0, "legacy_unfilled"
    if str(trade["source"] or "") == "mock_kalshi_demo":
        return contracts, "mock_assumed_full"
    if status in (EXECUTED, "filled"):
        # 'executed' / 'filled' are explicit full-fill statuses. 'matched',
        # 'accepted', 'pending', 'open', 'placed' do NOT prove a quantity.
        return contracts, "legacy_status_executed"
    if status in (CLOSED, SETTLED):
        return contracts, "legacy_closed"
    return 0, "no_fill_evidence"


def settled_quantity(conn, trade) -> tuple[int, str]:
    """(confirmed HELD contracts, basis) for a trade: confirmed entry fills
    minus confirmed exit fills.

    Uses the ``trade_fills`` row when one exists, otherwise :func:`legacy_quantity`.
    """
    row = _fill_row(conn, trade["id"])
    if row is not None:
        held = int(row["filled_contracts"] or 0) - int(row["exit_filled_contracts"] or 0)
        return max(0, held), str(row["fill_basis"] or "exchange_fill_count")
    return legacy_quantity(trade)


def entry_price(conn, trade) -> float:
    """Average confirmed entry price (dollars), falling back to the limit."""
    row = _fill_row(conn, trade["id"])
    if row is not None and row["avg_fill_price_usd"] is not None:
        return float(row["avg_fill_price_usd"])
    return float(trade["price_usd"] or 0.0)


def entry_fees(conn, trade) -> float:
    row = _fill_row(conn, trade["id"])
    if row is not None and row["fees_usd"] is not None:
        return float(row["fees_usd"])
    return 0.0


def realized_pnl(qty: int, entry_px: float, exit_px: float, *, entry_fee: float = 0.0,
                 exit_fee: float = 0.0) -> float:
    """Held-side P&L for ``qty`` contracts bought at ``entry_px`` and closed at ``exit_px``."""
    return round((exit_px - entry_px) * qty - entry_fee - exit_fee, 2)


def settlement_pnl(qty: int, entry_px: float, won: bool, *, entry_fee: float = 0.0) -> float:
    """Expiry P&L: $1 per contract if the held side won, $0 otherwise."""
    if qty <= 0:
        return 0.0
    gross = ((1.0 - entry_px) * qty) if won else (-entry_px * qty)
    return round(gross - entry_fee, 2)


# --- transitions -------------------------------------------------------------
def _upsert_fill_row(conn, trade_id: int, norm: dict, filled: int, now: float) -> None:
    conn.execute(
        "INSERT INTO trade_fills(trade_id, exchange_order_id, initial_contracts, filled_contracts, "
        "remaining_contracts, avg_fill_price_usd, fees_usd, exchange_status, fill_basis, updated_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?) "
        "ON CONFLICT(trade_id) DO UPDATE SET exchange_order_id=excluded.exchange_order_id, "
        "initial_contracts=excluded.initial_contracts, filled_contracts=excluded.filled_contracts, "
        "remaining_contracts=excluded.remaining_contracts, "
        "avg_fill_price_usd=COALESCE(excluded.avg_fill_price_usd, trade_fills.avg_fill_price_usd), "
        "fees_usd=COALESCE(excluded.fees_usd, trade_fills.fees_usd), "
        "exchange_status=excluded.exchange_status, fill_basis=excluded.fill_basis, "
        "updated_at=excluded.updated_at",
        (trade_id, norm.get("order_id"), norm.get("initial_count"), filled,
         norm.get("remaining_contracts"), norm.get("avg_fill_price_usd"), norm.get("fees_usd"),
         norm.get("exchange_status"), norm.get("fill_basis"), now))


def apply_order_state(conn, trade_id: int, order: dict, *, now: float | None = None,
                      source: str = "exchange") -> dict | None:
    """Apply one exchange order payload to a trade's entry order.

    Idempotent: re-applying the same payload changes nothing and writes no
    ledger entry. Never regresses a terminal trade and never lowers a
    confirmed fill count (an exchange that reports fewer fills than already
    confirmed is recorded as an anomaly and the higher confirmed count is kept).
    Returns a change record, or None when nothing changed.
    """
    now = time.time() if now is None else now
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    if t is None or t["status"] in TERMINAL_STATUSES:
        return None
    norm = normalize_order(order, t["contracts"])
    prev_row = _fill_row(conn, trade_id)
    prev_filled = int(prev_row["filled_contracts"] or 0) if prev_row is not None else 0
    filled = max(int(norm["filled_contracts"]), prev_filled)
    if filled > int(norm["filled_contracts"]):
        norm["anomaly"] = (norm.get("anomaly") or "") + \
            f" exchange reported {norm['filled_contracts']} fills after {prev_filled} confirmed"
    norm["filled_contracts"] = filled
    new_status = target_status(norm)
    old_status = str(t["status"] or "")
    fill_changed = prev_row is None or int(prev_row["filled_contracts"] or 0) != filled \
        or (prev_row["exchange_status"] != norm["exchange_status"])
    if not fill_changed and new_status == old_status:
        return None
    _upsert_fill_row(conn, trade_id, norm, filled, now)
    if old_status == EXIT_PENDING:
        # Entry-order sync must not clobber an exit in flight; the exit
        # lifecycle (exit_fill_update) owns the status until it resolves.
        append_entry(conn, "order_state", {"trade_id": trade_id, "ticker": t["ticker"],
                                           "from": old_status, "to": old_status,
                                           "exchange_status": norm["exchange_status"],
                                           "filled_contracts": filled, "source": source},
                     ts=now)
        conn.commit()
        return None
    exit_reason_sql = ""
    params: list = [new_status]
    if new_status == CANCELED:
        exit_reason_sql = ", outcome='unfilled_canceled', pnl_usd=0.0, settled_at=?, exit_reason=?"
        params += [now, f"exchange reported {norm['exchange_status']} with 0 confirmed fills"]
    elif new_status == REJECTED:
        exit_reason_sql = ", outcome='rejected', pnl_usd=0.0, settled_at=?, exit_reason=?"
        params += [now, f"exchange reported {norm['exchange_status']} with 0 confirmed fills"]
    conn.execute(f"UPDATE trades SET status=?{exit_reason_sql} WHERE id=?", (*params, trade_id))
    change = {"trade_id": trade_id, "ticker": t["ticker"], "from": old_status, "to": new_status,
              "exchange_status": norm["exchange_status"], "filled_contracts": filled,
              "initial_contracts": norm["initial_count"], "fill_basis": norm["fill_basis"],
              "source": source}
    if norm.get("anomaly"):
        change["anomaly"] = norm["anomaly"]
    append_entry(conn, "order_state", {**change, "exchange_order_id": norm.get("order_id"),
                                       "avg_fill_price_usd": norm["avg_fill_price_usd"]}, ts=now)
    conn.commit()
    return change


def record_placement(conn, trade_id: int, norm: dict, *, requested: int,
                     now: float | None = None) -> None:
    """Persist the exchange's state at placement: confirmed fills (possibly
    zero), remaining quantity, cost and fees. Also writes the ledger entry."""
    now = time.time() if now is None else now
    _upsert_fill_row(conn, trade_id, {**norm, "initial_count": norm.get("initial_count") or requested},
                     int(norm["filled_contracts"]), now)
    append_entry(conn, "order_state", {"trade_id": trade_id, "from": None,
                                       "to": target_status(norm),
                                       "exchange_status": norm["exchange_status"],
                                       "filled_contracts": int(norm["filled_contracts"]),
                                       "initial_contracts": requested,
                                       "fill_basis": norm["fill_basis"], "source": "placement"},
                 ts=now)


# --- exchange sync ------------------------------------------------------------
LIST_STATUSES = ("resting", "executed", "canceled")
_MAX_PAGES = 25


def fetch_order_index(client, *, statuses=LIST_STATUSES, max_pages: int = _MAX_PAGES):
    """Index every exchange order by ``order_id`` across the listed statuses.

    Returns ``(index, complete)``. ``complete`` is False when any status
    listing could not be read to its end; callers must then treat an absent
    order as UNKNOWN, never as 'does not exist'.
    """
    index: dict[str, dict] = {}
    complete = True
    for st in statuses:
        cursor = None
        for _ in range(max_pages):
            try:
                resp = (client.get_orders(status=st, cursor=cursor) if cursor
                        else client.get_orders(status=st)) or {}
            except Exception:  # noqa: BLE001 - evidence, not a crash
                complete = False
                break
            batch = resp.get("orders") if isinstance(resp, dict) else None
            for o in batch or []:
                if isinstance(o, dict) and o.get("order_id"):
                    index.setdefault(o["order_id"], o)
            cursor = resp.get("cursor") if isinstance(resp, dict) else None
            if not cursor or not batch:
                break
        else:
            complete = False  # hit max_pages with a cursor still pending
    return index, complete


def sync_exchange_orders(conn, client, *, mode: str = "seed") -> list[dict]:
    """Bring every open trade's entry order (and exit order) in line with the
    exchange. Live mode only; a no-op for offline/mock modes."""
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    if client is None or mode != "live" or not hasattr(client, "get_orders"):
        return []
    index, complete = fetch_order_index(client)
    changes: list[dict] = []
    rows = conn.execute(
        "SELECT t.* FROM trades t WHERE " + open_status_sql("t.status") +
        " AND t.kalshi_order_id IS NOT NULL", OPEN_TRADE_STATUSES).fetchall()
    for t in rows:
        o = index.get(t["kalshi_order_id"])
        if o is None:
            if complete:
                # Listed by all three statuses and absent: keep state, flag it.
                from .db import log_limitation
                issue = f"trade {t['id']} {t['ticker']}: order {t['kalshi_order_id']} not in exchange listings"
                if not conn.execute("SELECT 1 FROM limitations_log WHERE area='order_lifecycle' AND issue=? LIMIT 1",
                                    (issue,)).fetchone():
                    log_limitation(conn, "order_lifecycle", issue,
                                   "trade state unchanged; exposure unknown until reconciled",
                                   "run reconcile_demo_orders and compare fills", status="open")
            continue
        ch = apply_order_state(conn, t["id"], o, source="exchange_sync")
        if ch:
            changes.append(ch)
    return changes


# --- exit (sell) lifecycle ----------------------------------------------------
def ensure_fill_row(conn, trade) -> None:
    """Materialize a ``trade_fills`` row from the legacy inference so that
    later exit bookkeeping has a row to update. Idempotent."""
    if _fill_row(conn, trade["id"]) is not None:
        return
    qty, basis = settled_quantity(conn, trade)
    norm = {"order_id": trade["kalshi_order_id"], "initial_count": trade["contracts"],
            "remaining_contracts": max(0, int(trade["contracts"] or 0) - qty),
            "avg_fill_price_usd": float(trade["price_usd"]) if qty and trade["price_usd"] is not None else None,
            "fees_usd": None, "exchange_status": f"legacy:{trade['status']}", "fill_basis": basis}
    _upsert_fill_row(conn, trade["id"], norm, qty, time.time())
    conn.commit()


def ensure_simulated_fill(conn, trade) -> None:
    """Offline/seed runs have no exchange: the simulated entry is taken as
    filled at its ordered size, labelled ``simulated`` so no report can read
    it as an exchange fill. Never overwrites a confirmed fill."""
    row = _fill_row(conn, trade["id"])
    if row is not None and int(row["filled_contracts"] or 0) > 0:
        return
    contracts = int(trade["contracts"] or 0)
    norm = {"order_id": trade["kalshi_order_id"], "initial_count": contracts,
            "remaining_contracts": 0, "avg_fill_price_usd": float(trade["price_usd"] or 0.0),
            "fees_usd": None, "exchange_status": "simulated", "fill_basis": "simulated"}
    _upsert_fill_row(conn, trade["id"], norm, contracts, time.time())
    conn.commit()


def _apply_exit_payload(conn, trade_id: int, exit_order: dict, *, requested: int,
                        now: float, fill_basis: str | None = None) -> dict | None:
    """Fold one exit order's cumulative fill state into ``trade_fills`` and the
    trade's position/status. Realized P&L is recomputed from the cumulative
    exit fills, so calling this repeatedly never double-counts."""
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    row = _fill_row(conn, trade_id)
    if t is None or row is None or t["status"] in (CLOSED, SETTLED, REJECTED):
        return None
    norm = normalize_order(exit_order, requested)
    ex_status = norm["exchange_status"]
    old_exit_filled = int(row["exit_filled_contracts"] or 0)
    exit_filled = min(max(int(norm["filled_contracts"]), old_exit_filled), int(row["filled_contracts"] or 0))
    entry_filled = int(row["filled_contracts"] or 0)
    entry_px = entry_price(conn, t)
    entry_fee_total = entry_fees(conn, t)
    exit_px = norm["avg_fill_price_usd"]
    if exit_px is None:
        exit_px = float(row["exit_avg_price_usd"]) if (row["exit_avg_price_usd"] is not None and exit_filled) else None
    exit_fee = norm["fees_usd"] if norm["fees_usd"] is not None else float(row["exit_fees_usd"] or 0.0)
    # cumulative realized P&L on the contracts this exit has sold so far
    if exit_filled > 0 and exit_px is not None:
        prorate = (entry_fee_total * exit_filled / entry_filled) if entry_filled else 0.0
        new_realized = realized_pnl(exit_filled, entry_px, exit_px, entry_fee=prorate, exit_fee=exit_fee)
    else:
        new_realized = 0.0
    old_realized = float(row["exit_realized_usd"] or 0.0)
    held = entry_filled - exit_filled
    terminal_exit = ex_status in _CANCEL_STATES or ex_status == "executed" or (
        requested > 0 and exit_filled >= requested)
    if held <= 0:
        new_status = CLOSED
    elif ex_status == "executed" or (requested > 0 and exit_filled >= requested):
        new_status = EXECUTED  # sold what was requested; position unchanged otherwise
    elif terminal_exit:
        new_status = EXECUTED  # exit abandoned (cancelled); position still held
    else:
        new_status = EXIT_PENDING
    if (exit_filled == old_exit_filled and abs(new_realized - old_realized) < 1e-9
            and new_status == t["status"] and ex_status == (row["exit_status"] or "")):
        return None
    conn.execute(
        "UPDATE trade_fills SET exit_order_id=?, exit_requested_contracts=?, exit_filled_contracts=?, "
        "exit_avg_price_usd=?, exit_fees_usd=?, exit_status=?, exit_realized_usd=?, updated_at=? "
        "WHERE trade_id=?",
        (norm.get("order_id") or row["exit_order_id"], requested, exit_filled, exit_px, exit_fee,
         ex_status, new_realized, now, trade_id))
    # P&L stays NULL until a confirmed exit fill exists: an unfilled sell is
    # never written as a realized zero.
    sets = ["status=?"]
    values: list = [new_status]
    if exit_filled > 0 or old_realized:
        sets.append("pnl_usd=COALESCE(pnl_usd,0)-?+?")
        values += [old_realized, new_realized]
    if new_status == CLOSED:
        sets.append("settled_at=?")
        values.append(now)
    conn.execute(f"UPDATE trades SET {', '.join(sets)} WHERE id=?", (*values, trade_id))
    change = {"trade_id": trade_id, "ticker": t["ticker"], "from": t["status"], "to": new_status,
              "exit_order_id": norm.get("order_id") or row["exit_order_id"],
              "exit_status": ex_status, "exit_requested": requested, "exit_filled": exit_filled,
              "held_contracts": held, "exit_avg_price_usd": exit_px,
              "realized_pnl_usd": round(new_realized, 2),
              "fill_basis": fill_basis or norm["fill_basis"]}
    append_entry(conn, "exit_state", change, ts=now)
    conn.commit()
    return change


def begin_exit(conn, trade, *, requested: int, exit_order: dict, client_order_id: str,
               now: float | None = None) -> dict | None:
    """Record a sell order the exchange accepted (live) and fold in any
    fills it already reports."""
    now = time.time() if now is None else now
    ensure_fill_row(conn, trade)
    conn.execute("UPDATE trade_fills SET exit_order_id=?, exit_requested_contracts=?, exit_status=? "
                 "WHERE trade_id=?",
                 ((exit_order or {}).get("order_id"), requested, "submitted", trade["id"]))
    conn.commit()
    append_entry(conn, "exit_submitted", {"trade_id": trade["id"], "ticker": trade["ticker"],
                                          "requested": requested, "client_order_id": client_order_id,
                                          "exit_order_id": (exit_order or {}).get("order_id")}, ts=now)
    return _apply_exit_payload(conn, trade["id"], exit_order or {}, requested=requested, now=now)


def record_simulated_exit(conn, trade, *, qty: int, price: float, now: float | None = None) -> dict | None:
    """Non-live exit (seed/mock/offline): the simulated sale fills in full at
    ``price``. Labelled ``simulated`` so reports never mistake it for an
    exchange fill."""
    now = time.time() if now is None else now
    ensure_fill_row(conn, trade)
    payload = {"order_id": None, "status": "executed", "initial_count": qty, "fill_count": qty,
               "taker_fill_cost_dollars": round(price * qty, 6)}
    conn.execute("UPDATE trade_fills SET exit_requested_contracts=?, exit_status='simulated' "
                 "WHERE trade_id=?", (qty, trade["id"]))
    return _apply_exit_payload(conn, trade["id"], payload, requested=qty, now=now,
                               fill_basis="simulated")


def sync_exit_orders(conn, client, *, mode: str = "seed", index: dict | None = None) -> list[dict]:
    """Advance every ``exit_pending`` trade from its exchange sell order."""
    if client is None or mode != "live" or not hasattr(client, "get_orders"):
        return []
    if index is None:
        index, _complete = fetch_order_index(client)
    changes = []
    for r in conn.execute("SELECT t.*, f.exit_order_id AS x_oid, f.exit_requested_contracts AS x_req "
                          "FROM trades t JOIN trade_fills f ON f.trade_id=t.id "
                          "WHERE t.status=? AND f.exit_order_id IS NOT NULL", (EXIT_PENDING,)).fetchall():
        o = index.get(r["x_oid"])
        if o is None:
            continue  # unknown (not listed): keep pending, never guess
        ch = _apply_exit_payload(conn, r["id"], o, requested=int(r["x_req"] or 0),
                                 now=time.time())
        if ch:
            changes.append({**ch, "source": "exchange_sync"})
    return changes
