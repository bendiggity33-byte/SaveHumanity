"""Order lifecycle, confirmed-fill accounting and fee-aware settlement.

Why this module exists (audit, 2026-12-30)
------------------------------------------
Before this module, a demo trade row carried only the *intended* order
(``contracts`` and ``price_usd`` as sent). Realized P&L in ``settlement.py``,
``resolution_settlement.py`` and ``exits.py`` was computed from those intended
values, with no fee deduction, and "executed" was a bare status string with no
fill quantity or fill price behind it. The committed Kalshi DEMO snapshot
(``data/sh_05e83428/live_snapshot_20261228.json``) contains 200 real fills; for
the 10 trades it overlaps, the intended price differed from the executed
price in at least one case (trade 1: intended $0.02, filled $0.01) and every
taker fill carried a fee of roughly 4-5% of stake that the P&L ignored.

Rules implemented here
----------------------
* **Only confirmed fills count as positions.** A trade's filled quantity and
  average fill price come from rows in ``order_fills`` (one row per Kalshi
  ``fill_id``), never from the intended order. A trade with no fills is
  ``fill_source='intended_unverified'`` and is excluded from "actual" ROI.
* **Idempotent fills.** ``order_fills.fill_id`` is UNIQUE; re-importing the same
  payload inserts nothing. A fill without a ``fill_id`` is rejected, never
  fabricated.
* **Lifecycle is explicit.** submitted -> accepted -> resting ->
  partially_filled -> filled -> settled, or cancelled / expired / rejected.
* **Fees are first-class.** Exchange-reported ``fee_cost`` is used when a fill
  exists; otherwise the published taker schedule is applied and the row is
  labelled ``fee_basis='schedule_estimate'``.
* ``trades.pnl_usd`` keeps its pre-registered meaning (gross, on the basis of
  the row). Net P&L is written to the new ``net_pnl_usd`` column, so frozen
  reports do not change silently.

Pure functions (no I/O) are at the top; DB helpers take an open sqlite3
connection and never commit on their own unless documented.
"""
from __future__ import annotations

import json
import time
from decimal import Decimal
from typing import Any, Iterable, Optional

from .kalshi_fees__sh22b68fa5 import fill_fee_usd

ORDER_STATES: tuple[str, ...] = (
    "submitted", "accepted", "resting", "partially_filled", "filled",
    "cancelled", "expired", "rejected", "closed", "settled",
)
FILL_SOURCE_EXCHANGE = "exchange_fills"
FILL_SOURCE_UNVERIFIED = "intended_unverified"
PNL_BASIS_EXCHANGE = "exchange_fill"
PNL_BASIS_UNVERIFIED = "intended_unverified"

_EXEC = {"executed", "filled", "matched"}
_CANCEL = {"canceled", "cancelled"}
_EXPIRED = {"expired"}
_REJECT = {"rejected", "failed", "error"}
_RESTING = {"resting", "open"}
_ACCEPTED = {"pending", "accepted", "placed"}
_LOCAL = {"placed_local", "submitted", "", "none"}


# ---------------------------------------------------------------- pure helpers
def _dec(x: Any) -> Optional[Decimal]:
    if x is None or x == "":
        return None
    try:
        return Decimal(str(x))
    except Exception:  # noqa: BLE001 - malformed numbers are treated as missing
        return None


def lifecycle_state(exchange_status: Optional[str], requested: Optional[Decimal],
                    filled: Optional[Decimal], remaining: Optional[Decimal] = None) -> str:
    """Map an exchange order status plus fill counts to one lifecycle state.

    ``filled`` > 0 with ``remaining`` > 0 on a resting order is partially
    filled. A cancelled order that did fill keeps its fills: the state is
    ``cancelled`` but the fills still count (see :func:`position_from_fills`).
    """
    st = str(exchange_status or "").strip().lower()
    f = filled or Decimal(0)
    if st in _REJECT:
        return "rejected"
    if st in _EXPIRED:
        return "expired"
    if st in _CANCEL:
        return "cancelled"
    if st in _EXEC:
        return "filled"
    if st in _RESTING:
        if f > 0 and (remaining is None or remaining > 0):
            return "partially_filled"
        if f > 0:
            return "filled"
        return "resting"
    if st in _ACCEPTED:
        return "accepted"
    if st in _LOCAL:
        return "submitted"
    return "accepted"  # unknown but sent: never invent a fill


