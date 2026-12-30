#!/usr/bin/env python3
"""10-Gate Ablation, Every-Trade Reasoning, 1-Unit Sizing & 9-of-10 Parlay Study (sh_6ba32357).

Strictly read-only against data/savehumanity.db.
Writes:
  - data/sh_6ba32357__gate_ablation_results.json
  - reports/sh_6ba32357__TRADE_ANALYSIS_AND_GATE_ABLATION.md
"""
from __future__ import annotations

import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"
OUT_JSON = ROOT / "data" / "sh_6ba32357__gate_ablation_results.json"
OUT_MD = ROOT / "reports" / "sh_6ba32357__TRADE_ANALYSIS_AND_GATE_ABLATION.md"


def _connect_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def _correl_adjust_parlay_prob(probs: list[float], rho: float = 0.12) -> dict[str, float]:
    """Compare naive product vs simple correlation-adjusted joint probability.

    Uses a bounded pairwise-correlation multiplier as a transparent, deterministic
    baseline when empirical game-by-game covariance is unavailable.
    """
    naive = 1.0
    for p in probs:
        naive *= p
    k = len(probs)
    # Pairwise correlation factor (bounded in [0.5, 1.5])
    adj_factor = max(0.5, min(1.5, 1.0 + rho * (k * (k - 1) / 2.0) * 0.5))
    adjusted = max(0.0, min(1.0, naive * adj_factor))
    return {
        "legs": k,
        "rho_used": rho,
        "naive_product": round(naive, 6),
        "corr_adjusted": round(adjusted, 6),
        "naive_fair_odds_usd": round(naive, 4),
        "corr_fair_odds_usd": round(adjusted, 4),
    }


