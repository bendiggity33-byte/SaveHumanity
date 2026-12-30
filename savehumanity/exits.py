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


def _order_snapshot(client, oid: str) -> dict | None:
    """Fetch one exchange order (read-only). None when unavailable."""
    if client is None or not oid or not hasattr(client, "get_order"):
        return None
    resp = client.get_order(oid) or {}
    o = resp.get("order") if isinstance(resp, dict) else None
    return o if isinstance(o, dict) else None


def _book_exit_fill(conn, trade_id: int, parsed: dict, *, source: str) -> dict | None:
    """Book a CONFIRMED exit-sell result against an ``exit_pending`` trade.

    Only a terminal sell order (filled / cancelled / expired) is booked, and
    only its confirmed fill quantity and reported fill price. A sell whose
    fill price is unavailable stays pending: no P&L is computed from a guessed
    price. A cancelled sell with zero fill returns the position to ``executed``
    (still held). A partial sell books the filled part and keeps the remainder.
    """
    from .order_lifecycle import (CANCELLED, EXPIRED, FILLED, log_event)
    t = conn.execute("SELECT * FROM trades WHERE id=?", (trade_id,)).fetchone()
    if t is None or str(t["status"] or "") != "exit_pending":
        return None
    state = parsed["state"]
    if state not in (FILLED, CANCELLED, EXPIRED):
        return None  # still working on the book (accepted / partially filled)
    sold = float(parsed.get("fill_count") or 0.0)
    now = time.time()
    if sold <= 0:
        conn.execute("UPDATE trades SET status='executed', exit_kalshi_order_id=NULL, "
                     "exit_reason=?, last_synced_at=? WHERE id=?",
                     (f"exit sell {parsed.get('status')} with zero fills; position still held",
                      now, trade_id))
        log_event(conn, trade_id, "exit_pending", "exit_unfilled", fill_count=0.0, source=source,
                  detail="exit sell terminal with zero fills", kalshi_order_id=t["exit_kalshi_order_id"], ts=now)
        append_entry(conn, "exit_unfilled", {"trade_id": trade_id, "ticker": t["ticker"],
                                             "exit_kalshi_order_id": t["exit_kalshi_order_id"],
                                             "exchange_status": parsed.get("status")}, ts=now)
        return {"trade_id": trade_id, "action": "EXIT_UNFILLED", "ticker": t["ticker"]}
    price = parsed.get("avg_fill_price_usd")
    if price is None:
        log_limitation(conn, "exits", f"exit sell for trade {trade_id} filled {sold} but fill price is unreported",
                       "position stays exit_pending; no realized P&L booked", "check order fill cost fields", status="open")
        return None
    entry = float(t["price_usd"] or 0)
    fee = float(parsed.get("fees_usd") or 0.0)
    realized_now = round((float(price) - entry) * sold - fee, 2)
    prior = float(t["realized_partial_usd"] or 0.0)
    held = float(t["filled_contracts"]) if t["filled_contracts"] is not None else float(t["contracts"] or 0)
    remaining = round(held - sold, 6)
    if remaining > 1e-9:
        conn.execute("UPDATE trades SET status='executed', filled_contracts=?, remaining_contracts=?, "
                     "realized_partial_usd=?, exit_kalshi_order_id=NULL, exit_reason=?, last_synced_at=? WHERE id=?",
                     (remaining, remaining, round(prior + realized_now, 2),
                      f"partial exit sold {sold} @ {price}; {remaining} still held", now, trade_id))
        to_state = "exit_partial"
        pnl_closed = None
    else:
        total = round(prior + realized_now, 2)
        conn.execute("UPDATE trades SET status='closed', filled_contracts=0, remaining_contracts=0, "
                     "realized_partial_usd=?, pnl_usd=?, settled_at=?, last_synced_at=?, "
                     "exit_reason=COALESCE(exit_reason,'')||? WHERE id=?",
                     (round(prior + realized_now, 2), total, now, now,
                      f" [exit confirmed filled {sold} @ {price}, fee {fee}]", trade_id))
        to_state = "exit_filled"
        pnl_closed = total
    log_event(conn, trade_id, "exit_pending", to_state, fill_count=sold, source=source,
              detail=f"exit fill {sold} @ {price} fee {fee} realized_now {realized_now}",
              kalshi_order_id=t["exit_kalshi_order_id"], ts=now)
    rec = {"trade_id": trade_id, "ticker": t["ticker"], "exit_fill": sold, "exit_price": float(price),
           "entry_price": entry, "fee_usd": fee, "realized_now_usd": realized_now,
           "pnl_closed_usd": pnl_closed, "remaining_contracts": remaining,
           "exit_kalshi_order_id": t["exit_kalshi_order_id"], "fill_basis": "exchange_fill"}
    append_entry(conn, "exit_fill", rec, ts=now)
    return {"trade_id": trade_id, "action": "EXIT_FILLED" if pnl_closed is not None else "EXIT_PARTIAL",
            "ticker": t["ticker"], "realized_pnl_usd": pnl_closed, "realized_now_usd": realized_now}


