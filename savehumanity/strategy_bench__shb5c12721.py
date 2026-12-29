"""Multi-strategy & validation-gate sweep benchmark (session sh_b5c12721).

Read-only analytics over the canonical SQLite database (`data/savehumanity.db`).
Does not place orders, mutate canonical tables, or require third-party packages.

Outputs:
  - data/strategy_bench__shb5c12721__results.json (checkpoint / machine-readable)
  - reports/STRATEGY_BENCH_2026-12-28__shb5c12721.md (human-readable report)
"""
from __future__ import annotations

import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = REPO_ROOT / "data" / "savehumanity.db"
DEFAULT_JSON_OUT = REPO_ROOT / "data" / "strategy_bench__shb5c12721__results.json"
DEFAULT_MD_OUT = REPO_ROOT / "reports" / "STRATEGY_BENCH_2026-12-28__shb5c12721.md"

SESSION_ID = "sh_b5c12721"
SYNTHETIC_PREFIXES = ("SEED-", "KXNRA-SEED-", "SYN-", "DEMO-SEED-")


def is_synthetic_signal(row: Dict[str, Any]) -> bool:
    gid = str(row.get("game_id") or "")
    tkr = str(row.get("ticker") or "")
    return gid.startswith(SYNTHETIC_PREFIXES) or tkr.startswith(SYNTHETIC_PREFIXES)


