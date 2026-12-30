"""Settlement ONLY from verified official finals. One row per game
(date, teams, final score, quarter scores). A game settles trades only
when status='final' AND verified=1; otherwise settlement waits — never
guesses from an unverified score feed."""
from __future__ import annotations

import time

from .ledger import append_entry
from .order_lifecycle import fill_evidence_for_trade


def _log_once(conn, area: str, issue: str, impact: str, workaround: str) -> None:
    """Log a limitations_log row once per distinct issue (no per-cycle spam)."""
    from .db import log_limitation
    already = conn.execute(
        "SELECT 1 FROM limitations_log WHERE area=? AND issue=? LIMIT 1",
        (area, issue)).fetchone()
    if not already:
        log_limitation(conn, area, issue, impact, workaround, status="open")


def _confirmed_fill_or_block(conn, t, *, context: str):
    """(FillEvidence, blocked_reason|None). Fail closed (Priority 2/3):
    database errors reading fill evidence block settlement instead of
    falling back to the ordered quantity."""
    try:
        ev = fill_evidence_for_trade(conn, t)
    except Exception as exc:  # noqa: BLE001 - fail closed, never guess a fill
        _log_once(conn, "settlement",
                  f"{context}: trade {t['id']} {t['ticker']}: fill-evidence read failed ({exc.__class__.__name__}) — settlement blocked",
                  "trade excluded from settlement/P&L until fill evidence is readable",
                  "check DB integrity/permissions; see order_lifecycle.fill_evidence_for_trade")
        return None, "fill_evidence_unreadable"
    if ev.quantity <= 0:
        _log_once(conn, "settlement",
                  f"{context}: trade {t['id']} {t['ticker']}: no confirmed fill (basis={ev.basis}) — settlement skipped",
                  "unfilled/resting order excluded from settlement/P&L (never treated as filled)",
                  "reconcile against exchange fills; only confirmed filled quantity may settle",
                  )
        return ev, "unfilled"
    return ev, None


def was_order_sent(trade) -> bool:
    """Settle-only-if-sent (#109, defense in depth).

    The canonical pipeline inserts a live trade row only AFTER the demo
    exchange returns an order_id, so a ``source='kalshi_demo'`` row that
    still has a purely-local status (``placed_local``/``placed``) and no
    ``kalshi_order_id`` never reached the exchange — settling it would
    book fictitious P&L exactly as in the legacy 3,000-contract defect.
    Mock/offline rows (``source='mock_kalshi_demo'``) are exempt: the mock
    transport IS their exchange. Rows with an exchange status
    (resting/accepted/filled/...) and no stored id are treated as sent —
    their status could only have been written from an exchange answer.
    The blocked signature is therefore precise: live source + local-only
    status + no order id + ``placed_at IS NULL`` (the pipeline always
    stamps placed_at before attempting an order, so such a row could
    only come from a hand/legacy insert that bypassed order placement).
    """
    if str(trade["source"] or "") != "kalshi_demo":
        return True
    if trade["kalshi_order_id"]:
        return True
    if str(trade["status"] or "") not in ("placed_local", "placed", ""):
        return True
    return trade["placed_at"] is not None


