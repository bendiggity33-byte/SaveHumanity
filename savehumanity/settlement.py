"""Settlement ONLY from verified official finals. One row per game
(date, teams, final score, quarter scores). A game settles trades only
when status='final' AND verified=1; otherwise settlement waits — never
guesses from an unverified score feed."""
from __future__ import annotations

import time

from .ledger import append_entry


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


def _already_settled(conn, trade_id) -> bool:
    """True when a settlements row already exists (idempotency guard).

    The trades.status transition alone prevented double-settlement in
    the common path, but a status reset/replay could book the same
    trade twice. The settlements row is the financial record; never
    write a second one for the same trade (the v2 partial unique index
    enforces this at the schema layer where creatable).
    """
    try:
        return conn.execute(
            "SELECT 1 FROM settlements WHERE trade_id=? LIMIT 1", (trade_id,)).fetchone() is not None
    except Exception:
        return False


def settle_ready_trades(conn, *, now_ts: float | None = None) -> list[dict]:
    """Settle every open trade whose game has a verified final.

    Priority-1 fill rule (session arena/3cc2740c): only the exchange-
    confirmed FILLED quantity settles. An accepted/resting order with zero
    confirmed fills is NOT a position and books NO PnL — it stays open (or
    is cancelled by the exchange at expiry) and the block is audit-logged
    once. A partially filled order settles its filled portion only; the
    unfilled remainder is explicitly recorded as never settled. The claim
    is atomic (UPDATE ... WHERE status=<as-read>) so two concurrent
    writers cannot both insert a settlement row for the same trade.

    PnL stored on the trade and the settlements row is NET of the
    published Kalshi taker fee (2026-12-30 fix, arena/0b42067a): the
    pre-fix settler stored gross PnL while every ROI consumer treated
    ``pnl_usd`` as net, overstating realized demo ROI by the fee on every
    settlement. Gross and fee are stored alongside (v2 columns) so the
    decomposition stays auditable. Fill evidence at settlement time is
    recorded via trade_accounting.classify_trade — a resting order settled
    on its order id alone is labelled ``order_id_only``, never upgraded to
    a confirmed fill after the fact.
    """
    now_ts = time.time() if now_ts is None else now_ts
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    from .order_lifecycle import classify_order
    from .trade_accounting import classify_trade, settlement_economics
    open_trades = conn.execute(
        "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team, m.line AS market_line FROM trades t "
        "JOIN markets m ON m.ticker=t.ticker WHERE " + open_status_sql("t.status"),
        OPEN_TRADE_STATUSES).fetchall()
    # Filled portion of a cancelled/expired order is still a real position
    # that must settle (its unfilled remainder is dead). Legacy cancelled
    # rows have no recorded fills, so this only picks up explicitly-filled
    # partials — never inferred ones.
    try:
        _extra = conn.execute(
            "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team, m.line AS market_line FROM trades t "
            "JOIN markets m ON m.ticker=t.ticker WHERE t.status IN "
            "('canceled','cancelled','expired') AND COALESCE(t.filled_contracts,0) > 0",
        ).fetchall()
    except Exception:
        _extra = []
    _seen = {t["id"] for t in open_trades}
    open_trades = list(open_trades) + [t for t in _extra if t["id"] not in _seen]
    settled = []
    for t in open_trades:
        _cls = classify_order(t)
        if _cls["filled_contracts"] <= 0 and was_order_sent(t):
            # Never settle an unfilled order (Priority 1). Audit-log once
            # per trade (limitation + ledger), then leave the row open so
            # order-status refresh can still record a later fill/cancel.
            # (Unsent orders fall through to the #109 block below.)
            if True:
                from .db import log_limitation
                issue = (f"trade {t['id']} {t['ticker']}: settlement blocked — "
                         f"{_cls['lifecycle']} (status={_cls['status']}, "
                         f"0 confirmed fills of {_cls['ordered_contracts']:g} ordered)")
                already = conn.execute(
                    "SELECT 1 FROM limitations_log WHERE area='settlement' AND issue=? LIMIT 1",
                    (issue,)).fetchone()
                if not already:
                    log_limitation(conn, "settlement", issue,
                                   "unfilled order excluded from settlement/P&L; "
                                   "counterfactual signal PnL is reported separately",
                                   "refresh order status/fills from the exchange; "
                                   "only confirmed filled quantity may settle", status="open")
                    append_entry(conn, "settlement_blocked_unfilled",
                                 {"trade_id": t["id"], "ticker": t["ticker"],
                                  "status": _cls["status"], "lifecycle": _cls["lifecycle"],
                                  "ordered_contracts": _cls["ordered_contracts"],
                                  "fill_basis": _cls["fill_basis"]}, ts=now_ts)
            continue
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
        if _already_settled(conn, t["id"]):
            continue  # never book the same trade twice
        won = _side_won(t, g, conn=conn)
        if won is None:
            continue
        # Priority 1: settle ONLY the confirmed filled quantity. Legacy
        # executed/filled rows infer a full fill (basis recorded); resting/
        # accepted rows with an explicit partial fill settle that partial.
        filled_qty = _cls["filled_contracts"]
        price = float(t["price_usd"] or 0)
        # Economics on the CONFIRMED FILLED quantity, NET of the taker fee.
        econ = settlement_economics(price=price, contracts=filled_qty, won=won)
        pnl = round(econ["net_pnl_usd"], 2)
        outcome = "win" if won else "loss"
        _partial = filled_qty < _cls["ordered_contracts"]
        evidence = classify_trade(t)["fill_evidence"]
        _exit_reason = (f"settled from verified final {g['away_team']} {g['away_score']} @ "
                        f"{g['home_team']} {g['home_score']}; filled {filled_qty:g}/"
                        f"{_cls['ordered_contracts']:g} contracts ({_cls['fill_basis']}; "
                        f"fill_evidence={evidence})"
                        + ("; PARTIAL fill — unfilled remainder never settled" if _partial else ""))
        _tcols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
        # Atomic claim: only the writer that flips the status may insert the
        # settlement row (concurrent writers cannot double-settle).
        if {"gross_pnl_usd", "fees_usd", "fill_evidence"} <= _tcols:
            cur = conn.execute(
                "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                "exit_reason=?, gross_pnl_usd=?, fees_usd=?, fill_evidence=? "
                "WHERE id=? AND status=?",
                (now_ts, outcome, pnl, _exit_reason, econ["gross_pnl_usd"],
                 econ["fees_usd"], evidence, t["id"], t["status"]))
        else:  # pre-v2 DB opened without migration (defensive; connect() migrates)
            cur = conn.execute(
                "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                "exit_reason=? WHERE id=? AND status=?",
                (now_ts, outcome, pnl, _exit_reason, t["id"], t["status"]))
        if cur.rowcount != 1:
            continue  # another writer settled it first; never duplicate
        _scols = {r[1] for r in conn.execute("PRAGMA table_info(settlements)")}
        if {"gross_pnl_usd", "fees_usd"} <= _scols:
            conn.execute(
                "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,"
                "pnl_usd,gross_pnl_usd,fees_usd) VALUES(?,?,?,?,?,?,?,?)",
                (t["id"], game_id, now_ts, g["source"], outcome, pnl,
                 econ["gross_pnl_usd"], econ["fees_usd"]))
        else:
            conn.execute(
                "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
                "VALUES(?,?,?,?,?,?)",
                (t["id"], game_id, now_ts, g["source"], outcome, pnl))
        append_entry(conn, "settlement",
                     {"trade_id": t["id"], "ticker": t["ticker"], "game_id": game_id,
                      "outcome": outcome, "pnl_usd": pnl,
                      "gross_pnl_usd": econ["gross_pnl_usd"], "fees_usd": econ["fees_usd"],
                      "filled_contracts": filled_qty,
                      "ordered_contracts": _cls["ordered_contracts"],
                      "fill_basis": _cls["fill_basis"], "fill_evidence": evidence,
                      "partial_fill": _partial}, ts=now_ts)
        settled.append({"trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                        "pnl_usd": pnl, "gross_pnl_usd": econ["gross_pnl_usd"],
                        "fees_usd": econ["fees_usd"], "filled_contracts": filled_qty,
                        "ordered_contracts": _cls["ordered_contracts"]})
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
        # Counterfactuals are reported NET of the taker fee (same basis
        # as settled PnL since 2026-12-30); gross is kept alongside.
        from .trade_accounting import settlement_economics as _econ
        _e = _econ(price=price, contracts=contracts, won=won)
        cf_pnl = round(_e["net_pnl_usd"], 2)
        wx_eval = None
        is_wx = str(t["ticker"] or "").upper().startswith(("KXHIGH", "KXLOW", "KXRAIN"))
        if is_wx:
            wx_eval = evaluate_actual(conn, t["ticker"])
        # Priority 1: counterfactual (full ordered qty, hypothetical) and
        # settleable (confirmed filled qty only) are DIFFERENT numbers and
        # are now reported in separate fields — never conflated.
        from .order_lifecycle import classify_order as _classify
        _cls = _classify(t)
        # Settleable PnL is NET of the taker fee on the CONFIRMED FILLED
        # quantity (2026-12-30): gross is reported separately, never blended.
        from .trade_accounting import settlement_economics as _wecon
        _w = _wecon(price=price, contracts=_cls["filled_contracts"], won=won) \
            if _cls["filled_contracts"] > 0 else None
        _settle_pnl = round(_w["net_pnl_usd"], 2) if _w else None
        rec = {
            "trade_id": t["id"], "ticker": t["ticker"], "db_status": t["status"],
            "side": side, "contracts": contracts, "price_usd": price,
            "market_result": res, "would_win": won,
            "counterfactual_pnl_usd": cf_pnl, "db_pnl_usd": t["pnl_usd"],
            "filled_contracts": _cls["filled_contracts"],
            "fill_basis": _cls["fill_basis"], "lifecycle": _cls["lifecycle"],
            "settlement_pnl_usd": _settle_pnl,
            "settlement_gross_pnl_usd": _w["gross_pnl_usd"] if _w else None,
            "settlement_fees_usd": _w["fees_usd"] if _w else None,
            "counterfactual_gross_pnl_usd": _e["gross_pnl_usd"],
            "counterfactual_fees_usd": _e["fees_usd"],
            "settlement_pnl_basis": "net of taker fee on confirmed filled quantity",
            "weather_actual": wx_eval,
        }
        trade_audits.append(rec)

        if (settle_weather and is_wx and t["status"] in OPEN_TRADE_STATUSES
                and was_order_sent(t) and wx_eval is not None
                and _cls["filled_contracts"] > 0
                and not _already_settled(conn, t["id"])):
            wx_res = "yes" if wx_eval["outcome_yes"] else "no"
            if wx_res == res:
                outcome = "win" if won else "loss"
                _wtcols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
                _wexit = (f"settled from Kalshi resolution={res} + Tier-A weather actual="
                          f"{wx_eval['actual_value']} ({wx_eval['actual_source']}); "
                          f"filled {_cls['filled_contracts']:g}/{contracts:g} "
                          f"({_cls['fill_basis']})")
                if {"gross_pnl_usd", "fees_usd"} <= _wtcols:
                    cur = conn.execute(
                        "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                        "exit_reason=?, gross_pnl_usd=?, fees_usd=? WHERE id=? AND status=?",
                        (now_ts, outcome, _settle_pnl, _wexit, _w["gross_pnl_usd"],
                         _w["fees_usd"], t["id"], t["status"]))
                else:
                    cur = conn.execute(
                        "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                        "exit_reason=? WHERE id=? AND status=?",
                        (now_ts, outcome, _settle_pnl, _wexit, t["id"], t["status"]))
                if cur.rowcount != 1:
                    continue  # claimed by a concurrent writer; never duplicate
                _wscols = {r[1] for r in conn.execute("PRAGMA table_info(settlements)")}
                if {"gross_pnl_usd", "fees_usd"} <= _wscols:
                    conn.execute(
                        "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,"
                        "outcome,pnl_usd,gross_pnl_usd,fees_usd) VALUES(?,?,?,?,?,?,?,?)",
                        (t["id"], None, now_ts, f"kalshi+{wx_eval['actual_source']}", outcome,
                         _settle_pnl, _w["gross_pnl_usd"], _w["fees_usd"]))
                else:
                    conn.execute(
                        "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,"
                        "outcome,pnl_usd) VALUES(?,?,?,?,?,?)",
                        (t["id"], None, now_ts, f"kalshi+{wx_eval['actual_source']}", outcome,
                         _settle_pnl))
                append_entry(conn, "weather_settlement", {
                    "trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                    "pnl_usd": _settle_pnl, "gross_pnl_usd": _w["gross_pnl_usd"],
                    "fees_usd": _w["fees_usd"], "actual_value": wx_eval["actual_value"],
                    "filled_contracts": _cls["filled_contracts"],
                }, ts=now_ts)
                weather_settled.append({"trade_id": t["id"], "ticker": t["ticker"],
                                        "outcome": outcome, "pnl_usd": _settle_pnl,
                                        "gross_pnl_usd": _w["gross_pnl_usd"],
                                        "fees_usd": _w["fees_usd"],
                                        "filled_contracts": _cls["filled_contracts"]})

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
        # Probability bases (arena/0b42067a): legacy model_prob is the
        # market-anchored final for blended strategies; the independent
        # probability is reported under its own name and is the only one
        # that may be calibrated against the market. unit_pnl is net of
        # the per-contract taker fee, matching signal_roi.
        from .trade_accounting import taker_fee as _tf
        _unit_fee = _tf(price, 1) if 0.0 < price < 1.0 else 0.0
        _skeys = s.keys() if hasattr(s, "keys") else []
        signal_audits.append({
            "signal_id": s["id"], "ticker": s["ticker"], "strategy_id": s["strategy_id"],
            "decision": s["decision"], "side": side,
            "model_prob": float(mp) if mp is not None else None,
            "independent_model_prob": float(s["independent_model_prob"]) if "independent_model_prob" in _skeys and s["independent_model_prob"] is not None else None,
            "market_anchored_prob": float(s["market_anchored_prob"]) if "market_anchored_prob" in _skeys and s["market_anchored_prob"] is not None else None,
            "probability_basis": s["probability_basis"] if "probability_basis" in _skeys else None,
            "market_prob": float(kp) if kp is not None else None,
            "price_usd": price, "market_result": res, "y_yes": y_yes,
            "held_won": held_won,
            "unit_pnl_usd": round(((1.0 - price) if held_won else -price) - _unit_fee, 4),
            "unit_gross_pnl_usd": round((1.0 - price) if held_won else -price, 4),
            "unit_fee_usd": _unit_fee,
        })

    return {
        "n_resolutions": len(res_map),
        "trade_audits": trade_audits,
        "weather_settled": weather_settled,
        "signal_audits": signal_audits,
    }