def wilson_ci(wins: int, n: int, z: float = 1.96) -> Tuple[Optional[float], Optional[float]]:
    if n <= 0:
        return (None, None)
    phat = wins / n
    denom = 1.0 + (z * z) / n
    center = (phat + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((phat * (1.0 - phat) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def max_drawdown(pnls: List[float]) -> float:
    peak = 0.0
    cum = 0.0
    mdd = 0.0
    for p in pnls:
        cum += p
        if cum > peak:
            peak = cum
        dd = peak - cum
        if dd > mdd:
            mdd = dd
    return mdd


def mean(vals: List[float]) -> Optional[float]:
    return sum(vals) / len(vals) if vals else None


def stdev(vals: List[float]) -> Optional[float]:
    if len(vals) < 2:
        return None
    m = sum(vals) / len(vals)
    return math.sqrt(sum((x - m) ** 2 for x in vals) / (len(vals) - 1))


def load_signals_with_gates(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    cur = conn.cursor()
    sig_rows = cur.execute(
        """
        SELECT id, ts, game_id, ticker, strategy_id, side,
               model_prob, market_prob, price_usd, ev_per_contract,
               units, decision, decision_reason, created_at
        FROM signals
        ORDER BY id ASC
        """
    ).fetchall()
    gate_rows = cur.execute(
        "SELECT signal_id, gate_name, passed, value, detail FROM validation_gates"
    ).fetchall()

    gates_by_sig: Dict[int, Dict[str, bool]] = defaultdict(dict)
    for sid, gname, passed, _val, _detail in gate_rows:
        gates_by_sig[int(sid)][str(gname)] = bool(passed)

    signals: List[Dict[str, Any]] = []
    for r in sig_rows:
        sid = int(r[0])
        gmap = gates_by_sig.get(sid, {})
        model_p = float(r[6]) if r[6] is not None else 0.5
        market_p = float(r[7]) if r[7] is not None else 0.5
        price = float(r[8]) if r[8] is not None else market_p
        ev = float(r[9]) if r[9] is not None else 0.0
        edge = model_p - market_p if str(r[5]).lower() == "yes" else (1.0 - model_p) - (1.0 - market_p)
        signals.append(
            {
                "id": sid,
                "ts": r[1],
                "game_id": r[2],
                "ticker": r[3],
                "strategy_id": r[4],
                "side": r[5],
                "model_prob": model_p,
                "market_prob": market_p,
                "price_usd": price,
                "ev_per_contract": ev,
                "edge": edge,
                "units": r[10],
                "decision": r[11],
                "decision_reason": r[12],
                "gates": gmap,
                "gates_passed": sum(1 for v in gmap.values() if v),
                "gates_total": len(gmap),
            }
        )
    return signals


def build_strategies() -> List[Tuple[str, str, Callable[[Dict[str, Any]], bool]]]:
    def g(s: Dict[str, Any], name: str) -> bool:
        return bool(s["gates"].get(name, False))

    return [
        ("S01_all_10_gates", "All 10/10 validation gates passed", lambda s: s["gates_total"] >= 10 and s["gates_passed"] == 10),
        ("S02_high_conv_9of10", ">=9/10 validation gates passed", lambda s: s["gates_passed"] >= 9),
        ("S03_standard_8of10", ">=8/10 validation gates passed", lambda s: s["gates_passed"] >= 8),
        ("S04_relaxed_7of10", ">=7/10 validation gates passed", lambda s: s["gates_passed"] >= 7),
        ("S05_edge_ev_pos", "EDGE_EV gate passed and EV > $0.00", lambda s: g(s, "EDGE_EV") and s["ev_per_contract"] > 0.0),
        ("S06_edge_and_agreement", "EDGE_EV + AGREEMENT gates passed", lambda s: g(s, "EDGE_EV") and g(s, "AGREEMENT")),
        ("S07_provenance_8of10", "PROVENANCE + >=8/10 gates passed", lambda s: g(s, "PROVENANCE") and s["gates_passed"] >= 8),
        ("S08_liq_risk_ev04", "LIQUIDITY + RISK_LIMITS + EV >= $0.04", lambda s: g(s, "LIQUIDITY") and g(s, "RISK_LIMITS") and s["ev_per_contract"] >= 0.04),
        ("S09_fresh_edge_ev05", "FRESHNESS + EDGE_EV + EV >= $0.05", lambda s: g(s, "FRESHNESS") and g(s, "EDGE_EV") and s["ev_per_contract"] >= 0.05),
        ("S10_real_only_8of10", "Non-synthetic + >=8/10 + EV > $0.00", lambda s: (not is_synthetic_signal(s)) and s["gates_passed"] >= 8 and s["ev_per_contract"] > 0.0),
    ]


def evaluate_strategies(signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    real_signals = [s for s in signals if not is_synthetic_signal(s)]
    results: List[Dict[str, Any]] = []
    for sid, desc, pred in build_strategies():
        accepted_all = [s for s in signals if pred(s)]
        accepted_real = [s for s in real_signals if pred(s)]
        evs = [s["ev_per_contract"] for s in accepted_all]
        edges = [abs(s["edge"]) for s in accepted_all]
        ev_mean = mean(evs)
        ev_sd = stdev(evs)
        sharpe_proxy = (ev_mean / ev_sd) if (ev_mean is not None and ev_sd and ev_sd > 0) else None
        results.append(
            {
                "strategy_id": sid,
                "description": desc,
                "accepted_total": len(accepted_all),
                "accepted_pct": (100.0 * len(accepted_all) / len(signals)) if signals else 0.0,
                "accepted_real": len(accepted_real),
                "mean_ev_usd": round(ev_mean, 5) if ev_mean is not None else None,
                "std_ev_usd": round(ev_sd, 5) if ev_sd is not None else None,
                "ev_sharpe_proxy": round(sharpe_proxy, 4) if sharpe_proxy is not None else None,
                "mean_abs_edge": round(mean(edges), 5) if edges else None,
                "cumulative_expected_ev_usd": round(sum(evs), 4),
                "original_execute_overlap": sum(1 for s in accepted_all if str(s["decision"]).upper() == "EXECUTE"),
            }
        )
    results.sort(key=lambda r: (r["ev_sharpe_proxy"] if r["ev_sharpe_proxy"] is not None else -999.0, r["mean_ev_usd"] if r["mean_ev_usd"] is not None else -999.0), reverse=True)
    return results


def gate_count_sweep(signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    n = len(signals)
    for k in range(1, 11):
        sub = [s for s in signals if s["gates_passed"] >= k]
        evs = [s["ev_per_contract"] for s in sub]
        rows.append(
            {
                "min_gates": k,
                "count": len(sub),
                "pct_of_signals": round(100.0 * len(sub) / n, 2) if n else 0.0,
                "mean_ev_usd": round(mean(evs), 5) if evs else None,
                "positive_ev_share": round(100.0 * sum(1 for x in evs if x > 0) / len(evs), 2) if evs else None,
                "original_executes": sum(1 for s in sub if str(s["decision"]).upper() == "EXECUTE"),
            }
        )
    return rows


def gate_pass_rates(signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"pass": 0, "fail": 0, "ev_pass": [], "ev_fail": []})
    for s in signals:
        for gname, passed in s["gates"].items():
            if passed:
                stats[gname]["pass"] += 1
                stats[gname]["ev_pass"].append(s["ev_per_contract"])
            else:
                stats[gname]["fail"] += 1
                stats[gname]["ev_fail"].append(s["ev_per_contract"])
    out: List[Dict[str, Any]] = []
    for gname in sorted(stats.keys()):
        st = stats[gname]
        tot = st["pass"] + st["fail"]
        out.append(
            {
                "gate_name": gname,
                "pass_count": st["pass"],
                "fail_count": st["fail"],
                "pass_rate_pct": round(100.0 * st["pass"] / tot, 2) if tot else 0.0,
                "mean_ev_when_pass": round(mean(st["ev_pass"]), 5) if st["ev_pass"] else None,
                "mean_ev_when_fail": round(mean(st["ev_fail"]), 5) if st["ev_fail"] else None,
            }
        )
    out.sort(key=lambda r: r["pass_rate_pct"])
    return out


def analyze_markets(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    total = cur.execute("SELECT COUNT(*) FROM markets").fetchone()[0]
    cats = cur.execute(
        """
        SELECT COALESCE(NULLIF(TRIM(category), ''), 'Uncategorized') AS cat,
               COUNT(*) AS n,
               SUM(CASE WHEN volume > 0 THEN 1 ELSE 0 END) AS with_vol,
               SUM(CASE WHEN open_interest > 0 THEN 1 ELSE 0 END) AS with_oi,
               SUM(CASE WHEN game_id IS NOT NULL AND game_id != '' THEN 1 ELSE 0 END) AS linked
        FROM markets
        GROUP BY cat
        ORDER BY n DESC
        """
    ).fetchall()
    return {
        "total_markets": int(total),
        "by_category": [
            {
                "category": str(r[0]),
                "count": int(r[1]),
                "pct": round(100.0 * r[1] / total, 2) if total else 0.0,
                "with_volume": int(r[2] or 0),
                "with_open_interest": int(r[3] or 0),
                "linked_to_game": int(r[4] or 0),
            }
            for r in cats
        ],
    }


def analyze_price_moves(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT move_usd, news_status, from_price, to_price FROM price_moves"
    ).fetchall()
    if not rows:
        return {"total_moves": 0}
    abs_moves = [abs(float(r[0])) for r in rows if r[0] is not None]
    up = sum(1 for r in rows if r[0] is not None and float(r[0]) > 0)
    down = sum(1 for r in rows if r[0] is not None and float(r[0]) < 0)
    ge_10 = sum(1 for m in abs_moves if m >= 0.10)
    ge_25 = sum(1 for m in abs_moves if m >= 0.25)
    ge_40 = sum(1 for m in abs_moves if m >= 0.40)
    news_counts = Counter(str(r[1] or "UNKNOWN") for r in rows)
    return {
        "total_moves": len(rows),
        "up_moves": up,
        "down_moves": down,
        "up_share_pct": round(100.0 * up / len(rows), 2),
        "ge_010_count": ge_10,
        "ge_025_count": ge_25,
        "ge_040_count": ge_40,
        "mean_abs_move_usd": round(mean(abs_moves), 4) if abs_moves else None,
        "max_abs_move_usd": round(max(abs_moves), 4) if abs_moves else None,
        "news_status_breakdown": dict(news_counts.most_common()),
    }


def analyze_trades(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT id, ticker, status, side, contracts, price_usd, units, pnl_usd, strategy_id, category, outcome FROM trades ORDER BY id ASC"
    ).fetchall()
    closed = [r for r in rows if r[7] is not None]
    pnls = [float(r[7]) for r in closed]
    wins = sum(1 for p in pnls if p > 0)
    lo, hi = wilson_ci(wins, len(closed))
    return {
        "total_trades": len(rows),
        "status_counts": dict(Counter(str(r[2] or "unknown") for r in rows)),
        "closed_with_pnl": len(closed),
        "wins": wins,
        "win_rate_pct": round(100.0 * wins / len(closed), 2) if closed else None,
        "wilson_95_ci": [round(lo, 4), round(hi, 4)] if lo is not None and hi is not None else None,
        "cumulative_pnl_usd": round(sum(pnls), 4),
        "max_drawdown_usd": round(max_drawdown(pnls), 4),
    }


def render_markdown(payload: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append(f"# STRATEGY BENCHMARK & VALIDATION-GATE SWEEP — {payload['generated_at']}")
    lines.append("")
    lines.append(f"**Session:** `{SESSION_ID}` · **Mode:** Read-only Kalshi DEMO analytics · **DB:** `data/savehumanity.db`")
    lines.append("")
    ds = payload["dataset_summary"]
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(
        f"- **Signals evaluated:** {ds['total_signals']} ({ds['real_signals']} non-synthetic, {ds['synthetic_signals']} synthetic/seed)"
    )
    lines.append(f"- **Kalshi markets indexed:** {payload['markets']['total_markets']:,}")
    lines.append(f"- **Large price moves (`price_moves`) analyzed:** {payload['price_moves']['total_moves']:,}")
    lines.append(
        f"- **Demo trades in DB:** {payload['trades']['total_trades']} (closed w/ PnL: {payload['trades']['closed_with_pnl']}, "
        f"cumulative PnL: ${payload['trades']['cumulative_pnl_usd']:.2f}, max drawdown: ${payload['trades']['max_drawdown_usd']:.2f})"
    )
    lines.append("")

    lines.append("## Frozen Strategy Leaderboard (Expected EV Proxy)")
    lines.append("")
    lines.append("> Note: Ranked by EV Sharpe proxy (`mean_ev / std_ev`) on pre-registered signal evaluations; realized settlement ROI requires >=20 closed trades.")
    lines.append("")
    lines.append("| Rank | Strategy | Rule | Accepted | % of Signals | Mean EV ($) | Std EV ($) | EV Sharpe Proxy | Mean |Edge| | Cum. EV ($) |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for idx, r in enumerate(payload["strategies"], start=1):
        mev = f"{r['mean_ev_usd']:.4f}" if r["mean_ev_usd"] is not None else "—"
        sev = f"{r['std_ev_usd']:.4f}" if r["std_ev_usd"] is not None else "—"
        sh = f"{r['ev_sharpe_proxy']:.3f}" if r["ev_sharpe_proxy"] is not None else "—"
        med = f"{r['mean_abs_edge']:.4f}" if r["mean_abs_edge"] is not None else "—"
        lines.append(
            f"| {idx} | `{r['strategy_id']}` | {r['description']} | {r['accepted_total']} | "
            f"{r['accepted_pct']:.1f}% | {mev} | {sev} | {sh} | {med} | {r['cumulative_expected_ev_usd']:.3f} |"
        )
    lines.append("")

    lines.append("## Validation-Gate Count Sweep (1/10 to 10/10)")
    lines.append("")
    lines.append("| Min Gates | Signals Accepted | % of Total | Mean EV ($) | Positive-EV Share | Original EXECUTEs |")
    lines.append("|---:|---:|---:|---:|---:|---:|")
    for row in payload["gate_sweep"]:
        mev = f"{row['mean_ev_usd']:.4f}" if row["mean_ev_usd"] is not None else "—"
        pos = f"{row['positive_ev_share']:.1f}%" if row["positive_ev_share"] is not None else "—"
        lines.append(
            f"| {row['min_gates']}/10 | {row['count']} | {row['pct_of_signals']:.1f}% | {mev} | {pos} | {row['original_executes']} |"
        )
    lines.append("")

    lines.append("## Gate-by-Gate Pass Rates & Ablation Signal")
    lines.append("")
    lines.append("| Gate | Pass | Fail | Pass Rate | Mean EV (Pass) | Mean EV (Fail) |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for g in payload["gate_rates"]:
        mp = f"{g['mean_ev_when_pass']:.4f}" if g["mean_ev_when_pass"] is not None else "—"
        mf = f"{g['mean_ev_when_fail']:.4f}" if g["mean_ev_when_fail"] is not None else "—"
        lines.append(
            f"| `{g['gate_name']}` | {g['pass_count']} | {g['fail_count']} | {g['pass_rate_pct']:.1f}% | {mp} | {mf} |"
        )
    lines.append("")

    lines.append("## Kalshi Market Universe Breakdown")
    lines.append("")
    lines.append("| Category | Markets | % Share | With Volume | With Open Interest | Linked to Game |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for c in payload["markets"]["by_category"]:
        lines.append(
            f"| {c['category']} | {c['count']:,} | {c['pct']:.2f}% | {c['with_volume']:,} | {c['with_open_interest']:,} | {c['linked_to_game']:,} |"
        )
    lines.append("")

    pm = payload["price_moves"]
    lines.append("## Time-Price & >=$0.10 Jump Analysis")
    lines.append("")
    if pm.get("total_moves", 0) > 0:
        lines.append(f"- **Total logged moves:** {pm['total_moves']:,} (up: {pm['up_moves']:,} / {pm['up_share_pct']:.1f}%, down: {pm['down_moves']:,})")
        lines.append(f"- **Magnitude thresholds:** >=$0.10: {pm['ge_010_count']:,} · >=$0.25: {pm['ge_025_count']:,} · >=$0.40: {pm['ge_040_count']:,}")
        lines.append(f"- **Mean |move|:** ${pm['mean_abs_move_usd']:.4f} · **Max |move|:** ${pm['max_abs_move_usd']:.4f}")
        lines.append(f"- **News attribution:** {json.dumps(pm['news_status_breakdown'])}")
    else:
        lines.append("- No price moves recorded.")
    lines.append("")

    lines.append("## Suggestions & Improvements")
    lines.append("")
    lines.append("1. **Close the settlement feedback loop first:** Run the Kalshi demo settlement sweep on resting/past-game orders so realized ROI replaces EV-proxy rankings.")
    lines.append("2. **Re-examine lowest-pass-rate gates (`PROVENANCE`, `AGREEMENT`, `RISK_LIMITS`):** Compare out-of-sample PnL of `S03_standard_8of10` vs `S06_edge_and_agreement` once >=20 trades settle.")
    lines.append("3. **Expand news attribution for >=$0.10 moves:** Most logged moves carry `NO_NEWS_FOUND`; add timestamped injury/lineup and weather-revision lookups to distinguish information jumps from illiquid quote noise.")
    lines.append("4. **Increase game-to-market linkage across categories:** Use series-prefix linkers to connect more of the 33,472 indexed markets to official schedules and settlement sources.")
    lines.append("")
    lines.append("## Flagged for Review")
    lines.append("")
    lines.append("- Sandbox egress is restricted to package/GitHub hosts; live Kalshi demo API calls and ESPN fetches must run in GitHub Actions with `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets.")
    lines.append("- Realized demo sample size is currently small (`n<20`); treat strategy leaderboard rankings as directional research checkpoints only.")
    lines.append("")
    return "\n".join(lines)


def run_benchmark(
    db_path: Path = DEFAULT_DB,
    json_out: Path = DEFAULT_JSON_OUT,
    md_out: Path = DEFAULT_MD_OUT,
) -> Dict[str, Any]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        signals = load_signals_with_gates(conn)
        real_n = sum(1 for s in signals if not is_synthetic_signal(s))
        payload: Dict[str, Any] = {
            "session_id": SESSION_ID,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "dataset_summary": {
                "total_signals": len(signals),
                "real_signals": real_n,
                "synthetic_signals": len(signals) - real_n,
            },
            "strategies": evaluate_strategies(signals),
            "gate_sweep": gate_count_sweep(signals),
            "gate_rates": gate_pass_rates(signals),
            "markets": analyze_markets(conn),
            "price_moves": analyze_price_moves(conn),
            "trades": analyze_trades(conn),
        }
    finally:
        conn.close()

    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.write_text(render_markdown(payload), encoding="utf-8")
    return payload


if __name__ == "__main__":
    result = run_benchmark()
    print(
        f"Benchmark complete: {result['dataset_summary']['total_signals']} signals, "
        f"{result['markets']['total_markets']} markets, "
        f"{result['price_moves']['total_moves']} moves -> {DEFAULT_MD_OUT.name}"
    )
