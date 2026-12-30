"""Read-only trades <-> signals/positions correlation audit (session
arena/473b08cd, issue #401).

Owner directive (2026-12-30): another agent may have placed trades this
session does not know about; every trade must have a correlating position
(signal + market + sent order); positions must NOT be hedged to reduce
risk. This module therefore only READS (``mode=ro`` via
``db.connect_readonly``) and only CLASSIFIES. It never places, cancels,
offsets, or hedges an order, and ``hedge_orders_emitted`` is structurally
always 0. Disposition of every finding is REVIEW_ONLY for the owner.

Why draw-aware (issue #389, point 4): YES-A == NO-B equivalence is valid
ONLY for exactly-two-ticker binary events (NBA/NHL/tennis win markets).
The tracked DB's soccer full-game events carry THREE legs including a
``-TIE`` leg ("Tie is the result": KXBUNDESLIGAGAME, KXSERIECGAME,
KXLALIGAGAME, KXSCOTTISHPREMGAME, KXMYSLGAME, KXINDSLGAME, KXHKPLGAME,
KXISRNLGAME). In a 3-way event NO-Home wins on Home-loss OR draw, so it is
NOT equivalent to YES-Away. Inferring pair equivalence from two tickers
alone would misclassify real exposure — so non-binary events get no
equivalence claim at all: two or more open trades on one such event is
EVENT_STACK_NONBINARY (stacked exposure, REVIEW), never a proven hedge
and never "the same bet".

Finding codes:
  ERROR ORPHAN_TRADE                 no signal row and/or no market row
  ERROR SIGNAL_MISMATCH              trade does not correlate to a BET
                                     signal with same ticker+side (covers
                                     the #389 REJECT-linked class and
                                     side flips); WARN when already closed
  WARN  UNCONFIRMED_EXCHANGE_ORDER   open kalshi_demo trade, no order id
  ERROR SAME_TICKER_OPPOSITE_SIDE    YES and NO on the SAME ticker open
                                     (exact complement = locked/hedged)
  ERROR HEDGE_OPPOSITE_REVIEW        binary event, open positions whose
                                     normalized winners differ
  WARN  DUPLICATE_EXPOSURE           binary event, 2+ open trades on the
                                     same normalized winner
  WARN  EVENT_STACK_NONBINARY        2+ open trades on a !=2-ticker event
  INFO  BET_WITHOUT_TRADE            BET signals with no trade (safe
                                     direction: failed/geo-blocked sends)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .db import OPEN_TRADE_STATUSES, connect_readonly

REVIEW_ONLY = "REVIEW_ONLY_NO_AUTOMATIC_HEDGE_OR_CANCEL"


def outcome_suffix(ticker: str) -> str:
    """Last '-'-segment of a Kalshi ticker ('...-LAC' -> 'LAC', '-TIE')."""
    return str(ticker or "").rsplit("-", 1)[-1].upper()


def normalized_winner(ticker: str, side: str, event_tickers: list[str]) -> str | None:
    """Team/outcome whose win pays this (ticker, side), binary events only.

    YES-A pays iff A wins; NO-A pays iff A loses, i.e. iff the other leg's
    team wins — BUT only when the event has exactly two stored tickers.
    For 3-way draw markets, outrights, props ladders and unknown events
    this returns None: no equivalence is claimed (see module docstring).
    """
    side = str(side or "").strip().lower()
    if len(event_tickers or []) != 2 or side not in ("yes", "no"):
        return None
    if side == "yes":
        return outcome_suffix(ticker)
    others = [t for t in event_tickers if t != ticker]
    return outcome_suffix(others[0]) if others else None


def _finding(level: str, code: str, detail: str, **extra) -> dict:
    out = {"level": level, "code": code, "detail": detail,
           "disposition": REVIEW_ONLY}
    out.update(extra)
    return out


def audit_trades(conn) -> dict:
    """Correlate every trade to its signal/market and classify exposure.

    Pure SELECTs over the caller's connection; works on a read-only
    connection (the CLI opens one). Never writes.
    """
    findings: list[dict] = []
    open_set = set(OPEN_TRADE_STATUSES)
    trade_rows = [dict(r) for r in conn.execute(
        "SELECT t.id, t.ticker, t.side, t.units, t.status, t.signal_id, "
        "t.kalshi_order_id, t.source, t.strategy_id, "
        "s.decision AS sig_decision, s.side AS sig_side, "
        "s.ticker AS sig_ticker, m.ticker AS market_ticker, "
        "m.event_ticker AS event_ticker "
        "FROM trades t "
        "LEFT JOIN signals s ON s.id = t.signal_id "
        "LEFT JOIN markets m ON m.ticker = t.ticker ORDER BY t.id")]

    for t in trade_rows:
        is_open = t["status"] in open_set
        missing = []
        if t["signal_id"] is None or t["sig_decision"] is None:
            missing.append("signal")
        if t["market_ticker"] is None:
            missing.append("market")
        if missing:
            findings.append(_finding(
                "ERROR", "ORPHAN_TRADE",
                f"trade {t['id']} ({t['ticker']}) has no correlating "
                f"{'/'.join(missing)} row — no position can be proven",
                trade_id=t["id"], ticker=t["ticker"]))
            continue
        side = str(t["side"] or "").strip().lower()
        sig_side = str(t["sig_side"] or "").strip().lower()
        if (t["sig_decision"] != "BET" or sig_side != side
                or t["sig_ticker"] != t["ticker"]):
            findings.append(_finding(
                "ERROR" if is_open else "WARN", "SIGNAL_MISMATCH",
                f"trade {t['id']} ({t['ticker']} {t['side']}, "
                f"{t['strategy_id']}) does not correlate to a BET signal "
                f"on the same ticker+side (signal {t['signal_id']}: "
                f"decision={t['sig_decision']}, side={t['sig_side']}, "
                f"ticker={t['sig_ticker']})",
                trade_id=t["id"], signal_id=t["signal_id"],
                ticker=t["ticker"], status=t["status"]))
        if (is_open and str(t["source"] or "") == "kalshi_demo"
                and not t["kalshi_order_id"]):
            findings.append(_finding(
                "WARN", "UNCONFIRMED_EXCHANGE_ORDER",
                f"open trade {t['id']} ({t['ticker']}) has no "
                "kalshi_order_id; exchange fill unconfirmed",
                trade_id=t["id"], ticker=t["ticker"]))

    # Event-level open exposure (only trades with a stored event_ticker).
    by_event: dict[str, list[dict]] = {}
    for t in trade_rows:
        if t["status"] in open_set and t["event_ticker"]:
            by_event.setdefault(t["event_ticker"], []).append(t)
    for event_ticker, legs in sorted(by_event.items()):
        if len(legs) < 2:
            continue
        ids = [leg["id"] for leg in legs]
        # YES + NO on the SAME ticker is an exact complement at any event
        # arity — that IS a lock/hedge shape, provable without equivalence.
        by_ticker_side: dict[str, set[str]] = {}
        for leg in legs:
            by_ticker_side.setdefault(leg["ticker"], set()).add(
                str(leg["side"] or "").strip().lower())
        hedged_tickers = sorted(
            tk for tk, sides in by_ticker_side.items()
            if {"yes", "no"} <= sides)
        if hedged_tickers:
            findings.append(_finding(
                "ERROR", "SAME_TICKER_OPPOSITE_SIDE",
                f"event {event_ticker}: YES and NO both open on "
                f"{hedged_tickers} via trades {ids} — exact-complement "
                "exposure (locked/hedged shape); owner review only",
                trade_ids=ids, event_ticker=event_ticker))
            continue
        tickers = [r[0] for r in conn.execute(
            "SELECT ticker FROM markets WHERE event_ticker=?",
            (event_ticker,))]
        winners = {leg["id"]: normalized_winner(
            leg["ticker"], leg["side"], tickers) for leg in legs}
        if len(tickers) == 2 and all(winners.values()):
            by_winner: dict[str, list[dict]] = {}
            for leg in legs:
                by_winner.setdefault(winners[leg["id"]], []).append(leg)
            if len(by_winner) > 1:
                findings.append(_finding(
                    "ERROR", "HEDGE_OPPOSITE_REVIEW",
                    f"binary event {event_ticker}: open positions back "
                    f"BOTH outcomes {sorted(by_winner)} via trades {ids} "
                    "(YES-A == NO-B normalized) — opposing exposure; "
                    "flagged for owner, NOT offset by this audit",
                    trade_ids=ids, event_ticker=event_ticker))
            for winner, wlegs in sorted(by_winner.items()):
                if len(wlegs) > 1:
                    units = sum(float(l["units"] or 0) for l in wlegs)
                    findings.append(_finding(
                        "WARN", "DUPLICATE_EXPOSURE",
                        f"binary event {event_ticker}: "
                        f"{len(wlegs)} open trades back {winner} (trades "
                        f"{[l['id'] for l in wlegs]}, {units:.2f} units) "
                        "— same underlying outcome stacked",
                        trade_ids=[l["id"] for l in wlegs],
                        event_ticker=event_ticker, units_total=units))
        else:
            findings.append(_finding(
                "WARN", "EVENT_STACK_NONBINARY",
                f"event {event_ticker}: {len(legs)} open trades {ids} on "
                f"a {len(tickers)}-ticker event — no pair equivalence "
                "inferred (draw/outright semantics; NO-A is not YES-B "
                "when a draw leg exists); stacked exposure, owner review",
                trade_ids=ids, event_ticker=event_ticker,
                event_ticker_count=len(tickers)))

    bet_wo = [dict(r) for r in conn.execute(
        "SELECT s.id, s.ticker FROM signals s LEFT JOIN trades t "
        "ON t.signal_id = s.id WHERE s.decision='BET' AND t.id IS NULL "
        "ORDER BY s.id")]
    if bet_wo:
        findings.append(_finding(
            "INFO", "BET_WITHOUT_TRADE",
            f"{len(bet_wo)} BET signal(s) have no correlating trade "
            "(expected on failed/geo-blocked sends; dangerous direction "
            f"is a trade without a BET signal): "
            f"{[(b['id'], b['ticker']) for b in bet_wo[:20]]}",
            signal_ids=[b["id"] for b in bet_wo]))

    counts: dict[str, int] = {}
    for f in findings:
        counts[f["level"]] = counts.get(f["level"], 0) + 1
    return {
        "trades_total": len(trade_rows),
        "open_trades": sum(1 for t in trade_rows if t["status"] in open_set),
        "finding_counts_by_level": counts,
        "findings": findings,
        "hedge_orders_emitted": 0,
        "orders_emitted": 0,
    }


def audit_db(db_path: str | Path) -> dict:
    """Open strictly read-only and audit. DB bytes cannot change."""
    conn = connect_readonly(db_path)
    try:
        return audit_trades(conn)
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    db_path = argv[0] if argv else "data/savehumanity.db"
    result = audit_db(db_path)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
