"""Exchange-resolution closeout (pre-registered settlement policy 002).

THE GAP THIS CLOSES
-------------------
``settlement.settle_ready_trades`` settles only from a VERIFIED official final
(``games.status='final' AND verified=1``). That is the right guard for sports
scoring, but the market-derived slate (SH-STRAT-005) trades demo events that
have **no official games row at all** — their games are keyed ``MK-<event>``
from a hashed Kalshi batch, and no score feed will ever mark them final. Those
positions therefore never settled: 9 were sitting in ``resting`` on the
2026-12-26 snapshot with zero settlements, which means no calibration, no
counterfactual verdict and no realized performance for the entire slate.

WHAT AN EXCHANGE RESOLUTION IS — AND IS NOT
-------------------------------------------
It is **not** a guessed score. For a Kalshi contract, the exchange that pays
the contract publishes its official result (``market_resolutions.result``,
ingested by ``kalshi_markets.ingest_resolutions`` from the DEMO Get Markets
schema with the payload's own ``close_time``/``settlement_ts``). For PnL
accounting, the exchange's own resolution of the exact ticker we hold is the
authoritative payout fact. It is, however, a *different source class* from an
official league final, so:

PRECEDENCE AND GUARDS (frozen in ``SH-SETTLE-POLICY-002`` before use)
---------------------------------------------------------------------
1. An official verified final ALWAYS wins. This module never touches a position
   whose linked game is ``final`` + ``verified`` — it is skipped and left to
   ``settle_ready_trades``.
2. A resolution row must exist for the EXACT ticker, must carry
   ``result in ('yes','no')``, and must carry a retrieval timestamp (provenance).
   Anything else leaves the position open — never guessed, never back-filled.
3. The policy must be pre-registered (frozen) before it settles anything:
   ``ledger.freeze_preregistration`` row for ``POLICY_ID`` must exist, and the
   payload hash on file must match the live payload. A missing/mismatched
   freeze aborts the whole call and logs a limitation.
4. Every settlement writes ``settlements.verified_source`` =
   ``kalshi_demo_resolution:<ticker>@<retrieved_at>`` so an official-final
   settlement and an exchange-resolution settlement are always distinguishable
   in reports, and appends a hash-chained ledger entry.
5. Realized trades are never rewritten. Only positions still in
   ``db.OPEN_TRADE_STATUSES`` are eligible.
"""
from __future__ import annotations

import hashlib
import json
import time

from .db import OPEN_TRADE_STATUSES, log_limitation, open_status_sql
from .ledger import append_entry

POLICY_ID = "SH-SETTLE-POLICY-002-kalshi-resolution-closeout-v1"

POLICY = {
    "policy_id": POLICY_ID,
    "scope": "open demo positions whose market has NO verified official final",
    "source_class": "exchange_resolution (kalshi_demo market_resolutions)",
    "precedence": "official verified final > exchange resolution > stay open",
    "guards": [
        "exact ticker match in market_resolutions",
        "result in ('yes','no') only",
        "retrieved_at provenance required",
        "policy frozen (hash on file == live payload) before any settlement",
        "only OPEN_TRADE_STATUSES are eligible; realized rows are immutable",
    ],
    "not_a_guess": ("the exchange that pays the contract publishes the result; no score, "
                    "price or outcome is inferred"),
    "ledger": "one 'settlement' entry per position + one 'settlement_policy_run' entry per call",
}


def policy_payload_hash() -> str:
    return hashlib.sha256(json.dumps(POLICY, sort_keys=True, default=str).encode()).hexdigest()


def policy_frozen(conn) -> tuple[bool, str]:
    """Is the settlement policy on file, and does its hash still match?"""
    row = conn.execute("SELECT payload_sha256 FROM preregistrations WHERE strategy_id=?",
                       (POLICY_ID,)).fetchone()
    if row is None:
        return False, "policy not pre-registered (no frozen row)"
    if (row["payload_sha256"] or "") != policy_payload_hash():
        return False, "frozen policy hash does not match the live policy payload"
    return True, "frozen policy hash verified"


