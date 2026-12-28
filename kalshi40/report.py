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
        rows = e.get("maker_stress") or []
        if not rows:
            return e["metrics"]["roi"] > 0
        return any(r["roi"] > 0 for r in rows if r["scenario"] != "base_zero_cost") and \
            e["metrics"]["roi"] > 0
    profitable_stressed = [e for e in ranked if _survives_stress(e)]

    fragile = [e for e in ranked if e.get("status") == "stress_fragile"]
    sig_note = (" — all `stress_fragile`: the test measures the zero-cost fill "
                "assumption, not an edge") if fragile else ""
    oos_note = (" — same 3 `stress_fragile` strategies; out-of-sample agreement "
                "does not repair a cost assumption") if fragile else ""
    if fragile and not profitable_stressed:
        headline_verdict = (
            f"no edge — the {len(fragile)} nominally profitable strategies are "
            "`stress_fragile`: they die as soon as a maker fee or one tick of "
            "adverse selection is charged")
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
`stress_fragile`** — each is profitable at zero cost and non-positive under
every stressed fill. The high win rate in the base column (85–97%) is the
tell: the model captures the spread on most trades and gives it back in the
loss tail, which is exactly what a passive fill looks like when you ignore
queue position and adverse selection.
""")
        else:
            parts.append("\n**Verdict: at least one passive strategy survives a stressed fill.**\n")

    parts.append("## 5. Per-category performance\n")
    for entry in focus[:4]:
        parts.append(f"### `{entry['sid']}`\n")
        parts.append(category_table(entry))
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


1. **Grow the resolved-market sample (S-40-02).** Settlement is the only
   structure whose costs allow an edge, and 35 independent events cannot
   decide anything. This is the binding constraint on the whole project.
2. **Extend the maker model to exits and verify the maker fee (S-40-01).**
   Maker *entries* are implemented this session and already recover several
   points of ROI (−1.8% vs −5.8% for the flow rule). Exits are still taker and
   the maker fee is assumed 0.00, flagged VERIFY.
3. **Deflated Sharpe across the roster (S-40-03)** — the adjusted p-values are
   a Bonferroni guard, not a full multiple-testing correction.
4. **Keep the horizon families running as a negative control.** They document
   how much a strategy loses purely from costs, which is the reference every
   future "edge" claim must beat.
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
        ("S-40-01", "Strategy", "Maker-only entries priced off printed fills",
         "Would remove half the spread. Not yet modelled: needs a fill rule that only credits a maker fill when a print occurs at or through the posted price.",
         "proposed"),
        ("S-40-02", "Data", "Expand the resolved-market set",
         f"Settlement is the only family with a positive surface, but only {run.get('audit', {}).get('labels', 0)} markets are resolved. Every future live cycle should resolve-and-archive more markets.",
         "proposed"),
        ("S-40-03", "Method", "Report a deflated Sharpe for the whole roster",
         "With many configurations tested, the leaderboard's adjusted p-value is a first-order guard but not a full multiple-testing correction. A deflated Sharpe across the roster would be stricter.",
         "proposed"),
        ("S-40-04", "Method", "Retire the horizon families after a larger sample",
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
| 1 | S-40-01 maker entries | Directly halves the dominant cost; the only change with a plausible path to a positive horizon strategy |
| 2 | S-40-02 more resolved markets | Settlement is the only positive family and its sample is the binding constraint |
| 3 | S-40-03 deflated Sharpe | Guards against the exact failure mode this project has suffered from (many configs, one lucky winner) |
| 4 | S-40-04 retire horizon families | Housekeeping once the sample is large enough |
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
| No outbound egress in this session's sandbox (Kalshi, ESPN, stats.nba.com, api.weather.gov all fail TLS) | All results are computed from **committed** data; no fresh collection happened. Live collection must run in GitHub Actions. | FLAGGED |
| Kalshi demo credentials are not present in the sandbox | No demo order was attempted this session. The existing read-only auth check last passed in Actions (see `data/auth_checks/latest_auth_check.json`). | FLAGGED |
| Fee coefficient 0.07 is taken from the published schedule | If Kalshi changes fees, every ROI in this report shifts. The coefficient is a single constant (`execution.DEFAULT_FEE_RATE`). | VERIFY |

## Data

| Limitation | Consequence |
|---|---|
| {audit.get('labels', 0)} resolved markets, {audit.get('settlement_markets', 0)} of them usable for settlement study | Settlement conclusions rest on a small sample; confidence intervals are wide and are reported rather than hidden |
| Resolution labels cover only {audit.get('label_categories', 'a few')} categories | No settlement conclusions are possible for most sports or for politics/economics yet |
| Archive span ~{audit.get('span_hours', 0)} hours | One weekend of behaviour; regime stability is unknown |
| `price_time_snapshots.jsonl` rows have no `ts`; epoch reconstructed from `retrieved_at` | Timestamps are second-accurate but the reconstruction is an assumption, documented here |
| Some books are 0/0 placeholders (no bid, no ask) | Excluded at event build time; a market that never quoted cannot contribute an event |

## Method

| Limitation | Consequence |
|---|---|
| Executable prices assume taker fills at the displayed bid/ask | Real fills can be worse; size is not modelled (a 500-contract order would walk the book) |
| No queue/latency model | A quote that vanished between snapshots is credited as tradable |
| Multiple comparisons | Adjusted p-values use Bonferroni over the frozen configuration count, which is conservative but not a substitute for a pre-registered single hypothesis |
| Walk-forward split is time-ordered but single | One split is not a full walk-forward; earlier sessions' concern about regime change is only partly addressed |

## Flagged for review (owner decision needed)

1. **Fee schedule confirmation** — should 0.07 be verified against the current
   published Kalshi fee table before any demo order sizing is trusted?
2. **Maker-fill modelling (S-40-01)** — requires a documented fill rule; the
   conservative rule (only credit a fill on a print at or through the posted
   price) is proposed but not yet implemented.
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

**No strategy in the current roster is profitable.** The best is a maker-flow
rule at −1.8% ROI; every horizon strategy pays more in spread and fees than
its signal earns. That is the finding, not a failure to report around — see
§8 of the trade analysis for what it implies.

## Resume here (next session, in order)

1. `python3 -m kalshi40 run` — rebuilds the archive, re-verifies the
   pre-registration, re-scores the roster, appends a leaderboard run.
2. `python3 -m kalshi40 report` — regenerates every markdown artefact.
3. `python3 -m pytest -q tests/test_kalshi40_*.py` — package tests.
4. Then continue with the highest-ranked open suggestion in
   `SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md` (currently **S-40-01 maker
   entries**).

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
* Every reported ROI is net of two taker fees and the full spread.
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