def confirm_exit_fills(conn, *, client=None, mode: str = "seed") -> list[dict]:
    """Poll each ``exit_pending`` sell and book only what the exchange confirms."""
    if mode != "live" or client is None:
        return []
    out = []
    for t in conn.execute("SELECT * FROM trades WHERE status='exit_pending'").fetchall():
        try:
            o = _order_snapshot(client, t["exit_kalshi_order_id"])
        except Exception as e:  # noqa: BLE001 - one failed read must not stop the cycle
            log_limitation(conn, "exits", f"exit order read failed for trade {t['id']}: {e}",
                           "position stays exit_pending; retried next cycle", "check demo API", status="open")
            continue
        if o is None:
            continue
        from .order_lifecycle import parse_order
        res = _book_exit_fill(conn, t["id"], parse_order(o), source="exit_poll")
        if res:
            out.append(res)
    conn.commit()
    return out


def _next_exit_coid(conn, trade) -> str:
    """Deterministic exit client_order_id; a retry gets a new suffix so a
    cancelled exit id is never reused (Kalshi rejects duplicate ids)."""
    n = conn.execute("SELECT COUNT(*) FROM order_events WHERE trade_id=? AND to_state='exit_unfilled'",
                     (trade["id"],)).fetchone()[0]
    key = f"EXIT|{trade['ticker']}|trade{trade['id']}" + (f"|retry{n}" if n else "")
    return client_order_id(trade["strategy_id"] or "SH-EXIT", key)


def apply_exit(conn, trade, decision: dict, *, current_held_price: float,
               client=None, mode: str = "seed") -> dict | None:
    """Execute an EXIT decision for one open trade. Idempotent.

    Session 454d39a0 (fill-confirmed accounting):
    * only CONFIRMED filled contracts are sold (``confirmed_fill``); a resting
      or unfilled order has nothing to sell and is deferred;
    * in live mode the SELL is only SUBMITTED here (status ``exit_pending``).
      Realized P&L is booked by :func:`confirm_exit_fills` after the exchange
      confirms a fill and its price. A submitted sell never closes a position;
    * non-live (offline) mode has no exchange; the exit is a labelled local
      simulation and is booked on the simulated quantity (``fill_basis``
      stays ``synthetic_mock_full_fill`` for mock-source rows).
    """
    from .order_lifecycle import (EXPIRED, CANCELLED, FILLED, confirmed_fill, fill_basis, log_event, parse_order)
    fresh = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    if fresh is None or fresh["status"] not in OPEN_TRADE_STATUSES:
        return None  # already closed/settled — never double-sell
    if fresh["status"] == "exit_pending":
        return None  # a sell is already working; confirm_exit_fills owns it
    held = confirmed_fill(fresh)
    if held <= 0:
        append_entry(conn, "exit_deferred_unfilled",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                      "reason": "no confirmed fill; no contracts held to sell"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                "rule": decision["rule"],
                "reason": "no confirmed fill; sell deferred until a fill is confirmed"}
    contracts = int(round(held))
    entry = float(fresh["price_usd"] or 0)
    held_side = (fresh["side"] or "yes").lower()
    if mode == "live":
        if client is None:
            return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                    "rule": decision["rule"], "reason": "live mode without an exchange client"}
        exit_coid = _next_exit_coid(conn, fresh)
        try:
            # Kalshi quotes price in YES terms: a NO position held at $h has
            # yes_price = 1 - h.
            yes_price = current_held_price if held_side == "yes" else 1.0 - current_held_price
            resp = client.place_order(ticker=fresh["ticker"], action="sell", side=held_side,
                                      count=contracts, yes_price_dollars=yes_price,
                                      client_order_id=exit_coid)
        except Exception as e:  # noqa: BLE001
            log_limitation(conn, "exits",
                           f"demo SELL failed for trade {fresh['id']} {fresh['ticker']}: {e}",
                           "position remains OPEN; exit will be retried next cycle",
                           "check demo balance/position; deterministic exit client_order_id prevents duplicates",
                           status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": f"sell failed: {e}; trade left open for retry"}
        now = time.time()
        sell = parse_order((resp or {}).get("order") or {})
        if not sell["order_id"]:
            log_limitation(conn, "exits", f"sell for trade {fresh['id']} returned no order id",
                           "position remains OPEN; no exit recorded", "inspect demo order response", status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": "sell response carried no order id"}
        conn.execute(
            "UPDATE trades SET status='exit_pending', exit_kalshi_order_id=?, exit_client_order_id=?, "
            "exit_contracts=?, exit_limit_price_usd=?, exit_reason=?, last_synced_at=? WHERE id=?",
            (sell["order_id"], exit_coid, float(contracts), round(current_held_price, 4),
             decision["reason"] + f" [exit_coid={exit_coid}]", now, fresh["id"]))
        log_event(conn, fresh["id"], "executed", "exit_submitted", fill_count=0.0, source="exit_submit",
                  detail=f"sell {contracts} {held_side} limit {round(current_held_price, 4)}",
                  kalshi_order_id=sell["order_id"], ts=now)
        append_entry(conn, "exit_submitted", {
            "trade_id": fresh["id"], "ticker": fresh["ticker"], "rule": decision["rule"],
            "limit_price": round(current_held_price, 4), "contracts": contracts,
            "client_order_id": exit_coid, "kalshi_order_id": sell["order_id"]}, ts=now)
        conn.commit()
        result = {"trade_id": fresh["id"], "action": "EXIT_SUBMITTED", "rule": decision["rule"],
                  "exit_limit_price": round(current_held_price, 4),
                  "exit_client_order_id": exit_coid, "kalshi_order_id": sell["order_id"]}
        if sell["state"] in (FILLED, CANCELLED, EXPIRED):
            booked = _book_exit_fill(conn, fresh["id"], sell, source="exit_submit")
            conn.commit()
            if booked:
                result.update(booked)
        return result
    # Offline / non-live: no exchange exists. Labelled local simulation.
    realized = round((current_held_price - entry) * held, 2)
    now = time.time()
    exit_coid = client_order_id(fresh["strategy_id"] or "SH-EXIT",
                                f"EXIT|{fresh['ticker']}|trade{fresh['id']}")
    conn.execute("UPDATE trades SET status='closed', exit_reason=?, pnl_usd=?, settled_at=?, "
                 "realized_partial_usd=COALESCE(realized_partial_usd,0), last_synced_at=? WHERE id=?",
                 (decision["reason"] + f" [local simulated exit, no exchange order; exit_coid={exit_coid}]",
                  realized, now, now, fresh["id"]))
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": round(current_held_price, 4),
                                "entry_price": entry, "contracts": held,
                                "realized_pnl_usd": realized, "client_order_id": exit_coid,
                                "kalshi_order_id": None, "fill_basis": fill_basis(fresh),
                                "simulated": True}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": round(current_held_price, 4), "realized_pnl_usd": realized,
            "exit_client_order_id": exit_coid, "kalshi_order_id": None, "simulated": True}


