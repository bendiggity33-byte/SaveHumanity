# STRATEGY BENCHMARK & VALIDATION-GATE SWEEP — 2026-12-28T06:56:22.116601+00:00

**Session:** `sh_b5c12721` · **Mode:** Read-only Kalshi DEMO analytics · **DB:** `data/savehumanity.db`

## Executive Summary

- **Signals evaluated:** 193 (89 non-synthetic, 104 synthetic/seed)
- **Kalshi markets indexed:** 33,472
- **Large price moves (`price_moves`) analyzed:** 4,242
- **Demo trades in DB:** 10 (closed w/ PnL: 2, cumulative PnL: $-0.59, max drawdown: $1.25)

## Frozen Strategy Leaderboard (Expected EV Proxy)

> Note: Ranked by EV Sharpe proxy (`mean_ev / std_ev`) on pre-registered signal evaluations; realized settlement ROI requires >=20 closed trades.

| Rank | Strategy | Rule | Accepted | % of Signals | Mean EV ($) | Std EV ($) | EV Sharpe Proxy | Mean |Edge| | Cum. EV ($) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `S06_edge_and_agreement` | EDGE_EV + AGREEMENT gates passed | 27 | 14.0% | 0.1702 | 0.0767 | 2.218 | 0.1881 | 4.596 |
| 2 | `S10_real_only_8of10` | Non-synthetic + >=8/10 + EV > $0.00 | 17 | 8.8% | 0.0957 | 0.0479 | 1.998 | 0.1291 | 1.627 |
| 3 | `S09_fresh_edge_ev05` | FRESHNESS + EDGE_EV + EV >= $0.05 | 48 | 24.9% | 0.1307 | 0.0750 | 1.741 | 0.1537 | 6.272 |
| 4 | `S05_edge_ev_pos` | EDGE_EV gate passed and EV > $0.00 | 59 | 30.6% | 0.1195 | 0.0759 | 1.576 | 0.1426 | 7.052 |
| 5 | `S02_high_conv_9of10` | >=9/10 validation gates passed | 8 | 4.1% | 0.0989 | 0.0646 | 1.531 | 0.1322 | 0.791 |
| 6 | `S08_liq_risk_ev04` | LIQUIDITY + RISK_LIMITS + EV >= $0.04 | 17 | 8.8% | 0.0743 | 0.0488 | 1.524 | 0.0987 | 1.264 |
| 7 | `S03_standard_8of10` | >=8/10 validation gates passed | 49 | 25.4% | 0.0958 | 0.0955 | 1.003 | 0.1282 | 4.692 |
| 8 | `S07_provenance_8of10` | PROVENANCE + >=8/10 gates passed | 24 | 12.4% | 0.0491 | 0.0845 | 0.582 | 0.0972 | 1.180 |
| 9 | `S04_relaxed_7of10` | >=7/10 validation gates passed | 123 | 63.7% | 0.0230 | 0.1121 | 0.205 | 0.0863 | 2.829 |
| 10 | `S01_all_10_gates` | All 10/10 validation gates passed | 1 | 0.5% | 0.0353 | — | — | 0.0622 | 0.035 |

## Validation-Gate Count Sweep (1/10 to 10/10)

| Min Gates | Signals Accepted | % of Total | Mean EV ($) | Positive-EV Share | Original EXECUTEs |
|---:|---:|---:|---:|---:|---:|
| 1/10 | 193 | 100.0% | -0.0538 | 40.4% | 0 |
| 2/10 | 193 | 100.0% | -0.0538 | 40.4% | 0 |
| 3/10 | 193 | 100.0% | -0.0538 | 40.4% | 0 |
| 4/10 | 193 | 100.0% | -0.0538 | 40.4% | 0 |
| 5/10 | 193 | 100.0% | -0.0538 | 40.4% | 0 |
| 6/10 | 185 | 95.8% | -0.0491 | 42.2% | 0 |
| 7/10 | 123 | 63.7% | 0.0230 | 53.7% | 0 |
| 8/10 | 49 | 25.4% | 0.0958 | 85.7% | 0 |
| 9/10 | 8 | 4.2% | 0.0989 | 100.0% | 0 |
| 10/10 | 1 | 0.5% | 0.0353 | 100.0% | 0 |

## Gate-by-Gate Pass Rates & Ablation Signal

