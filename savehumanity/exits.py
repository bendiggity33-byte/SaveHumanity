"""Pre-registered exit discipline (v2). Every position gets an explicit,
reasoned exit decision every cycle — holding is a decision too, and it is
logged as one.

Rules (first match wins; thresholds in Config, frozen per strategy in the
v2 pre-registrations). All prices are HELD-SIDE prices: for a YES position
the held-side price is the yes price; for NO it is 1 - yes price. The entry
price stored on the trade (price_usd) is the held-side price paid.

  1 HARD_STOP           held-side price <= exit_hard_stop_fraction * entry
                        (capital preservation dominates any thesis)
  2 STOP_LOSS           adverse move >= exit_stop_loss_usd ($0.10 — the same
                        sharp-move threshold as the jump detector)
  3 THESIS_INVALIDATED  model EV at the CURRENT price < 0 (the simulation no
                        longer supports holding at market)
  4 TAKE_PROFIT         favorable move >= exit_take_profit_usd ($0.30) or
                        held-side price >= exit_take_profit_price ($0.90):
                        lock in the gain; re-entry must re-pass all gates
  else HOLD with reasoning (current EV, adverse/gain vs entry)

Exits are idempotent (deterministic client_order_id per trade), execute as
SELLs on the Kalshi DEMO API in live mode only, realize PnL into the trade
row, and append a hash-chained ledger entry. Seed/mock modes record the
exit locally without touching the network order path unless a client is
injected (tests). A failed sell leaves the trade OPEN with the failure
logged to limitations_log — never silently dropped.
"""
from __future__ import annotations

import time

from .config import Config
from .db import OPEN_TRADE_STATUSES, log_limitation
from .ledger import append_entry
from .staking import client_order_id, ev_per_contract


def evaluate_exit(*, entry_price: float, current_price: float,
                  model_prob_now: float | None, cfg: Config,
                  fee_rate: float | None = None) -> dict:
    """Pure exit evaluation. Prices are held-side (see module docstring).

    Returns {action: 'EXIT'|'HOLD', rule, reason, adverse_usd, gain_usd, ev_now}.
    """
    fee = cfg.fee_rate if fee_rate is None else fee_rate
    if entry_price is None or current_price is None or entry_price <= 0:
        return {"action": "HOLD", "rule": "NO_MARKET_PRICE",
                "reason": "no tradable current price; hold (cannot evaluate exit)",
                "adverse_usd": 0.0, "gain_usd": 0.0, "ev_now": None}
    adverse = round(entry_price - current_price, 4)   # >0 means losing
    gain = round(current_price - entry_price, 4)      # >0 means winning
    ev_now = ev_per_contract(model_prob_now, current_price, fee) if model_prob_now is not None else None

    def exit_(rule, why):
        return {"action": "EXIT", "rule": rule,
                "reason": f"{rule}: {why} (entry=${entry_price:.2f} now=${current_price:.2f} "
                          f"adverse=${adverse:.2f} gain=${gain:.2f} EV_now=" +
                          (f"${ev_now:.3f}" if ev_now is not None else "n/a") + ")",
                "adverse_usd": adverse, "gain_usd": gain, "ev_now": ev_now}

    # v3 penny guard (session sh20e0bddf): a <=50%-of-entry print on a cheap
    # contract can be a single cent of noise (trade 1: $0.02->$0.01, adverse
    # $0.01, realized -$1.25 on 125 contracts while EV_now was +$0.250). The
    # percentage rule therefore also requires a minimum ABSOLUTE adverse move;
    # below it the position falls through to the $-based rules below.
    _min_adv = getattr(cfg, "exit_hard_stop_min_adverse_usd", 0.05)
    penny_deferred = (current_price <= cfg.exit_hard_stop_fraction * entry_price
                      and adverse < _min_adv)
    if (current_price <= cfg.exit_hard_stop_fraction * entry_price
            and adverse >= _min_adv):
        return exit_("HARD_STOP",
                     f"held-side price <= {cfg.exit_hard_stop_fraction:.0%} of entry "
                     f"and adverse move >= ${_min_adv:.2f} (penny-noise guard)")
    if adverse >= cfg.exit_stop_loss_usd:
        return exit_("STOP_LOSS",
                     f"adverse move >= ${cfg.exit_stop_loss_usd:.2f} sharp-move threshold")
    if ev_now is not None and ev_now < 0:
        return exit_("THESIS_INVALIDATED",
                     "model EV at current price is negative; simulation no longer supports the position")
    if gain >= cfg.exit_take_profit_usd or current_price >= cfg.exit_take_profit_price:
        return exit_("TAKE_PROFIT",
                     f"favorable move >= ${cfg.exit_take_profit_usd:.2f} or price >= ${cfg.exit_take_profit_price:.2f}; lock in, re-entry must re-pass gates")
    return {"action": "HOLD", "rule": "HOLD",
            "reason": (f"HOLD: no exit rule triggered (entry=${entry_price:.2f} now=${current_price:.2f} "
                       f"adverse=${adverse:.2f} gain=${gain:.2f} EV_now=" +
                       (f"${ev_now:.3f}" if ev_now is not None else "n/a") + ")"
                       + (f"; penny guard: price <=50% of entry but adverse ${adverse:.2f} < "
                          f"${_min_adv:.2f} minimum — 1-cent noise must not force an exit"
                          if penny_deferred else "")),
            "adverse_usd": adverse, "gain_usd": gain, "ev_now": ev_now}