def refresh_open_order_statuses(conn, *, client=None, mode: str = "seed") -> list[dict]:
    """Synchronize open trade orders with the Kalshi DEMO exchange.

    Session 454d39a0: every snapshot is applied through
    ``order_lifecycle.apply_snapshot`` so the stored fill quantity, normalized
    state and audit event come from the exchange's fill fields. An order
    promotes to ``executed`` only when its confirmed fill is > 0. A
    zero-fill cancel or expiry is recorded as ``unfilled_*`` with no P&L.
    Orders the exchange does not report are left unchanged (unknown, not
    cancelled). Read-only with respect to the exchange."""
    from .order_lifecycle import apply_snapshot, parse_order
    if client is None or mode != "live":
        return []
    # Working orders are re-read every cycle. A legacy 'executed' row is read
    # once (to take its fill fields); after that its fill is stored and final.
    rows = conn.execute(
        "SELECT * FROM trades WHERE kalshi_order_id IS NOT NULL AND ("
        "status IN ('resting','pending','accepted','open','placed','matched') OR "
        "(status='executed' AND order_state IS NULL))").fetchall()
    if not rows:
        return []
    index = None
    if not hasattr(client, "get_order"):
        # List-only clients: one read per status, then match by order id.
        index = {}
        try:
            for st in ("executed", "canceled", "resting"):
                payload = client.get_orders(status=st) or {}
                for o in (payload.get("orders") if isinstance(payload, dict) else []) or []:
                    if isinstance(o, dict) and o.get("order_id"):
                        index.setdefault(o["order_id"], o)
        except Exception as e:  # noqa: BLE001 - refresh must never break the cycle
            log_limitation(conn, "exits", f"order-status refresh failed: {e}",
                           "trades keep their stored state this cycle", "check demo get_orders", status="open")
            return []
    changed: list[dict] = []
    for t in rows:
        try:
            o = index.get(t["kalshi_order_id"]) if index is not None else _order_snapshot(client, t["kalshi_order_id"])
        except Exception as e:  # noqa: BLE001 - refresh must never break the cycle
            log_limitation(conn, "exits", f"order read failed for trade {t['id']}: {e}",
                           "trade keeps its stored state this cycle", "check demo API", status="open")
            continue
        if o is None:
            continue
        rec = apply_snapshot(conn, t, parse_order(o), source="order_refresh")
        if rec:
            changed.append(rec)
    if changed:
        conn.commit()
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
    try:
        # Book exit sells the exchange has confirmed (session 454d39a0).
        confirm_exit_fills(conn, client=client, mode=mode)
    except Exception as e:  # noqa: BLE001 - a poll failure must not stop the cycle
        log_limitation(conn, "exits", f"exit fill confirmation failed: {e}",
                       "pending sells keep their state this cycle", "check demo API", status="open")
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
