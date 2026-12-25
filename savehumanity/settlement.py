"""Settlement ONLY from verified official finals. One row per game
(date, teams, final score, quarter scores). A game settles trades only
when status='final' AND verified=1; otherwise settlement waits — never
guesses from an unverified score feed."""
from __future__ import annotations

import time

from .ledger import append_entry


def settle_ready_trades(conn, *, now_ts: float | None = None) -> list[dict]:
    """Settle every open trade whose game has a verified final."""
    now_ts = time.time() if now_ts is None else now_ts
    open_trades = conn.execute(
        "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team FROM trades t "
        "JOIN markets m ON m.ticker=t.ticker WHERE t.status IN ('open','resting','filled')").fetchall()
    # trades without a linked market row (props) settle via signals.game_id
    settled = []
    for t in open_trades:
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
        won = _side_won(t, g)
        if won is None:
            continue
        contracts = int(t["contracts"] or 0)
        price = float(t["price_usd"] or 0)
        # payout: $1/contract if won; cost basis = price*contracts
        pnl = ((1.0 - price) * contracts) if won else (-price * contracts)
        outcome = "win" if won else "loss"
        conn.execute("UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
                     "exit_reason=? WHERE id=?",
                     (now_ts, outcome, round(pnl, 2),
                      f"settled from verified final {g['away_team']} {g['away_score']} @ {g['home_team']} {g['home_score']}",
                      t["id"]))
        conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
                     "VALUES(?,?,?,?,?,?)",
                     (t["id"], game_id, now_ts, g["source"], outcome, round(pnl, 2)))
        append_entry(conn, "settlement",
                     {"trade_id": t["id"], "ticker": t["ticker"], "game_id": game_id,
                      "outcome": outcome, "pnl_usd": round(pnl, 2)}, ts=now_ts)
        settled.append({"trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                        "pnl_usd": round(pnl, 2)})
    conn.commit()
    return settled


def _side_won(trade, game) -> bool | None:
    """Map (market_kind, side_team, trade side) to a verified outcome."""
    kind = (trade["market_kind"] or "").lower()
    side_team = trade["side_team"]
    t_side = (trade["side"] or "").lower()  # 'yes'/'no' on Kalshi; team name also tolerated
    if game["home_score"] is None or game["away_score"] is None:
        return None
    home_won = game["home_score"] > game["away_score"]
    if kind in ("moneyline", "game", "") :
        if side_team:
            backed_home = side_team == game["home_team"]
        else:
            backed_home = True  # yes == home win by seed/pipeline convention
        yes_won = backed_home == home_won or (backed_home and home_won) or (not backed_home and not home_won)
        yes_won = (backed_home and home_won) or ((not backed_home) and (not home_won))
    elif kind in ("total",):
        return None  # totals need a line; handled by caller mapping when available
    else:
        return None
    if t_side in ("no",):
        return not yes_won
    return yes_won