def analyze_gates_and_trades(db_path: Path = DB_PATH) -> dict[str, Any]:
    con = _connect_ro(db_path)
    try:
        signals = [dict(r) for r in con.execute("SELECT * FROM signals ORDER BY id ASC").fetchall()]
        gates = [dict(r) for r in con.execute("SELECT * FROM validation_gates ORDER BY signal_id, gate_name").fetchall()]
        trades = [dict(r) for r in con.execute("SELECT * FROM trades ORDER BY id ASC").fetchall()]
        players = [dict(r) for r in con.execute("SELECT * FROM players ORDER BY player_id ASC").fetchall()]
    finally:
        con.close()

    gates_by_sig: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for g in gates:
        gates_by_sig[int(g["signal_id"])].append(g)

    # Pass count distribution
    pass_count_dist: Counter[int] = Counter()
    eligible_75 = 0  # >= 8 of 10 (or >= 75% of evaluated gates)
    eligible_strict = 0  # 100% of evaluated gates
    for s in signals:
        sid = int(s["id"])
        sg = gates_by_sig.get(sid, [])
        if not sg:
            continue
        passed_n = sum(1 for x in sg if x["passed"])
        pass_count_dist[passed_n] += 1
        if passed_n / len(sg) >= 0.75:
            eligible_75 += 1
        if passed_n == len(sg):
            eligible_strict += 1

    # Single-gate ablation: how many signals cross >=75% if gate G is dropped?
    all_gate_names = sorted({g["gate_name"] for g in gates})
    ablation = []
    for gname in all_gate_names:
        crossed_75 = 0
        failed_here = 0
        for s in signals:
            sid = int(s["id"])
            sg = gates_by_sig.get(sid, [])
            if not sg:
                continue
            for x in sg:
                if x["gate_name"] == gname and not x["passed"]:
                    failed_here += 1
            kept = [x for x in sg if x["gate_name"] != gname]
            if not kept:
                continue
            if sum(1 for x in kept if x["passed"]) / len(kept) >= 0.75:
                crossed_75 += 1
        ablation.append(
            {
                "dropped_gate": gname,
                "times_failed": failed_here,
                "eligible_75_without_gate": crossed_75,
                "delta_vs_baseline": crossed_75 - eligible_75,
            }
        )
    ablation.sort(key=lambda r: (-r["delta_vs_baseline"], -r["times_failed"], r["dropped_gate"]))

    # Signal decision & 1-unit sizing distribution
    decision_counts = Counter(str(s.get("decision") or "unknown") for s in signals)
    ev_vals = [float(s["ev_per_contract"]) for s in signals if s.get("ev_per_contract") is not None]
    unit_buckets = Counter(
        round(float(s["units"]), 2) if s.get("units") is not None else None for s in signals
    )

    # Every-trade reasoning table
    sig_by_id = {int(s["id"]): s for s in signals}
    trade_details = []
    for t in trades:
        sid = int(t["signal_id"]) if t.get("signal_id") is not None else None
        sig = sig_by_id.get(sid) if sid is not None else None
        sg = gates_by_sig.get(sid, []) if sid is not None else []
        passed_names = [x["gate_name"] for x in sg if x["passed"]]
        failed_names = [x["gate_name"] for x in sg if not x["passed"]]
        trade_details.append(
            {
                "trade_id": t["id"],
                "signal_id": sid,
                "ticker": t["ticker"],
                "side": t["side"],
                "category": t["category"],
                "league": t["league"],
                "strategy_id": t["strategy_id"],
                "status": t["status"],
                "contracts": t["contracts"],
                "price_usd": t["price_usd"],
                "units": t["units"],
                "ev_per_contract": round(float(sig["ev_per_contract"]), 4) if sig and sig.get("ev_per_contract") is not None else None,
                "model_prob": round(float(sig["model_prob"]), 4) if sig and sig.get("model_prob") is not None else None,
                "market_prob": round(float(sig["market_prob"]), 4) if sig and sig.get("market_prob") is not None else None,
                "gates_passed": f"{len(passed_names)}/{len(sg)}",
                "failed_gates": failed_names,
            }
        )

    # 9-of-10 player props screen
    nine_of_ten = []
    for p in players:
        raw = p.get("last10_over_counts")
        if raw is None:
            continue
        try:
            count = int(raw)
        except (ValueError, TypeError):
            continue
        if count >= 9:
            nine_of_ten.append(
                {
                    "player_id": p["player_id"],
                    "name": p["name"],
                    "team": p["team"],
                    "league": p["league"],
                    "season_ppg": p["season_ppg"],
                    "career_ppg": p["career_ppg"],
                    "last10_over_counts": count,
                    "est_single_leg_prob": round(min(0.92, count / 10.0), 3),
                }
            )
    nine_of_ten.sort(key=lambda r: (-r["last10_over_counts"], -(r["season_ppg"] or 0)))

    parlays = []
    if len(nine_of_ten) >= 2:
        for k in (2, 3):
            if len(nine_of_ten) >= k:
                legs = nine_of_ten[:k]
                probs = [x["est_single_leg_prob"] for x in legs]
                parlays.append(
                    {
                        "legs_players": [f"{x['name']} ({x['team']})" for x in legs],
                        **_correl_adjust_parlay_prob(probs, rho=0.12),
                    }
                )

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "signals_total": len(signals),
        "eligible_75_pct": eligible_75,
        "eligible_strict_100_pct": eligible_strict,
        "pass_count_distribution": {str(k): v for k, v in sorted(pass_count_dist.items())},
        "decision_counts": dict(decision_counts),
        "unit_buckets": {str(k): v for k, v in sorted(unit_buckets.items(), key=lambda kv: str(kv[0]))},
        "mean_ev_per_contract": round(sum(ev_vals) / len(ev_vals), 4) if ev_vals else None,
        "gate_ablation": ablation,
        "trades": trade_details,
        "nine_of_ten_players_count": len(nine_of_ten),
        "nine_of_ten_players_sample": nine_of_ten[:15],
        "parlay_pricing_examples": parlays,
    }


