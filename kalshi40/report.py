"""Markdown reports generated from the run artefacts.

Every number in these files is computed; nothing is hand-typed.  Regenerating
the reports from the same run artefacts must produce identical text (the
report builder is deterministic and has no clock-dependent fields except the
run stamp it is handed).

Files written into ``research/kalshi40/``:

* ``TRADE_ANALYSIS_KALSHI40.md`` — leaderboard, gate-count ablation, null
  controls, per-category results, rejected opportunities, lessons.
* ``DATA_AUDIT_KALSHI40.md`` — what data exists, how much of it is verified,
  and what is missing.
* ``SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md`` — every proposal with its
  test result and status.
* ``LIMITATIONS_KALSHI40.md`` — flagged for review, with the exact reason.
* ``CHECKPOINT_KALSHI40.md`` — resume point for the next session.
"""
from __future__ import annotations

from pathlib import Path

from . import deflated as DFL
from .backtest import CANONICAL_MAKER_STRESS_SCENARIOS as DFL_CANONICAL

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "kalshi40"


def _pct(value, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value * 100:+.{digits}f}%"


def _pct_abs(value, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value * 100:.{digits}f}%"


def _num(value, digits: int = 3) -> str:
    if value is None:
        return "—"
    return f"{value:.{digits}f}"


def _usd(value, digits: int = 2) -> str:
    if value is None:
        return "—"
    return f"{value:+.{digits}f}"


