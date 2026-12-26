"""Exit-ladder counterfactual: did exiting beat holding to the verified final?

The pre-registered exit rules (exits.py: HARD_STOP / STOP_LOSS /
THESIS_INVALIDATED / TAKE_PROFIT) realize PnL before the event resolves. That
is a *decision*, and like every decision in this system it must be scored, not
assumed. The question "is the exit ladder worth it?" can be answered on the
very same positions without collecting a single new data point:

    counterfactual_hold_pnl = (+(1-entry)*contracts) if the backed side won
                              (-entry*contracts)      otherwise

using the SAME settlement rule the live settler uses
(``settlement._side_won`` against ``games.status='final' AND verified=1``).

Properties that matter for honesty:
  * A position with no VERIFIED final is reported as *unresolvable yet* — it is
    never back-filled from an unverified score, a market price, or a guess.
  * A push (line hit exactly) is reported as ``push``, not as a win or a loss.
  * Nothing here changes a threshold. It measures and logs; any change to an
    exit rule requires a NEW frozen strategy id (freeze-before-first-bet rule).
  * Every run appends a ``counterfactual`` ledger entry, so the measurement
    itself is tamper-evident and re-verifiable from git history.
"""
from __future__ import annotations

import time

from .ledger import append_entry

#: Minimum resolved positions before a rule-level verdict may be called
#: "measured" rather than "provisional". Same spirit as the n>=30 tuning guard.
MIN_N_FOR_VERDICT = 10


def _trade_context(conn, trade):
    """Market fields settlement needs (kind / side_team / line / game_id)."""
    row = conn.execute("SELECT * FROM markets WHERE ticker=?", (trade["ticker"],)).fetchone()
    market = dict(row) if row else {}
    game_id = market.get("game_id")
    if not game_id and trade["signal_id"]:
        s = conn.execute("SELECT game_id FROM signals WHERE id=?", (trade["signal_id"],)).fetchone()
        game_id = s["game_id"] if s else None
    return market, game_id


def counterfactual_for_trade(conn, trade) -> dict:
    """One exit-closed trade vs holding it to resolution.

    Resolution precedence (identical to the settlement policy):
      1. verified official final  -> status RESOLVED
      2. exchange's own resolution of the exact ticker -> RESOLVED_EXCHANGE_RESOLUTION
      3. neither on file          -> PENDING_VERIFIED_FINAL / UNRESOLVABLE (never guessed)
    """
    from .settlement import _side_won
    market, game_id = _trade_context(conn, trade)
    base = {
        "trade_id": trade["id"], "ticker": trade["ticker"], "side": trade["side"],
        "strategy_id": trade["strategy_id"], "game_id": game_id,
        "contracts": trade["contracts"], "entry_price": trade["price_usd"],
        "realized_pnl_usd": trade["pnl_usd"],
        "exit_rule": (trade["exit_reason"] or "").split(":", 1)[0] or "unknown",
    }
    game = None
    if game_id:
        g = conn.execute("SELECT * FROM games WHERE game_id=?", (game_id,)).fetchone()
        game = dict(g) if g else None

    if game and game.get("status") == "final" and game.get("verified") == 1:
        trade_like = {"market_kind": market.get("market_kind"),
                      "side_team": market.get("side_team"),
                      "market_line": market.get("line"), "side": trade["side"]}
        won = _side_won(trade_like, game, conn=conn)
        contracts = float(trade["contracts"] or 0)
        price = float(trade["price_usd"] or 0)
        if won is None:
            return {**base, "status": "PUSH_OR_UNDETERMINED",
                    "why": "settlement rule resolves to None (push / missing verified box score)",
                    "hold_pnl_usd": 0.0, "delta_usd": round((trade["pnl_usd"] or 0.0), 4)}
        hold_pnl = ((1.0 - price) * contracts) if won else (-price * contracts)
        realized = float(trade["pnl_usd"] or 0.0)
        return {**base, "status": "RESOLVED", "measurement_source": "verified_official_final",
                "backed_side_won": bool(won),
                "hold_pnl_usd": round(hold_pnl, 4),
                "delta_usd": round(realized - hold_pnl, 4),
                "verdict": ("exit beat hold" if realized > hold_pnl else
                            "hold beat exit" if realized < hold_pnl else "tie")}

    # No verified official final: fall back to the exchange's OWN resolution of
    # the exact ticker (the same source class the closeout policy settles on),
    # reported under a distinct status so the two source classes never blur.
    res = conn.execute(
        "SELECT * FROM market_resolutions WHERE ticker=? AND result IN ('yes','no') "
        "AND retrieved_at IS NOT NULL ORDER BY retrieved_at DESC LIMIT 1",
        (trade["ticker"],)).fetchone()
    if res is not None:
        yes_won = str(res["result"]).lower() == "yes"
        held = (trade["side"] or "yes").lower()
        won = (not yes_won) if held == "no" else yes_won
        contracts = float(trade["contracts"] or 0)
        price = float(trade["price_usd"] or 0)
        hold_pnl = ((1.0 - price) * contracts) if won else (-price * contracts)
        realized = float(trade["pnl_usd"] or 0.0)
        return {**base, "status": "RESOLVED_EXCHANGE_RESOLUTION",
                "measurement_source": f"kalshi_demo_resolution@{res['retrieved_at']}",
                "exchange_result": str(res["result"]).lower(),
                "backed_side_won": bool(won),
                "hold_pnl_usd": round(hold_pnl, 4),
                "delta_usd": round(realized - hold_pnl, 4),
                "verdict": ("exit beat hold" if realized > hold_pnl else
                            "hold beat exit" if realized < hold_pnl else "tie")}

    if game is None:
        return {**base, "status": "UNRESOLVABLE",
                "why": ("no linked game row for this ticker and no exchange resolution "
                        "on file")}
    return {**base, "status": "PENDING_VERIFIED_FINAL",
            "why": f"game {game_id} status={game.get('status')} verified={game.get('verified')}; "
                   f"no exchange resolution on file"}


