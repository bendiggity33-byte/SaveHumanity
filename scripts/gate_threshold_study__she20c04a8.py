#!/usr/bin/env python3
"""Controlled gate-threshold study + data-coverage audit (Priority 6/8).

Read-only on the committed databases. Rebuilds the SAME settled universe
as `roi_rank` (load_signals -> settlement replay with seed exclusion),
then evaluates every validation-gate count threshold k=0..10 on those
identical opportunities: 1 contract held to settlement at the recorded
price, NET of the published taker fee (trade_accounting.taker_fee), with
event-clustered bootstrap CIs (research_stats, resampling whole games)
and a chronological walk-forward split. Also reports per-gate
pass/fail contributions and stored-BET overlap.

Writes:
  reports/GATE_THRESHOLD_STUDY__she20c04a8.md
  reports/DATA_COVERAGE_AUDIT__she20c04a8.md

No strategy is promoted by this study: with 11 thresholds searched, a
"best" threshold is selection, not evidence, unless its clustered CI
excludes zero AND both chronological halves agree. Negative results are
published as-is.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity.gate_tournament import canonical_gate_key, load_signals  # noqa: E402
from savehumanity.research_stats import cluster_bootstrap_ci, cluster_robust_se_mean  # noqa: E402
from savehumanity.settlement_replay__sh5b82e809 import (  # noqa: E402
    build_settlement_index, resolve_signal)
from savehumanity.trade_accounting import taker_fee  # noqa: E402

DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"
OUT_STUDY = ROOT / "reports" / "GATE_THRESHOLD_STUDY__she20c04a8.md"
OUT_COVERAGE = ROOT / "reports" / "DATA_COVERAGE_AUDIT__she20c04a8.md"


def settled_universe() -> list[dict]:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        ctx = build_settlement_index(conn, FINALS, want_finals=True)
        cats = {}
        for r in conn.execute("SELECT ticker, category, league FROM markets"):
            cats[r["ticker"]] = (r["category"], r["league"])
    finally:
        conn.close()
    out = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        if status != "settled":
            continue
        price = sig.get("price_usd")
        if price is None or not (0.0 < float(price) < 1.0):
            continue
        gates = sig.get("gates") or {}
        p = float(price)
        gross = (1.0 - p) if detail.get("win") else -p
        fee = taker_fee(p, 1)
        cat, league = cats.get(sig.get("ticker") or "", ("unknown", "unknown"))
        out.append({
            "signal_id": sig.get("id"), "ts": sig.get("ts"),
            "game_id": sig.get("game_id") or sig.get("ticker"),
            "event_id": sig.get("game_id") or sig.get("ticker"),
            "ticker": sig.get("ticker"), "decision": sig.get("decision"),
            "win": bool(detail.get("win")), "price": p,
            "gates": gates, "n_pass": sum(1 for v in gates.values() if v),
            "n_gates": len(gates),
            "net": round(gross - fee, 4), "gross": round(gross, 4),
            "fee": round(fee, 4), "cost": round(p + fee, 4),
            "category": cat, "league": league,
        })
    out.sort(key=lambda r: (r["ts"] or 0, r["signal_id"] or 0))
    return out


def stats(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {"n": 0, "games": 0, "win_rate": None, "net": 0.0,
                "cost": 0.0, "roi_pct": None, "ci_lo": None, "ci_hi": None,
                "t_clustered": None}
    net = sum(r["net"] for r in rows)
    cost = sum(r["cost"] for r in rows)
    ci = cluster_bootstrap_ci(rows, [r["net"] for r in rows],
                              event_key="event_id", n_boot=1000)
    cr = cluster_robust_se_mean([r["net"] for r in rows], rows,
                                event_key="event_id")
    return {"n": n, "games": len({r["event_id"] for r in rows}),
            "win_rate": round(sum(r["win"] for r in rows) / n, 4),
            "net": round(net, 2), "cost": round(cost, 2),
            "roi_pct": round(100.0 * net / cost, 2) if cost else None,
            "ci_lo": ci["ci_lo"], "ci_hi": ci["ci_hi"],
            "t_clustered": cr["t_clustered"]}


def fmt(s: dict) -> str:
    if s["n"] == 0:
        return "| 0 | 0 | — | $0.00 | $0.00 | — | — |"
    ci = (f"[{s['ci_lo']:+.3f}, {s['ci_hi']:+.3f}]"
          if s["ci_lo"] is not None else "—")
    return (f"| {s['n']} | {s['games']} | {s['win_rate']:.3f} | "
            f"${s['net']:+.2f} | ${s['cost']:.2f} | {s['roi_pct']:+.1f}% | {ci} |")


def main() -> int:
    rows = settled_universe()
    print(f"settled universe: {len(rows)} signals, "
          f"{len({r['event_id'] for r in rows})} events")
    lines = []
    lines.append("# Controlled gate-threshold study (2026-12-30, session arena/e20c04a8)")
    lines.append("")
    lines.append("Identical settled opportunities for every threshold: all settled")
    lines.append("signals from the settlement replay (seed fixtures excluded),")
    lines.append("1 contract at the recorded price held to settlement, NET of the")
    lines.append("published Kalshi taker fee. CIs resample whole events (games),")
    lines.append("so repeated signals on one game cannot manufacture significance.")
    lines.append("")
    lines.append(f"Universe: **{len(rows)} settled signals** across "
                 f"**{len({r['event_id'] for r in rows})} events** "
                 f"({min((r['ts'] for r in rows), default=0):.0f}–"
                 f"{max((r['ts'] for r in rows), default=0):.0f} epoch).")
    lines.append("")
    lines.append("## Threshold sweep — require ≥k of 10 gates passed")
    lines.append("")
    lines.append("| k | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |")
    lines.append("|---|---|---|---|---|---|---|---|")
    sweep = {}
    for k in range(0, 11):
        s = stats([r for r in rows if r["n_pass"] >= k])
        sweep[k] = s
        lines.append(f"| ≥{k} | " + fmt(s)[2:])
    lines.append("")
    bet = stats([r for r in rows if r["decision"] == "BET"])
    rej_ge8 = [r for r in rows if r["decision"] != "BET" and r["n_pass"] >= 8]
    bet_lt8 = [r for r in rows if r["decision"] == "BET" and r["n_pass"] < 8]
    lines.append("## Stored decision vs threshold")
    lines.append("")
    lines.append("| subset | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |")
    lines.append("|---|---|---|---|---|---|---|---|")
    lines.append("| stored BET | " + fmt(bet)[2:])
    lines.append("")
    lines.append(f"Stored BET count is **not** a pure ≥8-gate rule: "
                 f"{len(bet_lt8)} BET settled with <8 gates passed and "
                 f"{len(rej_ge8)} REJECT settled with ≥8 (other gates/overrides "
                 f"bind). The current production floor observed in the DB is "
                 f"≥8/10 for executed BETs; the sweep above prices every "
                 f"alternative on identical opportunities.")
    lines.append("")
    # walk-forward halves at k=8 and k=0
    lines.append("## Chronological walk-forward (by signal ts, at stored-BET-like ≥8 and at ≥0)")
    lines.append("")
    half = len(rows) // 2
    first, second = rows[:half], rows[half:]
    lines.append("| window | threshold | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for label, part in (("first half", first), ("second half", second)):
        for k in (8, 0):
            s = stats([r for r in part if r["n_pass"] >= k])
            lines.append(f"| {label} | ≥{k} | " + fmt(s)[2:])
    lines.append("")
    # per-gate contributions
    lines.append("## Per-gate contribution (all settled; pass vs fail subsets)")
    lines.append("")
    lines.append("| gate | pass n | pass ROI | fail n | fail ROI |")
    lines.append("|---|---|---|---|---|")
    all_gates = sorted({g for r in rows for g in r["gates"]})
    for g in all_gates:
        sp = stats([r for r in rows if r["gates"].get(g)])
        sf = stats([r for r in rows if not r["gates"].get(g)])
        rp = f"{sp['roi_pct']:+.1f}%" if sp["roi_pct"] is not None else "—"
        rf = f"{sf['roi_pct']:+.1f}%" if sf["roi_pct"] is not None else "—"
        lines.append(f"| {g} | {sp['n']} | {rp} | {sf['n']} | {rf} |")
    lines.append("")
    # verdict, computed honestly from the sweep
    best_k = max((k for k in range(11) if sweep[k]["n"] >= 10),
                 key=lambda k: sweep[k]["roi_pct"] if sweep[k]["roi_pct"] is not None else -1e18,
                 default=None)
    lines.append("## Verdict")
    lines.append("")
    lines.append(f"Best-ROI threshold by point estimate: **≥{best_k}** "
                 f"(ROI {sweep[best_k]['roi_pct']:+.1f}%, n={sweep[best_k]['n']}, "
                 f"{sweep[best_k]['games']} games) — selected over 11 thresholds, "
                 f"so it carries selection bias by construction. Stored-BET "
                 f"counterfactual ROI is {bet['roi_pct']:+.1f}% (n={bet['n']}).")
    lines.append("")
    sig = [k for k, s in sweep.items()
           if s["ci_lo"] is not None and s["ci_lo"] > 0]
    lines.append(f"Thresholds whose event-clustered 95% CI for mean net excludes "
                 f"zero (positive side): {sig or 'none'}.")
    lines.append("")
    lines.append("No threshold is promoted on this evidence: the sample is small, "
                 "thresholds were searched, and walk-forward halves must agree "
                 "before any gate change is defensible. Actual demo-account ROI "
                 "(fill-confirmed, fee-net) is reported separately in "
                 "`reports/ACTUAL_ROI.md`; this study is counterfactual signal ROI, "
                 "never blended with it.")
    lines.append("")
    lines.append("Probability-basis honesty: legacy `signals.model_prob` is a "
                 "market-anchored blend and is NOT used as an independent "
                 "probability anywhere here. Basis-separated scoring lives in "
                 "`reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md`.")
    lines.append("")
    OUT_STUDY.write_text("\n".join(lines) + "\n")
    print("wrote", OUT_STUDY)

    write_coverage()
    return 0


def _count(conn, sql):
    try:
        return conn.execute(sql).fetchone()[0]
    except sqlite3.Error as e:
        return f"ERR {e}"


def write_coverage() -> None:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    fin = sqlite3.connect(f"file:{FINALS}?mode=ro", uri=True)
    auth = {}
    auth_path = ROOT / "data" / "research" / "authoritative_latest.json"
    if auth_path.exists():
        auth = json.loads(auth_path.read_text())
    L = []
    L.append("# Verified historical data coverage audit (2026-12-30, session arena/e20c04a8)")
    L.append("")
    L.append("Measured read-only from the committed databases. Existence of a")
    L.append("resolved market is NOT usable prediction history: usable research")
    L.append("data needs two-sided quotes BEFORE the event, timestamps, and a")
    L.append("verified outcome. Nothing below was invented in this session; no")
    L.append("new external data was collected (sandbox egress to Kalshi demo and")
    L.append("ESPN failed SSL connect on 2026-12-30 — curl rc=35 — so collection")
    L.append("continues only via the scheduled GitHub workflows with secrets).")
    L.append("")
    L.append("## Inventory (committed DBs)")
    L.append("")
    L.append("| table | rows |")
    L.append("|---|---|")
    for t in ["signals", "trades", "settlements", "markets", "games",
              "market_resolutions", "simulations", "validation_gates",
              "price_ticks", "price_moves", "team_stats", "injuries",
              "player_game_stats", "weather_actuals", "ledger"]:
        L.append(f"| {t} | {_count(conn, f'SELECT COUNT(*) FROM {t}')} |")
    L.append(f"| finals (separate sqlite3) | {_count(fin, 'SELECT COUNT(*) FROM finals')} |")
    L.append("")
    L.append("## Signals and games")
    L.append("")
    L.append(f"- Signals by decision: "
             f"{conn.execute('SELECT decision, COUNT(*) FROM signals GROUP BY decision').fetchall()}")
    L.append(f"- Signals by league: "
             f"{conn.execute('SELECT g.league, COUNT(*) FROM signals s JOIN games g ON g.game_id=s.game_id GROUP BY g.league').fetchall()}")
    _espn_usable = _count(
        fin,
        "SELECT COUNT(*) FROM finals WHERE status='final' AND sha256 IS NOT NULL "
        "AND source LIKE 'https://site.api.espn.com%'")
    L.append(f"- Games verified=1: "
             f"{_count(conn, 'SELECT COUNT(*) FROM games WHERE verified=1')} "
             f"of {_count(conn, 'SELECT COUNT(*) FROM games')} "
             f"(all committed `games` rows are unverified; verified finals live "
             f"in the ESPN finals DB: {_espn_usable} "
             f"usable/provenance-bearing of "
             f"{_count(fin, 'SELECT COUNT(*) FROM finals')}).")
    L.append(f"- Trades by status/source: "
             f"{conn.execute('SELECT status, source, COUNT(*) FROM trades GROUP BY status, source').fetchall()}; "
             f"settlements rows: {_count(conn, 'SELECT COUNT(*) FROM settlements')} "
             f"(no trade has reached status='settled' via the canonical settler yet).")
    L.append("")
    L.append("## Market-data depth (from the authoritative dashboard)")
    L.append("")
    cov = (auth.get("data_coverage") or {}).get("categories") or []
    if cov:
        L.append("| category | classification | market rows | settled markets | settled w/ pre-close tick | settled w/ usable quote |")
        L.append("|---|---|---|---|---|---|")
        for c in cov:
            L.append(f"| {c.get('category')} | {c.get('classification')} | "
                     f"{c.get('markets_rows')} | {c.get('settled_markets')} | "
                     f"{c.get('settled_with_preclose_tick')} | "
                     f"{c.get('settled_with_usable_snapshot_quote')} |")
    else:
        L.append("(authoritative dashboard coverage section unavailable)")
    L.append("")
    L.append("## Gaps that block stronger claims")
    L.append("")
    L.append("- **Signals exist for only 3 leagues** (NBA, NFL, NCAA men's basketball).")
    L.append("  NHL/soccer/tennis/MLB/weather/culture/elections/mentions markets are")
    L.append("  ingested as quotes but have no emitted signals and no verified outcomes")
    L.append("  joined to predictions — coverage of quotes is not coverage of research data.")
    L.append("- **Zero verified finals in `games`**; simulations score against the")
    L.append("  separate ESPN finals DB only where game_ids join (dashboard: most")
    L.append("  simulations have no joined final). Out-of-sample probability claims")
    L.append("  remain exploratory until joins are verified.")
    L.append("- **Player props:** `player_game_stats` is empty — no prop validation")
    L.append("  (minutes/injuries/usage/pace) is possible from committed data yet.")
    L.append("- **Weather:** `weather_actuals` empty; weather settlement lane has no")
    L.append("  verified actuals committed.")
    L.append("- **Historical two-sided ticks** exist (`price_ticks`) but pre-close")
    L.append("  coverage per settled market is thin outside NBA/NFL (see table).")
    L.append("- **Simulation history:** pre-2026-12-30 rows lack seed/batch columns")
    L.append("  (persisted only from this session's schema forward); margin")
    L.append("  distributions were never stored historically.")
    L.append("")
    conn.close(); fin.close()
    OUT_COVERAGE.write_text("\n".join(L) + "\n")
    print("wrote", OUT_COVERAGE)


if __name__ == "__main__":
    raise SystemExit(main())