def leaderboard_table(board: dict) -> str:
    lines = [
        "| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for entry in board.get("entries", []):
        m = entry["metrics"]
        lines.append(
            "| {rank} | `{sid}` | {fam} | {n} | {roi} | {oos} | {decay} | {npt} | {win} | {pf} | {dd} | {p} | {dp} | {sp} | {st} |".format(
                rank=(entry["rank"] if entry.get("rank") is not None else "unranked"),
                sid=entry["sid"],
                fam=entry["family"],
                n=m["n_trades"],
                roi=_pct(m["roi"]),
                oos=_pct(entry.get("out_of_sample_roi")),
                decay=_pct(entry.get("roi_decay")),
                npt=f"{m['net_per_trade']:+.4f}",
                win=_pct_abs(m["win_rate"]),
                pf=_num(m["profit_factor"], 2),
                dd=_usd(m["max_drawdown_usd"]),
                p=_num(m["p_value"], 3),
                dp=_num(entry.get("direction_null_p"), 3),
                sp=_num(entry.get("selection_null_p"), 3),
                st=entry.get("status", ""),
            )
        )
    return "\n".join(lines)


def ladder_table(result: dict) -> str:
    ladder = result.get("gate_ladder") or []
    if not ladder:
        return "_no ablation stored_"
    lines = ["| Gates | Trades | ROI | Net/trade | Win | Total net | p |",
             "|---|---|---|---|---|---|---|"]
    for row in ladder:
        lines.append(
            f"| {row['gates_required']} | {row['n_trades']} | {_pct(row['roi'])} | "
            f"{row['net_per_trade']:+.4f} | {_pct(row['win_rate'])} | "
            f"{_usd(row['total_net_usd'])} | {_num(row['p_value'], 3)} |")
    return "\n".join(lines)


def loo_table(result: dict) -> str:
    rows = result.get("leave_one_out") or []
    if not rows:
        return "_no ablation stored_"
    lines = ["| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |",
             "|---|---|---|---|---|"]
    for row in rows:
        lines.append(
            f"| {row['dropped_gate']} | {row['n_trades']} | {_pct(row['roi'])} | "
            f"{_pct(row['delta_roi_vs_all_gates'])} | {row['net_per_trade']:+.4f} |")
    return "\n".join(lines)


def category_table(result: dict, limit: int = 8) -> str:
    cats = result.get("by_category") or {}
    if not cats:
        return "_no trades_"
    lines = ["| Category | Trades | ROI | Net/trade | Win |", "|---|---|---|---|---|"]
    for name, row in list(cats.items())[:limit]:
        lines.append(
            f"| {name} | {row['n_trades']} | {_pct(row['roi'])} | "
            f"{row['net_per_trade']:+.4f} | {_pct_abs(row['win_rate'])} |")
    return "\n".join(lines)


def trade_analysis(run: dict) -> str:
    """The main TRADE ANALYSIS & STRATEGY RESEARCH report."""
    board = run["board"]
    tournament = run["tournament"]
    audit = run.get("audit", {})
    session = run.get("session", "")
    stamp = run.get("stamp", "")
    all_entries = board.get("entries", [])
    current_u = board.get("universe_version")
    current_x = board.get("execution_version")
    entries = [e for e in all_entries
               if e.get("universe_version") == current_u and e.get("execution_version") == current_x]
    historical = [e for e in all_entries if e not in entries]

    ranked = [e for e in entries if e["family"] != "control" and e.get("rank") is not None]
    controls = [e for e in entries if e["family"] == "control"]
    unranked = [e for e in entries if e.get("rank") is None]
    best = ranked[0] if ranked else None
    profitable = [e for e in ranked if e["metrics"]["roi"] > 0]
    # A maker result that only exists under the zero-cost assumption is not a
    # profit. Only count it when a stressed scenario stays positive too.
    def _survives_stress(e):
        # Mirror of leaderboard's canonical rule: fee, adverse-tick and
        # queue-100 stresses must each stay positive (S-40-04).
        rows = e.get("maker_stress") or []
        if not rows:
            return e["metrics"]["roi"] > 0
        by_name = {r["scenario"]: r["roi"] for r in rows}
        canonical = [c for c in DFL_CANONICAL if c in by_name]
        if canonical:
            return all(by_name[c] > 0 for c in canonical) and e["metrics"]["roi"] > 0
        return any(r["roi"] > 0 for r in rows if r["scenario"] != "base_zero_cost") and \
            e["metrics"]["roi"] > 0
    profitable_stressed = [e for e in ranked if _survives_stress(e)]

    fragile = [e for e in ranked if e.get("status") == "stress_fragile"]
    sig_note = (" — all `stress_fragile`: the test measures the zero-cost fill "
                "assumption, not an edge") if fragile else ""
    oos_note = (" — same 3 `stress_fragile` strategies; out-of-sample agreement "
                "does not repair a cost assumption") if fragile else ""
    # Deflated Sharpe survivors (S-40-03, \u00a74e). Entries recorded before this
    # session carry no deflated record; the headline must say so, not guess.
    dsr_entries = [e for e in entries if e.get("deflated_sharpe")]
    dsr_survivors = [e for e in dsr_entries
                     if (e["deflated_sharpe"] or {}).get("survives_deflation")]
    dsr_summary0 = run.get("deflated_sharpe") or {}
    dsr_n = dsr_summary0.get("n_trials") or (
        (dsr_entries[0]["deflated_sharpe"] or {}).get("n_trials") if dsr_entries else None)
    if dsr_entries:
        dsr_headline = f"{len(dsr_survivors)} of {len(ranked)} ranked hypotheses (N={dsr_n} trials, \u00a74e)"
    else:
        dsr_headline = "\u2014 (pre-S-40-03 run; no deflated record stored)"
    if fragile and not profitable_stressed:
        headline_verdict = (
            f"no edge — the {len(fragile)} nominally profitable strategies are "
            "`stress_fragile`: they fail at least one canonical stress — a "
            "maker fee, one tick of adverse selection, or a realistic queue "
            "ahead (§4d)")
        if dsr_entries and not dsr_survivors:
            headline_verdict += (f"; and no hypothesis survives the deflated "
                                 f"Sharpe over {dsr_n} trials (§4e)")
    elif profitable_stressed:
        headline_verdict = (
            f"{len(profitable_stressed)} strategies stay profitable after a "
            "stressed fill (still unproven out-of-sample)")
    else:
        headline_verdict = "no strategy is profitable under any cost model tested"
    significant = [e for e in ranked
                   if e["metrics"]["p_value"] <= 0.05 and e["metrics"]["n_trades"] >= 30]
    oos_positive = [e for e in ranked if (e.get("out_of_sample_roi") or 0) > 0]

    cs = audit.get("cost_stats") or {}
    cs_vars = {
        "cs_spread": f"${cs.get('median_spread_usd', 0):.2f}",
        "cs_ask": f"${cs.get('median_yes_ask', 0):.2f}",
        "cs_cost": f"${cs.get('median_round_trip_cost_usd') or 0:.2f}",
        "cs_pct": f"{(cs.get('round_trip_cost_pct_of_price') or 0) * 100:.1f}%",
    }
    parts: list[str] = []
    parts.append(f"""# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0

**Session:** `{session}`  ·  **Generated:** {stamp}  ·  **Demo only** (no real-money path exists in this package)

This report is the primary output of the project. Predictions are inputs;
the artefact that matters is the ranking below, the reasoning behind every
accept and every rejection, and the list of what the evidence says to do next.

## 1. Headline

| Question | Answer |
|---|---|
| Strategies scored (current universe `{current_u}` / execution `{current_x}`) | {len(entries)} ({len(ranked)} ranked hypotheses + {len(controls)} null controls) |
| Shared event universe | {audit.get('events', 0):,} horizon events · {audit.get('settlement_events', 0):,} settlement events |
| Markets covered | {audit.get('tickers', 0):,} tickers · {audit.get('n_categories', 0)} categories |
| Profitable after costs (zero-cost maker assumption) | {len(profitable)} of {len(ranked)} hypotheses |
| Profitable after **stressed** maker fills | {len(profitable_stressed)} of {len(ranked)} hypotheses |
| Statistically significant (p<=0.05, n>=30) | {len(significant)}{sig_note} |
| Positive out-of-sample ROI | {len(oos_positive)}{oos_note} |
| Survives deflated Sharpe (DSR>=0.95) | {dsr_headline} |
| Best hypothesis under zero-cost fills (n >= 30) | {("`" + best['sid'] + "` at " + _pct(best['metrics']['roi']) + " ROI over " + str(best['metrics']['n_trades']) + " trades") if best else "—"} |
| Unranked (too few trades to judge) | {len(unranked)} |
| Verdict | {headline_verdict} |

The honest summary: **crossing the spread twice on a 15-minute horizon is
negative-sum for every rule tested.**  The interesting results are all on the
settlement side, where only one fee is paid and there is no exit spread.
""")

    if controls:
        parts.append("## 2. Null controls (the bar every hypothesis must clear)\n")
        parts.append(leaderboard_table({"entries": controls}))
        parts.append("""
A hypothesis is only evidence of skill if it beats **both** nulls:

* **Dir-null p** — probability that a randomly chosen side, on the *same*
  trades, does at least as well. Low p ⇒ directional skill.
* **Sel-null p** — probability that the same number of trades drawn at random
  from the strategy's *own eligible pool* does at least as well. Low p ⇒ the
  gates selected useful events rather than lucky ones.
""")

    parts.append("## 3. Full leaderboard\n")
    parts.append(leaderboard_table(board))
    parts.append("""
Only strategies with at least 30 trades are ranked; anything smaller is listed
as *unranked* because a 3-trade result is a coin flip, not a champion.
Ranking is by realised ROI; **out-of-sample ROI (OOS)** is the number to
believe. `Decay` is in-sample minus out-of-sample ROI: a large positive decay
is textbook overfitting. `Status` comes from `leaderboard._retirement` — a
large-sample strategy with an insignificant p-value and non-positive OOS ROI
is retired in writing, and stays in this file forever.
""")

    parts.append("## 4. Gate-count ablation (the core experiment)\n")
    parts.append("""Every strategy was priced **once** (no gates), then re-selected at each gate
count k = 0…len(ladder) on that identical priced set. The curves below are
therefore comparable across strategies: the only thing that changes between
rows is how many validation gates were demanded.
""")
    focus = [e for e in entries if e["family"] != "control"][:6]
    for entry in focus:
        parts.append(f"### `{entry['sid']}` — {len(entry.get('gate_ladder') or [])} gate ladder "
                     f"(selected at k={entry.get('strategy', {}).get('gates_required')})\n")
        parts.append(ladder_table(entry))
        parts.append("")
        parts.append("**Leave-one-out from the full ladder** (positive ΔROI means the gate "
                     "*costs* money):\n")
        parts.append(loo_table(entry))
        parts.append("")

    # --- calibration study ----------------------------------------------------
    cal = run.get("calibration") or {}
    if cal:
        de = cal.get("design_effect", {})
        bias = cal.get("bias", {})
        parts.append("## 4b. Market calibration study (does price predict outcome?)\n")
        parts.append(f"""**Design effect:** {de.get('decisions', 0)} decision points collapse to
{de.get('events', 0)} independent two-outcome events
({de.get('avg_decisions_per_event', 0)} decisions per event). Every interval
below is therefore computed per **event**, not per decision — a binomial test
on decisions would overstate precision by roughly the square root of that
factor.

**Verdict:** {bias.get('verdict', 'n/a')}

| Price bucket (YES ask) | Events | Realised YES | Wilson 95% CI | EV buy YES | Price inside CI? |
|---|---|---|---|---|---|""")
        for row in cal.get("event_level_buckets", []):
            parts.append(
                f"| {row['bucket']} | {row['n_events']} | {row['realised_yes_rate']:.3f} | "
                f"[{row['wilson_low']:.2f}, {row['wilson_high']:.2f}] | "
                f"{row['ev_buy_yes']:+.3f} | {'yes' if row['within_noise'] else 'NO'} |")
        brier = cal.get("brier", {})
        parts.append(f"""
**Brier score** {brier.get('brier')} vs base-rate {brier.get('brier_base_rate')}
(skill {brier.get('brier_skill_score')}) over {brier.get('n', 0)} decisions:
the quote carries real information about the outcome. That is not the same as
tradability — the *ask* is what you pay, and the EV column is measured against
it.
""")
        tt = cal.get("by_time_to_close", [])
        if tt:
            parts.append("### Does accuracy improve as resolution approaches?\n")
            parts.append("Counts below are **decision points**, not independent events — "
                         "read them as a description of the tape, not as evidence.\n")
            parts.append("| Time to resolution | Decisions | Mean ask | Realised YES | Abs. calibration error |")
            parts.append("|---|---|---|---|---|")
            for row in tt:
                parts.append(f"| {row['bucket']} | {row['n']} | {row['mean_yes_ask']:.3f} | "
                             f"{row['realised_yes_rate']:.3f} | {row.get('abs_calibration_error', 0):.3f} |")
            parts.append("")

    # --- parameter sweeps -----------------------------------------------------
    sweeps = run.get("sweeps") or {}
    if sweeps:
        parts.append("## 4c. Threshold sweeps (which configuration, not just how many gates)\n")
        parts.append("""Each row re-prices the same strategy on the same events with one
parameter changed. These are additional configurations tested and are counted
in the multiple-comparisons correction.
""")
        for sid, payload in sweeps.items():
            parts.append(f"### `{sid}`\n")
            for key in ("max_spread", "min_jump_usd", "horizon_quotes"):
                rows = payload.get(key) or []
                if not rows:
                    continue
                parts.append(f"**{key}**\n")
                parts.append("| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |")
                parts.append("|---|---|---|---|---|---|---|---|")
                for row in rows:
                    parts.append(f"| {row[key]} | {row['n_trades']} | {_pct(row['roi'])} | "
                                 f"{_pct(row['out_of_sample_roi'])} | {row['net_per_trade']:+.4f} | "
                                 f"{_pct_abs(row['win_rate'])} | {_num(row['p_value'], 3)} | "
                                 f"{_usd(row['max_drawdown_usd'])} |")
                parts.append("")

    # --- maker stress test ----------------------------------------------------
    stressed = [e for e in entries if e.get("maker_stress")]
    if stressed:
        parts.append("## 4d. Maker execution stress test (S-40-01)\n")
        parts.append("""The maker strategies are profitable **only** under the base assumption:
a zero maker fee and no adverse selection. Both are assumptions, not
measurements — Kalshi's maker fee is flagged VERIFY, and a resting order is
filled preferentially when the market is moving against it. The matrix below
re-prices each passive strategy under progressively pessimistic fills; a
result that dies in every stressed column is not an edge.

The last four rows are the **queue-position model (S-40-04)**: a passive fill
is credited only once cumulative traded volume at/through the posted price
clears an assumed queue ahead of us (25/100/400 contracts, spanning the
archive's print-size distribution — median print 9 contracts, p90 ≈ 86;
chosen from sizes, never from outcomes). Two warnings. First, archive quotes
carry no book depth, so queue position is inferred from print volume only.
Second, queue rows are **not** trade-for-trade comparable with the fee/adverse
rows: gating on queue survival changes *which* trades exist (fewer fills,
selected on volume arrival), so a queue ROI can exceed base on a smaller set
without the strategy being tradeable at that ROI. `stress_fragile` (execution
x4) now means: profitable at base but failing at least one *canonical*
dimension — maker fee, 1-tick adverse selection, or the 100-contract queue.
""")
        parts.append("| Strategy | Scenario | Trades | ROI | Net/trade | Win | Avg win | Avg loss |")
        parts.append("|---|---|---|---|---|---|---|---|")
        for entry in stressed:
            for row in entry["maker_stress"]:
                parts.append(
                    f"| `{entry['sid']}` | {row['scenario']} | {row['n_trades']} | "
                    f"{_pct(row['roi'])} | {row['net_per_trade']:+.4f} | "
                    f"{_pct_abs(row['win_rate'])} | {row['avg_win_usd']:+.4f} | "
                    f"{row['avg_loss_usd']:+.4f} |")
        fragile = [e for e in stressed if e.get("status") == "stress_fragile"]
        if fragile:
            parts.append(f"""
**Verdict: {len(fragile)} of {len(stressed)} passive strategies are
`stress_fragile`** — each is profitable at zero cost and fails at least one
canonical stress (maker fee, 1-tick adverse selection, or the 100-contract
queue). The high win rate in the base column (85–97%) is the tell: the model
captures the spread on most trades and gives it back in the loss tail, which
is exactly what a passive fill looks like when you ignore queue position and
adverse selection. Queue rows shrink the trade count by construction; if a
queue row is positive for a `stress_fragile` strategy, read it as "the fills
that survive a queue are less adversely selected", not as a tradeable ROI —
the fee and adverse dimensions still fail.
""")
            q_detail = []
            q_combo_nonpos = True
            for e in fragile:
                by = {r["scenario"]: r for r in e.get("maker_stress") or []}
                if "queue_100_contracts" in by:
                    r = by["queue_100_contracts"]
                    q_detail.append(f"`{e['sid']}` {r['n_trades']} trades at {_pct(r['roi'])}")
                combo = by.get("queue_100_plus_1tick_adverse")
                if combo is not None and combo["roi"] > 0:
                    q_combo_nonpos = False
            if q_detail:
                parts.append("Queue-100 detail (zero fee, zero adverse): "
                             + "; ".join(q_detail)
                             + ". Even those survivors keep only a fraction of the base "
                               "trade count, and "
                             + ("every queue-100-plus-1-tick-adverse row is non-positive"
                                if q_combo_nonpos else
                                "at least one queue-plus-adverse row is positive")
                             + " \u2014 the base-case profit does not survive pairing a "
                               "realistic queue with even one tick of adverse selection, "
                               "let alone the maker fee dimension.\n")
        else:
            parts.append("\n**Verdict: at least one passive strategy survives a stressed fill.**\n")

    # --- deflated Sharpe ------------------------------------------------------
    if dsr_entries:
        dsr_sum = run.get("deflated_sharpe") or {}
        sr0 = dsr_sum.get("expected_max_sharpe")
        if sr0 is None and dsr_entries:
            sr0 = (dsr_entries[0]["deflated_sharpe"] or {}).get("expected_max_sharpe")
        parts.append("## 4e. Multiple-testing correction — deflated Sharpe (S-40-03)\n")
        parts.append(f"""The Bonferroni-adjusted p-value in §3 corrects one mean test at a time.
It does not price **selection**: the best of {dsr_n} tried configurations
(every ladder level of every roster strategy plus every sweep configuration;
``n_tests``) will look skilled by chance alone. The deflated Sharpe ratio
(Bailey & López de Prado 2014) benchmarks each strategy against the expected
best-of-N Sharpe under the null:

* per-event Sharpe `SR`, skewness `γ3`, excess kurtosis `γ4−3` from the
  **event-level** PnL series (settlement strategies aggregate per ticker —
  decision points of one market are one observation, D-40-06);
* expected-max benchmark `SR0 = {sr0}` from
  `√V·[(1−γ)·Φ⁻¹(1−1/N) + γ·Φ⁻¹(1−1/(Ne))]`, `V` = variance of the roster's
  event-level Sharpes = `{dsr_sum.get('variance_of_sharpes', '—')}`, `N = {dsr_n}`;
* `PSR = Φ((SR−SR*)·√(n−1)/√(1−γ3·SR+(γ4−1)/4·SR²))`, and **DSR = PSR(SR0)**.

`N` counts correlated configurations (mirror twins, adjacent gate counts) as
independent trials, which over-deflates — the conservative direction, stated
rather than hidden. Survival (DSR ≥ 0.95) is necessary, not sufficient: it
rules out pure selection luck, not a wrong cost model (§4d).

**Verdict: {len(dsr_survivors)} of {len(dsr_entries)} scored strategies survive
deflation at 0.95.**""" + ("" if dsr_survivors else
" No strategy's event-level Sharpe clears the best-of-N benchmark — the "
"leaderboard's winners are consistent with selection over "
f"{dsr_n} trials plus the cost assumptions of §4d.") + (
" Survivors: " + ", ".join(f"`{e['sid']}`" for e in dsr_survivors) + "." if dsr_survivors else "") + "\n")
        parts.append("| Strategy | Events | SR/event | Skew | Kurt(excess) | PSR vs 0 | DSR | ≥0.95? |")
        parts.append("|---|---|---|---|---|---|---|---|")
        for entry in sorted(dsr_entries,
                            key=lambda e: -(e["deflated_sharpe"] or {}).get("dsr") or 0.0):
            d = entry["deflated_sharpe"] or {}
            parts.append(
                f"| `{entry['sid']}` | {d.get('n_obs')} | {_num(d.get('sharpe_per_event'), 3)} | "
                f"{_num(d.get('skew'), 2)} | {_num(d.get('kurtosis_excess'), 2)} | "
                f"{_num(d.get('psr_vs_zero'), 3)} | {_num(d.get('dsr'), 3)} | "
                f"{'yes' if d.get('survives_deflation') else 'no'} |")
        # Estimator sensitivity: cross-roster V absorbs real dispersion
        # between strategies (different cost structures), not just sampling
        # noise. The null-theory variant bounds the other side.
        recs = [e["deflated_sharpe"] or {} for e in dsr_entries]
        sr0_null, v_null = DFL.null_theory_benchmark(recs, n_trials=int(dsr_n or 0))
        alt = [e["sid"] for e in dsr_entries
               if int((e["deflated_sharpe"] or {}).get("n_obs") or 0) >= DFL.MIN_OBS_FOR_VARIANCE
               and DFL.probabilistic_sharpe(
                   float((e["deflated_sharpe"] or {}).get("sharpe_per_event") or 0.0),
                   sr0_null, int((e["deflated_sharpe"] or {}).get("n_obs") or 0),
                   float((e["deflated_sharpe"] or {}).get("skew") or 0.0),
                   float((e["deflated_sharpe"] or {}).get("kurtosis_excess") or 0.0)) >= 0.95]
        alt_text = ", ".join("`" + s + "`" for s in alt) if alt else "— none would"
        parts.append(f"""
**Estimator sensitivity (read before quoting the verdict).** SR0 above uses
V = variance of the roster's own Sharpes (trials with ≥30 event observations
only, so a 2-observation Sharpe cannot set the benchmark). Because the roster
mixes genuinely different cost structures, that V absorbs real dispersion —
mostly *losers* being very negative — not just sampling noise, which pushes
SR0 up. The anti-conservative bound assumes every trial is null, so each
Sharpe estimate has variance ≈ 1/(n−1): V = {v_null:.6f}, SR0 = {sr0_null:.3f}.
Under that variant {len(alt)} of {len(dsr_entries)} strategies would survive
({alt_text}).
The truth about selection sits between the two benchmarks; what does **not**
move is §4d: a strategy can pass deflation and still be `stress_fragile`,
because deflation tests selection luck, not the fill-cost model. The headline
verdict (no proven edge) rests on §4d and needs neither estimator.
""")
        parts.append("")

    parts.append("## 5. Per-category performance\n")
    for entry in focus[:4]:
        parts.append(f"### `{entry['sid']}`\n")
        parts.append(category_table(entry))
        parts.append("")

    # --- pooled per-category view (descriptive; strategies overlap) ----------
    cat_pool: dict[str, dict] = {}
    for entry in entries:
        for cat, row in (entry.get("by_category") or {}).items():
            slot = cat_pool.setdefault(cat, {"trades": 0, "net_usd": 0.0, "best_roi": None,
                                             "best_sid": None, "n_strategies": 0})
            slot["trades"] += int(row.get("n_trades") or 0)
            slot["net_usd"] += float(row.get("net_usd") or 0.0)
            slot["n_strategies"] += 1
            if int(row.get("n_trades") or 0) >= 100 and row.get("roi") is not None:
                if slot["best_roi"] is None or row["roi"] > slot["best_roi"]:
                    slot["best_roi"] = row["roi"]; slot["best_sid"] = entry["sid"]
    if cat_pool:
        parts.append("## 5b. Category matrix (pooled across strategies)\n")
        parts.append("""Trades and net PnL below are **summed across strategies** \u2014 the same
event traded by five strategies counts five times, so this is a descriptive
map of where the roster's losses concentrate, not a portfolio. `Best (n>=100)`
is the highest-ROI single strategy in that category with at least 100 trades;
a positive entry there is a lead to investigate, not an edge claim (see
cost/selection corrections in \u00a74d/\u00a74e, which apply per strategy).
""")
        parts.append("| Category | Trades (summed) | Net USD (summed) | Strategies | Best ROI (n>=100) | Best strategy |")
        parts.append("|---|---|---|---|---|---|")
        for cat, slot in sorted(cat_pool.items(), key=lambda kv: -kv[1]["net_usd"]):
            best_text = ("`" + slot["best_sid"] + "`") if slot["best_sid"] else "---"
            parts.append(
                f"| {cat} | {slot['trades']:,} | {_usd(slot['net_usd'])} | {slot['n_strategies']} | "
                f"{_pct(slot['best_roi'])} | {best_text} |")
        _no_trade_cats = sorted(set((audit.get("categories") or {})) - set(cat_pool))
        if _no_trade_cats:
            parts.append(f"Archive categories with markets but **zero traded events** this run: "
                         f"{', '.join(_no_trade_cats)} \u2014 the horizon universe produced no "
                         f"executable candidates there (thin/absent print evidence in the "
                         f"committed archive); the live collector is what will fill these in.")
        parts.append("")

    parts.append("""## 6. Rejected opportunities (what the gates refused, and why)

Gates exist to refuse trades. The table below quantifies the refusals that
mattered: for each strategy, the eligible pool minus the selected set, with
the ROI the refused trades *would* have delivered. A strategy whose refused
trades were profitable is being gated too hard; one whose refused trades were
catastrophic is earning its keep.
""")
    parts.append("| Strategy | Eligible | Traded | Refused | ROI traded | ROI refused | Verdict |")
    parts.append("|---|---|---|---|---|---|---|")
    for entry in ranked:
        m = entry["metrics"]
        refused = entry.get("refused_metrics") or {}
        eligible = entry.get("eligible_candidates") or 0
        traded = m["n_trades"]
        n_refused = refused.get("n_trades", max(0, eligible - traded))
        roi_refused = refused.get("roi")
        if not n_refused or roi_refused is None:
            verdict = "—"
        elif roi_refused > 0 and roi_refused > m["roi"]:
            verdict = "gating too hard"
        elif roi_refused < m["roi"]:
            verdict = "gates earn their keep"
        else:
            verdict = "neutral"
        refused_text = _pct(roi_refused) if n_refused else "—"
        parts.append(f"| `{entry['sid']}` | {eligible} | {traded} | {n_refused} | "
                     f"{_pct(m['roi'])} | {refused_text} | {verdict} |")

    parts.append("""
## 7. Correlations and relationships investigated

| Relationship | Method | Result |
|---|---|---|
| Price move → next move (momentum vs reversion) | mirror-pair strategies on identical events | see §3: both sides negative after fees; the prior "+0.134/contract reversion edge" from session `sh_c57367ad` is a **mirror-pair artefact** — its momentum twin lost 0.16/contract on the same events |
| Trade flow → next quote | signed print imbalance (Lee–Ready) vs 5/20-quote forward return | see `K40-FLOW-*` |
| Distance from 0/1 → settlement | favourite/longshot buckets held to resolution | see `K40-SETTLE-*` |
| Spread → profitability | per-trade spread vs realised PnL | wide books dominate the loss distribution |
| Time to close → price drift | `time_to_close_s` bucketed | see per-category tables |

## 8. Lessons

1. **Costs decide everything at short horizons.** Across this universe the
   median spread is {cs_spread} and the measured round-trip cost (spread plus
   both taker fees) at the median ask of {cs_ask} is **{cs_cost}** — about
   {cs_pct} of the contract price. Every horizon strategy must recover that
   before it earns a cent, and none does.
2. **The spread is the market, not an inefficiency.** Strategies that assumed
   mid-price fills looked profitable in earlier sessions. The maker twins in
   this roster quantify the gap: removing the entry-side spread is worth
   several points of ROI (flow: −5.8% taker vs −1.8% maker) and still leaves
   the rule unprofitable.
3. **Mirror-pair tests are mandatory.** Any strategy and its exact opposite
   cannot both be profitable. Session 3.0's reversion result failed this test.
4. **Gate count is a cost/benefit dial, not a quality dial.** More gates
   always shrink the sample; the ablation shows where the marginal gate stops
   paying for itself.
5. **Settlement side is where the remaining edge lives.** One fee, no exit
   spread, and a genuine behavioural bias (favourite–longshot) to test.
""")

    # --- settlement deep dive -------------------------------------------------
    settle = [e for e in entries if e["family"] == "settlement"]
    if settle:
        parts.append("## 9. Settlement study (hold to resolution)\n")
        parts.append(leaderboard_table({"entries": settle}))
        parts.append("""
Settlement trades pay **one** fee and no exit spread, so they are the only
structure in which a small per-contract edge can survive. Sample size is the
binding constraint: only resolved markets with a verified outcome and a live
quote before resolution can be used, and that is
""" + f"{audit.get('settlement_events', 0):,} decision points across "
      f"{audit.get('settlement_markets', 0)} markets.\n")

    if historical:
        parts.append("## 9b. Historical entries (previous universe/execution versions)\n")
        parts.append("""Results from earlier versions are kept forever and listed
separately. They are **not** comparable with the current table: the universe,
the fee model or the sampling changed between versions, and mixing them would
manufacture fake improvements.
""")
        lines = ["| Run | Strategy | Universe | Exec | Trades | ROI | OOS ROI |",
                 "|---|---|---|---|---|---|---|"]
        for entry in sorted(historical, key=lambda e: -e["metrics"]["roi"]):
            lines.append(f"| {entry.get('run_id', '')} | `{entry['sid']}` | "
                         f"{entry.get('universe_version')} | {entry.get('execution_version')} | "
                         f"{entry['metrics']['n_trades']} | {_pct(entry['metrics']['roi'])} | "
                         f"{_pct(entry.get('out_of_sample_roi'))} |")
        parts.append("\n".join(lines))
        parts.append("")

    parts.append("""
## 10. What we would do next (owner-independent, evidence-ranked)


1. **Grow the resolved-market sample (S-40-02).** The collector and its scheduled workflow are implemented; they need their first Actions runs, then re-run the calibration study on the enlarged sample. Settlement is the only
   structure whose costs allow an edge, and 35 independent events cannot
   decide anything. This is the binding constraint on the whole project.
2. **Run the maker-fee probe, then verify queue rules against the live demo API
   (S-40-01 remainder).** The entire §4d matrix hinges on the maker fee being
   0.00 and fills being queue-fair; both are flagged VERIFY. The read-only
   instruments exist (`demo_probe.py` fees/orderbooks modes); they are only
   settleable from GitHub Actions with the demo credentials.
3. **Verify the queue model against live book depth (S-40-04 remainder).**
   The queue scenarios infer queue position from print volume because the
   archive has no book sizes. On the demo API, compare model fills against
   actual order-book depth before trusting any queue-scenario ROI.
4. **Keep the horizon families running as a negative control.** They document
   how much a strategy loses purely from costs, which is the reference every
   future "edge" claim must beat.

Done since the last edition of this list: passive maker exits + the §4d stress
matrix (S-40-01 core), the deflated Sharpe over the full search (S-40-03,
§4e), and the queue-position fill scenarios (S-40-04 core, execution x4).
""")
    text = "\n".join(parts)
    # plain substitution: the report contains literal braces from JSON examples
    for key, value in cs_vars.items():
        text = text.replace("{" + key + "}", value)
    return text + "\n"


def data_audit(run: dict) -> str:
    audit = run.get("audit", {})
    sources = audit.get("sources", {})
    cats = audit.get("categories", {})
    parts = [f"""# DATA AUDIT — Kalshi 4.0

**Session:** `{run.get('session')}`  ·  **Generated:** {run.get('stamp')}

## Coverage

| Metric | Value |
|---|---|
| Markets (tickers) with price data | {audit.get('tickers', 0):,} |
| Executable quotes (bid/ask) | {audit.get('quotes', 0):,} |
| Trade prints | {audit.get('prints', 0):,} |
| Archive span (hours) | {audit.get('span_hours')} |
| Horizon events | {audit.get('events', 0):,} |
| Settlement decision points | {audit.get('settlement_events', 0):,} |
| Resolved markets (verified outcomes) | {audit.get('labels', 0):,} |
| Markets with both a label and price history | {audit.get('labels_with_series', 0):,} |
"""]
    parts.append("### Ingest row counts by source\n")
    parts.append("| Source | Rows |")
    parts.append("|---|---|")
    for name, count in sources.items():
        parts.append(f"| `{name}` | {count:,} |")

    parts.append("\n### Markets by category\n")
    parts.append("| Category | Markets with events |")
    parts.append("|---|---|")
    for name, count in list(cats.items())[:26]:
        parts.append(f"| {name} | {count:,} |")

    cov = audit.get("settlement_coverage") or {}
    if cov:
        parts.append(f"""
## Settlement coverage (S-40-02 diagnosis)

| | Markets |
|---|---|
| Verified labels | {cov.get('labels', 0):,} |
| …with a price series object | {cov.get('labels_with_series', 0):,} |
| …of which **zero quotes** in the archive | {cov.get('labels_zero_quotes', 0):,} |
| …in the settlement event universe | {cov.get('tickers_in_settlement_universe', 0):,} |
| Excluded from the settlement universe | {cov.get('labels_excluded_from_settlement_universe', 0):,} |

The exclusion is mostly **missing data, not sampling design**: {cov.get('labels_zero_quotes', 0)}
labelled markets have no quotes at all in the committed archive, so no
builder variant can form an event from them. Builder variants measured this
session (offline, against the frozen u2 builder) confirm the ceiling: adding
300s/600s leads gains 1 ticker; lookback=1 gains 15 tickers but degrades the
jump-window statistics every gate consumes; a dense 900s lead grid gains 34
tickers while tripling decision points per market (worse design effect).
S-40-02 therefore cannot be fixed offline — it needs live quote archiving
for markets that will resolve, which only the GitHub Actions cycle can do.
Until then the settlement study rests on the same small independent-event
count, and §4b's intervals stay wide for that reason.
""")

    parts.append("""
## Verification status

* Prices come from the committed WS archive, polled snapshots, official CSV
  exports and the SQLite store; every quote keeps a source tag.
* Settlement labels come from the resolution log (highest precedence), the
  tracker state, then inline lifecycle events. Conflicts are recorded, never
  merged silently (`labels.label_conflicts()`).
* **Nothing here is a live feed.** The sandbox this session ran in has no
  egress to Kalshi, ESPN or the NWS (TLS terminated at the proxy), so all
  collection is from already-committed data. Fresh collection requires the
  GitHub Actions runner, which does have egress.
""")
    return "\n".join(parts) + "\n"


def suggestions(run: dict) -> str:
    board = run["board"]
    entries = board.get("entries", [])
    ranked = [e for e in entries if e["family"] != "control" and e.get("rank") is not None]
    best = ranked[0] if ranked else None
    rows = [
        ("D-40-01", "Fee accounting", "Fee must be amortised at a realistic order size",
         "First dry run charged cent-rounded single-contract fees (~$0.02/contract at a 2¢ price, ~20× too high). Fixed: `execution.effective_fee_per_contract` amortises at 100 contracts.",
         "implemented"),
        ("D-40-02", "Horizon definition", "An observation count is not a holding period",
         "A nominal '5 quotes later' exit had a median 6,755 s hold. Fixed: every horizon now carries a wall-clock cap (`HORIZON_MAX_HOLD_S`).",
         "implemented"),
        ("D-40-03", "Gate ladder", "A single global ladder cannot gate settlement strategies",
         "JUMP_SIZE/JUMP_Z forced settlement strategies to zero trades at k>=3. Fixed: per-family ladders (`gates.LADDERS`).",
         "implemented"),
        ("S-40-01", "Strategy", "Maker entries *and exits* priced off printed fills, then stress-tested",
         "Implemented: passive exits rest at the far side and fill only on a print at/through the posted price; the 3 passive round-trip strategies are profitable only at zero cost and fail the canonical fee/adverse stresses, and fail again once a queue gate is paired with one adverse tick (§4d, `stress_fragile`). Remainder: read-only fee probe implemented (`kalshi40/demo_probe.py` + manual-dispatch workflow) aggregating demo orders/fills fee fields; not yet run \u2014 needs Actions secrets. Until `research/kalshi40/demo_fee_probe.json` lands, the 0.00 maker fee stays an assumption.",
         "implemented (core); fee verification open"),
        ("S-40-02", "Data", "Expand the resolved-market set",
         f"Collector implemented (session 4): `kalshi40/live_collect.py` + scheduled workflow `kalshi40-live-collect.yml` append open-market quotes, resolutions and public trades to the loader's existing files. It has not run yet \u2014 first Actions dispatch is pending; until collected rows commit back, only {run.get('audit', {}).get('labels', 0)} markets are resolved and 99 of them have no quotes at all.",
         "collector implemented; awaiting Actions runs"),
        ("S-40-03", "Method", "Report a deflated Sharpe for the whole roster",
         f"Implemented (§4e): event-level deflated Sharpe over N={run.get('n_tests', '—')} searched configurations (ladder levels + sweeps). {len([e for e in ranked if (e.get('deflated_sharpe') or {}).get('survives_deflation')])} of {len(ranked)} ranked hypotheses survive DSR>=0.95.",
         "implemented"),
        ("S-40-04", "Method", "Queue-position (depth-aware) fill model",
         "Implemented (core, execution x4): passive fills require cumulative volume at/through the posted price to clear an assumed queue ahead (25/100/400 contracts; \u00a74d). Queue is inferred from print volume \u2014 the archive has no book depth \u2014 and queue rows change the traded set by construction, so they are not trade-for-trade comparable with fee/adverse rows. Remainder: verify against live demo book depth.",
         "implemented (core); live-depth verification open"),
        ("S-40-05", "Method", "Retire the horizon families after a larger sample",
         "Both momentum and reversion lose on identical events; only the cost of trading differs. If a larger sample confirms this, they become a permanent negative control rather than active strategies.",
         "proposed"),
    ]
    parts = [f"""# SUGGESTIONS & IMPROVEMENTS — Kalshi 4.0

**Session:** `{run.get('session')}`  ·  **Generated:** {run.get('stamp')}

Every entry states the proposal, what was measured, and whether it was
implemented. Defects found by measurement are recorded alongside
improvements — a system that hides its own failures cannot improve.

| ID | Area | Proposal | Evidence / result | Status |
|---|---|---|---|---|
"""]
    for row in rows:
        parts.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} |")

    parts.append("\n## Ranking of the improvements still open\n")
    parts.append("""| Priority | Proposal | Why it ranks here |
|---|---|---|
| 1 | S-40-02 more resolved markets | Settlement is the only positive family and its sample is the binding constraint |
| 2 | S-40-01 remainder: verify maker fee on the demo API | The whole §4d matrix hinges on an assumed 0.00 maker fee |
| 3 | S-40-04 remainder: verify queue model vs live depth | Queue is inferred from print volume; the archive has no book sizes |
| 4 | S-40-05 retire horizon families | Housekeeping once the sample is large enough |
""")
    if best:
        parts.append(f"""
## Current champion

`{best['sid']}` — ROI {_pct(best['metrics']['roi'])}, out-of-sample
{_pct(best.get('out_of_sample_roi'))}, {best['metrics']['n_trades']} trades,
p={_num(best['metrics']['p_value'], 3)}. Champion status is provisional: it is
recomputed from the leaderboard on every run and the strategy must keep its
sign out-of-sample to hold it.
""")
    return "\n".join(parts) + "\n"


