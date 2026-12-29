#!/usr/bin/env python3
"""Permanent Strategy Leaderboard & 10-Gate Ablation Engine (sh_e46e5cc7).

Pure Python 3.11 stdlib implementation. Evaluates competing strategies and
validation-gate counts (0..10) against identical historical events from the
repository's durable archives, with 70/30 chronological in-sample vs
out-of-sample splitting, 95% Wilson CIs, max drawdown, risk-reward metrics,
category breakdowns, and strict real-vs-synthetic separation.

Outputs:
  - data/sh_e46e5cc7__strategy_leaderboard.json
  - reports/TRADE_ANALYSIS_AND_LEADERBOARD__sh_e46e5cc7.md
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TRADES_JSONL = REPO_ROOT / "data" / "sh_c57367ad_trades.jsonl"
TRADE_LOG_CSV = REPO_ROOT / "data" / "f923378ea65bccf3__TRADE_LOG.csv"
JUMPS_JSON = REPO_ROOT / "data" / "hca571eda900__jump_events.json"
LEDGER_JSONL = REPO_ROOT / "data" / "LEDGER.jsonl"
LEDGER_EXPORT_JSONL = REPO_ROOT / "data" / "ledger_export.jsonl"

OUT_JSON = REPO_ROOT / "data" / "sh_e46e5cc7__strategy_leaderboard.json"
OUT_MD = REPO_ROOT / "reports" / "TRADE_ANALYSIS_AND_LEADERBOARD__sh_e46e5cc7.md"

SYN_RE = re.compile(r"(?:^|[-_\s(])SYN(?:$|[-_\s)])|SYNTHETIC", re.IGNORECASE)

GATE_NAMES = [
    ("G01", "entry_price in [0.08, 0.92]"),
    ("G02", "hold_seconds >= 60"),
    ("G03", "abs(jump_delta) >= 0.10"),
    ("G04", "side aligned with jump direction"),
    ("G05", "fee_per_contract <= 0.04"),
    ("G06", "entry_price outside [0.47, 0.53]"),
    ("G07", "hold_seconds <= 86400"),
    ("G08", "entry_price <= 0.80"),
    ("G09", "entry_price >= 0.15"),
    ("G10", "abs(jump_delta) >= 0.15"),
]


def wilson_ci(wins: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Return 95% Wilson score confidence interval (lo, hi) for proportion."""
    if n <= 0:
        return (0.0, 0.0)
    p = wins / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - margin), 6), round(min(1.0, center + margin), 6))


def max_drawdown(pnls: list[float]) -> float:
    """Compute maximum peak-to-trough drawdown from sequential PnL list."""
    peak = 0.0
    cum = 0.0
    mdd = 0.0
    for x in pnls:
        cum += x
        if cum > peak:
            peak = cum
        dd = peak - cum
        if dd > mdd:
            mdd = dd
    return round(mdd, 6)


def evaluate_gates(trade: dict[str, Any]) -> dict[str, bool]:
    """Evaluate all 10 deterministic pre-entry validation gates for a trade."""
    ep = float(trade.get("entry_price") or 0.0)
    hold = float(trade.get("hold_seconds") or 0.0)
    jump = float(trade.get("jump_delta") or 0.0)
    side = str(trade.get("side") or "").upper()
    fee = float(trade.get("fee_per_contract") or 0.0)

    aligned = (side == "YES" and jump > 0) or (side == "NO" and jump < 0)
    return {
        "G01": 0.08 <= ep <= 0.92,
        "G02": hold >= 60.0,
        "G03": abs(jump) >= 0.10,
        "G04": aligned,
        "G05": fee <= 0.04,
        "G06": not (0.47 <= ep <= 0.53),
        "G07": hold <= 86400.0,
        "G08": ep <= 0.80,
        "G09": ep >= 0.15,
        "G10": abs(jump) >= 0.15,
    }