def render_md(d: dict[str, Any]) -> str:
    lines = [
        "# Trade Analysis, 10-Gate Ablation & 9-of-10 Parlay Study (`sh_6ba32357`)",
        "",
        f"- **Generated (UTC):** `{d['generated_at_utc']}`",
        "- **Branch / Claim:** `arena/6ba32357-savehumanity` / [#208](https://github.com/bendiggity33-byte/SaveHumanity/issues/208)",
        "- **Data source:** Read-only `data/savehumanity.db`.",
        "",
        "## 1. Signal Funnel & 75% Validation Gate Threshold",
        "",
        f"- **Total signals evaluated:** {d['signals_total']}",
        f"- **Eligible at ≥75% gate pass rate:** {d['eligible_75_pct']}",
        f"- **Eligible at strict 100% gate pass rate:** {d['eligible_strict_100_pct']}",
        f"- **Recorded decisions:** `{json.dumps(d['decision_counts'])}`",
        f"- **Mean EV per contract:** {d['mean_ev_per_contract']}",
        f"- **Gates-passed histogram:** `{json.dumps(d['pass_count_distribution'])}`",
        f"- **1-unit sizing distribution:** `{json.dumps(d['unit_buckets'])}`",
        "",
        "## 2. Single-Gate Ablation (Bottleneck Ranking)",
        "",
        "| Dropped Gate | Times Failed | Eligible ≥75% Without Gate | Delta vs Baseline |",
        "|---|---:|---:|---:|",
    ]
    for a in d["gate_ablation"]:
        lines.append(
            f"| `{a['dropped_gate']}` | {a['times_failed']} | {a['eligible_75_without_gate']} | +{a['delta_vs_baseline']} |"
        )

    lines += [
        "",
        "## 3. Every Demo Trade Reasoning Table",
        "",
        "| ID | Ticker | Side | Category | Strategy | Status | Contracts | Price (USD) | Units | EV | Gates | Failed Gates |",
        "|---:|---|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for t in d["trades"]:
        fg = ", ".join(t["failed_gates"]) if t["failed_gates"] else "none"
        ev = f"{t['ev_per_contract']:.4f}" if t["ev_per_contract"] is not None else "n/a"
        lines.append(
            f"| {t['trade_id']} | `{t['ticker']}` | {t['side']} | {t['category']} | `{t['strategy_id']}` | "
            f"{t['status']} | {t['contracts']} | {t['price_usd']} | {t['units']} | {ev} | {t['gates_passed']} | {fg} |"
        )

    lines += [
        "",
        "## 4. Daily 9-of-10 Player Props Parlay Screen (Naive vs Correlation-Adjusted)",
        "",
        f"- **Players clearing ≥9/10 last games in DB snapshot:** {d['nine_of_ten_players_count']}",
        "",
    ]
    if d["parlay_pricing_examples"]:
        lines += [
            "| Legs | Players | Naive Product (USD) | Corr-Adjusted (`rho=0.12`) (USD) |",
            "|---:|---|---:|---:|",
        ]
        for p in d["parlay_pricing_examples"]:
            lines.append(
                f"| {p['legs']} | {', '.join(p['legs_players'])} | {p['naive_fair_odds_usd']:.4f} | {p['corr_fair_odds_usd']:.4f} |"
            )
    else:
        lines.append("_No ≥2 players with `last10_over_counts >= 9` found in this DB snapshot._")

    lines += [
        "",
        "## 5. Flagged for Review / Limitations",
        "",
        "- Correlation multiplier (`rho=0.12`) is a deterministic placeholder prior until `player_game_stats` is populated with game-by-game box scores for empirical covariance estimation.",
        "- Demo trades in `data/savehumanity.db` have not yet been settled (`settlements` table has 0 rows), so realized ROI cannot yet be computed from this snapshot.",
        "- Zero new live or demo POST orders were placed by this script.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    payload = analyze_gates_and_trades(DB_PATH)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_md(payload), encoding="utf-8")
    sha = hashlib.sha256(OUT_JSON.read_bytes()).hexdigest()[:16]
    print(f"Wrote {OUT_JSON} (sha256:{sha})")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