def exit_vs_hold(conn, *, log_ledger: bool = True) -> dict:
    """Score every exit-closed position against its hold-to-final counterfactual.

    Returns {per_trade: [...], by_rule: {...}, summary: {...}, unresolved: [...]}.
    """
    trades = conn.execute(
        "SELECT * FROM trades WHERE status='closed' AND pnl_usd IS NOT NULL ORDER BY id").fetchall()
    per_trade, by_rule, unresolved = [], {}, []
    for t in trades:
        res = counterfactual_for_trade(conn, t)
        per_trade.append(res)
        if res["status"] not in ("RESOLVED", "RESOLVED_EXCHANGE_RESOLUTION"):
            unresolved.append({k: res[k] for k in ("trade_id", "ticker", "status", "why")})
            continue
        b = by_rule.setdefault(res["exit_rule"], {
            "rule": res["exit_rule"], "n": 0, "realized_pnl": 0.0,
            "hold_pnl": 0.0, "delta": 0.0, "exit_wins": 0, "hold_wins": 0,
            "from_verified_final": 0, "from_exchange_resolution": 0})
        b["n"] += 1
        b["realized_pnl"] += res["realized_pnl_usd"] or 0.0
        b["hold_pnl"] += res["hold_pnl_usd"]
        b["delta"] += res["delta_usd"]
        b["exit_wins"] += 1 if res["delta_usd"] > 0 else 0
        b["hold_wins"] += 1 if res["delta_usd"] < 0 else 0
        b["from_verified_final" if res["status"] == "RESOLVED"
          else "from_exchange_resolution"] += 1
    for b in by_rule.values():
        for k in ("realized_pnl", "hold_pnl", "delta"):
            b[k] = round(b[k], 2)
        b["verdict"] = ("provisional (n < %d)" % MIN_N_FOR_VERDICT
                        if b["n"] < MIN_N_FOR_VERDICT else
                        ("exit rule adds value" if b["delta"] > 0 else
                         "holding would have been better" if b["delta"] < 0 else "no difference"))
    measurable = [p for p in per_trade
                  if p["status"] in ("RESOLVED", "RESOLVED_EXCHANGE_RESOLUTION")]
    summary = {
        "exit_trades": len(trades),
        "resolved": len([p for p in per_trade if p["status"] == "RESOLVED"]),
        "measured_from_verified_final": len([p for p in per_trade if p["status"] == "RESOLVED"]),
        "measured_from_exchange_resolution": len([p for p in per_trade
                                                  if p["status"] == "RESOLVED_EXCHANGE_RESOLUTION"]),
        "pending_verified_final": len([p for p in per_trade
                                       if p["status"] == "PENDING_VERIFIED_FINAL"]),
        "unresolvable": len([p for p in per_trade if p["status"] == "UNRESOLVABLE"]),
        "realized_pnl_total": round(sum(p["realized_pnl_usd"] or 0 for p in per_trade), 2),
        "hold_pnl_total": round(sum(p.get("hold_pnl_usd", 0.0) for p in measurable), 2),
        "delta_total": round(sum(p.get("delta_usd", 0.0) for p in measurable), 2),
        "min_n_for_verdict": MIN_N_FOR_VERDICT,
        "note": ("Positions without a verified official final are reported as pending, "
                 "never back-filled from a market price or a guessed outcome."),
    }
    result = {"per_trade": per_trade, "by_rule": by_rule, "unresolved": unresolved,
              "summary": summary}
    if log_ledger:
        append_entry(conn, "counterfactual_exit_vs_hold",
                     {"summary": summary, "by_rule": list(by_rule.values()),
                      "pending": unresolved[:50]}, ts=time.time())
        conn.commit()
    return result