| Gate | Pass | Fail | Pass Rate | Mean EV (Pass) | Mean EV (Fail) |
|---|---:|---:|---:|---:|---:|
| `RISK_LIMITS` | 42 | 151 | 21.8% | 0.1232 | -0.1030 |
| `EDGE_EV` | 59 | 134 | 30.6% | 0.1195 | -0.1301 |
| `PROVENANCE` | 89 | 104 | 46.1% | -0.0364 | -0.0687 |
| `LIQUIDITY` | 91 | 102 | 47.1% | -0.0175 | -0.0862 |
| `AGREEMENT` | 130 | 63 | 67.4% | -0.0710 | -0.0184 |
| `EDGE_VS_MARKET` | 67 | 22 | 75.3% | -0.0416 | -0.0205 |
| `FRESHNESS` | 170 | 23 | 88.1% | -0.0573 | -0.0283 |
| `CONCENTRATION` | 193 | 0 | 100.0% | -0.0538 | — |
| `EVENT_INTEGRITY` | 89 | 0 | 100.0% | -0.0364 | — |
| `INJURY_RISK` | 104 | 0 | 100.0% | -0.0687 | — |
| `LUCK_BAND` | 104 | 0 | 100.0% | -0.0687 | — |
| `SAMPLE_MC` | 193 | 0 | 100.0% | -0.0538 | — |

## Kalshi Market Universe Breakdown

| Category | Markets | % Share | With Volume | With Open Interest | Linked to Game |
|---|---:|---:|---:|---:|---:|
| NBA | 13,107 | 39.16% | 526 | 523 | 3,362 |
| Other | 11,500 | 34.36% | 1,705 | 1,705 | 0 |
| NFL | 5,529 | 16.52% | 201 | 197 | 1 |
| NCAA Men's Basketball | 664 | 1.98% | 13 | 13 | 1 |
| NCAA Football | 633 | 1.89% | 39 | 39 | 0 |
| NCAA Women's Basketball | 631 | 1.89% | 1 | 0 | 0 |
| NHL | 422 | 1.26% | 0 | 0 | 0 |
| Crypto | 355 | 1.06% | 0 | 0 | 0 |
| Esports | 271 | 0.81% | 0 | 0 | 0 |
| Weather | 120 | 0.36% | 0 | 0 | 0 |
| Baseball | 63 | 0.19% | 0 | 0 | 0 |
| Soccer | 51 | 0.15% | 0 | 0 | 0 |
| Intl Hockey | 50 | 0.15% | 0 | 0 | 0 |
| Intl Basketball | 45 | 0.13% | 0 | 0 | 0 |
| Cricket | 18 | 0.05% | 0 | 0 | 0 |
| Mentions | 8 | 0.02% | 0 | 0 | 0 |
| Culture | 3 | 0.01% | 0 | 0 | 0 |
| Perps/Futures | 2 | 0.01% | 2 | 2 | 0 |

## Time-Price & >=$0.10 Jump Analysis

- **Total logged moves:** 4,242 (up: 3,682 / 86.8%, down: 560)
- **Magnitude thresholds:** >=$0.10: 4,242 · >=$0.25: 3,545 · >=$0.40: 3,018
- **Mean |move|:** $0.4403 · **Max |move|:** $0.9950
- **News attribution:** {"NO_NEWS_FOUND": 3804, "NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable": 387, "NEWS_FETCH_FAILED: HTTP Error 429: Too Many Requests": 27, "LINKED": 21, "PENDING_NEWS_LOOKUP": 3}

## Suggestions & Improvements

1. **Close the settlement feedback loop first:** Run the Kalshi demo settlement sweep on resting/past-game orders so realized ROI replaces EV-proxy rankings.
2. **Re-examine lowest-pass-rate gates (`PROVENANCE`, `AGREEMENT`, `RISK_LIMITS`):** Compare out-of-sample PnL of `S03_standard_8of10` vs `S06_edge_and_agreement` once >=20 trades settle.
3. **Expand news attribution for >=$0.10 moves:** Most logged moves carry `NO_NEWS_FOUND`; add timestamped injury/lineup and weather-revision lookups to distinguish information jumps from illiquid quote noise.
4. **Increase game-to-market linkage across categories:** Use series-prefix linkers to connect more of the 33,472 indexed markets to official schedules and settlement sources.

## Flagged for Review

- Sandbox egress is restricted to package/GitHub hosts; live Kalshi demo API calls and ESPN fetches must run in GitHub Actions with `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets.
- Realized demo sample size is currently small (`n<20`); treat strategy leaderboard rankings as directional research checkpoints only.
