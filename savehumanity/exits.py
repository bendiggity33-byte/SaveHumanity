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

    Returns {action: 'EXIT'|'HOLD', rule, reason, price_change_usd, direction,
    adverse_usd, gain_usd, ev_now}.

    `price_change_usd` is the signed held-side move from entry (>0 favourable)
    and `direction` says so in words. The older `adverse_usd` / `gain_usd` pair
    is kept for stored rows, but only the signed move is printed: emitting
    "adverse=-$0.11" on a gain (as the old wording did) reads as a loss.
    """
    fee = cfg.fee_rate if fee_rate is None else fee_rate
    if entry_price is None or current_price is None or entry_price <= 0:
        return {"action": "HOLD", "rule": "NO_MARKET_PRICE",
                "reason": "no tradable current price; hold (cannot evaluate exit)",
                "price_change_usd": 0.0, "direction": "unknown",
                "adverse_usd": 0.0, "gain_usd": 0.0, "ev_now": None}
    move = round(current_price - entry_price, 4)      # >0 means the held side won
    direction = "favourable" if move > 0 else ("adverse" if move < 0 else "unchanged")
    # "$+0.11" reads strangely; write "+$0.11" / "-$0.30".
    move_txt = ("+" if move > 0 else "-" if move < 0 else "") + f"${abs(move):.2f}"
    adverse = round(entry_price - current_price, 4)   # >0 means losing (legacy field)
    gain = move                                       # >0 means winning (legacy field)
    ev_now = ev_per_contract(model_prob_now, current_price, fee) if model_prob_now is not None else None

    def exit_(rule, why):
        return {"action": "EXIT", "rule": rule,
                "reason": f"{rule}: {why} (entry=${entry_price:.2f} now=${current_price:.2f} "
                          f"move={move_txt} {direction} EV_now=" +
                          (f"${ev_now:.3f}" if ev_now is not None else "n/a") + ")",
                "price_change_usd": move, "direction": direction,
                "adverse_usd": adverse, "gain_usd": gain, "ev_now": ev_now}

    if current_price <= cfg.exit_hard_stop_fraction * entry_price:
        return exit_("HARD_STOP",
                     f"held-side price <= {cfg.exit_hard_stop_fraction:.0%} of entry")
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
                       f"move={move_txt} {direction} EV_now=" +
                       (f"${ev_now:.3f}" if ev_now is not None else "n/a") + ")"),
            "price_change_usd": move, "direction": direction,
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
    contracts = int(fresh["contracts"] or 0)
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
                yes_price_cents=max(1, min(99, round(yes_price * 100))),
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
    # Held-side convention: realized PnL = (exit - entry) * contracts either side.
    realized = round((current_held_price - entry) * contracts, 2)
    # The exit realizes PnL, so the row MUST carry its win/loss label: every
    # performance surface (PnL, ROI, win rate, rankings, correlations,
    # calibration) keys off resolved rows, not just expiry settlements.
    from .db import outcome_from_pnl
    outcome = outcome_from_pnl(realized)
    now = time.time()
    conn.execute("UPDATE trades SET status='closed', outcome=?, exit_reason=?, pnl_usd=?, "
                 "settled_at=? WHERE id=?",
                 (outcome, decision["reason"] + f" [exit_coid={exit_coid}]",
                  realized, now, fresh["id"]))
    conn.commit()
    append_entry(conn, "exit", {"trade_id": fresh["id"], "ticker": fresh["ticker"],
                                "rule": decision["rule"], "exit_price": round(current_held_price, 4),
                                "entry_price": entry, "contracts": contracts,
                                "realized_pnl_usd": realized, "outcome": outcome,
                                "client_order_id": exit_coid,
                                "kalshi_order_id": kalshi_oid}, ts=now)
    return {"trade_id": fresh["id"], "action": "EXIT", "rule": decision["rule"],
            "exit_price": round(current_held_price, 4), "realized_pnl_usd": realized,
            "outcome": outcome,
            "exit_client_order_id": exit_coid, "kalshi_order_id": kalshi_oid}


def evaluate_open_exits(conn, cfg: Config, *, client=None, mode: str = "seed") -> list[dict]:
    """Evaluate the exit rules for every open position. HOLDs are summarized
    (one ledger entry per cycle with counts + per-trade rules), EXITs are
    executed immediately. Returns only the trades that exited (or failed)."""
    from .db import OPEN_TRADE_STATUSES, open_status_sql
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
        mkt = conn.execute("SELECT yes_mid, last_price FROM markets WHERE ticker=?",
                           (t["ticker"],)).fetchone()
        yes_price = None
        if mkt:
            yes_price = mkt["yes_mid"] if mkt["yes_mid"] is not None else mkt["last_price"]
        if yes_price is None:
            tick = conn.execute(
                "SELECT yes_mid, last_price FROM price_ticks WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                (t["ticker"],)).fetchone()
            if tick:
                yes_price = tick["yes_mid"] if tick["yes_mid"] is not None else tick["last_price"]
        held = held_side_price(t["side"] or "yes", yes_price)
        decision = evaluate_exit(entry_price=float(t["price_usd"] or 0),
                                 current_price=held,
                                 model_prob_now=_latest_model_prob(conn, t), cfg=cfg)
        if decision["action"] == "EXIT" and held is not None:
            applied = apply_exit(conn, t, decision, current_held_price=held,
                                 client=client, mode=mode)
            if applied:
                outcomes.append(applied)
        else:
            holds.append({"trade_id": t["id"], "ticker": t["ticker"], "rule": decision["rule"]})
    append_entry(conn, "exit_evaluation",
                 {"open_evaluated": len(open_trades), "holds": holds, "exits": outcomes})
    return outcomes