def _state_without_fills(status: Optional[str], requested: Decimal) -> str:
    """Lifecycle with NO fill evidence. 'filled' needs fills, so an exchange
    status of executed/filled without stored fills is reported as 'accepted'
    (sent, fill unconfirmed). Local terminal statuses pass through unchanged."""
    st = str(status or "").strip().lower()
    if st in ("closed", "settled"):
        return st
    state = lifecycle_state(status, requested, Decimal(0))
    return "accepted" if state == "filled" else state


def parse_fill(raw: dict) -> Optional[dict]:
    """Normalize one Kalshi fill object (schema from the 2026-12-28 DEMO snapshot).

    Returns None when the fill has no ``fill_id`` or no usable count/price:
    such a row can never be deduplicated or verified, so it is rejected.
    """
    if not isinstance(raw, dict):
        return None
    fill_id = raw.get("fill_id") or raw.get("trade_id")
    order_id = raw.get("order_id")
    side = str(raw.get("outcome_side") or raw.get("side") or "").strip().lower()
    count = _dec(raw.get("count_fp") if raw.get("count_fp") is not None else raw.get("count"))
    if not fill_id or not order_id or side not in ("yes", "no") or count is None or count <= 0:
        return None
    yes_px = _dec(raw.get("yes_price_dollars"))
    no_px = _dec(raw.get("no_price_dollars"))
    px = no_px if side == "no" else yes_px
    if px is None:
        # Fall back to the complement of the other side's quote only when that
        # quote exists; otherwise the fill price is unknown and the row is rejected.
        other = yes_px if side == "no" else no_px
        if other is None:
            return None
        px = Decimal(1) - other
    fee = _dec(raw.get("fee_cost"))
    if yes_px is None and no_px is not None:
        yes_px = Decimal(1) - no_px
    if no_px is None and yes_px is not None:
        no_px = Decimal(1) - yes_px
    return {
        "yes_price_usd": float(yes_px) if yes_px is not None else None,
        "no_price_usd": float(no_px) if no_px is not None else None,
        "fill_id": str(fill_id),
        "order_id": str(order_id),
        "ticker": raw.get("ticker") or raw.get("market_ticker"),
        "side": side,
        "action": str(raw.get("action") or "").lower() or None,
        "count": float(count),
        "price_usd": float(px),
        "fee_usd": float(fee) if fee is not None else None,
        "is_taker": 1 if raw.get("is_taker") else 0,
        "created_time": raw.get("created_time"),
    }


def net_settlement(*, avg_price: float, contracts: float, won: bool,
                   fee_usd: float) -> dict:
    """Gross and net P&L for a long binary position held to settlement.

    Held to expiry there is no settlement fee; the entry fill fee is the only
    cost beyond price. ``gross = (1-p)*C`` on a win, ``-p*C`` on a loss.
    """
    p = Decimal(str(avg_price))
    c = Decimal(str(contracts))
    gross = (Decimal(1) - p) * c if won else -p * c
    fee = Decimal(str(fee_usd or 0))
    net = gross - fee
    cost = p * c
    return {
        "gross_pnl_usd": round(float(gross), 4),
        "fees_usd": round(float(fee), 4),
        "net_pnl_usd": round(float(net), 4),
        "cost_usd": round(float(cost), 4),
        "net_roi": (round(float(net / cost), 6) if cost > 0 else None),
    }


def schedule_taker_fee(avg_price: float, contracts: float) -> float:
    """Published taker schedule fee for a whole position (estimate only)."""
    return float(fill_fee_usd(Decimal(str(avg_price)), Decimal(str(contracts)), maker=False))


# ------------------------------------------------------------------ DB helpers
def import_fills(conn, fills: Iterable[dict], *, source: str,
                 source_sha256: Optional[str] = None, retrieved_at: Optional[float] = None) -> dict:
    """Insert raw Kalshi fill objects idempotently. Commits.

    Returns counts: ``inserted``, ``duplicate`` (already stored), ``rejected``
    (unusable). Duplicate detection is by ``fill_id`` (UNIQUE constraint).
    """
    now = time.time() if retrieved_at is None else retrieved_at
    out = {"inserted": 0, "duplicate": 0, "rejected": 0}
    for raw in fills:
        f = parse_fill(raw)
        if f is None:
            out["rejected"] += 1
            continue
        cur = conn.execute(
            "INSERT OR IGNORE INTO order_fills(fill_id,order_id,ticker,side,action,count,price_usd,"
            "yes_price_usd,no_price_usd,fee_usd,is_taker,created_time,source,source_sha256,retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f["fill_id"], f["order_id"], f["ticker"], f["side"], f["action"], f["count"],
             f["price_usd"], f["yes_price_usd"], f["no_price_usd"], f["fee_usd"], f["is_taker"],
             f["created_time"], source, source_sha256, now))
        out["inserted" if cur.rowcount else "duplicate"] += 1
    conn.commit()
    return out


