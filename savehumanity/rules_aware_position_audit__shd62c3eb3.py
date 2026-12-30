"""Rules-aware trades<->positions correlation audit (session shd62c3eb3).

RESEARCH-ONLY. This module never places, cancels, offsets, or hedges an
order and imports no Kalshi client. It exists because parallel agents share
one demo account and one DB, and the owner rules are strict:

1. **Every trade must have a correlating position.** An open trade row is
   CORRELATING only when it traces to a signal that (a) exists, (b) decided
   BET, (c) is on the same ticker, and (d) is on the same side — and the
   order was actually sent (``settlement.was_order_sent``). Trades hanging
   off REJECT signals, side-flipped vs their signal, signal-less, or never
   sent are defects to flag for a human (issue #389), never to "fix" by
   trading around them.

2. **Do not hedge positions to reduce risk.** Whether two open trades on
   one event hedge each other cannot be read off tickers alone: in a
   two-way event NO-on-DAL is the *same* bet as YES-on-MIA, while in a
   three-way soccer event NO-on-Home pays on draw OR away. So this audit
   derives the event's FULL outcome universe from ALL of its market rows
   (binary pair / three-way with a draw leg / multi-outcome field), then
   compares payoff sets: YES-X = {X}, NO-X = universe \\ {X}.

   - identical payoff sets  -> SAME_DIRECTION
     (a stack of the same bet — still blocks new exposure, but it is NOT
     a hedge and must never be "netted off" by an opposing order)
   - disjoint payoff sets   -> OPPOSING_EXPOSURE
     (true hedge / both-sides exposure — flag for owner disposition;
     the remedy is exit-or-settle of the existing position, never a
     new offsetting order from this code)
   - overlapping, neither equal nor disjoint -> PARTIAL_OVERLAP_REVIEW
   - universe not derivable -> UNRESOLVED (fail closed: unknown event
     structure blocks new exposure exactly like a known conflict)

This classification intentionally differs from PR #394's
``position_audit.py``, which labels ANY multi-leg event HEDGED_EVENT
(mislabeling same-direction complements such as trade 12 YES-MIA +
trade 18 NO-DAL) and misses a same-ticker YES+NO pair entirely (one
ticker => not "multiple legs"). The integrator should adopt payoff-set
classification for the canonical audit; see
``sh_d62c3eb3/SPORT_EXPANSION_REVIEW__shd62c3eb3.md``.

Coverage audit: per expansion sport (NHL, soccer, tennis, golf, MMA,
cricket, boxing, rugby) counts stored markets (by category AND by
evidenced series prefix, since stored categories lag the config remap),
resolutions, games, team_stats, signals and open trades — all read-only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import urllib.parse
from pathlib import Path

from .db import OPEN_TRADE_STATUSES, open_status_sql
from .settlement import was_order_sent

DRAW_OUTCOMES = frozenset({"DRAW", "TIE"})
DRAW_SUFFIXES = DRAW_OUTCOMES  # ticker legs end in -TIE / -DRAW


def _norm_outcome(value) -> str | None:
    if value is None:
        return None
    s = " ".join(str(value).strip().split())
    if not s:
        return None
    if s.upper() in DRAW_OUTCOMES:
        return "DRAW"
    return s


def _norm_side(value) -> str | None:
    s = str(value or "").strip().lower()
    return s if s in ("yes", "no") else None


def derive_event_key(ticker: str | None, event_ticker: str | None = None) -> str | None:
    """Event identity: stored event_ticker, else ticker minus last segment."""
    if event_ticker:
        return str(event_ticker)
    if not ticker:
        return None
    t = str(ticker)
    return t.rsplit("-", 1)[0] if "-" in t else t


def leg_outcome(market: dict) -> str | None:
    """Participant outcome a YES buys, from side_team / ticker suffix / title."""
    side_team = _norm_outcome(market.get("side_team"))
    if side_team:
        return side_team
    ticker = str(market.get("ticker") or "")
    suffix = ticker.rsplit("-", 1)[-1].upper() if "-" in ticker else ""
    if suffix in DRAW_SUFFIXES:
        return "DRAW"
    title = str(market.get("title") or "")
    low = title.lower()
    if "tie is the result" in low or title.strip().lower().startswith("draw"):
        return "DRAW"
    for sep in (" wins", " win"):
        if sep in low:
            who = title[: low.index(sep)].strip()
            # Title may be "<Team> wins ..." — keep the participant text.
            return _norm_outcome(who.split(" vs ")[-1]) if who else None
    return None


def event_markets(conn, event_key: str) -> list[dict]:
    rows = conn.execute(
        "SELECT ticker,event_ticker,series_ticker,title,category,league,"
        "side_team,market_kind FROM markets WHERE event_ticker=?", (event_key,)).fetchall()
    return [dict(r) for r in rows]


def event_universe(conn, event_key: str) -> dict:
    """Derive {'structure', 'outcomes', 'legs'} for one event. Fail-closed:
    any leg whose outcome cannot be named makes the universe UNRESOLVED,
    because NO-X payoff = universe \\ {X} is only as good as the universe."""
    legs = event_markets(conn, event_key)
    if not legs:
        return {"structure": "UNKNOWN_NO_MARKET_ROWS", "outcomes": [], "legs": []}
    outcomes: dict[str, str] = {}
    unknown_legs = []
    for leg in legs:
        o = leg_outcome(leg)
        if o is None:
            unknown_legs.append(leg["ticker"])
        else:
            outcomes.setdefault(o.upper(), o)
    if unknown_legs:
        return {"structure": "UNRESOLVED_UNKNOWN_LEG", "outcomes": [],
                "legs": legs, "unknown_legs": unknown_legs}
    outs = sorted(outcomes.values(), key=str.upper)
    if len(outs) == 2:
        structure = "BINARY_PAIR"
    elif len(outs) == 3 and "DRAW" in outcomes:
        structure = "THREE_WAY_DRAW"
    elif len(outs) > 3 or (len(outs) == 3):
        structure = "MULTI_OUTCOME_FIELD"
    else:
        # A single named outcome for the whole event: the complementary
        # legs are missing from stored markets, so the universe (and every
        # NO payoff) is unknowable from DB evidence alone.
        return {"structure": "UNRESOLVED_INCOMPLETE_EVENT", "outcomes": [],
                "legs": legs}
    return {"structure": structure, "outcomes": outs, "legs": legs}


def payoff_set(universe: dict, market: dict | None, side: str | None) -> set[str] | None:
    """Payoff outcome set (upper-cased) for YES/NO on one leg, or None when
    the universe or the leg outcome is unknown (fail closed)."""
    if market is None or not universe.get("outcomes"):
        return None
    o = leg_outcome(market)
    out_set = {x.upper() for x in universe["outcomes"]}
    if o is None or o.upper() not in out_set:
        return None
    s = _norm_side(side)
    if s == "yes":
        return {o.upper()}
    if s == "no":
        return out_set - {o.upper()}
    return None


def relate_payoffs(p1: set[str] | None, p2: set[str] | None) -> str:
    if p1 is None or p2 is None:
        return "UNRESOLVED"
    if p1 == p2:
        return "SAME_DIRECTION"
    if p1.isdisjoint(p2):
        return "OPPOSING_EXPOSURE"
    return "PARTIAL_OVERLAP_REVIEW"


def open_trades(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT t.* FROM trades t WHERE " + open_status_sql("t.status"),
        OPEN_TRADE_STATUSES).fetchall()
    return [dict(r) for r in rows]


def classify_trade(trade: dict, signal: dict | None) -> dict:
    """Signal-correlation verdict for one trade. CORRELATING requires an
    existing BET signal on the same ticker and side, and a sent order."""
    flags: list[str] = []
    if signal is None:
        flags.append("NO_SIGNAL")
    else:
        if str(signal.get("decision") or "").upper() != "BET":
            flags.append("REJECT_LINKED")
        if _norm_side(signal.get("side")) != _norm_side(trade.get("side")):
            flags.append("SIDE_FLIP")
        if signal.get("ticker") and trade.get("ticker") \
                and signal["ticker"] != trade["ticker"]:
            flags.append("TICKER_MISMATCH")
    if not was_order_sent(trade):
        flags.append("UNSENT_ORDER")
    return {"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
            "side": trade.get("side"), "status": trade.get("status"),
            "strategy_id": trade.get("strategy_id"),
            "signal_id": trade.get("signal_id"),
            "correlating": not flags, "flags": flags}


def audit_trades_positions(conn) -> dict:
    """Full read-only audit: correlation flags per open trade + pairwise
    payoff relations per event. Never writes; never emits orders."""
    trades = open_trades(conn)
    markets = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker,event_ticker,series_ticker,title,side_team,market_kind FROM markets")}
    signals = {r["id"]: dict(r) for r in conn.execute(
        "SELECT id,ticker,side,decision,strategy_id FROM signals")} \
        if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='signals'").fetchone() else {}

    classified = [classify_trade(t, signals.get(t.get("signal_id"))) for t in trades]

    by_event: dict[str, list[dict]] = {}
    for t in trades:
        m = markets.get(t.get("ticker") or "")
        key = derive_event_key(t.get("ticker"), m.get("event_ticker") if m else None)
        if key:
            by_event.setdefault(key, []).append(t)

    event_reports = []
    conflicts = {"OPPOSING_EXPOSURE": 0, "PARTIAL_OVERLAP_REVIEW": 0,
                 "UNRESOLVED": 0, "SAME_DIRECTION": 0}
    for event_key in sorted(by_event):
        group = by_event[event_key]
        universe = event_universe(conn, event_key)
        legs = []
        for t in group:
            legs.append({"trade_id": t.get("id"), "ticker": t.get("ticker"),
                         "side": t.get("side"), "contracts": t.get("contracts"),
                         "strategy_id": t.get("strategy_id"),
                         "payoff": sorted(payoff_set(universe, markets.get(t.get("ticker") or ""), t.get("side")) or []) or None})
        pair_relations = []
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                pi = payoff_set(universe, markets.get(group[i].get("ticker") or ""), group[i].get("side"))
                pj = payoff_set(universe, markets.get(group[j].get("ticker") or ""), group[j].get("side"))
                rel = relate_payoffs(pi, pj)
                conflicts[rel] += 1
                pair_relations.append({"trade_ids": [group[i].get("id"), group[j].get("id")],
                                       "relation": rel})
        event_reports.append({
            "event_ticker": event_key, "structure": universe["structure"],
            "outcomes": universe["outcomes"], "trade_ids": [t.get("id") for t in group],
            "legs": legs, "pair_relations": pair_relations})
    flag_counts: dict[str, int] = {}
    for c in classified:
        for f in c["flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1
    critical = (conflicts["OPPOSING_EXPOSURE"] > 0
                or any(c["flags"] for c in classified))
    return {"open_trades": len(trades), "events_with_open_positions": len(by_event),
            "trades": classified, "flag_counts": flag_counts,
            "pair_relation_counts": conflicts, "events": event_reports,
            "critical_findings": bool(critical),
            "hedge_orders_emitted": 0,
            "action": "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"}


def can_open_exposure(conn, ticker: str | None, side: str | None = "yes") -> dict:
    """Fail-closed pre-trade guard embodying both owner rules: a new leg may
    open ONLY when the event universe is derivable AND no open trade exists
    on the event (any leg/side/strategy). Same-direction stacking is also
    blocked here — correlation is reported by the audit, but the guard
    never lets a second ticket onto a held event. Returns a decision dict;
    placing the order remains the caller's gated pipeline's job."""
    row = conn.execute("SELECT event_ticker FROM markets WHERE ticker=?",
                       (ticker,)).fetchone()
    event_key = derive_event_key(ticker, row[0] if row else None)
    if not event_key:
        return {"can_open": False, "event_ticker": None,
                "reason": "no event identity derivable for ticker (fail closed)"}
    universe = event_universe(conn, event_key)
    if universe["structure"].startswith("UNRESOLVED") or universe["structure"].startswith("UNKNOWN"):
        return {"can_open": False, "event_ticker": event_key,
                "structure": universe["structure"],
                "reason": "event outcome universe not derivable from stored markets (fail closed)"}
    existing = [t for t in open_trades(conn)
                if derive_event_key(t.get("ticker")) == event_key
                or _stored_event_key(conn, t.get("ticker")) == event_key]
    if existing:
        return {"can_open": False, "event_ticker": event_key,
                "structure": universe["structure"], "outcomes": universe["outcomes"],
                "blocking_trade_ids": [t.get("id") for t in existing],
                "reason": "open position already held on this event (no stacking, no hedging)"}
    return {"can_open": True, "event_ticker": event_key,
            "structure": universe["structure"], "outcomes": universe["outcomes"],
            "reason": "derivable event universe and no open position on the event"}


def _stored_event_key(conn, ticker) -> str | None:
    if not ticker:
        return None
    r = conn.execute("SELECT event_ticker FROM markets WHERE ticker=?", (ticker,)).fetchone()
    return r[0] if r else None


# --------------------------------------------------------------------------
# Coverage audit (read-only)
# --------------------------------------------------------------------------
EXPANSION_SPORTS = {
    "NHL": {"categories": ("NHL",), "series": ("KXNHLGAME", "KXNHL")},
    "Soccer": {"categories": ("Soccer",), "series": ("KXBUNDESLIGAGAME", "KXSERIEAGAME", "KXLALIGAGAME", "KXSCOTTISHPREMGAME", "KXUAEPLGAME")},
    "Tennis": {"categories": ("Tennis",), "series": ("KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH")},
    "Golf": {"categories": ("Golf",), "series": ("KXPGATOUR",)},
    "MMA": {"categories": ("MMA",), "series": ("KXUFC", "KXMMA")},
    "Cricket": {"categories": ("Cricket",), "series": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH")},
    "Boxing": {"categories": ("Boxing",), "series": ("KXBOXING",)},
    "Rugby": {"categories": ("Rugby",), "series": ("KXPREMMATCH",)},
}


def _count(conn, sql, params=()) -> int:
    try:
        return int(conn.execute(sql, params).fetchone()[0])
    except sqlite3.Error:
        return 0


def coverage_audit(conn) -> dict:
    out = {}
    for sport, spec in EXPANSION_SPORTS.items():
        cats = ",".join("?" * len(spec["categories"]))
        by_cat = _count(conn, f"SELECT count(*) FROM markets WHERE category IN ({cats})",
                        spec["categories"])
        series_counts = {}
        for s in spec["series"]:
            n = _count(conn, "SELECT count(*) FROM markets WHERE series_ticker=?", (s,))
            if n:
                series_counts[s] = n
        markets_n = max(by_cat, sum(series_counts.values()))
        games_n = _count(conn, "SELECT count(*) FROM games WHERE league=?", (sport,))
        team_stats_n = _count(conn, "SELECT count(*) FROM team_stats WHERE league=?", (sport,))
        if sport == "Soccer":
            games_n = _count(conn, "SELECT count(*) FROM games WHERE league LIKE '%Soccer%' OR league IN ('Premier League','Bundesliga','Serie A','La Liga','Scottish Premiership')")
            team_stats_n = _count(conn, "SELECT count(*) FROM team_stats WHERE league LIKE '%Soccer%' OR league IN ('Premier League','Bundesliga','Serie A','La Liga','Scottish Premiership')")
        if markets_n == 0:
            status = "NO_EVIDENCED_MARKETS"
        elif games_n == 0 and team_stats_n == 0:
            status = "MARKETS_ONLY_NO_MODEL_INPUTS"
        else:
            status = "MARKETS_WITH_MODEL_INPUTS"
        out[sport] = {"markets_by_category": by_cat, "markets_by_series": series_counts,
                      "markets": markets_n, "games": games_n, "team_stats": team_stats_n,
                      "status": status}
    return out


def open_read_only(db_path: str) -> sqlite3.Connection:
    abs_path = os.path.abspath(db_path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"DB not found: {db_path}")
    conn = sqlite3.connect("file:" + urllib.parse.quote(abs_path) + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def db_sha256(db_path: str) -> str:
    h = hashlib.sha256()
    with open(db_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(
        "Read-only rules-aware audit: trade<->signal correlation, payoff-set "
        "hedge classification, and 8-sport coverage. Exit 1 on critical findings."))
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", default=None, help="optional output JSON path")
    args = ap.parse_args(argv)
    before = db_sha256(args.db) if os.path.exists(args.db) else None
    conn = open_read_only(args.db)
    try:
        report = {"coverage": coverage_audit(conn),
                  "positions": audit_trades_positions(conn)}
    finally:
        conn.close()
    after = db_sha256(args.db) if os.path.exists(args.db) else None
    report["db_sha256_before"] = before
    report["db_sha256_after"] = after
    report["db_unchanged"] = (before == after)
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    pos = report["positions"]
    print(f"open_trades={pos['open_trades']} events={pos['events_with_open_positions']} "
          f"flags={pos['flag_counts']} pairs={pos['pair_relation_counts']} "
          f"critical={pos['critical_findings']} db_unchanged={report['db_unchanged']}")
    for sport, c in report["coverage"].items():
        print(f"  {sport:8s} markets={c['markets']:>6} games={c['games']} "
              f"team_stats={c['team_stats']} -> {c['status']}")
    return 1 if pos["critical_findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