def _existing_settlement(conn, trade_id: int):
    return conn.execute("SELECT * FROM settlements WHERE trade_id=? ORDER BY id DESC LIMIT 1",
                        (trade_id,)).fetchone()


def settle_from_exchange_resolutions(conn, *, now_ts: float | None = None,
                                     require_frozen: bool = True) -> list[dict]:
    """Settle open positions from the exchange's own resolution. See module doc.

    Returns the list of settlements applied this call (possibly empty).
    """
    now_ts = time.time() if now_ts is None else now_ts
    ok, why = policy_frozen(conn)
    if require_frozen and not ok:
        log_limitation(conn, "settlement", f"exchange-resolution closeout refused: {why}",
                       "market-slate positions stay open (no PnL realized)",
                       "freeze the policy with strategies.freeze_all() before expecting closeouts",
                       status="open")
        return []
    applied: list[dict] = []
    open_trades = conn.execute(
        "SELECT * FROM trades WHERE " + open_status_sql(), OPEN_TRADE_STATUSES).fetchall()
    for t in open_trades:
        if _existing_settlement(conn, t["id"]) is not None:
            continue  # already settled by an official final; never double-book
        mkt = conn.execute("SELECT game_id FROM markets WHERE ticker=?", (t["ticker"],)).fetchone()
        game_id = mkt["game_id"] if mkt else None
        if game_id:
            g = conn.execute("SELECT status, verified FROM games WHERE game_id=?",
                             (game_id,)).fetchone()
            if g and g["status"] == "final" and g["verified"] == 1:
                continue  # official final wins: leave it to the verified settler
        res = conn.execute(
            "SELECT * FROM market_resolutions WHERE ticker=? "
            "AND result IN ('yes','no') AND retrieved_at IS NOT NULL "
            "ORDER BY retrieved_at DESC LIMIT 1", (t["ticker"],)).fetchone()
        if res is None:
            continue  # unresolved: stay open, never guess
        yes_won = str(res["result"]).lower() == "yes"
        held_side = (t["side"] or "yes").lower()
        won = (not yes_won) if held_side == "no" else yes_won
        contracts = float(t["contracts"] or 0)
        price = float(t["price_usd"] or 0)
        pnl = ((1.0 - price) * contracts) if won else (-price * contracts)
        pnl = round(pnl, 2)
        outcome = "win" if won else "loss"
        source = f"kalshi_demo_resolution:{t['ticker']}@{res['retrieved_at']}"
        conn.execute(
            "UPDATE trades SET status='settled', settled_at=?, outcome=?, pnl_usd=?, "
            "exit_reason=? WHERE id=?",
            (now_ts, outcome, pnl,
             f"settled by {POLICY_ID}: exchange resolved {str(res['result']).upper()} "
             f"(settlement_ts={res['settlement_ts']}, retrieved_at={res['retrieved_at']})",
             t["id"]))
        conn.execute(
            "INSERT INTO settlements(trade_id,game_id,settled_at,verified_source,outcome,pnl_usd) "
            "VALUES(?,?,?,?,?,?)",
            (t["id"], game_id, now_ts, source, outcome, pnl))
        append_entry(conn, "settlement",
                     {"trade_id": t["id"], "ticker": t["ticker"], "game_id": game_id,
                      "outcome": outcome, "pnl_usd": pnl, "policy_id": POLICY_ID,
                      "verified_source": source,
                      "exchange_result": str(res["result"]).lower()}, ts=now_ts)
        applied.append({"trade_id": t["id"], "ticker": t["ticker"], "outcome": outcome,
                        "pnl_usd": pnl, "verified_source": source})
    conn.commit()
    if applied:
        append_entry(conn, "settlement_policy_run",
                     {"policy_id": POLICY_ID, "settled": len(applied),
                      "trades": [a["trade_id"] for a in applied]}, ts=now_ts)
        conn.commit()
    return applied
