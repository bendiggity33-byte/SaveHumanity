"""Payoff-set event-direction guard + read-only trades↔positions audit
(session shf5ecea1c, claim #403 — complements #376/#377/#388, PRs #390-#394).

Why payoff sets instead of "YES-A ≡ NO-B"?

The binary equivalence used by the existing guards is sound ONLY for a
complete two-leg event with no draw outcome. The 8-sport expansion breaks
that precondition in evidenced ways (audit of tracked DB @ 568d324,
``sport_evidence__shf5ecea1c``):

* soccer ``*_GAME`` series are THREE-leg events (home / ``-TIE`` / away) —
  every real soccer game series in the DB has exactly 3 legs per event
  (e.g. KXBUNDESLIGAGAME 30 markets/10 events, KXSERIECGAME 45/15);
* golf ``KXPGATOUR`` is an outright field stored as a SINGLE leg
  (``KXPGATOUR-MAST27-BKOE``) — the stored leg set is not the field.

On a 3-way event, YES-A pays ``{A}`` and NO-B pays ``{A, TIE}``: they
overlap but are neither identical nor opposing. Collapsing them (binary
logic) would misclassify stacked exposure as a duplicate — or a partial
overlap as a hedge. This module therefore derives, from the COMPLETE
stored leg set of an event, the set of final outcomes that pay $1 for a
``(ticker, side)`` position and classifies pairs by set algebra:

* ``IDENTICAL_DIRECTION`` — payoff sets equal (true duplicate direction;
  on binary events YES-A ≡ NO-B lands here, correctly);
* ``DISJOINT_OPPOSING``    — payoff sets disjoint (mutually exclusive:
  backing both can never both win — opposing exposure, REVIEW ONLY);
* ``OVERLAPPING``          — partial overlap (e.g. YES-A vs NO-B on a
  3-way event): correlated stacking, neither duplicate nor hedge;
* ``UNKNOWN``              — leg set missing/incomplete/ambiguous:
  fail closed (payoff ``None``), never guessed.

Policy encoded here (owner instruction 2026-12-30): every trade must have
exactly one correlating position per event; a second open leg in the same
event is BLOCKED pre-trade (``placement_decision``) and flagged post-trade
(``audit_trades_positions``). This module NEVER places, cancels, offsets or
hedges any order — opposing resting exposure left by another agent's cycle
(e.g. trades 29/30 on KXNBAGAME-26DEC29LACIND, issue #389) is classified
``REVIEW_ONLY`` for a human/integrator, never auto-acted on. Resting legs
are reported separately from executed-like legs: a resting order is not a
filled position, so resting-vs-executed opposition is not proof of an
exchange-level hedge.

Trade↔signal correlation (``signal_correlation``): a trade correlates only
to an exact ``BET`` signal on the same ticker AND side. ``REJECT_LINKED``,
``SIDE_MISMATCH_VS_SIGNAL``, ``TICKER_MISMATCH_VS_SIGNAL`` and
``ORPHAN_NO_SIGNAL_ROW`` are defects regardless of any later re-evaluation
(done by the legacy cycle's own ``evaluate_candidate`` call, which is how
the #389 trades arose — that fix is claim #388's lane, not edited here).

All DB access is through ``db.connect_readonly`` (``mode=ro``); the module
imports no credentials and performs no network or order calls. Pure
functions take plain dicts/lists so pipeline/cycle wiring (integrator's
choice) needs no schema knowledge: see ``placement_decision``.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter, defaultdict

TIE_TOKENS = frozenset({"TIE", "DRAW", "D"})
SIDES = frozenset({"yes", "no"})

# Outcome-space labels (derived from the complete stored leg set only).
SPACE_BINARY = "BINARY"
SPACE_THREE_WAY = "THREE_WAY_WITH_TIE"
SPACE_FIELD = "FIELD_MULTI"
SPACE_SINGLE = "SINGLE_LEG_UNKNOWN"
SPACE_UNKNOWN = "UNKNOWN"

# Pair classifications.
IDENTICAL = "IDENTICAL_DIRECTION"
DISJOINT = "DISJOINT_OPPOSING"
OVERLAPPING = "OVERLAPPING"
UNKNOWN = "UNKNOWN"

EXECUTED_LIKE_STATUSES = frozenset({"executed", "filled", "matched", "open"})


def _leg_ticker(leg) -> str:
    if isinstance(leg, str):
        return leg.upper()
    if isinstance(leg, dict):
        return str(leg.get("ticker") or "").upper()
    return str(getattr(leg, "ticker", "") or "").upper()


def leg_key(ticker: str) -> str:
    """Final ``-`` segment of a ticker: the outcome/participant code.

    ``KXNBAGAME-26DEC29LACIND-LAC`` -> ``LAC``; ``...-TIE`` -> ``TIE``.
    A ticker with no dash yields itself (degenerate, will read UNKNOWN
    unless a 2+ leg set shares the convention).
    """
    return (ticker or "").upper().rsplit("-", 1)[-1]


def event_ticker_of(position: dict) -> str:
    """Event ticker for a position dict: stored ``event_ticker`` if the
    caller carries it, else the ticker minus its final leg segment."""
    ev = str(position.get("event_ticker") or "").upper()
    if ev:
        return ev
    tk = str(position.get("ticker") or "").upper()
    return tk.rsplit("-", 1)[0] if "-" in tk else tk


def outcome_space(legs) -> str:
    """Classify an event from its COMPLETE stored leg set.

    ``legs`` may be tickers (str) or row dicts with ``ticker``. A single
    stored leg is never assumed binary: it may be a truncated binary pair
    or one stored leg of a field outright (the evidenced golf case), so
    it reads ``SINGLE_LEG_UNKNOWN`` and every payoff stays ``None``.
    """
    keys = [leg_key(_leg_ticker(leg)) for leg in legs or []]
    uniq = {k for k in keys if k}
    if not uniq or len(keys) != len(uniq):
        return SPACE_UNKNOWN
    has_tie = bool(uniq & TIE_TOKENS)
    if len(uniq) == 1:
        return SPACE_SINGLE
    if len(uniq) == 2 and not has_tie:
        return SPACE_BINARY
    if len(uniq) == 3 and has_tie:
        return SPACE_THREE_WAY
    if len(uniq) >= 4 and not has_tie:
        return SPACE_FIELD
    return SPACE_UNKNOWN


def payoff_outcomes(ticker: str, side: str, legs) -> frozenset | None:
    """Outcomes that pay $1 for ``YES``/``NO`` on ``ticker`` given the
    complete stored leg set ``legs``; ``None`` when not derivable
    (unknown space, leg not in the set, bad side) — fail closed.

    YES pays exactly its leg's outcome; NO pays every other outcome in
    the (complete) set. On a field this requires the full field: a
    truncated stored set reads UNKNOWN upstream and yields ``None``.
    """
    side = (side or "").strip().lower()
    if side not in SIDES:
        return None
    space = outcome_space(legs)
    if space in (SPACE_SINGLE, SPACE_UNKNOWN):
        return None
    keys = {leg_key(_leg_ticker(leg)) for leg in legs}
    key = leg_key(ticker)
    if key not in keys:
        return None
    if side == "yes":
        return frozenset({key})
    return frozenset(keys - {key})


def classify_pair(pos_a: dict, pos_b: dict, legs) -> str:
    """Classify two positions on the SAME event by payoff-set algebra."""
    pa = payoff_outcomes(str(pos_a.get("ticker") or ""), str(pos_a.get("side") or ""), legs)
    pb = payoff_outcomes(str(pos_b.get("ticker") or ""), str(pos_b.get("side") or ""), legs)
    if pa is None or pb is None:
        return UNKNOWN
    if pa == pb:
        return IDENTICAL
    if pa.isdisjoint(pb):
        return DISJOINT
    return OVERLAPPING


def placement_decision(candidate: dict, open_positions, legs_by_event: dict,
                       *, incomplete_events=frozenset()) -> dict:
    """Pre-trade guard: may ``candidate`` be placed given open positions?

    Returns ``{"decision": "ALLOW"|"BLOCK", "reasons": [...],
    "classifications": [...]}``. ALLOW only when no open position shares
    the candidate's event. Any same-event open leg BLOCKs — as an exact
    duplicate, as opposing exposure, as overlapping stacking, or, when
    the event structure is missing/incomplete, fail-closed UNKNOWN. This
    function only ever BLOCKs; it never proposes an offsetting/hedge
    order. (Other gates — edge, provenance, sizing — still apply in the
    caller; this is the correlating-position check, not a full gate.)
    """
    tk = str(candidate.get("ticker") or "").upper()
    side = str(candidate.get("side") or "").strip().lower()
    if not tk or side not in SIDES or "-" not in tk:
        return {"decision": "BLOCK", "reasons": ["BLOCK_MALFORMED_CANDIDATE"],
                "classifications": []}
    ev = event_ticker_of(candidate)
    same = [p for p in (open_positions or [])
            if event_ticker_of(p) == ev]
    if not same:
        return {"decision": "ALLOW",
                "reasons": ["ALLOW_NO_OPEN_POSITION_IN_EVENT"],
                "classifications": []}
    legs = (legs_by_event or {}).get(ev) or []
    if ev in incomplete_events or not legs:
        return {"decision": "BLOCK",
                "reasons": ["BLOCK_UNKNOWN_EVENT_STRUCTURE_FAIL_CLOSED"],
                "classifications": [UNKNOWN]}
    classes, reasons = [], []
    for p in same:
        cls = classify_pair(candidate, p, legs)
        classes.append(cls)
        reasons.append({
            IDENTICAL: "BLOCK_DUPLICATE_DIRECTION_IN_EVENT",
            DISJOINT: "BLOCK_OPPOSING_EXPOSURE_IN_EVENT",
            OVERLAPPING: "BLOCK_OVERLAPPING_EXPOSURE_IN_EVENT",
            UNKNOWN: "BLOCK_UNKNOWN_PAYOFF_FAIL_CLOSED",
        }[cls])
    return {"decision": "BLOCK", "reasons": reasons, "classifications": classes}


def signal_correlation(trade: dict, signal: dict | None) -> list[str]:
    """Flags linking a trade row to its signal row (``[]`` == clean BET
    match). A trade correlates ONLY to an exact BET signal on the same
    ticker and side."""
    if signal is None:
        return ["ORPHAN_NO_SIGNAL_ROW"]
    flags = []
    if (signal.get("decision") or "").upper() != "BET":
        flags.append("REJECT_LINKED")
    if str(trade.get("ticker") or "").upper() != str(signal.get("ticker") or "").upper():
        flags.append("TICKER_MISMATCH_VS_SIGNAL")
    if (str(trade.get("side") or "").lower()
            != str(signal.get("side") or "").lower()):
        flags.append("SIDE_MISMATCH_VS_SIGNAL")
    return flags


def _load_event_legs(conn) -> tuple[dict[str, list[str]], set[str]]:
    """event_ticker -> stored tickers, plus events whose stored leg count
    differs from their series' modal leg count (suspect partial ingest —
    payoff UNKNOWN for those events, fail closed)."""
    rows = conn.execute(
        "SELECT ticker, event_ticker, series_ticker FROM markets").fetchall()
    legs_by_event: dict[str, list[str]] = defaultdict(list)
    series_of_event: dict[str, str] = {}
    for tk, ev, series in rows:
        ev = (ev or "") or tk.rsplit("-", 1)[0]
        legs_by_event[ev].append(tk)
        series_of_event[ev] = series or ""
    modal: dict[str, int] = {}
    by_series: dict[str, Counter] = defaultdict(Counter)
    for ev, legs in legs_by_event.items():
        by_series[series_of_event[ev]][len(legs)] += 1
    for series, counter in by_series.items():
        modal[series] = counter.most_common(1)[0][0]
    incomplete = {ev for ev, legs in legs_by_event.items()
                  if len(legs) != modal.get(series_of_event[ev], len(legs))}
    return dict(legs_by_event), incomplete


def audit_trades_positions(conn: sqlite3.Connection) -> dict:
    """Read-only trades↔signals↔positions correlation audit.

    ``conn`` must be read-only (``db.connect_readonly``); this function
    issues SELECTs only. Resting legs are never reported as filled
    positions: event groups carry both counts and ``REVIEW_ONLY``
    opposing/resting classifications are worded as exposure, not proof
    of an exchange hedge. ``hedge_orders_emitted`` is always 0.
    """
    from .db import OPEN_TRADE_STATUSES

    legs_by_event, incomplete = _load_event_legs(conn)
    signals = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM signals")}
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    ticker_event = {}
    for ev, legs in legs_by_event.items():
        for tk in legs:
            ticker_event[tk] = ev

    per_trade = []
    for t in trades:
        t = dict(t)
        t["event_ticker"] = ticker_event.get(
            str(t.get("ticker") or "").upper(),
            event_ticker_of(t))
        flags = signal_correlation(t, signals.get(t.get("signal_id")))
        per_trade.append({
            "trade_id": t.get("id"),
            "ticker": t.get("ticker"),
            "side": t.get("side"),
            "status": t.get("status"),
            "is_open": t.get("status") in OPEN_TRADE_STATUSES,
            "is_executed_like": (t.get("status") or "").lower()
                                in EXECUTED_LIKE_STATUSES,
            "event_ticker": t["event_ticker"],
            "signal_id": t.get("signal_id"),
            "correlation_flags": flags or ["OK_BET_SIGNAL_MATCH"],
        })

    open_by_event: dict[str, list[dict]] = defaultdict(list)
    for p in per_trade:
        if p["is_open"]:
            open_by_event[p["event_ticker"]].append(p)

    event_groups = []
    for ev, legs_open in sorted(open_by_event.items()):
        if len(legs_open) < 2:
            continue
        legs = legs_by_event.get(ev, [])
        space = outcome_space(legs) if ev not in incomplete else "INCOMPLETE_STORED_LEGS"
        pair_classes = Counter()
        for i in range(len(legs_open)):
            for j in range(i + 1, len(legs_open)):
                pair_classes[classify_pair(legs_open[i], legs_open[j], legs)] += 1
        resting = [p["trade_id"] for p in legs_open if not p["is_executed_like"]]
        executed = [p["trade_id"] for p in legs_open if p["is_executed_like"]]
        event_groups.append({
            "event_ticker": ev,
            "outcome_space": space,
            "open_trade_ids": [p["trade_id"] for p in legs_open],
            "executed_like_trade_ids": executed,
            "resting_trade_ids": resting,
            "pair_classifications": dict(pair_classes),
            "classification": (
                "OPPOSING_EXPOSURE_REVIEW_ONLY"
                if pair_classes.get(DISJOINT) else
                "MULTIPLE_OPEN_LEGS_REVIEW_ONLY"),
            "note": "review only — no order placed, cancelled, offset or hedged by this audit",
        })

    open_flags = [p for p in per_trade if p["is_open"] and p["correlation_flags"]
                  != ["OK_BET_SIGNAL_MATCH"]]
    summary = {
        "trades_total": len(per_trade),
        "trades_open": sum(p["is_open"] for p in per_trade),
        "open_trades_with_correlation_flags": len(open_flags),
        "reject_linked_open": sum("REJECT_LINKED" in p["correlation_flags"]
                                  for p in open_flags),
        "side_mismatch_open": sum("SIDE_MISMATCH_VS_SIGNAL" in p["correlation_flags"]
                                  for p in open_flags),
        "orphan_open": sum("ORPHAN_NO_SIGNAL_ROW" in p["correlation_flags"]
                           for p in open_flags),
        "events_with_multiple_open_legs": len(event_groups),
        "opposing_events_review_only": sum(
            g["classification"] == "OPPOSING_EXPOSURE_REVIEW_ONLY"
            for g in event_groups),
        "incomplete_leg_events": len(incomplete),
        "hedge_orders_emitted": 0,
        "orders_placed": 0,
        "orders_cancelled": 0,
    }
    return {"summary": summary, "per_trade": per_trade,
            "event_groups": event_groups,
            "strict_anomalies": bool(open_flags or event_groups)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 if any open trade is mis-correlated or any "
                         "event carries multiple open legs (report-only default: exit 0)")
    ap.add_argument("--out", default=None, help="also write JSON report here")
    args = ap.parse_args(argv)
    from .db import connect_readonly
    conn = connect_readonly(args.db)
    try:
        report = audit_trades_positions(conn)
    finally:
        conn.close()
    text = json.dumps(report, indent=2, sort_keys=True, default=str)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 1 if (args.strict and report["strict_anomalies"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
