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
from .order_lifecycle import (
    effective_fill,
    fills_map,
    order_fill_snapshot,
    record_fill_snapshot,
)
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
    # Confirmed-fill accounting (Priority 1; generalizes the v3 resting
    # guard): a SELL can only dispose of contracts the exchange has
    # actually filled. In LIVE mode an order with zero confirmed fills
    # (resting/accepted/pending/matched/placed_local, no fill records)
    # has nothing to sell — defer, never book a fictitious exit. Live
    # mode with NO client likewise cannot book a realized exit locally:
    # the old fall-through closed the row and realized P&L for a sell
    # that never reached the exchange. Partial fills sell their filled
    # quantity only. Offline seed/mock modes keep the historical local
    # simulation behaviour (confirmed qty when records exist, else the
    # ordered qty), clearly a simulation — reports exclude mock/seed
    # rows from realized performance.
    _eff = effective_fill(dict(fresh), fills_map(conn, [fresh["id"]]).get(fresh["id"]))
    if mode == "live":
        if _eff["filled_contracts"] <= 0:
            append_entry(conn, "exit_deferred_unfilled",
                         {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                          "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                          "db_status": fresh["status"], "fill_basis": _eff["fill_basis"],
                          "reason": "no confirmed fills; no contracts held to sell"})
            return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                    "rule": decision["rule"],
                    "reason": "order unfilled; sell deferred until a fill is confirmed"}
        if client is None:
            append_entry(conn, "exit_deferred_no_client",
                         {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                          "rule": decision["rule"], "db_status": fresh["status"],
                          "filled_contracts": _eff["filled_contracts"],
                          "reason": "live exit requires an exchange client; refusing to book a local-only realized exit"})
            return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_NO_CLIENT",
                    "rule": decision["rule"],
                    "reason": "live mode without client; exit deferred, no P&L booked"}
    contracts = int(_eff["filled_contracts"]) if _eff["filled_contracts"] > 0 else int(fresh["contracts"] or 0)
    entry = float(fresh["price_usd"] or 0)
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
            kalshi_oid = (resp.get("order") or {}).get("order_id")
        except Exception as e:
            log_limitation(conn, "exits",
                           f"demo SELL failed for trade {fresh['id']} {fresh['ticker']}: {e}",
                           "position remains OPEN; exit will be retried next cycle",
                           "check demo balance/position; deterministic exit client_order_id prevents duplicates",
                           status="open")
            return {"trade_id": fresh["id"], "action": "EXIT_FAILED", "rule": decision["rule"],
                    "reason": f"sell failed: {e}; trade left open for retry"}
    # Record the exit order's own fill snapshot when the exchange
    # reported one (audit trail; the exit fill is not a new position row).
    _exit_snap = order_fill_snapshot((resp or {}).get("order")) if mode == "live" and client is not None else None
    if _exit_snap is not None and kalshi_oid:
        try:
            append_entry(conn, "exit_order_fill_snapshot",
                         {"trade_id": fresh["id"], "kalshi_order_id": kalshi_oid,
                          "filled_contracts": _exit_snap["filled_contracts"],
                          "fee_usd": _exit_snap["fee_usd"], "status": _exit_snap["status"]})
        except Exception:
            pass
    # Held-side convention on CONFIRMED FILLED quantity only. Entry fees
    # are deducted only when exchange-reported in fill records; an exit
    # order snapshot fee, when present, is likewise deducted. Unknown
    # fees are never invented (fee_basis says so in the ledger entry).
    gross = (current_held_price - entry) * contracts
    fees_known = float(_eff["fees_known_usd"] or 0.0)
    if _exit_snap is not None and _exit_snap.get("fee_usd") is not None:
        fees_known += float(_exit_snap["fee_usd"])
    realized = round(gross - fees_known, 2)
    now = time.time()
    cur = conn.execute("UPDATE trades SET status='closed', exit_reason=?, pnl_usd=?, settled_at=? "
                       "WHERE id=? AND status IN ('pending','accepted','open','resting','matched','executed','filled','placed','placed_local')",
                       (decision["reason"] + f" [exit_coid={exit_coid}; filled={contracts}]", realized, now, fresh["id"]))
    if cur.rowcount != 1:
        return None  # raced with another closer — never double-book
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": round(current_held_price, 4),
                                "entry_price": entry, "contracts": contracts,
                                "ordered_contracts": fresh["contracts"],
                                "filled_contracts": contracts, "fill_basis": _eff["fill_basis"],
                                "gross_pnl_usd": round(gross, 4), "fees_usd_known": round(fees_known, 4),
                                "fee_basis": _eff["fee_basis"],
                                "realized_pnl_usd": realized, "client_order_id": exit_coid,
                                "kalshi_order_id": kalshi_oid}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": round(current_held_price, 4), "realized_pnl_usd": realized,
            "gross_pnl_usd": round(gross, 4), "fees_usd_known": round(fees_known, 4),
            "filled_contracts": contracts, "ordered_contracts": fresh["contracts"],
            "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid}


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
    # Record cumulative fill snapshots for EVERY reported order (executed
    # or cancelled alike): a cancelled order may still carry partial
    # fills, and an executed order's fill_count is the authority on how
    # many contracts actually filled (Priority 1).
    for oid, o in {**exec_by_id, **canc_by_id}.items():
        snap = order_fill_snapshot(o)
        if snap is None:
            continue
        trow = conn.execute(
            "SELECT id FROM trades WHERE kalshi_order_id=?", (oid,)).fetchone()
        if trow:
            record_fill_snapshot(conn, trow[0], filled_contracts=snap["filled_contracts"],
                                 price_usd=snap["price_usd"], fee_usd=snap["fee_usd"],
                                 kalshi_order_id=oid, ts=now)
    for t in conn.execute("SELECT * FROM trades WHERE status='resting' AND kalshi_order_id IS NOT NULL").fetchall():
        oid = t["kalshi_order_id"]
        if oid in exec_by_id:
            conn.execute("UPDATE trades SET status='executed' WHERE id=?", (t["id"],))
            snap = order_fill_snapshot(exec_by_id[oid])
            changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                            "from": "resting", "to": "executed",
                            "filled_contracts": (snap["filled_contracts"] if snap else None)})
        elif oid in canc_by_id:
            ex_st = str(canc_by_id[oid].get("status") or "canceled").lower()
            snap = order_fill_snapshot(canc_by_id[oid])
            filled_n = snap["filled_contracts"] if snap else 0.0
            if filled_n > 0:
                # Partially filled then cancelled: the filled part is a
                # real position — keep it OPEN (settle/exit path), do not
                # zero it as unfilled_canceled.
                conn.execute(
                    "UPDATE trades SET exit_reason=? WHERE id=?",
                    (f"exchange reported {ex_st} with {filled_n:g} confirmed filled contracts; "
                     f"filled portion remains a live position", t["id"]))
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": "resting", "to": "partially_filled",
                                "filled_contracts": filled_n, "exchange_status": ex_st})
            else:
                conn.execute(
                    "UPDATE trades SET status='canceled', outcome='unfilled_canceled', "
                    "pnl_usd=0.0, settled_at=?, exit_reason=? WHERE id=? AND status='resting'",
                    (now, f"exchange reported {ex_st} while resting/unfilled", t["id"]))
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": "resting", "to": "canceled", "exchange_status": ex_st})
    if changed:
        conn.commit()
        append_entry(conn, "order_status_refresh", {
            "promoted": [c for c in changed if c["to"] == "executed"],
            "partially_filled": [c for c in changed if c["to"] == "partially_filled"],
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
        "db_unfilled_open_trades": [],
        "db_partially_filled_open_trades": [],
        "exchange_fills_by_order": {},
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

    # Exchange fills grouped by order — the authority on filled qty/fees.
    fills_by_oid: dict[str, list[dict]] = {}
    for f in out["fills"] if isinstance(out["fills"], list) else []:
        if isinstance(f, dict) and f.get("order_id"):
            fills_by_oid.setdefault(str(f["order_id"]), []).append(f)
    out["exchange_fills_by_order"] = {
        oid: {"fills": len(fs),
              "contracts": sum(float(x.get("count_fp") or x.get("count") or 0) for x in fs),
              "fee_cost_usd": str(sum(float(x.get("fee_cost") or 0) for x in fs))}
        for oid, fs in fills_by_oid.items()}

    _fmap = fills_map(conn, [t["id"] for t in db_trades])
    for t in db_trades:
        if t.get("status") in OPEN_TRADE_STATUSES:
            eff = effective_fill(t, _fmap.get(t["id"]))
            # Exchange fill evidence overrides stale DB status for the
            # reconciliation view (a resting DB row with exchange fills
            # is partially/fully filled in reality).
            ex_fill_qty = None
            if t.get("kalshi_order_id") and str(t["kalshi_order_id"]) in fills_by_oid:
                ex_fill_qty = out["exchange_fills_by_order"][str(t["kalshi_order_id"])]["contracts"]
            entry = {
                "id": t["id"], "ticker": t["ticker"], "status": t["status"],
                "side": t["side"], "contracts": t["contracts"],
                "filled_contracts_db": eff["filled_contracts"],
                "fill_basis_db": eff["fill_basis"],
                "exchange_fill_contracts": ex_fill_qty,
                "price_usd": t["price_usd"], "kalshi_order_id": t.get("kalshi_order_id"),
            }
            out["db_open_trades"].append(entry)
            qty = ex_fill_qty if ex_fill_qty is not None else eff["filled_contracts"]
            if qty <= 0:
                out["db_unfilled_open_trades"].append(entry)
            elif t.get("contracts") and qty < float(t["contracts"]):
                out["db_partially_filled_open_trades"].append(entry)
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
