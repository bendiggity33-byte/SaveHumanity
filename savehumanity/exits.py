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

from decimal import Decimal

from .config import Config
from .db import OPEN_TRADE_STATUSES, log_limitation
from .kalshi_fees__sh22b68fa5 import taker_fee_usd
from .ledger import append_entry
from .order_lifecycle import (EXIT_SUBMITTED, FILLED, classify_order,
                              confirmed_fill, parse_order)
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


def _exit_coid(fresh) -> str:
    """Deterministic exit client_order_id. The attempt counter makes a retry after a
    cancelled (unfilled) exit a NEW order id, so the exchange cannot hand back the
    old cancelled order for the same position."""
    attempt = int(fresh["exit_attempts"] or 0) + 1
    return client_order_id(fresh["strategy_id"] or "SH-EXIT",
                           f"EXIT|{fresh['ticker']}|trade{fresh['id']}|a{attempt}")


def _taker_fee(price: float, qty: int) -> float:
    return float(taker_fee_usd(Decimal(str(price)), Decimal(str(qty))))


def _realize_exit_pnl(fresh, *, exit_price: float, exit_qty: int,
                      exit_fee_usd: float | None) -> dict:
    """Net P&L of closing a held position at ``exit_price`` (held-side prices).

    Entry leg: exchange fill price/fee when reconciled, else the stored limit price and
    the published taker formula. Exit leg: exchange-reported fee when known, else the
    taker formula (conservative). Gross = (exit - entry) * qty. Pure."""
    fill = confirmed_fill(fresh)
    qty = int(exit_qty)
    entry = fill["price_usd"] if fill["price_usd"] is not None else float(fresh["price_usd"] or 0)
    entry_fee = (fill["entry_fee_usd"] if fill["entry_fee_usd"] is not None
                 else _taker_fee(entry, qty))
    exit_fee = exit_fee_usd if exit_fee_usd is not None else _taker_fee(exit_price, qty)
    gross = (exit_price - entry) * qty
    net = gross - entry_fee - exit_fee
    return {"entry_price_usd": round(entry, 4), "exit_price_usd": round(exit_price, 4),
            "qty": qty, "gross_pnl_usd": round(gross, 4), "entry_fee_usd": round(entry_fee, 4),
            "exit_fee_usd": round(exit_fee, 4), "pnl_usd": round(net, 4)}


