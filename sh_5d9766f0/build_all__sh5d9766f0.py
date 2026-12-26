"""End-to-end orchestrator for session arena/5d9766f0-savehumanity.

Runs all analysis engines (strictly read-only against shared data/), generates:
  - Structured JSON outputs (Windows-safe hash-unique names)
  - 5 evidence-backed Markdown research reports
  - Dual-surface self-contained HTML dashboard (docs/sh_5d9766f0/index.html)
  - SUPREME_MASTER_RESEARCH_LINKS__sh5d9766f0.md
  - Tamper-evident SHA-256 hash-chained ledger & manifest (self-verified!)
"""

from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path
from typing import Any

from sh_5d9766f0 import BASE_COMMIT, BRANCH_NAME, REPO_SLUG, SESSION_ID, SESSION_TOKEN
from sh_5d9766f0.audit_and_trades__sh5d9766f0 import run_trade_and_gate_audit
from sh_5d9766f0.dashboard_html__sh5d9766f0 import build_dashboard_html
from sh_5d9766f0.fatigue_engine__sh5d9766f0 import compute_nba_slate_fatigue
from sh_5d9766f0.injury_pdf_engine__sh5d9766f0 import run_injury_analysis
from sh_5d9766f0.microstructure_engine__sh5d9766f0 import run_microstructure_analysis
from sh_5d9766f0.naming__sh5d9766f0 import (
    HashChainLedger,
    sha256_file,
    validate_windows_path,
)
from sh_5d9766f0.parlay_copula_engine__sh5d9766f0 import run_parlay_lab
from sh_5d9766f0.weather_metar_engine__sh5d9766f0 import analyze_weather_data


