"""Trades↔positions correlation guard (session b682dfa8, claim #377).

Complements #376 (coverage expansion, arena/688f5eaf) — this module owns only
the correlation/dedup lane for the *existing* order paths. It never places,
cancels, or hedges an order; every function here is a read (SELECT) over the
caller's connection or a pure classification.

Why this exists — evidence from the tracked DB (read-only audit, 2026-12-29):
the main pipeline's duplicate check was keyed on ``client_order_id``
(strategy+ticker+game+side), and a parallel cycle module
(``cycle__sh9531e0ea.py``) checked only that key while placing its own
sizing against other strategies' signal rows. Result: event
``KXNBAGAME-26DEC29MIADAL`` accumulated YES-MIA (executed) + YES-MIA
(resting) + NO-DAL (resting) — and NO-DAL is economically the *same* bet as
YES-MIA. ``market_slate.py`` already had the right pattern
(``_open_position_in_event``); the main pipeline path did not.

Invariant enforced here: **one correlating position per signal/event
direction**. A new candidate order is blocked when an open trade already
covers the same underlying outcome (DUPLICATE) or the opposite outcome of
the same binary event (HEDGE — offsetting exposure to reduce risk is
explicitly out of policy for this system). Events with more than two
tickers (props, 3-way soccer, totals ladders) have no safe pair-equivalence,
so any open position in the event blocks conservatively — the same stance
as ``market_slate._open_position_in_event``.
"""
from __future__ import annotations

from .db import OPEN_TRADE_STATUSES, open_status_sql

# Statuses that mean "exchange has (or may have) contracts for us". A resting
# limit order may be unfilled, so exchange-position correlation only *requires*
# a matching position for the filled-like statuses.
FILLED_LIKE_STATUSES = ("executed", "filled", "matched")


def team_suffix(ticker: str) -> str:
    """Outcome suffix of a Kalshi ticker: 'KXNBAGAME-…-MIA' -> 'MIA'."""
    return str(ticker).rsplit("-", 1)[-1]


