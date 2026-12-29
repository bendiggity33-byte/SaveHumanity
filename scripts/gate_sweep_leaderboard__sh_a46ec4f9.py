#!/usr/bin/env python3
"""
Systematic Validation-Gate Sweep & Multi-Strategy Leaderboard (session sh_a46ec4f9).

Reads data/savehumanity.db strictly READ-ONLY (mode=ro) and produces:
  - data/gate_sweep_leaderboard__sh_a46ec4f9.json
  - reports/GATE_SWEEP_LEADERBOARD__sh_a46ec4f9.md

Pure Python stdlib (no external dependencies). Deterministic and auditable.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import sqlite3
import statistics
from collections import Counter, defaultdict
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "data" / "savehumanity.db"
OUT_JSON = REPO_ROOT / "data" / "gate_sweep_leaderboard__sh_a46ec4f9.json"
OUT_MD = REPO_ROOT / "reports" / "GATE_SWEEP_LEADERBOARD__sh_a46ec4f9.md"

HARD_GATE_SETS: dict[str, tuple[str, ...]] = {
    "none": (),
    "provenance_only": ("PROVENANCE",),
    "prov_edge": ("PROVENANCE", "EDGE_EV"),
    "prov_risk_fresh": ("PROVENANCE", "RISK_LIMITS", "FRESHNESS"),
    "prov_risk_liq_fresh": ("PROVENANCE", "RISK_LIMITS", "LIQUIDITY", "FRESHNESS"),
}

EV_THRESHOLDS = (0.00, 0.02, 0.05, 0.10, 0.15)


def wilson_ci_95(successes: int, n: int) -> tuple[float, float]:
    """Return 95% Wilson score confidence interval (low, high) for a proportion."""
    if n <= 0:
        return (0.0, 0.0)
    z = 1.959963984540054
    p = successes / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def safe_mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def safe_std(vals: list[float]) -> float:
    return statistics.stdev(vals) if len(vals) >= 2 else 0.0


def t_stat(vals: list[float]) -> float:
    if len(vals) < 2:
        return 0.0
    sd = safe_std(vals)
    if sd == 0.0:
        return 0.0
    return safe_mean(vals) / (sd / math.sqrt(len(vals)))


def max_drawdown(pnl_series: list[float]) -> float:
    peak = 0.0
    cum = 0.0
    mdd = 0.0
    for x in pnl_series:
        cum += x
        if cum > peak:
            peak = cum
        dd = peak - cum
        if dd > mdd:
            mdd = dd
    return mdd


def open_readonly(db_path: pathlib.Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def run_analysis(db_path: pathlib.Path = DB_PATH) -> dict[str, Any]:
    conn = open_readonly(db_path)
    cur = conn.cursor()

    # 1. Load table counts
    tables = [
        r[0]
        for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    ]
    table_counts = {
        t: int(cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]) for t in tables
    }

    # 2. Load signals + gates
    signals = [dict(r) for r in cur.execute("SELECT * FROM signals ORDER BY id").fetchall()]
    gates_rows = [
        dict(r) for r in cur.execute("SELECT * FROM validation_gates ORDER BY signal_id, id").fetchall()
    ]
    gates_by_sig: dict[int, dict[str, bool]] = defaultdict(dict)
    gate_stats: dict[str, Counter[str]] = defaultdict(Counter)
    for g in gates_rows:
        passed = bool(g["passed"])
        gname = str(g["gate_name"])
        gates_by_sig[int(g["signal_id"])][gname] = passed
        gate_stats[gname]["pass" if passed else "fail"] += 1

    # Enrich signals with gate counts
    for s in signals:
        gmap = gates_by_sig.get(int(s["id"]), {})
        s["gates"] = gmap
        s["gates_passed"] = sum(1 for v in gmap.values() if v)
        s["gates_total"] = len(gmap)

    # 3. Load trades
    trades = [dict(r) for r in cur.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    trades_by_strategy: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in trades:
        trades_by_strategy[str(t["strategy_id"])].append(t)

    # 4. Strategy leaderboard
    sigs_by_strat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in signals:
        sigs_by_strat[str(s["strategy_id"])].append(s)

    leaderboard: list[dict[str, Any]] = []
    for strat_id, s_list in sorted(sigs_by_strat.items()):
        n_sig = len(s_list)
        accepted = [s for s in s_list if str(s["decision"]).upper() in ("BET", "PAPER_BET", "ACCEPT")]
        evs = [float(s["ev_per_contract"]) for s in s_list if s["ev_per_contract"] is not None]
        acc_evs = [float(s["ev_per_contract"]) for s in accepted if s["ev_per_contract"] is not None]
        gcounts = [int(s["gates_passed"]) for s in s_list]

        t_list = trades_by_strategy.get(strat_id, [])
        closed_trades = [t for t in t_list if t["status"] == "closed" and t["pnl_usd"] is not None]
        pnl_vals = [float(t["pnl_usd"]) for t in closed_trades]
        stake_vals = [
            float(t["contracts"]) * float(t["price_usd"])
            for t in closed_trades
            if t["contracts"] is not None and t["price_usd"] is not None
        ]
        total_pnl = sum(pnl_vals)
        total_stake = sum(stake_vals)
        roi_pct = (total_pnl / total_stake * 100.0) if total_stake > 0 else 0.0
        wins = sum(1 for p in pnl_vals if p > 0)
        lo, hi = wilson_ci_95(len(accepted), n_sig)

        leaderboard.append(
            {
                "strategy_id": strat_id,
                "signals": n_sig,
                "accepted": len(accepted),
                "accept_rate": round(len(accepted) / n_sig, 4) if n_sig else 0.0,
                "accept_wilson_95": [round(lo, 4), round(hi, 4)],
                "avg_gates_passed": round(safe_mean([float(x) for x in gcounts]), 3),
                "max_gates_passed": max(gcounts) if gcounts else 0,
                "mean_ev_all": round(safe_mean(evs), 5),
                "std_ev_all": round(safe_std(evs), 5),
                "ev_t_stat": round(t_stat(evs), 4),
                "mean_ev_accepted": round(safe_mean(acc_evs), 5),
                "trades_total": len(t_list),
                "trades_closed": len(closed_trades),
                "wins_closed": wins,
                "realized_pnl_usd": round(total_pnl, 4),
                "total_stake_usd": round(total_stake, 4),
                "realized_roi_pct": round(roi_pct, 2),
                "max_drawdown_usd": round(max_drawdown(pnl_vals), 4),
            }
        )

    leaderboard.sort(
        key=lambda r: (r["realized_pnl_usd"], r["mean_ev_all"], r["signals"]),
        reverse=True,
    )

    # 5. Systematic gate-count sweep (1..10 gates x hard-gate sets x EV thresholds)
    gate_sweep: list[dict[str, Any]] = []
    for min_gates in range(1, 11):
        for hg_name, hg_tuple in HARD_GATE_SETS.items():
            for ev_min in EV_THRESHOLDS:
                selected = [
                    s
                    for s in signals
                    if s["gates_passed"] >= min_gates
                    and all(s["gates"].get(hg, False) for hg in hg_tuple)
                    and (s["ev_per_contract"] is not None and float(s["ev_per_contract"]) >= ev_min)
                ]
                evs = [float(s["ev_per_contract"]) for s in selected]
                prices = [float(s["price_usd"]) for s in selected if s["price_usd"] is not None]
                gate_sweep.append(
                    {
                        "min_gates": min_gates,
                        "hard_gates": hg_name,
                        "ev_min": ev_min,
                        "count": len(selected),
                        "pct_of_signals": round(len(selected) / len(signals) * 100.0, 2) if signals else 0.0,
                        "mean_ev": round(safe_mean(evs), 5),
                        "std_ev": round(safe_std(evs), 5),
                        "ev_t_stat": round(t_stat(evs), 4),
                        "mean_price_usd": round(safe_mean(prices), 4),
                    }
                )

    # Summary by gate count (no hard gates, ev >= 0.00)
    gate_count_summary = [
        row
        for row in gate_sweep
        if row["hard_gates"] == "none" and row["ev_min"] == 0.00
    ]

    # 6. Individual gate pass rates
    gate_pass_rates = []
    for gname, ctr in sorted(gate_stats.items()):
        p = ctr["pass"]
        f = ctr["fail"]
        n = p + f
        lo, hi = wilson_ci_95(p, n)
        gate_pass_rates.append(
            {
                "gate_name": gname,
                "pass": p,
                "fail": f,
                "total": n,
                "pass_rate": round(p / n, 4) if n else 0.0,
                "wilson_95": [round(lo, 4), round(hi, 4)],
            }
        )
    gate_pass_rates.sort(key=lambda r: r["pass_rate"])

    # 7. Market category / league distribution
    cat_rows = cur.execute(
        "SELECT COALESCE(category,'Unknown') AS cat, COUNT(*) AS cnt, "
        "SUM(CASE WHEN game_id IS NOT NULL THEN 1 ELSE 0 END) AS linked "
        "FROM markets GROUP BY cat ORDER BY cnt DESC"
    ).fetchall()
    market_categories = [
        {"category": str(r["cat"]), "count": int(r["cnt"]), "linked_to_game": int(r["linked"] or 0)}
        for r in cat_rows
    ]

    # 8. Price moves >= $0.10 summary
    pm_row = cur.execute(
        "SELECT COUNT(*) AS n, AVG(ABS(move_usd)) AS avg_abs, MAX(ABS(move_usd)) AS max_abs, "
        "SUM(CASE WHEN move_usd > 0 THEN 1 ELSE 0 END) AS up_cnt, "
        "SUM(CASE WHEN move_usd < 0 THEN 1 ELSE 0 END) AS dn_cnt "
        "FROM price_moves"
    ).fetchone()
    price_moves_summary = {
        "total_moves": int(pm_row["n"] or 0),
        "avg_abs_move_usd": round(float(pm_row["avg_abs"] or 0.0), 4),
        "max_abs_move_usd": round(float(pm_row["max_abs"] or 0.0), 4),
        "up_moves": int(pm_row["up_cnt"] or 0),
        "down_moves": int(pm_row["dn_cnt"] or 0),
    }

    # 9. Simulations estimator disagreement summary
    sims = [dict(r) for r in cur.execute("SELECT * FROM simulations").fetchall()]
    disagreements = [float(s["disagreement"]) for s in sims if s["disagreement"] is not None]
    inj_swings = [float(s["inj_swing"]) for s in sims if s["inj_swing"] is not None]
    sim_summary = {
        "count": len(sims),
        "mean_disagreement": round(safe_mean(disagreements), 4),
        "median_disagreement": round(statistics.median(disagreements), 4) if disagreements else 0.0,
        "max_disagreement": round(max(disagreements), 4) if disagreements else 0.0,
        "pct_high_disagreement_gt_0_15": round(
            sum(1 for d in disagreements if d > 0.15) / len(disagreements) * 100.0, 2
        )
        if disagreements
        else 0.0,
        "mean_inj_swing": round(safe_mean(inj_swings), 4),
        "max_inj_swing": round(max(inj_swings), 4) if inj_swings else 0.0,
    }

    # 10. Top positive-EV non-empty sweep configs
    top_ev_configs = [
        r for r in gate_sweep if r["count"] >= 5 and r["mean_ev"] > 0
    ]
    top_ev_configs.sort(key=lambda r: (r["mean_ev"], r["ev_t_stat"]), reverse=True)

    conn.close()

    return {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "session_id": "sh_a46ec4f9",
        "branch": "arena/a46ec4f9-savehumanity",
        "source_db": "data/savehumanity.db",
        "mode": "read_only_analysis_demo_only",
        "table_counts": table_counts,
        "leaderboard": leaderboard,
        "gate_pass_rates": gate_pass_rates,
        "gate_count_summary": gate_count_summary,
        "top_ev_configs": top_ev_configs[:20],
        "gate_sweep_configs_tested": len(gate_sweep),
        "gate_sweep": gate_sweep,
        "market_categories": market_categories,
        "price_moves_summary": price_moves_summary,
        "simulation_summary": sim_summary,
    }


def render_markdown(payload: dict[str, Any]) -> str:
    tc = payload["table_counts"]
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH — Validation-Gate Sweep & Leaderboard (`sh_a46ec4f9`)",
        "",
        f"- **Generated (UTC):** `{payload['generated_at_utc']}`",
        f"- **Branch:** `{payload['branch']}`",
        f"- **Source DB:** `{payload['source_db']}` (strictly read-only, demo-only)",
        f"- **Gate Sweep Configurations Tested:** **{payload['gate_sweep_configs_tested']}** (10 gate counts × 5 hard-gate sets × 5 EV thresholds)",
        "",
        "## 1. Verified Dataset Snapshot",
        "",
        f"| Table | Rows |",
        f"|---|---:|",
    ]
    for key in ("markets", "price_ticks", "price_moves", "signals", "validation_gates", "simulations", "trades", "ledger", "games", "team_stats", "players", "injuries", "weather_events", "weather_revisions"):
        lines.append(f"| `{key}` | {tc.get(key, 0):,} |")

    lines.extend([
        "",
        "## 2. Strategy Leaderboard",
        "",
        "| Strategy | Signals | Accepted | Accept Rate (95% Wilson CI) | Avg Gates | Mean EV | EV t-stat | Closed Trades | Realized PnL | Realized ROI | Max DD |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for r in payload["leaderboard"]:
        lo, hi = r["accept_wilson_95"]
        lines.append(
            f"| `{r['strategy_id']}` | {r['signals']} | {r['accepted']} | "
            f"{r['accept_rate']*100:.1f}% ([{lo*100:.1f}%, {hi*100:.1f}%]) | "
            f"{r['avg_gates_passed']:.2f} | ${r['mean_ev_all']:.4f} | {r['ev_t_stat']:.2f} | "
            f"{r['trades_closed']} | ${r['realized_pnl_usd']:.2f} | {r['realized_roi_pct']:.1f}% | ${r['max_drawdown_usd']:.2f} |"
        )

    lines.extend([
        "",
        "## 3. Individual Validation-Gate Pass Rates (Bottlenecks First)",
        "",
        "| Gate | Pass | Fail | Total | Pass Rate | 95% Wilson CI |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for g in payload["gate_pass_rates"]:
        lo, hi = g["wilson_95"]
        lines.append(
            f"| `{g['gate_name']}` | {g['pass']} | {g['fail']} | {g['total']} | "
            f"{g['pass_rate']*100:.1f}% | [{lo*100:.1f}%, {hi*100:.1f}%] |"
        )

    lines.extend([
        "",
        "## 4. Gate-Count Sweep (`hard_gates=none`, `ev_min=$0.00`)",
        "",
        "| Min Gates | Signals | % of All | Mean EV | Std EV | EV t-stat | Mean Price |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for row in payload["gate_count_summary"]:
        lines.append(
            f"| ≥{row['min_gates']}/10 | {row['count']} | {row['pct_of_signals']:.1f}% | "
            f"${row['mean_ev']:.4f} | ${row['std_ev']:.4f} | {row['ev_t_stat']:.2f} | ${row['mean_price_usd']:.4f} |"
        )

    lines.extend([
        "",
        "## 5. Top Positive-EV Gate Configurations (`n >= 5`)",
        "",
        "| Min Gates | Hard Gates | EV Min | Count | Mean EV | EV t-stat | Mean Price |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ])
    for row in payload["top_ev_configs"][:12]:
        lines.append(
            f"| ≥{row['min_gates']}/10 | `{row['hard_gates']}` | ${row['ev_min']:.2f} | "
            f"{row['count']} | ${row['mean_ev']:.4f} | {row['ev_t_stat']:.2f} | ${row['mean_price_usd']:.4f} |"
        )

    pm = payload["price_moves_summary"]
    sim = payload["simulation_summary"]
    lines.extend([
        "",
        "## 6. Simulation & Price-Movement Diagnostics",
        "",
        f"- **Simulations:** {sim['count']} total | mean estimator disagreement **{sim['mean_disagreement']:.4f}** "
        f"(median {sim['median_disagreement']:.4f}, max {sim['max_disagreement']:.4f}) | "
        f"**{sim['pct_high_disagreement_gt_0_15']:.1f}%** exceed 0.15 disagreement | "
        f"mean injury swing **{sim['mean_inj_swing']:.4f}** (max {sim['max_inj_swing']:.4f}).",
        f"- **Large Price Moves (≥$0.10):** **{pm['total_moves']:,}** events | "
        f"avg |Δ| **${pm['avg_abs_move_usd']:.4f}** | max |Δ| **${pm['max_abs_move_usd']:.4f}** | "
        f"{pm['up_moves']:,} up / {pm['down_moves']:,} down.",
        "",
        "### Market Universe by Category",
        "",
        "| Category | Markets | Linked to Game |",
        "|---|---:|---:|",
    ])
    for c in payload["market_categories"][:15]:
        lines.append(f"| {c['category']} | {c['count']:,} | {c['linked_to_game']:,} |")

    lines.extend([
        "",
        "## 7. SUGGESTIONS & IMPROVEMENTS",
        "",
        "1. **Settlement Sweep Priority (P0):** `settlements` table has `0` rows while closed/resting demo trades exist — prioritize wiring verified final-score settlement into the canonical cycle.",
        "2. **Gate Bottleneck Calibration:** The lowest-pass-rate gates in Section 3 should be audited to distinguish intentional safety blocks (e.g., `PROVENANCE`) from overly rigid calibration or stale thresholds.",
        "3. **Estimator Agreement Filtering:** With a high fraction of simulations showing estimator A/B disagreement > 0.15, enforce disagreement-aware 1-unit sizing rather than relying purely on aggregate gate count.",
        "4. **Market-to-Game Linking:** Only a small subset of the 33,472 Kalshi demo markets are linked to canonical `game_id`s; expanding series-ticker linking will unlock wider cross-category simulation testing.",
        "5. **Time-to-Price News Correlation:** 4,242 price moves ≥$0.10 are logged; joining these with timestamped injury PDFs and news feeds will test whether sharp moves precede or lag official disclosures.",
        "",
        "---",
        "*Generated deterministically by `scripts/gate_sweep_leaderboard__sh_a46ec4f9.py` (demo-only, zero real-money execution).*",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    payload = run_analysis(DB_PATH)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")
    print(
        f"Wrote {OUT_JSON.relative_to(REPO_ROOT)} and {OUT_MD.relative_to(REPO_ROOT)} "
        f"({payload['gate_sweep_configs_tested']} configs, {len(payload['leaderboard'])} strategies)"
    )


if __name__ == "__main__":
    main()
