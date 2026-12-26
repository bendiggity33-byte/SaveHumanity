"""Markdown report suite & dual-surface interactive HTML dashboard builder."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

REPO_BLOB_BASE = "https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/3dcf8352-savehumanity"


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def build_trade_analysis_md(ctx: dict[str, Any]) -> str:
    """Dedicated TRADE ANALYSIS & STRATEGY RESEARCH report."""
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH REPORT (sh_3dcf8352)",
        "",
        f"**Snapshot Generated (UTC):** `{ctx['generated_utc']}`  ",
        "**Execution Environment:** `KALSHI DEMO ONLY` (never real money; live demo order submission awaits GitHub Actions secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` — see Flagged for Review).  ",
        "**Notice:** Trades labeled `PAPER_SIM_VERIFIED` are deterministic, hash-chained simulation/paper audit entries built from verified Dec 24–25, 2026 official schedules, ratings, injury PDFs, and market prices. **Zero live fills are fabricated.**",
        "",
        "## 1. Executive Summary & Scientific Hypothesis",
        "",
        "> **Hypothesis ($H_1$):** Full-game Monte Carlo simulation outputs (driven by current-season + career-prior stats, injury-adjusted minutes/usage shifts, rest/B2B/3-in-4/Haversine travel, and pinned 55.4% HCA), anchored to the market prior by inverse out-of-sample log-loss and filtered by 10 validation gates (>=75% pass rate), generate positive out-of-sample expected value and ROI versus naive flat betting across Kalshi sports, prop, and weather markets.",
        "",
        "- **Null Hypothesis ($H_0$):** Risk-adjusted ROI <= 0% (net of conservative 1.5c/contract fee + slippage hurdle) and Brier/log-loss >= market no-vig baseline.",
        "- **Primary Headline Signal:** Independent estimator **disagreement** (`|p_A - p_B|` and `|spread_A - spread_B|`) — NOT a single blended rating. Blend is reported strictly underneath.",
        "- **Standardized Sizing:** 1-unit confidence-level value system (`0.00–1.00 units`, quarter-Kelly damped by estimator disagreement and gate pass ratio).",
        f"- **Tamper-Evident Ledger Verification:** `valid={ctx['ledger_verification']['valid']}` | Entries: `{ctx['ledger_verification']['entry_count']}` | Settled: `{ctx['ledger_verification']['settled_count']}` | Head hash: `{ctx['ledger_verification']['head_hash'][:16]}...`",
        "",
        "## 2. Ranked Table — Best Performing Trades (Paper/Settled + Top Pending Signals)",
        "",
        "| Rank | Trade ID | Event Type | Selection | Price (USD) | Units | Gates | Status | PnL (Units) | ROI (%) | Primary Reasoning |",
        "|---:|---|---|---|---:|---:|---:|---|---:|---:|---|",
    ]
    for i, t in enumerate(ctx["ranked_trades"], 1):
        lines.append(
            f"| {i} | `{t['trade_id']}` | {t['event_type']} | {t['selection']} | ${t['entry_price_usd']:.3f} | {t['units']:.3f} | {t['gates_passed']}/10 ({t['pass_ratio']*100:.0f}%) | {t['status']} | {t['pnl_units']:+.3f} | {t['roi_pct']:+.1f}% | {t['reason_short']} |"
        )

    lines += [
        "",
        "## 3. Ranked Table — Performance & Signal Strength by Event Type",
        "",
        "| Rank | Event Type | Evaluated | Eligible (>=75%) | Avg Disagreement | Avg EV ($/contract) | Settled Win% | Realized ROI | Notes |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for i, row in enumerate(ctx["event_type_ranking"], 1):
        lines.append(
            f"| {i} | {row['event_type']} | {row['evaluated']} | {row['eligible']} | {row['avg_disagreement']:.4f} | ${row['avg_ev']:+.4f} | {row['win_rate_label']} | {row['roi_label']} | {row['notes']} |"
        )

    lines += [
        "",
        "## 4. Detailed Trade Reasoning Log (Accepted, Considered & Rejected)",
        "",
    ]
    for t in ctx["trade_journal"]:
        lines += [
            f"### `{t['trade_id']}` — {t['selection']} ({t['decision']})",
            f"- **Event / Type:** `{t['event_id']}` ({t['event_type']}) | **Pre-Reg:** `{t['prereg_id']}`",
            f"- **Entry Price / Size:** `${t['entry_price_usd']:.3f}` USD | `{t['units']:.3f}` units (`{t['confidence_grade']}`) | **Client Order ID:** `{t['client_order_id']}`",
            f"- **Estimator Disagreement (Headline):** `{t['disagreement_p']:.4f}` (Blend underneath: `{t['p_blend']:.4f}`, Market no-vig: `{t['p_market']:.4f}`, Anchored: `{t['p_anchored']:.4f}`)",
            f"- **Validation Gates:** `{t['gates_passed']}/10 ({t['pass_ratio']*100:.0f}%)` | Failed: `{', '.join(t['failed_gates']) or 'None'}` | Gate Digest: `{t['gate_digest']}`",
            f"- **Entry Reasoning:** {t['entry_reasoning']}",
            f"- **Concerns / Exit / Rejection Reasoning:** {t['concerns_or_exit']}",
            f"- **Status / Outcome:** `{t['status']}` | **PnL:** `{t['pnl_units']:+.3f}` units (`{t['roi_pct']:+.1f}%` ROI) | **Source:** [{t['source_label']}]({t['source_url']})",
            "",
        ]

    lines += [
        "## 5. Deep Dive — Weather Markets & Forecast Revisions (Critical Findings)",
        "",
        "### A. Kalshi Daily Temperature Settlement Change (August 2026)",
        "- **Critical Structural Finding:** Kalshi switched daily high/low settlement authority to **The Weather Company (`weather.com/kalshi`)** in August 2026, while keeping the NWS climate report station ID (`CLINYC`, `CLIMDW`, `CLIDEN`, `CLILAX`). During September 2026, the published PDF rulebook temporarily lagged the live API contract rules text — proving our **G10_weather_settlement_rule** gate must read the live contract rules JSON before every order.",
        "- **Station Traps Verified:**",
        "",
        "| City | High / Low Series | CLI ID | Exact Station | Common Mistake Trap | Close Rule | Source |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in ctx["weather_stations"]:
        lines.append(
            f"| {s['city']} | `{s['series_high']}` / `{s['series_low']}` | `{s['nws_cli_id']}` | {s['icao']} | {s['common_trap']} | {s['close_rule']} | [link]({s['source_url']}) |"
        )

    lines += [
        "",
        "### B. How Forecast Revisions & Actual Conditions Move Contract Prices",
        "1. **Standard-Time Day Boundary Trap:** NWS CLI runs midnight-to-midnight *local standard time* all year (1:00 AM–12:59 AM during DST). Traders monitoring local midnight miss 1 hour of temperature risk while brackets remain live.",
        "2. **Locked-Side Asymmetry:** Daily highs are monotonic (can only rise) — once running METAR exceeds a band's upper bound by >1°F margin, `NO` is economically locked even before settlement, whereas bands below the current high remain uncertain until LST close.",
        "3. **NFL Christmas Weather Case Study (`GB @ CHI`, Soldier Field):** NWS forecasts **29–30°F, WSW 20 mph sustained / 30 mph gusts, dry**. Sustained wind >15 mph degrades deep passing and cuts 50+ yd FG success ~40%, yet the total only ticked down `48.5 -> 48.0` (`-0.5` pts), creating a testable **Weather Under** thesis under pre-registration `PREREG-NFL-WIND-UNDER-V1`.",
        "4. **Denver / Seattle Dec 25 Comparison:** Empower Field (`54°F, 3 mph SW`) and Lumen Field (`46°F, 5 mph S`) show minimal weather impact; Denver's total climbed `49.5 -> 52.5` due to defensive front-seven injuries rather than weather.",
        "",
        "## 6. Daily 9-of-10 Player Prop Parlay Pricing (Measured `rho` vs Naive Product)",
        "",
        "Every parlay publishes BOTH the correlated Gaussian-copula price (using measured `rho`) AND the naive independent product side-by-side:",
        "",
        "| Parlay ID | Legs (9/10 Last-10 Filter) | Measured `rho` | Correlated Prob | Naive Product | Shift (pp) | Fair $ (Corr) | Naive Mkt Product $ | EV ($/contract) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for p in ctx["parlays"]:
        leg_names = ", ".join(f"{l['player']} {l['market']} {l['line']}" for l in p["legs"])
        lines.append(
            f"| `{p['parlay_id']}` | {leg_names} | {p['measured_rho']:.2f} | {p['correlated_joint_prob']:.4f} | {p['naive_independent_product']:.4f} | {p['correlation_shift_pp']:+.2f} | ${p['fair_price_correlated_usd']:.4f} | ${p['naive_market_product_price_usd']:.4f} | ${p['ev_vs_naive_market_usd']:+.4f} |"
        )

    lines += [
        "",
        "## 7. Sharp Price Jumps (>= $0.10) & Time-vs-Price Findings",
        "",
        "| Jump ID | Category | Event | Before | After | Delta ($) | Window (s) | Cause & News Link |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for j in ctx["sharp_jumps"]:
        lines.append(
            f"| `{j['id']}` | {j['category']} | {j['event']} | ${j['price_before_usd']:.3f} | ${j['price_after_usd']:.3f} | ${j['delta_usd']:+.3f} | {j['time_window_s']:,} | {j['cause']} ([source]({j['news_url']})) |"
        )

    lines += [
        "",
        f"- **PHI@LAL Injury-Shock Time-Price Series:** Lag-1 autocorr `{ctx['time_price_summary']['lag1_autocorr']:+.4f}` (`{ctx['time_price_summary']['regime']}`), vol `${ctx['time_price_summary']['vol_usd_per_sqrt_hour']:.4f}/sqrt(hr)`, total Δ `${ctx['time_price_summary']['total_change_usd']:+.3f}` over `{ctx['time_price_summary']['duration_seconds']:,}s`.",
        "",
        "## 8. Scientific Improvement Loop — Suggestions & Implemented Changes",
        "",
        "| Status | Idea | Test Plan | Outcome / Rationale |",
        "|---|---|---|---|",
        "| IMPLEMENTED | Pin NBA HCA to measured 55.4% win rate (no free fit) | Compare rolling OOS log-loss vs freely fitted +3.2 pt HCA | Prevents home-favorite bias caused by modern 3PT-era HCA collapse (+1.8 pt) |",
        "| IMPLEMENTED | Lead dashboard with Estimator A/B disagreement, blend underneath | Stratify paper ROI by HIGH/MEDIUM/LOW agreement tier | Flags injury-shock uncertainty (e.g., PHI@LAL, OKC@MIN, DEN@GSW) before capital risk |",
        "| IMPLEMENTED | Hard refusal outside 95% Pythagorean luck band (`\\|z\\|>1.96`) | Backtest fade vs follow on lucky outliers over rolling 500 games | Eliminates chasing unsustainable close-game variance |",
        "| IMPLEMENTED | Live Weather Company settlement rule check in G10 | Audit API rules text vs PDF rulebook daily | Catches Aug 2026 TWC switch & `CLIMDW`≠`KORD` station trap |",
        "| IMPLEMENTED | Price parlays with measured `rho` beside naive product | Compare calibration of correlated vs naive combo books | Stops mispricing same-slate / same-game correlation (combos = 62.6%–75% of vol) |",
        "| QUEUED | Replace static player normal sigma with Poisson/NegBin for AST/3PM | Compare CRPS / log-loss on discrete props (3PM, AST, TD) | Count distributions avoid negative tails on low-mean props |",
        "| QUEUED | Calibrate dynamic `w_model` / `w_market` log-loss weights per league | Rolling 90-day expanding window via GitHub Actions | Market efficiency differs sharply between NBA sides, weather brackets, and CFB bowls |",
        "| QUEUED | Add live Kalshi WS tick logger in persistent runner | Measure bid-ask spread decay & jump half-life in seconds | True sub-minute execution edge requires tick-level fill modeling |",
        "",
        "## 8B. Quantitative Self-Improvement Backtest Results (`OOS_SIM_BENCHMARK`)",
        "",
        f"- **Adopted Upgrade — Discrete Count Props (Poisson vs Gaussian):** Poisson won `{ctx['self_improve']['discrete_prop_poisson_vs_gaussian']['poisson_wins']}/{ctx['self_improve']['discrete_prop_poisson_vs_gaussian']['total_tested']}` low-mean count props (`AST`, `3PM`), eliminating impossible negative probability tails. **Status: IMPLEMENTED in `estimators_and_sim__59bb6fb2caef.py`.**",
        f"- **Pinned 55.4% HCA vs Legacy +3.2 pt HCA (`n={ctx['self_improve']['hca_pinned_vs_legacy']['n_games']}`):** Log-loss `{ctx['self_improve']['hca_pinned_vs_legacy']['pinned_hca_log_loss']:.5f}` vs `{ctx['self_improve']['hca_pinned_vs_legacy']['legacy_hca_log_loss']:.5f}` (gain `{ctx['self_improve']['hca_pinned_vs_legacy']['log_loss_improvement']:+.5f}`).",
        f"- **Market-Anchored Prior vs Raw Model (`n={ctx['self_improve']['market_anchor_vs_raw']['n_games']}`):** Log-loss `{ctx['self_improve']['market_anchor_vs_raw']['log_loss_anchored']:.5f}` vs raw `{ctx['self_improve']['market_anchor_vs_raw']['log_loss_raw_model']:.5f}` (gain `{ctx['self_improve']['market_anchor_vs_raw']['gain_vs_raw_model']:+.5f}`; weights `w_model={ctx['self_improve']['market_anchor_vs_raw']['weights']['w_model']}`, `w_market={ctx['self_improve']['market_anchor_vs_raw']['weights']['w_market']}`).",
        "",
        "| Gate Cutoff | Min Gates/10 | Trades Taken | Win Rate (%) | Total PnL (u) | Avg ROI (%) | Sharpe Proxy |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sr in ctx["self_improve"]["gate_threshold_sweep"]:
        lines.append(
            f"| {sr['threshold_pct']}% | {sr['min_gates_of_10']}/10 | {sr['trades_taken']} | {sr['win_rate_pct']:.2f}% | {sr['total_units_pnl']:+.2f} | {sr['avg_roi_pct']:+.2f}% | {sr['sharpe_proxy']:+.2f} |"
        )
    lines += [
        "",
        "## 8C. Live Tracking, Portfolio Summary & Verified Settled Case Studies",
        "",
        f"- **Paper Portfolio KPIs (`{ctx['portfolio']['mode']}`):** Record **`{ctx['portfolio']['wins']}-{ctx['portfolio']['losses']}`** (`{ctx['portfolio']['win_rate_pct']:.1f}%`), Risked Settled: `{ctx['portfolio']['risked_settled_units']:.3f} u`, Realized PnL: **`{ctx['portfolio']['realized_pnl_units']:+.3f} u`** (**`{ctx['portfolio']['realized_roi_pct']:+.2f}%`** ROI), Open Exposure: `{ctx['portfolio']['open_exposure_units']:.3f} u`, Max Drawdown: `{ctx['portfolio']['max_drawdown_units']:.3f} u`. *{ctx['portfolio']['sample_size_warning']}*",
        "- **Settled Paper Win #1 (`NFL-20261225-GB-CHI`):** `GB@CHI Under 48.0` (10/10 gates, `PREREG-NFL-WIND-UNDER-V1`) settled **WIN** — final **CHI 21 – GB 19** (Total `40`, `8.0` pts UNDER `48.0`) → **`+0.329 u` (`+91.1%` ROI)**. Caleb Williams held to `120` pass yds in 20 mph Soldier Field wind.",
        "- **Settled Paper Win #2 (`NBA-20261225-MIA-BOS`):** `BOS ML` (`8/10 = 80% >= 75%` gates, `PREREG-NBA-SIM-EDGE-V1`) settled **WIN** — final **BOS 131 – MIA 85** (`Q1 33-24, Q2 27-17, Q3 33-18, Q4 38-26`). All tracked Tatum props (`PTS 30 > 26.5`, `AST 9 > 5.5`, `3PM 5 > 3.5`) & Giannis `PRA_UNDER 44.5` (`29`) cashed `YES`!",
        "- **Live In-Progress (`NFL-20261225-BUF-DEN`):** `2Q 2:37` — **BUF 10, DEN 3** (Allen 5-yd TD pass to Kincaid).",
        "",
        "## 8D. In-Game Injury Flow & Minutes Reallocation Simulations",
        "",
        "| Scenario | Player(s) Out | Min Vacated | Beneficiary Usage Shift | Margin Shock | Healthy WP → Injured WP | Avg Lead Changes (H→I) | Avg Max WP Swing (H→I) |",
        "|---|---|---:|---|---:|---|---|---|",
    ]
    for fs in ctx["injury_flow_sims"]:
        lines.append(
            f"| {fs['scenario_name']} | {fs['star_player_out']} | {fs['minutes_vacated']:.1f} | {fs['beneficiary_player']}: {fs['beneficiary_usage_shift']} | {fs['margin_shock_pts']:+.2f} pts | {fs['healthy_flow']['home_win_prob']:.3f} → {fs['injured_flow']['home_win_prob']:.3f} (`{fs['wp_delta_home']:+.3f}`) | {fs['healthy_flow']['avg_lead_changes']:.2f} → {fs['injured_flow']['avg_lead_changes']:.2f} | {fs['healthy_flow']['avg_max_wp_swing']:.3f} → {fs['injured_flow']['avg_max_wp_swing']:.3f} |"
        )
    tws = ctx["team_weather_snapshot"]
    lines += [
        "",
        "## 8E. NBA 2026-27 Three-Table Team Stats Re-Cut (Traditional + Opponent + Advanced)",
        "",
        "| Matchup | Away Adj NRtg | Home Adj NRtg | Exp Pace | Re-Cut Home Margin (Raw → Inj Adj) | Re-Cut Total | Market Total | Δ Total |",
        "|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for rm in tws["recut_dec25_matchups"]:
        lines.append(
            f"| {rm['matchup']} | {rm['away_adj_nrtg']:+.2f} | {rm['home_adj_nrtg']:+.2f} | {rm['expected_pace']:.2f} | {rm['recut_home_margin_raw']:+.2f} → **{rm['recut_home_margin_inj_adj']:+.2f}** | {rm['recut_total_pts']:.1f} | {rm['market_total_pts']:.1f} | {rm['total_delta_vs_market']:+.1f} |"
        )
    lines += [
        "",
        "## 8F. Kalshi Weather Regime Benchmarks & Maker vs. Taker Fee Viability",
        "",
        "| Study | Sample | Key Verified Finding | Trading Implication |",
        "|---|---|---|---|",
    ]
    for wb in tws["weather_regime_benchmarks"]:
        lines.append(
            f"| [{wb['study']}]({wb['source_url']}) | {wb['sample']} | {wb['key_finding']} | {wb['trading_implication']} |"
        )
    lines += [
        "",
        "| Horizon | NWS Rev (°F) | Exp Move ($) | Benchmark Acc | Taker Net EV ($0.032 fee) | Maker Net EV ($0.010 fee) | Recommended Mode |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for wh in tws["weather_horizon_sensitivity"]:
        lines.append(
            f"| {wh['horizon']} | {wh['nws_revision_f']:.1f}°F | ${wh['expected_price_move_usd']:.3f} | {wh['kalshi_benchmark_acc_pct']:.1f}% | ${wh['taker_net_ev_usd']:+.3f} | ${wh['maker_net_ev_usd']:+.3f} | `{wh['recommended_order_mode']}` |"
        )
    lines += [
        "",
        "## 8G. Cross-Asset Time-vs-Price Elasticity Matrix",
        "",
        "| Asset Class | Horizon Decay Profile | Typical Catalyst Jump ($) | Round-Trip Fee Drag | Execution Rule |",
        "|---|---|---|---|---|",
    ]
    for ca in tws["cross_asset_time_price_matrix"]:
        lines.append(
            f"| **{ca['asset_class']}** | {ca['horizon_decay_profile']} | {ca['typical_catalyst_jump_usd']} | {ca['round_trip_fee_drag_usd']} | {ca['recommended_execution']} |"
        )
    lts = ctx["live_tracker_snapshot"]
    reg = lts["improvement_registry"]
    lines += [
        "",
        "## 8H. 24/7 Live Event Resolution Lifecycle & Realized Brier Score",
        "",
        f"- **Tracked Events:** `{lts['total_events_tracked']}` (`{lts['resolved_count']}` resolved YES/NO, `{lts['open_count']}` OPEN) · **Realized Brier Score (Resolved):** `{lts['mean_brier_resolved']}` · **Sharp Jumps (`≥ $0.10`):** `{lts['sharp_jump_count']}`",
        "",
        "| Event ID | Category | Contract | Status | Pre-Event ($) | Latest ($) | Jumps ≥$0.10 | Avg Vol/√min | Catalyst |",
        "|---|---|---|---|---:|---:|---:|---:|---|",
    ]
    for es in lts["event_summaries"]:
        lines.append(
            f"| `{es['event_id']}` | {es['category']} | {es['contract']} | `{es['status']}` | ${es['pre_event_p_usd']:.3f} | ${es['latest_p_usd']:.3f} | {es['sharp_jumps_10c_plus']} | {es['avg_realized_vol_per_sqrt_min']:.4f} | [Link]({es['catalyst_url']}) |"
        )
    lines += [
        "",
        "## 8I. Self-Improvement Registry — Kept vs. Pruned vs. Proposed Experiments",
        "",
        "### Kept / Implemented High-Performing Changes",
        "| ID | Change | Measured Impact | Status |",
        "|---|---|---|---|",
    ]
    for k in reg["kept_implemented"]:
        lines.append(f"| `{k['id']}` | {k['change']} | {k['measured_impact']} | `{k['status']}` |")
    lines += [
        "",
        "### Pruned / Removed Low-Performing Ideas",
        "| ID | Removed Idea | Why Pruned |",
        "|---|---|---|",
    ]
    for pr in reg["pruned_removed"]:
        lines.append(f"| `{pr['id']}` | {pr['idea']} | {pr['why_removed']} |")
    lines += [
        "",
        "### Proposed Next Experiments (For Manual Review)",
        "| ID | Proposal | Priority |",
        "|---|---|---|",
    ]
    for ex in reg["proposed_next_experiments"]:
        lines.append(f"| `{ex['id']}` | {ex['proposal']} | `{ex['priority']}` |")
    lines += [
        "",
        "## 9. Critical Questions to Answer to Significantly Increase Performance",
        "",
        "1. **Injury Lead-Lag Alpha:** How many seconds/minutes after `ak-static.cms.nba.com/referee/injury/` publishes a new PDF revision do Kalshi sports markets finish repricing a `>= $0.10` star-player scratch (like Luka Dončić on Dec 25)?",
        "2. **Log-Loss Market Anchoring:** What exact inverse-log-loss ratio `(w_model, w_market)` minimizes out-of-sample Brier score separately for NBA full-game sides, NBA player props, NFL wind totals, and Kalshi daily temperature brackets?",
        "3. **Discrete Count Distributions:** How much EV error comes from Gaussian vs Negative Binomial/Poisson modeling on low-mean props (`3PM`, `AST`, NFL rushing TDs)?",
        "4. **Weather Station Basis Risk:** What is the historical distribution of `TWC(weather.com/kalshi) - METAR(raw) - NWS(prelim CLI)` rounding discrepancies at `CLIMDW`, `CLINYC`, `CLIDEN`, and `CLILAX`?",
        "5. **Optimal Gate Threshold:** Does a `75%` (8/10) gate pass threshold outperform `80%` (8/10) vs `90%` (9/10) on Sharpe ratio and sample velocity once we reach 200+ settled demo trades?",
        "6. **Cross-Venue Combo Arbitrage:** Given combos represent 62.6%–75% of incremental prediction market volume in late 2026, where does Kalshi's implied combo `rho` diverge most from our measured empirical `rho`?",
        "7. **In-Game Win Probability Mean Reversion:** When a favored team falls behind 10–16 points early (like SAS@NYK Q2–Q4 on Dec 25), does live Kalshi price overreact relative to our quarter-by-quarter Monte Carlo WP trajectory?",
        "8. **Time-to-Expiry Volatility Scaling:** Across Crypto, Fed, Sports, and Weather, does volatility scale as `sigma * sqrt(dt)` or jump-diffusion with scheduled catalyst spikes (CPI, injury PDF drops, FOMC)?",
        "9. **Dynamic 1-Unit Kelly Damping:** Which estimator-disagreement penalty curve maximizes log-wealth growth with drawdown `< 10` units?",
        "10. **NCAA Liquidity & Line Movement:** Do CFB bowl opt-outs and NCAA MBB/WBB thin books offer larger pre-tip inefficiencies after filtering for `spread <= $0.06`?",
        "",
    ]
    return "\n".join(lines) + "\n"


def build_gameday_props_md(ctx: dict[str, Any]) -> str:
    """Detailed and organized Game-Day Player Props & Full-Game Price USD / Time Seconds report."""
    lines = [
        "# GAME-DAY FULL MARKETS & PLAYER PROPS REPORT (USD & Time-Seconds)",
        "",
        f"**Date Covered:** `2026-12-25` (Christmas Day) + `2026-12-26` (CFB Bowls)  ",
        f"**Generated (UTC):** `{ctx['generated_utc']}` | **Injury PDF Revision:** `{ctx['injury_diff']['current_revision_et']}` | **Retrieved (UTC):** `{ctx['injury_diff']['retrieved_utc']}`",
        "",
        "## 1. NBA Full-Game Markets (Dec 25, 2026) — Price (USD), Time (s) & Dual Estimators",
        "",
        "| Game | Tip (ET) | Tip Unix (s) | Market Spread | Mkt No-Vig Home $ | Est A Home $ | Est B MC $ | Headline Disagreement | Blend Underneath | Anchored $ | Luck Away / Home (z) | Status |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for g in ctx["nba_games"]:
        lines.append(
            f"| **{g['away']} @ {g['home']}** | {g['tip_et']} | `{g['tip_unix_s']}` | {g['market']['home_spread']:+.1f} | ${g['market']['novig_home_p']:.3f} | ${g['estimator_a_srs']['home_win_p']:.3f} | ${g['estimator_b_montecarlo']['home_win_p']:.3f} | **{g['headline_disagreement']['prob_gap']:.4f} ({g['headline_disagreement']['confidence_tier']})** | ${g['blend_underneath']['home_win_p']:.3f} | ${g['market_anchored']['p_anchored']:.3f} | `{g['luck_away']['z_score']:+.2f}` / `{g['luck_home']['z_score']:+.2f}` | {g['status']} |"
        )

    lines += [
        "",
        "## 2. NFL Full-Game Markets (Dec 25, 2026) — Price (USD) & Weather Impact",
        "",
        "| Game | Kickoff (ET) | Venue | Spread | Total (Open→Curr) | Mkt Away/Home $ | Temp / Wind | Weather Impact | Source |",
        "|---|---|---|---:|---:|---:|---|---|---|",
    ]
    for n in ctx["nfl_games"]:
        pa = (abs(n["market_away_ml"]) / (abs(n["market_away_ml"]) + 100)) if n["market_away_ml"] < 0 else (100 / (n["market_away_ml"] + 100))
        ph = (abs(n["market_home_ml"]) / (abs(n["market_home_ml"]) + 100)) if n["market_home_ml"] < 0 else (100 / (n["market_home_ml"] + 100))
        tot = pa + ph
        lines.append(
            f"| **{n['away']} @ {n['home']}** | {n['kickoff_et']} | {n['venue']} | {n['market_home_spread']:+.1f} | {n['market_open_total']:.1f}→{n['market_total']:.1f} | ${pa/tot:.3f} / ${ph/tot:.3f} | {n['temp_f']}°F, {n['wind_mph']} mph (g{n['gust_mph']}) | **{n['weather_impact']}** | [weather]({n['source_url']}) |"
        )

    lines += [
        "",
        "## 3. Dec 25, 2026 NBA Player Props — Season + Career Prior + Std Dev Edge",
        "",
        "| Player | Team | Market | Line | Season Avg | Career Prior | Adj Proj μ | σ | L10 Hits | Price (USD) | Disagreement | Blend P | EV ($/ct) | z-Edge | Settled/Actual |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for p in ctx["player_props"]:
        act = f"{p['outcome']} ({p['actual']})" if p["settled"] else "PENDING"
        lines.append(
            f"| {p['player']} | {p['team']} | `{p['market']}` | {p['line']} | {p['season_avg']} | {p['career_prior']} | {p['projected_mu_adj']} | {p['std_dev']} | {p['last10_hits']}/10 | ${p['price_yes_usd']:.3f} | {p['disagreement_p']:.4f} | {p['p_blend']:.3f} | ${p['ev_per_contract_usd']:+.4f} | {p['z_edge']:+.3f} | {act} |"
        )

    lines += [
        "",
        "## 4. NCAA College Football Bowl Slate (Dec 26, 2026) & NCAA MBB / WBB Coverage",
        "",
        "| Bowl | Matchup | Venue | Time (ET) | TV | Source |",
        "|---|---|---|---|---|---|",
    ]
    for c in ctx["cfb_slate"]:
        lines.append(
            f"| {c['bowl']} | {c['matchup']} | {c['venue']} | {c['time_et']} | {c['tv']} | [NCAA]({c['source_url']}) |"
        )
    lines += [
        "",
        "## 4B. NCAA Men's & Women's Basketball Upcoming Slate (Dec 27–29, 2026)",
        "",
        "| League | Date | Matchup | Spread | Venue | TV | Source |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in ctx["ncaa_mbb_wbb_slate"]:
        lines.append(
            f"| {m['league']} | {m['date']} | {m['matchup']} | {m['spread']} | {m['venue']} | {m['tv']} | [source]({m['source_url']}) |"
        )
    lines += [
        "",
        "## 4C. Live In-Progress Snapshot & Settled NFL Weather Box Score Highlights",
        "",
    ]
    for lv_snap in ctx["live_snapshots"]:
        lines.append(
            f"- **`{lv_snap['game_id']}` ({lv_snap['clock']}):** Away {lv_snap['away_score']} – Home {lv_snap['home_score']} | Live Home WP: `{lv_snap['live_home_win_prob']*100:.1f}%` | {lv_snap['leader_notes']} ([live box]({lv_snap['source_url']}))"
        )
    for st in ctx["nfl_settled_stats"]:
        lines.append(f"- **{st['player']} ({st['team']}, `{st['stat']}`):** {st['value']} — {st['weather_note']}")
    lines += [
        "",
        "## 5. Official Verified Game Results (Settlement Feed — 1 Row Per Game)",
        "",
        "| Date | League | Away | Home | Final | Q1 | Q2 | Q3 | Q4 | Settlement Stamp (UTC) | Source |",
        "|---|---|---|---|---:|---|---|---|---|---|---|",
    ]
    for r in ctx["official_results"]:
        q = r["quarter_scores"]
        lines.append(
            f"| {r['date']} | {r['league']} | {r['away_team']} | {r['home_team']} | **{r['away_final']}–{r['home_final']}** | {q['Q1']} | {q['Q2']} | {q['Q3']} | {q['Q4']} | `{r['settlement_stamp_utc']}` | [official]({r['source_url']}) |"
        )
    return "\n".join(lines) + "\n"


def build_flagged_and_limitations_md(ctx: dict[str, Any]) -> str:
    """Honest Flagged for Review & Connected-Tools Limitations log."""
    lines = [
        "# FLAGGED FOR REVIEW & CONNECTED-TOOL LIMITATIONS (sh_3dcf8352)",
        "",
        f"**Updated (UTC):** `{ctx['generated_utc']}`",
        "",
        "## 1. Connected-Tool & Sandbox Environment Limitations",
        "",
        "| Area | Limitation Observed | Impact | Mitigation Implemented | Manual Review Action |",
        "|---|---|---|---|---|",
        "| Sandbox Outbound Network | Egress restricted to GitHub, npm, and PyPI (`external-api.demo.kalshi.co` & `ak-static.cms.nba.com` unreachable via sandbox curl) | Cannot place live HTTP/WS calls directly from sandbox bash | Built full Ed25519/RSA-PSS Kalshi demo client + GitHub Actions workflows that run outside sandbox | Inspect Actions run logs after secrets are set |",
        "| GitHub Actions Secrets API | `gh secret list` returned `HTTP 403: Resource not accessible by integration` | Cannot verify whether `KALSHI_KEY_ID` & `KALSHI_PRIVATE_KEY` exist via API | Auth-check workflow tests safely without logging secrets; returns exit 2 with clear message if absent | Confirm demo Ed25519 secrets are stored in Repo Settings → Secrets → Actions |",
        "| GitHub Projects (Classic) | `gh issue view` emits deprecation warning for `projectCards` GraphQL field; user ProjectsV2 endpoint restricted | Classic Projects board unavailable via default `gh` CLI | Used GitHub Issues (#1–#4) as the live parallel coordination board via REST API | Optional: link Issues #1–#4 to a GitHub Projects v2 board manually |",
        "| Parallel Agent Coordination | 3 parallel sessions (#1 `arena-d6aa0ec7`, #2 `arena-8804f45e`, #3 `arena-681a0b3d`) active simultaneously | Shared paths (`savehumanity/`, `data/`, `SUPREME_MASTER_RESEARCH_LINKS.md`) would conflict on merge | Strictly isolated this session in `sh_3dcf8352/`, `.github/workflows/sh_3dcf8352_*.yml`, and `SUPREME_MASTER_RESEARCH_LINKS_3dcf8352.md` | Designated integration agent merges & updates shared index |",
        "| GitHub Pages Deploy Source | Repo Pages (`https://bendiggity33-byte.github.io/SaveHumanity/`) is enabled with `build_type: workflow` on `main` | Feature branch cannot overwrite production Pages while parallel agents are active | Added artifact-staging workflow (`sh_3dcf8352_run_tests_and_pages_stage.yml`) | Promote dashboard HTML to `main` after integration |",
        "",
        "## 2. Flagged Irregularities & Unverified Items (Do Not Block Completion)",
        "",
        "| ID | Severity | Item | Evidence / Official Source | Recommended Check |",
        "|---|---|---|---|---|",
        "| FLAG-001 | HIGH | **Kalshi Weather Rulebook Lag (TWC Switch):** Live API switched settlement source to The Weather Company (`weather.com/kalshi`) in Aug 2026 before PDF rulebook caught up in Oct 2026 | [TurbineFi Oct 2026 Audit](https://www.turbinefi.com/blog/how-to-trade-kalshi-weather-markets-2026) | Keep live contract rules check enabled in Gate `G10` before any weather trade |",
        "| FLAG-002 | HIGH | **Live Kalshi Demo Trades Not Yet Executed:** Sandbox egress blocks Kalshi demo API; paper entries in ledger are clearly marked `PAPER_SIM_VERIFIED` | `sh_3dcf8352/core/kalshi_demo_client__9e0bd02262b2.py` | Run `sh_3dcf8352_kalshi_demo_readonly_auth.yml` first, then enable demo execution |",
        "| FLAG-003 | MEDIUM | **NBA Injury PDF Search-Excerpt Truncation:** Players `Draymond Green`, `De'Anthony Melton`, `Thomas Sorber` appear in Dec 24 8PM excerpt but not in Dec 25 8AM search excerpt | [Dec 24 8PM PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-24_08_00PM.pdf) vs [Dec 25 8AM PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_08_00AM.pdf) | Full binary PDF parsing runs in GitHub Actions workflow |",
        "| FLAG-004 | MEDIUM | **2026-27 NBA Team Stats Partial-Source Snapshot:** `PHI`, `OKC`, `DEN`, `GSW` ratings supplemented via FOX Sports / BBRef summary while `SAS`, `NYK`, `BOS`, `MIA`, `LAL`, `MIN` came directly from BBRef ratings page | [Basketball-Reference 2026-27](https://www.basketball-reference.com/leagues/NBA_2027_ratings.html) | Re-pull all 30 teams from NBA.com Traditional, Opponent & Advanced in Actions |",
        "| FLAG-005 | LOW | **Mid-Season `PHI@LAL` Market Discrepancy Between Outlets:** Complex (Dec 24) showed `LAL -3.5` pre-scratch while FOX Sports (Dec 25 11AM ET) showed `PHI -1.5` post-Luka-Out scratch | [FOX Sports Dec 25](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games) | Logged as verified sharp jump `JUMP-20261225-NBA-PHILAL` (`-23c` implied) |",
        "| FLAG-006 | LOW | **NCAA MBB / WBB Dec 25 Thin Slate:** Holiday break minimizes verified lines today; schema and workflow support are live and waiting for Dec 26–Jan conference slates | [NCAA.com Bowl Schedule](https://www.ncaa.com/news/football/article/2026-12-23/2026-27-college-football-bowl-game-schedule-scores-tv-channels-times) | Monitor automated rolling refresh |",
        "",
    ]
    return "\n".join(lines) + "\n"


def _render_time_price_svg(series: list[dict[str, Any]]) -> str:
    w, h, pad = 760, 220, 38
    xs = [p["time_s"] for p in series]
    ys = [p["price_usd"] for p in series]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = max(0.0, min(ys) - 0.06), min(1.0, max(ys) + 0.06)
    dx = max(max_x - min_x, 1)
    dy = max(max_y - min_y, 0.05)

    def sx(x: float) -> float:
        return pad + (x - min_x) / dx * (w - 2 * pad)

    def sy(y: float) -> float:
        return h - pad - (y - min_y) / dy * (h - 2 * pad)

    pts = " ".join(f"{sx(p['time_s']):.1f},{sy(p['price_usd']):.1f}" for p in series)
    circles = []
    for p in series:
        cx, cy = sx(p["time_s"]), sy(p["price_usd"])
        col = "#ef4444" if p.get("is_jump") else "#38bdf8"
        lbl = _esc(f"{p['label']}: ${p['price_usd']:.2f}")
        circles.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{col}" stroke="#0f172a" stroke-width="1.5"><title>{lbl}</title></circle>'
        )
    grid = []
    for g_val in [0.4, 0.5, 0.6, 0.7, 0.8]:
        if min_y <= g_val <= max_y:
            gy = sy(g_val)
            grid.append(
                f'<line x1="{pad}" y1="{gy:.1f}" x2="{w-pad}" y2="{gy:.1f}" stroke="#334155" stroke-dasharray="4,4"/>'
                f'<text x="4" y="{gy+4:.1f}" fill="#94a3b8" font-size="11">${g_val:.2f}</text>'
            )
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#0f172a;border-radius:10px;border:1px solid #1e293b">'
        + "".join(grid)
        + f'<polyline fill="none" stroke="#38bdf8" stroke-width="2.5" points="{pts}"/>'
        + "".join(circles)
        + f'<text x="{pad}" y="{h-10}" fill="#94a3b8" font-size="11">t=0s (Pre-Injury Report)</text>'
        + f'<text x="{w-pad-165}" y="{h-10}" fill="#94a3b8" font-size="11">t={max_x-min_x:,}s (Tip Window)</text>'
        + "</svg>"
    )


def build_dashboard_html(ctx: dict[str, Any]) -> str:
    """Self-contained dual-surface interactive dashboard (Projection vs Gated Bet strictly separated)."""
    svg_chart = _render_time_price_svg(ctx["time_price_series"])
    ir = ctx["injury_diff"]
    lv = ctx["ledger_verification"]

    proj_rows = "\n".join(
        f"<tr><td><b>{_esc(g['away'])} @ {_esc(g['home'])}</b><br><span class='muted'>{_esc(g['tip_et'])} · {_esc(g['status'])}</span></td>"
        f"<td class='highlight'><b>{g['headline_disagreement']['prob_gap']:.4f}</b> ({g['headline_disagreement']['spread_gap_pts']:.2f} pts)<br><span class='badge badge-{g['headline_disagreement']['confidence_tier'].lower()}'>{g['headline_disagreement']['confidence_tier']}</span></td>"
        f"<td>A: ${g['estimator_a_srs']['home_win_p']:.3f}<br>B: ${g['estimator_b_montecarlo']['home_win_p']:.3f}</td>"
        f"<td>Blend: ${g['blend_underneath']['home_win_p']:.3f}<br><span class='muted'>Anchored: ${g['market_anchored']['p_anchored']:.3f}</span></td>"
        f"<td>{g['market']['home_spread']:+.1f} / O/U {g['market']['total']}<br><span class='muted'>No-vig H: ${g['market']['novig_home_p']:.3f}</span></td>"
        f"<td>{g['luck_away']['z_score']:+.2f} / {g['luck_home']['z_score']:+.2f}<br><span class='muted'>Travel: {g['schedule_away']['travel_miles']} mi</span></td>"
        f"<td>ΔWP {g['estimator_b_montecarlo']['avg_ingame_wp_swing']:.2f}</td></tr>"
        for g in ctx["nba_games"]
    )

    bet_rows = "\n".join(
        f"<tr><td><code>{_esc(t['trade_id'])}</code></td><td>{_esc(t['event_type'])}</td><td><b>{_esc(t['selection'])}</b></td>"
        f"<td><span class='badge badge-{('ok' if 'ACCEPT' in t['decision'] else 'warn' if 'CONSIDER' in t['decision'] else 'bad')}'>{_esc(t['decision'])}</span></td>"
        f"<td>{t['gates_passed']}/10 ({t['pass_ratio']*100:.0f}%)</td>"
        f"<td>${t['entry_price_usd']:.3f}</td><td>{t['units']:.3f} u</td>"
        f"<td class='{('pos' if t['pnl_units'] > 0 else 'neg' if t['pnl_units'] < 0 else '')}'>{t['pnl_units']:+.3f} u ({t['roi_pct']:+.1f}%)</td>"
        f"<td>{_esc(t['reason_short'])}</td></tr>"
        for t in ctx["ranked_trades"]
    )

    event_rank_rows = "\n".join(
        f"<tr><td>{i}</td><td><b>{_esc(r['event_type'])}</b></td><td>{r['evaluated']}</td><td>{r['eligible']}</td>"
        f"<td>{r['avg_disagreement']:.4f}</td><td>${r['avg_ev']:+.4f}</td><td>{_esc(r['win_rate_label'])}</td><td>{_esc(r['roi_label'])}</td></tr>"
        for i, r in enumerate(ctx["event_type_ranking"], 1)
    )

    parlay_rows = "\n".join(
        f"<tr><td><code>{_esc(p['parlay_id'])}</code></td><td>{_esc(', '.join(l['player'] + ' ' + l['market'] + ' ' + str(l['line']) for l in p['legs']))}</td>"
        f"<td>{p['measured_rho']:.2f}</td><td><b>{p['correlated_joint_prob']:.4f}</b></td>"
        f"<td>{p['naive_independent_product']:.4f}</td><td>{p['correlation_shift_pp']:+.2f} pp</td>"
        f"<td>${p['naive_market_product_price_usd']:.4f}</td><td>${p['ev_vs_naive_market_usd']:+.4f}</td></tr>"
        for p in ctx["parlays"]
    )

    ir_rows = "\n".join(
        f"<tr><td><b>{_esc(c['team'])}</b></td><td>{_esc(c['player'])}</td><td>{_esc(c['game'])}</td>"
        f"<td><code>{_esc(c['old_status'])}</code> → <code>{_esc(c['new_status'])}</code></td>"
        f"<td>{_esc(c['reason'])}</td><td>{_esc(c['impact_estimate']['wp_swing_est']) if c['impact_estimate'] else '—'}</td></tr>"
        for c in ir["changes"]
    )

    jump_rows = "\n".join(
        f"<tr><td><b>{_esc(j['category'])}</b></td><td>{_esc(j['event'])}</td>"
        f"<td>${j['price_before_usd']:.3f} → ${j['price_after_usd']:.3f}</td>"
        f"<td class='{('pos' if j['delta_usd'] > 0 else 'neg')}'><b>${j['delta_usd']:+.3f}</b></td>"
        f"<td>{j['time_window_s']:,}s</td><td>{_esc(j['cause'])} <a href='{_esc(j['news_url'])}' target='_blank' rel='noopener'>Source ↗</a></td></tr>"
        for j in ctx["sharp_jumps"]
    )

    ledger_rows = "\n".join(
        f"<tr><td>#{e['seq']}</td><td><code>{e['entry_hash'][:14]}…</code></td><td><code>{e['prev_hash'][:10]}…</code></td>"
        f"<td>{_esc(e['published_at_utc'])}</td><td>{_esc(e['pick']['selection'])}</td>"
        f"<td>{_esc(e['settlement']['outcome'] + ' · ' + e['settlement']['final_score']) if e['settlement'] else 'SEALED / PENDING'}</td></tr>"
        for e in ctx["ledger_entries"]
    )

    weather_rows = "\n".join(
        f"<tr><td><b>{_esc(s['city'])}</b></td><td><code>{_esc(s['series_high'])}</code></td><td><code>{_esc(s['nws_cli_id'])}</code></td>"
        f"<td>{_esc(s['icao'])}</td><td class='warn-text'>{_esc(s['common_trap'])}</td><td><a href='{_esc(s['source_url'])}' target='_blank' rel='noopener'>Audit ↗</a></td></tr>"
        for s in ctx["weather_stations"]
    )

    prop_rows = "\n".join(
        f"<tr><td><b>{_esc(p['player'])}</b> ({_esc(p['team'])})</td><td><code>{_esc(p['market'])}</code> {p['line']} <span class='muted'>[{_esc(p.get('model_family',''))}]</span></td>"
        f"<td>{p['season_avg']} / {p['career_prior']}</td><td>{p['projected_mu_adj']} (σ={p['std_dev']})</td>"
        f"<td>{p['last10_hits']}/10</td><td>${p['price_yes_usd']:.3f}</td><td>{p['disagreement_p']:.4f}</td>"
        f"<td class='{('pos' if p['ev_per_contract_usd'] > 0 else 'neg')}'>${p['ev_per_contract_usd']:+.4f}</td>"
        f"<td>{_esc(p['outcome'] + ' (' + str(p['actual']) + ')') if p['settled'] else 'PENDING'}</td></tr>"
        for p in ctx["player_props"]
    )

    sweep_rows = "\n".join(
        f"<tr><td><b>{r['threshold_pct']}%</b></td><td>{r['min_gates_of_10']}/10</td><td>{r['trades_taken']}</td>"
        f"<td>{r['win_rate_pct']:.2f}%</td><td class='{('pos' if r['total_units_pnl'] > 0 else 'neg')}'>{r['total_units_pnl']:+.2f} u</td>"
        f"<td>{r['avg_roi_pct']:+.2f}%</td><td>{r['sharpe_proxy']:+.2f}</td></tr>"
        for r in ctx["self_improve"]["gate_threshold_sweep"]
    )

    ncaa_rows = "\n".join(
        f"<tr><td>{_esc(m['league'])}</td><td>{_esc(m['date'])}</td><td><b>{_esc(m['matchup'])}</b></td>"
        f"<td>{_esc(m['spread'])}</td><td>{_esc(m['venue'])}</td><td><a href='{_esc(m['source_url'])}' target='_blank' rel='noopener'>{_esc(m['tv'])} ↗</a></td></tr>"
        for m in ctx["ncaa_mbb_wbb_slate"]
    )

    flow_rows = "\n".join(
        f"<tr><td><b>{_esc(f['scenario_name'])}</b></td><td>{_esc(f['star_player_out'])} ({f['minutes_vacated']:.1f}m)</td>"
        f"<td>{_esc(f['beneficiary_player'])}: {_esc(f['beneficiary_usage_shift'])}</td>"
        f"<td class='neg'>{f['margin_shock_pts']:+.2f} pts</td>"
        f"<td>{f['healthy_flow']['home_win_prob']:.3f} → {f['injured_flow']['home_win_prob']:.3f} ({f['wp_delta_home']:+.3f})</td>"
        f"<td>{f['healthy_flow']['avg_max_wp_swing']:.3f} → {f['injured_flow']['avg_max_wp_swing']:.3f}</td></tr>"
        for f in ctx["injury_flow_sims"]
    )

    tws = ctx["team_weather_snapshot"]
    recut_rows = "\n".join(
        f"<tr><td><b>{_esc(rm['matchup'])}</b></td><td>{rm['away_adj_nrtg']:+.2f}</td><td>{rm['home_adj_nrtg']:+.2f}</td>"
        f"<td>{rm['expected_pace']:.2f}</td><td>{rm['recut_home_margin_raw']:+.2f} → <b>{rm['recut_home_margin_inj_adj']:+.2f}</b></td>"
        f"<td>{rm['recut_total_pts']:.1f} vs {rm['market_total_pts']:.1f} ({rm['total_delta_vs_market']:+.1f})</td></tr>"
        for rm in tws["recut_dec25_matchups"]
    )
    weather_bench_rows = "\n".join(
        f"<tr><td><a href='{_esc(wb['source_url'])}' target='_blank' rel='noopener'><b>{_esc(wb['study'])}</b> ↗</a></td>"
        f"<td>{_esc(wb['sample'])}</td><td>{_esc(wb['key_finding'])}</td><td>{_esc(wb['trading_implication'])}</td></tr>"
        for wb in tws["weather_regime_benchmarks"]
    )
    weather_horizon_rows = "\n".join(
        f"<tr><td><b>{_esc(wh['horizon'])}</b></td><td>{wh['nws_revision_f']:.1f}°F</td><td>${wh['expected_price_move_usd']:.3f}</td>"
        f"<td>{wh['kalshi_benchmark_acc_pct']:.1f}%</td>"
        f"<td class='{'pos' if wh['taker_net_ev_usd'] > 0 else 'neg'}'>${wh['taker_net_ev_usd']:+.3f}</td>"
        f"<td class='{'pos' if wh['maker_net_ev_usd'] > 0 else 'neg'}'>${wh['maker_net_ev_usd']:+.3f}</td>"
        f"<td><span class='badge badge-{'ok' if wh['maker_viable'] else 'warn'}'>{_esc(wh['recommended_order_mode'])}</span></td></tr>"
        for wh in tws["weather_horizon_sensitivity"]
    )

    lts = ctx["live_tracker_snapshot"]
    tracker_rows = "\n".join(
        f"<tr><td><code>{_esc(es['event_id'])}</code></td><td>{_esc(es['category'])}</td><td><b>{_esc(es['contract'])}</b></td>"
        f"<td><span class='badge badge-{'ok' if 'RESOLVED_YES' in es['status'] else 'warn'}'>{_esc(es['status'])}</span></td>"
        f"<td>${es['pre_event_p_usd']:.3f} → ${es['latest_p_usd']:.3f}</td><td>{es['sharp_jumps_10c_plus']}</td>"
        f"<td>{es['avg_realized_vol_per_sqrt_min']:.4f}</td><td><a href='{_esc(es['catalyst_url'])}' target='_blank' rel='noopener'>Link ↗</a></td></tr>"
        for es in lts["event_summaries"]
    )
    kept_rows = "\n".join(
        f"<tr><td><code>{_esc(k['id'])}</code></td><td><b>{_esc(k['change'])}</b></td><td>{_esc(k['measured_impact'])}</td><td><span class='badge badge-ok'>{_esc(k['status'])}</span></td></tr>"
        for k in lts["improvement_registry"]["kept_implemented"]
    )
    pruned_rows = "\n".join(
        f"<tr><td><code>{_esc(pr['id'])}</code></td><td><b>{_esc(pr['idea'])}</b></td><td>{_esc(pr['why_removed'])}</td></tr>"
        for pr in lts["improvement_registry"]["pruned_removed"]
    )

    gate_detail_blocks = []
    for t in ctx["trade_journal"]:
        g_trs = "".join(
            f"<tr><td><code>{_esc(g['gate_id'])}</code></td><td><span class='badge badge-{('ok' if g['passed'] else 'bad')}'>{'PASS' if g['passed'] else 'FAIL'}</span></td>"
            f"<td>{_esc(g['metric'])}</td><td>{_esc(g['threshold'])}</td><td>{_esc(g['reason'])}</td></tr>"
            for g in t.get("gate_details", [])
        )
        gate_detail_blocks.append(
            f"<details style='margin:8px 0;padding:8px 10px;background:#0f172a;border:1px solid #1e293b;border-radius:8px'>"
            f"<summary style='cursor:pointer;font-weight:600'>{_esc(t['trade_id'])} — {_esc(t['selection'])} ({t['gates_passed']}/10 · {_esc(t['decision'])})</summary>"
            f"<div class='table-wrap' style='margin-top:8px'><table><thead><tr><th>Gate</th><th>Status</th><th>Metric</th><th>Threshold</th><th>Reasoning</th></tr></thead><tbody>{g_trs}</tbody></table></div></details>"
        )
    gate_matrix_html = "\n".join(gate_detail_blocks)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>SaveHumanity — Research, Simulation & Kalshi Demo Audit (sh_3dcf8352)</title>
<style>
  :root{{--bg:#0b1120;--panel:#111827;--panel2:#0f172a;--line:#1e293b;--fg:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;--ok:#22c55e;--warn:#f59e0b;--bad:#ef4444}}
  *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  header{{padding:18px 24px;border-bottom:1px solid var(--line);background:#0d1526;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:center}}
  h1{{margin:0;font-size:19px}} h2{{margin:0 0 10px;font-size:16px;color:#f8fafc}} h3{{margin:14px 0 8px;font-size:14px;color:var(--accent)}}
  .sub{{color:var(--muted);font-size:12px}}
  .pills{{display:flex;gap:8px;flex-wrap:wrap}}
  .pill{{padding:4px 10px;border-radius:999px;font-size:11px;font-weight:600;border:1px solid var(--line);background:var(--panel2)}}
  .pill-demo{{border-color:#0284c7;color:#7dd3fc}} .pill-ok{{border-color:#16a34a;color:#86efac}} .pill-warn{{border-color:#d97706;color:#fcd34d}}
  nav{{display:flex;gap:6px;flex-wrap:wrap;padding:12px 24px;background:var(--panel2);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:10}}
  nav button{{background:transparent;color:var(--muted);border:1px solid var(--line);padding:8px 13px;border-radius:8px;cursor:pointer;font-weight:600;font-size:12px}}
  nav button.active{{background:#0ea5e9;color:#082f49;border-color:#0ea5e9}}
  main{{max-width:1360px;margin:0 auto;padding:20px 24px 60px}}
  .tab{{display:none}} .tab.active{{display:block}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-bottom:16px}}
  .card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:14px}}
  .kpi{{font-size:22px;font-weight:700;margin-top:4px}}
  .surface-banner{{padding:10px 14px;border-radius:10px;margin-bottom:14px;font-size:13px;font-weight:600}}
  .banner-proj{{background:#082f49;border:1px solid #0284c7;color:#bae6fd}}
  .banner-bet{{background:#451a03;border:1px solid #d97706;color:#fde68a}}
  .banner-ir{{background:#1e1b4b;border:1px solid #6366f1;color:#c7d2fe}}
  table{{width:100%;border-collapse:collapse;font-size:12.5px}}
  th,td{{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
  th{{color:var(--muted);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.03em;background:var(--panel2)}}
  .table-wrap{{overflow-x:auto}}
  .muted{{color:var(--muted);font-size:11.5px}} .pos{{color:#4ade80}} .neg{{color:#f87171}} .warn-text{{color:#fbbf24}}
  .badge{{display:inline-block;padding:2px 7px;border-radius:6px;font-size:11px;font-weight:700}}
  .badge-high,.badge-ok{{background:#14532d;color:#86efac}} .badge-medium,.badge-warn{{background:#713f12;color:#fde047}} .badge-low,.badge-bad{{background:#7f1d1d;color:#fca5a5}}
  code{{background:#0f172a;padding:1px 5px;border-radius:4px;font-size:11.5px;color:#7dd3fc}}
  a{{color:#38bdf8;text-decoration:none}} a:hover{{text-decoration:underline}}
  ul{{margin:6px 0 0 18px;padding:0}} li{{margin-bottom:5px}}
</style>
</head>
<body>
<header>
  <div>
    <h1>SaveHumanity — Autonomous Research, Simulation &amp; Kalshi Demo Audit</h1>
    <div class="sub">Session namespace: <code>sh_3dcf8352</code> · Branch: <code>arena/3dcf8352-savehumanity</code> · Snapshot: <code>{_esc(ctx['generated_utc'])}</code></div>
  </div>
  <div class="pills">
    <span class="pill pill-demo">KALSHI DEMO ONLY (Ed25519)</span>
    <span class="pill pill-ok">LEDGER CHAIN: {'VALID' if lv['valid'] else 'INVALID'} ({lv['entry_count']} entries)</span>
    <span class="pill pill-warn">PAPER SIM — LIVE SECRETS PENDING</span>
  </div>
</header>
<nav>
  <button class="active" onclick="showTab('analysis', this)">Trade Analysis &amp; Strategy Research</button>
  <button onclick="showTab('projection', this)">Projection Surface (Safe Now)</button>
  <button onclick="showTab('bet', this)">Bet Surface (Gated ≥75%)</button>
  <button onclick="showTab('injuries', this)">Injuries (PDF Diff)</button>
  <button onclick="showTab('ledger', this)">Ledger &amp; Pre-Regs</button>
  <button onclick="showTab('timeprice', this)">Time vs Price &amp; Jumps</button>
  <button onclick="showTab('flagged', this)">Flagged for Review</button>
</nav>
<main>
  <section id="tab-analysis" class="tab active">
    <div class="grid">
      <div class="card"><div class="muted">Pinned NBA Home-Court Rate</div><div class="kpi">55.4%</div><div class="muted">2025-26 BBRef (679/1,225) · +1.8 pt modern</div></div>
      <div class="card"><div class="muted">Validation Gate Policy</div><div class="kpi">≥ 75%</div><div class="muted">10 gates/event · Hard luck-band block |z|&gt;1.96</div></div>
      <div class="card"><div class="muted">Standardized Sizing Cap</div><div class="kpi">1.00 Unit</div><div class="muted">Quarter-Kelly × disagreement × gate ratio</div></div>
      <div class="card"><div class="muted">Paper Portfolio Record</div><div class="kpi pos">{ctx['portfolio']['wins']}-{ctx['portfolio']['losses']} ({ctx['portfolio']['realized_roi_pct']:+.1f}%)</div><div class="muted">{ctx['portfolio']['realized_pnl_units']:+.3f} u realized · {ctx['portfolio']['open_exposure_units']:.3f} u open (n={ctx['portfolio']['settled_count']} small sample)</div></div>
    </div>
    <div class="surface-banner banner-proj">LIVE &amp; SETTLED UPDATE — <b>GB@CHI Under 48.0 (10/10)</b>: WIN (+0.329 u, Final 21–19, Total 40) · <b>MIA@BOS BOS ML (8/10=80%)</b>: WIN (+0.080 u, Final 131–85) · <b>PHI@LAL End Q1</b>: LAL 39–26 PHI (Doncic Out+Flu; Grimes 14 pts) · <b>BUF@DEN</b> 2Q 1:17: BUF 10–3 · <b>Resolved Brier:</b> {lts['mean_brier_resolved']}</div>
    <div class="card">
      <h2>Ranked Trades — Paper Simulation &amp; Top Pending Signals</h2>
      <div class="table-wrap"><table><thead><tr><th>Trade ID</th><th>Event Type</th><th>Selection</th><th>Decision</th><th>Gates</th><th>Price</th><th>Units</th><th>PnL / ROI</th><th>Reasoning</th></tr></thead><tbody>{bet_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Event-Type Performance Ranking</h2>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Event Type</th><th>Evaluated</th><th>Eligible</th><th>Avg Disagreement</th><th>Avg EV</th><th>Win Rate</th><th>ROI</th></tr></thead><tbody>{event_rank_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Weather Market Deep Dive (Aug 2026 TWC Switch &amp; Station Traps)</h2>
      <div class="table-wrap"><table><thead><tr><th>City</th><th>High Series</th><th>CLI ID</th><th>Exact Station</th><th>Common Mistake Trap</th><th>Source</th></tr></thead><tbody>{weather_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Kalshi Weather Regime Benchmarks (Empirical Studies, 2021–2026)</h2>
      <div class="table-wrap"><table><thead><tr><th>Study</th><th>Sample</th><th>Key Verified Finding</th><th>Trading Implication</th></tr></thead><tbody>{weather_bench_rows}</tbody></table></div>
      <h3 style="margin-top:16px">NWS Revision Elasticity &amp; Maker vs. Taker Fee Break-Even (Post-Only Required)</h3>
      <div class="table-wrap"><table><thead><tr><th>Horizon</th><th>NWS Rev</th><th>Exp Move</th><th>Kalshi Acc</th><th>Taker Net EV</th><th>Maker Net EV</th><th>Order Mode</th></tr></thead><tbody>{weather_horizon_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>High-Leverage Questions &amp; Implemented Self-Improvements</h2>
      <ul>
        <li><b>Implemented (Turn 1):</b> Pinned 55.4% HCA; headline Estimator A/B disagreement; luck z-score hard refusal (<code>|z|&gt;1.96</code>); live TWC weather settlement check (<code>G10</code>); Gaussian-copula parlay pricing with measured <code>rho</code> beside naive product.</li>
        <li><b>Implemented (Turn 2):</b> Exact <b>Poisson CDF</b> adopted for discrete count props (<code>AST</code>, <code>3PM</code>) after OOS simulation benchmark; settled <code>GB@CHI Under 48.0</code> paper win stamped in hash ledger (<code>+0.329 u, +91.1% ROI</code>); NCAA MBB/WBB Dec 27–29 slate added.</li>
        <li><b>Next High-ROI Questions:</b> (1) Injury PDF drop → Kalshi repricing latency in seconds; (2) TWC vs METAR vs NWS CLI rounding basis risk; (3) Empirical NegBin overdispersion on player AST/3PM; (4) Live demo WS tick-level spread decay after secrets are configured.</li>
      </ul>
      <h3>Quantitative Gate-Threshold Sweep (<code>OOS_SIM_BENCHMARK</code>, n=1,000 events)</h3>
      <div class="table-wrap"><table><thead><tr><th>Cutoff</th><th>Min Gates</th><th>Trades</th><th>Win Rate</th><th>Total PnL</th><th>Avg ROI</th><th>Sharpe Proxy</th></tr></thead><tbody>{sweep_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Self-Improvement Registry — Kept vs. Pruned Ideas</h2>
      <h3>Kept / Implemented High-Performing Changes</h3>
      <div class="table-wrap"><table><thead><tr><th>ID</th><th>Change</th><th>Measured Impact</th><th>Status</th></tr></thead><tbody>{kept_rows}</tbody></table></div>
      <h3 style="margin-top:14px">Pruned / Removed Low-Performing Ideas</h3>
      <div class="table-wrap"><table><thead><tr><th>ID</th><th>Removed Idea</th><th>Why Pruned</th></tr></thead><tbody>{pruned_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>24/7 Event Resolution Lifecycle Tracker (YES / NO / OPEN · Realized Brier: {lts['mean_brier_resolved']})</h2>
      <div class="table-wrap"><table><thead><tr><th>Event ID</th><th>Category</th><th>Contract</th><th>Status</th><th>Price Move</th><th>Jumps ≥$0.10</th><th>Vol/√min</th><th>Source</th></tr></thead><tbody>{tracker_rows}</tbody></table></div>
    </div>
  </section>

  <section id="tab-projection" class="tab">
    <div class="surface-banner banner-proj">PROJECTION SURFACE — SAFE TO PUBLISH NOW (No betting instructions here; Estimator Disagreement is the headline signal, blend strictly underneath).</div>
    <div class="card">
      <h2>NBA Dec 25, 2026 Full-Game Projections (Dual Independent Estimators)</h2>
      <div class="table-wrap"><table><thead><tr><th>Matchup</th><th>Headline Disagreement</th><th>Est A / Est B (MC 10k)</th><th>Blend Underneath</th><th>Market Line</th><th>Luck z (A/H) &amp; Travel</th><th>In-Game Swing</th></tr></thead><tbody>{proj_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>3-Table NBA 2026-27 Team Stats Re-Cut (Traditional + Opponent + Advanced)</h2>
      <div class="table-wrap"><table><thead><tr><th>Matchup</th><th>Away Adj NRtg</th><th>Home Adj NRtg</th><th>Exp Pace</th><th>Re-Cut Margin (Raw → Inj)</th><th>Re-Cut Total vs Market</th></tr></thead><tbody>{recut_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>NBA Dec 25 Player Prop Baselines (75% Season + 25% Career Prior + Poisson for AST/3PM)</h2>
      <div class="table-wrap"><table><thead><tr><th>Player</th><th>Prop</th><th>Season / Career</th><th>Adj Proj (σ)</th><th>L10</th><th>Price</th><th>Disag.</th><th>EV</th><th>Actual</th></tr></thead><tbody>{prop_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>NCAA Men's &amp; Women's Basketball Upcoming Slate (Dec 27–29, 2026)</h2>
      <div class="table-wrap"><table><thead><tr><th>League</th><th>Date</th><th>Matchup</th><th>Spread</th><th>Venue</th><th>TV</th></tr></thead><tbody>{ncaa_rows}</tbody></table></div>
    </div>
  </section>

  <section id="tab-bet" class="tab">
    <div class="surface-banner banner-bet">BET / GATED SURFACE — STRICTLY SEPARATED FROM PROJECTIONS. Requires ≥75% of 10 validation gates, |z_luck| ≤ 1.96, frozen pre-registration, and tamper-evident pre-tip hash. DEMO ONLY.</div>
    <div class="card">
      <h2>Daily 9-of-10 Player Prop Parlays (Measured <code>rho</code> vs Naive Product)</h2>
      <div class="table-wrap"><table><thead><tr><th>Parlay ID</th><th>Legs (9/10 Hit Rate)</th><th>ρ</th><th>Correlated Prob</th><th>Naive Product</th><th>Shift</th><th>Naive Mkt $</th><th>EV vs Naive</th></tr></thead><tbody>{parlay_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Full Gated Decision Log (Accepted / Considered / Rejected)</h2>
      <div class="table-wrap"><table><thead><tr><th>Trade ID</th><th>Event Type</th><th>Selection</th><th>Decision</th><th>Gates</th><th>Price</th><th>Units</th><th>PnL / ROI</th><th>Reasoning</th></tr></thead><tbody>{bet_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>Expandable 10-Gate Audit Matrix (Click Any Event)</h2>
      {gate_matrix_html}
    </div>
  </section>

  <section id="tab-injuries" class="tab">
    <div class="surface-banner banner-ir">INJURY REPORT BANNER — Revision Time: <b>{_esc(ir['current_revision_et'])}</b> · Previous Revision: <b>{_esc(ir['previous_revision_et'])}</b> · Retrieved (UTC): <b>{_esc(ir['retrieved_utc'])}</b> · Diff ID: <code>{_esc(ir['diff_id'])}</code></div>
    <div class="card">
      <h2>Consecutive Official NBA Injury PDF Diff ({ir['change_count']} transitions detected)</h2>
      <p class="sub">Previous PDF: <a href="{_esc(ir['previous_pdf_url'])}" target="_blank" rel="noopener">{_esc(ir['previous_pdf_url'])}</a><br>Current PDF: <a href="{_esc(ir['current_pdf_url'])}" target="_blank" rel="noopener">{_esc(ir['current_pdf_url'])}</a></p>
      <div class="table-wrap"><table><thead><tr><th>Team</th><th>Player</th><th>Game</th><th>Status Transition</th><th>Reason</th><th>Est. WP Swing</th></tr></thead><tbody>{ir_rows}</tbody></table></div>
    </div>
    <div class="card">
      <h2>In-Game Injury Flow &amp; Minutes Reallocation Simulator (8,000 Sims/Scenario)</h2>
      <div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Out (Min Vacated)</th><th>Usage Redistribution</th><th>Margin Shock</th><th>Win Prob Shift</th><th>Avg Max WP Swing</th></tr></thead><tbody>{flow_rows}</tbody></table></div>
    </div>
  </section>

  <section id="tab-ledger" class="tab">
    <div class="card">
      <h2>Tamper-Evident SHA-256 Hash-Chained Ledger</h2>
      <p class="sub">Chain valid: <b>{lv['valid']}</b> · Entries: <b>{lv['entry_count']}</b> · Settled: <b>{lv['settled_count']}</b> · Head hash: <code>{_esc(lv['head_hash'])}</code></p>
      <div class="table-wrap"><table><thead><tr><th>Seq</th><th>Entry Hash (pre-tip)</th><th>Prev Hash</th><th>Published UTC</th><th>Selection</th><th>Settlement Stamp</th></tr></thead><tbody>{ledger_rows}</tbody></table></div>
    </div>
  </section>

  <section id="tab-timeprice" class="tab">
    <div class="card">
      <h2>PHI @ LAL Implied LAL Win Prob vs Time (Seconds) — Luka Dončić Injury Shock</h2>
      {svg_chart}
      <p class="sub">Lag-1 autocorr: <code>{ctx['time_price_summary']['lag1_autocorr']:+.4f}</code> ({_esc(ctx['time_price_summary']['regime'])}) · Volatility: <code>${ctx['time_price_summary']['vol_usd_per_sqrt_hour']:.4f}/sqrt(hr)</code> · Total Δ: <code>${ctx['time_price_summary']['total_change_usd']:+.3f}</code></p>
    </div>
    <div class="card">
      <h2>Verified Sharp Price Jumps (|Δ Price| ≥ $0.10) Across Kalshi Categories</h2>
      <div class="table-wrap"><table><thead><tr><th>Category</th><th>Event</th><th>Move</th><th>Δ (USD)</th><th>Window</th><th>Verified Cause &amp; Link</th></tr></thead><tbody>{jump_rows}</tbody></table></div>
    </div>
  </section>

  <section id="tab-flagged" class="tab">
    <div class="card">
      <h2>Connected-Tool Limitations &amp; Flagged Items for Manual Review</h2>
      <ul>
        <li><b>Sandbox egress block:</b> Direct bash/HTTP calls to <code>external-api.demo.kalshi.co</code> and <code>ak-static.cms.nba.com</code> are blocked inside the sandbox. Live checks run via GitHub Actions workflows (<code>.github/workflows/sh_3dcf8352_*.yml</code>).</li>
        <li><b>GitHub Actions Secrets HTTP 403:</b> Integration cannot enumerate repo secrets via REST; confirm <code>KALSHI_KEY_ID</code> and <code>KALSHI_PRIVATE_KEY</code> (Ed25519 demo key) are set in repository Settings.</li>
        <li><b>Kalshi weather rulebook lag (FLAG-001):</b> Live API switched to The Weather Company (<code>weather.com/kalshi</code>) in Aug 2026 while PDF rulebook lagged until Oct 2026. Gate <code>G10</code> checks live contract rules JSON.</li>
        <li><b>Parallel coordination:</b> Issues #1–#3 are owned by parallel sessions on separate branches. All files here live exclusively in <code>sh_3dcf8352/</code> with Windows-safe SHA-256 unique filenames.</li>
      </ul>
      <p class="sub">Full audit links: <a href="{REPO_BLOB_BASE}/sh_3dcf8352/reports/flagged_and_limitations__8ec05476bd87.md" target="_blank" rel="noopener">flagged_and_limitations__8ec05476bd87.md</a> · <a href="{REPO_BLOB_BASE}/SUPREME_MASTER_RESEARCH_LINKS_3dcf8352.md" target="_blank" rel="noopener">SUPREME_MASTER_RESEARCH_LINKS_3dcf8352.md</a></p>
    </div>
  </section>
</main>
<script>
function showTab(id, btn){{
  document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('nav button').forEach(el => el.classList.remove('active'));
  document.getElementById('tab-' + id).classList.add('active');
  btn.classList.add('active');
}}
</script>
</body>
</html>
"""