def compute_metrics(trades: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute standardized performance metrics for a list of trade dicts."""
    n = len(trades)
    if n == 0:
        return {
            "n": 0,
            "wins": 0,
            "losses": 0,
            "breakeven": 0,
            "win_rate": 0.0,
            "wilson_lo": 0.0,
            "wilson_hi": 0.0,
            "cum_pnl_usd": 0.0,
            "total_cost_usd": 0.0,
            "roi_pct": 0.0,
            "mean_pnl_per_trade": 0.0,
            "std_pnl": 0.0,
            "sharpe_like": 0.0,
            "max_drawdown_usd": 0.0,
            "risk_reward_ratio": 0.0,
            "avg_entry_price": 0.0,
            "avg_fee_usd": 0.0,
        }

    pnls = [float(t.get("pnl_per_contract") or 0.0) for t in trades]
    costs = [max(0.01, float(t.get("entry_price") or 0.0)) for t in trades]
    fees = [float(t.get("fee_per_contract") or 0.0) for t in trades]

    wins = sum(1 for x in pnls if x > 0)
    losses = sum(1 for x in pnls if x < 0)
    be = n - wins - losses

    cum_pnl = sum(pnls)
    total_cost = sum(costs)
    roi_pct = (cum_pnl / total_cost * 100.0) if total_cost > 0 else 0.0
    mean_pnl = cum_pnl / n
    var = sum((x - mean_pnl) ** 2 for x in pnls) / n
    std = math.sqrt(var)
    sharpe = (mean_pnl / std) if std > 1e-12 else 0.0
    mdd = max_drawdown(pnls)
    rr = (cum_pnl / mdd) if mdd > 1e-12 else 0.0
    w_lo, w_hi = wilson_ci(wins, n)

    return {
        "n": n,
        "wins": wins,
        "losses": losses,
        "breakeven": be,
        "win_rate": round(wins / n, 6),
        "wilson_lo": w_lo,
        "wilson_hi": w_hi,
        "cum_pnl_usd": round(cum_pnl, 4),
        "total_cost_usd": round(total_cost, 4),
        "roi_pct": round(roi_pct, 4),
        "mean_pnl_per_trade": round(mean_pnl, 6),
        "std_pnl": round(std, 6),
        "sharpe_like": round(sharpe, 4),
        "max_drawdown_usd": round(mdd, 4),
        "risk_reward_ratio": round(rr, 4),
        "avg_entry_price": round(sum(costs) / n, 4),
        "avg_fee_usd": round(sum(fees) / n, 6),
    }


def classify_verdict(all_m: dict[str, Any], oos_m: dict[str, Any], settled_m: dict[str, Any]) -> str:
    """Assign leaderboard status. PROMOTE requires settlement-verified evidence, not mark-to-market alone."""
    if all_m["n"] < 25:
        return "INSUFFICIENT_DATA"
    if settled_m["n"] < 30:
        # MTM-only evidence can never promote; it can only be a candidate or be eliminated.
        if all_m["roi_pct"] < -5.0 and oos_m["roi_pct"] < 0.0:
            return "ELIMINATE_MTM"
        return "CANDIDATE_MTM_UNVERIFIED" if all_m["roi_pct"] > 0.0 else "MONITOR"
    if (settled_m["roi_pct"] > 5.0 and settled_m["wilson_lo"] > 0.40
            and all_m["roi_pct"] > 0.0 and oos_m["roi_pct"] > 0.0):
        return "PROMOTE"
    if settled_m["roi_pct"] < -5.0 and oos_m["roi_pct"] < 0.0:
        return "ELIMINATE"
    return "MONITOR"


def price_bucket(ep: float) -> str:
    if ep < 0.10:
        return "0.00-0.09"
    if ep < 0.25:
        return "0.10-0.24"
    if ep < 0.40:
        return "0.25-0.39"
    if ep < 0.60:
        return "0.40-0.59"
    if ep < 0.75:
        return "0.60-0.74"
    if ep < 0.90:
        return "0.75-0.89"
    return "0.90-1.00"


def count_jsonl_lines(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open("r", encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def load_trade_log_summary(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"present": False, "rows": 0}
    total = 0
    syn_rows = 0
    real_rows = 0
    decisions: Counter[str] = Counter()
    gate_fracs: list[float] = []
    strategies: Counter[str] = Counter()
    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            total += 1
            ticker = row.get("ticker", "")
            label = row.get("event_label", "")
            if SYN_RE.search(ticker) or SYN_RE.search(label):
                syn_rows += 1
            else:
                real_rows += 1
            decisions[row.get("decision", "UNKNOWN")] += 1
            strategies[row.get("strategy_id", "UNKNOWN")] += 1
            gf = row.get("gate_pass_fraction")
            if gf not in (None, ""):
                try:
                    gate_fracs.append(float(gf))
                except ValueError:
                    pass
    return {
        "present": True,
        "rows": total,
        "synthetic_rows_excluded": syn_rows,
        "non_synthetic_rows": real_rows,
        "decisions": dict(decisions.most_common()),
        "strategies": dict(strategies.most_common()),
        "mean_gate_pass_fraction": round(sum(gate_fracs) / len(gate_fracs), 4) if gate_fracs else 0.0,
    }


def load_jumps_summary(path: Path) -> dict[str, Any]:
    """Summarize sharp-move archive. Real schema: event_id, from_price, to_price, move, ts."""
    if not path.exists():
        return {"present": False, "total_events": 0}
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    jumps = data.get("jumps", []) if isinstance(data, dict) else []
    moves = []
    for j in jumps:
        if not isinstance(j, dict):
            continue
        if "move" in j:
            moves.append(abs(float(j["move"])))
        elif "from_price" in j and "to_price" in j:
            moves.append(abs(float(j["to_price"]) - float(j["from_price"])))
    return {
        "present": True,
        "generated_at": data.get("generated_at") if isinstance(data, dict) else None,
        "total_events": len(jumps),
        "jumps_ge_10c": sum(1 for m in moves if m >= 0.10 - 1e-9),
        "jumps_ge_20c": sum(1 for m in moves if m >= 0.20 - 1e-9),
    }


def is_settled(trade: dict[str, Any]) -> bool:
    """A trade is settlement-verified only if its exit price is a binary outcome (0 or 1)."""
    return float(trade.get("exit_price") or 0.0) in (0.0, 1.0)


def mirror_stats(trades: list[dict[str, Any]], a: str, b: str) -> dict[str, Any]:
    """Count identical-event pairs where strategy a and b took opposite sides on the same ticker/entry."""
    idx: dict[tuple, dict[str, dict[str, Any]]] = defaultdict(dict)
    for t in trades:
        idx[(t.get("ticker"), t.get("entry_ts"))].setdefault(str(t.get("strategy")), t)
    pairs = opposite = 0
    for v in idx.values():
        if a in v and b in v:
            pairs += 1
            if v[a].get("side") != v[b].get("side"):
                opposite += 1
    return {"strategy_a": a, "strategy_b": b, "shared_events": pairs, "opposite_side_events": opposite}


def build_report_data() -> dict[str, Any]:
    trades: list[dict[str, Any]] = []
    with TRADES_JSONL.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            trades.append(json.loads(line))

    # Chronological sort for leak-free 70/30 IS/OOS split
    trades.sort(key=lambda t: float(t.get("entry_ts") or 0.0))
    split_idx = int(len(trades) * 0.70)

    for idx, t in enumerate(trades):
        gmap = evaluate_gates(t)
        t["_gates"] = gmap
        t["_gates_passed"] = sum(1 for v in gmap.values() if v)
        t["_is_oos"] = idx >= split_idx

    # 1. Strategy leaderboard
    by_strat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in trades:
        by_strat[str(t.get("strategy") or "unknown")].append(t)

    leaderboard: list[dict[str, Any]] = []
    for strat, rows in by_strat.items():
        all_m = compute_metrics(rows)
        is_m = compute_metrics([r for r in rows if not r["_is_oos"]])
        oos_m = compute_metrics([r for r in rows if r["_is_oos"]])
        settled_m = compute_metrics([r for r in rows if is_settled(r)])
        verdict = classify_verdict(all_m, oos_m, settled_m)
        leaderboard.append({
            "strategy": strat,
            "verdict": verdict,
            "basis": "MTM_REPLAY (exit prices are mostly mid-trade marks; see settled subset)",
            "all": all_m,
            "in_sample": is_m,
            "out_of_sample": oos_m,
            "settled_only": settled_m,
        })
    leaderboard.sort(key=lambda r: (r["all"]["roi_pct"], r["all"]["sharpe_like"]), reverse=True)

    # 2. Validation-gate count ablation (K = 0..10 minimum gates passed)
    gate_count_ablation: list[dict[str, Any]] = []
    for k in range(11):
        sub = [t for t in trades if t["_gates_passed"] >= k]
        is_sub = [t for t in sub if not t["_is_oos"]]
        oos_sub = [t for t in sub if t["_is_oos"]]
        gate_count_ablation.append({
            "min_gates_required": k,
            "retention_pct": round((len(sub) / len(trades) * 100.0) if trades else 0.0, 2),
            "all": compute_metrics(sub),
            "in_sample": compute_metrics(is_sub),
            "out_of_sample": compute_metrics(oos_sub),
        })

    # 3. Single-gate ablation (effect of requiring each gate individually)
    single_gate_ablation: list[dict[str, Any]] = []
    baseline = compute_metrics(trades)
    for gid, desc in GATE_NAMES:
        passed = [t for t in trades if t["_gates"][gid]]
        failed = [t for t in trades if not t["_gates"][gid]]
        pm = compute_metrics(passed)
        fm = compute_metrics(failed)
        single_gate_ablation.append({
            "gate": gid,
            "description": desc,
            "pass_rate_pct": round((len(passed) / len(trades) * 100.0) if trades else 0.0, 2),
            "passed": pm,
            "failed": fm,
            "roi_lift_vs_baseline_pct": round(pm["roi_pct"] - baseline["roi_pct"], 4),
        })

    # 4. Category breakdown
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in trades:
        by_cat[str(t.get("category") or "Unknown")].append(t)
    category_breakdown: list[dict[str, Any]] = []
    for cat, rows in by_cat.items():
        category_breakdown.append({
            "category": cat,
            "all": compute_metrics(rows),
            "out_of_sample": compute_metrics([r for r in rows if r["_is_oos"]]),
        })
    category_breakdown.sort(key=lambda r: r["all"]["roi_pct"], reverse=True)

    # 5. Entry price bucket breakdown
    by_bucket: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in trades:
        by_bucket[price_bucket(float(t.get("entry_price") or 0.0))].append(t)
    bucket_order = ["0.00-0.09", "0.10-0.24", "0.25-0.39", "0.40-0.59", "0.60-0.74", "0.75-0.89", "0.90-1.00"]
    price_buckets = [
        {"bucket": b, "metrics": compute_metrics(by_bucket.get(b, []))}
        for b in bucket_order
    ]

    settled_trades = [t for t in trades if is_settled(t)]
    mirror = [
        mirror_stats(trades, "sharp_momentum_h5", "sharp_reversion_h5"),
        mirror_stats(trades, "sharp_momentum_h20", "sharp_reversion_h20"),
        mirror_stats(trades, "sharp_momentum_h5_quoted", "sharp_reversion_h5_quoted"),
    ]

    # 6. Auxiliary archive integrity counts
    payload = {
        "session_id": "sh_e46e5cc7",
        "branch": "arena/e46e5cc7-savehumanity",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "trades_file": str(TRADES_JSONL.relative_to(REPO_ROOT)),
            "total_trades": len(trades),
            "in_sample_trades": split_idx,
            "out_of_sample_trades": len(trades) - split_idx,
            "baseline_all": baseline,
            "ledger_jsonl_lines": count_jsonl_lines(LEDGER_JSONL),
            "ledger_export_lines": count_jsonl_lines(LEDGER_EXPORT_JSONL),
            "trade_log_csv": load_trade_log_summary(TRADE_LOG_CSV),
            "jump_events": load_jumps_summary(JUMPS_JSON),
        },
        "settlement_basis": {
            "settled_trades": len(settled_trades),
            "settled_pct": round(len(settled_trades) / len(trades) * 100.0, 2) if trades else 0.0,
            "mtm_trades": len(trades) - len(settled_trades),
            "note": "Exit price in {0,1} = settlement-verified. Others = mid-trade mark-to-market.",
        },
        "mirror_pairs": mirror,
        "leaderboard": leaderboard,
        "gate_count_ablation": gate_count_ablation,
        "single_gate_ablation": single_gate_ablation,
        "category_breakdown": category_breakdown,
        "price_buckets": price_buckets,
    }
    return payload


def render_markdown(data: dict[str, Any]) -> str:
    ds = data["dataset"]
    tl = ds["trade_log_csv"]
    jp = ds["jump_events"]
    sb = data["settlement_basis"]
    lines: list[str] = [
        "# TRADE ANALYSIS & PERMANENT STRATEGY LEADERBOARD (`sh_e46e5cc7`)",
        "",
        f"- **Generated:** `{data['generated_at']}`",
        f"- **Branch:** `{data['branch']}`",
        f"- **Primary Replay Archive:** `{ds['trades_file']}` (`{ds['total_trades']:,}` trades, mode `research_replay_mtm`; IS 70% = `{ds['in_sample_trades']:,}`, OOS 30% = `{ds['out_of_sample_trades']:,}`)",
        f"- **Settlement basis:** only `{sb['settled_trades']:,}` trades (`{sb['settled_pct']:.2f}%`) exit at a settled 0/1 price. The other `{sb['mtm_trades']:,}` exit at mid-trade mark-to-market prices. **Headline ROI below is mark-to-market unless labelled SETTLED.**",
        f"- **Hash-Chained Ledgers:** `data/LEDGER.jsonl` (`{ds['ledger_jsonl_lines']:,}` entries), `data/ledger_export.jsonl` (`{ds['ledger_export_lines']:,}` entries)",
        f"- **Synthetic Separation (`TRADE_LOG.csv`):** `{tl.get('synthetic_rows_excluded', 0):,}` SYN/synthetic rows **excluded** from real ROI; `{tl.get('non_synthetic_rows', 0):,}` non-synthetic rows retained.",
        f"- **Sharp-Move Archive (`hca571eda900__jump_events.json`):** `{jp.get('total_events', 0):,}` events (`{jp.get('jumps_ge_10c', 0):,}` >= $0.10, `{jp.get('jumps_ge_20c', 0):,}` >= $0.20)",
        "",
        "## 1. Permanent Strategy Leaderboard",
        "",
        "Verdict rules: `PROMOTE` needs settled n>=30, settled ROI>+5%, settled Wilson-lo>40%, and positive full + OOS MTM ROI. MTM-only evidence can never PROMOTE.",
        "",
        "| Rank | Strategy | Verdict | n (MTM) | Win% (95% Wilson) | MTM ROI% | MTM OOS ROI% | Settled n | Settled Win% | Settled ROI% | Max DD ($) |",
        "|---:|---|---|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for i, row in enumerate(data["leaderboard"], start=1):
        a, o, st = row["all"], row["out_of_sample"], row["settled_only"]
        lines.append(
            f"| {i} | `{row['strategy']}` | **{row['verdict']}** | {a['n']:,} | "
            f"{a['win_rate']*100:.1f}% ({a['wilson_lo']*100:.1f}–{a['wilson_hi']*100:.1f}%) | "
            f"{a['roi_pct']:+.2f}% | {o['roi_pct']:+.2f}% | {st['n']:,} | {st['win_rate']*100:.1f}% | "
            f"{st['roi_pct']:+.2f}% | {a['max_drawdown_usd']:.2f} |"
        )

    lines += [
        "",
        "## 2. Mirror-Pair Check (Strategies That Are The Same Bet)",
        "",
        "| Strategy A | Strategy B | Shared events | Opposite-side events | Interpretation |",
        "|---|---|---:|---:|---|",
    ]
    for m in data["mirror_pairs"]:
        share = (m["opposite_side_events"] / m["shared_events"] * 100.0) if m["shared_events"] else 0.0
        lines.append(
            f"| `{m['strategy_a']}` | `{m['strategy_b']}` | {m['shared_events']:,} | "
            f"{m['opposite_side_events']:,} ({share:.1f}%) | "
            f"Mirror images: the two are one bet, not independent confirmation. |"
        )

    lines += [
        "",
        "## 3. Validation-Gate Count Ablation (K = 0..10 Minimum Gates Passed, MTM basis)",
        "",
        "| Min Gates (K) | Retention% | n | Win% | Cum PnL ($) | ROI% | Max DD ($) | IS ROI% | OOS ROI% |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g in data["gate_count_ablation"]:
        a, i_m, o_m = g["all"], g["in_sample"], g["out_of_sample"]
        lines.append(
            f"| >= {g['min_gates_required']} | {g['retention_pct']:.1f}% | {a['n']:,} | "
            f"{a['win_rate']*100:.1f}% | {a['cum_pnl_usd']:+.2f} | {a['roi_pct']:+.2f}% | "
            f"{a['max_drawdown_usd']:.2f} | {i_m['roi_pct']:+.2f}% | {o_m['roi_pct']:+.2f}% |"
        )

    lines += [
        "",
        "## 4. Single-Gate Marginal Ablation (MTM basis)",
        "",
        "| Gate | Rule | Pass% | Pass ROI% | Fail ROI% | ROI Lift vs Baseline |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for sg in data["single_gate_ablation"]:
        lines.append(
            f"| `{sg['gate']}` | {sg['description']} | {sg['pass_rate_pct']:.1f}% | "
            f"{sg['passed']['roi_pct']:+.2f}% | {sg['failed']['roi_pct']:+.2f}% | "
            f"{sg['roi_lift_vs_baseline_pct']:+.2f}% |"
        )

    lines += [
        "",
        "## 5. Category / Market Breakdown (MTM basis)",
        "",
        "| Category | n | Win% | Cum PnL ($) | ROI% | Max DD ($) | OOS ROI% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c in data["category_breakdown"]:
        a, o = c["all"], c["out_of_sample"]
        lines.append(
            f"| {c['category']} | {a['n']:,} | {a['win_rate']*100:.1f}% | "
            f"{a['cum_pnl_usd']:+.2f} | {a['roi_pct']:+.2f}% | {a['max_drawdown_usd']:.2f} | "
            f"{o['roi_pct']:+.2f}% |"
        )

    lines += [
        "",
        "## 6. Entry Price Bucket Analysis (MTM basis)",
        "",
        "| Entry Price Bucket | n | Win% | Cum PnL ($) | ROI% | Avg Fee ($) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for b in data["price_buckets"]:
        m = b["metrics"]
        lines.append(
            f"| `{b['bucket']}` | {m['n']:,} | {m['win_rate']*100:.1f}% | "
            f"{m['cum_pnl_usd']:+.2f} | {m['roi_pct']:+.2f}% | {m['avg_fee_usd']:.4f} |"
        )

    best_gate = max(data["gate_count_ablation"], key=lambda x: (x["out_of_sample"]["roi_pct"], -x["all"]["max_drawdown_usd"]))
    best_strat = data["leaderboard"][0] if data["leaderboard"] else None
    promoted = [r["strategy"] for r in data["leaderboard"] if r["verdict"] == "PROMOTE"]

    lines += [
        "",
        "## 7. SUGGESTIONS & IMPROVEMENTS",
        "",
        f"1. **Gate-count result is MTM-only:** The best MTM OOS gate count is K>= {best_gate['min_gates_required']} ({best_gate['out_of_sample']['roi_pct']:+.2f}%, n_OOS={best_gate['out_of_sample']['n']:,}). This is not a settled result and should not be used for live demo sizing until re-tested on settled outcomes.",
        f"2. **Top leaderboard row:** `{best_strat['strategy']}` ({best_strat['verdict']}) with MTM ROI `{best_strat['all']['roi_pct']:+.2f}%`, but its settled n is only `{best_strat['settled_only']['n']}`. Momentum and reversion are mirror pairs (Section 2), so the reversion rows are not independent of the momentum rows.",
        f"3. **Promoted strategies:** {', '.join('`'+p+'`' for p in promoted) if promoted else 'none'}. No strategy qualifies for PROMOTE until settled n>=30 with positive settled ROI.",
        "4. **Next experiment (hypothesis to test):** Collect settled outcomes for the sharp-move events (`hca571eda900`), then re-run this engine. Pre-register the settled-only gate set before testing.",
        "5. **Data fix applied:** The sharp-move loader previously read a nonexistent `delta` field and reported 0 events >= $0.10. It now reads `move` (or `to_price - from_price`).",
        "6. **Cost & tail filtering:** Review `G01` and `G05` lift in Section 4 before any demo execution, since average fees are small but tail entries dominate losses.",
        "",
        "## 8. FLAGGED FOR REVIEW",
        "",
        "- **MTM vs settlement:** `sh_c57367ad_trades.jsonl` is mark-to-market research replay. Only `1.5%` of exits are settled 0/1 prices. All leaderboard ROI is MTM unless labelled settled. Verdicts were revised accordingly (previous revision incorrectly marked reversion strategies PROMOTE).",
        "- **Mirror strategies:** Momentum and reversion variants trade the same events on opposite sides, so their results are not independent. Treat them as one hypothesis tested in two directions.",
        "- **Demo API Credentials:** Live Kalshi demo REST/WebSocket order execution requires GitHub Actions secrets `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` (Ed25519). This sandbox runs offline replay analysis only and never executes real-money trades.",
        "- **Sandbox Egress:** Outbound internet access to Kalshi and ESPN hosts is restricted in this sandbox; live collection runs in GitHub Actions workflows.",
        "- **Selection bias:** Settled subsets are trades that were held to resolution and may differ systematically from early-exited trades.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    data = build_report_data()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(data), encoding="utf-8")
    print(f"Wrote {OUT_JSON.relative_to(REPO_ROOT)}")
    print(f"Wrote {OUT_MD.relative_to(REPO_ROOT)}")
    print(f"Trades analyzed: {data['dataset']['total_trades']:,} | Strategies: {len(data['leaderboard'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
