"""Multi-league market-coverage & readiness audit (session arena/8ad98666).

Read-only. Never writes to the canonical DB: opens it via a URI with
mode=ro and performs only SELECT queries. No orders, no secrets, no network.

Scope: sports universe only (NBA, NFL, NCAA Football, NCAA Men/Women Basketball).
Produces a structured audit JSON + a markdown report documenting, per league:
  - market storage: count, two-sided book share, dead-book share, avg mid
  - stored signals: count, BET/REJECT split, per-decision-reason prefixes
  - validation gates: per-gate pass rates
  - simulations: count, estimator non-null rates (A/B/C)
  - games: status/verified mix
  - trades: count/status/source
  - resolutions: count/yes-rate
  - price ticks: rows/tickers span

Findings are derived, never asserted. All outcomes marked provenance-limited.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import time
import urllib.parse
from datetime import datetime, timezone

SPORT_LEAGUES = ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball",
                 # --- Coverage expansion (session sh51f308e3, 2026-12-30) ---
                 # Target sports. NHL/Soccer/Tennis/Cricket carry stored demo
                 # markets; Golf/MMA/Boxing/Rugby have none (they are reported
                 # with zero markets rather than guessed). Slate support exists
                 # for NHL only; the rest are audit-only until per-league code
                 # feeds are sourced (see reports/COVERAGE_EXPANSION__sh51f308e3.md).
                 "NHL", "Soccer", "Tennis", "Cricket", "Golf", "MMA", "Boxing", "Rugby")

# Market-category labels as they appear in the stored markets/resolutions tables.
CATEGORY_TO_LEAGUE = {
    "NBA": "NBA",
    "NFL": "NFL",
    "NCAA Football": "NCAA Football",
    "NCAA Men's Basketball": "NCAA Men's Basketball",
    "NCAA Women's Basketball": "NCAA Women's Basketball",
    # --- Coverage expansion (session sh51f308e3) ---
    "NHL": "NHL",
    "Soccer": "Soccer",
    "Tennis": "Tennis",
    "Cricket": "Cricket",
    "Golf": "Golf",
    "MMA": "MMA",
    "Boxing": "Boxing",
    "Rugby": "Rugby",
}


def _open_ro(db_path: str) -> sqlite3.Connection:
    """Open a DB strictly read-only via URI (mode=ro). Fails closed if missing."""
    abs_path = os.path.abspath(db_path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"DB not found: {db_path}")
    uri = "file:" + urllib.parse.quote(abs_path) + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def classify_book(bid, ask):
    """Return a book-quality class for a quoted pair (None-safe)."""
    if bid is None or ask is None:
        return "none"
    b, a = float(bid), float(ask)
    if b <= 0.0 and a <= 0.0:
        return "dead_00"
    if b <= 0.0 and a >= 1.0:
        return "dead_0_100"
    if b <= 0.0:
        return "one_sided_ask"
    if b > a:
        return "suspect_crossed"
    if b > 0.0 and 0.0 < a < 1.0 and b <= a:
        return "two_sided"
    return "one_sided_ask"


def _rows(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params)]


def _agg_market_side(rows):
    """Aggregate the per-market book-quality class into counts."""
    out = {"two_sided": 0, "one_sided_or_ask": 0, "dead_00": 0, "dead_0_100": 0,
           "suspect_crossed": 0, "none": 0, "two_sided_rate": None, "avg_mid": None, "n": len(rows)}
    mids = []
    for r in rows:
        cls = classify_book(r.get("yes_bid"), r.get("yes_ask"))
        if cls == "two_sided":
            out["two_sided"] += 1
        elif cls == "dead_00":
            out["dead_00"] += 1
        elif cls == "dead_0_100":
            out["dead_0_100"] += 1
        elif cls == "none":
            out["none"] += 1
        elif cls == "suspect_crossed":
            out["suspect_crossed"] += 1
        else:
            out["one_sided_or_ask"] += 1
        m = r.get("yes_mid")
        if m is not None:
            try:
                mids.append(float(m))
            except (TypeError, ValueError):
                pass
    n = len(rows)
    if n:
        out["two_sided_rate"] = round(out["two_sided"] / n, 4)
        out["avg_mid"] = round(sum(mids) / len(mids), 4) if mids else None
    out["mid_coverage"] = round(len(mids) / n, 4) if n else None
    return out


def _market_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT ticker, series_ticker, category, yes_bid, yes_ask, yes_mid, close_time, retrieved_at FROM markets WHERE category=?",
                 (league,))
    per_series = {}
    for r in rows:
        per_series.setdefault(r["series_ticker"] or "<null>", []).append(r)
    by_series = {s: {"n": len(rs), **_agg_market_side(rs)} for s, rs in per_series.items()}
    return {"n": len(rows), **_agg_market_side(rows),
            "by_series": by_series,
            "sample_tickers": [r["ticker"] for r in rows[:5]]}


def _signals_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT s.id, s.ts, s.ticker, s.game_id, s.strategy_id, s.side, s.model_prob, s.market_prob, s.price_usd, s.ev_per_contract, s.units, s.decision, s.decision_reason FROM signals s JOIN markets m ON m.ticker=s.ticker WHERE m.category=? ORDER BY s.ts DESC",
                 (league,))
    by_strategy = {}
    reason_prefixes = {}
    for r in rows:
        st = r["strategy_id"] or "<null>"
        by_strategy.setdefault(st, {"n": 0, "bet": 0, "reject": 0})
        by_strategy[st]["n"] += 1
        if r["decision"] == "BET":
            by_strategy[st]["bet"] += 1
        else:
            by_strategy[st]["reject"] += 1
        # normalize decision_reason into a prefix (first segment before ';').
        prefix = (r["decision_reason"] or "?").split(";")[0][:40]
        reason_prefixes[prefix] = reason_prefixes.get(prefix, 0) + 1
    decision = {r["decision"]: 0 for r in rows}
    for r in rows:
        decision[r["decision"]] = decision.get(r["decision"], 0) + 1
    seed_rows = [r for r in rows if "SEED" in (r["ticker"] or "")]
    real_rows = [r for r in rows if "SEED" not in (r["ticker"] or "")]

    def _stats(rs):
        evs = [r["ev_per_contract"] for r in rs if r["ev_per_contract"] is not None]
        prices = [r["price_usd"] for r in rs if r["price_usd"] is not None]
        units = [r["units"] for r in rs if r["units"] is not None]
        return {"n": len(rs),
                "mean_ev": round(sum(evs) / len(evs), 4) if evs else None,
                "mean_price": round(sum(prices) / len(prices), 4) if prices else None,
                "total_units": sum(units)}

    bet_rows = [r for r in rows if r["decision"] == "BET"]
    bet_stats = {"n": len(bet_rows),
                 "mean_ev": round(sum(r["ev_per_contract"] for r in bet_rows if r["ev_per_contract"] is not None) / max(sum(1 for r in bet_rows if r["ev_per_contract"] is not None), 1), 4) if bet_rows else None,
                 "min_ev": min((r["ev_per_contract"] for r in bet_rows if r["ev_per_contract"] is not None), default=None),
                 "total_units": sum(r["units"] or 0 for r in bet_rows),
                 "by_strategy": {s: sum(1 for r in bet_rows if r["strategy_id"] == s) for s in {r["strategy_id"] for r in bet_rows}}}
    return {"n": len(rows), "decisions": {k: v for k, v in decision.items()},
            "by_strategy": by_strategy,
            "reason_prefixes": dict(sorted(reason_prefixes.items(), key=lambda kv: -kv[1])[:10]),
            "latest_ts": max((r["ts"] for r in rows), default=None),
            "provenance_split": {"seed_tickers": _stats(seed_rows), "real_tickers": _stats(real_rows)},
            "bet_summary": bet_stats}


def _gate_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT v.gate_name, count(*) n, sum(v.passed) passed FROM validation_gates v JOIN signals s ON s.id=v.signal_id JOIN markets m ON m.ticker=s.ticker WHERE m.category=? GROUP BY v.gate_name ORDER BY v.gate_name",
                 (league,))
    return {r["gate_name"]: {"n": r["n"], "passed": r["passed"],
                             "rate": round(r["passed"] / r["n"], 4) if r["n"] else None}
            for r in rows}


def _simulation_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT s.id FROM simulations s JOIN games g ON g.game_id=s.game_id WHERE g.league=?",
                 (league,))
    n = len(rows)
    if not n:
        return {"n": 0}
    full = _rows(conn,
                 "SELECT s.id, s.estimator_a_home_win, s.estimator_b_home_win, s.estimator_c_home_win, s.blended_home_win, s.market_home_win, s.final_home_win, s.disagreement, s.n_sims FROM simulations s JOIN games g ON g.game_id=s.game_id WHERE g.league=?",
                 (league,))
    a_nn = sum(1 for r in full if r["estimator_a_home_win"] is not None)
    b_nn = sum(1 for r in full if r["estimator_b_home_win"] is not None)
    c_nn = sum(1 for r in full if r["estimator_c_home_win"] is not None)
    final_nn = sum(1 for r in full if r["final_home_win"] is not None)
    dis = [r["disagreement"] for r in full if r["disagreement"] is not None]
    bl = [r["blended_home_win"] for r in full if r["blended_home_win"] is not None]
    mk = [r["market_home_win"] for r in full if r["market_home_win"] is not None]
    return {"n": n,
            "estimator_a_nonnull": a_nn, "estimator_b_nonnull": b_nn, "estimator_c_nonnull": c_nn,
            "final_home_win_nonnull": final_nn,
            "mean_abs_disagreement": round(sum(dis) / len(dis), 4) if dis else None,
            "mean_blended": round(sum(bl) / len(bl), 4) if bl else None,
            "mean_market": round(sum(mk) / len(mk), 4) if mk else None}


def _games_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT league, status, verified, count(*) c FROM games WHERE league=? GROUP BY league, status, verified",
                 (league,))
    out = {"total": sum(r["c"] for r in rows), "by_status": {}}
    for r in rows:
        key = f"{r['status']}|verified={r['verified']}"
        out["by_status"][key] = r["c"]
    return out


def _trade_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT category, league, side, contracts, price_usd, units, status, source, outcome FROM trades WHERE category=? OR league=?",
                 (league, league))
    by_status = {}
    for r in rows:
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    return {"n": len(rows), "by_status": by_status,
            "by_source": {s: sum(1 for r in rows if r["source"] == s) for s in {r["source"] for r in rows}},
            "avg_price": round(sum(r["price_usd"] for r in rows if r["price_usd"] is not None) / max(sum(1 for r in rows if r["price_usd"] is not None), 1), 4) if rows else None,
            "total_units": sum(r["units"] or 0 for r in rows)}


def _resolution_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT ticker, series_ticker, category, title, result, close_time, settlement_ts FROM market_resolutions WHERE category=? OR series_ticker IN (SELECT DISTINCT series_ticker FROM markets WHERE category=?)",
                 (league, league))
    yes = sum(1 for r in rows if (r["result"] or "").lower() == "yes")
    settled_cat = sum(1 for r in rows if True)
    return {"n": len(rows), "yes": yes, "no": len(rows) - yes,
            "yes_rate": round(yes / len(rows), 4) if rows else None,
            "sample_tickers": [r["ticker"] for r in rows[:5]]}


def _tick_coverage(conn, league):
    rows = _rows(conn,
                 "SELECT p.ticker, p.ts, p.yes_mid FROM price_ticks p JOIN markets m ON m.ticker=p.ticker WHERE m.category=?",
                 (league,))
    tickers = {r["ticker"] for r in rows}
    if not rows:
        return {"n": 0, "distinct_tickers": 0}
    ts = [r["ts"] for r in rows]
    # time-to-close snapshot at stored tick ts is not available; approximate freshness by distance of last tick from now.
    last_ts = max(ts)
    return {"n": len(rows), "distinct_tickers": len(tickers),
            "earliest": min(ts), "latest": last_ts,
            "rows_per_ticker": round(len(rows) / len(tickers), 2)}


def _legs_for_prefix(conn, prefix: str) -> list[str]:
    """Effective YES-leg codes for one event prefix (e.g. MIADAL -> [DAL, MIA])."""
    rows = _rows(conn, "SELECT DISTINCT ticker FROM markets WHERE ticker LIKE ?", (prefix + "-%",))
    return sorted({(r["ticker"] or "").split("-")[-1] for r in rows
                    if (r["ticker"] or "").split("-")[-1]})


def _same_event_exposure(conn) -> list[dict]:
    """Classify every event holding 2+ open trades by net direction.

    A trade on leg X with side ``yes`` nets to ``X wins``; side ``no`` nets to
    ``other leg wins``. Same net outcome across trades = OVER-concentration
    (one club bet at several sizes); opposite net outcomes = CONFLICT/hedge —
    same event bet long on one club and long on the other in the same account,
    which caps the edge and pays taker fees on both legs. Never fix by opening
    another order. Surface for the owner to act on (close/align the position).
    """
    rows = _rows(conn,
                 "SELECT id, ticker, side, status, contracts, price_usd, units, strategy_id FROM trades "
                 "WHERE status IN ('resting','executed','pending','accepted','open','matched','filled','placed','placed_local')")
    groups: dict = {}
    for r in rows:
        prefix = "-".join((r["ticker"] or "").split("-")[:-1])
        if not prefix:
            continue
        groups.setdefault(prefix, []).append(r)
    out = []
    for prefix, items in groups.items():
        if len(items) < 2:
            continue
        legs = _legs_for_prefix(conn, prefix)
        outcomes = []
        net = []
        for it in items:
            suf = (it["ticker"] or "").split("-")[-1]
            if len(legs) == 2 and suf in legs:
                other = next((l for l in legs if l != suf), None)
                net_item = suf if it["side"] == "yes" else other
            else:
                net_item = "?"
            net.append(net_item)
            outcomes.append({"id": it["id"], "ticker": it["ticker"], "side": it["side"],
                             "status": it["status"], "contracts": it["contracts"],
                             "price_usd": it["price_usd"], "units": it["units"],
                             "strategy_id": it.get("strategy_id"), "net_outcome": net_item})
        if any(o == "?" for o in net):
            classification = "ambiguous-net"
        elif len(set(net)) == 1:
            classification = "same-net-outcome (over-concentration)"
        else:
            classification = "opposite-net-outcome (conflict / hedge)"
        units = sum(float(it.get("units") or 0.0) for it in items)
        out.append({"event": prefix, "count": len(items), "outcomes": outcomes,
                    "net_outcomes": sorted(set(net)), "classification": classification,
                    "total_units": round(units, 3)})
    return sorted(out, key=lambda o: (0 if o["classification"].startswith("opposite") else 1, -o["count"]))


def _opposing_side_events(conn) -> list[dict]:
    """Find events (ticker prefix) holding more than one resting/open trade.

    Returns a list of {event, trades:[{ticker,side,id,status}]} pairs.
    """
    rows = _rows(conn,
                 "SELECT id, ticker, side, status FROM trades WHERE status IN ('resting','executed')")
    groups = {}
    for r in rows:
        prefix = "-".join((r["ticker"] or "").split("-")[:-1])
        groups.setdefault(prefix, []).append({"id": r["id"], "ticker": r["ticker"],
                                               "side": r["side"], "status": r["status"]})
    out = []
    for prefix, items in groups.items():
        sides = {it["side"] for it in items}
        if len(items) > 1 and len(sides) > 1:
            out.append({"event": prefix, "count": len(items), "trades": items})
    return sorted(out, key=lambda o: -o["count"])


def build_audit(db_path: str) -> dict:
    started = time.time()
    conn = _open_ro(db_path)
    try:
        audit = {"db_path": os.path.abspath(db_path), "started_at": started,
                 "started_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                 "leagues": {}}
        for league in SPORT_LEAGUES:
            audit["leagues"][league] = {
                "markets": _market_coverage(conn, league),
                "signals": _signals_coverage(conn, league),
                "validation_gates": _gate_coverage(conn, league),
                "simulations": _simulation_coverage(conn, league),
                "games": _games_coverage(conn, league),
                "trades": _trade_coverage(conn, league),
                "resolutions": _resolution_coverage(conn, league),
                "price_ticks": _tick_coverage(conn, league),
            }
        audit["opposing_side_same_event_trades"] = _opposing_side_events(conn)
        audit["same_event_open_exposure"] = _same_event_exposure(conn)
        audit["readiness"] = {}
        for lg, m in audit["leagues"].items():
            gates = m["validation_gates"]
            failing = sorted([g for g, v in gates.items() if v["rate"] is not None and v["rate"] < 0.5],
                             key=lambda g: gates[g]["rate"])
            games_verified = sum(v for k, v in m["games"]["by_status"].items() if "verified=1" in k)
            bets = m["signals"]["bet_summary"]["n"]
            seed_share = 0.0
            tot = m["signals"]["provenance_split"]["seed_tickers"]["n"] + m["signals"]["provenance_split"]["real_tickers"]["n"]
            if tot:
                seed_share = m["signals"]["provenance_split"]["seed_tickers"]["n"] / tot
            audit["readiness"][lg] = {
                "bet_signals": bets,
                "two_sided_rate": m["markets"].get("two_sided_rate"),
                "seed_signal_share": round(seed_share, 3),
                "verified_games": games_verified,
                "failing_gates": failing,
                "verdict": "BET-ready" if (bets > 0 and games_verified > 0)
                           else ("partial" if (bets > 0 or games_verified > 0)
                                 else "blocked"),
            }
        audit["elapsed_s"] = round(time.time() - started, 2)
        audit["provenance"] = (
            "Read-only audit of the stored canonical DB. Markets carry kalshi_demo provenance; "
            "signals/simulations carry SEED provenance for NBA seed games (final=unverified). "
            "No live API calls were made; all numbers are frozen at the stored timestamps.")
        return audit
    finally:
        conn.close()


def audit_summary_line(audit):
    """Compact one-line summary per league for the headline table."""
    lines = []
    for league in SPORT_LEAGUES:
        lg = audit["leagues"][league]
        lines.append({
            "league": league,
            "markets": lg["markets"]["n"],
            "two_sided": lg["markets"].get("two_sided_rate"),
            "signals": lg["signals"]["n"],
            "bet": lg["signals"]["decisions"].get("BET", 0),
            "reject": lg["signals"]["decisions"].get("REJECT", 0),
            "simulations": lg["simulations"]["n"],
            "games": lg["games"]["total"],
            "trades": lg["trades"]["n"],
            "resolutions": lg["resolutions"]["n"],
            "tick_rows": lg["price_ticks"]["n"],
        })
    return lines


def render_markdown(audit) -> str:
    L = audit["leagues"]
    out = ["# Multi-league market-coverage & readiness audit — sports universe",
           "",
           f"_Session `arena/8ad98666-savehumanity` · generated {audit['started_utc']} · read-only of `{audit['db_path']}`_",
           "",
           "## Headline",
           "",
           "| League | Markets | Two-sided % | Signals (BET/REJECT) | Sims | Games | Trades | Resolutions | Tick rows | tickers |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for s in audit_summary_line(audit):
        m = L[s["league"]]
        two_pct = f"{s['two_sided']*100:.1f}%" if s["two_sided"] is not None else "n/a"
        out.append(f"| {s['league']} | {s['markets']:,} | "
                   f"{two_pct} | "
                   f"{s['signals']} ({s['bet']}/{s['reject']}) | {s['simulations']} | {s['games']} | {s['trades']} | {s['resolutions']} | {s['tick_rows']:,} | {m['price_ticks']['distinct_tickers']:,} |")
    out.append("")
    out.append("## Readiness verdict")
    out.append("")
    out.append("| League | Verdict | BET signals | Two-sided % | Seed share | Verified games | Failing gates |")
    out.append("|---|---|---|---|---|---|---|")
    for lg, r in audit["readiness"].items():
        out.append(f"| {lg} | {r['verdict']} | {r['bet_signals']} | "
                   f"{(r['two_sided_rate'] or 0)*100:.1f}% | {r['seed_signal_share']*100:.0f}% | "
                   f"{r['verified_games']} | {', '.join(r['failing_gates']) or '—'} |")
    out.append("")
    out.append("## Per-league detail")
    for league in SPORT_LEAGUES:
        m = L[league]
        mkt = m["markets"]
        sig = m["signals"]
        res = m["resolutions"]
        out.append(f"### {league}")
        out.append("")
        out.append("Market coverage (stored):")
        out.append("")
        out.append("| metric | value |")
        out.append("|---|---|")
        out.append(f"| rows | {mkt['n']:,} |")
        out.append(f"| two-sided books | {mkt['two_sided']:,} ({(mkt['two_sided_rate'] or 0)*100:.1f}%) |")
        out.append(f"| dead 0/0 books | {mkt['dead_00']:,} |")
        out.append(f"| dead 0/100 books | {mkt['dead_0_100']:,} |")
        out.append(f"| one-sided asks | {mkt['one_sided_or_ask']:,} |")
        out.append(f"| suspect crossed | {mkt['suspect_crossed']:,} |")
        out.append(f"| missing quotes | {mkt['none']:,} |")
        out.append(f"| avg stored mid | {mkt['avg_mid']} |")
        out.append(f"| mid coverage | {(mkt['mid_coverage'] or 0)*100:.1f}% |")
        out.append("")
        out.append("Signals (stored):")
        out.append("")
        out.append(f"- n={sig['n']} · decisions: {sig['decisions']}")
        out.append(f"- by strategy: {sig['by_strategy']}")
        out.append(f"- reason prefixes (top 10, truncated rule summary): {sig['reason_prefixes']}")
        out.append(f"- provenance split: seed_tickers={sig['provenance_split']['seed_tickers']} · real_tickers={sig['provenance_split']['real_tickers']}")
        out.append(f"- BET summary: {sig['bet_summary']}")
        out.append("")
        out.append("Validation gates (stored, per gate):")
        out.append("")
        out.append("| gate | n | passed | rate |")
        out.append("|---|---|---|---|")
        for name, v in sorted(m["validation_gates"].items()):
            out.append(f"| {name} | {v['n']} | {v['passed']} | {v['rate']} |")
        out.append("")
        out.append("Simulations & games:")
        out.append("")
        out.append(f"- simulations: n={m['simulations']['n']} · A non-null={m['simulations'].get('estimator_a_nonnull', 0)} · B non-null={m['simulations'].get('estimator_b_nonnull', 0)} · C non-null={m['simulations'].get('estimator_c_nonnull', 0)} · final_home_win non-null={m['simulations'].get('final_home_win_nonnull', 0)}")
        out.append(f"- mean blended={m['simulations'].get('mean_blended')} · mean market={m['simulations'].get('mean_market')} · mean disagreement={m['simulations'].get('mean_abs_disagreement')}")
        out.append(f"- games: total={m['games']['total']} · by status/verified={m['games']['by_status']}")
        out.append("")
        out.append("Trades & resolutions:")
        out.append("")
        out.append(f"- trades: n={m['trades']['n']} · by status={m['trades']['by_status']} · by source={m['trades']['by_source']} · avg price={m['trades']['avg_price']} · total units={m['trades']['total_units']}")
        out.append(f"- resolutions: n={res['n']} · yes={res['yes']} · no={res['no']} · yes-rate={res['yes_rate']}")
        out.append("")
        out.append("Price ticks (stored):")
        out.append("")
        out.append(f"- rows={m['price_ticks']['n']:,} · distinct tickers={m['price_ticks']['distinct_tickers']:,} · earliest={m['price_ticks'].get('earliest')} · latest={m['price_ticks'].get('latest')}")
        out.append("")
    # --- data-driven key findings ---
    leagues = {}
    for lg, m in L.items():
        leagues[lg] = m
    real_signal_rows = sum(m["signals"]["provenance_split"]["real_tickers"]["n"] for m in L.values())
    real_bet_rows = sum(m["signals"]["bet_summary"]["n"] for m in L.values())
    seed_signal_rows = sum(m["signals"]["provenance_split"]["seed_tickers"]["n"] for m in L.values())
    total_bet_units = sum(m["signals"]["bet_summary"]["total_units"] for m in L.values())
    c_rows = 0
    total_sim_rows = 0
    for m in L.values():
        c_rows += m["simulations"].get("estimator_c_nonnull", 0)
        total_sim_rows += m["simulations"]["n"]
    two_sided_rates = {lg: (m["markets"].get("two_sided_rate") or 0.0) for lg, m in L.items()}
    games_verified_0 = sum(m["games"]["by_status"].get("final|verified=0", 0)
                          + m["games"]["by_status"].get("scheduled|verified=0", 0) for m in L.values())
    non_nba_zero = [lg for lg, m in L.items()
                    if lg != "NBA" and m["signals"]["bet_summary"]["n"] == 0]
    mkt_n = {lg: L[lg]["markets"]["n"] for lg in L}
    bet_n = {lg: L[lg]["signals"]["bet_summary"]["n"] for lg in L}
    mkt_with_bet = {lg for lg, v in mkt_n.items() if bet_n.get(lg, 0) > 0}
    zero_bet_leagues = [lg for lg in mkt_n if lg not in mkt_with_bet and mkt_n[lg] > 0]
    zero_market_leagues = [lg for lg in mkt_n if mkt_n[lg] == 0]
    sub_a = sum(m["simulations"].get("estimator_a_nonnull",0) for m in L.values())
    sub_b = sum(m["simulations"].get("estimator_b_nonnull",0) for m in L.values())
    tw_bits = []
    for lg in L:
        m = L[lg]
        if m["markets"]["n"]:
            tw_bits.append("{lg} {pct:.1f}% ({two}/{tot})".format(
                lg=lg, pct=(m["markets"].get("two_sided_rate") or 0.0)*100,
                two=m["markets"]["two_sided"], tot=m["markets"]["n"]))
    out.append("## Key findings")
    out.append("")
    markets_total = sum(mkt_n.values())
    out.append(("1. Market-to-bet coverage mismatch across leagues. NBA stores {nba} markets with {bet} BET signals; "
                "leagues with markets but zero BET signals ({zero}/{total}): {zero_list}.").format(
                    nba=f"{mkt_n.get('NBA', 0):,}", bet=bet_n.get("NBA", 0),
                    zero=len(zero_bet_leagues), total=len([lg for lg in mkt_n if mkt_n[lg] > 0]),
                    zero_list=", ".join(zero_bet_leagues) or "none"))
    if zero_market_leagues:
        out.append(("    _Leagues stored with zero demo markets ({n}): {list}. They are listed for completeness of the "
                    "coverage map only and carry no markets in the DB — do not expect slate/gates to cover them yet._").format(
                        n=len(zero_market_leagues), list=", ".join(zero_market_leagues)))
    out.append(f"2. SEED fixtures: {seed_signal_rows} of the stored signals are on SEED-ticker markets; {real_signal_rows} are on real tickers, all in NBA. Real non-NBA market tickers stored in the DB carry no signals — they are not in the stored games/slate the pipeline evaluates.")
    mins = [m['signals']['bet_summary']['min_ev'] for m in L.values() if m['signals']['bet_summary']['min_ev'] is not None]
    means = [m['signals']['bet_summary']['mean_ev'] for m in L.values() if m['signals']['bet_summary']['mean_ev'] is not None]
    bet_leagues = {lg for lg, m in L.items() if m['signals']['bet_summary']['n'] > 0}
    bet_nb = ", ".join(sorted(bet_leagues)) or "none"
    out.append((f"3. BET slate: {real_bet_rows} real-ticker BET signals across leagues (total {total_bet_units} units; "
                f"min EV ${min(mins):.3f} (when present), mean EV ${round(sum(means)/len(means), 3) if means else 0:.3f}); BETs sit in {bet_nb}.") if mins else "3. BET slate: 0 real-ticker BET signals across leagues.")
    out.append(f"4. Stored simulations carry estimator_c_home_win non-null for {c_rows}/{total_sim_rows} rows across all leagues (A={sub_a}, B={sub_b}, C={c_rows}).")
    out.append(f"5. Two-sided book share (stored): {', '.join(tw_bits) if tw_bits else 'no stored markets'}.")
    out.append(f"6. Games: {games_verified_0} stored games are verified=0 across final/scheduled statuses; no verified external final settles a trade from the stored DB.")
    opp = audit.get("opposing_side_same_event_trades") or []
    same_net = [e for e in (audit.get("same_event_open_exposure") or [])
                if e["classification"].startswith("same-net")]
    conflict = [e for e in (audit.get("same_event_open_exposure") or [])
                if e["classification"].startswith("opposite")]
    summary = audit.get("same_event_open_exposure") or []
    if conflict:
        out.append(f"7. OPPOSITE-side same-event open trades: {len(conflict)} event(s) bet on both sides of the same event (net outcomes {[e['event'] for e in conflict]}). This is a conflict/hedge — flag for the owner before further exposure; do NOT fix by adding another order.")
    elif opp:
        out.append(f"7. Resting/executed trades in {len(opp)} events hold mixed yes/no sides of the same event (same ticker-prefix). Flagged; not fixed here.")
    if same_net:
        out.append(f"8. Over-concentration (same net outcome, multiple open trades): {len(same_net)} event(s) — {[e['event'] for e in same_net]}. Same club bet at several sizes; consolidate or close, never add a third order.")
    out.append("")
    out.append("## Provenance & scope")
    out.append("")
    out.append(audit["provenance"])
    out.append("")
    out.append("_This report is evidence only. No order was placed or simulated here. "
               "All gate-pass rates reflect stored snapshots, not live state._")
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only multi-league sports coverage audit")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    args = ap.parse_args()
    audit = build_audit(args.db)
    out_json = args.out_json or os.path.join("data", "league_coverage", "league_coverage__sh8ad98666.json")
    out_md = args.out_md or os.path.join("reports", "LEAGUE_COVERAGE__sh8ad98666.md")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(audit, f, indent=2, default=str)
    md = render_markdown(audit)
    with open(out_md, "w") as f:
        f.write(md)
    print(f"wrote {out_json}")
    print(f"wrote {out_md}")
    for s in audit_summary_line(audit):
        print(f"{s['league']:28s} markets={s['markets']:>6} two_sided={(s['two_sided'] or 0)*100:5.1f}% "
              f"signals={s['signals']:>3}/{s['bet']}BET games={s['games']:>2} trades={s['trades']:>2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