def position_from_fills(conn, order_id: str, side: Optional[str] = None) -> Optional[dict]:
    """Confirmed position for one exchange order, from stored fills only."""
    rows = conn.execute(
        "SELECT side, count, price_usd, fee_usd FROM order_fills WHERE order_id=?", (order_id,)
    ).fetchall()
    if not rows:
        return None
    n = Decimal(0)
    cost = Decimal(0)
    fees = Decimal(0)
    fee_known = True
    sides = set()
    for r in rows:
        sides.add(r["side"])
        c = Decimal(str(r["count"]))
        n += c
        cost += c * Decimal(str(r["price_usd"]))
        if r["fee_usd"] is None:
            fee_known = False
        else:
            fees += Decimal(str(r["fee_usd"]))
    if side is not None and sides != {side.lower()}:
        return {"side_mismatch": True, "sides": sorted(sides), "filled": float(n)}
    return {
        "side_mismatch": False,
        "filled": float(n),
        "avg_price_usd": float(cost / n) if n > 0 else None,
        "fees_usd": float(fees) if fee_known else None,
        "fee_known": fee_known,
        "n_fills": len(rows),
    }


def reconcile_trade(conn, trade_id: int, *, exchange_status: Optional[str] = None,
                    requested_override: Optional[float] = None) -> dict:
    """Write the confirmed fill position onto one trade row. Does not commit.

    Sets ``filled_contracts``, ``avg_fill_price_usd``, ``fees_usd``,
    ``fill_source`` and ``lifecycle_state``. A trade with no stored fills keeps
    ``fill_source='intended_unverified'`` and its intended values are NOT
    promoted to fills.
    """
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    if t is None:
        raise KeyError(f"trade {trade_id} not found")
    requested = Decimal(str(requested_override if requested_override is not None else (t["contracts"] or 0)))
    pos = position_from_fills(conn, t["kalshi_order_id"], side=t["side"]) if t["kalshi_order_id"] else None
    now = time.time()
    if pos is None or pos.get("side_mismatch"):
        state = _state_without_fills(exchange_status or t["status"], requested)
        if pos and pos.get("side_mismatch"):
            state = "accepted"  # conflicting evidence: refuse to count a position
        conn.execute("UPDATE trades SET lifecycle_state=?, fill_source=?, fills_checked_at=? WHERE id=?",
                     (state, FILL_SOURCE_UNVERIFIED, now, trade_id))
        return {"trade_id": trade_id, "fill_source": FILL_SOURCE_UNVERIFIED, "lifecycle_state": state,
                "filled_contracts": None, "side_mismatch": bool(pos and pos.get("side_mismatch"))}
    remaining = requested - Decimal(str(pos["filled"]))
    state = lifecycle_state(exchange_status or t["status"], requested, Decimal(str(pos["filled"])),
                            remaining)
    if str(t["status"] or "").lower() in ("closed", "settled"):
        state = str(t["status"]).lower()
    fee = pos["fees_usd"]
    conn.execute(
        "UPDATE trades SET lifecycle_state=?, fill_source=?, filled_contracts=?, avg_fill_price_usd=?, "
        "fees_usd=?, fills_checked_at=? WHERE id=?",
        (state, FILL_SOURCE_EXCHANGE, pos["filled"], pos["avg_price_usd"], fee, now, trade_id))
    return {"trade_id": trade_id, "fill_source": FILL_SOURCE_EXCHANGE, "lifecycle_state": state,
            "filled_contracts": pos["filled"], "avg_fill_price_usd": pos["avg_price_usd"],
            "fees_usd": fee, "fee_known": pos["fee_known"], "n_fills": pos["n_fills"],
            "side_mismatch": False}


