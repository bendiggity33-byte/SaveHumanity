# SaveHumanity — Trade Analysis, Gate Audit & Strategy Report

- **Session ID:** `sh_f100c565`
- **Generated (UTC):** `2026-12-28T00:30:57Z`
- **Source Database:** `data/savehumanity.db` (read-only snapshot)
- **Payload JSON:** `data/sh_f100c565_analysis_payload.json` (SHA-256 prefix: `b9d2bf03a294200f`)
- **Trading Mode:** Kalshi DEMO only (no real-money orders)

## 1. Executive Summary

| Metric | Value |
|---|---:|
| Tracked Kalshi markets | 26,227 |
| Recorded price ticks | 35,217 |
| Recorded price moves (total / ≥$0.10) | 4,231 / 4,231 |
| Signals evaluated | 193 |
| Validation gate evaluations (10/signal) | 1,930 |
| Simulations recorded | 52 |
| Demo trades logged | 10 |
| Weather events / forecast revisions | 6 / 18 |
| Ledger entries / chain breaks | 640 / 0 |

## 2. Market Universe Ranking by Category

| Rank | Category | Markets | With Volume | Avg YES Mid (USD) | Total Volume |
|---:|---|---:|---:|---:|---:|
| 1 | `Other` | 10,686 | 1,704 | $0.184 | 211,436 |
| 2 | `NBA` | 9,796 | 451 | $0.133 | 4,670,756 |
| 3 | `NFL` | 4,569 | 190 | $0.052 | 23,085,463 |
| 4 | `NCAA Football` | 368 | 38 | $0.118 | 10,155,138 |
| 5 | `NCAA Men's Basketball` | 333 | 3 | $0.055 | 1,297,331 |
| 6 | `Crypto` | 255 | 0 | $0.000 | 0 |
| 7 | `Weather` | 120 | 0 | $0.000 | 0 |
| 8 | `NCAA Women's Basketball` | 100 | 1 | $0.020 | 46 |

## 3. Validation Gate Selectivity Ranking (Lowest Pass Rate = Strictest)

| Rank | Gate Name | Evaluations | Passed | Failed | Pass Rate |
|---:|---|---:|---:|---:|---:|
| 1 | `RISK_LIMITS` | 193 | 42 | 151 | 21.8% |
| 2 | `EDGE_EV` | 193 | 59 | 134 | 30.6% |
| 3 | `PROVENANCE` | 193 | 89 | 104 | 46.1% |
| 4 | `LIQUIDITY` | 193 | 91 | 102 | 47.1% |
| 5 | `AGREEMENT` | 193 | 130 | 63 | 67.4% |
| 6 | `EDGE_VS_MARKET` | 89 | 67 | 22 | 75.3% |
| 7 | `FRESHNESS` | 193 | 170 | 23 | 88.1% |
| 8 | `CONCENTRATION` | 193 | 193 | 0 | 100.0% |
| 9 | `EVENT_INTEGRITY` | 89 | 89 | 0 | 100.0% |
| 10 | `INJURY_RISK` | 104 | 104 | 0 | 100.0% |
| 11 | `LUCK_BAND` | 104 | 104 | 0 | 100.0% |
| 12 | `SAMPLE_MC` | 193 | 193 | 0 | 100.0% |

### Gate Threshold Sensitivity Sweep (Up to 75% Rule Check)

| Pass Threshold | Eligible Signals | % of All Signals |
|---:|---:|---:|
| ≥ 50% | 193 | 100.0% |
| ≥ 60% | 185 | 95.8% |
| ≥ 70% | 123 | 63.7% |
| ≥ 75% | 49 | 25.4% |
| ≥ 80% | 49 | 25.4% |
| ≥ 90% | 8 | 4.2% |
| ≥ 100% | 1 | 0.5% |

## 4. Signals & Standardized 1-Unit Confidence Staking

- **Decisions:** `{'REJECT': 181, 'BET': 12}`
- **Strategies:** `{'SH-STRAT-001-fullgame-dual-estimator': 24, 'SH-STRAT-002-player-prop-edge-z': 24, 'SH-STRAT-001-fullgame-dual-estimator-v2': 28, 'SH-STRAT-002-player-prop-edge-z-v2': 28, 'SH-STRAT-005-market-slate-neutral-fullgame-v1': 89}`
- **EV per contract:** mean `-0.0538`, median `-0.0236`
- **Units per signal:** mean `0.3951`, median `0.0`
- **Two-estimator |disagreement|:** mean `0.1838`, median `0.1358`
- **Injury win-prob |swing|:** mean `0.0203`, max `0.0812`

