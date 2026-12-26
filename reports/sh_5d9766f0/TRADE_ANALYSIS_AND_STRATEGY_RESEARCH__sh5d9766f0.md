# TRADE ANALYSIS & STRATEGY RESEARCH (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T21:35:51.675244+00:00`
- **Mode:** Kalshi DEMO exclusively — never real money. Read-only audit of canonical `data/savehumanity.db` and `data/LEDGER.jsonl`.

## 1. Real vs Resting vs Synthetic Trade Separation

| Bucket | Count | Win Rate (Wilson 95% CI) | Cost USD | Realized PnL USD | ROI |
|---|---|---|---|---|---|
| **REAL_DEMO_CLOSED** | 2 | 50.0% [9.4–90.5%] | $4.84 | **$-0.59** | -12.19% |
| REAL_DEMO_RESTING | 8 | Pending | — | — | — |
| SYNTHETIC_EXCLUDED (DB) | 0 | Excluded | Excluded | Excluded | Excluded |
| SYNTHETIC_EXCLUDED (`LEDGER.jsonl`) | 6 | Excluded | Excluded | Excluded | Excluded |

### Detailed Demo Trades (Closed & Resting)

| ID | Ticker | Status | Contracts | Price USD | Units | PnL USD | Placed UTC | Settled UTC | Entry Reason |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | closed | 125 | $0.02 | 0.25 | -1.25 | `2026-12-26T00:45:21` | `2026-12-26T00:45:30` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0 |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | closed | 6 | $0.39 | 0.25 | 0.66 | `2026-12-26T00:45:21` | `2026-12-26T21:18:37` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0 |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | resting | 6 | $0.36 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0 |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | resting | 10 | $0.25 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0 |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | resting | 6 | $0.37 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0 |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | resting | 8 | $0.29 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0 |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | resting | 7 | $0.35 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0 |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | resting | 9 | $0.27 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0 |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | resting | 8 | $0.29 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0 |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | resting | 11 | $0.21 | 0.25 | None | `2026-12-26T00:45:21` | `` | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0 |

## 2. Strategy Rankings (Wilson 95% Confidence Intervals)

| Strategy | Signals | Bets | Rejects | Bet Rate (95% CI) | Avg Gate Pass | Avg EV/ct | Med Price |
|---|---|---|---|---|---|---|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 12 | 77 | 13.5% [7.9–22.1%] | 71.3% | $-0.0364 | $0.5200 |
| `SH-STRAT-001-fullgame-dual-estimator` | 24 | 0 | 24 | 0.0% [0.0–13.8%] | 70.0% | $-0.0109 | $0.6100 |
| `SH-STRAT-002-player-prop-edge-z` | 24 | 0 | 24 | 0.0% [0.0–13.8%] | 70.0% | $-0.1265 | $0.5100 |
| `SH-STRAT-002-player-prop-edge-z-v2` | 28 | 0 | 28 | 0.0% [0.0–12.1%] | 66.4% | $-0.1265 | $0.5100 |
| `SH-STRAT-001-fullgame-dual-estimator-v2` | 28 | 0 | 28 | 0.0% [0.0–12.1%] | 62.1% | $-0.0109 | $0.6100 |

## 3. Validation Gate Pass-Rate Audit (1,930 rows, 193 signals)

| Gate Name | Passed | Failed | Total | Pass Rate | Wilson 95% CI |
|---|---|---|---|---|---|
| `RISK_LIMITS` | 42 | 151 | 193 | **21.8%** | [16.5–28.1%] |
| `EDGE_EV` | 59 | 134 | 193 | **30.6%** | [24.5–37.4%] |
| `PROVENANCE` | 89 | 104 | 193 | **46.1%** | [39.2–53.1%] |
| `LIQUIDITY` | 91 | 102 | 193 | **47.2%** | [40.2–54.2%] |
| `AGREEMENT` | 130 | 63 | 193 | **67.4%** | [60.5–73.6%] |
| `EDGE_VS_MARKET` | 67 | 22 | 89 | **75.3%** | [65.4–83.1%] |
| `FRESHNESS` | 170 | 23 | 193 | **88.1%** | [82.8–91.9%] |
| `CONCENTRATION` | 193 | 0 | 193 | **100.0%** | [98.0–100.0%] |
| `INJURY_RISK` | 104 | 0 | 104 | **100.0%** | [96.4–100.0%] |
| `LUCK_BAND` | 104 | 0 | 104 | **100.0%** | [96.4–100.0%] |
| `SAMPLE_MC` | 193 | 0 | 193 | **100.0%** | [98.0–100.0%] |
| `EVENT_INTEGRITY` | 89 | 0 | 89 | **100.0%** | [95.9–100.0%] |