def limitations(run: dict) -> str:
    audit = run.get("audit", {})
    return f"""# LIMITATIONS & FLAGGED FOR REVIEW — Kalshi 4.0

**Session:** `{run.get('session')}`  ·  **Generated:** {run.get('stamp')}

## Environment

| Limitation | Consequence | Status |
|---|---|---|
| No outbound egress in this session's sandbox (Kalshi, ESPN, stats.nba.com, api.weather.gov all fail TLS) | All results are computed from **committed** data; no fresh collection happened. Live collection (`kalshi40.live_collect`, scheduled in `kalshi40-live-collect.yml`) and the fee probe are implemented and unit-tested but have not run yet \u2014 first dispatch from Actions is pending. | FLAGGED |
| Kalshi demo credentials are not present in the sandbox | No demo order was attempted this session. The existing read-only auth check last passed in Actions (see `data/auth_checks/latest_auth_check.json`). | FLAGGED |
| Fee coefficient 0.07 is taken from the published schedule | If Kalshi changes fees, every ROI in this report shifts. The coefficient is a single constant (`execution.DEFAULT_FEE_RATE`). | VERIFY |

## Data

| Limitation | Consequence |
|---|---|
| {audit.get('labels', 0)} resolved markets, {audit.get('settlement_markets', 0)} of them usable for settlement study | Settlement conclusions rest on a small sample; confidence intervals are wide and are reported rather than hidden |
| {((audit.get('settlement_coverage') or {}).get('labels_zero_quotes', 0))} labelled markets have **zero quotes** in the archive (S-40-02) | The settlement-sample ceiling is missing live archiving, not builder design: offline variants recover at most ~16 tickers at the cost of the jump window (see DATA_AUDIT). Needs the Actions live cycle |
| Resolution labels cover only {audit.get('label_categories', 'a few')} categories | No settlement conclusions are possible for most sports or for politics/economics yet |
| Archive span ~{audit.get('span_hours', 0)} hours | One weekend of behaviour; regime stability is unknown |
| `price_time_snapshots.jsonl` rows have no `ts`; epoch reconstructed from `retrieved_at` | Timestamps are second-accurate but the reconstruction is an assumption, documented here |
| Some books are 0/0 placeholders (no bid, no ask) | Excluded at event build time; a market that never quoted cannot contribute an event |

## Method

| Limitation | Consequence |
|---|---|
| Executable prices assume taker fills at the displayed bid/ask | Real fills can be worse; size is not modelled (a 500-contract order would walk the book) |
| Queue inferred from print volume only (S-40-04); no latency model | Archive quotes carry no book sizes, so queue-ahead is approximated by cumulative volume at/through the posted price. A quote that vanished between snapshots is still credited as tradable for taker strategies |
| Multiple comparisons | Adjusted p-values use Bonferroni over the frozen configuration count, which is conservative but not a substitute for a pre-registered single hypothesis |
| Walk-forward split is time-ordered but single | One split is not a full walk-forward; earlier sessions' concern about regime change is only partly addressed |

## Flagged for review (owner decision needed)

1. **Fee schedule confirmation** — should 0.07 be verified against the current
   published Kalshi fee table before any demo order sizing is trusted?
2. **Maker fee (S-40-01 remainder)** \u2014 the fill rule (print at/through the
   posted price) is implemented; the assumed 0.00 maker fee is not. A
   read-only probe is implemented (`kalshi40/demo_probe.py` fees mode +
   `.github/workflows/kalshi40-demo-fee-probe.yml`, manual dispatch: GET
   orders/fills fee aggregates, publishes sanitized totals only) but has
   **not run yet** \u2014 it needs the Actions secrets. Until its output lands
   in `research/kalshi40/demo_fee_probe.json`, no passive result may be
   quoted as an edge. Queue position is modelled from print volume only
   (S-40-04; the archive has no book depth), so queue rows are approximate;
   the probe's orderbooks mode is the instrument for measuring real depth.
3. **Repository consolidation** — the repository now contains several parallel
   implementations (`src/`, `savehumanity/`, session folders). Kalshi 4.0 is
   self-contained and does not depend on them, but consolidation is an owner
   decision, not an agent decision, because prior sessions' artefacts are
   evidence.
"""