def exit_position_from_fills(conn, order_id: str, held_side: str) -> Optional[dict]:
    """Held-side economics of a CLOSING order, from stored fills.

    A closing sell of a held YES position appears on Kalshi as a fill with
    ``action='sell'`` and ``side='no'``; its economic YES price is
    ``yes_price_dollars`` (the NO price is the complement). So the held-side
    price is yes_price for a YES position and no_price for a NO position,
    regardless of the fill's own side label.
    """
    rows = conn.execute(
        "SELECT count, yes_price_usd, no_price_usd, price_usd, fee_usd, side, action "
        "FROM order_fills WHERE order_id=?", (order_id,)).fetchall()
    if not rows:
        return None
    held = held_side.lower()
    n = Decimal(0)
    cost = Decimal(0)
    fees = Decimal(0)
    fee_known = True
    for r in rows:
        px = r["yes_price_usd"] if held == "yes" else r["no_price_usd"]
        if px is None:
            return None
        c = Decimal(str(r["count"]))
        n += c
        cost += c * Decimal(str(px))
        if r["fee_usd"] is None:
            fee_known = False
        else:
            fees += Decimal(str(r["fee_usd"]))
    return {"filled": float(n), "avg_price_usd": float(cost / n) if n > 0 else None,
            "fees_usd": float(fees) if fee_known else None, "fee_known": fee_known,
            "n_fills": len(rows)}


def reconcile_exit(conn, trade_id: int) -> dict:
    """Confirm a trade's EXIT from stored fills and, when both legs are
    confirmed, restate its realized P&L on the exchange basis. Does not commit.

    * No ``exit_order_id`` on a closed trade -> ``exit_fill_source='no_exit_order'``:
      the 'closed' status is an internal record only; the exchange position may
      still be open. Its P&L stays labelled intended/unverified.
    * Exit order without stored fills -> ``'intended_unverified'``.
    * Entry AND exit confirmed -> pnl on ``exchange_fill`` basis:
      gross = (exit - entry) x qty, net = gross - entry fee - exit fee.
    """
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    if t is None:
        raise KeyError(f"trade {trade_id} not found")
    now = time.time()
    if not t["exit_order_id"]:
        if str(t["status"] or "").lower() == "closed":
            conn.execute("UPDATE trades SET exit_fill_source='no_exit_order' WHERE id=?", (trade_id,))
            return {"trade_id": trade_id, "exit_fill_source": "no_exit_order"}
        return {"trade_id": trade_id, "exit_fill_source": None}
    ex = exit_position_from_fills(conn, t["exit_order_id"], t["side"] or "yes")
    if ex is None or ex["avg_price_usd"] is None:
        conn.execute("UPDATE trades SET exit_fill_source=? WHERE id=?",
                     (FILL_SOURCE_UNVERIFIED, trade_id))
        return {"trade_id": trade_id, "exit_fill_source": FILL_SOURCE_UNVERIFIED}
    conn.execute("UPDATE trades SET exit_filled_contracts=?, avg_exit_price_usd=?, exit_fees_usd=?, "
                 "exit_fill_source=?, fills_checked_at=? WHERE id=?",
                 (ex["filled"], ex["avg_price_usd"], ex["fees_usd"], FILL_SOURCE_EXCHANGE, now, trade_id))
    entry_verified = (t["fill_source"] == FILL_SOURCE_EXCHANGE and t["filled_contracts"] is not None)
    if entry_verified and ex["fees_usd"] is not None:
        qty = min(float(t["filled_contracts"]), ex["filled"])
        entry_px = float(t["avg_fill_price_usd"])
        gross = round((ex["avg_price_usd"] - entry_px) * qty, 4)
        fees = round(float(t["fees_usd"] or 0) + ex["fees_usd"], 4)
        conn.execute("UPDATE trades SET pnl_usd=?, net_pnl_usd=?, fees_usd=?, pnl_basis=? WHERE id=?",
                     (round(gross, 2), round(gross - fees, 4), fees, PNL_BASIS_EXCHANGE, trade_id))
        basis = PNL_BASIS_EXCHANGE
    else:
        basis = PNL_BASIS_UNVERIFIED
    return {"trade_id": trade_id, "exit_fill_source": FILL_SOURCE_EXCHANGE,
            "exit_filled_contracts": ex["filled"], "avg_exit_price_usd": ex["avg_price_usd"],
            "exit_fees_usd": ex["fees_usd"], "pnl_basis": basis}