def held_side_price(side: str, yes_price: float | None) -> float | None:
    """Convert a YES market price to the held-side price for `side`."""
    if yes_price is None:
        return None
    return (1.0 - yes_price) if (side or "").lower() == "no" else yes_price


def _latest_model_prob(conn, trade) -> float | None:
    """Most recent signal model_prob for this trade's ticker (else entry signal)."""
    if trade["signal_id"]:
        r = conn.execute("SELECT model_prob FROM signals WHERE id=?", (trade["signal_id"],)).fetchone()
        if r and r["model_prob"] is not None:
            latest = conn.execute(
                "SELECT model_prob FROM signals WHERE ticker=? AND model_prob IS NOT NULL ORDER BY id DESC LIMIT 1",
                (trade["ticker"],)).fetchone()
            return latest[0] if latest else r["model_prob"]
    return None


def _fee_estimate(price: float, contracts: int) -> float:
    """Published Kalshi taker fee (ASSUMED taker: upper bound for resting fills)."""
    from .kalshi_fees__sh22b68fa5 import taker_fee_usd
    if contracts <= 0 or not (0 < price < 1):
        return 0.0
    return float(taker_fee_usd(price, contracts))


def _realize_exit_fill(conn, fresh, *, qty: int, exit_avg: float, exit_fees: float | None,
                       rule: str, reason: str, exit_coid: str, kalshi_oid: str | None,
                       basis: str, now: float | None = None) -> dict:
    """Book realized P&L for ``qty`` contracts that the exit actually FILLED.

    Realized = (exit_avg - entry) * qty - entry_fee_share - exit_fee.
    Entry fee is the exchange-reported ``fill_fees_usd`` when present, else the
    published taker estimate (labelled ``fees=assumed`` in the ledger). The
    trade closes only when every contract is out; a partial exit reduces the
    open ``contracts`` and leaves the rest held.
    """
    now = time.time() if now is None else now
    entry = float(fresh["price_usd"] or 0)
    held = int(fresh["contracts"] or 0)
    qty = max(0, min(int(qty), held))
    entry_total_fee = (float(fresh["fill_fees_usd"]) if fresh["fill_fees_usd"] is not None
                       else _fee_estimate(entry, held))
    entry_fee = entry_total_fee * (qty / held) if held else 0.0
    if exit_fees is None:
        exit_fee, fee_src = _fee_estimate(exit_avg, qty), "assumed_taker"
    else:
        exit_fee, fee_src = float(exit_fees), "exchange"
    realized = round((exit_avg - entry) * qty - entry_fee - exit_fee, 2)
    prev_pnl = float(fresh["pnl_usd"] or 0.0)
    prev_exit_qty = int(fresh["exit_filled_contracts"] or 0)
    prev_exit_avg = float(fresh["exit_avg_price_usd"] or 0.0)
    new_exit_qty = prev_exit_qty + qty
    new_exit_avg = round((prev_exit_avg * prev_exit_qty + exit_avg * qty) / new_exit_qty, 6) if new_exit_qty else None
    remaining = held - qty
    from .order_lifecycle import EXIT_SUBMITTED, CLOSED, FILLED, PARTIALLY_FILLED, record_transition
    record_transition(conn, fresh["id"], EXIT_SUBMITTED, source="exit_fill", detail=rule,
                      ts=now, exit_submitted_at=fresh["exit_submitted_at"] or now)
    base_reason = f"{reason} [exit_coid={exit_coid}] basis={basis} fees={fee_src}"
    if remaining <= 0:
        record_transition(conn, fresh["id"], CLOSED, source="exit_fill", detail=f"{rule} qty={qty}", ts=now,
                          status="closed", exit_reason=base_reason, pnl_usd=round(prev_pnl + realized, 2),
                          settled_at=now, exit_order_id=kalshi_oid, exit_client_order_id=exit_coid,
                          exit_filled_contracts=new_exit_qty, exit_avg_price_usd=new_exit_avg,
                          exit_fees_usd=round((float(fresh["exit_fees_usd"] or 0.0) + exit_fee), 4))
    else:
        entry_state = FILLED if (fresh["lifecycle_state"] in (None, FILLED, "legacy", "")) else PARTIALLY_FILLED
        record_transition(conn, fresh["id"], entry_state, source="exit_partial", detail=f"{rule} qty={qty}",
                          ts=now, status="executed", contracts=remaining, filled_contracts=remaining,
                          remaining_contracts=0, pnl_usd=round(prev_pnl + realized, 2),
                          exit_reason=base_reason, exit_order_id=None, exit_client_order_id=None,
                          exit_submitted_at=None, exit_filled_contracts=new_exit_qty,
                          exit_avg_price_usd=new_exit_avg,
                          exit_fees_usd=round((float(fresh["exit_fees_usd"] or 0.0) + exit_fee), 4))
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": rule, "exit_price": round(exit_avg, 4),
                                "entry_price": entry, "contracts": qty,
                                "fully_closed": remaining <= 0, "remaining_contracts": max(remaining, 0),
                                "realized_pnl_usd": realized, "client_order_id": exit_coid,
                                "kalshi_order_id": kalshi_oid, "basis": basis, "fees": fee_src,
                                "exit_fee_usd": round(exit_fee, 4), "entry_fee_usd": round(entry_fee, 4)}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT" if remaining <= 0 else "EXIT_PARTIAL",
            "rule": rule, "exit_price": round(exit_avg, 4), "realized_pnl_usd": realized,
            "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid, "basis": basis,
            "contracts_exited": qty, "contracts_remaining": max(remaining, 0)}