### Forensic Signal-Selection & Gate Independence Findings

- **Underdog Selection Bias (`SH-STRAT-005`):** **12 / 12** BET signals (100%) are underdogs priced below `$0.50` (range `$0.02`–`$0.41`, mean `$0.29`). Neutral-venue shrinkage toward 0.50 mechanically inflates apparent underdog EV.
- **`RISK_LIMITS` Double-Counting:** **151 / 151** (`100.0%`) of `RISK_LIMITS` failures have `units=0` in their detail — meaning `RISK_LIMITS` is largely echoing upstream `EDGE_EV` rejections rather than measuring independent portfolio risk!

### Taxonomy Inconsistency Detected: **2 distinct 10-gate sets** in `validation_gates`

- **104 signals**: `AGREEMENT, CONCENTRATION, EDGE_EV, FRESHNESS, INJURY_RISK, LIQUIDITY, LUCK_BAND, PROVENANCE, RISK_LIMITS, SAMPLE_MC`
- **89 signals**: `AGREEMENT, CONCENTRATION, EDGE_EV, EDGE_VS_MARKET, EVENT_INTEGRITY, FRESHNESS, LIQUIDITY, PROVENANCE, RISK_LIMITS, SAMPLE_MC`

## 4. `data/LEDGER.jsonl` Order Execution & Auth Audit

- Event counts: `{'DATA_FETCH': 4754, 'PICK_PUBLISHED': 970, 'EVALUATION': 970, 'ORDER_ATTEMPT': 344, 'AUTH_CHECK': 37, 'FINDING': 34, 'PICK_SETTLED': 7, 'STRATEGY_PREREGISTERED': 4}`
- `ORDER_ATTEMPT` statuses: `{'DUPLICATE_PREVENTED': 224, 'DRY_RUN': 100, 'FAILED_LOGGED': 13, 'SENT': 7}`
- `ORDER_ATTEMPT` failure breakdown: `{'HTTP_403_GEO_RESTRICTION_WASHINGTON': 9, 'HTTP_400_INVALID_PRICE_TICK': 4}`
- `AUTH_CHECK`: ok=36, fail=1
- Latest read-only auth check JSON: `{'ts_utc': '2026-12-26T21:19:25Z', 'secrets_present': 'true', 'authenticated': True, 'error': '', 'exchange_status_ok': True, 'commit_ref': 'c3e35c7ab4f96bfbdbf559fbac5f2ac5d7b1a257'}`

## 5. High-Leverage Questions to Significantly Improve Performance

1. Should `RISK_LIMITS` (21.8% pass rate) distinguish correlated event exposure from duplicate resting orders?
2. How much realized ROI improves when penny contracts (`price < $0.05`, e.g. trade #1) are blocked unconditionally?
3. Does fixing the NBA injury PDF collector (#134) produce measurable lead-time edge over Kalshi `KXNBAGAME` mids?
4. Should non-sports Kalshi series (`KXRAINSHARD2`, `KXDIESELD`, `KXAAAGASD`, `KXAPRPOTUS`) be prioritized in Washington-geo-restricted Actions runners (#110)?
5. How do out-of-sample Brier/log-loss weights evolve once n ≥ 100 and n ≥ 250 real official finals settle?
6. Can live-book-only jump alerts (filtering 75.3% boundary artifacts) predict short-horizon mean-reversion vs momentum?
7. What exact empirical player-pair `ρ` values hold for 9-of-10 parlays across NBA teammates vs opponents?