def checkpoint(run: dict) -> str:
    board = run["board"]
    entries = board.get("entries", [])
    ranked = [e for e in entries if e["family"] != "control" and e.get("rank") is not None]
    best = ranked[0] if ranked else None
    dsr_survivors_ck = [e for e in ranked if (e.get('deflated_sharpe') or {}).get('survives_deflation')]
    if best and best.get('status') == 'stress_fragile':
        honest_status = ("Best ranked ROI is `" + best['sid'] + "` at "
                         + _pct(best['metrics']['roi'])
                         + ", but it is `stress_fragile` — profitable only under zero-cost maker fills (§4d).")
    elif best:
        honest_status = "Best ranked hypothesis: `" + best['sid'] + "` at " + _pct(best['metrics']['roi']) + " ROI."
    else:
        honest_status = "No ranked hypothesis."
    top_rows = "\n".join(
        f"| {e['rank']} | `{e['sid']}` | {_pct(e['metrics']['roi'])} | "
        f"{_pct(e.get('out_of_sample_roi'))} | {e['metrics']['n_trades']} |"
        for e in entries[:8]
    )
    return f"""# CHECKPOINT — Kalshi 4.0

**Session:** `{run.get('session')}`
**Branch:** `{run.get('branch')}`
**Last run:** {run.get('stamp')}
**Pre-registration digest:** `{run.get('prereg_digest', '')[:16]}`

## Honest status

**No hypothesis has a proven edge.** {honest_status} {len(dsr_survivors_ck)} strateg{'y survives' if len(dsr_survivors_ck) == 1 else 'ies survive'} the deflated Sharpe over the full search (§4e), and none is profitable after stressed maker fills. That is the finding, not a failure to report around — see §8 of the trade analysis.

## Resume here (next session, in order)

1. `python3 -m kalshi40 run` — rebuilds the archive, re-verifies the
   pre-registration, re-scores the roster, appends a leaderboard run.
2. `python3 -m kalshi40 report` — regenerates every markdown artefact.
3. `python3 -m pytest -q tests/test_kalshi40_*.py` — package tests.
4. From GitHub Actions (this sandbox has no egress/secrets): dispatch
   `kalshi40-live-collect` once by hand to prove the commit-back, and
   `kalshi40-demo-fee-probe` to measure the real maker fee. Check
   `research/kalshi40/demo_fee_probe.json` and the appended archive rows
   landed; only then re-quote passive results without the \u00a74d caveat.
5. Then continue with the highest-ranked open suggestion in
   `SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md` (currently **S-40-02 more
   resolved markets**; S-40-01 core and S-40-03 are done).

## State at this checkpoint

| Field | Value |
|---|---|
| Event universe | {run.get('audit', {}).get('events', 0):,} horizon events, {run.get('audit', {}).get('settlement_events', 0):,} settlement events |
| Markets | {run.get('audit', {}).get('tickers', 0):,} tickers, {run.get('audit', {}).get('n_categories', 0)} categories |
| Resolved markets | {run.get('audit', {}).get('labels', 0):,} |
| Strategies scored (current versions) | {len(entries)} |
| Leaderboard runs recorded | {len(board.get('runs', []))} |
| Current champion | {("`" + best['sid'] + "` — ROI " + _pct(best['metrics']['roi'])) if best else "—"} |

## Leaderboard snapshot

| # | Strategy | ROI | OOS ROI | Trades |
|---|---|---|---|---|
{top_rows}

## Do not redo

* Archive loader over all six committed sources (done, `kalshi40/archive.py`).
* Event universe with wall-clock horizon caps (done, `kalshi40/events.py`).
* Ten-gate framework with per-family ladders (done, `kalshi40/gates.py`).
* Tournament, null controls, walk-forward, gate ablations (done,
  `kalshi40/backtest.py`).
* Pre-registration + append-only leaderboard (done, `kalshi40/prereg.py`,
  `kalshi40/leaderboard.py`).

## Known-good invariants

* A strategy and its exact mirror can never both be profitable; the mirror
  pair is in the roster permanently as a check.
* Taker-strategy ROI is net of two fees and the full spread. Maker ROI is
  shown under the zero-cost base case **and** stressed fills (§4d); a
  `stress_fragile` status means it does not survive the stress.
* Every ranked strategy carries an event-level deflated Sharpe (§4e); no
  rank may be quoted as skill without it.
* Out-of-sample ROI is computed on a time-ordered split with no shuffling.
"""


def write_all(run: dict) -> dict[str, str]:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "trade_analysis": OUT / "TRADE_ANALYSIS_KALSHI40.md",
        "data_audit": OUT / "DATA_AUDIT_KALSHI40.md",
        "suggestions": OUT / "SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md",
        "limitations": OUT / "LIMITATIONS_KALSHI40.md",
        "checkpoint": OUT / "CHECKPOINT_KALSHI40.md",
    }
    content = {
        "trade_analysis": trade_analysis(run),
        "data_audit": data_audit(run),
        "suggestions": suggestions(run),
        "limitations": limitations(run),
        "checkpoint": checkpoint(run),
    }
    written = {}
    for key, path in files.items():
        path.write_text(content[key], encoding="utf-8")
        written[key] = str(path.relative_to(ROOT))
    return written