def backfill_exit_order_ids(conn) -> int:
    """Copy exit order IDs from the hash-chained ledger ('exit' entries) onto
    trades that predate the ``exit_order_id`` column. Commits."""
    n = 0
    for r in conn.execute("SELECT payload FROM ledger WHERE kind='exit' ORDER BY seq").fetchall():
        try:
            e = json.loads(r["payload"])
        except (TypeError, ValueError):
            continue
        tid, oid = e.get("trade_id"), e.get("kalshi_order_id")
        if tid and oid:
            cur = conn.execute("UPDATE trades SET exit_order_id=? WHERE id=? AND exit_order_id IS NULL",
                               (oid, tid))
            n += cur.rowcount
    conn.commit()
    return n


def reconcile_all(conn) -> dict:
    """Reconcile every trade against stored fills. Commits once at the end."""
    out = {"exchange_fills": 0, "intended_unverified": 0, "by_state": {}, "exits": {}}
    for r in conn.execute("SELECT id FROM trades ORDER BY id").fetchall():
        res = reconcile_trade(conn, r["id"])
        ex = reconcile_exit(conn, r["id"])
        k = ex["exit_fill_source"] or "no_exit"
        out["exits"][k] = out["exits"].get(k, 0) + 1
        out[res["fill_source"]] = out.get(res["fill_source"], 0) + 1
        out["by_state"][res["lifecycle_state"]] = out["by_state"].get(res["lifecycle_state"], 0) + 1
    conn.commit()
    return out


def settle_trade_once(conn, trade_id: int, *, won: bool, settled_at: float,
                      outcome_source: str, game_id: Optional[str] = None,
                      verified_source: Optional[str] = None) -> Optional[dict]:
    """Net-settle one OPEN trade exactly once. Returns the applied record or None.

    Idempotent: the ``status`` guard means a settled row is never re-settled,
    and ``settlements`` carries a partial UNIQUE index on ``trade_id``. Uses the
    exchange-filled position when present, otherwise the intended order with a
    schedule-estimated fee (basis recorded). Does not commit.
    """
    from .db import OPEN_TRADE_STATUSES
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    if t is None or t["status"] not in OPEN_TRADE_STATUSES:
        return None
    if t["fill_source"] == FILL_SOURCE_EXCHANGE and t["filled_contracts"] is not None:
        qty = float(t["filled_contracts"])
        px = float(t["avg_fill_price_usd"])
        fee = float(t["fees_usd"]) if t["fees_usd"] is not None else schedule_taker_fee(px, qty)
        basis = PNL_BASIS_EXCHANGE
        fee_basis = "exchange_fee_cost" if t["fees_usd"] is not None else "schedule_estimate"
    else:
        qty = float(t["contracts"] or 0)
        px = float(t["price_usd"] or 0)
        fee = schedule_taker_fee(px, qty)
        basis = PNL_BASIS_UNVERIFIED
        fee_basis = "schedule_estimate"
    if qty <= 0:
        return None
    pnl = net_settlement(avg_price=px, contracts=qty, won=won, fee_usd=fee)
    outcome = "win" if won else "loss"
    cur = conn.execute(
        "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, net_pnl_usd=?, "
        "fees_usd=?, pnl_basis=?, lifecycle_state='settled', exit_reason=? WHERE id=? AND status IN ("
        + ",".join("?" * len(OPEN_TRADE_STATUSES)) + ")",
        (settled_at, outcome, round((pnl["gross_pnl_usd"]), 2), pnl["net_pnl_usd"], pnl["fees_usd"],
         basis, f"settled via {outcome_source}; fee_basis={fee_basis}", trade_id,
         *OPEN_TRADE_STATUSES))
    if cur.rowcount == 0:  # lost a race / already settled: never double-count
        return None
    conn.execute(
        "INSERT OR IGNORE INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd,"
        "net_pnl_usd,fees_usd,pnl_basis,filled_contracts,avg_price_usd) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (trade_id, game_id, settled_at, verified_source or outcome_source, outcome,
         pnl["gross_pnl_usd"], pnl["net_pnl_usd"], pnl["fees_usd"], basis, qty, px))
    return {"trade_id": trade_id, "outcome": outcome, "basis": basis, "fee_basis": fee_basis,
            "qty": qty, "avg_price": px, **pnl}