def apply_exit(conn, trade, decision: dict, *, current_held_price: float,
               client=None, mode: str = "seed") -> dict | None:
    """Execute an EXIT decision for one open trade. Idempotent.

    Accounting rules (directive P1, 2026-12-30):

    * Only CONFIRMED contracts can be sold or realized (see
      ``order_lifecycle.confirmed_quantity``). A trade with no fill is deferred.
    * A live SELL only moves the trade to ``exit_submitted``. Realized P&L is
      booked when the exit fills (immediately if the response shows a fill, or
      later through :func:`confirm_exit_orders`), never from the quote.
    * Exchange-backed trades (``source='kalshi_demo'``) are NEVER closed on
      paper: seed/mock modes or a missing client refuse with ``EXIT_BLOCKED``.
      Only ``mock_kalshi_demo`` rows may be closed in simulation, and every
      such close is labelled ``basis=simulated_mock``.
    """
    fresh = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    if fresh is None or fresh["status"] not in OPEN_TRADE_STATUSES:
        return None  # already closed/settled — never double-sell
    from .order_lifecycle import (EXIT_SUBMITTED, execution_basis, confirmed_quantity,
                                  classify_exchange_order, record_transition)
    if fresh["lifecycle_state"] == EXIT_SUBMITTED:
        return {"trade_id": fresh["id"], "action": "EXIT_PENDING", "rule": decision["rule"],
                "reason": "exit order already submitted; realized P&L waits for a confirmed exit fill"}
    basis = execution_basis(fresh)
    qty = confirmed_quantity(fresh)
    if qty <= 0:
        # v3 unfilled-order guard (sh20e0bddf) generalized: nothing confirmed, nothing to sell.
        append_entry(conn, "exit_deferred_unfilled",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                      "lifecycle_state": fresh["lifecycle_state"],
                      "reason": "no confirmed fill; no contracts held to sell"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED", "rule": decision["rule"],
                "reason": "no confirmed fill; sell deferred until the exchange confirms a fill"}
    exit_coid = client_order_id(fresh["strategy_id"] or "SH-EXIT",
                                f"EXIT|{fresh['ticker']}|trade{fresh['id']}")
    live_exchange = (mode == "live" and client is not None and basis != "simulated_mock")
    if not live_exchange and basis != "simulated_mock":
        # Exchange-backed position without a live client: refuse, never paper-close it.
        log_limitation(conn, "exits",
                       f"exit blocked for exchange trade {fresh['id']} {fresh['ticker']} (mode={mode})",
                       "position stays OPEN; realized P&L not booked without an exchange sell",
                       "run the exit in live mode with an authenticated demo client", status="open")
        return {"trade_id": fresh["id"], "action": "EXIT_BLOCKED", "rule": decision["rule"],
                "reason": f"exchange-backed trade cannot be closed in mode={mode} (no sell sent)"}
    if live_exchange:
        # Kalshi quotes price in YES terms: a NO position held at $h has
        # yes_price = 1 - h. (Passing the held price for a NO side was a bug.)
        held_side = (fresh["side"] or "yes").lower()
        yes_price = current_held_price if held_side == "yes" else 1.0 - current_held_price
        try:
            resp = client.place_order(ticker=fresh["ticker"], action="sell", side=held_side,
                                      count=qty, yes_price_dollars=yes_price,
                                      client_order_id=exit_coid)
        except Exception as e:
            log_limitation(conn, "exits",
                           f"demo SELL failed for trade {fresh['id']} {fresh['ticker']}: {e}",
                           "position remains OPEN; exit will be retried next cycle",
                           "check demo balance/position; deterministic exit client_order_id prevents duplicates",
                           status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": f"sell failed: {e}; trade left open for retry"}
        order = (resp or {}).get("order") or {}
        kalshi_oid = order.get("order_id")
        now = time.time()
        if not kalshi_oid:
            log_limitation(conn, "exits", f"SELL response for trade {fresh['id']} had no order_id",
                           "exit state unknown; trade left open, no P&L booked",
                           "reconcile demo orders by exit client_order_id before retrying", status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": "sell response lacked order_id; no P&L booked"}
        cls = classify_exchange_order(order, qty)
        record_transition(conn, fresh["id"], EXIT_SUBMITTED, source="exit_submit", detail=decision["rule"],
                          ts=now, exit_order_id=kalshi_oid, exit_client_order_id=exit_coid,
                          exit_submitted_at=now, status="executed")
        if cls["filled"] > 0:
            return _realize_exit_fill(conn, conn.execute("SELECT * FROM trades WHERE id=?", (fresh["id"],)).fetchone(),
                                      qty=cls["filled"], exit_avg=cls["avg_fill_price_usd"] or current_held_price,
                                      exit_fees=cls["fees_usd"], rule=decision["rule"], reason=decision["reason"],
                                      exit_coid=exit_coid, kalshi_oid=kalshi_oid, basis=basis, now=now)
        return {"trade_id": fresh["id"], "action": "EXIT_SUBMITTED", "rule": decision["rule"],
                "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid,
                "reason": "sell accepted, unfilled; realized P&L waits for a confirmed exit fill"}
    # Simulated (mock_kalshi_demo) paper close, explicitly labelled.
    return _realize_exit_fill(conn, fresh, qty=qty, exit_avg=current_held_price, exit_fees=None,
                              rule=decision["rule"], reason=decision["reason"], exit_coid=exit_coid,
                              kalshi_oid=None, basis=basis)


def confirm_exit_orders(conn, client) -> list[dict]:
    """Read-only exit reconciliation: realize P&L only for confirmed exit fills.

    For each trade in ``exit_submitted``: a terminal exchange status (executed,
    or canceled/expired with a partial fill) realizes the confirmed quantity;
    a canceled order with zero fill reverts the trade to HOLDING so the exit
    can be retried. A still-resting sell changes nothing.
    """
    from .order_lifecycle import EXIT_SUBMITTED, classify_exchange_order, FILLED, PARTIALLY_FILLED, record_transition
    pending = conn.execute("SELECT * FROM trades WHERE lifecycle_state=? AND exit_order_id IS NOT NULL",
                           (EXIT_SUBMITTED,)).fetchall()
    if not pending or client is None or not hasattr(client, "get_orders"):
        return []
    by_id: dict[str, dict] = {}
    for st in ("executed", "canceled"):
        try:
            for o in (client.get_orders(status=st) or {}).get("orders") or []:
                if isinstance(o, dict) and o.get("order_id"):
                    by_id[o["order_id"]] = o
        except Exception as e:  # noqa: BLE001 - reconciliation is best-effort
            log_limitation(conn, "exits", f"exit reconciliation read failed: {e}",
                           "exit orders stay exit_submitted; no P&L booked", "retry next cycle", status="open")
            return []
    out: list[dict] = []
    for t in pending:
        o = by_id.get(t["exit_order_id"])
        if o is None:
            continue
        qty_requested = int(t["contracts"] or 0)
        cls = classify_exchange_order(o, qty_requested)
        if cls["state"] not in ("filled", "cancelled", "rejected"):
            continue  # still working on the exchange
        if cls["filled"] > 0:
            rec = _realize_exit_fill(conn, t, qty=cls["filled"],
                                     exit_avg=cls["avg_fill_price_usd"] or float(t["price_usd"] or 0),
                                     exit_fees=cls["fees_usd"], rule="CONFIRMED_EXIT_FILL",
                                     reason=f"exit fill confirmed by exchange ({cls['exchange_status']})",
                                     exit_coid=t["exit_client_order_id"] or "", kalshi_oid=t["exit_order_id"],
                                     basis="exchange_fill")
            out.append(rec)
            continue
        # Zero fill on a terminal exit order: the position is still held.
        back = FILLED if (t["filled_contracts"] in (None, t["contracts"])) else PARTIALLY_FILLED
        record_transition(conn, t["id"], back, source="exit_unfilled",
                          detail=f"exit order {cls['exchange_status']} with 0 fills; position still held",
                          exit_order_id=None, exit_client_order_id=None, exit_submitted_at=None)
        out.append({"trade_id": t["id"], "action": "EXIT_UNFILLED_REVERTED", "ticker": t["ticker"],
                    "exchange_status": cls["exchange_status"]})
    return out


def refresh_open_order_statuses(conn, *, client=None, mode: str = "seed") -> list[dict]:
    """Synchronize DB order state with the Kalshi DEMO exchange (live mode only).

    Every DB order that carries a ``kalshi_order_id`` and is still working
    (``resting`` / ``partially_filled`` / legacy ``submit_unknown``) is matched to
    the exchange's own order object and classified by its CONFIRMED fill
    quantity (``order_lifecycle.classify_exchange_order``). The lifecycle
    transition and the fill fields are written together, with an
    ``order_events`` audit row per real change. Status words alone never
    promote a trade. Failures leave DB state untouched and are logged once.
    """
    from .order_lifecycle import apply_classification, classify_exchange_order, legacy_status
    if client is None or mode != "live" or not hasattr(client, "get_orders"):
        return []
    by_id: dict[str, dict] = {}
    try:
        for st in ("executed", "resting"):
            payload = client.get_orders(status=st) or {}
            for o in (payload.get("orders") if isinstance(payload, dict) else []) or []:
                if isinstance(o, dict) and o.get("order_id"):
                    by_id.setdefault(o["order_id"], {**o, "status": o.get("status") or st})
    except Exception as e:  # noqa: BLE001 - refresh must never break the cycle
        log_limitation(conn, "exits", f"order-status refresh failed: {e}",
                       "resting trades keep their DB status this cycle; sells stay deferred",
                       "check demo get_orders status names in Actions logs", status="open")
        return []
    try:
        for o in (client.get_orders(status="canceled") or {}).get("orders") or []:
            if isinstance(o, dict) and o.get("order_id") and o["order_id"] not in by_id:
                by_id[o["order_id"]] = {**o, "status": o.get("status") or "canceled"}
    except Exception:
        pass  # best-effort; the executed/resting view above still stands
    if not by_id:
        return []
    changed: list[dict] = []
    working = conn.execute(
        "SELECT * FROM trades WHERE kalshi_order_id IS NOT NULL AND "
        "(status IN ('resting','partially_filled','submit_unknown') OR lifecycle_state IN ('resting','partially_filled','submit_unknown')) "
        "AND (lifecycle_state IS NULL OR lifecycle_state NOT IN ('closed','settled','cancelled','rejected'))").fetchall()
    for t in working:
        o = by_id.get(t["kalshi_order_id"])
        if o is None:
            continue
        cls = classify_exchange_order(o, int(t["contracts"] or 0))
        before = t["lifecycle_state"] or "legacy"
        if cls["state"] == "submit_unknown":
            continue  # cannot classify an unrecognised status; keep current state
        try:
            apply_classification(conn, t["id"], cls, source="order_refresh")
        except Exception as e:  # noqa: BLE001 - one inconsistent row must not stop the refresh
            from .order_lifecycle import IllegalTransition
            if not isinstance(e, IllegalTransition):
                raise
            log_limitation(conn, "exits", f"illegal order transition for trade {t['id']}: {e}",
                           "trade left unchanged; its P&L stays excluded", "inspect order_events for this trade",
                           status="open")
            continue
        conn.execute("UPDATE trades SET status=? WHERE id=?", (legacy_status(cls["state"]), t["id"]))
        conn.commit()
        if before != cls["state"]:
            changed.append({"trade_id": t["id"], "ticker": t["ticker"], "from": before,
                            "to": cls["state"], "filled": cls["filled"], "requested": cls["requested"],
                            "exchange_status": cls["exchange_status"]})
    if changed:
        append_entry(conn, "order_status_refresh", {
            "promoted": [c for c in changed if c["to"] == "filled"],
            "partial": [c for c in changed if c["to"] == "partially_filled"],
            "canceled": [c for c in changed if c["to"] == "cancelled"],
            "transitions": changed,
        }, ts=time.time())
    return changed


def reconcile_demo_orders(conn, client) -> dict:
    """Strictly READ-ONLY reconciliation between Kalshi DEMO account
    (balance, positions, resting/executed/canceled orders, fills) and local DB
    ``trades``. Never places or cancels an order."""
    out: dict = {
        "balance": None,
        "positions": [],
        "orders_by_status": {"resting": [], "executed": [], "canceled": []},
        "fills": [],
        "unrecorded_sh_orders": [],
        "db_status_mismatches": [],
        "db_open_trades": [],
        "errors": [],
    }
    try:
        out["balance"] = client.get_balance()
    except Exception as e:
        out["errors"].append(f"get_balance: {e}")
    try:
        pos_resp = client.get_positions() or {}
        out["positions"] = (pos_resp.get("market_positions")
                            or pos_resp.get("positions")
                            or [])
    except Exception as e:
        out["errors"].append(f"get_positions: {e}")
    exchange_by_oid: dict[str, dict] = {}
    exchange_by_coid: dict[str, dict] = {}
    for st in ("resting", "executed", "canceled"):
        try:
            resp = client.get_orders(status=st) or {}
            orders = (resp.get("orders") if isinstance(resp, dict) else []) or []
            out["orders_by_status"][st] = orders
            for o in orders:
                if isinstance(o, dict):
                    if o.get("order_id"):
                        exchange_by_oid[o["order_id"]] = o
                    if o.get("client_order_id"):
                        exchange_by_coid[o["client_order_id"]] = o
        except Exception as e:
            out["errors"].append(f"get_orders({st}): {e}")
    if hasattr(client, "request"):
        try:
            fills_resp = client.request("GET", "/portfolio/fills?limit=200") or {}
            out["fills"] = fills_resp.get("fills") or []
        except Exception as e:
            out["errors"].append(f"get_fills: {e}")

    db_trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    db_oids = {t["kalshi_order_id"]: t for t in db_trades if t.get("kalshi_order_id")}
    db_coids = {t["client_order_id"]: t for t in db_trades if t.get("client_order_id")}

    for oid, o in exchange_by_oid.items():
        coid = str(o.get("client_order_id") or "")
        if oid not in db_oids and coid not in db_coids and coid.startswith("sh-"):
            out["unrecorded_sh_orders"].append({
                "order_id": oid, "client_order_id": coid,
                "ticker": o.get("ticker"), "side": o.get("side"),
                "action": o.get("action"), "status": o.get("status"),
                "fill_count": o.get("fill_count"), "yes_price_dollars": o.get("yes_price_dollars"),
                "created_time": o.get("created_time"),
            })

    for t in db_trades:
        if t.get("status") in OPEN_TRADE_STATUSES:
            out["db_open_trades"].append({
                "id": t["id"], "ticker": t["ticker"], "status": t["status"],
                "side": t["side"], "contracts": t["contracts"],
                "price_usd": t["price_usd"], "kalshi_order_id": t.get("kalshi_order_id"),
            })
        oid = t.get("kalshi_order_id")
        if oid and oid in exchange_by_oid:
            ex_st = str(exchange_by_oid[oid].get("status") or "").lower()
            if ex_st and ex_st != str(t.get("status") or "").lower() and t.get("status") == "resting":
                out["db_status_mismatches"].append({
                    "trade_id": t["id"], "ticker": t["ticker"],
                    "db_status": t["status"], "exchange_status": ex_st,
                    "kalshi_order_id": oid,
                })
    return out


def evaluate_open_exits(conn, cfg: Config, *, client=None, mode: str = "seed") -> list[dict]:
    """Evaluate the exit rules for every open position. HOLDs are summarized
    (one ledger entry per cycle with counts + per-trade rules), EXITs are
    executed immediately. Returns only the trades that exited (or failed)."""
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    try:
        refresh_open_order_statuses(conn, client=client, mode=mode)
        if mode == "live":
            confirm_exit_orders(conn, client)
    except Exception:  # noqa: BLE001 - refresh is best-effort; evaluation continues
        pass
    open_trades = conn.execute(
        "SELECT * FROM trades WHERE " + open_status_sql(), OPEN_TRADE_STATUSES).fetchall()
    outcomes, holds = [], []
    for t in open_trades:
        # Never exit a position that settlement is about to resolve at expiry
        # value: final+verified games are settlement's job, not the exiter's.
        gid_row = conn.execute("SELECT game_id FROM markets WHERE ticker=?", (t["ticker"],)).fetchone()
        if gid_row and gid_row[0]:
            gv = conn.execute("SELECT status, verified FROM games WHERE game_id=?",
                              (gid_row[0],)).fetchone()
            if gv and gv["status"] == "final" and gv["verified"] == 1:
                holds.append({"trade_id": t["id"], "ticker": t["ticker"],
                              "rule": "SETTLEMENT_PENDING"})
                continue
        # Price selection (session sh_4b843912): never trust a stored mid
        # from a dead book (0/100 -> fictitious $0.50). usable_yes_price
        # prefers a recomputed live-book mid, falls back to the last traded
        # price on dead books (decided events), then scans recent ticks.
        from .price_tracker import usable_yes_price
        yes_price, price_source = None, "none"
        mkt = conn.execute(
            "SELECT yes_bid, yes_ask, yes_mid, last_price FROM markets WHERE ticker=?",
            (t["ticker"],)).fetchone()
        if mkt:
            yes_price, price_source = usable_yes_price(
                mkt["yes_bid"], mkt["yes_ask"], mkt["yes_mid"], mkt["last_price"])
        if yes_price is None:
            for tick in conn.execute(
                    "SELECT yes_bid, yes_ask, yes_mid, last_price FROM price_ticks "
                    "WHERE ticker=? ORDER BY ts DESC, id DESC LIMIT 50",
                    (t["ticker"],)).fetchall():
                yes_price, price_source = usable_yes_price(
                    tick["yes_bid"], tick["yes_ask"], tick["yes_mid"], tick["last_price"])
                if yes_price is not None:
                    price_source = "tick_" + price_source
                    break
        held = held_side_price(t["side"] or "yes", yes_price)
        decision = evaluate_exit(entry_price=float(t["price_usd"] or 0),
                                 current_price=held,
                                 model_prob_now=_latest_model_prob(conn, t), cfg=cfg)
        if decision["action"] == "EXIT" and held is not None:
            applied = apply_exit(conn, t, decision, current_held_price=held,
                                 client=client, mode=mode)
            if applied:
                applied["price_source"] = price_source
                outcomes.append(applied)
        else:
            holds.append({"trade_id": t["id"], "ticker": t["ticker"], "rule": decision["rule"],
                          "price_source": price_source})
    append_entry(conn, "exit_evaluation",
                 {"open_evaluated": len(open_trades), "holds": holds, "exits": outcomes,
                  "price_sources": {src: sum(1 for h in holds if h.get("price_source") == src)
                                    + sum(1 for o in outcomes if o.get("price_source") == src)
                                    for src in {h.get("price_source") for h in holds}
                                    | {o.get("price_source") for o in outcomes}}})
    return outcomes