def apply_exit(conn, trade, decision: dict, *, current_held_price: float,
               client=None, mode: str = "seed") -> dict | None:
    """Execute an EXIT decision for one open trade. Idempotent: a trade that
    is no longer open is a no-op (returns None). Returns the applied record.

    Accounting (session be3d297b): in LIVE mode a SELL is only SUBMITTED. The trade
    becomes ``exit_submitted`` (still held, still exposure) and realized P&L is booked
    later by ``refresh_open_order_statuses`` once the exit fill is confirmed. Paper
    (seed/mock) exits are realized immediately, labelled paper, with fees.
    """
    fresh = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    if fresh is None or fresh["status"] not in OPEN_TRADE_STATUSES:
        return None  # already closed/settled — never double-sell
    if fresh["status"] == EXIT_SUBMITTED:
        return None  # an exit is already in flight — never double-sell
    # v3 unfilled-order guard (session sh20e0bddf): a 'resting' order is
    # accepted-but-unfilled on Kalshi — there are no contracts to sell yet.
    # Blindly SELLing it produced HTTP 403s against the demo account (see
    # limitations_log, trade 2) and no position change. Defer instead: keep
    # the trade open, log the deferral, and let refresh_open_order_statuses()
    # (called each cycle) promote it once the exchange reports a fill.
    if (fresh["status"] or "") == "resting" and mode == "live" and client is not None:
        append_entry(conn, "exit_deferred_unfilled",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                      "reason": "order still resting/unfilled; no contracts held to sell"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                "rule": decision["rule"],
                "reason": "resting order unfilled; sell deferred until a fill is confirmed"}
    held = confirmed_fill(fresh)
    qty = int(held["qty"])
    if qty <= 0:
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                "rule": decision["rule"],
                "reason": "no confirmed executed quantity to sell"}
    exit_coid = _exit_coid(fresh)
    if mode == "live" and client is not None:
        try:
            # Kalshi quotes price in YES terms: a NO position held at $h has
            # yes_price = 1 - h. (Passing the held price for a NO side was a
            # bug: it would sell at the complement price.)
            held_side = (fresh["side"] or "yes").lower()
            yes_price = current_held_price if held_side == "yes" else 1.0 - current_held_price
            resp = client.place_order(
                ticker=fresh["ticker"], action="sell", side=held_side,
                count=qty,
                yes_price_dollars=yes_price,
                client_order_id=exit_coid)
            order = (resp or {}).get("order") or {}
            exit_oid = order.get("order_id")
            if not exit_oid:
                raise ValueError("exit order response did not include an order_id")
        except Exception as e:
            log_limitation(conn, "exits",
                           f"demo SELL failed for trade {fresh['id']} {fresh['ticker']}: {e}",
                           "position remains OPEN; exit will be retried next cycle",
                           "check demo balance/position; deterministic exit client_order_id prevents duplicates",
                           status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": f"sell failed: {e}; trade left open for retry"}
        now = time.time()
        state = classify_order(order)
        po = parse_order(order)
        if state == FILLED and po["fill_count"] and po["avg_fill_price"] is not None:
            # Filled at submission: realize from the exchange's own fill data.
            real = _realize_exit_pnl(fresh, exit_price=float(po["avg_fill_price"]),
                                     exit_qty=int(po["fill_count"]),
                                     exit_fee_usd=float(po["fees_usd"]) if po["fees_usd"] is not None else None)
            return _finalize_exit(conn, fresh, decision, real, exit_coid=exit_coid,
                                  exit_oid=exit_oid, basis="exchange_order_payload", now=now)
        conn.execute(
            "UPDATE trades SET status='exit_submitted', exit_order_id=?, exit_client_order_id=?, "
            "exit_status='submitted', exit_attempts=COALESCE(exit_attempts,0)+1, "
            "exit_reason=? WHERE id=?",
            (exit_oid, exit_coid, decision["reason"] + f" [exit_coid={exit_coid}; awaiting fill]",
             fresh["id"]))
        conn.commit()
        append_entry(conn, "exit_submitted", {
            "trade_id": fresh["id"], "ticker": fresh["ticker"], "rule": decision["rule"],
            "qty": qty, "limit_price_usd": round(current_held_price, 4),
            "client_order_id": exit_coid, "kalshi_order_id": exit_oid}, ts=now)
        return {"trade_id": fresh["id"], "action": "EXIT_SUBMITTED", "rule": decision["rule"],
                "exit_price": round(current_held_price, 4), "exit_client_order_id": exit_coid,
                "kalshi_order_id": exit_oid,
                "reason": "exit SELL submitted; P&L booked only after the exit fill is confirmed"}
    # Paper exit (seed/mock or no client): realized locally, labelled as paper, with fees.
    real = _realize_exit_pnl(fresh, exit_price=current_held_price, exit_qty=qty,
                             exit_fee_usd=None)
    return _finalize_exit(conn, fresh, decision, real, exit_coid=exit_coid,
                          exit_oid=None, basis="paper_no_exchange", now=time.time())


def _finalize_exit(conn, fresh, decision: dict, real: dict, *, exit_coid: str,
                   exit_oid, basis: str, now: float) -> dict:
    """Book a confirmed (or paper) exit: status closed, net realized P&L, ledger entry."""
    conn.execute(
        "UPDATE trades SET status='closed', exit_reason=?, pnl_usd=?, settled_at=?, "
        "exit_order_id=COALESCE(?, exit_order_id), exit_client_order_id=?, exit_status=?, "
        "exit_fill_price_usd=?, exit_fee_usd=?, exit_filled_contracts=?, lifecycle_state='exited' "
        "WHERE id=?",
        (decision["reason"] + f" [exit_coid={exit_coid}; basis={basis}]", real["pnl_usd"], now,
         exit_oid, exit_coid, "filled" if basis != "paper_no_exchange" else "paper",
         real["exit_price_usd"], real["exit_fee_usd"], real["qty"], fresh["id"]))
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": real["exit_price_usd"],
                                "entry_price": real["entry_price_usd"], "contracts": real["qty"],
                                "gross_pnl_usd": real["gross_pnl_usd"],
                                "fees_usd": round(real["entry_fee_usd"] + real["exit_fee_usd"], 4),
                                "realized_pnl_usd": real["pnl_usd"],
                                "client_order_id": exit_coid, "kalshi_order_id": exit_oid,
                                "basis": basis}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": real["exit_price_usd"], "realized_pnl_usd": real["pnl_usd"],
            "fees_usd": round(real["entry_fee_usd"] + real["exit_fee_usd"], 4),
            "basis": basis, "exit_client_order_id": exit_coid, "kalshi_order_id": exit_oid}


