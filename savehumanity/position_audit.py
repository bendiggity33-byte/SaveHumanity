"""Open-position audit: every recorded trade must correlate to a sent
order/position, and no event may be hedged (session ffb9decc).

Why this exists: parallel agents share one demo account and one DB. The
canonical paths dedup by client_order_id (strategy-scoped) and — on the
slate — by event. But a frozen session pack placed BOTH complementary
legs of the same NBA events (YES on one club + NO on the other, e.g.
trades 31/32, 29/30 in data/savehumanity.db), which is exactly a hedge:
capital on both outcomes, edge cancelled, risk "reduced" by giving up
the position. The owner's standing rules, now enforced here:

1. **Correlating position** — an open trade row must trace to a signal,
   a market row, and a sent exchange order (``kalshi_order_id`` present,
   or a mock-source row whose mock transport is its exchange). Rows that
   were never sent (``settlement.was_order_sent`` is False), point at
   missing markets/signals, or — when an exchange snapshot is supplied —
   have no matching order/position on the exchange are ORPHANS.
2. **No hedging** — at most one open trade per event across ALL
   strategies/agents/sides. A second open trade on another leg of the
   same event (YES/YES, YES/NO complements, with or without a draw leg)
   is a HEDGED_EVENT; the same ticker+side stacked twice is a
   DUPLICATE_POSITION. ``event_has_open_position`` is the guard the
   canonical order paths consult BEFORE ordering.

This module is read-only: it never places, cancels, or mutates trades.
Live exchange correlation reuses ``exits.reconcile_demo_orders`` output
(read-only GETs) when the caller supplies it.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from .db import OPEN_TRADE_STATUSES, open_status_sql
from .settlement import was_order_sent

ROOT = Path(__file__).resolve().parents[1]


def event_key_for_ticker(conn, ticker: str | None) -> str | None:
    """Event identity for a market ticker: the stored ``event_ticker``
    when the market row exists, else the ticker minus its final
    hyphen segment (still groupable for dangling rows)."""
    if not ticker:
        return None
    row = conn.execute(
        "SELECT event_ticker FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if row and row[0]:
        return row[0]
    return ticker.rsplit("-", 1)[0] if "-" in ticker else ticker


def open_trades(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT t.* FROM trades t WHERE " + open_status_sql("t.status"),
        OPEN_TRADE_STATUSES).fetchall()
    return [dict(r) for r in rows]


def event_has_open_position(conn, event_ticker: str | None) -> bool:
    """Guard: any open trade on any leg of this event, whoever placed it.
    This is the no-hedge precondition for the canonical order paths."""
    if not event_ticker:
        return False
    return conn.execute(
        "SELECT 1 FROM trades t JOIN markets m ON m.ticker=t.ticker "
        "WHERE m.event_ticker=? AND " + open_status_sql("t.status") + " LIMIT 1",
        (event_ticker, *OPEN_TRADE_STATUSES)).fetchone() is not None


def ticker_has_open_event_position(conn, ticker: str | None) -> bool:
    """Same guard addressed by ticker (pipeline sports path). Falls back
    to the derived event key so a trade whose market row was since
    deleted still blocks its event."""
    key = event_key_for_ticker(conn, ticker)
    if not key:
        return False
    if event_has_open_position(conn, key):
        return True
    # Dangling-trade fallback: another open trade whose ticker derives
    # to the same event key even though its market row is gone.
    for t in open_trades(conn):
        if t.get("ticker") != ticker and event_key_for_ticker(conn, t.get("ticker")) == key:
            return True
    return False


def _exchange_tickers(exchange: dict) -> tuple[set[str], set[str]]:
    """(order_ids, position_tickers) from a reconcile_demo_orders dict."""
    oids: set[str] = set()
    for orders in (exchange.get("orders_by_status") or {}).values():
        for o in orders or []:
            if isinstance(o, dict) and o.get("order_id"):
                oids.add(str(o["order_id"]))
    tickers: set[str] = set()
    for p in exchange.get("positions") or []:
        if isinstance(p, dict) and p.get("ticker"):
            tickers.add(str(p["ticker"]))
    return oids, tickers


def audit_open_positions(conn, *, exchange: dict | None = None) -> dict:
    """Full read-only audit of open trades. Returns counts plus finding
    lists (HEDGED_EVENT / DUPLICATE_POSITION / ORPHAN_UNSENT /
    DANGLING_MARKET / NO_SIGNAL / UNCORRELATED_EXCHANGE). ``ok`` is True
    only when every finding list is empty."""
    trades = open_trades(conn)
    market_rows = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, event_ticker, series_ticker, side_team FROM markets")}
    signal_ids = {r[0] for r in conn.execute("SELECT id FROM signals")}

    by_event: dict[str, list[dict]] = {}
    orphans: list[dict] = []
    dangling: list[dict] = []
    no_signal: list[dict] = []
    for t in trades:
        ticker = t.get("ticker")
        mrow = market_rows.get(ticker)
        if mrow is None:
            dangling.append({"trade_id": t.get("id"), "ticker": ticker,
                             "reason": "no markets row for ticker"})
            key = ticker.rsplit("-", 1)[0] if ticker and "-" in ticker else ticker
        else:
            key = mrow.get("event_ticker") or (
                ticker.rsplit("-", 1)[0] if ticker and "-" in ticker else ticker)
        if key:
            by_event.setdefault(key, []).append(t)
        if not was_order_sent(t):
            orphans.append({"trade_id": t.get("id"), "ticker": ticker,
                            "status": t.get("status"),
                            "kalshi_order_id": t.get("kalshi_order_id"),
                            "reason": "kalshi_demo row never sent "
                                      "(local status, no order_id)"})
        if t.get("signal_id") is None or t.get("signal_id") not in signal_ids:
            no_signal.append({"trade_id": t.get("id"), "ticker": ticker,
                              "signal_id": t.get("signal_id"),
                              "reason": "no correlating signals row"})

    hedged: list[dict] = []
    duplicates: list[dict] = []
    for event_key, group in sorted(by_event.items()):
        if len(group) < 2:
            continue
        tickers = sorted({g.get("ticker") for g in group})
        if len(tickers) > 1:
            hedged.append({
                "event_ticker": event_key,
                "trade_ids": [g.get("id") for g in group],
                "legs": [{"trade_id": g.get("id"), "ticker": g.get("ticker"),
                          "side": g.get("side"), "contracts": g.get("contracts"),
                          "strategy_id": g.get("strategy_id")} for g in group],
                "reason": "multiple open trades on different legs of one event "
                          "(hedged / both-sides exposure)"})
        seen: dict[tuple, list] = {}
        for g in group:
            seen.setdefault((g.get("ticker"), g.get("side")), []).append(g.get("id"))
        for (ticker, side), ids in sorted(seen.items(), key=lambda kv: str(kv[0])):
            if len(ids) > 1:
                duplicates.append({"event_ticker": event_key, "ticker": ticker,
                                   "side": side, "trade_ids": ids,
                                   "reason": "same ticker+side stacked by "
                                             "multiple open trades"})

    uncorrelated: list[dict] = []
    if exchange is not None:
        oids, pos_tickers = _exchange_tickers(exchange)
        for t in trades:
            if str(t.get("source") or "") != "kalshi_demo":
                continue
            oid = t.get("kalshi_order_id")
            correlated = bool(oid and str(oid) in oids) or (
                t.get("ticker") in pos_tickers
                and str(t.get("status") or "").lower() in ("executed", "filled", "matched"))
            if not correlated:
                uncorrelated.append({
                    "trade_id": t.get("id"), "ticker": t.get("ticker"),
                    "kalshi_order_id": oid, "status": t.get("status"),
                    "reason": "no matching order or position in exchange snapshot"})

    findings = {
        "hedged_events": hedged,
        "duplicate_positions": duplicates,
        "orphan_unsent": orphans,
        "dangling_market": dangling,
        "no_signal": no_signal,
        "uncorrelated_exchange": uncorrelated,
    }
    return {"open_trades": len(trades),
            "events_with_open_positions": len(by_event),
            **findings,
            "finding_counts": {k: len(v) for k, v in findings.items()},
            "ok": all(not v for v in findings.values())}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(
        "Read-only audit of open trades: correlating-position and "
        "no-hedge checks. Exit 1 when any finding is present."))
    ap.add_argument("db", nargs="?", default=str(ROOT / "data" / "savehumanity.db"),
                    help="SQLite DB path (opened read-only)")
    args = ap.parse_args(argv)
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        report = audit_open_positions(conn)
    finally:
        conn.close()
    print(json.dumps(report, indent=2, default=str))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