## 5. Demo Trades Audit

- **Status breakdown:** `{'closed': 2, 'resting': 8}`
- **Source breakdown:** `{'kalshi_demo': 10}`

| ID | Ticker | Side | Contracts | Price (USD) | Units | Strategy | Status | Outcome | PnL (USD) | Source |
|---:|---|---|---:|---:|---:|---|---|---|---:|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 125 | $0.02 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `closed` | `open` | $-1.25 | `kalshi_demo` |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 6 | $0.39 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `closed` | `open` | $0.66 | `kalshi_demo` |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 6 | $0.36 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 10 | $0.25 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 6 | $0.37 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 8 | $0.29 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 7 | $0.35 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | 9 | $0.27 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8 | $0.29 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 11 | $0.21 | 0.25 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | `resting` | `open` | — | `kalshi_demo` |

## 6. Price Jumps (≥ $0.10) & Time-Price Microstructure

- **Price ticks:** 35,217 across 26,228 distinct tickers
- **Time window (UTC):** `1798247713.7675705` → `1798320002.1352`
- **Seconds to close range:** `-14674.224504470825` → `22088678.248260975`
- **Moves ≥ $0.10:** 4,231 (news status: `{'NO_NEWS_FOUND': 3793, 'NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable': 387, 'NEWS_FETCH_FAILED: HTTP Error 429: Too Many Requests': 27, 'LINKED': 21, 'PENDING_NEWS_LOOKUP': 3}`)

| Ticker | Timestamp | From | To | Move (USD) | News Status |
|---|---|---:|---:|---:|---|
| `KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45` | `1798242271.0185595` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNBATOTAL-26DEC25PHILAL-208` | `1798243173.9639394` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1` | `1798243173.944116` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNFLRRYDS-26DEC25BUFDEN-BUFJCOOK4-75` | `1798243173.9563541` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1` | `1798248883.814558` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-2` | `1798250974.1344354` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-3` | `1798251821.7883728` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-56` | `1798251822.1134374` | $0.000 | $0.995 | +0.995 | `NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable` |
| `KXNFLRECYDS-26DEC25LARSEA-LARKWILLIAMS23-5` | `1798253815.3927875` | $0.000 | $0.995 | +0.995 | `NO_NEWS_FOUND` |
| `KXNBATOTAL-26DEC25PHILAL-208` | `1798243352.8154824` | $0.000 | $0.990 | +0.990 | `NO_NEWS_FOUND` |

## 7. Weather Forecast Revisions Summary

| Ticker | Revisions | Min Forecast | Max Forecast | Spread |
|---|---:|---:|---:|---:|
| `KXHIGH-SEED-DEMO` | 18 | 58.5 | 61.0 | 2.5 |

## 8. Tamper-Evident Ledger Integrity

- **Total entries:** 640
- **Broken `prev_hash` links:** 0
- **Entries by kind:** `{'preregistration': 322, 'pick': 193, 'parlay_candidate': 39, 'pipeline_run': 13, 'auth_check': 21, 'exit_evaluation': 7, 'collect_run': 33, 'demo_order': 10, 'exit': 2}`

## 9. High-Priority Questions to Increase Performance

1. Which of the 10 validation gates contribute true out-of-sample lift versus merely reducing trade volume?
2. How does tightening the two-estimator disagreement band affect Brier score and log-loss relative to the market-anchored closing line?
3. In weather markets, how quickly do contract prices re-price after NWS forecast revisions exceeding 2°F?
4. For ≥$0.10 intraday jumps, what fraction are mean-reverting liquidity vacuums vs. persistent news repricing?
5. When can `market_resolutions` and `settlements` be backfilled from verified official finals so realized ROI replaces open/synthetic PnL?
6. Should non-NBA sports (NFL, NCAAF, MBB, WBB) use sport-specific dispersion priors before scaling unit sizes above 0.5u?

## 10. Limitations & Flagged for Review

- `settlements`, `market_resolutions`, `weather_actuals`, and `injury_diffs` tables currently have `0` rows in `data/savehumanity.db`.
- Live Kalshi demo POST execution requires owner-configured `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets in GitHub Actions.
- Sandbox Python environment has stdlib only (no `pytest`/`numpy`/`pandas`); this audit script was deliberately written in pure Python 3.11 stdlib.
- All active parallel agent claims (`#188`, `#182`, `#134`, `#102`) were respected and left untouched.
