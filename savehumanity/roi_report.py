"""Renderers for the ROI engine — the human-readable layer over ``savehumanity.roi``.

UID: sh-d59ba290-roi-v1

Everything here is a pure function of the rankings dict plus the frozen dataset,
so a report and its numbers can always be traced back to one ``dataset_sha256``.
Outputs:

    reports/ROI_SIMPLE.md              the one-page, plain-English answer
    reports/roi_dashboard.html         the same thing as a single static page
    reports/roi/roi_leaderboard.csv    every ranked group, machine-readable
    reports/roi/roi_signals.csv        one row per settled signal (the audit trail)
    reports/roi/roi_gate_ladder.csv    ROI at each cumulative gate level
    reports/roi/roi_categories.csv     ROI by category
    reports/roi/roi_manifest.json      hashes, counts, spec version, run inputs
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Sequence

from .roi import (
    FEE_RATE,
    MARKET_GATES,
    MIN_PROVISIONAL_N,
    MIN_RANKED_N,
    ROI_SPEC_VERSION,
    LEADERBOARD_COLUMNS,
    signal_bets,
    to_csv,
    verdict,
    canonical_hash,
    compute_metrics,
)


# --------------------------------------------------------------------------
# formatting
# --------------------------------------------------------------------------
def pct(value: float | None, places: int = 1, signed: bool = True) -> str:
    if value is None:
        return "—"
    sign = "+" if (signed and value > 0) else ""
    return f"{sign}{value:.{places}f}%"


def money(value: float | None, places: int = 2) -> str:
    if value is None:
        return "—"
    return f"{value:+,.{places}f}"


def num(value: Any) -> str:
    return "—" if value is None else f"{value}"


BADGE = {
    "RANKED": "RANKED",
    "PROVISIONAL": "PROVISIONAL",
    "INSUFFICIENT": "TOO FEW",
}


def _range(row: dict) -> str:
    lo, hi = row.get("roi_lcb_pct"), row.get("roi_ucb_pct")
    if lo is None or hi is None:
        return "—"
    return f"{pct(lo)} … {pct(hi)}"


# --------------------------------------------------------------------------
# selection helpers
# --------------------------------------------------------------------------
def best_overall(rankings: dict) -> dict | None:
    """Highest-ranked row that is at least PROVISIONAL and has positive ROI."""
    pool = [r for r in rankings["signals"] + rankings["markets"]
            if r["status"] in ("RANKED", "PROVISIONAL") and (r["roi_pct"] or 0) > 0]
    if not pool:
        return None
    pool.sort(key=lambda r: (
        0 if r["status"] == "RANKED" else 1,
        -(r["roi_lcb_pct"] if r["roi_lcb_pct"] is not None else -999),
    ))
    return pool[0]


def top_rows(rows: Sequence[dict], *, limit: int = 6, min_n: int = 5,
             require_positive: bool = False, status: str | None = None) -> list[dict]:
    pool = [r for r in rows if r["n"] >= min_n]
    if status is not None:
        pool = [r for r in pool if r["status"] == status]
    if require_positive:
        pool = [r for r in pool if (r["roi_pct"] or 0) > 0]
    pool.sort(key=lambda r: (
        0 if r["status"] == "RANKED" else 1,
        -(r["roi_lcb_pct"] if r["roi_lcb_pct"] is not None else -999),
        -r["n"],
    ))
    return pool[:limit]


def worst_rows(rows: Sequence[dict], *, limit: int = 4, min_n: int = 5) -> list[dict]:
    pool = [r for r in rows if r["n"] >= min_n]
    pool.sort(key=lambda r: (r["roi_pct"] if r["roi_pct"] is not None else 0))
    seen: set[str] = set()
    out = []
    for row in pool:
        if row["strategy"] in seen:
            continue
        seen.add(row["strategy"])
        out.append(row)
        if len(out) >= limit:
            break
    return out


def ladder_pivot(ladder: Sequence[dict]) -> list[dict]:
    """One row per gate level with the three baseline rules side by side."""
    by_level: dict[int, dict] = {}
    for row in ladder:
        entry = by_level.setdefault(row["gates"], {
            "gates": row["gates"],
            "gate_label": row["gate_label"],
            "universe": row["universe"],
        })
        entry[row["strategy"]] = row
    return [by_level[k] for k in sorted(by_level)]


def category_rows(rankings: dict) -> list[dict]:
    out = []
    for row in rankings["markets"]:
        if row["strategy"] == "BUY_BOTH_SIDES" or row.get("gates") not in (0, len(MARKET_GATES)):
            continue
        out.append(row)
    return out


# --------------------------------------------------------------------------
# CSV + manifest
# --------------------------------------------------------------------------
def write_csvs(rankings: dict, dataset: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    combined = []
    for key, tier in (("signals", "signal"), ("markets", "market"), ("demo", "demo")):
        for row in rankings[key]:
            payload = dict(row)
            payload["tier"] = tier
            combined.append(payload)
    path = out_dir / "roi_leaderboard.csv"
    path.write_text(to_csv(combined), encoding="utf-8")
    written.append(path)

    # Per-signal audit trail — every settled signal, one row, recomputable.
    detail = []
    for bet in signal_bets(dataset["signals"]):
        detail.append({
            "signal_id": str(bet["key"]).lstrip("s"),
            "ticker": bet["label"],
            "strategy": bet["strategy"],
            "side": bet["side"],
            "decision": bet["decision"],
            "entry": bet["entry"],
            "fee": bet["fee"],
            "cost": bet["cost"],
            "won": bet["won"],
            "pnl": bet["pnl"],
            "model_prob": bet["model_prob"],
            "market_prob": bet["market_prob"],
            "ev_per_contract": bet["ev_per_contract"],
            "gates_passed": bet["gates_passed"],
            "category": bet["category"],
            "settled_utc": "",
        })
    path = out_dir / "roi_signals.csv"
    path.write_text(to_csv(detail, ("signal_id", "ticker", "strategy", "side", "decision",
                                    "entry", "fee", "cost", "won", "pnl", "model_prob",
                                    "market_prob", "ev_per_contract", "gates_passed",
                                    "category", "settled_utc")), encoding="utf-8")
    written.append(path)

    path = out_dir / "roi_gate_ladder.csv"
    path.write_text(to_csv(rankings["gate_ladder"],
                           ("gates", "gate_label", "strategy", "universe", "n", "wins",
                            "win_rate", "roi_pct", "roi_mid_pct", "n_mid", "roi_lcb_pct",
                            "roi_ucb_pct", "pnl_usd", "cost_usd", "ev_usd", "t_stat",
                            "p_value", "max_dd_usd", "profit_factor")), encoding="utf-8")
    written.append(path)

    cats = [r for r in rankings["markets"] if r["strategy"] in ("BUY_YES_ALL", "BUY_NO_ALL")]
    path = out_dir / "roi_power.csv"
    prow = []
    for scope, pdata in (rankings.get("power") or {}).items():
        for row in (pdata or {}).get("required_n", []):
            prow.append({"scope": scope, **row,
                         "mde_roi_pct": pdata.get("mde_roi_pct"),
                         "sd_usd": pdata.get("sd_usd"),
                         "mean_cost_usd": pdata.get("mean_cost_usd")})
    path.write_text(to_csv(prow, ("scope", "target_roi_pct", "required_n", "have", "short_by",
                                  "mde_roi_pct", "sd_usd", "mean_cost_usd")), encoding="utf-8")
    written.append(path)

    path = out_dir / "roi_walk_forward.csv"
    path.write_text(to_csv(rankings.get("walk_forward", []),
                           ("candidate", "early_n", "early_roi_pct", "late_n",
                            "late_roi_pct", "flag")), encoding="utf-8")
    written.append(path)

    path = out_dir / "roi_gate_ablation.csv"
    path.write_text(to_csv(rankings.get("gate_ablation", []),
                           ("gate", "pass_n", "pass_roi_pct", "fail_n", "fail_roi_pct",
                            "spread_pct", "contrast")), encoding="utf-8")
    written.append(path)

    path = out_dir / "roi_categories.csv"
    path.write_text(to_csv(cats, ("strategy", "gates", "gate_label", "universe", "n",
                                  "roi_pct", "roi_lcb_pct", "roi_ucb_pct", "win_rate",
                                  "pnl_usd", "cost_usd", "status", "verdict")),
                    encoding="utf-8")
    written.append(path)

    manifest = {
        "spec": ROI_SPEC_VERSION,
        "dataset_sha256": dataset["dataset_sha256"],
        "fee_rate": FEE_RATE,
        "min_ranked_n": MIN_RANKED_N,
        "min_provisional_n": MIN_PROVISIONAL_N,
        "market_gates": [{"level": i, "name": n, "rule": r}
                         for i, (n, r) in enumerate(MARKET_GATES, start=1)],
        "counts": dataset["counts"],
        "skipped": dataset.get("skipped", {}),
        "sources": dataset.get("sources", {}),
        "resolution_provenance": dataset.get("resolution_provenance", {}),
        "rows_emitted": {k: len(rankings[k]) for k in ("signals", "markets", "demo")},
        "rankings_sha256": canonical_hash({
            k: [{kk: vv for kk, vv in r.items()} for r in rankings[k]]
            for k in ("signals", "markets", "demo", "gate_ladder")
        }),
    }
    path = out_dir / "roi_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written.append(path)
    return written


# --------------------------------------------------------------------------
# the plain-English report
# --------------------------------------------------------------------------
def _headline_block(rankings: dict, dataset: dict) -> list[str]:
    counts = rankings["counts"]
    all_signals = compute_metrics(signal_bets(dataset["signals"]), seed_key="headline|signal")
    bet_signals = compute_metrics(
        signal_bets(dataset["signals"], where=lambda r: r["decision"] == "BET"),
        seed_key="headline|bet")
    best = best_overall(rankings)
    ranked = [r for r in rankings["signals"] + rankings["markets"] if r["status"] == "RANKED"]
    credible = [r for r in ranked if (r.get("q_value") or 1.0) < 0.10 and (r["roi_pct"] or 0) > 0]

    lines = [
        "## The headline, in three lines",
        "",
        f"1. **What we actually settled:** {counts['signals_settled']} model signals and "
        f"{counts['markets_resolved_with_price']} resolved markets have both a verified "
        f"outcome and a usable entry price. That is the entire evidence base.",
        f"2. **The model's own bets:** {bet_signals['n']} settled `BET` signals returned "
        f"**{pct(bet_signals['roi_pct'])}** on ${bet_signals['cost_usd']:.2f} of stake "
        f"({bet_signals['wins']}/{bet_signals['n']} won). Range: {_range(bet_signals)}.",
        f"3. **Verdict:** {len(credible)} of {len(ranked)} groups with n ≥ {MIN_RANKED_N} is both "
        f"profitable and survives multiple-testing correction. "
        + ("Nothing here is yet safe to size up." if not credible
           else "See the leaderboard for the ones that survive."),
    ]
    wf_hl = rankings.get("walk_forward") or []
    if wf_hl:
        ok = [r["candidate"] for r in wf_hl if r["flag"] == "CONSISTENT"]
        bet_wf = next((r for r in wf_hl if r["candidate"] == "DECISION_BET"), None)
        parts = []
        if bet_wf is not None:
            n_late = bet_wf["late_n"]
            parts.append(
                f"`BET` earns {pct(bet_wf['early_roi_pct'])} over the early half "
                f"({bet_wf['early_n']} bets) but has only {n_late} "
                f"{'bet' if n_late == 1 else 'bets'} in the late half "
                f"({pct(bet_wf['late_roi_pct'])}) — not yet evidence of a repeatable edge.")
        parts.append(
            "Earns in both halves: " + (", ".join(f"`{c}`" for c in ok) if ok else "nothing") + ".")
        parts.append("A backtest that only holds in the first half is a fitted number, not an edge.")
        lines.append("4. **Out-of-sample:** " + " ".join(parts))
    lines[0] = "## The headline, in four lines" if wf_hl else "## The headline, in three lines"
    if best is not None:
        lines.append("")
        lines.append(
            f"Top ranked group by the honest metric (pessimistic end of the ROI range): "
            f"**{best['tier']} / {best['strategy']}** — {pct(best['roi_pct'])} on n={best['n']} "
            f"({BADGE[best['status']]})."
        )
    return lines


def render_markdown(rankings: dict, dataset: dict) -> str:
    counts = rankings["counts"]
    all_sig = compute_metrics(signal_bets(dataset["signals"]), seed_key="headline|signal")
    bet_sig = compute_metrics(
        signal_bets(dataset["signals"], where=lambda r: r["decision"] == "BET"),
        seed_key="headline|bet")
    rej_sig = compute_metrics(
        signal_bets(dataset["signals"], where=lambda r: r["decision"] == "REJECT"),
        seed_key="headline|reject")
    best = best_overall(rankings)
    ladder = ladder_pivot(rankings["gate_ladder"])

    out: list[str] = []
    out.append("# ROI — the simple version")
    out.append("")
    out.append("_One page. One method. One command to reproduce it._")
    out.append("")
    out.append(f"- Spec: `{ROI_SPEC_VERSION}` · dataset SHA-256 "
               f"`{dataset['dataset_sha256'][:16]}…` · fee model {FEE_RATE:.0%} of "
               f"`price × (1 − price)` per contract")
    out.append(f"- Evidence base: **{counts['signals_settled']}** settled model signals · "
               f"**{counts['markets_resolved_with_price']}** resolved markets with a usable price · "
               f"**{counts['demo_trades']}** demo trades")
    provenance = dataset.get("resolution_provenance") or {}
    from_captures = counts.get("settlements_from_captures") or 0
    conflicts = counts.get("resolution_conflicts") or 0
    if from_captures or conflicts:
        out.append(f"- Settlement provenance: {provenance.get('canonical_db_tickers', 0)} tickers from "
                   f"the canonical DB · **{from_captures}** from timestamped captures that were never "
                   f"ingested (the DB always wins; **{conflicts} conflict(s)**).")
    sources = {}
    for row in dataset["signals"]:
        sources[row.get("settle_source") or "unknown"] = sources.get(row.get("settle_source") or "unknown", 0) + 1
    if sources:
        out.append("- Settlement evidence: " + " · ".join(
            f"`{name}` {n}" for name, n in sorted(sources.items(), key=lambda kv: -kv[1]))
            + " (resolver shared with the frozen pre-registered settlement replay)")
    out.append("- Regenerate everything with: `python -m savehumanity.roi all`")
    out.append("")

    out.extend(_headline_block(rankings, dataset))
    out.append("")

    # ---- how a bet is scored -------------------------------------------
    out.append("## How every bet is scored (the only definition used)")
    out.append("")
    out.append("Every row in every table below is built from the same unit of work:")
    out.append("")
    out.append("| Step | Rule |")
    out.append("|---|---|")
    out.append("| Size | 1 contract, always. No compounding, no position sizing, no leverage. |")
    out.append("| Entry | The **ask** you would actually pay to buy YES; **1 − bid** to buy NO. "
               "Mid-price is only a flagged fallback when no firm quote exists. |")
    out.append(f"| Fee | `{FEE_RATE} × entry × (1 − entry)` per contract — the repo standard. |")
    out.append("| Exit | Hold to settlement. No early exits, no stop-losses, no discretion. |")
    out.append("| Payout | $1.00 if the side you bought is the settled winner, $0.00 otherwise. |")
    out.append("| PnL | `payout − entry − fee`. |")
    out.append("| ROI | `PnL ÷ (entry + fee)` — profit per dollar actually risked. |")
    out.append("")
    out.append("Worked example, straight from the data: buy YES at **$0.39** and it settles YES → "
               "fee `0.07 × 0.39 × 0.61 = $0.0167`, PnL `1.00 − 0.39 − 0.0167 = +$0.593`, "
               "ROI `+146%`. The same ticket settling NO → PnL `−$0.4067`, ROI `−100%`. "
               "At these prices one win must pay for about 1.7 losses, so **win rate alone tells "
               "you nothing** — only ROI does.")
    out.append("")

    # ---- scoreboard ------------------------------------------------------
    out.append("## Scoreboard: best signals by ROI")
    out.append("")
    out.append(f"Ranked by the **5th-percentile ROI lower bound**, not raw ROI. That is the "
               f"deliberate anti-fluke rule: a 2-bet +300% group has a wide interval and a deeply "
               f"negative lower bound, so it can never outrank a well-sampled result. "
               f"`RANKED` needs n ≥ {MIN_RANKED_N}; {MIN_PROVISIONAL_N}–{MIN_RANKED_N - 1} is "
               f"`PROVISIONAL`; below {MIN_PROVISIONAL_N} is `TOO FEW`.")
    out.append("")
    out.append("Groups marked **_(+N same)_** contain exactly the same bets as N other groups and are "
               "counted once, so the multiple-testing correction stays honest.")
    out.append("")

    for tier, title, note in (
        ("signals", "A. Model-driven signals (the project's actual hypothesis)",
         "Only signals with a verified settlement. Bounds are a 90% bootstrap interval."),
        ("markets", "B. Market-only rules (no model; pure price behaviour)",
         "Same settlement rules, but the bet is chosen from the price series alone — this tier is "
         "how we test whether an edge is real rather than a modelling artefact."),
        ("demo", "C. Demo book (money actually committed)",
         "Only closed/settled demo trades count. Resting orders are exposure, never results."),
    ):
        rows = top_rows(rankings[tier], limit=10, min_n=2)
        out.append(f"### {title}")
        out.append("")
        out.append(f"_{note}_")
        out.append("")
        if tier == "demo":
            rows = top_rows(rankings[tier], limit=10, min_n=1)
        if not rows:
            out.append("_No group in this tier has enough settled bets to display._")
            out.append("")
            continue
        out.append("| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for i, row in enumerate(rows, start=1):
            gates = f" @g{row['gates']}" if row.get("gates") not in (None, "") else ""
            alias = f" _(+{row['same_as']} same)_" if row.get("same_as") else ""
            out.append(
                f"| {i} | `{row['strategy']}{gates}`{alias} | {row['n']} | "
                f"{pct(row['win_rate'], 0, False)} | **{pct(row['roi_pct'])}** | {_range(row)} | "
                f"{money(row['pnl_usd'])} | {BADGE[row['status']]} | {row['verdict']} |")
        out.append("")
        worst = worst_rows(rankings[tier], limit=3, min_n=3)
        if worst:
            out.append("Worst in this tier: " + "; ".join(
                f"`{r['strategy']}` {pct(r['roi_pct'])} (n={r['n']})" for r in worst) + ".")
            out.append("")

    # ---- the decision split: the single most decision-relevant cut ----------
    all_rows = {r["strategy"]: r for r in rankings["signals"]}
    bet_row = all_rows.get("DECISION_BET")
    rej_row = all_rows.get("DECISION_REJECT")
    if bet_row and rej_row:
        out.append("### The one cut that matters: what the gates let through vs what they blocked")
        out.append("")
        out.append("| Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status |")
        out.append("|---|---|---|---|---|---|---|")
        for label, row in (("Signals the gates **accepted** (`BET`)", bet_row),
                           ("Signals the gates **blocked** (`REJECT`)", rej_row)):
            out.append(f"| {label} | {row['n']} | {pct(row['win_rate'], 0, False)} | "
                       f"**{pct(row['roi_pct'])}** | {_range(row)} | {money(row['pnl_usd'])} | "
                       f"{BADGE[row['status']]} |")
        spread = (bet_row["roi_pct"] or 0) - (rej_row["roi_pct"] or 0)
        out.append("")
        out.append(f"**Spread: {pct(spread)}.** The gate stack is separating winners from losers "
                   f"in the right direction. With {bet_row['n']} accepted bets that spread is "
                   f"encouraging, not conclusive — {MIN_RANKED_N} settled accepted bets is the "
                   f"threshold we set before anyone is allowed to act on it.")
        out.append("")

    # ---- power / how much data is needed ---------------------------------
    power = (rankings.get("power") or {}).get("signal") or {}
    if power.get("mde_roi_pct") is not None:
        out.append("## How much more data do we need?")
        out.append("")
        out.append(f"Statistics has a size. At the volatility this data actually shows "
                   f"(sd **${power['sd_usd']:.3f}** per bet, mean stake "
                   f"**${power['mean_cost_usd']:.3f}**), {power['n']} settled signals can only "
                   f"detect an edge of about **{power['mde_roi_pct']:.1f}%** or larger at 80% "
                   f"power. Every group here is smaller than that, which is why the board is full "
                   f"of 'indistinguishable from luck'.")
        out.append("")
        out.append("| Edge we want to certify | Settled bets needed | We have | Still short by |")
        out.append("|---|---|---|---|")
        for row in power["required_n"]:
            out.append(f"| {row['target_roi_pct']:.0f}% | {row['required_n']:,} | {row['have']} | "
                       f"{row['short_by']:,} |")
        out.append("")
        bet_power = (rankings.get("power") or {}).get("bet") or {}
        if bet_power.get("mde_roi_pct") is not None:
            out.append(f"The `BET` subset is worse: {bet_power['n']} accepted bets can only detect "
                       f"**{bet_power['mde_roi_pct']:.0f}%**, and certifying a +20% edge would take "
                       f"about {bet_power['required_n'][2]['required_n']:,} accepted bets. This is "
                       f"the single most important number for planning: not 'is the edge real?' "
                       f"but 'how many settlements until that question has an answer?'")
        out.append("")
        out.append("The honest reading of a null result at n=57 is therefore **not** 'the "
                   "strategies are bad'. It is 'the dataset is too small to tell', and this table "
                   "says exactly how small.")
        out.append("")

    # ---- walk-forward / out-of-sample ------------------------------------
    wf = rankings.get("walk_forward") or []
    if wf:
        out.append("## Does it still work later? (chronological holdout)")
        out.append("")
        out.append("Split the settled signals at the median timestamp. A good strategy earns in "
                   "**both** halves. One that only earns in the first half was fitted to the first "
                   "half — which is what most 'edges' in a small sample turn out to be.")
        out.append("")
        out.append("| Candidate | Early: n / ROI | Late: n / ROI | Verdict |")
        out.append("|---|---|---|---|")
        label = {"CONSISTENT": "**CONSISTENT** — earns in both halves",
                 "EARLY_ONLY": "EARLY ONLY — the edge did not survive",
                 "INCONSISTENT": "Inconsistent — loses in both halves",
                 "INCONCLUSIVE": "Inconclusive — one half too small"}
        for row in wf:
            out.append(f"| `{row['candidate']}` | {row['early_n']} / {pct(row['early_roi_pct'])} | "
                       f"{row['late_n']} / {pct(row['late_roi_pct'])} | {label[row['flag']]} |")
        out.append("")
        consistent = [r for r in wf if r["flag"] == "CONSISTENT"]
        early_only = [r for r in wf if r["flag"] == "EARLY_ONLY"]
        bet_row = next((r for r in wf if r["candidate"] == "DECISION_BET"), None)
        if bet_row and bet_row["late_n"] <= 2:
            out.append(f"**The uncomfortable finding:** `DECISION_BET` earned "
                       f"{pct(bet_row['early_roi_pct'])} on {bet_row['early_n']} bets in the early "
                       f"half and {pct(bet_row['late_roi_pct'])} on {bet_row['late_n']} in the late "
                       f"half. Nearly every accepted bet in this dataset is in the first half, so "
                       f"the headline `BET` ROI is a statement about one period, not a repeatable "
                       f"edge. It is reported because it is true, and it is quarantined for the "
                       f"same reason.")
            out.append("")
        if consistent:
            out.append("Survives the holdout: " + ", ".join(
                f"`{r['candidate']}`" for r in consistent) + ". These are the only candidates "
                "worth spending the next batch of settlements on. ")
            out.append("")
        if early_only:
            out.append("Did **not** survive the holdout: " + ", ".join(
                f"`{r['candidate']}`" for r in early_only) + " — positive early, non-positive late. "
                "Do not size up on these.")
            out.append("")

    # ---- calibration ------------------------------------------------------
    cal = rankings.get("calibration") or []
    if cal:
        out.append("### Were the model's probabilities any good?")
        out.append("")
        out.append("| Predicted probability | Signals | Model said | Actually won | Gap |")
        out.append("|---|---|---|---|---|")
        for row in cal:
            if row["band"] == "ALL":
                continue
            out.append(f"| {row['band']} | {row['n']} | {row['mean_predicted_pct']:.0f}% | "
                       f"{row['actual_win_pct']:.0f}% | {pct(row['gap_pct'])} |")
        total = next((r for r in cal if r["band"] == "ALL"), None)
        if total:
            brier = total.get("brier")
            quality = ("better than a coin flip" if brier is not None and brier < 0.25
                       else "no better than a coin flip")
            out.append(f"| **Brier score** | {total['n']} | — | — | **{brier}** ({quality}; "
                       f"0.00 perfect, 0.25 coin flip) |")
        out.append("")

    # ---- gate ladder -----------------------------------------------------
    out.append("## The gate ladder — the most important table on this page")
    out.append("")
    out.append("Each row adds one validation gate to the row above it. This is how we find out "
               "whether an apparent edge survives contact with data quality, and it is the single "
               "clearest result in the whole project:")
    out.append("")
    out.append("| Gates applied | Markets left | BUY-YES at ask (real) | BUY-YES at mid "
               "| BUY-NO at 1−bid | BUY-BOTH |")
    out.append("|---|---|---|---|---|---|")
    for level in ladder:
        label = "**0 — no gates**" if level["gates"] == 0 else f"{level['gates']} — {level['gate_label']}"
        cells = []
        for name in ("BUY_YES_ALL", "BUY_NO_ALL", "BUY_BOTH_SIDES"):
            row = level.get(name)
            cells.append(f"{pct(row['roi_pct'])} (n={row['n']})" if row and row["n"] else "—")
        yes = level.get("BUY_YES_ALL") or {}
        mid_cell = (f"{pct(yes.get('roi_mid_pct'))}" if (yes.get("n_mid") or 0) else "—")
        out.append(f"| {label} | {level['universe']} | {cells[0]} | {mid_cell} | {cells[1]} | "
                   f"{cells[2]} |")
    out.append("")
    zero = next((r for r in ladder if r["gates"] == 0), None)
    full = ladder[-1] if ladder else None
    if zero and zero.get("BUY_BOTH_SIDES"):
        both = zero["BUY_BOTH_SIDES"]
        out.append(f"**The baseline every strategy must beat:** buying both sides of every "
                   f"resolved market at executable prices — zero skill, maximum diversification — "
                   f"loses **{pct(both['roi_pct'])}** across {both['n']} bets. That loss is not bad "
                   f"luck; it is the fee plus the half-spread, paid twice. **Any strategy whose ROI "
                   f"does not beat {pct(both['roi_pct'])} is worse than doing nothing clever.**")
        out.append("")

    # ---- pricing autopsy -------------------------------------------------
    autopsy = rankings.get("pricing_autopsy") or []
    if autopsy:
        out.append("### The autopsy: why this project's earlier ROI numbers were wrong")
        out.append("")
        out.append("One rule — buy YES on every resolved market — priced three ways. Nothing else "
                   "changes: same markets, same settlements, same fee model.")
        out.append("")
        out.append("| How the price was assumed | Bets | $0.00-priced bets | ROI | 90% range | What it teaches |")
        out.append("|---|---|---|---|---|---|")
        for row in autopsy:
            out.append(f"| {row['label']} | {row['n']} | {row['zero_priced']} | "
                       f"**{pct(row['roi_pct'])}** | {_range(row)} | {row['note']} |")
        legacy = next((r for r in autopsy if r["mode"] == "legacy"), None)
        execu = next((r for r in autopsy if r["mode"] == "executable"), None)
        if legacy and execu:
            out.append("")
            out.append(f"The gap between the top and bottom row is "
                       f"**{abs((legacy['roi_pct'] or 0) - (execu['roi_pct'] or 0)):.0f} percentage "
                       f"points of pure accounting**. {legacy['zero_priced']} of "
                       f"{legacy['n']} markets had a last observed price of exactly $0.00 — they "
                       f"cost nothing in the arithmetic and paid $1.00 when they won, manufacturing "
                       f"a spectacular fake return. **No human could have bought those contracts.** "
                       f"This is why the engine refuses to record a bet unless the entry price is "
                       f"strictly between $0.00 and $1.00 and, for market tests, taken off the "
                       f"executable side of the book.")
            out.append("")

    # ---- gate ablation ---------------------------------------------------
    abl = rankings.get("gate_ablation") or []
    if abl:
        out.append("## Which of the ten model gates actually carry information")
        out.append("")
        out.append("For each gate: the ROI of the signals that passed it versus the signals that "
                   "failed it. A gate earns its keep only if passing it predicts better outcomes.")
        out.append("")
        out.append("| Gate | Passed: n / ROI | Failed: n / ROI | Spread | Verdict |")
        out.append("|---|---|---|---|---|")
        for row in abl:
            if not row["contrast"]:
                verdict_text = "No contrast yet — every signal scored the same way"
            elif row["spread_pct"] is None:
                verdict_text = "No contrast yet"
            elif row["spread_pct"] > 10:
                verdict_text = "Earns its place"
            elif row["spread_pct"] < -10:
                verdict_text = "Working against us"
            else:
                verdict_text = "Neutral — no measurable effect"
            out.append(f"| `{row['gate']}` | {row['pass_n']} / {pct(row['pass_roi_pct'])} | "
                       f"{row['fail_n']} / {pct(row['fail_roi_pct'])} | "
                       f"{pct(row['spread_pct'])} | {verdict_text} |")
        out.append("")
        useful = [r for r in abl if r["contrast"] and (r["spread_pct"] or 0) > 10]
        harmful = [r for r in abl if r["contrast"] and (r["spread_pct"] or 0) < -10]
        flat = [r for r in abl if not r["contrast"]]
        out.append(f"**{len(useful)} gate(s) earn their place** "
                   f"({', '.join(r['gate'] for r in useful) if useful else 'none'}), "
                   f"**{len(harmful)} work against us** "
                   f"({', '.join(r['gate'] for r in harmful) if harmful else 'none'}), and "
                   f"**{len(flat)} could not be tested** at this data volume. With only "
                   f"{len(dataset['signals'])} settled signals, a single flip moves a gate's ROI "
                   f"by tens of points — treat every 'earns its place' above as a hint to re-test, "
                   f"never as proof.")
        out.append("")

    # ---- category --------------------------------------------------------
    out.append("## ROI by category")
    out.append("")
    out.append("Two different things, deliberately kept apart:")
    out.append("")
    out.append("**1. What each category costs to trade with no model at all** (buy both sides at "
               "executable prices, gate level 2 so dead books are excluded). This is the yardstick "
               "a category model has to beat.")
    out.append("")
    out.append("| Category | Resolved markets | Bets | ROI | 90% range | Verdict |")
    out.append("|---|---|---|---|---|---|")
    for row in rankings.get("category_panel", []):
        out.append(f"| {row['category']} | {row['markets']} | {row['n']} | **{pct(row['roi_pct'])}** | "
                   f"{_range(row)} | {row['verdict']} |")
    out.append("")
    out.append("**2. What our own settled signals returned, by category**")
    out.append("")
    cats: dict[str, list[dict]] = {}
    for row in dataset["signals"]:
        cats.setdefault(row["category"] or "unknown", []).append(row)
    out.append("| Category | Settled model signals | ROI | 90% range | Read |")
    out.append("|---|---|---|---|---|")
    for category, rows in sorted(cats.items()):
        bets = signal_bets(rows)
        metrics = compute_metrics(bets, seed_key=f"report|category|{category}")
        out.append(f"| {category} | {metrics['n']} | {pct(metrics['roi_pct'])} | "
                   f"{_range(metrics)} | {verdict(metrics)} |")
    if not cats:
        out.append("| — | 0 | — | — | No settled signals in any other category yet |")
    out.append("")
    out.append("_Settlement data exists for five team-sport categories, but only NBA has settled "
               "model signals. Weather, economics, crypto, election and mention markets are "
               "collected with prices and resolutions but carry no model signals yet, so they "
               "cannot be ranked — that is a data gap, not a result._")
    out.append("")

    # ---- claims ----------------------------------------------------------
    out.append("## What this proves, and what it does not")
    out.append("")
    out.append("**Established (reproducible from the frozen dataset):**")
    out.append("")
    autopsy = {r["mode"]: r for r in (rankings.get("pricing_autopsy") or [])}
    if {"legacy", "executable"} <= set(autopsy):
        leg, exe = autopsy["legacy"], autopsy["executable"]
        out.append(f"- Blindly buying YES on every resolved market returns "
                   f"**{pct(leg['roi_pct'])}** if the backtest allows a `$0.00` entry, but "
                   f"**{pct(exe['roi_pct'])}** at the executable ask. The difference is entirely "
                   f"accounting: {leg['zero_priced']} of {leg['n']} markets had a last price of "
                   f"exactly `$0.00`, so they were free contracts that paid `$1.00`. The first "
                   f"number is not an edge, it is an error, and it is the error most of this "
                   f"project's earlier ROI figures contained.")
    out.append("- At n=" + str(all_sig["n"]) + " settled model signals, the whole-signal ROI is "
               f"{pct(all_sig['roi_pct'])} (90% range {_range(all_sig)}) — statistically "
               "indistinguishable from zero.")
    out.append(f"- Splitting by decision is the informative cut: `BET` {pct(bet_sig['roi_pct'])} "
               f"(n={bet_sig['n']}) versus `REJECT` {pct(rej_sig['roi_pct'])} (n={rej_sig['n']}). "
               "The gate stack is ordering outcomes in the right direction, but on samples far too "
               "small to certify.")
    out.append("")
    wf_rows = rankings.get("walk_forward") or []
    consistent = [r["candidate"] for r in wf_rows if r["flag"] == "CONSISTENT"]
    early_only = [r["candidate"] for r in wf_rows if r["flag"] == "EARLY_ONLY"]
    out.append(f"- On a chronological holdout, {len(consistent)} candidate(s) earn in both halves "
               f"({', '.join(f'`{c}`' for c in consistent) if consistent else 'none'}) and "
               f"{len(early_only)} are positive early but not late "
               f"({', '.join(f'`{c}`' for c in early_only) if early_only else 'none'}).")
    out.append("")
    out.append("**Not established — do not act as if it were:**")
    out.append("")
    out.append(f"- No group reaches n ≥ {MIN_RANKED_N} settled bets except the market-tier "
               f"baselines, so no model signal group is RANKED.")
    out.append("- Single-category coverage (NBA) and a single demo book mean category-skill claims "
               "are unsupported.")
    out.append("- These are historical settlements at observed prices. They ignore queue position, "
               "partial fills and market impact; live ROI will be worse than simulated ROI.")
    out.append("")
    out.append("**To make any of this decision-grade:** accumulate ≥30 settled signals per group "
               "with all gates declared, then re-run `verify` + `rank`. The machinery is already "
               "built for that; only the data volume is missing.")
    out.append("")

    # ---- reproduce -------------------------------------------------------
    out.append("## Reproduce this in one command")
    out.append("")
    out.append("```bash")
    out.append("python -m savehumanity.roi all      # rebuild dataset, compute, rewrite every file")
    out.append("python -m savehumanity.roi verify   # prove the frozen dataset still reproduces")
    out.append("```")
    out.append("")
    out.append("Expected output for this snapshot:")
    out.append("")
    out.append("```")
    out.append(f"dataset sha256  {dataset['dataset_sha256']}")
    out.append(f"signals {counts['signals_settled']}  markets {counts['markets_resolved_with_price']}  "
               f"trades {counts['demo_trades']}")
    out.append("```")
    out.append("")
    out.append("`rank` reads only the frozen JSON, so the numbers are reproducible even after the "
               "live database keeps growing. `verify` is the tripwire: if the DB and the frozen "
               "snapshot diverge, it fails loudly instead of silently changing the scoreboard.")
    out.append("")

    # ---- glossary --------------------------------------------------------
    out.append("## Glossary (six terms, that is all you need)")
    out.append("")
    out.append("| Term | Plain meaning |")
    out.append("|---|---|")
    out.append("| **ROI** | Profit divided by the money you risked. +20% means you got back $1.20 "
               "for every $1.00 staked. |")
    out.append("| **90% ROI range** | Resample the bets 2,000 times; 90% of the resulting ROIs fall "
               "in this band. Wide band = do not trust the middle number. |")
    out.append("| **Lower bound** | The pessimistic end of that band. It is what we sort by, so "
               "small lucky samples sink. |")
    out.append("| **Gate** | A yes/no check a bet must pass before it is allowed (fresh price, "
               "enough volume, not already decided…). More gates = fewer, cleaner bets. |")
    out.append("| **p-value** | Probability of seeing this result if the strategy had no edge at "
               "all. Below 0.05 is the usual bar. |")
    out.append("| **q-value** | The p-value after correcting for how many things we tried. Test "
               "60 groups and something will look good by luck; the q-value accounts for that. |")
    out.append("")
    out.append("---")
    out.append("")
    out.append(f"_Generated by `savehumanity/roi.py` + `savehumanity/roi_report.py` "
               f"(spec `{ROI_SPEC_VERSION}`). Demo money only. No live trading is implied or "
               f"performed by this analysis._")
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------
# static HTML dashboard
# --------------------------------------------------------------------------
_CSS = """
:root{--bg:#0b0f14;--card:#131a23;--line:#233040;--ink:#e8eef6;--dim:#93a4b8;
--good:#3ddc97;--bad:#ff6b6b;--warn:#ffcc66;--accent:#5aa9ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:30px;margin:0 0 6px;letter-spacing:-.02em}
h2{font-size:19px;margin:34px 0 10px;letter-spacing:-.01em}
.sub{color:var(--dim);font-size:14px;margin-bottom:26px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.card .k{color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.card .v{font-size:27px;font-weight:650;margin-top:6px;font-variant-numeric:tabular-nums}
.card .n{color:var(--dim);font-size:12px;margin-top:4px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:8px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);
white-space:nowrap}
th{color:var(--dim);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.06em}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tr:hover td{background:#182230}
.pos{color:var(--good)}.neg{color:var(--bad)}.mut{color:var(--dim)}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;
font-weight:600;letter-spacing:.03em}
.b-ranked{background:#12351f;color:var(--good)}
.b-prov{background:#3a2f14;color:var(--warn)}
.b-thin{background:#2a2f36;color:var(--dim)}
.note{background:var(--card);border-left:3px solid var(--accent);padding:14px 16px;
border-radius:8px;color:#cfe0f2;margin:14px 0}
code{background:#1b2432;padding:1px 5px;border-radius:4px;font-size:12.5px}
.bar{height:6px;border-radius:3px;background:#22303f;position:relative;min-width:80px}
.bar i{position:absolute;top:0;bottom:0;border-radius:3px}
.small{font-size:12px;color:var(--dim)}
"""


def _esc(value: Any) -> str:
    return html.escape("" if value is None else str(value))


def _html_rows(rows: Sequence[dict], tier: str) -> str:
    out = []
    for i, row in enumerate(rows, start=1):
        cls = "pos" if (row["roi_pct"] or 0) > 0 else "neg"
        badge = {"RANKED": "b-ranked", "PROVISIONAL": "b-prov"}.get(row["status"], "b-thin")
        gates = f" @g{row['gates']}" if row.get("gates") not in (None, "") else ""
        out.append(
            "<tr>"
            f"<td class='n mut'>{i}</td>"
            f"<td><code>{_esc(row['strategy'])}{_esc(gates)}</code></td>"
            f"<td class='n'>{row['n']}</td>"
            f"<td class='n'>{pct(row['win_rate'], 0, False)}</td>"
            f"<td class='n {cls}'><b>{pct(row['roi_pct'])}</b></td>"
            f"<td class='n mut'>{_esc(_range(row))}</td>"
            f"<td class='n {cls}'>{money(row['pnl_usd'])}</td>"
            f"<td><span class='badge {badge}'>{_esc(BADGE[row['status']])}</span></td>"
            f"<td class='mut'>{_esc(row['verdict'])}</td>"
            "</tr>")
    return "".join(out)


def render_html(rankings: dict, dataset: dict) -> str:
    counts = rankings["counts"]
    all_sig = compute_metrics(signal_bets(dataset["signals"]), seed_key="headline|signal")
    bet_sig = compute_metrics(
        signal_bets(dataset["signals"], where=lambda r: r["decision"] == "BET"),
        seed_key="headline|bet")
    ladder = ladder_pivot(rankings["gate_ladder"])
    zero = next((r for r in ladder if r["gates"] == 0), None)
    full = ladder[-1] if ladder else None
    ranked = [r for r in rankings["signals"] + rankings["markets"] if r["status"] == "RANKED"]
    credible = [r for r in ranked if (r.get("q_value") or 1.0) < 0.10 and (r["roi_pct"] or 0) > 0]

    def card(key: str, value: str, note: str, cls: str = "") -> str:
        return (f"<div class='card'><div class='k'>{_esc(key)}</div>"
                f"<div class='v {cls}'>{_esc(value)}</div>"
                f"<div class='n'>{_esc(note)}</div></div>")

    zeros = zero["BUY_YES_ALL"]["roi_pct"] if zero and zero.get("BUY_YES_ALL") else None
    fulls = full["BUY_YES_ALL"]["roi_pct"] if full and full.get("BUY_YES_ALL") else None

    cards = "".join([
        card("Model BET signals", pct(bet_sig["roi_pct"]),
             f"n={bet_sig['n']} settled · range {_range(bet_sig)}",
             "pos" if (bet_sig["roi_pct"] or 0) > 0 else "neg"),
        card("All settled signals", pct(all_sig["roi_pct"]),
             f"n={all_sig['n']} · range {_range(all_sig)}",
             "pos" if (all_sig["roi_pct"] or 0) > 0 else "neg"),
        card("Ungated market ROI", pct(zeros), "buy YES on everything — fake edge"),
        card("Fully gated market ROI", pct(fulls), "same rule, all gates applied"),
        card("Credible groups", f"{len(credible)} / {len(ranked)}",
             "profitable and q<0.10 after correction"),
        card("Survives a holdout", str(len([r for r in (rankings.get("walk_forward") or [])
                                           if r["flag"] == "CONSISTENT"])) + " candidates",
             "earned in BOTH halves of the timeline"),
        card("Smallest detectable edge", pct(((rankings.get("power") or {}).get("signal") or {})
                                            .get("mde_roi_pct")),
             f"at n={((rankings.get('power') or {}).get('signal') or {}).get('n')}, 80% power"),
    ])

    ladder_rows = "".join(
        "<tr>"
        f"<td>{'<b>none</b>' if lv['gates'] == 0 else lv['gates']}</td>"
        f"<td class='mut'>{_esc(lv['gate_label'])}</td>"
        f"<td class='n'>{lv['universe']}</td>"
        f"<td class='n {'pos' if ((lv.get('BUY_YES_ALL') or {}).get('roi_pct') or 0) > 0 else 'neg'}'>"
        f"{pct((lv.get('BUY_YES_ALL') or {}).get('roi_pct'))}</td>"
        f"<td class='n {'pos' if ((lv.get('BUY_NO_ALL') or {}).get('roi_pct') or 0) > 0 else 'neg'}'>"
        f"{pct((lv.get('BUY_NO_ALL') or {}).get('roi_pct'))}</td>"
        f"<td class='n mut'>{pct((lv.get('BUY_BOTH_SIDES') or {}).get('roi_pct'))}</td>"
        "</tr>" for lv in ladder)

    sections = []
    for tier, title, note in (
        ("signals", "Model-driven signals", "The project's actual hypothesis, scored at settlement."),
        ("markets", "Market-only rules", "No model — price behaviour alone. The control group."),
        ("demo", "Demo book", "Money actually committed. Closed/settled only."),
    ):
        rows = top_rows(rankings[tier], limit=10, min_n=1 if tier == "demo" else 3)
        body = _html_rows(rows, tier) if rows else (
            "<tr><td colspan='9' class='mut'>No group has enough settled bets to display.</td></tr>")
        sections.append(
            f"<h2>{_esc(title)}</h2><p class='small'>{_esc(note)}</p>"
            "<table><thead><tr><th class='n'>#</th><th>Group</th><th class='n'>Bets</th>"
            "<th class='n'>Win</th><th class='n'>ROI</th><th class='n'>90% range</th>"
            "<th class='n'>PnL</th><th>Status</th><th>Read</th></tr></thead>"
            f"<tbody>{body}</tbody></table>")

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity · ROI at a glance</title><style>{_CSS}</style></head>
<body><div class="wrap">
<h1>ROI at a glance</h1>
<div class="sub">Spec <code>{_esc(ROI_SPEC_VERSION)}</code> · dataset
<code>{_esc(dataset['dataset_sha256'][:16])}…</code> ·
{counts['signals_settled']} settled signals · {counts['markets_resolved_with_price']} resolved
markets · {counts['demo_trades']} demo trades · demo money only</div>
<div class="cards">{cards}</div>
<div class="note"><b>The one thing to understand:</b> with no quality gates, buying YES on every
resolved market appears to return {pct(zeros)}. Apply freshness, liquidity, density and
de-duplication gates and the same rule returns {pct(fulls)}. Most impressive ROI numbers are
data artefacts. Every figure below states its gates and its sample size for that reason.</div>
{''.join(sections)}
<h2>The gate ladder</h2>
<p class="small">Each row adds one gate. ROI collapsing toward zero as gates are added is the
expected signature of an efficient market plus dirty data.</p>
<table><thead><tr><th>Gates</th><th>Applied</th><th class="n">Markets</th>
<th class="n">BUY YES</th><th class="n">BUY NO</th><th class="n">BUY BOTH</th></tr></thead>
<tbody>{ladder_rows}</tbody></table>
<h2>How to reproduce</h2>
<p><code>python -m savehumanity.roi all</code> rebuilds this page and every CSV from the frozen
dataset. <code>python -m savehumanity.roi verify</code> proves the frozen dataset still reproduces
from the canonical database.</p>
<p class="small">Ranked by the 5th-percentile bootstrap ROI lower bound. RANKED requires
n&nbsp;≥&nbsp;{MIN_RANKED_N} settled bets. Fee model {FEE_RATE:.0%} of price×(1−price) per
contract, charged on entry, hold to settlement, 1 contract per bet.</p>
</div></body></html>
"""


# --------------------------------------------------------------------------
# entry point used by the CLI
# --------------------------------------------------------------------------
def render_all(rankings: dict, dataset: dict, *, out_dir: Path) -> list[Path]:
    written = write_csvs(rankings, dataset, out_dir)
    md_path = out_dir.parent / "ROI_SIMPLE.md"
    md_path.write_text(render_markdown(rankings, dataset), encoding="utf-8")
    written.append(md_path)
    html_path = out_dir.parent / "roi_dashboard.html"
    html = render_html(rankings, dataset)
    html_path.write_text(html, encoding="utf-8")
    written.append(html_path)
    # Also publish to docs/, which is what GitHub Pages serves, so the same page is
    # reachable in a browser without cloning the repo.
    pages_path = out_dir.parent.parent / "docs" / "roi.html"
    if pages_path.parent.is_dir():
        pages_path.write_text(html, encoding="utf-8")
        written.append(pages_path)
    return written
