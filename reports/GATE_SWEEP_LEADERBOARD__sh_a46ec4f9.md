# TRADE ANALYSIS & STRATEGY RESEARCH — Validation-Gate Sweep & Leaderboard (`sh_a46ec4f9`)

- **Generated (UTC):** `2026-12-28T06:57:12.818877+00:00`
- **Branch:** `arena/a46ec4f9-savehumanity`
- **Source DB:** `data/savehumanity.db` (strictly read-only, demo-only)
- **Gate Sweep Configurations Tested:** **250** (10 gate counts × 5 hard-gate sets × 5 EV thresholds)

## 1. Verified Dataset Snapshot

| Table | Rows |
|---|---:|
| `markets` | 33,472 |
| `price_ticks` | 36,181 |
| `price_moves` | 4,242 |
| `signals` | 193 |
| `validation_gates` | 1,930 |
| `simulations` | 52 |
| `trades` | 10 |
| `ledger` | 704 |
| `games` | 30 |
| `team_stats` | 42 |
| `players` | 60 |
| `injuries` | 20 |
| `weather_events` | 6 |
| `weather_revisions` | 18 |

## 2. Strategy Leaderboard

| Strategy | Signals | Accepted | Accept Rate (95% Wilson CI) | Avg Gates | Mean EV | EV t-stat | Closed Trades | Realized PnL | Realized ROI | Max DD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SH-STRAT-001-fullgame-dual-estimator-v2` | 28 | 0 | 0.0% ([0.0%, 12.1%]) | 6.21 | $-0.0109 | -1.25 | 0 | $0.00 | 0.0% | $0.00 |
| `SH-STRAT-001-fullgame-dual-estimator` | 24 | 0 | 0.0% ([0.0%, 13.8%]) | 7.00 | $-0.0109 | -1.16 | 0 | $0.00 | 0.0% | $0.00 |
| `SH-STRAT-002-player-prop-edge-z-v2` | 28 | 0 | 0.0% ([0.0%, 12.1%]) | 6.64 | $-0.1265 | -2.09 | 0 | $0.00 | 0.0% | $0.00 |
| `SH-STRAT-002-player-prop-edge-z` | 24 | 0 | 0.0% ([0.0%, 13.8%]) | 7.00 | $-0.1265 | -1.93 | 0 | $0.00 | 0.0% | $0.00 |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 12 | 13.5% ([7.9%, 22.1%]) | 7.13 | $-0.0364 | -3.92 | 2 | $-0.59 | -12.2% | $1.25 |

## 3. Individual Validation-Gate Pass Rates (Bottlenecks First)

| Gate | Pass | Fail | Total | Pass Rate | 95% Wilson CI |
|---|---:|---:|---:|---:|---:|
| `RISK_LIMITS` | 42 | 151 | 193 | 21.8% | [16.5%, 28.1%] |
| `EDGE_EV` | 59 | 134 | 193 | 30.6% | [24.5%, 37.4%] |
| `PROVENANCE` | 89 | 104 | 193 | 46.1% | [39.2%, 53.1%] |
| `LIQUIDITY` | 91 | 102 | 193 | 47.1% | [40.2%, 54.2%] |
| `AGREEMENT` | 130 | 63 | 193 | 67.4% | [60.5%, 73.6%] |
| `EDGE_VS_MARKET` | 67 | 22 | 89 | 75.3% | [65.4%, 83.1%] |
| `FRESHNESS` | 170 | 23 | 193 | 88.1% | [82.8%, 91.9%] |
| `CONCENTRATION` | 193 | 0 | 193 | 100.0% | [98.0%, 100.0%] |
| `EVENT_INTEGRITY` | 89 | 0 | 89 | 100.0% | [95.9%, 100.0%] |
| `INJURY_RISK` | 104 | 0 | 104 | 100.0% | [96.4%, 100.0%] |
| `LUCK_BAND` | 104 | 0 | 104 | 100.0% | [96.4%, 100.0%] |
| `SAMPLE_MC` | 193 | 0 | 193 | 100.0% | [98.0%, 100.0%] |

## 4. Gate-Count Sweep (`hard_gates=none`, `ev_min=$0.00`)

| Min Gates | Signals | % of All | Mean EV | Std EV | EV t-stat | Mean Price |
|---:|---:|---:|---:|---:|---:|---:|
| ≥1/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥2/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥3/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥4/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥5/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥6/10 | 78 | 40.4% | $0.0919 | $0.0821 | 9.89 | $0.4688 |
| ≥7/10 | 66 | 34.2% | $0.1057 | $0.0815 | 10.53 | $0.4523 |
| ≥8/10 | 42 | 21.8% | $0.1224 | $0.0746 | 10.63 | $0.4152 |
| ≥9/10 | 8 | 4.2% | $0.0989 | $0.0646 | 4.33 | $0.2863 |
| ≥10/10 | 1 | 0.5% | $0.0353 | $0.0000 | 0.00 | $0.4100 |

## 5. Top Positive-EV Gate Configurations (`n >= 5`)

| Min Gates | Hard Gates | EV Min | Count | Mean EV | EV t-stat | Mean Price |
|---:|---|---:|---:|---:|---:|---:|
| ≥1/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥2/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥3/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥4/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥5/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥6/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥7/10 | `none` | $0.15 | 14 | $0.2467 | 438.34 | $0.4750 |
| ≥8/10 | `none` | $0.15 | 10 | $0.2465 | 312.82 | $0.4610 |
| ≥1/10 | `none` | $0.10 | 33 | $0.1676 | 13.82 | $0.4515 |
| ≥2/10 | `none` | $0.10 | 33 | $0.1676 | 13.82 | $0.4515 |
| ≥3/10 | `none` | $0.10 | 33 | $0.1676 | 13.82 | $0.4515 |
| ≥4/10 | `none` | $0.10 | 33 | $0.1676 | 13.82 | $0.4515 |

## 6. Simulation & Price-Movement Diagnostics

- **Simulations:** 52 total | mean estimator disagreement **0.1838** (median 0.1358, max 0.3857) | **50.0%** exceed 0.15 disagreement | mean injury swing **0.0203** (max 0.0812).
- **Large Price Moves (≥$0.10):** **4,242** events | avg |Δ| **$0.4403** | max |Δ| **$0.9950** | 3,682 up / 560 down.

### Market Universe by Category

| Category | Markets | Linked to Game |
|---|---:|---:|
| NBA | 13,107 | 3,362 |
| Other | 11,500 | 0 |
| NFL | 5,529 | 1 |
| NCAA Men's Basketball | 664 | 1 |
| NCAA Football | 633 | 0 |
| NCAA Women's Basketball | 631 | 0 |
| NHL | 422 | 0 |
| Crypto | 355 | 0 |
| Esports | 271 | 0 |
| Weather | 120 | 0 |
| Baseball | 63 | 0 |
| Soccer | 51 | 0 |
| Intl Hockey | 50 | 0 |
| Intl Basketball | 45 | 0 |
| Cricket | 18 | 0 |

## 7. SUGGESTIONS & IMPROVEMENTS

1. **Settlement Sweep Priority (P0):** `settlements` table has `0` rows while closed/resting demo trades exist — prioritize wiring verified final-score settlement into the canonical cycle.
2. **Gate Bottleneck Calibration:** The lowest-pass-rate gates in Section 3 should be audited to distinguish intentional safety blocks (e.g., `PROVENANCE`) from overly rigid calibration or stale thresholds.
3. **Estimator Agreement Filtering:** With a high fraction of simulations showing estimator A/B disagreement > 0.15, enforce disagreement-aware 1-unit sizing rather than relying purely on aggregate gate count.
4. **Market-to-Game Linking:** Only a small subset of the 33,472 Kalshi demo markets are linked to canonical `game_id`s; expanding series-ticker linking will unlock wider cross-category simulation testing.
5. **Time-to-Price News Correlation:** 4,242 price moves ≥$0.10 are logged; joining these with timestamped injury PDFs and news feeds will test whether sharp moves precede or lag official disclosures.

---
*Generated deterministically by `scripts/gate_sweep_leaderboard__sh_a46ec4f9.py` (demo-only, zero real-money execution).*