def settle_ready_trades(conn, *, now_ts: float | None = None) -> list[dict]:
    """Settle every open trade whose game has a verified final."""
    now_ts = time.time() if now_ts is None else now_ts
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    open_trades = conn.execute(
        "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team, m.line AS market_line FROM trades t "
        "JOIN markets m ON m.ticker=t.ticker WHERE " + open_status_sql("t.status"),
        OPEN_TRADE_STATUSES).fetchall()
    # trades without a linked market row (props) settle via signals.game_id
    settled = []
    for t in open_trades:
        if not was_order_sent(t):
            # Never settle an order that was never sent (#109). Log once
            # per ticker so repeated cycles don't spam the limitations log.
            from .db import log_limitation
            issue = f"trade {t['id']} {t['ticker']}: kalshi_demo row settled-blocked — order never sent (no kalshi_order_id, local status)"
            already = conn.execute(
                "SELECT 1 FROM limitations_log WHERE area='settlement' AND issue=? LIMIT 1",
                (issue,)).fetchone()
            if not already:
                log_limitation(conn, "settlement", issue,
                               "trade excluded from settlement/P&L until a sent order exists",
                               "investigate pipeline insert path; live rows must carry kalshi_order_id", status="open")
            continue
        game_id = t["m_game_id"]
        if not game_id and t["signal_id"]:
            s = conn.execute("SELECT game_id FROM signals WHERE id=?", (t["signal_id"],)).fetchone()
            game_id = s["game_id"] if s else None
        if not game_id:
            continue
        g = conn.execute(
            "SELECT * FROM games WHERE game_id=? AND status='final' AND verified=1",
            (game_id,)).fetchone()
        if not g:
            continue
        won = _side_won(t, g, conn=conn)
        if won is None:
            continue
        # Fill-confirmed accounting (Priority 2): only the CONFIRMED filled
        # quantity may settle. Resting/accepted/pending/placed orders with
        # no fill evidence are skipped (audit-logged once), partial fills
        # settle partially, and DB errors fail closed.
        ev, blocked = _confirmed_fill_or_block(conn, t, context="settle_ready_trades")
        if blocked:
            continue
        contracts = float(t["contracts"] or 0)
        filled_qty = min(float(ev.quantity), contracts)
        price = float(ev.avg_price_usd) if ev.avg_price_usd is not None else float(t["price_usd"] or 0)
        # payout: $1/contract if won; cost basis = price*filled_qty only.
        pnl = ((1.0 - price) * filled_qty) if won else (-price * filled_qty)
        if ev.fee_usd:
            pnl -= float(ev.fee_usd)
        outcome = "win" if won else "loss"
        partial_note = (f" [partial fill: settled {filled_qty:g} of {contracts:g} confirmed contracts]"
                        if filled_qty < contracts - 1e-9 else "")
        exit_reason = (f"settled from verified final {g['away_team']} {g['away_score']} @ "
                       f"{g['home_team']} {g['home_score']} (fill_basis={ev.basis}{partial_note})")
        # Atomic claim: only the writer that flips the trade out of an open
        # status may book the settlement (concurrent settlers lose cleanly,
        # and idx_settlements_trade_id_unique backstops it structurally).
        cur = conn.execute(
            "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
            "exit_reason=? WHERE id=? AND " + open_status_sql("status"),
            (now_ts, outcome, round(pnl, 2), exit_reason, t["id"], *OPEN_TRADE_STATUSES))
        if cur.rowcount != 1:
            conn.rollback()
            continue  # another writer settled it first — never duplicate
        try:
            conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
                         "VALUES(?,?,?,?,?,?)",
                         (t["id"], game_id, now_ts, g["source"], outcome, round(pnl, 2)))
        except Exception:
            conn.rollback()  # duplicate settlement row: claim + insert are one unit
            continue
        append_entry(conn, "settlement",
                     {"trade_id": t["id"], "ticker": t["ticker"], "game_id": game_id,
                      "outcome": outcome, "pnl_usd": round(pnl, 2),
                      "filled_contracts": filled_qty, "fill_basis": ev.basis}, ts=now_ts)
        settled.append({"trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                        "pnl_usd": round(pnl, 2), "filled_contracts": filled_qty})
    conn.commit()
    return settled


def verify_final_consistency(game) -> bool:
    """True only when all four quarter scores are present for both teams
    AND sum exactly to the reported finals. Used at ingest time to decide
    verified=1; settlement additionally requires status='final'."""
    def q(prefix):
        return [game[f"q{i}_{prefix}"] for i in range(1, 5)]
    try:
        qh, qa = q("home"), q("away")
    except (KeyError, IndexError, TypeError):
        return False
    if any(v is None for v in qh + qa):
        return False
    if game["home_score"] is None or game["away_score"] is None:
        return False
    return sum(qh) == game["home_score"] and sum(qa) == game["away_score"]


def _side_won(trade, game, conn=None) -> bool | None:
    """Map (market_kind, side_team, trade side) to a verified outcome.
    Returns None when the outcome cannot be determined from VERIFIED data
    (push on .5-free lines, missing prop box score, unknown kind) — the
    trade then stays open rather than settling on a guess.

    Conventions (seed + live linkage):
      moneyline: side_team = backed team, or None meaning YES == home win.
      total:     side_team = 'over'|'under'; line from markets.line;
                 total == line (push) -> None.
      player_prop: side_team = player_id; points from verified
                 player_game_stats rows only; == line -> None.
    Trade side 'no' flips the YES outcome for every kind.
    """
    kind = (trade["market_kind"] or "").lower()
    side_team = trade["side_team"]
    t_side = (trade["side"] or "").lower()  # 'yes'/'no' on Kalshi; team name also tolerated
    if kind == "player_prop":
        if conn is None or not side_team:
            return None
        row = conn.execute(
            "SELECT points FROM player_game_stats WHERE game_id=? AND player_id=? AND verified=1",
            (game["game_id"], side_team)).fetchone()
        line = trade["market_line"] if "market_line" in trade.keys() else None
        if row is None or row["points"] is None or line is None:
            return None  # no verified box score yet: wait, never guess
        pts = float(row["points"])
        if pts == float(line):
            return None
        yes_won = pts > float(line)  # prop YES == over by convention
        return (not yes_won) if t_side == "no" else yes_won
    if game["home_score"] is None or game["away_score"] is None:
        return None
    if kind == "total":
        line = trade["market_line"] if "market_line" in trade.keys() else None
        if line is None or side_team not in ("over", "under"):
            return None
        total = game["home_score"] + game["away_score"]
        if total == float(line):
            return None  # push: no settlement
        yes_won = (total > float(line)) if side_team == "over" else (total < float(line))
        return (not yes_won) if t_side == "no" else yes_won
    if kind in ("moneyline", "game", ""):
        home_won = game["home_score"] > game["away_score"]
        if side_team:
            backed_home = side_team == game["home_team"]
        else:
            backed_home = True  # yes == home win by seed/pipeline convention
        yes_won = (backed_home and home_won) or ((not backed_home) and (not home_won))
    else:
        return None
    if t_side in ("no",):
        return not yes_won
    return yes_won


def reconcile_resolved_markets(conn, *, settle_weather: bool = False,
                               now_ts: float | None = None) -> dict:
    """Reconcile trades and signals against ``market_resolutions`` + Tier-A
    ``weather_actuals`` without loosening sports ``verified=1`` settlement.

    - Reads all rows from ``market_resolutions`` (``result in ('yes','no')``).
    - Computes exact resolution counterfactuals for open/resting/closed ``trades``
      AND resolved calibration/PnL for ``signals`` (``BET`` vs ``REJECT``).
    - Optionally (when ``settle_weather=True``) settles open weather trades ONLY
      when ``market_resolutions.result`` and Tier-A ``weather.evaluate_actual``
      both exist and agree on ``yes``/``no``."""
    from .db import OPEN_TRADE_STATUSES
    from .weather import evaluate_actual

    now_ts = time.time() if now_ts is None else now_ts
    res_map = {
        r["ticker"]: dict(r)
        for r in conn.execute("SELECT * FROM market_resolutions WHERE result IN ('yes','no')").fetchall()
    }
    trade_audits: list[dict] = []
    weather_settled: list[dict] = []

    for t in conn.execute("SELECT * FROM trades ORDER BY id").fetchall():
        mr = res_map.get(t["ticker"])
        if not mr:
            continue
        side = str(t["side"] or "yes").lower()
        res = str(mr["result"]).lower()
        won = (side == res)
        contracts = int(t["contracts"] or 0)
        price = float(t["price_usd"] or 0.0)
        cf_pnl = round(((1.0 - price) * contracts) if won else (-price * contracts), 2)
        wx_eval = None
        is_wx = str(t["ticker"] or "").upper().startswith(("KXHIGH", "KXLOW", "KXRAIN"))
        if is_wx:
            wx_eval = evaluate_actual(conn, t["ticker"])
        rec = {
            "trade_id": t["id"], "ticker": t["ticker"], "db_status": t["status"],
            "side": side, "contracts": contracts, "price_usd": price,
            "market_result": res, "would_win": won,
            "counterfactual_pnl_usd": cf_pnl, "db_pnl_usd": t["pnl_usd"],
            "weather_actual": wx_eval,
        }
        trade_audits.append(rec)

        if (settle_weather and is_wx and t["status"] in OPEN_TRADE_STATUSES
                and was_order_sent(t) and wx_eval is not None):
            wx_res = "yes" if wx_eval["outcome_yes"] else "no"
            if wx_res == res:
                # Same fill-confirmed rule as sports settlement: the audit
                # record above stays a full-quantity COUNTERFACTUAL; actual
                # settlement books only the confirmed filled quantity.
                ev, blocked = _confirmed_fill_or_block(conn, t, context="weather_settlement")
                if blocked:
                    continue
                from .db import open_status_sql as _oss
                filled_qty = min(float(ev.quantity), float(contracts))
                fill_price = float(ev.avg_price_usd) if ev.avg_price_usd is not None else price
                _gross = ((1.0 - fill_price) * filled_qty) if won else (-fill_price * filled_qty)
                settled_pnl = round(_gross - float(ev.fee_usd or 0.0), 2)
                outcome = "win" if won else "loss"
                cur = conn.execute(
                    "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, exit_reason=? "
                    "WHERE id=? AND " + _oss("status"),
                    (now_ts, outcome, settled_pnl,
                     f"settled from Kalshi resolution={res} + Tier-A weather actual={wx_eval['actual_value']} ({wx_eval['actual_source']})"
                     f" (fill_basis={ev.basis}, filled={filled_qty:g})",
                     t["id"], *OPEN_TRADE_STATUSES))
                if cur.rowcount != 1:
                    conn.rollback()
                    continue
                try:
                    conn.execute(
                        "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) VALUES(?,?,?,?,?,?)",
                        (t["id"], None, now_ts, f"kalshi+{wx_eval['actual_source']}", outcome, settled_pnl))
                except Exception:
                    conn.rollback()
                    continue
                append_entry(conn, "weather_settlement", {
                    "trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                    "pnl_usd": settled_pnl, "actual_value": wx_eval["actual_value"],
                    "filled_contracts": filled_qty, "fill_basis": ev.basis,
                }, ts=now_ts)
                weather_settled.append({"trade_id": t["id"], "ticker": t["ticker"],
                                        "outcome": outcome, "pnl_usd": settled_pnl,
                                        "filled_contracts": filled_qty})

    if weather_settled:
        conn.commit()

    signal_audits: list[dict] = []
    for s in conn.execute("SELECT * FROM signals ORDER BY id").fetchall():
        mr = res_map.get(s["ticker"])
        if not mr:
            continue
        res = str(mr["result"]).lower()
        y_yes = 1 if res == "yes" else 0
        side = str(s["side"] or "yes").lower()
        held_won = (side == res)
        mp = s["model_prob"]
        kp = s["market_prob"]
        price = float(s["price_usd"] or (kp if kp is not None else 0.5))
        signal_audits.append({
            "signal_id": s["id"], "ticker": s["ticker"], "strategy_id": s["strategy_id"],
            "decision": s["decision"], "side": side,
            "model_prob": float(mp) if mp is not None else None,
            "market_prob": float(kp) if kp is not None else None,
            "price_usd": price, "market_result": res, "y_yes": y_yes,
            "held_won": held_won,
            "unit_pnl_usd": round((1.0 - price) if held_won else -price, 4),
        })

    return {
        "n_resolutions": len(res_map),
        "trade_audits": trade_audits,
        "weather_settled": weather_settled,
        "signal_audits": signal_audits,
    }
