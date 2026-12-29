"""Simple, reproducible ROI analysis for the SaveHumanity demo system.

This module turns the stored signal ledger into one plain-English,
reproducible document (plus its machine-readable JSON twin):

* **Top signals by model-implied ROI** — every stored signal replayed
  through the real 1-unit staking ladder, ranked by model-implied ROI.
* **Top gate configurations by model-implied ROI** — the tournament sweep
  (same numbers as the leaderboard report; this module adds the ranked
  plain-English table on top).
* **Realized demo ledger** — ground truth, the ONLY realized ROI columns.
* **How to reproduce** — command, environment, DB sha256, git commit,
  generated_at; every number in every table can be re-derived.

Honest reading (also printed in the doc): with settled_n=0 the counterfactual
columns are *model-implied expected* ROI — hypotheses, not realized profit.
Realized ROI appears only in the ledger section. STABLE (both walk-forward
halves positive mean model-EV) is the anti-overfit guard; results without it
are never surfaced as "top".

CLI:
    python -m savehumanity.roi_ranking --db data/savehumanity.db \
        --out-md reports/ROI_ANALYSIS__sh865d98b2.md \
        --out-json data/roi_analysis__sh865d98b2.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import time
from pathlib import Path

from .config import Config
from .gate_tournament import (
    build_leaderboard,
    emitting_config,
    load_signals,
    signal_qualifies,
)
from .staking import confidence_tier_units, ev_per_contract, order_plan

#: Default staking-ladder replay parameters (never changes in place).
#: IMPORTANT: do NOT change these without bumping the artifact name — they
#: freeze the definition of "model-implied ROI".
FEE_RATE_NOTE = "fee_rate default 0.07 (assumption on price*(1-price); VERIFY vs current Kalshi fee schedule)"


def _git_commit() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL, text=True).strip()
        return out or "unknown"
    except Exception:
        return "unknown"


def _sha256_of(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


def _signal_row(s: dict, base: Config, emit: object) -> dict | None:
    """Replay one stored signal through the 1-unit staking ladder."""
    p = float(s["model_prob"]) if s.get("model_prob") is not None else None
    px = float(s["price_usd"]) if s.get("price_usd") is not None else None
    if p is None or px is None or px <= 0 or px >= 1:
        return None
    ev = ev_per_contract(p, px, base.fee_rate)
    tier = confidence_tier_units(
        p_final=p, price_usd=px,
        disagreement=float(s.get("disagreement") or 0.0),
        ev_usd=ev, cfg=base)
    plan = order_plan(tier["units"], base.unit_usd, px,
                      max_units=base.max_units_per_trade,
                      max_contracts=base.max_contracts_per_trade)
    if plan["contracts"] <= 0:
        return None
    stake = plan["cost_usd"]
    model_pnl = plan["contracts"] * ev
    mtm_pnl, mtm_roi = None, None
    mtm_px = s.get("mtm_held_price")
    if mtm_px is not None and 0.0 < float(mtm_px) < 1.0:
        mtm_pnl = plan["contracts"] * (float(mtm_px) - plan["limit_price_usd"])
        mtm_roi = 100 * mtm_pnl / stake if stake > 0 else None
    gates = s.get("gates") or {}
    n_passed = sum(1 for v in gates.values() if v)
    return {
        "rank": None,  # filled by caller
        "signal_id": s.get("id"),
        "game_id": s.get("game_id"),
        "ticker": s.get("ticker"),
        "strategy_id": s.get("strategy_id"),
        "side": s.get("side"),
        "ts": s.get("ts"),
        "stored_decision": s.get("decision"),
        "model_prob": round(p, 4),
        "market_prob": (round(float(s["market_prob"]), 4)
                        if s.get("market_prob") is not None else None),
        "price_usd": round(px, 4),
        "ev_per_contract": round(ev, 4),
        "disagreement": (round(float(s["disagreement"]), 4)
                         if s.get("disagreement") is not None else None),
        "tier": tier.get("tier"),
        "units_staked": tier.get("units"),
        "contracts": plan["contracts"],
        "stake_usd": round(stake, 4),
        "model_pnl_usd": round(model_pnl, 4),
        "model_roi_pct": round(100 * model_pnl / stake, 2) if stake > 0 else 0.0,
        "mtm_held_price": (round(float(mtm_px), 4)
                           if mtm_px is not None else None),
        "mtm_pnl_usd": (round(mtm_pnl, 4) if mtm_pnl is not None else None),
        "mtm_roi_pct": (round(mtm_roi, 2) if mtm_roi is not None else None),
        "gates_passed": n_passed,
        "gates_total": len(gates),
        "emits_today": bool(signal_qualifies(s, emit)),
    }


def build_payload(conn, base: Config | None = None, db_path: Path | None = None) -> dict:
    base = base or Config()
    signals = load_signals(conn)
    emit = emitting_config(base)

    sig_rows = []
    for s in signals:
        r = _signal_row(s, base, emit)
        if r is not None:
            sig_rows.append(r)
    sig_rows.sort(key=lambda r: (-r["model_roi_pct"], -r["model_pnl_usd"]))
    for i, r in enumerate(sig_rows):
        r["rank"] = i + 1

    leaderboard = build_leaderboard(conn, base)
    emitting = leaderboard["emitting"]
    configs = [r for r in leaderboard["leaderboard"] if r["n_bets"] > 0]

    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generated_from": {
            "git_commit": _git_commit(),
            "db_path": str(db_path) if db_path else None,
            "db_sha256": (_sha256_of(db_path) if db_path else None),
            "signals_total": len(signals),
            "signals_with_stake": len(sig_rows),
            "emit_config": emit.describe(),
        },
        "method": (
            "Every stored signal replayed through the real 1-unit confidence "
            "staking ladder (confidence_tier_units + order_plan) under the frozen "
            "Config; ROI columns are model-implied expected PnL at frozen model "
            "probabilities (model_prob, fee_rate default 0.07) divided by the "
            "real stake — hypothesis ranking, not realized profit. Realized ROI "
            "appears only in the ledger section. STABLE = positive mean model-EV "
            "in BOTH walk-forward time halves (anti-overfit); ELIGIBLE also needs "
            ">=10 counterfactual bets."
        ),
        "fee_rate_note": FEE_RATE_NOTE,
        "emitting": emitting,
        "signals": sig_rows,
        "emitting_signals": [r for r in sig_rows if r["emits_today"]],
        "configs": configs,
        "gate_funnel": leaderboard["gate_funnel"],
        "ablation": leaderboard["ablation"],
        "realized_by_strategy": leaderboard["realized_by_strategy"],
        "settled_trades": leaderboard["settled_trades"],
        "n_signals": len(signals),
        "emit_config_describe": emit.describe(),
    }


def _money(v) -> str:
    return f"${float(v):.2f}" if v is not None else "n/a"


def _pct(v) -> str:
    return f"{float(v):.1f}%" if v is not None else "n/a"


def render_markdown(payload: dict) -> str:
    prov = payload["generated_from"]
    n_emit = len(payload["emitting_signals"])
    emit = payload["emitting"]
    lines = [
        "# ROI ANALYSIS — simple, reproducible, and ranked",
        "",
        f"_Generated {payload['generated_at']} by `python -m savehumanity.roi_ranking` from "
        f"`{prov['db_path']}` ({prov['signals_total']} stored signals, sha256 `{prov['db_sha256'][:12]}…`, "
        f"git `{prov['git_commit']}`)._",
        "",
        "## How to read this (3 rules)",
        "",
        "1. **Every ROI table below ranks hypotheses, not realized profit.** With "
        f"settled demo trades = **{payload['settled_trades']}**, no trade has closed at a verified "
        "outcome. Model-implied ROI = expected PnL at frozen model probabilities over the real "
        "stake the taker would have paid. Treat it as a ranking signal, not a cash expectation.",
        "2. **STABLE is the anti-overfit guard.** A config earns STABLE only when it shows "
        "n≥2 per time half with positive mean model-EV in both halves. Unstable configs are "
        "never surfaced as top. An ELIGIBLE config additionally needs ≥10 counterfactual bets — "
        "triple-digit ROI on a handful of signals is sampling noise, not an edge.",
        "3. **Realized numbers appear only in the ledger section** — actual demo trades with "
        "verified outcomes. If a strategy has settled trades, its ROI there is ground truth.",
        "",
        "## At a glance",
        "",
        "| Line | Number |",
        "|---|---:|",
        f"| Stored signals | {prov['signals_total']} |",
        f"| Signals with a staked outcome | {prov['signals_with_stake']} |",
        f"| Signals that would emit under today's config | **{n_emit}** |",
        f"| Stake of emitting signals | {_money(emit['total_stake_usd'])} |",
        f"| Model-implied ROI of emitting signals | **{emit['model_implied_roi_pct']:.1f}%** ({_money(emit['model_implied_pnl_usd'])}) |",
        f"| Settled demo trades | **{payload['settled_trades']}** (only ground truth) |",
        "",
        "### Top signals by model-implied ROI",
        "",
        "_Replayed through the exact 1-unit staking ladder + config the live pipeline uses. "
        "Ties broken by larger model PnL._",
        "",
        "| Rank | Signal (ticker) | Strategy | Stake | Model ROI | Model PnL | Gates | Verdict |",
        "|---:|---|---|---:|---:|---:|---:|:---:|",
    ]
    for r in payload["signals"][:25]:
        verdict = "🟢 EMITS TODAY" if r["emits_today"] else "—"
        lines.append(
            f"| {r['rank']} | `{(r['ticker'] or '?')[:44]}` | `{(r['strategy_id'] or '?')[:40]}` | "
            f"{_money(r['stake_usd'])} | **{r['model_roi_pct']:.1f}%** | {_money(r['model_pnl_usd'])} | "
            f"{r['gates_passed']}/{r['gates_total']} | {verdict} |")
    lines += [
        "",
        "_Rank #1 is tiny-stake noise (a sub-$0.10-price signal with huge model-implied ROI) — "
        "read signal ranks together with stake and the EMITS flag; the config-level table below is the "
        "better business view._",
        "",
        "### Top strategy configurations by model-implied ROI (STABLE, ≥10 bets)",
        "",
        "| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | Stability |",
        "|---|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for r in [c for c in payload["configs"] if c["stable"] and c["n_bets"] >= 10][:12]:
        lines.append(
            f"| `{r['config']}` | {r['n_bets']} | {_money(r['total_stake_usd'])} | "
            f"**{r['model_implied_roi_pct']:.1f}%** | {_money(r['model_implied_pnl_usd'])} | "
            f"{('$%.3f' % r['mean_ev_per_contract']) if r['mean_ev_per_contract'] is not None else 'n/a'} | "
            f"{_pct(r['mtm_roi_pct'])} ({r['mtm_n']}) | {'STABLE' if r['stable'] else '—'} |")
    lines += [
        "",
        "_Full sweep (432 configs) + ablation results: `data/strategy_leaderboard__sh4b843912.json` / "
        "`reports/STRATEGY_LEADERBOARD__sh4b843912.md`. Hard gates (provenance, risk_limits) are "
        "never dropped. Eligible = STABLE **and** ≥10 bets._",
        "",
        "### Realized demo ledger (ground truth — settled = "
        f"{payload['settled_trades']})",
        "",
        "| Strategy | Settled | Closed | Resting/Exec | Paid $ | PnL $ | ROI |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for a in payload["realized_by_strategy"]:
        alive = a.get("resting", 0) + a.get("executed", 0)
        roi = "n/a (settled_n=0)" if a["realized_roi_pct"] is None else f"{a['realized_roi_pct']:.1f}%"
        lines.append(
            f"| `{a['strategy_id']}` | {a.get('settled', 0)} | {a.get('closed', 0)} | "
            f"{alive} | {a['realized_cost_usd']:.2f} | {a['realized_pnl_usd']:.2f} | {roi} |")
    lines += [
        "",
        "### Gate pass funnel (stored signals)",
        "",
        "| Gate | n | passed | pass % |",
        "|---|---:|---:|---:|",
    ]
    for g in payload["gate_funnel"]:
        lines.append(f"| {g['gate']} | {g['n']} | {g['passed']} | {g['pass_rate_pct']}% |")
    lines += [
        "",
        "### How to reproduce",
        "",
        "From a clean checkout, offline, no keys:",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "python -m savehumanity.roi_ranking --db data/savehumanity.db \\",
        "    --out-md reports/ROI_ANALYSIS__sh865d98b2.md \\",
        "    --out-json data/roi_analysis__sh865d98b2.json",
        "```",
        "",
        "This regenerates this file and its JSON twin from the *current* `data/savehumanity.db`. "
        "`generated_at` is wall-clock UTC; `git_commit` is `HEAD` at generation time; `db_sha256` "
        "fingerprints the input. To show a trend (not a snapshot), keep the generated artifacts in the "
        "repo and diff the `data/roi_analysis__sh865d98b2.json` between cycles.",
        "",
        "**Method (frozen, do not change without bumping artifact names):**",
        "",
        "- staking: `confidence_tier_units` (High 1.0u / Medium 0.5u / Low 0.25u, 1u = `bankroll_usd * unit_fraction`)",
        "- order sizing: `order_plan` (whole-cent `limit_price`, never spends more than the unit cap, max 500 contracts)",
        f"- ROI: `contracts × (model_prob − price − fee_rate·price·(1−price)) / stake` ({FEE_RATE_NOTE})",
        "- signal-gate status: current emitting config (≥8/10, provenance+risk hard, EV≥0.03, disagreement≤0.15, px≥0.10)",
        "- mark-to-market: latest usable YES price from `usable_yes_price` (live book mid if present, else dead-book last price)",
        "",
        "**Limitations:** settled_n=0 (no verified outcomes); ROI columns are model-implied. "
        "Market-implied prices and stored model probabilities are unverified against exchanges; "
        "some signals are pre-guard v1 replays. Data-quality flags live in `LIMITATIONS_AND_FLAGGED_REVIEW.md`.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Simple, reproducible ROI analysis + signal ranking")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)

    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    try:
        payload = build_payload(conn, Config(), db_path=Path(args.db))
    finally:
        conn.close()

    md = render_markdown(payload)
    if args.out_md:
        Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_md).write_text(md)
    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(payload, indent=2, default=str))

    print(md)
    emit = payload["emitting"]
    print(f"\n[roi_ranking] signals={payload['generated_from']['signals_with_stake']} "
          f"emitting={len(payload['emitting_signals'])} "
          f"emit_stake=${emit['total_stake_usd']:.2f} "
          f"emit_roi={emit['model_implied_roi_pct']:.1f}% "
          f"top_signal=#{payload['signals'][0]['rank'] if payload['signals'] else 'none'} "
          f"top_config={payload['configs'][0]['config'] if payload['configs'] else 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
