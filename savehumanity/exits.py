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

    Priority-1 fill rules (session arena/3cc2740c):
      * Entry position must be CONFIRMED FILLED (order_lifecycle) in every
        mode — an accepted/resting order has nothing to sell (the v3 guard
        previously applied only to live mode, so seed/mock cycles could
        "exit" unfilled demo orders and book fictitious PnL).
      * A live SELL only closes the trade when the exchange confirms the
        sell filled (executed/filled status or fill_count >= position).
        A resting/partially-filled sell leaves the trade OPEN with an
        ``exit_submitted_unfilled`` ledger record — realized PnL is never
        booked from an unexecuted sell, at the snapshot price or any price.
      * Non-live modes may only locally close MOCK-source trades
        (labelled simulated). A kalshi_demo trade in seed/mock/collect
        mode has no exchange sell behind it, so the exit DEFERS instead
        of realizing PnL from a market snapshot (the trade-2 defect:
        +$0.66 booked with kalshi_order_id NULL on the exit).
    """
    from .order_lifecycle import (classify_order, order_fill_contracts,
                                  normalize_status)
    fresh = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    if fresh is None or fresh["status"] not in OPEN_TRADE_STATUSES:
        return None  # already closed/settled — never double-sell
    _cls = classify_order(fresh)
    if _cls["filled_contracts"] <= 0:
        append_entry(conn, "exit_deferred_unfilled",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "kalshi_order_id": fresh["kalshi_order_id"],
                      "status": _cls["status"], "lifecycle": _cls["lifecycle"],
                      "fill_basis": _cls["fill_basis"],
                      "reason": "no confirmed entry fill; no contracts held to sell"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_UNFILLED",
                "rule": decision["rule"],
                "reason": "entry order unfilled; sell deferred until a fill is confirmed"}
    # Sell the CONFIRMED FILLED quantity (partial fills exit partially-sized;
    # the unfilled remainder was never a position).
    contracts = int(round(_cls["filled_contracts"]))
    entry = float(fresh["price_usd"] or 0)
    exit_coid = client_order_id(fresh["strategy_id"] or "SH-EXIT",
                                f"EXIT|{fresh['ticker']}|trade{fresh['id']}")
    kalshi_oid = None
    simulated = False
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
        # Confirm the sell actually filled before realizing anything.
        _sell_fill = order_fill_contracts(resp)
        _sell_order = resp.get("order") if isinstance(resp, dict) else None
        _sell_status = normalize_status((_sell_order or {}).get("status"))
        _sell_filled = (_sell_fill is not None and _sell_fill >= contracts) or \
            (_sell_status in ("executed", "filled") and _sell_fill is None)
        if not _sell_filled:
            append_entry(conn, "exit_submitted_unfilled",
                         {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                          "rule": decision["rule"], "client_order_id": exit_coid,
                          "kalshi_order_id": kalshi_oid, "sell_status": _sell_status or None,
                          "sell_fill_count": _sell_fill,
                          "contracts_to_sell": contracts,
                          "reason": "SELL submitted but not confirmed filled; "
                                    "position remains open, no PnL realized"})
            return {"trade_id": fresh["id"], "action": "EXIT_SUBMITTED_UNFILLED",
                    "rule": decision["rule"], "kalshi_order_id": kalshi_oid,
                    "sell_status": _sell_status or None, "sell_fill_count": _sell_fill,
                    "reason": "sell submitted but unfilled; trade left open (no PnL booked)"}
    elif str(fresh["source"] or "") == "kalshi_demo":
        # No exchange sell in this mode: realizing PnL from a price snapshot
        # here is exactly how fictitious exits entered realized ROI.
        append_entry(conn, "exit_deferred_no_client",
                     {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                      "rule": decision["rule"], "mode": mode,
                      "reason": "kalshi_demo position; no live client sell in "
                                f"mode={mode!r}; exit deferred, no PnL realized"})
        return {"trade_id": fresh["id"], "action": "EXIT_DEFERRED_NO_CLIENT",
                "rule": decision["rule"],
                "reason": f"kalshi_demo trade cannot exit locally in mode={mode!r}; deferred"}
    else:
        simulated = True  # mock-source local close: the mock IS the exchange
    # Held-side convention: realized PnL = (exit - entry) * contracts either
    # side, NET of entry+exit taker fees (canonical fee-net accounting,
    # arena/0b42067a; gross + fees are stored alongside in gross_pnl_usd /
    # fees_usd so the gross is never lost, and legacy gross rows are
    # restated at read time by trade_accounting.realized_row_economics).
    # The fill-confirmation gates above (arena/3cc2740c) are orthogonal and
    # retained: no PnL is booked from an unconfirmed fill in any mode.
    from .trade_accounting import exit_economics, taker_fee
    _econ = exit_economics(entry_price=entry, exit_price=float(current_held_price),
                           contracts=contracts)
    realized = round(_econ["net_pnl_usd"], 2)
    _entry_fee = round(taker_fee(entry, contracts), 4)
    _exit_fee = round(taker_fee(float(current_held_price), contracts), 4)
    now = time.time()
    _sim_tag = " [SIMULATED mock exit — no exchange sell]" if simulated else ""
    _tcols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    if "fees_usd" in _tcols:
        conn.execute("UPDATE trades SET status='closed', exit_reason=?, pnl_usd=?, settled_at=?, "
                     "gross_pnl_usd=?, fees_usd=? WHERE id=?",
                     (decision["reason"] + f" [exit_coid={exit_coid}]{_sim_tag}", realized, now,
                      _econ["gross_pnl_usd"], _econ["fees_usd"], fresh["id"]))
    else:
        conn.execute("UPDATE trades SET status='closed', exit_reason=?, pnl_usd=?, settled_at=? WHERE id=?",
                     (decision["reason"] + f" [exit_coid={exit_coid}]{_sim_tag}", realized, now, fresh["id"]))
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": round(current_held_price, 4),
                                "entry_price": entry, "contracts": contracts,
                                "ordered_contracts": _cls["ordered_contracts"],
                                "fill_basis": _cls["fill_basis"],
                                "realized_pnl_usd": realized,
                                "gross_pnl_usd": _econ["gross_pnl_usd"],
                                "fees_usd": _econ["fees_usd"],
                                "entry_fee_est_usd": _entry_fee, "exit_fee_est_usd": _exit_fee,
                                "net_pnl_est_usd": realized,
                                "simulated": simulated,
                                "client_order_id": exit_coid,
                                "kalshi_order_id": kalshi_oid}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": round(current_held_price, 4), "realized_pnl_usd": realized,
            "entry_fee_est_usd": _entry_fee, "exit_fee_est_usd": _exit_fee,
            "simulated": simulated,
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

    from .db import OPEN_TRADE_STATUSES as _OPEN, open_status_sql as _osql
    from .order_lifecycle import order_fill_contracts as _ofc
    now = time.time()
    # Priority 1: refresh EVERY open order status (the old query only saw
    # 'resting' rows, so accepted/pending/matched orders never recorded
    # their fills), and record the exchange-confirmed fill quantity.
    for t in conn.execute(
            "SELECT * FROM trades WHERE " + _osql() + " AND kalshi_order_id IS NOT NULL",
            _OPEN).fetchall():
        oid = t["kalshi_order_id"]
        _ordered = float(t["contracts"] or 0)
        if oid in exec_by_id:
            _fill = _ofc(exec_by_id[oid])
            if _fill is None:
                _fill = _ordered  # Kalshi 'executed' with no counters = full fill
            _fill = min(max(0.0, _fill), _ordered)
            _to = "executed" if _fill >= _ordered else t["status"]
            conn.execute(
                "UPDATE trades SET status=?, filled_contracts=? WHERE id=?",
                (_to, _fill, t["id"]))
            changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                            "from": t["status"], "to": _to,
                            "filled_contracts": _fill, "ordered_contracts": _ordered})
        elif oid in canc_by_id:
            ex_st = str(canc_by_id[oid].get("status") or "canceled").lower()
            _fill = _ofc(canc_by_id[oid])
            if _fill is not None and _fill > 0:
                # Partially filled then cancelled: the filled portion is a
                # real OPEN position (settles at expiry); only the unfilled
                # remainder is dead. Never write it off as unfilled_canceled.
                _fill = min(_fill, _ordered)
                conn.execute(
                    "UPDATE trades SET status='canceled', filled_contracts=?, "
                    "outcome=NULL, pnl_usd=NULL, exit_reason=? WHERE id=?",
                    (_fill, f"exchange reported {ex_st} with {_fill:g}/{_ordered:g} "
                            "filled; filled portion remains a settleable position", t["id"]))
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": t["status"], "to": "canceled",
                                "exchange_status": ex_st, "filled_contracts": _fill,
                                "partially_filled": True})
            else:
                conn.execute(
                    "UPDATE trades SET status='canceled', outcome='unfilled_canceled', "
                    "pnl_usd=0.0, settled_at=?, exit_reason=? WHERE id=?",
                    (now, f"exchange reported {ex_st} while resting/unfilled", t["id"]))
                changed.append({"trade_id": t["id"], "ticker": t["ticker"],
                                "from": t["status"], "to": "canceled", "exchange_status": ex_st})
    # Record fill quantities from the exchange payloads (arena/0b42067a):
    # an executed order's filled_contracts is evidence a position exists;
    # fill fields on a still-resting order record partial fills honestly.
    _tcols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    if "filled_contracts" in _tcols:
        from .trade_accounting import fill_contracts_from_order
        for oid, o in list(exec_by_id.items()) + list(canc_by_id.items()):
            fc = fill_contracts_from_order(o)
            if fc is None and oid in exec_by_id:
                fc = None  # full-fill implied by executed status; contracts column is the quantity
            if fc is not None:
                conn.execute("UPDATE trades SET filled_contracts=?, fill_evidence='recorded_fill' "
                             "WHERE kalshi_order_id=? AND status='resting'", (fc, oid))
        conn.execute("UPDATE trades SET fill_evidence='exchange_filled_status' "
                     "WHERE status='executed' AND fill_evidence IS NULL")
    if changed:
        conn.commit()
        append_entry(conn, "order_status_refresh", {
            "promoted": [c for c in changed if c["to"] == "executed"],
            "canceled": [c for c in changed if c["to"] == "canceled"],
            "fill_updates": [c for c in changed if c.get("filled_contracts") is not None],
            "changes": changed,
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

    from .order_lifecycle import classify_order as _classify, order_fill_contracts as _ofc
    for t in db_trades:
        _cls = _classify(t)
        if t.get("status") in OPEN_TRADE_STATUSES:
            out["db_open_trades"].append({
                "id": t["id"], "ticker": t["ticker"], "status": t["status"],
                "side": t["side"], "contracts": t["contracts"],
                "price_usd": t["price_usd"], "kalshi_order_id": t.get("kalshi_order_id"),
                "lifecycle": _cls["lifecycle"],
                "filled_contracts": _cls["filled_contracts"],
                "fill_basis": _cls["fill_basis"],
            })
        oid = t.get("kalshi_order_id")
        if oid and oid in exchange_by_oid:
            ex_st = str(exchange_by_oid[oid].get("status") or "").lower()
            # Priority 1: a status mismatch on ANY open order (not only
            # resting) is reported — accepted/pending rows that the
            # exchange now shows executed must not stay invisible.
            if ex_st and ex_st != str(t.get("status") or "").lower() \
                    and t.get("status") in OPEN_TRADE_STATUSES:
                out["db_status_mismatches"].append({
                    "trade_id": t["id"], "ticker": t["ticker"],
                    "db_status": t["status"], "exchange_status": ex_st,
                    "kalshi_order_id": oid,
                    "db_filled_contracts": _cls["filled_contracts"],
                    "exchange_fill_count": _ofc(exchange_by_oid[oid]),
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