def refresh_open_order_statuses(conn, *, client=None, mode: str = "seed") -> list[dict]:
    """Synchronize DB 'resting' orders with the Kalshi DEMO exchange.

    Promotes resting orders reported as ``executed`` / ``filled`` to
    ``status='executed'``, and transitions resting orders reported as
    ``canceled`` / ``cancelled`` / ``expired`` to ``status='canceled'``
    with ``pnl_usd=0.0`` and ``outcome='unfilled_canceled'``.

    Explicitly inspects each returned order's ``status`` field so minimal test
    doubles that ignore the ``status=`` kwarg never misclassify executed
    orders as canceled. Failures leave DB state untouched and are logged once."""
    if client is None or mode != "live" or not hasattr(client, "get_orders"):
        return []
    changed: list[dict] = []
    exec_by_id: dict[str, dict] = {}
    canc_by_id: dict[str, dict] = {}
    try:
        payload = client.get_orders(status="executed") or {}
        for o in (payload.get("orders") if isinstance(payload, dict) else []) or []:
            if not isinstance(o, dict) or not o.get("order_id"):
                continue
            st = str(o.get("status") or "executed").strip().lower()
            if st in ("executed", "filled"):
                exec_by_id[o["order_id"]] = o
            elif st in ("canceled", "cancelled", "expired"):
                canc_by_id[o["order_id"]] = o
    except Exception as e:  # noqa: BLE001 - refresh must never break the cycle
        log_limitation(conn, "exits", f"order-status refresh failed: {e}",
                       "resting trades keep their DB status this cycle; sells stay deferred",
                       "check demo get_orders status names in Actions logs", status="open")
        return []

    try:
        cpayload = client.get_orders(status="canceled") or {}
        for o in (cpayload.get("orders") if isinstance(cpayload, dict) else []) or []:
            if not isinstance(o, dict) or not o.get("order_id"):
                continue
            st = str(o.get("status") or "").strip().lower()
            if st in ("canceled", "cancelled", "expired") and o["order_id"] not in exec_by_id:
                canc_by_id[o["order_id"]] = o
    except Exception:
        pass  # best-effort; executed-promotion above still stands

    if not exec_by_id and not canc_by_id:
        return []

    now = time.time()
    # Exit SELLs in flight (session be3d297b): book P&L only from a confirmed exit fill.
    for t in conn.execute("SELECT * FROM trades WHERE status=? AND exit_order_id IS NOT NULL",
                          (EXIT_SUBMITTED,)).fetchall():
        oid = t["exit_order_id"]
        if oid in exec_by_id:
            po = parse_order(exec_by_id[oid])
            if po["fill_count"] and po["avg_fill_price"] is not None:
                real = _realize_exit_pnl(
                    t, exit_price=float(po["avg_fill_price"]), exit_qty=int(po["fill_count"]),
                    exit_fee_usd=float(po["fees_usd"]) if po["fees_usd"] is not None else None)
                _finalize_exit(conn, t, {"rule": "EXIT_FILL_CONFIRMED", "reason": "exit fill confirmed by exchange"},
                               real, exit_coid=t["exit_client_order_id"], exit_oid=oid,
                               basis="exchange_order_payload", now=now)
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": EXIT_SUBMITTED, "to": "closed", "pnl_usd": real["pnl_usd"]})
            else:
                log_limitation(conn, "exits",
                               f"exit order {oid} for trade {t['id']} reported executed without a fill price",
                               "exit P&L not booked; position still marked exit_submitted",
                               "reconcile exit fills via /portfolio/fills", status="open")
        elif oid in canc_by_id:
            o = canc_by_id[oid]
            fill_n = parse_order(o)["fill_count"]
            if fill_n is None or fill_n <= 0:
                # Unfilled exit cancelled: the position is still held. Return it to 'executed'
                # so the next cycle can exit again under a NEW client order id.
                conn.execute("UPDATE trades SET status='executed', exit_status='cancelled_unfilled', "
                             "exit_order_id=NULL WHERE id=?", (t["id"],))
                append_entry(conn, "exit_cancelled_unfilled", {
                    "trade_id": t["id"], "ticker": t["ticker"], "kalshi_order_id": oid,
                    "note": "position still held; exit will be re-evaluated"}, ts=now)
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": EXIT_SUBMITTED, "to": "executed", "exchange_status": "canceled"})
            else:
                log_limitation(conn, "exits",
                               f"exit order {oid} for trade {t['id']} cancelled after partial fill {fill_n}",
                               "remaining position state unresolved; no P&L booked from this sell",
                               "manual review of /portfolio/fills and /portfolio/positions", status="open")
    for t in conn.execute("SELECT * FROM trades WHERE status='resting' AND kalshi_order_id IS NOT NULL").fetchall():
        oid = t["kalshi_order_id"]
        if oid in exec_by_id:
            conn.execute("UPDATE trades SET status='executed' WHERE id=?", (t["id"],))
            changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                            "from": "resting", "to": "executed"})
        elif oid in canc_by_id:
            ex_st = str(canc_by_id[oid].get("status") or "canceled").lower()
            conn.execute(
                "UPDATE trades SET status='canceled', outcome='unfilled_canceled', "
                "pnl_usd=0.0, settled_at=?, exit_reason=? WHERE id=?",
                (now, f"exchange reported {ex_st} while resting/unfilled", t["id"]))
            changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                            "from": "resting", "to": "canceled", "exchange_status": ex_st})
    if changed:
        conn.commit()
        append_entry(conn, "order_status_refresh", {
            "promoted": [c for c in changed if c["to"] == "executed"],
            "canceled": [c for c in changed if c["to"] == "canceled"],
        }, ts=now)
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
    except Exception:  # noqa: BLE001 - refresh is best-effort; evaluation continues
        pass
    open_trades = conn.execute(
        "SELECT * FROM trades WHERE " + open_status_sql(), OPEN_TRADE_STATUSES).fetchall()
    outcomes, holds = [], []
    for t in open_trades:
        if (t["status"] or "") == EXIT_SUBMITTED:
            holds.append({"trade_id": t["id"], "ticker": t["ticker"], "rule": "EXIT_SUBMITTED_PENDING"})
            continue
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