def event_ticker_for(conn, ticker: str) -> str | None:
    """Stored event_ticker for a market ticker, or None if unknown."""
    row = conn.execute(
        "SELECT event_ticker FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if row is None:
        return None
    return row["event_ticker"] or row[0]


def event_tickers(conn, event_ticker: str) -> list[str]:
    return [r[0] for r in conn.execute(
        "SELECT ticker FROM markets WHERE event_ticker=?", (event_ticker,))]


def winning_team(ticker: str, side: str, pair_tickers: list[str]) -> str | None:
    """Team whose win pays this (ticker, side) holder, for binary pair events.

    YES on team A pays iff A wins. NO on team A pays iff A loses — i.e. iff
    the *other* leg's team wins (binary, no-draw events such as NBA/NHL game
    markets). Returns None when the event is not a two-ticker pair, where no
    equivalence is claimed.
    """
    if len(pair_tickers) != 2:
        return None
    if side == "yes":
        return team_suffix(ticker)
    others = [t for t in pair_tickers if t != ticker]
    return team_suffix(others[0]) if others else None


def _open_trades_in_event(conn, event_ticker: str) -> list[dict]:
    rows = conn.execute(
        "SELECT t.id, t.ticker, t.side, t.units, t.status, t.signal_id "
        "FROM trades t JOIN markets m ON m.ticker = t.ticker "
        f"WHERE m.event_ticker = ? AND {open_status_sql(column='t.status')}",
        (event_ticker, *OPEN_TRADE_STATUSES)).fetchall()
    return [dict(r) for r in rows]


def classify_candidate(conn, event_ticker: str, ticker: str, side: str) -> dict:
    """Classify a candidate order against open positions in the same event.

    Returns ``blocked`` (True = do not place), ``verdict`` (CLEAR /
    DUPLICATE_SAME_DIRECTION / HEDGE_OPPOSITE / EVENT_OCCUPIED_NONBINARY),
    ``reasons``, and the offending open trade ids. Pure read; no writes.
    """
    opens = _open_trades_in_event(conn, event_ticker)
    if not opens:
        return {"blocked": False, "verdict": "CLEAR", "reasons": [],
                "open_trade_ids": [], "event_ticker": event_ticker}
    tickers = event_tickers(conn, event_ticker)
    cand_team = winning_team(ticker, side, tickers)
    ids = [o["id"] for o in opens]
    if cand_team is None:
        return {"blocked": True, "verdict": "EVENT_OCCUPIED_NONBINARY",
                "reasons": [f"event {event_ticker} already has open trade(s) {ids}; "
                            "non-binary events accept one correlating position only"],
                "open_trade_ids": ids, "event_ticker": event_ticker}
    teams = {winning_team(o["ticker"], o["side"], tickers) for o in opens}
    teams.discard(None)
    reasons = []
    if cand_team in teams:
        reasons.append(f"open position(s) {ids} already back {cand_team} "
                       "(same underlying outcome; YES-A ≡ NO-B)")
    if teams - {cand_team}:
        reasons.append(f"open position(s) {ids} back {sorted(teams - {cand_team})}; "
                       "adding opposite exposure would hedge the event")
    if cand_team in teams and len(teams) > 1:
        verdict = "HEDGE_OPPOSITE"
    elif cand_team in teams:
        verdict = "DUPLICATE_SAME_DIRECTION"
    else:
        verdict = "HEDGE_OPPOSITE"
    return {"blocked": True, "verdict": verdict, "reasons": reasons,
            "open_trade_ids": ids, "event_ticker": event_ticker}


def event_direction_blocked(conn, ticker: str, side: str) -> bool:
    """Pipeline dup-guard entry point: True when an equivalent open position
    (same direction or hedging direction, same event) already exists.

    Unknown markets (no stored event_ticker, e.g. some seed flows) return
    False — the pre-existing client_order_id check still applies there.
    """
    event_ticker = event_ticker_for(conn, ticker)
    if not event_ticker:
        return False
    return classify_candidate(conn, event_ticker, ticker, side)["blocked"]


def _finding(level: str, code: str, detail: str, **extra) -> dict:
    out = {"level": level, "code": code, "detail": detail}
    out.update(extra)
    return out


def audit_trades(conn) -> dict:
    """Read-only correlation audit of the trades/signals/markets tables.

    ERROR: orphan trade (no signal/market), trade not correlatable to a BET
    signal with matching ticker+side, or a true hedge pair open on one event.
    WARN: same-direction stacking on one event/outcome, nonbinary-event
    stacking, live-source open trade with no exchange order id.
    INFO: BET signals with no trade (expected when an order attempt failed —
    the limitations_log carries the exchange error; dangerous direction is
    the opposite: a trade without a BET signal, which is ERROR above).
    """
    findings: list[dict] = []

    trade_rows = [dict(r) for r in conn.execute(
        "SELECT t.id, t.signal_id, t.ticker, t.side, t.units, t.status, "
        "t.kalshi_order_id, t.source, t.strategy_id, "
        "s.decision AS sig_decision, s.side AS sig_side, s.ticker AS sig_ticker, "
        "m.ticker AS market_ticker, m.event_ticker AS event_ticker "
        "FROM trades t "
        "LEFT JOIN signals s ON s.id = t.signal_id "
        "LEFT JOIN markets m ON m.ticker = t.ticker").fetchall()]

    open_statuses = set(OPEN_TRADE_STATUSES)
    for t in trade_rows:
        missing = []
        if t["signal_id"] is None or t["sig_decision"] is None:
            missing.append("signal")
        if t["market_ticker"] is None:
            missing.append("market")
        if missing:
            findings.append(_finding(
                "ERROR", "ORPHAN_TRADE",
                f"trade {t['id']} ({t['ticker']}) has no correlating {'/'.join(missing)} row",
                trade_id=t["id"], ticker=t["ticker"]))
            continue
        if t["sig_decision"] is not None and (
                t["sig_decision"] != "BET" or t["sig_side"] != t["side"]
                or t["sig_ticker"] != t["ticker"]):
            findings.append(_finding(
                "ERROR", "SIGNAL_MISMATCH",
                f"trade {t['id']} ({t['ticker']} {t['side']}, strategy "
                f"{t['strategy_id']}) does not correlate to BET signal "
                f"{t['signal_id']} (decision={t['sig_decision']}, "
                f"signal side={t['sig_side']}, signal ticker={t['sig_ticker']})",
                trade_id=t["id"], signal_id=t["signal_id"], ticker=t["ticker"]))
        if (t["status"] in open_statuses and t["source"] == "kalshi_demo"
                and not t["kalshi_order_id"]):
            findings.append(_finding(
                "WARN", "UNCONFIRMED_EXCHANGE_ORDER",
                f"open trade {t['id']} ({t['ticker']}) has no kalshi_order_id; "
                "exchange fill unconfirmed",
                trade_id=t["id"], ticker=t["ticker"]))

    # Event-level exposure: stacking (same direction) vs hedge (both sides).
    by_event: dict[str, list[dict]] = {}
    for t in trade_rows:
        if t["status"] in open_statuses and t["event_ticker"]:
            by_event.setdefault(t["event_ticker"], []).append(t)
    for event_ticker, legs in sorted(by_event.items()):
        if len(legs) < 2:
            continue
        tickers = event_tickers(conn, event_ticker)
        if len(tickers) == 2:
            by_team: dict[str, list[dict]] = {}
            for leg in legs:
                team = winning_team(leg["ticker"], leg["side"], tickers)
                if team:
                    by_team.setdefault(team, []).append(leg)
            if len(by_team) > 1:
                ids = [leg["id"] for leg in legs]
                findings.append(_finding(
                    "ERROR", "HEDGE_PAIR",
                    f"event {event_ticker} has open exposure on BOTH outcomes "
                    f"{sorted(by_team)} via trades {ids}; hedging is out of policy",
                    trade_ids=ids, event_ticker=event_ticker))
            for team, team_legs in sorted(by_team.items()):
                if len(team_legs) > 1:
                    units = sum(float(l["units"] or 0) for l in team_legs)
                    findings.append(_finding(
                        "WARN", "DUPLICATE_EXPOSURE",
                        f"event {event_ticker}: {len(team_legs)} open trades back "
                        f"{team} (trades {[l['id'] for l in team_legs]}, "
                        f"{units:.2f} units total) — same underlying outcome "
                        "stacked across tickers/cycles",
                        trade_ids=[l["id"] for l in team_legs],
                        event_ticker=event_ticker, units_total=units))
        else:
            findings.append(_finding(
                "WARN", "NONBINARY_EVENT_STACK",
                f"event {event_ticker} has {len(legs)} open trades "
                f"{[l['id'] for l in legs]} on a non-binary event",
                trade_ids=[l["id"] for l in legs], event_ticker=event_ticker))

    bet_orphans = [dict(r) for r in conn.execute(
        "SELECT s.id, s.ticker FROM signals s LEFT JOIN trades t "
        "ON t.signal_id = s.id WHERE s.decision = 'BET' AND t.id IS NULL "
        "ORDER BY s.id").fetchall()]
    if bet_orphans:
        findings.append(_finding(
            "INFO", "BET_WITHOUT_TRADE",
            f"{len(bet_orphans)} BET signal(s) have no correlating trade "
            "(expected on failed/geo-blocked order attempts; verify each has a "
            f"limitations_log entry): {[(b['id'], b['ticker']) for b in bet_orphans[:20]]}",
            signal_ids=[b["id"] for b in bet_orphans]))

    counts: dict[str, int] = {}
    for f in findings:
        counts[f["level"]] = counts.get(f["level"], 0) + 1
    return {
        "trades_total": len(trade_rows),
        "open_trades": sum(1 for t in trade_rows if t["status"] in open_statuses),
        "finding_counts_by_level": counts,
        "findings": findings,
    }