def book_summary(conn) -> dict:
    """Split realized results into separate books; never blends them.

    * ``actual_demo``: settled or closed trades whose contracts and price come
      from confirmed exchange fills (``pnl_basis='exchange_fill'``).
    * ``unverified_intended``: settled/closed trades from intended orders only.
    * ``open_unfilled``: resting/accepted orders with no confirmed fill (no
      exposure has been taken).
    """
    out = {"actual_demo": {"n": 0, "cost_usd": 0.0, "gross_pnl_usd": 0.0, "fees_usd": 0.0,
                           "net_pnl_usd": 0.0},
           "unverified_intended": {"n": 0, "gross_pnl_usd": 0.0, "net_pnl_usd": None},
           "open_unfilled": {"n": 0}}
    for t in conn.execute("SELECT * FROM trades").fetchall():
        if t["status"] in ("settled", "closed"):
            if t["pnl_basis"] == PNL_BASIS_EXCHANGE and t["filled_contracts"] is not None:
                b = out["actual_demo"]
                b["n"] += 1
                cost = float(t["filled_contracts"]) * float(t["avg_fill_price_usd"])
                b["cost_usd"] += cost
                b["gross_pnl_usd"] += float(t["pnl_usd"] or 0)
                b["fees_usd"] += float(t["fees_usd"] or 0)
                b["net_pnl_usd"] += float(t["net_pnl_usd"] if t["net_pnl_usd"] is not None else (t["pnl_usd"] or 0))
            else:
                b = out["unverified_intended"]
                b["n"] += 1
                b["gross_pnl_usd"] += float(t["pnl_usd"] or 0)
        elif t["status"] in ("resting", "accepted", "pending", "placed", "placed_local", "open", "executed") \
                and t["fill_source"] != FILL_SOURCE_EXCHANGE:
            out["open_unfilled"]["n"] += 1
    a = out["actual_demo"]
    a["roi_net"] = round(a["net_pnl_usd"] / a["cost_usd"], 6) if a["cost_usd"] > 0 else None
    for k in ("cost_usd", "gross_pnl_usd", "fees_usd", "net_pnl_usd"):
        a[k] = round(a[k], 4)
    out["unverified_intended"]["gross_pnl_usd"] = round(out["unverified_intended"]["gross_pnl_usd"], 4)
    return out


def snapshot_fills_from_payload(payload: Any) -> list[dict]:
    """Collect every fill object from a Kalshi DEMO snapshot JSON (any nesting)."""
    found: list[dict] = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "fills" and isinstance(v, list):
                    found.extend(x for x in v if isinstance(x, dict))
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(payload)
    return found


def dumps_summary(obj) -> str:
    return json.dumps(obj, sort_keys=True, default=str)


def _cli(argv: Optional[list[str]] = None) -> int:
    """``python -m savehumanity.order_accounting import|report``.

    ``import`` loads fills from a hashed Kalshi DEMO snapshot JSON (idempotent),
    records an ``ingestions`` row with the file SHA-256, then reconciles every
    trade. ``report`` prints the split books as JSON. Neither command touches
    the network or places orders.
    """
    import argparse
    from .db import connect, sha256_file

    ap = argparse.ArgumentParser(prog="savehumanity.order_accounting")
    sub = ap.add_subparsers(dest="cmd", required=True)
    imp = sub.add_parser("import")
    imp.add_argument("--db", required=True)
    imp.add_argument("--snapshot", required=True)
    sub.add_parser("backfill-exits").add_argument("--db", required=True)
    rep = sub.add_parser("report")
    rep.add_argument("--db", required=True)
    args = ap.parse_args(argv)
    conn = connect(args.db)
    if args.cmd == "backfill-exits":
        n = backfill_exit_order_ids(conn)
        print(dumps_summary({"exit_order_ids_backfilled": n, "reconcile": reconcile_all(conn)}))
    elif args.cmd == "import":
        from pathlib import Path
        path = Path(args.snapshot)
        digest = sha256_file(path)
        fills = snapshot_fills_from_payload(json.loads(path.read_text()))
        res = import_fills(conn, fills, source=f"snapshot:{path.name}", source_sha256=digest)
        conn.execute("INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count,notes) "
                     "VALUES(?,?,?,?,?,?,?)",
                     ("kalshi_demo", str(path), time.time(), digest, "kalshi_demo_fills",
                      res["inserted"], f"import_fills inserted={res['inserted']} dup={res['duplicate']} "
                                       f"rejected={res['rejected']}"))
        conn.commit()
        recon = reconcile_all(conn)
        print(dumps_summary({"import": res, "reconcile": recon, "snapshot_sha256": digest}))
    else:
        print(dumps_summary(book_summary(conn)))
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