def _write_text(path: Path, text: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return sha256_file(path)


def _render_injury_report(inj: dict[str, Any], meta: dict[str, Any]) -> str:
    aa = inj["archived_audit"]
    lines = [
        f"# Official NBA Injury PDF Audit & Consecutive-Report Transitions ({SESSION_TOKEN})",
        "",
        f"- **Session:** `{SESSION_ID}` | **Generated:** `{meta['generated_at_utc']}`",
        f"- **Latest Official Report Revision:** **{inj['latest_revision_et']}** (`{inj['latest_revision_utc']}`)",
        f"- **Retrieved At (UTC):** `{inj['retrieved_at_utc']}`",
        f"- **Official Source PDF:** [{inj['latest_source_url']}]({inj['latest_source_url']})",
        f"- **Related Defect Issue:** [#134](https://github.com/{REPO_SLUG}/issues/134)",
        "",
        "## 1. Critical Verified Defect in Archived Repo Injury Files",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Archived `.pdf` files inspected | **{aa['archived_pdf_files_checked']}** |",
        f"| Real `%PDF-` magic-byte headers | **{aa['magic_byte_breakdown'].get('REAL_PDF', 0)}** |",
        f"| Next.js HTML pages disguised as `.pdf` | **{aa['magic_byte_breakdown'].get('HTML_DISGUISED_AS_PDF', 0)}** |",
        f"| File size range | {aa['file_size_bytes_min']:,} – {aa['file_size_bytes_max']:,} bytes |",
        f"| Unique real `ak-static.cms.nba.com` PDF URLs recovered from `__NEXT_DATA__` | **{aa['unique_real_pdf_urls_discovered']}** |",
        f"| ESPN injury JSON snapshots checked (`data/injuries/*/*.json`) | **{aa['espn_injury_json_total_files']}** |",
        f"| ESPN injury JSON snapshots with non-zero rows | **{aa['espn_injury_json_nonzero_files']}** |",
        "",
        "### Recovered Official PDF URL Ranges by Date",
        "",
        "| Date Label | Unique PDFs | First Report | Latest Report |",
        "|---|---|---|---|",
    ]
    for dlabel, info in aa["discovered_urls_by_date"].items():
        lines.append(f"| {dlabel} | {info['count']} | `{info['first']}` | `{info['last']}` |")

    lines += [
        "",
        "### ESPN Injury JSON Snapshot Audit (Empty-Row Defect)",
        "",
        "| League | Snapshots | Non-Zero Rows | Unique SHA-256 | Earliest Rev UTC | Latest Rev UTC |",
        "|---|---|---|---|---|---|",
    ]
    for lg, st in aa["espn_injury_json_by_league"].items():
        lines.append(
            f"| {lg} | {st['snapshots']} | {st['nonzero_row_snapshots']} | {st['unique_sha256']} | `{st['earliest_revision_utc']}` | `{st['latest_revision_utc']}` |"
        )

    lines += [
        "",
        "## 2. Official 2026-12-26 NBA Injury Report Snapshots (Verified Live)",
        "",
        "| Label | Revision UTC | Player Rows | Teams Not Yet Submitted | Official PDF |",
        "|---|---|---|---|---|",
    ]
    for s in inj["snapshot_summaries"]:
        lines.append(f"| {s['label']} | `{s['report_revision_utc']}` | {s['row_count']} | {s['teams_not_yet_submitted']} | [PDF]({s['source_url']}) |")

    net = inj["net_morning_to_afternoon_diff"]
    lines += [
        "",
        f"## 3. Net Status Transitions: {net['from_label']} → {net['to_label']} ({net['transition_count']} changes)",
        "",
        "| Matchup | Team | Player | From → To | Direction | Severity | Reason |",
        "|---|---|---|---|---|---|---|",
    ]
    for t in net["transitions"]:
        lines.append(
            f"| {t['matchup']} | {t['team_abbr']} | **{t['player']}** | {t['from_status']} → {t['to_status']} | {t['direction']} | {t['severity']} | {t['reason']} |"
        )

    lines += [
        "",
        "## 4. Kalshi Live Two-Sided Price Cross-Reference (±2h Around Revision)",
        "",
        f"- Non-G-League transitions checked: **{len(inj['price_correlations'])}**",
        f"- Matched with BOTH pre- and post-revision live two-sided ticks: **{inj['matched_pre_post_transitions']}**",
        "",
        "| Matchup | Player | Transition | Kalshi Ticker | Pre Mid | Post Mid | Δmid | Coverage Note |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in inj["price_correlations"][:25]:
        lines.append(
            f"| {r['matchup']} | {r['player']} | {r['from_status']}→{r['to_status']} | `{r['kalshi_ticker']}` | {r['pre_mid']} | {r['post_mid']} | {r['delta_mid_usd']} | {r['coverage_note']} |"
        )
    return "\n".join(lines) + "\n"


def _render_microstructure_report(ms: dict[str, Any], meta: dict[str, Any]) -> str:
    bh = ms["book_health"]
    reg = ms["spread_vs_log10_stc_regression"]
    rev = ms["reversion_analysis"]
    lines = [
        f"# Live Two-Sided Cross-Asset Time×Price Microstructure Report ({SESSION_TOKEN})",
        "",
        f"- **Session:** `{SESSION_ID}` | **Generated:** `{meta['generated_at_utc']}`",
        f"- **Data Window:** `{bh['min_ts_utc']}` to `{bh['max_ts_utc']}` (**{bh['span_hours']} hours**)",
        f"- **Source:** Read-only audit of `data/savehumanity.db` (`price_ticks`, `price_moves`, `markets`)",
        "",
        "## 1. Order-Book Health Audit (Why Dead Books Must Be Filtered)",
        "",
        "| Metric | Count | Share |",
        "|---|---|---|",
        f"| Total `price_ticks` rows | **{bh['total_ticks']:,}** | 100.0% |",
        f"| Live two-sided (`0 < bid ≤ ask < 1`) | **{bh['live_two_sided']:,}** | **{bh['live_two_sided_pct']:.2f}%** |",
        f"| Dead book (`bid=0 / ask=0`) | {bh['dead_bid0_ask0']:,} | {bh['dead_bid0_ask0_pct']:.2f}% |",
        f"| Dead book (`bid=0 / ask=1`) | {bh['dead_bid0_ask1']:,} | {bh['dead_bid0_ask1_pct']:.2f}% |",
        f"| Distinct tickers observed | {bh['distinct_tickers']:,} | — |",
        "",
        "### `price_moves` Table Artifact Audit",
        "",
        "| Bucket | Count | Avg |move| USD |",
        "|---|---|---|",
    ]
    for b in ms["price_moves_table_audit"]["breakdown"]:
        lines.append(f"| `{b['bucket']}` | {b['count']:,} | ${b['avg_abs_move']:.4f} |")

    lines += [
        "",
        "## 2. Spread & Volatility vs Time-to-Close (Live Two-Sided Only)",
        "",
        f"- OLS `spread ~ log10(seconds_to_close)`: **slope = {reg['slope']}**, **r = {reg['r']}**, **R² = {reg['r2']}**, **n = {reg['n']:,}**",
        "",
        "| Time-to-Close Bucket | Ticks | Mean Spread | Median Spread | P90 Spread | Vol Samples | Mean |Δp|/√hr |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in ms["time_price_curve"]:
        lines.append(
            f"| {r['stc_bucket']} | {r['tick_count']:,} | ${r['mean_spread_usd']:.4f} | ${r['median_spread_usd']:.4f} | ${r['p90_spread_usd']:.4f} | {r['vol_sample_count']:,} | ${r['mean_hourly_abs_vol_usd']:.4f} |"
        )

    lines += [
        "",
        "## 3. Post-Move Mean-Reversion vs Momentum (True Live Moves Only)",
        "",
        "| Threshold | n | Reversions | Continuations | Reversion Rate | Mean Next/Move | Lag-1 r | t-stat |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for label, d in (
        ("|Δp| ≥ $0.01", rev["all_moves_ge_01"]),
        ("|Δp| ≥ $0.05", rev["true_live_moves_ge_05"]),
        ("|Δp| ≥ $0.10", rev["true_live_moves_ge_10"]),
    ):
        lines.append(
            f"| {label} | {d['n']} | {d.get('reversion_count', 0)} | {d.get('continuation_count', 0)} | {d['reversion_rate_of_nonzero']} | {d['mean_next_over_move']} | {d['lag1_corr']} | {d['t_stat']} |"
        )

    lines += [
        "",
        "### Spread-Stratified Regime Control (Critical Simpson's-Paradox Discovery)",
        "",
        "> **Key Scientific Finding:** Unconditioned `|Δp| ≥ $0.05` across all live two-sided books shows strong apparent mean-reversion (`t = -3.82`). Controlling for bid-ask spread proves this was driven by **wide-spread quote-pulling / bid-ask bounce**! On tight (`≤ $0.05`) and ultra-tight (`≤ $0.02`) liquid books, `|Δp| ≥ $0.02` **flips sign to momentum/drift** (`t = +2.27` to `+2.37`). Flagged as an **unproven hypothesis requiring pre-registered OOS testing** (small n, serial-dependence & multiple-testing caveats).",
        "",
        "| Spread Regime | |Δp| ≥ | n | Rev | Cont | Rev % (nonzero) | E[next/move] | Lag-1 r | t-stat |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for sr in ms["spread_stratified_reversion"]:
        lines.append(
            f"| {sr['spread_regime']} | ${sr['move_threshold_usd']:.2f} | {sr['n']} | {sr.get('reversion_count', 0)} | {sr.get('continuation_count', 0)} | {sr['reversion_rate_of_nonzero']} | **{sr['mean_next_over_move']}** | {sr['lag1_corr']} | **{sr['t_stat']}** |"
        )

    lines += [
        "",
        "## 4. Cross-Market Same-Event Correlations (15-Minute Mid Δp)",
        "",
        "| Pair | Common 15-min Buckets | Pearson r | Note |",
        "|---|---|---|---|",
    ]
    for pname, info in ms["cross_market_correlations"].items():
        lines.append(f"| `{pname}` | {info['n_buckets']} | **{info['pearson_r']}** | {info.get('expected', 'Empirical co-movement')} |")

    lines += [
        "",
        "## 5. Domain Summary (Live Two-Sided Quotes)",
        "",
        "| Domain | Series | Live Tickers | Live Ticks | Avg Spread | Representative Series |",
        "|---|---|---|---|---|---|",
    ]
    for d in ms["domain_summary"]:
        lines.append(
            f"| {d['domain']} | {d['series_count']} | {d['live_tickers']} | {d['live_ticks']:,} | ${d['mean_spread_usd']:.4f} | {', '.join(d['series_list'][:4])} |"
        )

    lines += [
        "",
        f"## 6. Top 25 True Live-Book Moves ≥ $0.10 ({ms['true_live_jumps_ge_10_count']} total)",
        "",
        "| Ticker | Domain | UTC Time | From Bid/Ask | To Bid/Ask | Δmid | Next Δmid | Sec-to-Close |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for j in ms["true_live_jumps_ge_10_top25"]:
        lines.append(
            f"| `{j['ticker']}` | {j['domain']} | `{j['ts_utc'][:19]}Z` | {j['from_bid_ask']} | {j['to_bid_ask']} | **{j['move_usd']:+.4f}** | {j['next_move_usd']} | {j['seconds_to_close']} |"
        )

    rs = ms["resolutions_summary"]
    ofs = ms["official_finals_summary"]
    lines += [
        "",
        "## 7. Finalized Resolutions & Official Finals Summary",
        "",
        f"- Archived Kalshi resolutions (`sh8b3f2a9c_74c494d2_resolutions.jsonl`): **{rs['count']}** ({rs['by_result']}), post-settlement Brier={rs['brier_final_price']} ({rs['note']})",
        f"- Official finals feed (`data/finals/official_finals_feed.csv`): **{ofs['count']}** games ({ofs['by_league']}), measured home-win rate = **{ofs['measured_home_win_rate']}** ({ofs['home_wins']}H–{ofs['away_wins']}A).",
    ]
    return "\n".join(lines) + "\n"


def _render_weather_parlay_report(wx: dict[str, Any], pc: dict[str, Any], fat: dict[str, Any], meta: dict[str, Any]) -> str:
    lines = [
        f"# Weather METAR Recovery, Parlay Gaussian Copula & Schedule Fatigue ({SESSION_TOKEN})",
        "",
        f"- **Session:** `{SESSION_ID}` | **Generated:** `{meta['generated_at_utc']}`",
        "",
        "## 1. Live NWS Observations & METAR RMK T-Group Recovery (2026-12-26)",
        "",
        f"Verified catch: **KDEN** JSON returned `temperature.value = null (QC=Z)` while the raw METAR string in the *same* API response contained `T00611167` (**+6.1°C / 42.98°F**, dewpoint **-16.7°C**).",
        "",
        "| Station | Timestamp | JSON Temp | METAR 0.1°C | METAR °F | Wind | Altimeter | SLP | Recovered? |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for w in wx["fresh_observations"]:
        lines.append(
            f"| `{w['station_id']}` | `{w['timestamp']}` | {w['json_temp_c']} (QC={w['json_temp_qc']}) | **{w['metar_temp_c']}°C** | {w['metar_temp_f']}°F | {w['wind']} | {w['altimeter_inhg']} | {w['slp_hpa']} hPa | {w['recovered_from_null_json']} |"
        )

    lines += [
        "",
        f"- Archived observations (`sh8b3f2a9c_510c1949_weather_observations.jsonl`): {wx['archived_obs_ok']}/{wx['archived_obs_total']} ok across {len(wx['archived_obs_stations'])} stations ({', '.join(wx['archived_obs_stations'])}); null JSON temps recovered via METAR: {wx['archived_null_json_temps_recovered']}.",
        f"- Archived forecasts (`sh8b3f2a9c_ef410d93_weather_forecasts.jsonl`): {wx['archived_forecasts_ok']}/{wx['archived_forecasts_total']} ok; errors: `{wx['archived_forecast_errors']}`.",
        "",
        "## 2. Parlay Pricing: Gaussian Copula vs Naive Product",
        "",
        pc["note"],
        "",
    ]
    for sc in pc["scenarios"]:
        lines += [
            f"### Scenario: `{sc['name']}` (market=${sc['market_price_usd']:.2f})",
            "",
            "| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in sc["grid"]:
            lines.append(
                f"| {r['rho']:+.4f} | {r['naive_product_prob']:.6f} | **{r['correlated_joint_prob']:.6f}** | {r['prob_delta_corr_minus_naive']:+.6f} | {r['mispricing_ratio']:.4f}× | ${r['fee_per_contract_est_usd']:.2f} | ${r['naive_ev_after_fee']:+.4f} | **${r['correlated_ev_after_fee']:+.4f}** |"
            )
        lines.append("")

    lines += [
        "## 3. Schedule Fatigue & Travel Distance (NBA 2026-12-25 & 2026-12-26)",
        "",
        f"- Arenas loaded: **{fat['arena_count']}** (note: approximate coords flagged for manual verification).",
        f"- Games analyzed: **{fat['games_analyzed']}** ({fat['games_by_date']}).",
        f"- Avg away→home distance: **{fat['avg_matchup_distance_miles']} mi** | Max: **{fat['max_matchup_distance_miles']} mi**.",
        f"- League max arena pair: **{fat['league_max_arena_pair']['team_a']} ↔ {fat['league_max_arena_pair']['team_b']}** ({fat['league_max_arena_pair']['miles']} mi).",
        f"- Back-to-back instances detected: **{len(fat['back_to_back_instances_detected'])}**.",
        "",
        "| Date | Matchup | Arena | Distance (mi) | Away B2B | Home B2B |",
        "|---|---|---|---|---|---|",
    ]
    for g in fat["games"]:
        lines.append(
            f"| {g['date']} | {g['away']}@{g['home']} | {g['arena']} | {g['away_home_city_distance_miles']} | {g['away_fatigue']['back_to_back']} | {g['home_fatigue']['back_to_back']} |"
        )
    return "\n".join(lines) + "\n"


def _render_trade_analysis_report(au: dict[str, Any], meta: dict[str, Any]) -> str:
    ta = au["trades_audit"]
    la = au["ledger_jsonl_audit"]
    lines = [
        f"# TRADE ANALYSIS & STRATEGY RESEARCH ({SESSION_TOKEN})",
        "",
        f"- **Session:** `{SESSION_ID}` | **Generated:** `{meta['generated_at_utc']}`",
        "- **Mode:** Kalshi DEMO exclusively — never real money. Read-only audit of canonical `data/savehumanity.db` and `data/LEDGER.jsonl`.",
        "",
        "## 1. Real vs Resting vs Synthetic Trade Separation",
        "",
        "| Bucket | Count | Win Rate (Wilson 95% CI) | Cost USD | Realized PnL USD | ROI |",
        "|---|---|---|---|---|---|",
        f"| **REAL_DEMO_CLOSED** | {ta['real_closed_count']} | {ta['real_closed_win_rate_pct']}% [{ta['real_closed_win_rate_wilson_95_ci'][0]}–{ta['real_closed_win_rate_wilson_95_ci'][1]}%] | ${ta['real_closed_cost_usd']:.2f} | **${ta['real_closed_pnl_usd']:+.2f}** | {ta['real_closed_roi_pct']:+.2f}% |",
        f"| REAL_DEMO_RESTING | {ta['real_resting_count']} | Pending | — | — | — |",
        f"| SYNTHETIC_EXCLUDED (DB) | {ta['synthetic_excluded_count']} | Excluded | Excluded | Excluded | Excluded |",
        f"| SYNTHETIC_EXCLUDED (`LEDGER.jsonl`) | {la['settled_synthetic_count']} | Excluded | Excluded | Excluded | Excluded |",
        "",
        "### Detailed Demo Trades (Closed & Resting)",
        "",
        "| ID | Ticker | Status | Contracts | Price USD | Units | PnL USD | Placed UTC | Settled UTC | Entry Reason |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in ta["real_closed"] + ta["real_resting"]:
        reason = str(t.get("entry_reason") or "").replace("|", "/").replace("\n", " ")[:120]
        lines.append(
            f"| {t['id']} | `{t['ticker']}` | {t['status']} | {t['contracts']} | ${float(t['price_usd']):.2f} | {float(t['units']):.2f} | {t['pnl_usd']} | `{(t['placed_at_utc'] or '')[:19]}` | `{(t['settled_at_utc'] or '')[:19]}` | {reason} |"
        )

    lines += [
        "",
        "## 2. Strategy Rankings (Wilson 95% Confidence Intervals)",
        "",
        "| Strategy | Signals | Bets | Rejects | Bet Rate (95% CI) | Avg Gate Pass | Avg EV/ct | Med Price |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s in au["strategy_rankings"]:
        lines.append(
            f"| `{s['strategy_id']}` | {s['signals']} | {s['bets']} | {s['rejects']} | {s['bet_rate_pct']}% [{s['bet_rate_wilson_95_ci'][0]}–{s['bet_rate_wilson_95_ci'][1]}%] | {s['avg_gate_pass_pct']}% | ${s['avg_ev_per_contract']:+.4f} | ${s['median_price_usd']:.4f} |"
        )

    lines += [
        "",
        f"## 3. Validation Gate Pass-Rate Audit ({au['validation_gates_total']:,} rows, {au['signals_total']} signals)",
        "",
        "| Gate Name | Passed | Failed | Total | Pass Rate | Wilson 95% CI |",
        "|---|---|---|---|---|---|",
    ]
    for g in au["gate_pass_rates"]:
        lines.append(
            f"| `{g['gate_name']}` | {g['passed']} | {g['failed']} | {g['total']} | **{g['pass_rate_pct']}%** | [{g['wilson_95_ci'][0]}–{g['wilson_95_ci'][1]}%] |"
        )

    lines += [
        "",
        "### Forensic Signal-Selection & Gate Independence Findings",
        "",
        f"- **Underdog Selection Bias (`SH-STRAT-005`):** **{au['forensic_findings']['bet_underdogs_lt_50c']} / {au['forensic_findings']['bet_signals_total']}** BET signals (100%) are underdogs priced below `$0.50` (range `${au['forensic_findings']['bet_price_min_usd']:.2f}`–`${au['forensic_findings']['bet_price_max_usd']:.2f}`, mean `${au['forensic_findings']['bet_price_mean_usd']:.2f}`). Neutral-venue shrinkage toward 0.50 mechanically inflates apparent underdog EV.",
        f"- **`RISK_LIMITS` Double-Counting:** **{au['forensic_findings']['risk_limits_fails_with_units_zero']} / {au['forensic_findings']['risk_limits_total_fails']}** (`{au['forensic_findings']['risk_limits_double_count_pct']}%`) of `RISK_LIMITS` failures have `units=0` in their detail — meaning `RISK_LIMITS` is largely echoing upstream `EDGE_EV` rejections rather than measuring independent portfolio risk!",
        "",
        "### Taxonomy Inconsistency Detected: **" + str(len(au['gate_taxonomy_variants'])) + " distinct 10-gate sets** in `validation_gates`",
        "",
    ]
    for v in au["gate_taxonomy_variants"]:
        lines.append(f"- **{v['count']} signals**: `{', '.join(v['gates'])}`")

    lines += [
        "",
        "## 4. `data/LEDGER.jsonl` Order Execution & Auth Audit",
        "",
        f"- Event counts: `{la['event_counts']}`",
        f"- `ORDER_ATTEMPT` statuses: `{la['order_attempt_statuses']}`",
        f"- `ORDER_ATTEMPT` failure breakdown: `{la['order_attempt_errors']}`",
        f"- `AUTH_CHECK`: ok={la['auth_check_ok']}, fail={la['auth_check_fail']}",
        f"- Latest read-only auth check JSON: `{au['latest_auth_check']}`",
        "",
        "## 5. High-Leverage Questions to Significantly Improve Performance",
        "",
        "1. Should `RISK_LIMITS` (21.8% pass rate) distinguish correlated event exposure from duplicate resting orders?",
        "2. How much realized ROI improves when penny contracts (`price < $0.05`, e.g. trade #1) are blocked unconditionally?",
        "3. Does fixing the NBA injury PDF collector (#134) produce measurable lead-time edge over Kalshi `KXNBAGAME` mids?",
        "4. Should non-sports Kalshi series (`KXRAINSHARD2`, `KXDIESELD`, `KXAAAGASD`, `KXAPRPOTUS`) be prioritized in Washington-geo-restricted Actions runners (#110)?",
        "5. How do out-of-sample Brier/log-loss weights evolve once n ≥ 100 and n ≥ 250 real official finals settle?",
        "6. Can live-book-only jump alerts (filtering 75.3% boundary artifacts) predict short-horizon mean-reversion vs momentum?",
        "7. What exact empirical player-pair `ρ` values hold for 9-of-10 parlays across NBA teammates vs opponents?",
    ]
    return "\n".join(lines) + "\n"


def _render_limitations_report(inj: dict[str, Any], au: dict[str, Any], wx: dict[str, Any], meta: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"# Limitations, Tool Constraints & Flagged for Review ({SESSION_TOKEN})",
            "",
            f"- **Session:** `{SESSION_ID}` | **Generated:** `{meta['generated_at_utc']}`",
            "",
            "## Flagged for Manual Review",
            "",
            "| ID | Area | Severity | Evidence | Recommended Action |",
            "|---|---|---|---|---|",
            f"| F1 | NBA Injury PDFs | **HIGH** | {inj['archived_audit']['magic_byte_breakdown'].get('HTML_DISGUISED_AS_PDF', 0)}/{inj['archived_audit']['archived_pdf_files_checked']} archived `.pdf` files are Next.js HTML pages (Issue [#134](https://github.com/{REPO_SLUG}/issues/134)). | Resolve `ak-static.cms.nba.com` URL from `__NEXT_DATA__` and enforce `%PDF-` magic-byte check before saving. |",
            f"| F2 | ESPN Injury JSONs | **HIGH** | {inj['archived_audit']['espn_injury_json_nonzero_files']}/{inj['archived_audit']['espn_injury_json_total_files']} snapshots in `data/injuries/` have non-zero `rows`. | Audit ESPN injuries JSON schema mapping in collector. |",
            f"| F3 | NWS JSON QC=Z Nulls | **MEDIUM** | `KDEN` observation returned `temperature.value=null` while raw METAR had `T00611167` (+6.1°C). | Always fall back to `weather_metar_engine.parse_metar()` RMK T-group decoder. |",
            f"| F4 | Sandbox Outbound Egress | **INFO** | Bash egress limited to GitHub/npm/PyPI; Kalshi DEMO REST/WS unreachable directly from sandbox. | Execute live Kalshi auth/collect via GitHub Actions runner with Ed25519 secrets. |",
            "| F5 | Kalshi Geo-Restriction | **HIGH** | 9 `FAILED_LOGGED` orders returned HTTP 403 (Washington) on sports markets (Issue #110). | Test non-sports series or non-restricted runner region; add 403 circuit breaker. |",
            "| F6 | Kalshi Limit-Price Tick | **MEDIUM** | 4 `FAILED_LOGGED` orders returned HTTP 400 `invalid_price` (Issue #111). | Snap limit prices strictly to market tick grid before POST. |",
            "| F7 | Synthetic PnL Mixing | **HIGH** | 6 of 7 `PICK_SETTLED` records in `data/LEDGER.jsonl` are synthetic/seed (Issue #108). | Exclude `(SYN)`/`-SYN-`/`SEED` from all real performance aggregates. |",
            "| F8 | Penny Contract Sizing | **HIGH** | Trade #1 placed 125 contracts @ $0.02; defect #109 had 3,000 contracts @ $0.005. | Enforce `min_price_usd >= 0.05` and hard 1-unit risk cap. |",
            f"| F9 | Empty Canonical DB Tables | **MEDIUM** | {len(au['empty_db_tables'])} tables empty: `{', '.join(au['empty_db_tables'])}`. | Wire official PDF diff, market resolution, NWS actuals, and player game stats feeds. |",
            "| F10 | Arena Coordinates | **LOW** | `data/arena_coordinates.json` marked approximate (3 decimals, Wikipedia listings). | Verify pins against official arena street addresses. |",
            "| F11 | Weather Forecast TLS | **MEDIUM** | Archived forecast log had errors: `" + str(wx["archived_forecast_errors"]) + "`. | Retry with session pooling & explicit timeout/backoff. |",
            "| F12 | Kalshi Fee Formula | **MEDIUM** | Taker fee modeled as `ceil(0.07*P*(1-P)*100)/100` (unverified on live demo fills). | Verify against actual Kalshi demo fill receipts (Issue #23). |",
            "| F13 | Parallel Workflow Noise | **MEDIUM** | ~59 workflow YAML files exist in `.github/workflows/`; our session adds 1 manual/PR-only CI file with zero cron. | Integration owner continues #71 consolidation. |",
            "",
        ]
    )


def _render_master_links(manifest_files: list[dict[str, Any]], meta: dict[str, Any]) -> str:
    base = f"https://github.com/{REPO_SLUG}/blob/{BRANCH_NAME}"
    lines = [
        f"# SUPREME MASTER RESEARCH LINKS — Session `{SESSION_TOKEN}`",
        "",
        "> Isolated, non-overlapping research addendum for session `arena/5d9766f0-savehumanity` (Claim Issue [#132](https://github.com/bendiggity33-byte/SaveHumanity/issues/132)).",
        "> Does NOT overwrite root `SUPREME_MASTER_RESEARCH_LINKS.md` (reserved for integration agent).",
        "",
        f"- **Repository:** https://github.com/{REPO_SLUG}",
        f"- **Branch:** `{BRANCH_NAME}` (base commit `{BASE_COMMIT[:12]}`)",
        f"- **Generated (UTC):** `{meta['generated_at_utc']}`",
        f"- **Canonical Live Dashboard (GitHub Pages):** https://bendiggity33-byte.github.io/SaveHumanity/",
        f"- **Claim Issue:** https://github.com/{REPO_SLUG}/issues/132",
        f"- **New Defect Filed (NBA Injury HTML-as-PDF):** https://github.com/{REPO_SLUG}/issues/134",
        "",
        "## Verified Official External Sources Used This Session",
        "",
        "- [NBA Official Injury Report PDF — 2026-12-26 09:00 AM ET](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_09_00AM.pdf)",
        "- [NBA Official Injury Report PDF — 2026-12-26 12:45 PM ET](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_12_45PM.pdf)",
        "- [NBA Official Injury Report PDF — 2026-12-26 04:00 PM ET](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_04_00PM.pdf)",
        "- [NWS Latest Observation — KDEN (Denver Intl Airport)](https://api.weather.gov/stations/KDEN/observations/2026-12-26T20:53:00+00:00)",
        "- [NWS Latest Observation — KNYC (Central Park)](https://api.weather.gov/stations/KNYC/observations/2026-12-26T19:51:00+00:00)",
        "- [Kalshi Demo REST API](https://external-api.demo.kalshi.co/trade-api/v2)",
        "- [Kalshi Demo WebSocket API](https://docs.kalshi.com/)",
        "",
        "## Session Artifacts (All Windows-Safe & SHA-256 Verified)",
        "",
        "| Path | Size (B) | SHA-256 (prefix) | Windows-Safe |",
        "|---|---|---|---|",
    ]
    for f in manifest_files:
        lines.append(
            f"| [`{f['path']}`]({base}/{f['path']}) | {f['size_bytes']:,} | `{f['sha256'][:16]}` | {'✓' if f['windows_safe'] else '✗'} |"
        )

    lines += [
        "",
        "## Flagged for Review",
        "",
        "- See [`reports/sh_5d9766f0/LIMITATIONS_AND_FLAGGED_REVIEW__sh5d9766f0.md`](" + f"{base}/reports/sh_5d9766f0/LIMITATIONS_AND_FLAGGED_REVIEW__sh5d9766f0.md) for all 13 verified review items (F1–F13).",
        "- Never expose `KALSHI_KEY_ID` or `KALSHI_PRIVATE_KEY` in any file, log, or link.",
        "",
    ]
    return "\n".join(lines)


def build_all(repo_root: Path | None = None) -> dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parent.parent
    # Determinism hook (defect #171): BUILD_STAMP_UTC pins the artifact
    # "Generated" stamp and the sealed-ledger ts_utc so a build is
    # byte-reproducible (tests use it; the live pipeline leaves it unset and
    # gets the wall-clock stamp as before).
    _stamp = os.environ.get("BUILD_STAMP_UTC", "").strip()
    if _stamp:
        now_utc = _stamp
    else:
        now_utc = dt.datetime.now(dt.timezone.utc).isoformat()
    meta = {
        "session_id": SESSION_ID,
        "session_token": SESSION_TOKEN,
        "branch": BRANCH_NAME,
        "base_commit": BASE_COMMIT,
        "generated_at_utc": now_utc,
    }

    # 1. Run all analysis engines (read-only against shared data/)
    injury_analysis = run_injury_analysis(root)
    microstructure = run_microstructure_analysis(root)
    fatigue = compute_nba_slate_fatigue(root)
    weather = analyze_weather_data(root)

    # Pass empirical same-game opposing-side rho sanity metric and GAME/SPREAD rho
    gs_r = microstructure["cross_market_correlations"].get("KXNBAGAME__vs__KXNBASPREAD", {}).get("pearson_r")
    parlay_copula = run_parlay_lab(empirical_rho=gs_r if isinstance(gs_r, (int, float)) and abs(gs_r) < 0.95 else None)
    audit_trades = run_trade_and_gate_audit(root)

    bundle = {
        "meta": meta,
        "injury_analysis": injury_analysis,
        "microstructure": microstructure,
        "fatigue": fatigue,
        "weather": weather,
        "parlay_copula": parlay_copula,
        "audit_trades": audit_trades,
    }

    rep_dir = root / "reports" / "sh_5d9766f0"
    doc_dir = root / "docs" / "sh_5d9766f0"
    rep_dir.mkdir(parents=True, exist_ok=True)
    doc_dir.mkdir(parents=True, exist_ok=True)

    # 2. Write JSON data bundle
    json_path = rep_dir / "research_bundle__sh5d9766f0.json"
    _write_text(json_path, json.dumps(bundle, indent=2, sort_keys=True, ensure_ascii=True))

    # 3. Write Markdown reports
    r_inj = rep_dir / "INJURY_PDF_AUDIT_AND_TRANSITIONS__sh5d9766f0.md"
    r_ms = rep_dir / "TIME_PRICE_MICROSTRUCTURE_REPORT__sh5d9766f0.md"
    r_wp = rep_dir / "WEATHER_METAR_AND_PARLAY_COPULA__sh5d9766f0.md"
    r_tr = rep_dir / "TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh5d9766f0.md"
    r_lim = rep_dir / "LIMITATIONS_AND_FLAGGED_REVIEW__sh5d9766f0.md"

    _write_text(r_inj, _render_injury_report(injury_analysis, meta))
    _write_text(r_ms, _render_microstructure_report(microstructure, meta))
    _write_text(r_wp, _render_weather_parlay_report(weather, parlay_copula, fatigue, meta))
    _write_text(r_tr, _render_trade_analysis_report(audit_trades, meta))
    _write_text(r_lim, _render_limitations_report(injury_analysis, audit_trades, weather, meta))

    # 4. Write dual-surface interactive HTML dashboard
    dash_path = doc_dir / "index.html"
    _write_text(dash_path, build_dashboard_html(bundle))

    # 5. Collect all session artifacts for manifest + tamper-evident hash-chain ledger
    artifact_paths = sorted(
        list((root / "sh_5d9766f0").rglob("*"))
        + list(rep_dir.glob("*"))
        + list(doc_dir.glob("*"))
    )
    ledger_path = rep_dir / "ledger__sh5d9766f0.jsonl"
    manifest_path = rep_dir / "manifest__sh5d9766f0.json"
    master_links_path = root / "SUPREME_MASTER_RESEARCH_LINKS__sh5d9766f0.md"

    manifest_files: list[dict[str, Any]] = []
    ledger = HashChainLedger(ledger_path)
    for p in artifact_paths:
        if not p.is_file() or "__pycache__" in p.parts or p.name in (ledger_path.name, manifest_path.name):
            continue
        rel = p.relative_to(root).as_posix()
        wcheck = validate_windows_path(rel)
        digest = sha256_file(p)
        entry = {
            "path": rel,
            "size_bytes": p.stat().st_size,
            "sha256": digest,
            "windows_safe": wcheck["valid"],
            "windows_issues": wcheck["issues"],
        }
        manifest_files.append(entry)
        ledger.append("ARTIFACT_SEALED", now_utc, entry)

    # Seal key quantitative findings into the tamper-evident ledger too
    ledger.append(
        "FINDING_SEALED",
        now_utc,
        {
            "id": "ISSUE_134_HTML_AS_PDF",
            "archived_pdfs_checked": injury_analysis["archived_audit"]["archived_pdf_files_checked"],
            "real_pdfs": injury_analysis["archived_audit"]["magic_byte_breakdown"].get("REAL_PDF", 0),
            "unique_ak_static_urls_recovered": injury_analysis["archived_audit"]["unique_real_pdf_urls_discovered"],
            "live_two_sided_pct": microstructure["book_health"]["live_two_sided_pct"],
            "true_live_jumps_ge_10": microstructure["true_live_jumps_ge_10_count"],
            "kden_metar_temp_recovered_c": next(
                (w["metar_temp_c"] for w in weather["fresh_observations"] if w["station_id"] == "KDEN"), None
            ),
        },
    )
    ledger_sha = ledger.write()
    ledger_verify = HashChainLedger.verify_file(ledger_path)

    manifest = {
        "meta": meta,
        "artifact_count": len(manifest_files),
        "all_windows_safe": all(f["windows_safe"] for f in manifest_files),
        "ledger_path": ledger_path.relative_to(root).as_posix(),
        "ledger_sha256": ledger_sha,
        "ledger_verification": ledger_verify,
        "files": manifest_files,
    }
    _write_text(manifest_path, json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True))

    # Write master links doc referencing all verified files
    all_for_links = manifest_files + [
        {
            "path": ledger_path.relative_to(root).as_posix(),
            "size_bytes": ledger_path.stat().st_size,
            "sha256": ledger_sha,
            "windows_safe": validate_windows_path(ledger_path.relative_to(root).as_posix())["valid"],
        },
        {
            "path": manifest_path.relative_to(root).as_posix(),
            "size_bytes": manifest_path.stat().st_size,
            "sha256": sha256_file(manifest_path),
            "windows_safe": validate_windows_path(manifest_path.relative_to(root).as_posix())["valid"],
        },
    ]
    _write_text(master_links_path, _render_master_links(all_for_links, meta))

    return {
        "bundle_path": str(json_path),
        "dashboard_path": str(dash_path),
        "manifest_path": str(manifest_path),
        "ledger_verify": ledger_verify,
        "artifact_count": len(manifest_files),
        "all_windows_safe": manifest["all_windows_safe"],
        "highlights": {
            "archived_pdfs_real": injury_analysis["archived_audit"]["magic_byte_breakdown"].get("REAL_PDF", 0),
            "archived_pdfs_total": injury_analysis["archived_audit"]["archived_pdf_files_checked"],
            "real_pdf_urls_recovered": injury_analysis["archived_audit"]["unique_real_pdf_urls_discovered"],
            "live_two_sided_ticks": microstructure["book_health"]["live_two_sided"],
            "live_two_sided_pct": microstructure["book_health"]["live_two_sided_pct"],
            "true_jumps_ge_10": microstructure["true_live_jumps_ge_10_count"],
            "real_closed_trades": audit_trades["trades_audit"]["real_closed_count"],
            "real_resting_trades": audit_trades["trades_audit"]["real_resting_count"],
            "real_closed_pnl_usd": audit_trades["trades_audit"]["real_closed_pnl_usd"],
            "net_injury_transitions": injury_analysis["net_morning_to_afternoon_diff"]["transition_count"],
            "kden_recovered_temp_c": next(
                (w["metar_temp_c"] for w in weather["fresh_observations"] if w["station_id"] == "KDEN"), None
            ),
        },
    }


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, indent=2))
