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


def apply_exit(conn, trade, decision: dict, *, current_held_price: float,
               client=None, mode: str = "seed") -> dict | None:
    """Execute an EXIT decision for one open trade. Idempotent: a trade that
    is no longer open is a no-op (returns None). Returns the applied record.
    """
    fresh = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    if fresh is None or fresh["status"] not in OPEN_TRADE_STATUSES:
        return None  # already closed/settled — never double-sell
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
    from .order_lifecycle import (EXIT_PENDING, begin_exit, ensure_simulated_fill, entry_price,
                                  record_simulated_exit, settled_quantity)
    if (fresh["status"] or "") == EXIT_PENDING:
        # A sell is already working on the exchange: never send a second one.
        return {"trade_id": fresh["id"], "action": "EXIT_PENDING", "rule": decision["rule"],
                "reason": "exit order already working; awaiting confirmed sell fill"}
    # Session arena/d141beb3: sell only CONFIRMED held contracts (entry fills
    # minus confirmed exit fills), never the ordered count.
    qty, qty_basis = settled_quantity(conn, fresh)
    if qty <= 0 and mode == "live" and client is not None:
        append_entry(conn, "exit_deferred_unfilled",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                      "reason": "no confirmed fills; no contracts held to sell"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                "rule": decision["rule"],
                "reason": "no confirmed fills; sell deferred until a fill is confirmed"}
    if qty <= 0:
        # Offline/simulated run with no exchange fill record: the simulated
        # position is the ordered size, labelled as simulated.
        ensure_simulated_fill(conn, fresh)
        qty, qty_basis = settled_quantity(conn, fresh)
    contracts = qty
    entry = entry_price(conn, fresh)
    exit_coid = client_order_id(fresh["strategy_id"] or "SH-EXIT",
                                f"EXIT|{fresh['ticker']}|trade{fresh['id']}")
    kalshi_oid = None
    if mode == "live" and client is not None:
        try:
            # Kalshi quotes price in YES terms: a NO position held at $h has
            # yes_price = 1 - h. (Passing the held price for a NO side was a
            # bug: it would sell at the complement price.)
            held_side = (fresh["side"] or "yes").lower()
            yes_price = current_held_price if held_side == "yes" else 1.0 - current_held_price
            resp = client.place_order(
                ticker=fresh["ticker"], action="sell", side=held_side,
                count=contracts,
                yes_price_dollars=yes_price,
                client_order_id=exit_coid)
            sell_order = (resp or {}).get("order") or {}
            kalshi_oid = sell_order.get("order_id")
        except Exception as e:
            log_limitation(conn, "exits",
                           f"demo SELL failed for trade {fresh['id']} {fresh['ticker']}: {e}",
                           "position remains OPEN; exit will be retried next cycle",
                           "check demo balance/position; deterministic exit client_order_id prevents duplicates",
                           status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": f"sell failed: {e}; trade left open for retry"}
        if not kalshi_oid:
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": "sell response carried no order_id; trade left open for retry"}
        # The sell is NOT a realized exit until the exchange confirms fills.
        change = begin_exit(conn, fresh, requested=contracts, exit_order=sell_order,
                            client_order_id=exit_coid)
        closed = bool(change and change["to"] == "closed")
        return {"trade_id": fresh["id"], "action": "EXIT" if closed else "EXIT_SUBMITTED",
                "rule": decision["rule"],
                "exit_price": round(current_held_price, 4),
                "realized_pnl_usd": round(change["realized_pnl_usd"], 2) if change else 0.0,
                "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid,
                "exit_filled_contracts": change["exit_filled"] if change else 0,
                "reason": decision["reason"]}
    # Simulated (seed/mock/offline) exit: fills at the held price.
    change = record_simulated_exit(conn, fresh, qty=contracts, price=current_held_price)
    realized = round(change["realized_pnl_usd"], 2) if change else round(
        (current_held_price - entry) * contracts, 2)
    now = time.time()
    conn.execute("UPDATE trades SET exit_reason=? WHERE id=?",
                 (decision["reason"] + f" [exit_coid={exit_coid}] [basis={qty_basis}]", fresh["id"]))
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": round(current_held_price, 4),
                                "entry_price": entry, "contracts": contracts,
                                "realized_pnl_usd": realized, "client_order_id": exit_coid,
                                "kalshi_order_id": kalshi_oid, "fill_basis": qty_basis}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": round(current_held_price, 4), "realized_pnl_usd": realized,
            "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid}


def refresh_open_order_statuses(conn, *, client=None, mode: str = "seed") -> list[dict]:
    """Synchronize open trades with the Kalshi DEMO exchange (session
    arena/d141beb3): entry orders by CONFIRMED fill count (resting / partial /
    executed / cancelled-with-or-without-fills) and exit orders by confirmed
    sell fills. Delegates to ``order_lifecycle``; live mode only. Failures
    leave DB state untouched and are logged once."""
    from .order_lifecycle import (fetch_order_index, sync_exchange_orders, sync_exit_orders)
    if client is None or mode != "live" or not hasattr(client, "get_orders"):
        return []
    try:
        index, _complete = fetch_order_index(client)
    except Exception as e:  # noqa: BLE001 - refresh must never break the cycle
        log_limitation(conn, "exits", f"order-status refresh failed: {e}",
                       "open trades keep their DB status this cycle; sells stay deferred",
                       "check demo get_orders status names in Actions logs", status="open")
        return []
    changed = sync_exchange_orders(conn, client, mode=mode)
    changed += sync_exit_orders(conn, client, mode=mode, index=index)
    if changed:
        append_entry(conn, "order_status_refresh", {
            "changes": [{k: c.get(k) for k in ("trade_id", "ticker", "from", "to",
                                               "filled_contracts", "exit_filled")} for c in changed]})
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
