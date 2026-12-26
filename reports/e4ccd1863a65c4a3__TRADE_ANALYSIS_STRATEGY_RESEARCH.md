# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: 2026-12-26T11:58:15.357104+00:00
- Run mode: **LIVE**  (Live demo collection. Orders only if KALSHI_DEMO_LIVE=1 with credentials.)
- Ledger entries: 3672 · tip hash `7eb3c693fdaa5996…` · chain verification: **OK**
- Evaluations: 543 · trades (gate-passing): 216 · rejections: 327 · settled: 7

> **How to read this report.** Every evaluated opportunity appears below — accepted (gates passed ≥75%) and rejected — with the full gate table as reasoning. Projections (model probabilities) and Bets (gated decisions) are reported in separate sections and are never mixed. Unrealised rows are labelled; nothing here is presented as settled unless a verified final exists.

## 1. Strategy ranking (measured performance)

| Strategy | Evals | Settled | Win rate | Stake $ | PnL $ | ROI | Mean EV |
|---|---|---|---|---|---|---|---|
| SH-FULLGAME-FADE-BLEND-V1 | 189 | 7 | 0.71 | 89.25 | 38.89 | 0.436 | 0.1021 |
| SH-PROP-9OF10-V1 | 354 | 0 | n/a | 0.00 | 0.00 | n/a | 0.2074 |

## 2. Event-type ranking (measured performance)

| Event family | Evals | Settled | Win rate | PnL $ | ROI |
|---|---|---|---|---|---|
| NFL_FULL_GAME | 31 | 1 | 1.00 | 15.69 | 1.588 |
| NCAAMB_FULL_GAME | 2 | 1 | 1.00 | 21.58 | 1.458 |
| NBA_FULL_GAME | 124 | 5 | 0.60 | 1.63 | 0.025 |
| NBA_PLAYER_PROP | 354 | 0 | n/a | 0.00 | n/a |
| NCAAF_FULL_GAME | 32 | 0 | n/a | 0.00 | n/a |

## 3. Best trades (settled, ranked by ROI)

| Event | Strategy | Side | Price $ | Contracts | Model P | Outcome YES? | PnL $ | ROI |
|---|---|---|---|---|---|---|---|---|
| Chicago (SYN) @ Los Angeles (SYN) (2026-12-22, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | no | 0.38 | 26 | 0.482 | False | 15.69 | 1.588 |
| Los Angeles (SYN) @ Chicago (SYN) (2026-12-21, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.40 | 37 | 0.757 | True | 21.58 | 1.458 |
| Denver (SYN) @ Miami (SYN) (2026-12-19, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.44 | 34 | 0.554 | True | 18.45 | 1.234 |
| Miami (SYN) @ Denver (SYN) (2026-12-20, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.55 | 18 | 0.717 | True | 7.79 | 0.787 |
| New York (SYN) @ Boston (SYN) (2026-12-24, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.58 | 17 | 0.714 | True | 6.85 | 0.695 |
| Boston (SYN) @ New York (SYN) (2026-12-23, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.45 | 33 | 0.565 | False | -15.42 | -1.038 |
| NBA: Miami Heat @ Boston Celtics (2026-12-25) | SH-FULLGAME-FADE-BLEND-V1 | no | 0.01 | 3000 | 0.330 | True | -16.04 | -1.070 |

## 4. Signal strength, calibration & correlations

- Calibration: n=7, mean predicted=0.642, mean outcome=0.714, mean error=-0.072, log-loss=0.5001
- Pearson(gate pass-fraction, win) = n/a — Positive correlation = higher gate pass-fraction actually predicts wins; near-zero/negative = gates are not discriminating and must be redesigned.
- Pearson(predicted EV, realised PnL/contract) = 0.019
- Signal strength per strategy is the ROI/win-rate table above **discounted by settled n**; with small samples all rankings are provisional (see Limitations).

## 5. Every evaluation — entry reasoning, exit reasoning, rejections

Entry rule for every row: trade only if ≥75% of applicable gates pass and G10 (demo-only / no-duplicate / daily-risk) passes unconditionally. Exit rule: binary contracts are held to settlement; early exit only via a recorded counter-signal (estimator disagreement flips beyond threshold before start, or injury news invalidates the pre-registered signal) — exits are logged as new evaluations.

### 5.1 New York (SYN) @ Boston (SYN) (2026-12-24, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-SYN-BOS-HIST0`
- Model P: 0.714 · Market P: 0.580 · Edge: 0.134 · EV/contract: $0.1172 · Price: $0.58 · Units: 1.000 · Contracts: 17
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1343 | >=0.03 | Model edge +13.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1172 | >0.0 | EV/contract $+0.1172 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=True, PnL $6.8501, ROI 0.695 (fees estimated $0.2899).
- Order: DRY_RUN (client_order_id `4b477b39-96e8-5ac0-88e1-4b75d618b4fd`)

### 5.2 Boston (SYN) @ New York (SYN) (2026-12-23, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-SYN-LAL-HIST1`
- Model P: 0.565 · Market P: 0.450 · Edge: 0.115 · EV/contract: $0.0977 · Price: $0.45 · Units: 1.500 · Contracts: 33
- Estimator disagreement (headline confidence): 0.005 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.115 | >=0.03 | Model edge +11.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0977 | >0.0 | EV/contract $+0.0977 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.005 | <=0.15 | \|P_A - P_B\| = 0.005 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=False, PnL $-15.4217, ROI -1.038 (fees estimated $0.5717).
- Order: DRY_RUN (client_order_id `93129a45-77cd-59b6-9c57-e01671845cd7`)

### 5.3 Chicago (SYN) @ Los Angeles (SYN) (2026-12-22, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-SYN-DEN-HIST2`
- Model P: 0.482 · Market P: 0.380 · Edge: 0.102 · EV/contract: $0.0854 · Price: $0.38 · Units: 1.000 · Contracts: 26
- Estimator disagreement (headline confidence): 0.112 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1019 | >=0.03 | Model edge +10.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0854 | >0.0 | EV/contract $+0.0854 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1122 | <=0.15 | \|P_A - P_B\| = 0.112 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=False, PnL $15.6912, ROI 1.588 (fees estimated $0.4288).
- Order: DRY_RUN (client_order_id `11cbe2f8-5b10-5a87-8d6b-4f1a366dce5c`)

### 5.4 Los Angeles (SYN) @ Chicago (SYN) (2026-12-21, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAMB_FULL_GAME · Side: yes · Ticker: `KXNCAAMBGAME-SYN-DUKE-HIST3`
- Model P: 0.757 · Market P: 0.400 · Edge: 0.357 · EV/contract: $0.3399 · Price: $0.40 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3567 | >=0.03 | Model edge +35.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3399 | >0.0 | EV/contract $+0.3399 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0394 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=True, PnL $21.5784, ROI 1.458 (fees estimated $0.6216).
- Order: DRY_RUN (client_order_id `dfd04f7c-a090-5acf-ac35-92dfc05dc6e2`)

### 5.5 Miami (SYN) @ Denver (SYN) (2026-12-20, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-SYN-BOS-HIST4`
- Model P: 0.717 · Market P: 0.550 · Edge: 0.167 · EV/contract: $0.1495 · Price: $0.55 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.064 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1668 | >=0.03 | Model edge +16.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1495 | >0.0 | EV/contract $+0.1495 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0636 | <=0.15 | \|P_A - P_B\| = 0.064 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=True, PnL $7.7881, ROI 0.787 (fees estimated $0.3119).
- Order: DRY_RUN (client_order_id `c9eeb0c5-3952-5a7f-bb43-030bd304910b`)

### 5.6 Denver (SYN) @ Miami (SYN) (2026-12-19, SYNTHETIC settled history) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-SYN-LAL-HIST5`
- Model P: 0.554 · Market P: 0.440 · Edge: 0.115 · EV/contract: $0.0973 · Price: $0.44 · Units: 1.500 · Contracts: 34
- Estimator disagreement (headline confidence): 0.026 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 2.0 | <=48.0h | Inputs retrieved 2.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1145 | >=0.03 | Model edge +11.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0973 | >0.0 | EV/contract $+0.0973 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.026 | <=0.15 | \|P_A - P_B\| = 0.026 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.4 | \|z\|<=2.0 | Worst \|luck z\| = 0.40; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 120.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 500.0, 'spread': 0.04} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- **Settled:** outcome_yes=True, PnL $18.4536, ROI 1.234 (fees estimated $0.5864).
- Order: DRY_RUN (client_order_id `b8d7d1f2-c764-5953-b085-d3459bf74cf7`)

### 5.7 NBA: New York @ Boston (synthetic fixture) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-SYN-BOS`
- Model P: 0.712 · Market P: 0.620 · Edge: 0.092 · EV/contract: $0.0758 · Price: $0.62 · Units: 1.000 · Contracts: 16
- Estimator disagreement (headline confidence): 0.073 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0923 | >=0.03 | Model edge +9.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0758 | >0.0 | EV/contract $+0.0758 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0726 | <=0.15 | \|P_A - P_B\| = 0.073 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.852 | \|z\|<=2.0 | Worst \|luck z\| = 0.85; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 750.0, 'spread': 0.05} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d9a31444-5b2c-5f03-b984-4f18c6d69db9`)

### 5.8 NBA: Chicago @ Los Angeles (synthetic fixture) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-SYN-LAL`
- Model P: 0.440 · Market P: 0.440 · Edge: 0.000 · EV/contract: $-0.0169 · Price: $0.44 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.016 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0004 | >=0.03 | Model edge +0.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0169 | >0.0 | EV/contract $-0.0169 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0158 | <=0.15 | \|P_A - P_B\| = 0.016 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.093 | \|z\|<=2.0 | Worst \|luck z\| = 0.09; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 750.0, 'spread': 0.05} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.80 (8/10 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.9 NFL: Miami @ Denver (synthetic fixture) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-SYN-DEN`
- Model P: 0.535 · Market P: 0.480 · Edge: 0.055 · EV/contract: $0.0373 · Price: $0.48 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.079 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0547 | >=0.03 | Model edge +5.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0373 | >0.0 | EV/contract $+0.0373 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.079 | <=0.15 | \|P_A - P_B\| = 0.079 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.279 | \|z\|<=2.0 | Worst \|luck z\| = 0.28; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 750.0, 'spread': 0.05} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d3a94236-db57-5692-8062-1c418db86e05`)

### 5.10 NCAAM: Virginia @ Duke (synthetic fixture) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAMB_FULL_GAME · Side: no · Ticker: `KXNCAAMBGAME-SYN-DUKE`
- Model P: 0.250 · Market P: 0.170 · Edge: 0.080 · EV/contract: $0.0699 · Price: $0.17 · Units: 0.500 · Contracts: 29
- Estimator disagreement (headline confidence): 0.052 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0798 | >=0.03 | Model edge +8.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0699 | >0.0 | EV/contract $+0.0699 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0524 | <=0.15 | \|P_A - P_B\| = 0.052 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | PASS | 0.0 | \|z\|<=2.0 | Worst \|luck z\| = 0.00; refuse to lean on teams outside the noise band. |
| G07 | INJURY_STATUS_KNOWN | PASS | True | True | Injury status known and priced into simulation. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 750.0, 'spread': 0.05} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (10/10 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `38560a31-f12b-5e24-bfe9-ee19f61c320f`)

### 5.11 NBA: Miami Heat @ Boston Celtics (2026-12-25) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25MIABOS-MIA`
- Model P: 0.330 · Market P: 0.010 · Edge: 0.320 · EV/contract: $-0.6607 · Price: $0.99 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.027 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.32 | >=0.03 | Model edge +32.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.6607 | >0.0 | EV/contract $-0.6607 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0266 | <=0.15 | \|P_A - P_B\| = 0.027 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 37241.8, 'spread': 0.02} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.12 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.535 · Edge: 0.092 · EV/contract: $0.0746 · Price: $0.54 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.092 | >=0.03 | Model edge +9.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0746 | >0.0 | EV/contract $+0.0746 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0081 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43003.69, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `b921c53d-43ea-51d0-a35f-d87fb8a1778c`)

### 5.13 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.511 · Market P: 0.385 · Edge: 0.126 · EV/contract: $-0.1202 · Price: $0.61 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1264 | >=0.03 | Model edge +12.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.1202 | >0.0 | EV/contract $-0.1202 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0341 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2094.82, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.14 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.483 · Market P: 0.375 · Edge: 0.108 · EV/contract: $-0.1587 · Price: $0.62 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1077 | >=0.03 | Model edge +10.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.1587 | >0.0 | EV/contract $-0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0227 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 13852.88, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.15 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61752.35, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `806711c7-4bc4-50b2-9e27-c033a81370a9`)

### 5.16 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $-0.2363 · Price: $0.65 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.2363 | >0.0 | EV/contract $-0.2363 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45437.02, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.17 NBA: Miami Heat @ Boston Celtics (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25MIABOS-MIA`
- Model P: 0.330 · Market P: 0.005 · Edge: 0.325 · EV/contract: $0.3247 · Price: $0.01 · Units: 1.500 · Contracts: 3000
- Estimator disagreement (headline confidence): 0.027 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.325 | >=0.03 | Model edge +32.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3247 | >0.0 | EV/contract $+0.3247 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0266 | <=0.15 | \|P_A - P_B\| = 0.027 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 37104.64, 'spread': 0.01} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- **Settled:** outcome_yes=True, PnL $-16.0448, ROI -1.070 (fees estimated $1.0448).
- Order: DRY_RUN (client_order_id `bdf76b98-a437-5e2a-b4f8-74c7f5446d96`)

### 5.18 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.535 · Edge: 0.092 · EV/contract: $0.0746 · Price: $0.54 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.092 | >=0.03 | Model edge +9.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0746 | >0.0 | EV/contract $+0.0746 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0081 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43221.14, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b921c53d-43ea-51d0-a35f-d87fb8a1778c`)

### 5.19 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.511 · Market P: 0.385 · Edge: 0.126 · EV/contract: $0.1098 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1264 | >=0.03 | Model edge +12.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1098 | >0.0 | EV/contract $+0.1098 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0341 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2002.56, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `b67d6355-5c64-583b-ab01-c14db5532f30`)

### 5.20 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.483 · Market P: 0.375 · Edge: 0.108 · EV/contract: $0.0913 · Price: $0.38 · Units: 1.500 · Contracts: 40
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1077 | >=0.03 | Model edge +10.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0913 | >0.0 | EV/contract $+0.0913 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0227 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 13939.01, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `86d3f719-a87c-5f33-81a0-53a99d609b9b`)

### 5.21 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61627.79, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `806711c7-4bc4-50b2-9e27-c033a81370a9`)

### 5.22 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $0.0537 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0537 | >0.0 | EV/contract $+0.0537 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45571.86, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `b1189b13-3049-5d9c-9999-ef63ca87ea2a`)

### 5.23 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.535 · Edge: 0.092 · EV/contract: $0.0746 · Price: $0.54 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.092 | >=0.03 | Model edge +9.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0746 | >0.0 | EV/contract $+0.0746 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0081 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43189.57, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b921c53d-43ea-51d0-a35f-d87fb8a1778c`)

### 5.24 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.511 · Market P: 0.385 · Edge: 0.126 · EV/contract: $0.1098 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1264 | >=0.03 | Model edge +12.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1098 | >0.0 | EV/contract $+0.1098 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0341 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2002.56, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b67d6355-5c64-583b-ab01-c14db5532f30`)

### 5.25 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.483 · Market P: 0.375 · Edge: 0.108 · EV/contract: $0.0913 · Price: $0.38 · Units: 1.500 · Contracts: 40
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1077 | >=0.03 | Model edge +10.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0913 | >0.0 | EV/contract $+0.0913 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0227 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 14003.24, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `86d3f719-a87c-5f33-81a0-53a99d609b9b`)

### 5.26 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61575.03, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `806711c7-4bc4-50b2-9e27-c033a81370a9`)

### 5.27 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $0.0537 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0537 | >0.0 | EV/contract $+0.0537 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45520.21, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b1189b13-3049-5d9c-9999-ef63ca87ea2a`)

### 5.28 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.545 · Edge: 0.082 · EV/contract: $0.0650 · Price: $0.55 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0824 | >=0.03 | Model edge +8.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.065 | >0.0 | EV/contract $+0.0650 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0074 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43592.26, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `4dfc5add-2100-5dd8-874a-7188e3d67408`)

### 5.29 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.508 · Market P: 0.385 · Edge: 0.123 · EV/contract: $0.1066 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1232 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1066 | >0.0 | EV/contract $+0.1066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0404 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2088.54, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `bdeba7fa-5f46-5852-a2e9-5206ff0028ca`)

### 5.30 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.485 · Market P: 0.375 · Edge: 0.110 · EV/contract: $0.0933 · Price: $0.38 · Units: 1.500 · Contracts: 40
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1097 | >=0.03 | Model edge +11.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0933 | >0.0 | EV/contract $+0.0933 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0187 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -345.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 14042.73, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `2cb158fd-429a-5eac-b1cc-9720010349ed`)

### 5.31 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61610.2, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `806711c7-4bc4-50b2-9e27-c033a81370a9`)

### 5.32 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $0.0537 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0537 | >0.0 | EV/contract $+0.0537 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 1, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45867.91, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b1189b13-3049-5d9c-9999-ef63ca87ea2a`)

### 5.33 NBA PROP: Aday Mara ast 5.5 (KXNBAAST-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25OKCMIN-OKCAMARA15-6`
- Model P: 0.940 · Market P: 0.500 · Edge: 0.440 · EV/contract: $0.4222 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.140 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4397 | >=0.03 | Model edge +44.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4222 | >0.0 | EV/contract $+0.4222 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1397 | <=0.15 | \|P_A - P_B\| = 0.140 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `4b39a3c6-6918-5bfd-9d8d-39f9ab404040`)

### 5.34 NBA PROP: Aday Mara pts 14.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15`
- Model P: 0.636 · Market P: 0.500 · Edge: 0.136 · EV/contract: $0.1188 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1363 | >=0.03 | Model edge +13.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1188 | >0.0 | EV/contract $+0.1188 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0363 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `06d7e6c6-5f3a-550c-8be8-aa465104c6e5`)

### 5.35 NBA PROP: Adem Bona pts 4.5 (KXNBAPTS-26DEC25PHILAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25PHILAL-PHIABONA30-5`
- Model P: 0.563 · Market P: 0.495 · Edge: 0.068 · EV/contract: $0.0508 · Price: $0.49 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0683 | >=0.03 | Model edge +6.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0508 | >0.0 | EV/contract $+0.0508 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0367 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `c5100ddb-641f-546f-a41d-b9331f1372c6`)

### 5.36 NBA PROP: Adem Bona reb 5.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-PHIABONA30-6`
- Model P: 0.652 · Market P: 0.500 · Edge: 0.152 · EV/contract: $0.1345 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.048 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.152 | >=0.03 | Model edge +15.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1345 | >0.0 | EV/contract $+0.1345 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.048 | <=0.15 | \|P_A - P_B\| = 0.048 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.37 NBA PROP: Andrew Wiggins pts 9.5 (KXNBAPTS-26DEC25MIABOS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25MIABOS-MIAAWIGGINS22-10`
- Model P: 0.926 · Market P: 0.350 · Edge: 0.576 · EV/contract: $0.5604 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.126 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.5763 | >=0.03 | Model edge +57.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.5604 | >0.0 | EV/contract $+0.5604 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1263 | <=0.15 | \|P_A - P_B\| = 0.126 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 9.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `f8d1a759-084c-5802-af29-f5aca78e997f`)

### 5.38 NBA PROP: Andrew Wiggins reb 1.5 (KXNBAREB-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25MIABOS-MIAAWIGGINS22-2`
- Model P: 0.542 · Market P: 0.240 · Edge: 0.302 · EV/contract: $0.2892 · Price: $0.24 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.058 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.302 | >=0.03 | Model edge +30.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2892 | >0.0 | EV/contract $+0.2892 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.058 | <=0.15 | \|P_A - P_B\| = 0.058 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.19999999999999996} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.39 NBA PROP: Anfernee Simons pts 9.5 (KXNBAPTS-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25PHILAL-PHIASIMONS5-10`
- Model P: 0.865 · Market P: 0.725 · Edge: 0.140 · EV/contract: $0.1260 · Price: $0.72 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.065 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.14 | >=0.03 | Model edge +14.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.126 | >0.0 | EV/contract $+0.1260 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.065 | <=0.15 | \|P_A - P_B\| = 0.065 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.40 NBA PROP: Austin Reaves ast 7.5 (KXNBAAST-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25PHILAL-LALAREAVES15-8`
- Model P: 0.713 · Market P: 0.500 · Edge: 0.213 · EV/contract: $0.1958 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2133 | >=0.03 | Model edge +21.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1958 | >0.0 | EV/contract $+0.1958 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0133 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.41 NBA PROP: Austin Reaves pts 29.5 (KXNBAPTS-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25PHILAL-LALAREAVES15-30`
- Model P: 0.697 · Market P: 0.525 · Edge: 0.172 · EV/contract: $0.1542 · Price: $0.53 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.097 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1717 | >=0.03 | Model edge +17.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1542 | >0.0 | EV/contract $+0.1542 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0967 | <=0.15 | \|P_A - P_B\| = 0.097 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 7.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.42 NBA PROP: Austin Reaves reb 5.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALAREAVES15-6`
- Model P: 0.768 · Market P: 0.500 · Edge: 0.268 · EV/contract: $0.2508 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.032 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2683 | >=0.03 | Model edge +26.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2508 | >0.0 | EV/contract $+0.2508 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0317 | <=0.15 | \|P_A - P_B\| = 0.032 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.43 NBA PROP: Ayo Dosunmu ast 3.5 (KXNBAAST-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25OKCMIN-MINADOSUNMU13-4`
- Model P: 0.624 · Market P: 0.505 · Edge: 0.119 · EV/contract: $0.1012 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.076 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1187 | >=0.03 | Model edge +11.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1012 | >0.0 | EV/contract $+0.1012 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0763 | <=0.15 | \|P_A - P_B\| = 0.076 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.99} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.44 NBA PROP: Ayo Dosunmu pts 29.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30`
- Model P: 0.992 · Market P: 0.500 · Edge: 0.492 · EV/contract: $0.4742 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4917 | >=0.03 | Model edge +49.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4742 | >0.0 | EV/contract $+0.4742 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0083 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.45 NBA PROP: Bam Adebayo ast 3.5 (KXNBAAST-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25MIABOS-MIABADEBAYO13-4`
- Model P: 0.583 · Market P: 0.500 · Edge: 0.083 · EV/contract: $0.0655 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.083 | >=0.03 | Model edge +8.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0655 | >0.0 | EV/contract $+0.0655 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.017 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.46 NBA PROP: Bam Adebayo pts 19.5 (KXNBAPTS-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25MIABOS-MIABADEBAYO13-20`
- Model P: 0.557 · Market P: 0.025 · Edge: 0.532 · EV/contract: $0.5300 · Price: $0.03 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.143 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.5317 | >=0.03 | Model edge +53.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.53 | >0.0 | EV/contract $+0.5300 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1433 | <=0.15 | \|P_A - P_B\| = 0.143 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 217.0, 'spread': 0.009999999999999998} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.47 NBA PROP: Bam Adebayo reb 9.5 (KXNBAREB-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25MIABOS-MIABADEBAYO13-10`
- Model P: 0.407 · Market P: 0.100 · Edge: 0.307 · EV/contract: $0.3004 · Price: $0.10 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.093 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3067 | >=0.03 | Model edge +30.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3004 | >0.0 | EV/contract $+0.3004 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0933 | <=0.15 | \|P_A - P_B\| = 0.093 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2.0, 'spread': 0.020000000000000004} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.48 NBA PROP: Baylor Scheierman pts 4.5 (KXNBAPTS-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25MIABOS-BOSBSCHEIERMAN55-5`
- Model P: 0.867 · Market P: 0.340 · Edge: 0.527 · EV/contract: $0.5113 · Price: $0.34 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.367 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.527 | >=0.03 | Model edge +52.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.5113 | >0.0 | EV/contract $+0.5113 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.367 | <=0.15 | \|P_A - P_B\| = 0.367 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.019999999999999962} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.49 NBA PROP: Baylor Scheierman reb 5.5 (KXNBAREB-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25MIABOS-BOSBSCHEIERMAN55-6`
- Model P: 0.537 · Market P: 0.370 · Edge: 0.167 · EV/contract: $0.1510 · Price: $0.37 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.137 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1673 | >=0.03 | Model edge +16.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.151 | >0.0 | EV/contract $+0.1510 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1373 | <=0.15 | \|P_A - P_B\| = 0.137 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.21999999999999997} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.50 NBA PROP: Bennett Stirtz ast 3.5 (KXNBAAST-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25OKCMIN-OKCBSTIRTZ14-4`
- Model P: 0.836 · Market P: 0.500 · Edge: 0.336 · EV/contract: $0.3185 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.336 | >=0.03 | Model edge +33.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3185 | >0.0 | EV/contract $+0.3185 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.036 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.51 NBA PROP: Bennett Stirtz pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-10`
- Model P: 0.489 · Market P: 0.205 · Edge: 0.284 · EV/contract: $0.2729 · Price: $0.20 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2843 | >=0.03 | Model edge +28.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2729 | >0.0 | EV/contract $+0.2729 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0107 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.41000000000000003} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.52 NBA PROP: Bobby Portis pts 9.5 (KXNBAPTS-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25MIABOS-MIABPORTIS95-10`
- Model P: 0.169 · Market P: 0.120 · Edge: 0.049 · EV/contract: $0.0416 · Price: $0.12 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.131 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.049 | >=0.03 | Model edge +4.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0416 | >0.0 | EV/contract $+0.0416 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.131 | <=0.15 | \|P_A - P_B\| = 0.131 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 19.0, 'spread': 0.020000000000000004} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.53 NBA PROP: Bobby Portis reb 5.5 (KXNBAREB-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25MIABOS-MIABPORTIS95-6`
- Model P: 0.425 · Market P: 0.160 · Edge: 0.265 · EV/contract: $0.2553 · Price: $0.16 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.025 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2647 | >=0.03 | Model edge +26.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2553 | >0.0 | EV/contract $+0.2553 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0247 | <=0.15 | \|P_A - P_B\| = 0.025 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.09999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.54 NBA PROP: Brandin Podziemski ast 5.5 (KXNBAAST-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC25DENGSW-GSWBPODZIEMSKI2-6`
- Model P: 0.659 · Market P: 0.500 · Edge: 0.159 · EV/contract: $0.1412 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.041 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1587 | >=0.03 | Model edge +15.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1412 | >0.0 | EV/contract $+0.1412 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0413 | <=0.15 | \|P_A - P_B\| = 0.041 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.55 NBA PROP: Brandin Podziemski pts 24.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWBPODZIEMSKI2-25`
- Model P: 0.824 · Market P: 0.500 · Edge: 0.324 · EV/contract: $0.3062 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.024 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3237 | >=0.03 | Model edge +32.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3062 | >0.0 | EV/contract $+0.3062 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0237 | <=0.15 | \|P_A - P_B\| = 0.024 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.56 NBA PROP: Brandin Podziemski reb 5.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-GSWBPODZIEMSKI2-6`
- Model P: 0.534 · Market P: 0.500 · Edge: 0.034 · EV/contract: $0.0168 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0343 | >=0.03 | Model edge +3.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0168 | >0.0 | EV/contract $+0.0168 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0343 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.57 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.545 · Edge: 0.082 · EV/contract: $0.0650 · Price: $0.55 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0824 | >=0.03 | Model edge +8.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.065 | >0.0 | EV/contract $+0.0650 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0074 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43565.59, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `5986c8e6-aa8d-5e8e-8de6-85962404782f`)

### 5.58 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.508 · Market P: 0.385 · Edge: 0.123 · EV/contract: $0.1066 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1232 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1066 | >0.0 | EV/contract $+0.1066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0404 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2088.54, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `52b08c84-2bda-5f6d-9b9d-1fd3ebc8a5e5`)

### 5.59 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.485 · Market P: 0.375 · Edge: 0.110 · EV/contract: $0.0933 · Price: $0.38 · Units: 1.500 · Contracts: 40
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1097 | >=0.03 | Model edge +11.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0933 | >0.0 | EV/contract $+0.0933 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0187 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -345.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 14247.63, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `4c728181-bf00-58af-92e9-b5ad18725e9c`)

### 5.60 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61913.92, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `fff74cc3-a252-5fa6-a667-40f274ca82b8`)

### 5.61 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $0.0537 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0537 | >0.0 | EV/contract $+0.0537 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 1, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45491.16, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `e6ceb114-25ee-5b92-a91d-a28b010cb75b`)

### 5.62 NBA PROP: Jayson Tatum pts 34.5 (KXNBAPTS-26DEC25MIABOS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25MIABOS-BOSJTATUM0-35`
- Model P: 0.232 · Market P: 0.035 · Edge: 0.197 · EV/contract: $0.1943 · Price: $0.04 · Units: 0.500 · Contracts: 142
- Estimator disagreement (headline confidence): 0.213 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1967 | >=0.03 | Model edge +19.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1943 | >0.0 | EV/contract $+0.1943 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2128 | <=0.15 | \|P_A - P_B\| = 0.213 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 7.0, 'spread': 0.010000000000000002} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `1fe0fa3b-1d17-548b-ad5e-a6f2e1d05fb3`)

### 5.63 NBA PROP: Julian Strawther pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENJSTRAWTHER1-15`
- Model P: 0.832 · Market P: 0.500 · Edge: 0.332 · EV/contract: $0.3145 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.232 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.332 | >=0.03 | Model edge +33.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3145 | >0.0 | EV/contract $+0.3145 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.232 | <=0.15 | \|P_A - P_B\| = 0.232 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.64 NBA PROP: Ayo Dosunmu pts 29.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30`
- Model P: 0.992 · Market P: 0.500 · Edge: 0.492 · EV/contract: $0.4745 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.492 | >=0.03 | Model edge +49.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4745 | >0.0 | EV/contract $+0.4745 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.008 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `f49dca7a-9673-54dc-ae6d-4035f749900c`)

### 5.65 NBA PROP: Nique Clifford pts 4.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-5`
- Model P: 0.583 · Market P: 0.500 · Edge: 0.083 · EV/contract: $0.0655 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.083 | >=0.03 | Model edge +8.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0655 | >0.0 | EV/contract $+0.0655 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.017 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `c48503df-7ea8-5579-9a4b-5f9d40a68015`)

### 5.66 NBA PROP: Trey Lyles pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-10`
- Model P: 0.538 · Market P: 0.200 · Edge: 0.338 · EV/contract: $0.3268 · Price: $0.20 · Units: 1.500 · Contracts: 75
- Estimator disagreement (headline confidence): 0.038 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.338 | >=0.03 | Model edge +33.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3268 | >0.0 | EV/contract $+0.3268 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.038 | <=0.15 | \|P_A - P_B\| = 0.038 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.4} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: FAILED_LOGGED (client_order_id `bd8011f3-a01d-51fd-9b60-0a485f1beb2a`)

### 5.67 NBA PROP: Stephen Curry pts 29.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWSCURRY30-30`
- Model P: 0.654 · Market P: 0.500 · Edge: 0.154 · EV/contract: $0.1368 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.154 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1543 | >=0.03 | Model edge +15.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1368 | >0.0 | EV/contract $+0.1368 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1543 | <=0.15 | \|P_A - P_B\| = 0.154 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.68 NBA PROP: Gui Santos pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWGSANTOS15-15`
- Model P: 0.113 · Market P: 0.070 · Edge: 0.043 · EV/contract: $0.0388 · Price: $0.07 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.187 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0433 | >=0.03 | Model edge +4.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0388 | >0.0 | EV/contract $+0.0388 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1867 | <=0.15 | \|P_A - P_B\| = 0.187 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.14} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.69 NBA PROP: Draymond Green pts 4.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWDGREEN23-5`
- Model P: 0.824 · Market P: 0.500 · Edge: 0.324 · EV/contract: $0.3065 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.157 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.324 | >=0.03 | Model edge +32.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3065 | >0.0 | EV/contract $+0.3065 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1573 | <=0.15 | \|P_A - P_B\| = 0.157 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.70 NBA PROP: Brandin Podziemski pts 24.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWBPODZIEMSKI2-25`
- Model P: 0.830 · Market P: 0.500 · Edge: 0.330 · EV/contract: $0.3128 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3303 | >=0.03 | Model edge +33.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3128 | >0.0 | EV/contract $+0.3128 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0303 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.71 NBA PROP: Cameron Johnson pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCJOHNSON23-15`
- Model P: 0.799 · Market P: 0.500 · Edge: 0.299 · EV/contract: $0.2815 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.101 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.299 | >=0.03 | Model edge +29.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2815 | >0.0 | EV/contract $+0.2815 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.101 | <=0.15 | \|P_A - P_B\| = 0.101 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.72 NBA PROP: Christian Braun pts 9.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCBRAUN0-10`
- Model P: 0.616 · Market P: 0.500 · Edge: 0.116 · EV/contract: $0.0982 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.162 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1157 | >=0.03 | Model edge +11.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0982 | >0.0 | EV/contract $+0.0982 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1621 | <=0.15 | \|P_A - P_B\| = 0.162 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.73 NBA PROP: Payton Pritchard pts 19.5 (KXNBAPTS-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25MIABOS-BOSPPRITCHARD11-20`
- Model P: 0.914 · Market P: 0.490 · Edge: 0.424 · EV/contract: $0.4068 · Price: $0.49 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.164 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4243 | >=0.03 | Model edge +42.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4068 | >0.0 | EV/contract $+0.4068 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1643 | <=0.15 | \|P_A - P_B\| = 0.164 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.74 NBA PROP: Shai Gilgeous-Alexander pts 29.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-30`
- Model P: 0.379 · Market P: 0.230 · Edge: 0.149 · EV/contract: $0.1369 · Price: $0.23 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.121 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1493 | >=0.03 | Model edge +14.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1369 | >0.0 | EV/contract $+0.1369 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1207 | <=0.15 | \|P_A - P_B\| = 0.121 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.46} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.75 NBA PROP: Isaiah Hartenstein pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-10`
- Model P: 0.706 · Market P: 0.185 · Edge: 0.521 · EV/contract: $0.5104 · Price: $0.18 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.206 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.521 | >=0.03 | Model edge +52.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.5104 | >0.0 | EV/contract $+0.5104 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.206 | <=0.15 | \|P_A - P_B\| = 0.206 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.37} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.76 NBA PROP: Bennett Stirtz pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-10`
- Model P: 0.494 · Market P: 0.205 · Edge: 0.289 · EV/contract: $0.2773 · Price: $0.20 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2887 | >=0.03 | Model edge +28.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2773 | >0.0 | EV/contract $+0.2773 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0063 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.41000000000000003} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.77 NBA PROP: Aday Mara pts 14.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15`
- Model P: 0.367 · Market P: 0.250 · Edge: 0.117 · EV/contract: $0.1042 · Price: $0.25 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.033 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1173 | >=0.03 | Model edge +11.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1042 | >0.0 | EV/contract $+0.1042 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0327 | <=0.15 | \|P_A - P_B\| = 0.033 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.78 NBA PROP: Rudy Gobert pts 19.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINRGOBERT27-20`
- Model P: 0.974 · Market P: 0.500 · Edge: 0.474 · EV/contract: $0.4562 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.074 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4737 | >=0.03 | Model edge +47.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4562 | >0.0 | EV/contract $+0.4562 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0737 | <=0.15 | \|P_A - P_B\| = 0.074 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.79 NBA PROP: Trey Lyles reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-MINTLYLES41-6`
- Model P: 0.515 · Market P: 0.500 · Edge: 0.015 · EV/contract: $-0.0022 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.015 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0153 | >=0.03 | Model edge +1.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0022 | >0.0 | EV/contract $-0.0022 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0153 | <=0.15 | \|P_A - P_B\| = 0.015 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.80 NBA PROP: Dominick Barlow reb 1.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-2`
- Model P: 0.797 · Market P: 0.500 · Edge: 0.297 · EV/contract: $0.2795 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.097 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.297 | >=0.03 | Model edge +29.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2795 | >0.0 | EV/contract $+0.2795 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.097 | <=0.15 | \|P_A - P_B\| = 0.097 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.81 NBA PROP: Julian Strawther reb 3.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-DENJSTRAWTHER1-4`
- Model P: 0.550 · Market P: 0.500 · Edge: 0.050 · EV/contract: $0.0328 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.050 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0503 | >=0.03 | Model edge +5.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0328 | >0.0 | EV/contract $+0.0328 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0503 | <=0.15 | \|P_A - P_B\| = 0.050 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.82 NBA PROP: Kentavious Caldwell-Pope reb 1.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-PHIKCALDWELLPOPE1-2`
- Model P: 0.661 · Market P: 0.500 · Edge: 0.161 · EV/contract: $0.1432 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1607 | >=0.03 | Model edge +16.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1432 | >0.0 | EV/contract $+0.1432 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0393 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.83 NBA PROP: Isaiah Hartenstein reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-6`
- Model P: 0.866 · Market P: 0.500 · Edge: 0.366 · EV/contract: $0.3488 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.166 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3663 | >=0.03 | Model edge +36.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3488 | >0.0 | EV/contract $+0.3488 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1663 | <=0.15 | \|P_A - P_B\| = 0.166 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.84 NBA PROP: Ziaire Williams reb 3.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-4`
- Model P: 0.614 · Market P: 0.500 · Edge: 0.114 · EV/contract: $0.0968 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.086 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1143 | >=0.03 | Model edge +11.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0968 | >0.0 | EV/contract $+0.0968 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0857 | <=0.15 | \|P_A - P_B\| = 0.086 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.85 NBA PROP: Walker Kessler reb 11.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALWKESSLER14-12`
- Model P: 0.551 · Market P: 0.500 · Edge: 0.051 · EV/contract: $0.0335 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.051 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.051 | >=0.03 | Model edge +5.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0335 | >0.0 | EV/contract $+0.0335 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.051 | <=0.15 | \|P_A - P_B\| = 0.051 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 39.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.86 NBA: Philadelphia 76ers @ Los Angeles Lakers (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC25PHILAL-PHI`
- Model P: 0.627 · Market P: 0.545 · Edge: 0.082 · EV/contract: $0.0650 · Price: $0.55 · Units: 1.000 · Contracts: 18
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0824 | >=0.03 | Model edge +8.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.065 | >0.0 | EV/contract $+0.0650 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0074 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 43776.13, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `5986c8e6-aa8d-5e8e-8de6-85962404782f`)

### 5.87 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.508 · Market P: 0.385 · Edge: 0.123 · EV/contract: $0.1066 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1232 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1066 | >0.0 | EV/contract $+0.1066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0404 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2016.41, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `52b08c84-2bda-5f6d-9b9d-1fd3ebc8a5e5`)

### 5.88 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.485 · Market P: 0.375 · Edge: 0.110 · EV/contract: $0.0933 · Price: $0.38 · Units: 1.500 · Contracts: 40
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1097 | >=0.03 | Model edge +11.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0933 | >0.0 | EV/contract $+0.0933 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0187 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -345.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 14131.89, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `4c728181-bf00-58af-92e9-b5ad18725e9c`)

### 5.89 NFL: Buffalo Bills @ Denver Broncos (2026-12-25) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC25BUFDEN-DEN`
- Model P: 0.422 · Market P: 0.385 · Edge: 0.037 · EV/contract: $0.0209 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0374 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0209 | >0.0 | EV/contract $+0.0209 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0829 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 61951.79, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fff74cc3-a252-5fa6-a667-40f274ca82b8`)

### 5.90 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.355 · Edge: 0.070 · EV/contract: $0.0537 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0697 | >=0.03 | Model edge +7.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0537 | >0.0 | EV/contract $+0.0537 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 1, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45485.91, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `e6ceb114-25ee-5b92-a91d-a28b010cb75b`)

### 5.91 NBA PROP: Jayson Tatum pts 34.5 (KXNBAPTS-26DEC25MIABOS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25MIABOS-BOSJTATUM0-35`
- Model P: 0.230 · Market P: 0.080 · Edge: 0.150 · EV/contract: $0.1445 · Price: $0.08 · Units: 0.500 · Contracts: 62
- Estimator disagreement (headline confidence): 0.215 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1497 | >=0.03 | Model edge +15.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1445 | >0.0 | EV/contract $+0.1445 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2148 | <=0.15 | \|P_A - P_B\| = 0.215 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 7.0, 'spread': 0.01999999999999999} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `a0982f30-ec61-5a84-85c3-0bc2c57c2b32`)

### 5.92 NBA PROP: Julian Strawther pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENJSTRAWTHER1-15`
- Model P: 0.836 · Market P: 0.500 · Edge: 0.336 · EV/contract: $0.3182 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.236 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3357 | >=0.03 | Model edge +33.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3182 | >0.0 | EV/contract $+0.3182 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2357 | <=0.15 | \|P_A - P_B\| = 0.236 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.93 NBA PROP: Ayo Dosunmu pts 29.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30`
- Model P: 0.993 · Market P: 0.500 · Edge: 0.493 · EV/contract: $0.4758 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4933 | >=0.03 | Model edge +49.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4758 | >0.0 | EV/contract $+0.4758 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0067 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `c798ff5f-6287-57e9-a161-2872b1275edc`)

### 5.94 NBA PROP: Nique Clifford pts 4.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-5`
- Model P: 0.585 · Market P: 0.500 · Edge: 0.085 · EV/contract: $0.0672 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.015 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0847 | >=0.03 | Model edge +8.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0672 | >0.0 | EV/contract $+0.0672 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0153 | <=0.15 | \|P_A - P_B\| = 0.015 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `1d46869a-5e3e-5bc6-bd37-83f806f58547`)

### 5.95 NBA PROP: Trey Lyles pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-10`
- Model P: 0.538 · Market P: 0.200 · Edge: 0.338 · EV/contract: $0.3271 · Price: $0.20 · Units: 1.500 · Contracts: 75
- Estimator disagreement (headline confidence): 0.038 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3383 | >=0.03 | Model edge +33.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3271 | >0.0 | EV/contract $+0.3271 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0383 | <=0.15 | \|P_A - P_B\| = 0.038 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.4} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: SENT (client_order_id `95b609eb-10c1-5809-80a7-e84e9643038f`)

### 5.96 NBA PROP: Stephen Curry pts 29.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWSCURRY30-30`
- Model P: 0.658 · Market P: 0.500 · Edge: 0.158 · EV/contract: $0.1402 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.158 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1577 | >=0.03 | Model edge +15.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1402 | >0.0 | EV/contract $+0.1402 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1577 | <=0.15 | \|P_A - P_B\| = 0.158 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.97 NBA PROP: Gui Santos pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWGSANTOS15-15`
- Model P: 0.119 · Market P: 0.070 · Edge: 0.049 · EV/contract: $0.0448 · Price: $0.07 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.181 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0493 | >=0.03 | Model edge +4.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0448 | >0.0 | EV/contract $+0.0448 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1807 | <=0.15 | \|P_A - P_B\| = 0.181 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.14} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.98 NBA PROP: Draymond Green pts 4.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWDGREEN23-5`
- Model P: 0.815 · Market P: 0.500 · Edge: 0.315 · EV/contract: $0.2975 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.148 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.315 | >=0.03 | Model edge +31.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2975 | >0.0 | EV/contract $+0.2975 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1483 | <=0.15 | \|P_A - P_B\| = 0.148 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.99 NBA PROP: Brandin Podziemski pts 24.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWBPODZIEMSKI2-25`
- Model P: 0.834 · Market P: 0.500 · Edge: 0.334 · EV/contract: $0.3162 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3337 | >=0.03 | Model edge +33.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3162 | >0.0 | EV/contract $+0.3162 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0337 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.100 NBA PROP: Cameron Johnson pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCJOHNSON23-15`
- Model P: 0.792 · Market P: 0.500 · Edge: 0.292 · EV/contract: $0.2745 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.108 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.292 | >=0.03 | Model edge +29.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2745 | >0.0 | EV/contract $+0.2745 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.108 | <=0.15 | \|P_A - P_B\| = 0.108 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.101 NBA PROP: Christian Braun pts 9.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCBRAUN0-10`
- Model P: 0.595 · Market P: 0.500 · Edge: 0.095 · EV/contract: $0.0778 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.182 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0953 | >=0.03 | Model edge +9.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0778 | >0.0 | EV/contract $+0.0778 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1824 | <=0.15 | \|P_A - P_B\| = 0.182 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.102 NBA PROP: Payton Pritchard pts 19.5 (KXNBAPTS-26DEC25MIABOS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25MIABOS-BOSPPRITCHARD11-20`
- Model P: 0.915 · Market P: 0.565 · Edge: 0.350 · EV/contract: $0.3331 · Price: $0.56 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.165 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3503 | >=0.03 | Model edge +35.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3331 | >0.0 | EV/contract $+0.3331 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1653 | <=0.15 | \|P_A - P_B\| = 0.165 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.050000000000000044} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.103 NBA PROP: Shai Gilgeous-Alexander pts 29.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-30`
- Model P: 0.389 · Market P: 0.230 · Edge: 0.159 · EV/contract: $0.1466 · Price: $0.23 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.111 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.159 | >=0.03 | Model edge +15.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1466 | >0.0 | EV/contract $+0.1466 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.111 | <=0.15 | \|P_A - P_B\| = 0.111 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.46} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.104 NBA PROP: Isaiah Hartenstein pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-10`
- Model P: 0.720 · Market P: 0.185 · Edge: 0.535 · EV/contract: $0.5244 · Price: $0.18 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.220 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.535 | >=0.03 | Model edge +53.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.5244 | >0.0 | EV/contract $+0.5244 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.22 | <=0.15 | \|P_A - P_B\| = 0.220 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.37} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.105 NBA PROP: Bennett Stirtz pts 9.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-10`
- Model P: 0.487 · Market P: 0.205 · Edge: 0.282 · EV/contract: $0.2706 · Price: $0.20 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.282 | >=0.03 | Model edge +28.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2706 | >0.0 | EV/contract $+0.2706 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.013 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.41000000000000003} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.106 NBA PROP: Aday Mara pts 14.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15`
- Model P: 0.363 · Market P: 0.250 · Edge: 0.113 · EV/contract: $0.0995 · Price: $0.25 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1127 | >=0.03 | Model edge +11.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0995 | >0.0 | EV/contract $+0.0995 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0373 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.107 NBA PROP: Rudy Gobert pts 19.5 (KXNBAPTS-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25OKCMIN-MINRGOBERT27-20`
- Model P: 0.975 · Market P: 0.500 · Edge: 0.475 · EV/contract: $0.4572 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.075 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4747 | >=0.03 | Model edge +47.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4572 | >0.0 | EV/contract $+0.4572 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0747 | <=0.15 | \|P_A - P_B\| = 0.075 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.108 NBA PROP: Trey Lyles reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25OKCMIN-MINTLYLES41-6`
- Model P: 0.506 · Market P: 0.500 · Edge: 0.006 · EV/contract: $-0.0118 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0057 | >=0.03 | Model edge +0.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0118 | >0.0 | EV/contract $-0.0118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0057 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.109 NBA PROP: Dominick Barlow reb 1.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-2`
- Model P: 0.786 · Market P: 0.500 · Edge: 0.286 · EV/contract: $0.2685 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.086 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.286 | >=0.03 | Model edge +28.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2685 | >0.0 | EV/contract $+0.2685 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.086 | <=0.15 | \|P_A - P_B\| = 0.086 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.110 NBA PROP: Julian Strawther reb 3.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-DENJSTRAWTHER1-4`
- Model P: 0.584 · Market P: 0.500 · Edge: 0.084 · EV/contract: $0.0668 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.084 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0843 | >=0.03 | Model edge +8.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0668 | >0.0 | EV/contract $+0.0668 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0843 | <=0.15 | \|P_A - P_B\| = 0.084 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.111 NBA PROP: Kentavious Caldwell-Pope reb 1.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-PHIKCALDWELLPOPE1-2`
- Model P: 0.663 · Market P: 0.500 · Edge: 0.163 · EV/contract: $0.1455 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.163 | >=0.03 | Model edge +16.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1455 | >0.0 | EV/contract $+0.1455 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.037 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.112 NBA PROP: Isaiah Hartenstein reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-6`
- Model P: 0.860 · Market P: 0.500 · Edge: 0.360 · EV/contract: $0.3425 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.160 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.36 | >=0.03 | Model edge +36.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3425 | >0.0 | EV/contract $+0.3425 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.16 | <=0.15 | \|P_A - P_B\| = 0.160 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.113 NBA PROP: Ziaire Williams reb 3.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-4`
- Model P: 0.630 · Market P: 0.500 · Edge: 0.130 · EV/contract: $0.1122 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.070 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1297 | >=0.03 | Model edge +13.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1122 | >0.0 | EV/contract $+0.1122 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0703 | <=0.15 | \|P_A - P_B\| = 0.070 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.114 NBA PROP: Walker Kessler reb 11.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALWKESSLER14-12`
- Model P: 0.557 · Market P: 0.500 · Edge: 0.057 · EV/contract: $0.0398 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.057 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0573 | >=0.03 | Model edge +5.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0398 | >0.0 | EV/contract $+0.0398 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0573 | <=0.15 | \|P_A - P_B\| = 0.057 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 39.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.115 NBA: Oklahoma City Thunder @ Minnesota Timberwolves (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Model P: 0.508 · Market P: 0.385 · Edge: 0.123 · EV/contract: $0.1066 · Price: $0.39 · Units: 1.500 · Contracts: 38
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1232 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1066 | >0.0 | EV/contract $+0.1066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0404 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 2048.11, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `52b08c84-2bda-5f6d-9b9d-1fd3ebc8a5e5`)

### 5.116 NBA: Denver Nuggets @ Golden State Warriors (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC25DENGSW-GSW`
- Model P: 0.485 · Market P: 0.385 · Edge: 0.100 · EV/contract: $0.0831 · Price: $0.39 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0997 | >=0.03 | Model edge +10.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0831 | >0.0 | EV/contract $+0.0831 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0187 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -345.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 14736.31, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2249dec8-9d28-5ca8-a4a2-86e6189948b2`)

### 5.117 NFL: Los Angeles Rams @ Seattle Seahawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: no · Ticker: `KXNFLGAME-26DEC25LARSEA-SEA`
- Model P: 0.425 · Market P: 0.345 · Edge: 0.080 · EV/contract: $0.0639 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0797 | >=0.03 | Model edge +8.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0639 | >0.0 | EV/contract $+0.0639 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0392 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 1, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 49033.14, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `fbb7a10e-8a1d-5a21-b9cb-e5dde650e997`)

### 5.118 NBA PROP: Julian Strawther pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENJSTRAWTHER1-15`
- Model P: 0.817 · Market P: 0.500 · Edge: 0.317 · EV/contract: $0.2998 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.217 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3173 | >=0.03 | Model edge +31.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2998 | >0.0 | EV/contract $+0.2998 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2173 | <=0.15 | \|P_A - P_B\| = 0.217 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.119 NBA PROP: Matisse Thybulle pts 4.5 (KXNBAPTS-26DEC25PHILAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25PHILAL-LALMTHYBULLE26-5`
- Model P: 0.538 · Market P: 0.500 · Edge: 0.038 · EV/contract: $0.0208 · Price: $0.50 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.128 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0383 | >=0.03 | Model edge +3.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0208 | >0.0 | EV/contract $+0.0208 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1283 | <=0.15 | \|P_A - P_B\| = 0.128 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 12034.65, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `afc67e05-c984-530e-8a5c-4c69c7a12823`)

### 5.120 NBA PROP: VJ Edgecombe pts 9.5 (KXNBAPTS-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25PHILAL-PHIVEDGECOMBE77-10`
- Model P: 0.707 · Market P: 0.500 · Edge: 0.207 · EV/contract: $0.1892 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.207 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2067 | >=0.03 | Model edge +20.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1892 | >0.0 | EV/contract $+0.1892 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2067 | <=0.15 | \|P_A - P_B\| = 0.207 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 9380.46, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.121 NBA PROP: Tyrese Maxey pts 19.5 (KXNBAPTS-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25PHILAL-PHITMAXEY0-20`
- Model P: 0.598 · Market P: 0.500 · Edge: 0.098 · EV/contract: $0.0802 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.198 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0977 | >=0.03 | Model edge +9.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0802 | >0.0 | EV/contract $+0.0802 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1977 | <=0.15 | \|P_A - P_B\| = 0.198 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 7625.68, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.122 NBA PROP: Stephen Curry pts 29.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWSCURRY30-30`
- Model P: 0.655 · Market P: 0.500 · Edge: 0.155 · EV/contract: $0.1372 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.155 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1547 | >=0.03 | Model edge +15.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1372 | >0.0 | EV/contract $+0.1372 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1547 | <=0.15 | \|P_A - P_B\| = 0.155 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.123 NBA PROP: Gui Santos pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWGSANTOS15-15`
- Model P: 0.112 · Market P: 0.070 · Edge: 0.042 · EV/contract: $0.0378 · Price: $0.07 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.188 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0423 | >=0.03 | Model edge +4.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0378 | >0.0 | EV/contract $+0.0378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1877 | <=0.15 | \|P_A - P_B\| = 0.188 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.14} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.124 NBA PROP: Draymond Green pts 4.5 (KXNBAPTS-26DEC25DENGSW) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWDGREEN23-5`
- Model P: 0.813 · Market P: 0.500 · Edge: 0.313 · EV/contract: $0.2952 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.146 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3127 | >=0.03 | Model edge +31.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2952 | >0.0 | EV/contract $+0.2952 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.146 | <=0.15 | \|P_A - P_B\| = 0.146 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `38d2c38c-9e55-57be-84e8-a6ff0b397825`)

### 5.125 NBA PROP: Brandin Podziemski pts 24.5 (KXNBAPTS-26DEC25DENGSW) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-GSWBPODZIEMSKI2-25`
- Model P: 0.826 · Market P: 0.500 · Edge: 0.326 · EV/contract: $0.3088 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.026 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3263 | >=0.03 | Model edge +32.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3088 | >0.0 | EV/contract $+0.3088 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0263 | <=0.15 | \|P_A - P_B\| = 0.026 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2044d994-0375-5e20-865d-a1632284fc64`)

### 5.126 NBA PROP: Cameron Johnson pts 14.5 (KXNBAPTS-26DEC25DENGSW) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCJOHNSON23-15`
- Model P: 0.809 · Market P: 0.500 · Edge: 0.309 · EV/contract: $0.2915 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.091 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.309 | >=0.03 | Model edge +30.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2915 | >0.0 | EV/contract $+0.2915 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.091 | <=0.15 | \|P_A - P_B\| = 0.091 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2ba70284-a206-593e-a52b-84be9f71f63d`)

### 5.127 NBA PROP: Christian Braun pts 9.5 (KXNBAPTS-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC25DENGSW-DENCBRAUN0-10`
- Model P: 0.604 · Market P: 0.500 · Edge: 0.104 · EV/contract: $0.0862 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.174 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1037 | >=0.03 | Model edge +10.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0862 | >0.0 | EV/contract $+0.0862 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1741 | <=0.15 | \|P_A - P_B\| = 0.174 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.128 NBA PROP: Trey Lyles reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-MINTLYLES41-6`
- Model P: 0.505 · Market P: 0.500 · Edge: 0.005 · EV/contract: $-0.0128 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.005 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0047 | >=0.03 | Model edge +0.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0128 | >0.0 | EV/contract $-0.0128 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0047 | <=0.15 | \|P_A - P_B\| = 0.005 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.129 NBA PROP: Julian Strawther reb 3.5 (KXNBAREB-26DEC25DENGSW) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-DENJSTRAWTHER1-4`
- Model P: 0.578 · Market P: 0.500 · Edge: 0.078 · EV/contract: $0.0608 · Price: $0.50 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.078 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0783 | >=0.03 | Model edge +7.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0608 | >0.0 | EV/contract $+0.0608 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0783 | <=0.15 | \|P_A - P_B\| = 0.078 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `f32b3446-d615-5511-890c-c00005d286ac`)

### 5.130 NBA PROP: Isaiah Hartenstein reb 11.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-12`
- Model P: 0.757 · Market P: 0.500 · Edge: 0.257 · EV/contract: $0.2398 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.257 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2573 | >=0.03 | Model edge +25.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2398 | >0.0 | EV/contract $+0.2398 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2573 | <=0.15 | \|P_A - P_B\| = 0.257 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.131 NBA PROP: Walker Kessler reb 13.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALWKESSLER14-14`
- Model P: 0.742 · Market P: 0.060 · Edge: 0.682 · EV/contract: $0.6781 · Price: $0.06 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.158 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.682 | >=0.03 | Model edge +68.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.6781 | >0.0 | EV/contract $+0.6781 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.158 | <=0.15 | \|P_A - P_B\| = 0.158 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.019999999999999907} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.132 NBA PROP: Matisse Thybulle reb 3.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-LALMTHYBULLE26-4`
- Model P: 0.280 · Market P: 0.095 · Edge: 0.185 · EV/contract: $0.1790 · Price: $0.10 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.164 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.185 | >=0.03 | Model edge +18.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.179 | >0.0 | EV/contract $+0.1790 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1644 | <=0.15 | \|P_A - P_B\| = 0.164 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.133 NBA PROP: Jake LaRavia reb 5.5 (KXNBAREB-26DEC25PHILAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25PHILAL-LALJLARAVIA12-6`
- Model P: 0.751 · Market P: 0.250 · Edge: 0.501 · EV/contract: $0.4879 · Price: $0.25 · Units: 1.500 · Contracts: 60
- Estimator disagreement (headline confidence): 0.049 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.501 | >=0.03 | Model edge +50.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4879 | >0.0 | EV/contract $+0.4879 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.049 | <=0.15 | \|P_A - P_B\| = 0.049 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `06afbff8-0269-5dc8-9454-8ed563f55bb3`)

### 5.134 NBA PROP: Austin Reaves reb 1.5 (KXNBAREB-26DEC25PHILAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25PHILAL-LALAREAVES15-2`
- Model P: 0.895 · Market P: 0.500 · Edge: 0.395 · EV/contract: $0.3775 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.005 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.395 | >=0.03 | Model edge +39.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3775 | >0.0 | EV/contract $+0.3775 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.005 | <=0.15 | \|P_A - P_B\| = 0.005 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.135 NBA PROP: Nique Clifford reb 1.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-OKCNCLIFFORD10-2`
- Model P: 0.722 · Market P: 0.500 · Edge: 0.222 · EV/contract: $0.2048 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.122 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2223 | >=0.03 | Model edge +22.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2048 | >0.0 | EV/contract $+0.2048 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1223 | <=0.15 | \|P_A - P_B\| = 0.122 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 62.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.136 NBA PROP: Jared McCain reb 1.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-OKCJMCCAIN3-2`
- Model P: 0.623 · Market P: 0.500 · Edge: 0.123 · EV/contract: $0.1055 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.123 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1055 | >0.0 | EV/contract $+0.1055 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.023 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.137 NBA PROP: Cameron Johnson reb 3.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-DENCJOHNSON23-4`
- Model P: 0.565 · Market P: 0.285 · Edge: 0.280 · EV/contract: $0.2654 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.135 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2797 | >=0.03 | Model edge +28.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2654 | >0.0 | EV/contract $+0.2654 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1353 | <=0.15 | \|P_A - P_B\| = 0.135 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5700000000000001} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.138 NBA PROP: Jaden McDaniels reb 5.5 (KXNBAREB-26DEC25OKCMIN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-6`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.089 · EV/contract: $0.0715 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.089 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0715 | >0.0 | EV/contract $+0.0715 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.089 | <=0.15 | \|P_A - P_B\| = 0.089 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 16.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.139 NBA PROP: Gui Santos reb 3.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-GSWGSANTOS15-4`
- Model P: 0.619 · Market P: 0.500 · Edge: 0.119 · EV/contract: $0.1018 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1193 | >=0.03 | Model edge +11.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1018 | >0.0 | EV/contract $+0.1018 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0193 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.140 NBA PROP: Christian Braun reb 3.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC25DENGSW-DENCBRAUN0-4`
- Model P: 0.506 · Market P: 0.500 · Edge: 0.006 · EV/contract: $-0.0118 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.050 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0057 | >=0.03 | Model edge +0.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0118 | >0.0 | EV/contract $-0.0118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0499 | <=0.15 | \|P_A - P_B\| = 0.050 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 20.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.141 NBA PROP: Yaxel Lendeborg reb 7.5 (KXNBAREB-26DEC25DENGSW) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC25DENGSW-GSWYLENDEBORG1-8`
- Model P: 0.635 · Market P: 0.310 · Edge: 0.325 · EV/contract: $0.3097 · Price: $0.31 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.135 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3247 | >=0.03 | Model edge +32.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3097 | >0.0 | EV/contract $+0.3097 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1347 | <=0.15 | \|P_A - P_B\| = 0.135 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.62} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.142 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.365 · Edge: 0.069 · EV/contract: $0.0528 · Price: $0.36 · Units: 1.000 · Contracts: 27
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.069 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0528 | >0.0 | EV/contract $+0.0528 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 364.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `f9bc8423-0981-52fd-81ec-7760a95b6d85`)

### 5.143 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.435 · Edge: 0.040 · EV/contract: $0.0229 · Price: $0.43 · Units: 1.000 · Contracts: 22
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0401 | >=0.03 | Model edge +4.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0229 | >0.0 | EV/contract $+0.0229 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 20.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `024cf358-399c-574f-89a6-ca22a947405a`)

### 5.144 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.420 · Edge: 0.012 · EV/contract: $-0.0052 · Price: $0.42 · Units: 0.500 · Contracts: 11
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0118 | >=0.03 | Model edge +1.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0052 | >0.0 | EV/contract $-0.0052 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 29.07, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2466bd68-d3f4-57b0-8342-02df24fd41a3`)

### 5.145 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.570 · Edge: 0.027 · EV/contract: $0.0101 · Price: $0.57 · Units: 1.000 · Contracts: 17
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0273 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0101 | >0.0 | EV/contract $+0.0101 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 13.0, 'spread': 0.019999999999999907} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `385e9746-ab42-5cce-b354-001511c87d94`)

### 5.146 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.355 · Edge: 0.156 · EV/contract: $0.1404 · Price: $0.35 · Units: 1.500 · Contracts: 42
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1564 | >=0.03 | Model edge +15.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1404 | >0.0 | EV/contract $+0.1404 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 201.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `33a9db73-5333-52ed-aee8-d1d4d11a17bf`)

### 5.147 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.230 · Edge: 0.445 · EV/contract: $0.4325 · Price: $0.23 · Units: 1.000 · Contracts: 43
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4449 | >=0.03 | Model edge +44.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4325 | >0.0 | EV/contract $+0.4325 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `6f92ecdf-b7f3-5fb6-a7eb-f3e159c2db42`)

### 5.148 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.220 · Edge: 0.166 · EV/contract: $0.1535 · Price: $0.22 · Units: 1.500 · Contracts: 68
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1655 | >=0.03 | Model edge +16.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1535 | >0.0 | EV/contract $+0.1535 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 26863.82, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.149 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.150 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.151 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.365 · Edge: 0.069 · EV/contract: $0.0528 · Price: $0.36 · Units: 1.000 · Contracts: 27
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.069 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0528 | >0.0 | EV/contract $+0.0528 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 370.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `f9bc8423-0981-52fd-81ec-7760a95b6d85`)

### 5.152 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.435 · Edge: 0.040 · EV/contract: $0.0229 · Price: $0.43 · Units: 1.000 · Contracts: 22
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0401 | >=0.03 | Model edge +4.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0229 | >0.0 | EV/contract $+0.0229 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 20.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `024cf358-399c-574f-89a6-ca22a947405a`)

### 5.153 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.415 · Edge: 0.017 · EV/contract: $-0.0001 · Price: $0.41 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0168 | >=0.03 | Model edge +1.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0001 | >0.0 | EV/contract $-0.0001 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 29.07, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `2466bd68-d3f4-57b0-8342-02df24fd41a3`)

### 5.154 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.390 · Edge: 0.013 · EV/contract: $-0.0040 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0127 | >=0.03 | Model edge +1.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.004 | >0.0 | EV/contract $-0.0040 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 33.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `8336b3bc-7f68-5f5e-bb8b-6837913abac4`)

### 5.155 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.405 · Edge: 0.106 · EV/contract: $0.0896 · Price: $0.41 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1064 | >=0.03 | Model edge +10.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0896 | >0.0 | EV/contract $+0.0896 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 226.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `a37ba4a9-06bd-57f7-81d2-5e3f245c3204`)

### 5.156 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.157 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.215 · Edge: 0.171 · EV/contract: $0.1587 · Price: $0.21 · Units: 1.500 · Contracts: 69
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1705 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1587 | >0.0 | EV/contract $+0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 28043.65, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.158 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.159 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.160 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.365 · Edge: 0.069 · EV/contract: $0.0528 · Price: $0.36 · Units: 1.000 · Contracts: 27
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.069 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0528 | >0.0 | EV/contract $+0.0528 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 370.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `f9bc8423-0981-52fd-81ec-7760a95b6d85`)

### 5.161 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.435 · Edge: 0.040 · EV/contract: $0.0229 · Price: $0.43 · Units: 1.000 · Contracts: 22
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0401 | >=0.03 | Model edge +4.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0229 | >0.0 | EV/contract $+0.0229 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 20.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `024cf358-399c-574f-89a6-ca22a947405a`)

### 5.162 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 29.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.163 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.380 · Edge: 0.023 · EV/contract: $0.0062 · Price: $0.38 · Units: 0.500 · Contracts: 13
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0227 | >=0.03 | Model edge +2.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0062 | >0.0 | EV/contract $+0.0062 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 33.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `8b072026-559c-523c-8601-3aba9a483040`)

### 5.164 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.395 · Edge: 0.116 · EV/contract: $0.0997 · Price: $0.40 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1164 | >=0.03 | Model edge +11.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0997 | >0.0 | EV/contract $+0.0997 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 226.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `1f1e0d06-6a3f-5253-9de9-c542d7596a30`)

### 5.165 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.255 · Edge: 0.420 · EV/contract: $0.4066 · Price: $0.26 · Units: 1.000 · Contracts: 39
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4199 | >=0.03 | Model edge +42.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4066 | >0.0 | EV/contract $+0.4066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `91d10fee-1e56-58a0-b33e-17dc5a4bcf34`)

### 5.166 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.215 · Edge: 0.171 · EV/contract: $0.1587 · Price: $0.21 · Units: 1.500 · Contracts: 69
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1705 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1587 | >0.0 | EV/contract $+0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 29758.6, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.167 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.168 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.169 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.365 · Edge: 0.069 · EV/contract: $0.0528 · Price: $0.36 · Units: 1.000 · Contracts: 27
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.069 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0528 | >0.0 | EV/contract $+0.0528 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 370.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `f9bc8423-0981-52fd-81ec-7760a95b6d85`)

### 5.170 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.435 · Edge: 0.040 · EV/contract: $0.0229 · Price: $0.43 · Units: 1.000 · Contracts: 22
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0401 | >=0.03 | Model edge +4.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0229 | >0.0 | EV/contract $+0.0229 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 20.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `024cf358-399c-574f-89a6-ca22a947405a`)

### 5.171 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 30.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.172 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.385 · Edge: 0.018 · EV/contract: $0.0011 · Price: $0.39 · Units: 0.500 · Contracts: 12
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0177 | >=0.03 | Model edge +1.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0011 | >0.0 | EV/contract $+0.0011 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 33.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `8336b3bc-7f68-5f5e-bb8b-6837913abac4`)

### 5.173 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.395 · Edge: 0.116 · EV/contract: $0.0997 · Price: $0.40 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1164 | >=0.03 | Model edge +11.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0997 | >0.0 | EV/contract $+0.0997 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 226.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `1f1e0d06-6a3f-5253-9de9-c542d7596a30`)

### 5.174 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.255 · Edge: 0.420 · EV/contract: $0.4066 · Price: $0.26 · Units: 1.000 · Contracts: 39
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4199 | >=0.03 | Model edge +42.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4066 | >0.0 | EV/contract $+0.4066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `91d10fee-1e56-58a0-b33e-17dc5a4bcf34`)

### 5.175 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.215 · Edge: 0.171 · EV/contract: $0.1587 · Price: $0.21 · Units: 1.500 · Contracts: 69
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1705 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1587 | >0.0 | EV/contract $+0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 29694.78, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.176 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.177 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.178 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.365 · Edge: 0.069 · EV/contract: $0.0528 · Price: $0.36 · Units: 1.000 · Contracts: 27
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.069 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0528 | >0.0 | EV/contract $+0.0528 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 370.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `f9bc8423-0981-52fd-81ec-7760a95b6d85`)

### 5.179 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.445 · Edge: 0.030 · EV/contract: $0.0128 · Price: $0.45 · Units: 1.000 · Contracts: 22
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0301 | >=0.03 | Model edge +3.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0128 | >0.0 | EV/contract $+0.0128 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 20.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `06f0f7fa-0ff4-5256-9b29-49226ec8b4e4`)

### 5.180 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 30.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.181 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.380 · Edge: 0.023 · EV/contract: $0.0062 · Price: $0.38 · Units: 0.500 · Contracts: 13
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0227 | >=0.03 | Model edge +2.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0062 | >0.0 | EV/contract $+0.0062 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 33.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `8b072026-559c-523c-8601-3aba9a483040`)

### 5.182 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.400 · Edge: 0.111 · EV/contract: $0.0946 · Price: $0.40 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1114 | >=0.03 | Model edge +11.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0946 | >0.0 | EV/contract $+0.0946 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 226.0, 'spread': 0.019999999999999962} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `1f1e0d06-6a3f-5253-9de9-c542d7596a30`)

### 5.183 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.250 · Edge: 0.425 · EV/contract: $0.4118 · Price: $0.25 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4249 | >=0.03 | Model edge +42.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4118 | >0.0 | EV/contract $+0.4118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.184 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.215 · Edge: 0.171 · EV/contract: $0.1587 · Price: $0.21 · Units: 1.500 · Contracts: 69
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1705 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1587 | >0.0 | EV/contract $+0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 31266.63, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.185 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.186 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.187 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.355 · Edge: 0.079 · EV/contract: $0.0630 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.079 | >=0.03 | Model edge +7.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.063 | >0.0 | EV/contract $+0.0630 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `29ced03b-029d-5741-ba4b-f14b586fd1c7`)

### 5.188 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.189 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.190 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.395 · Edge: 0.008 · EV/contract: $-0.0090 · Price: $0.40 · Units: 0.250 · Contracts: 6
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0077 | >=0.03 | Model edge +0.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.009 | >0.0 | EV/contract $-0.0090 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 33.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `29ecd9f4-95f9-5fe3-b2de-5d5d7225e61e`)

### 5.191 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.192 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.255 · Edge: 0.420 · EV/contract: $0.4066 · Price: $0.26 · Units: 1.000 · Contracts: 39
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4199 | >=0.03 | Model edge +42.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4066 | >0.0 | EV/contract $+0.4066 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `91d10fee-1e56-58a0-b33e-17dc5a4bcf34`)

### 5.193 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.215 · Edge: 0.171 · EV/contract: $0.1587 · Price: $0.21 · Units: 1.500 · Contracts: 69
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1705 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1587 | >0.0 | EV/contract $+0.1587 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 32430.86, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `95b60707-9d65-5152-8b02-0aa5727f915e`)

### 5.194 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.195 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.196 NBA PROP: Trae Young pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-20`
- Model P: 0.724 · Market P: 0.500 · Edge: 0.224 · EV/contract: $0.2065 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.076 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.224 | >=0.03 | Model edge +22.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2065 | >0.0 | EV/contract $+0.2065 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.076 | <=0.15 | \|P_A - P_B\| = 0.076 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `f040dcf8-9173-53ab-b661-58c8e40f949a`)

### 5.197 NBA PROP: Alex Sarr pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASASARR20-10`
- Model P: 0.511 · Market P: 0.500 · Edge: 0.011 · EV/contract: $-0.0068 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0107 | >=0.03 | Model edge +1.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0068 | >0.0 | EV/contract $-0.0068 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0107 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.198 NBA PROP: AJ Dybantsa pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADYBANTSA4-15`
- Model P: 0.709 · Market P: 0.500 · Edge: 0.209 · EV/contract: $0.1912 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.091 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2087 | >=0.03 | Model edge +20.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1912 | >0.0 | EV/contract $+0.1912 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0913 | <=0.15 | \|P_A - P_B\| = 0.091 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d167f713-a517-5a72-96d0-49cebbf06af2`)

### 5.199 NBA PROP: Anthony Davis pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADAVIS23-25`
- Model P: 0.651 · Market P: 0.500 · Edge: 0.151 · EV/contract: $0.1335 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.026 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.151 | >=0.03 | Model edge +15.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1335 | >0.0 | EV/contract $+0.1335 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.026 | <=0.15 | \|P_A - P_B\| = 0.026 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.200 NBA PROP: Sidy Cissoko pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSCISSOKO91-10`
- Model P: 0.923 · Market P: 0.500 · Edge: 0.423 · EV/contract: $0.4052 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.123 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4227 | >=0.03 | Model edge +42.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4052 | >0.0 | EV/contract $+0.4052 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1227 | <=0.15 | \|P_A - P_B\| = 0.123 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.201 NBA PROP: Ja Morant pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJMORANT1-20`
- Model P: 0.717 · Market P: 0.500 · Edge: 0.217 · EV/contract: $0.1998 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.217 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2173 | >=0.03 | Model edge +21.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1998 | >0.0 | EV/contract $+0.1998 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2173 | <=0.15 | \|P_A - P_B\| = 0.217 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.202 NBA PROP: Jrue Holiday pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJHOLIDAY5-15`
- Model P: 0.977 · Market P: 0.500 · Edge: 0.477 · EV/contract: $0.4592 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.102 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4767 | >=0.03 | Model edge +47.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4592 | >0.0 | EV/contract $+0.4592 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1017 | <=0.15 | \|P_A - P_B\| = 0.102 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.203 NBA PROP: Donovan Clingan pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-10`
- Model P: 0.583 · Market P: 0.500 · Edge: 0.083 · EV/contract: $0.0655 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.083 | >=0.03 | Model edge +8.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0655 | >0.0 | EV/contract $+0.0655 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.017 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.204 NBA PROP: Trae Young reb 5.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.935 · Market P: 0.500 · Edge: 0.435 · EV/contract: $0.4172 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.065 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4347 | >=0.03 | Model edge +43.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4172 | >0.0 | EV/contract $+0.4172 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0653 | <=0.15 | \|P_A - P_B\| = 0.065 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.205 NBA PROP: AJ Dybantsa reb 9.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-10`
- Model P: 0.728 · Market P: 0.500 · Edge: 0.228 · EV/contract: $0.2102 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.028 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2277 | >=0.03 | Model edge +22.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2102 | >0.0 | EV/contract $+0.2102 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0277 | <=0.15 | \|P_A - P_B\| = 0.028 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.206 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.678 · Market P: 0.500 · Edge: 0.178 · EV/contract: $0.1602 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.072 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1777 | >=0.03 | Model edge +17.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1602 | >0.0 | EV/contract $+0.1602 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0723 | <=0.15 | \|P_A - P_B\| = 0.072 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.207 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.647 · Market P: 0.600 · Edge: 0.047 · EV/contract: $0.0305 · Price: $0.60 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.153 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0473 | >=0.03 | Model edge +4.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0305 | >0.0 | EV/contract $+0.0305 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1527 | <=0.15 | \|P_A - P_B\| = 0.153 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.18} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.208 NBA PROP: Trae Young ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.866 · Market P: 0.500 · Edge: 0.366 · EV/contract: $0.3482 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3657 | >=0.03 | Model edge +36.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3482 | >0.0 | EV/contract $+0.3482 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0343 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.209 NBA PROP: Alex Sarr ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASASARR20-4`
- Model P: 0.855 · Market P: 0.500 · Edge: 0.355 · EV/contract: $0.3378 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.045 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3553 | >=0.03 | Model edge +35.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3378 | >0.0 | EV/contract $+0.3378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0447 | <=0.15 | \|P_A - P_B\| = 0.045 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.210 NBA PROP: Toumani Camara ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORTCAMARA33-6`
- Model P: 0.993 · Market P: 0.500 · Edge: 0.493 · EV/contract: $0.4752 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4927 | >=0.03 | Model edge +49.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4752 | >0.0 | EV/contract $+0.4752 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0073 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.211 NBA PROP: Ja Morant ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-PORJMORANT1-2`
- Model P: 0.920 · Market P: 0.500 · Edge: 0.420 · EV/contract: $0.4028 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.220 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4203 | >=0.03 | Model edge +42.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4028 | >0.0 | EV/contract $+0.4028 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2203 | <=0.15 | \|P_A - P_B\| = 0.220 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.212 NBA PROP: Jrue Holiday ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORJHOLIDAY5-6`
- Model P: 0.842 · Market P: 0.500 · Edge: 0.342 · EV/contract: $0.3242 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.217 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3417 | >=0.03 | Model edge +34.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3242 | >0.0 | EV/contract $+0.3242 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2167 | <=0.15 | \|P_A - P_B\| = 0.217 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.213 NBA PROP: Donovan Clingan ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORDCLINGAN23-6`
- Model P: 0.979 · Market P: 0.500 · Edge: 0.479 · EV/contract: $0.4618 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.021 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4793 | >=0.03 | Model edge +47.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4618 | >0.0 | EV/contract $+0.4618 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0207 | <=0.15 | \|P_A - P_B\| = 0.021 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.214 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.355 · Edge: 0.079 · EV/contract: $0.0630 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.079 | >=0.03 | Model edge +7.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.063 | >0.0 | EV/contract $+0.0630 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `29ced03b-029d-5741-ba4b-f14b586fd1c7`)

### 5.215 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.216 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.217 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.395 · Edge: 0.008 · EV/contract: $-0.0090 · Price: $0.40 · Units: 0.250 · Contracts: 6
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0077 | >=0.03 | Model edge +0.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.009 | >0.0 | EV/contract $-0.0090 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 73.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `29ecd9f4-95f9-5fe3-b2de-5d5d7225e61e`)

### 5.218 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.415 · Edge: 0.096 · EV/contract: $0.0794 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0964 | >=0.03 | Model edge +9.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0794 | >0.0 | EV/contract $+0.0794 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.219 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.250 · Edge: 0.425 · EV/contract: $0.4118 · Price: $0.25 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4249 | >=0.03 | Model edge +42.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4118 | >0.0 | EV/contract $+0.4118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.220 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 35384.3, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.221 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.222 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.223 NBA PROP: Trae Young pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-20`
- Model P: 0.703 · Market P: 0.500 · Edge: 0.203 · EV/contract: $0.1855 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.097 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.203 | >=0.03 | Model edge +20.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1855 | >0.0 | EV/contract $+0.1855 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.097 | <=0.15 | \|P_A - P_B\| = 0.097 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `21556df4-b883-5fc2-a2be-9b2da3391a18`)

### 5.224 NBA PROP: Alex Sarr pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASASARR20-10`
- Model P: 0.513 · Market P: 0.500 · Edge: 0.013 · EV/contract: $-0.0048 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0127 | >=0.03 | Model edge +1.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0048 | >0.0 | EV/contract $-0.0048 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0127 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.225 NBA PROP: AJ Dybantsa pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADYBANTSA4-15`
- Model P: 0.701 · Market P: 0.500 · Edge: 0.201 · EV/contract: $0.1838 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.099 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2013 | >=0.03 | Model edge +20.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1838 | >0.0 | EV/contract $+0.1838 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0987 | <=0.15 | \|P_A - P_B\| = 0.099 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `318b3a4d-b2de-538b-a96b-0457ca0cc74d`)

### 5.226 NBA PROP: Anthony Davis pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADAVIS23-25`
- Model P: 0.675 · Market P: 0.500 · Edge: 0.175 · EV/contract: $0.1578 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.050 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1753 | >=0.03 | Model edge +17.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1578 | >0.0 | EV/contract $+0.1578 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0503 | <=0.15 | \|P_A - P_B\| = 0.050 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.227 NBA PROP: Sidy Cissoko pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSCISSOKO91-10`
- Model P: 0.927 · Market P: 0.500 · Edge: 0.427 · EV/contract: $0.4098 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.127 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4273 | >=0.03 | Model edge +42.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4098 | >0.0 | EV/contract $+0.4098 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1273 | <=0.15 | \|P_A - P_B\| = 0.127 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.228 NBA PROP: Ja Morant pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJMORANT1-20`
- Model P: 0.715 · Market P: 0.500 · Edge: 0.215 · EV/contract: $0.1975 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.215 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.215 | >=0.03 | Model edge +21.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1975 | >0.0 | EV/contract $+0.1975 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.215 | <=0.15 | \|P_A - P_B\| = 0.215 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.229 NBA PROP: Jrue Holiday pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJHOLIDAY5-15`
- Model P: 0.982 · Market P: 0.500 · Edge: 0.482 · EV/contract: $0.4642 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.107 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4817 | >=0.03 | Model edge +48.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4642 | >0.0 | EV/contract $+0.4642 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1067 | <=0.15 | \|P_A - P_B\| = 0.107 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.230 NBA PROP: Donovan Clingan pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-10`
- Model P: 0.582 · Market P: 0.500 · Edge: 0.082 · EV/contract: $0.0645 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.018 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.082 | >=0.03 | Model edge +8.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0645 | >0.0 | EV/contract $+0.0645 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.018 | <=0.15 | \|P_A - P_B\| = 0.018 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.231 NBA PROP: Deni Avdija pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDAVDIJA8-20`
- Model P: 0.655 · Market P: 0.500 · Edge: 0.155 · EV/contract: $0.1378 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.145 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1553 | >=0.03 | Model edge +15.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1378 | >0.0 | EV/contract $+0.1378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1447 | <=0.15 | \|P_A - P_B\| = 0.145 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.232 NBA PROP: Trae Young reb 5.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.926 · Market P: 0.500 · Edge: 0.426 · EV/contract: $0.4085 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.074 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.426 | >=0.03 | Model edge +42.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4085 | >0.0 | EV/contract $+0.4085 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.074 | <=0.15 | \|P_A - P_B\| = 0.074 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.233 NBA PROP: AJ Dybantsa reb 9.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-10`
- Model P: 0.724 · Market P: 0.500 · Edge: 0.224 · EV/contract: $0.2068 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.024 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2243 | >=0.03 | Model edge +22.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2068 | >0.0 | EV/contract $+0.2068 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0243 | <=0.15 | \|P_A - P_B\| = 0.024 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.234 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.692 · Market P: 0.500 · Edge: 0.192 · EV/contract: $0.1745 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.058 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.192 | >=0.03 | Model edge +19.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1745 | >0.0 | EV/contract $+0.1745 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.058 | <=0.15 | \|P_A - P_B\| = 0.058 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.235 NBA PROP: Toumani Camara reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORTCAMARA33-8`
- Model P: 0.836 · Market P: 0.500 · Edge: 0.336 · EV/contract: $0.3185 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.064 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.336 | >=0.03 | Model edge +33.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3185 | >0.0 | EV/contract $+0.3185 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.064 | <=0.15 | \|P_A - P_B\| = 0.064 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.236 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.658 · Market P: 0.500 · Edge: 0.158 · EV/contract: $0.1408 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.142 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1583 | >=0.03 | Model edge +15.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1408 | >0.0 | EV/contract $+0.1408 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1417 | <=0.15 | \|P_A - P_B\| = 0.142 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.237 NBA PROP: Deni Avdija reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-PORDAVDIJA8-4`
- Model P: 0.960 · Market P: 0.500 · Edge: 0.460 · EV/contract: $0.4428 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.060 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4603 | >=0.03 | Model edge +46.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4428 | >0.0 | EV/contract $+0.4428 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0603 | <=0.15 | \|P_A - P_B\| = 0.060 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.238 NBA PROP: Trae Young ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.869 · Market P: 0.500 · Edge: 0.369 · EV/contract: $0.3512 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.031 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3687 | >=0.03 | Model edge +36.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3512 | >0.0 | EV/contract $+0.3512 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0313 | <=0.15 | \|P_A - P_B\| = 0.031 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.239 NBA PROP: Alex Sarr ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASASARR20-4`
- Model P: 0.856 · Market P: 0.500 · Edge: 0.356 · EV/contract: $0.3385 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.356 | >=0.03 | Model edge +35.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3385 | >0.0 | EV/contract $+0.3385 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.044 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.240 NBA PROP: AJ Dybantsa ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASADYBANTSA4-2`
- Model P: 0.829 · Market P: 0.500 · Edge: 0.329 · EV/contract: $0.3112 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.071 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3287 | >=0.03 | Model edge +32.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3112 | >0.0 | EV/contract $+0.3112 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0713 | <=0.15 | \|P_A - P_B\| = 0.071 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.241 NBA PROP: Toumani Camara ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORTCAMARA33-6`
- Model P: 0.990 · Market P: 0.500 · Edge: 0.490 · EV/contract: $0.4728 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4903 | >=0.03 | Model edge +49.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4728 | >0.0 | EV/contract $+0.4728 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0097 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.242 NBA PROP: Ja Morant ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-PORJMORANT1-2`
- Model P: 0.915 · Market P: 0.500 · Edge: 0.415 · EV/contract: $0.3978 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.215 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4153 | >=0.03 | Model edge +41.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3978 | >0.0 | EV/contract $+0.3978 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2153 | <=0.15 | \|P_A - P_B\| = 0.215 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.243 NBA PROP: Jrue Holiday ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORJHOLIDAY5-6`
- Model P: 0.844 · Market P: 0.500 · Edge: 0.344 · EV/contract: $0.3262 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.219 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3437 | >=0.03 | Model edge +34.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3262 | >0.0 | EV/contract $+0.3262 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2187 | <=0.15 | \|P_A - P_B\| = 0.219 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.244 NBA PROP: Donovan Clingan ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORDCLINGAN23-6`
- Model P: 0.976 · Market P: 0.500 · Edge: 0.476 · EV/contract: $0.4582 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.024 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4757 | >=0.03 | Model edge +47.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4582 | >0.0 | EV/contract $+0.4582 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0243 | <=0.15 | \|P_A - P_B\| = 0.024 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.245 NBA PROP: Ja Morant reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-8`
- Model P: 0.988 · Market P: 0.495 · Edge: 0.493 · EV/contract: $0.4752 · Price: $0.49 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.012 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4927 | >=0.03 | Model edge +49.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4752 | >0.0 | EV/contract $+0.4752 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0123 | <=0.15 | \|P_A - P_B\| = 0.012 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.99} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.246 NBA PROP: Corey Kispert reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-4`
- Model P: 0.446 · Market P: 0.275 · Edge: 0.171 · EV/contract: $0.1574 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.054 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1713 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1574 | >0.0 | EV/contract $+0.1574 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0537 | <=0.15 | \|P_A - P_B\| = 0.054 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.55} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.247 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.355 · Edge: 0.079 · EV/contract: $0.0630 · Price: $0.35 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.079 | >=0.03 | Model edge +7.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.063 | >0.0 | EV/contract $+0.0630 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `29ced03b-029d-5741-ba4b-f14b586fd1c7`)

### 5.248 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.460 · Edge: 0.015 · EV/contract: $-0.0023 · Price: $0.46 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0151 | >=0.03 | Model edge +1.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0023 | >0.0 | EV/contract $-0.0023 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.019999999999999962} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `e2416283-0f10-52b0-b58c-0b9977ce82eb`)

### 5.249 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.250 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.403 · Market P: 0.395 · Edge: 0.008 · EV/contract: $-0.0090 · Price: $0.40 · Units: 0.250 · Contracts: 6
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0077 | >=0.03 | Model edge +0.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.009 | >0.0 | EV/contract $-0.0090 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 73.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `29ecd9f4-95f9-5fe3-b2de-5d5d7225e61e`)

### 5.251 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.405 · Edge: 0.106 · EV/contract: $0.0896 · Price: $0.41 · Units: 1.500 · Contracts: 37
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1064 | >=0.03 | Model edge +10.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0896 | >0.0 | EV/contract $+0.0896 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `a37ba4a9-06bd-57f7-81d2-5e3f245c3204`)

### 5.252 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.253 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 36848.56, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.254 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: yes · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.589 · Market P: 0.500 · Edge: 0.088 · EV/contract: $0.0710 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0885 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.071 | >0.0 | EV/contract $+0.0710 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 5.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `6817b83a-d271-517c-9acd-50e8574e2859`)

### 5.255 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.256 NBA PROP: Trae Young pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-20`
- Model P: 0.708 · Market P: 0.500 · Edge: 0.208 · EV/contract: $0.1902 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.092 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2077 | >=0.03 | Model edge +20.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1902 | >0.0 | EV/contract $+0.1902 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0923 | <=0.15 | \|P_A - P_B\| = 0.092 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `158a5be4-9639-5b59-9e93-c4d2680ac389`)

### 5.257 NBA PROP: Alex Sarr pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASASARR20-10`
- Model P: 0.517 · Market P: 0.500 · Edge: 0.017 · EV/contract: $-0.0002 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0173 | >=0.03 | Model edge +1.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0002 | >0.0 | EV/contract $-0.0002 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0173 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.258 NBA PROP: AJ Dybantsa pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADYBANTSA4-15`
- Model P: 0.717 · Market P: 0.500 · Edge: 0.217 · EV/contract: $0.1995 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.083 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.217 | >=0.03 | Model edge +21.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1995 | >0.0 | EV/contract $+0.1995 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.083 | <=0.15 | \|P_A - P_B\| = 0.083 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.259 NBA PROP: Anthony Davis pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADAVIS23-25`
- Model P: 0.658 · Market P: 0.500 · Edge: 0.158 · EV/contract: $0.1408 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.033 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1583 | >=0.03 | Model edge +15.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1408 | >0.0 | EV/contract $+0.1408 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0333 | <=0.15 | \|P_A - P_B\| = 0.033 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.260 NBA PROP: Sidy Cissoko pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSCISSOKO91-10`
- Model P: 0.929 · Market P: 0.500 · Edge: 0.429 · EV/contract: $0.4115 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.129 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.429 | >=0.03 | Model edge +42.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4115 | >0.0 | EV/contract $+0.4115 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.129 | <=0.15 | \|P_A - P_B\| = 0.129 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.261 NBA PROP: Ja Morant pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJMORANT1-20`
- Model P: 0.711 · Market P: 0.500 · Edge: 0.211 · EV/contract: $0.1932 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.211 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2107 | >=0.03 | Model edge +21.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1932 | >0.0 | EV/contract $+0.1932 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2107 | <=0.15 | \|P_A - P_B\| = 0.211 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.262 NBA PROP: Jrue Holiday pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJHOLIDAY5-15`
- Model P: 0.975 · Market P: 0.500 · Edge: 0.475 · EV/contract: $0.4572 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4747 | >=0.03 | Model edge +47.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4572 | >0.0 | EV/contract $+0.4572 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0997 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.263 NBA PROP: Donovan Clingan pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-10`
- Model P: 0.581 · Market P: 0.500 · Edge: 0.081 · EV/contract: $0.0635 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.019 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.081 | >=0.03 | Model edge +8.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0635 | >0.0 | EV/contract $+0.0635 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.019 | <=0.15 | \|P_A - P_B\| = 0.019 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.264 NBA PROP: Deni Avdija pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDAVDIJA8-20`
- Model P: 0.653 · Market P: 0.500 · Edge: 0.153 · EV/contract: $0.1355 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.147 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.153 | >=0.03 | Model edge +15.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1355 | >0.0 | EV/contract $+0.1355 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.147 | <=0.15 | \|P_A - P_B\| = 0.147 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.265 NBA PROP: Trae Young reb 5.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.933 · Market P: 0.500 · Edge: 0.433 · EV/contract: $0.4155 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.067 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.433 | >=0.03 | Model edge +43.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4155 | >0.0 | EV/contract $+0.4155 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.067 | <=0.15 | \|P_A - P_B\| = 0.067 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.266 NBA PROP: AJ Dybantsa reb 9.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-10`
- Model P: 0.736 · Market P: 0.500 · Edge: 0.236 · EV/contract: $0.2185 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.236 | >=0.03 | Model edge +23.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2185 | >0.0 | EV/contract $+0.2185 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.036 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.267 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.671 · Market P: 0.500 · Edge: 0.171 · EV/contract: $0.1538 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.079 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1713 | >=0.03 | Model edge +17.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1538 | >0.0 | EV/contract $+0.1538 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0787 | <=0.15 | \|P_A - P_B\| = 0.079 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.268 NBA PROP: Toumani Camara reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORTCAMARA33-8`
- Model P: 0.823 · Market P: 0.500 · Edge: 0.323 · EV/contract: $0.3055 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.077 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.323 | >=0.03 | Model edge +32.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3055 | >0.0 | EV/contract $+0.3055 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.077 | <=0.15 | \|P_A - P_B\| = 0.077 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.269 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.650 · Market P: 0.500 · Edge: 0.150 · EV/contract: $0.1325 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.150 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.15 | >=0.03 | Model edge +15.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1325 | >0.0 | EV/contract $+0.1325 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.15 | <=0.15 | \|P_A - P_B\| = 0.150 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.270 NBA PROP: Deni Avdija reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-PORDAVDIJA8-4`
- Model P: 0.968 · Market P: 0.500 · Edge: 0.468 · EV/contract: $0.4505 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.068 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.468 | >=0.03 | Model edge +46.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4505 | >0.0 | EV/contract $+0.4505 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.068 | <=0.15 | \|P_A - P_B\| = 0.068 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.271 NBA PROP: Trae Young ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASTYOUNG3-6`
- Model P: 0.853 · Market P: 0.500 · Edge: 0.353 · EV/contract: $0.3352 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.047 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3527 | >=0.03 | Model edge +35.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3352 | >0.0 | EV/contract $+0.3352 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0473 | <=0.15 | \|P_A - P_B\| = 0.047 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.272 NBA PROP: Alex Sarr ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASASARR20-4`
- Model P: 0.844 · Market P: 0.500 · Edge: 0.344 · EV/contract: $0.3262 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.056 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3437 | >=0.03 | Model edge +34.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3262 | >0.0 | EV/contract $+0.3262 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0563 | <=0.15 | \|P_A - P_B\| = 0.056 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.273 NBA PROP: AJ Dybantsa ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASADYBANTSA4-2`
- Model P: 0.816 · Market P: 0.500 · Edge: 0.316 · EV/contract: $0.2988 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.084 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3163 | >=0.03 | Model edge +31.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2988 | >0.0 | EV/contract $+0.2988 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0837 | <=0.15 | \|P_A - P_B\| = 0.084 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.274 NBA PROP: Toumani Camara ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORTCAMARA33-6`
- Model P: 0.995 · Market P: 0.500 · Edge: 0.495 · EV/contract: $0.4772 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.005 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4947 | >=0.03 | Model edge +49.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4772 | >0.0 | EV/contract $+0.4772 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0053 | <=0.15 | \|P_A - P_B\| = 0.005 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.275 NBA PROP: Ja Morant ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-PORJMORANT1-2`
- Model P: 0.920 · Market P: 0.500 · Edge: 0.420 · EV/contract: $0.4022 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.220 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4197 | >=0.03 | Model edge +42.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4022 | >0.0 | EV/contract $+0.4022 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2197 | <=0.15 | \|P_A - P_B\| = 0.220 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.276 NBA PROP: Jrue Holiday ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORJHOLIDAY5-6`
- Model P: 0.839 · Market P: 0.500 · Edge: 0.339 · EV/contract: $0.3212 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.214 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3387 | >=0.03 | Model edge +33.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3212 | >0.0 | EV/contract $+0.3212 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2137 | <=0.15 | \|P_A - P_B\| = 0.214 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.277 NBA PROP: Donovan Clingan ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORDCLINGAN23-6`
- Model P: 0.975 · Market P: 0.500 · Edge: 0.475 · EV/contract: $0.4575 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.025 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.475 | >=0.03 | Model edge +47.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4575 | >0.0 | EV/contract $+0.4575 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.025 | <=0.15 | \|P_A - P_B\| = 0.025 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.278 NBA PROP: Ja Morant reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-8`
- Model P: 0.987 · Market P: 0.495 · Edge: 0.492 · EV/contract: $0.4745 · Price: $0.49 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.492 | >=0.03 | Model edge +49.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4745 | >0.0 | EV/contract $+0.4745 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.013 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.99} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.279 NBA PROP: Onyeka Okongwu ast 1.5 (KXNBAAST-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-2`
- Model P: 0.787 · Market P: 0.505 · Edge: 0.282 · EV/contract: $0.2648 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.113 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2823 | >=0.03 | Model edge +28.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2648 | >0.0 | EV/contract $+0.2648 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1127 | <=0.15 | \|P_A - P_B\| = 0.113 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.99} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.280 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.345 · Edge: 0.089 · EV/contract: $0.0732 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0732 | >0.0 | EV/contract $+0.0732 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d3f42799-c3f1-5c04-9809-b2cace315754`)

### 5.281 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.282 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.283 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.595 · Edge: 0.002 · EV/contract: $-0.0146 · Price: $0.59 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0023 | >=0.03 | Model edge +0.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0146 | >0.0 | EV/contract $-0.0146 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.284 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.410 · Edge: 0.101 · EV/contract: $0.0845 · Price: $0.41 · Units: 1.500 · Contracts: 36
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1014 | >=0.03 | Model edge +10.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0845 | >0.0 | EV/contract $+0.0845 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.019999999999999962} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `a37ba4a9-06bd-57f7-81d2-5e3f245c3204`)

### 5.285 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.250 · Edge: 0.425 · EV/contract: $0.4118 · Price: $0.25 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4249 | >=0.03 | Model edge +42.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4118 | >0.0 | EV/contract $+0.4118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 60.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.286 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 37233.86, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.287 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.288 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.289 NBA PROP: Trae Young pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-20`
- Model P: 0.281 · Market P: 0.210 · Edge: 0.071 · EV/contract: $0.0594 · Price: $0.21 · Units: 0.500 · Contracts: 23
- Estimator disagreement (headline confidence): 0.081 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.071 | >=0.03 | Model edge +7.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0594 | >0.0 | EV/contract $+0.0594 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.081 | <=0.15 | \|P_A - P_B\| = 0.081 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.42} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `b1cd88bf-e661-508f-8eaa-523a723a8b84`)

### 5.290 NBA PROP: Alex Sarr pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASASARR20-10`
- Model P: 0.508 · Market P: 0.500 · Edge: 0.008 · EV/contract: $-0.0098 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0077 | >=0.03 | Model edge +0.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0098 | >0.0 | EV/contract $-0.0098 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.291 NBA PROP: AJ Dybantsa pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADYBANTSA4-20`
- Model P: 0.621 · Market P: 0.500 · Edge: 0.121 · EV/contract: $0.1038 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.079 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1213 | >=0.03 | Model edge +12.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1038 | >0.0 | EV/contract $+0.1038 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0787 | <=0.15 | \|P_A - P_B\| = 0.079 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `12b3c4df-4220-5712-b479-a3f213d0127d`)

### 5.292 NBA PROP: Anthony Davis pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADAVIS23-25`
- Model P: 0.673 · Market P: 0.500 · Edge: 0.173 · EV/contract: $0.1555 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.048 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.173 | >=0.03 | Model edge +17.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1555 | >0.0 | EV/contract $+0.1555 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.048 | <=0.15 | \|P_A - P_B\| = 0.048 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.293 NBA PROP: Toumani Camara pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORTCAMARA33-20`
- Model P: 0.639 · Market P: 0.500 · Edge: 0.139 · EV/contract: $0.1215 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.139 | >=0.03 | Model edge +13.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1215 | >0.0 | EV/contract $+0.1215 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.039 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.294 NBA PROP: Scoot Henderson pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSHENDERSON00-20`
- Model P: 0.902 · Market P: 0.500 · Edge: 0.402 · EV/contract: $0.3845 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.002 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.402 | >=0.03 | Model edge +40.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3845 | >0.0 | EV/contract $+0.3845 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.002 | <=0.15 | \|P_A - P_B\| = 0.002 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.295 NBA PROP: Sidy Cissoko pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSCISSOKO91-10`
- Model P: 0.918 · Market P: 0.500 · Edge: 0.418 · EV/contract: $0.4002 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.118 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4177 | >=0.03 | Model edge +41.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4002 | >0.0 | EV/contract $+0.4002 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1177 | <=0.15 | \|P_A - P_B\| = 0.118 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.296 NBA PROP: Ja Morant pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJMORANT1-20`
- Model P: 0.720 · Market P: 0.280 · Edge: 0.440 · EV/contract: $0.4262 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.220 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4403 | >=0.03 | Model edge +44.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4262 | >0.0 | EV/contract $+0.4262 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2203 | <=0.15 | \|P_A - P_B\| = 0.220 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.56} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.297 NBA PROP: Jrue Holiday pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJHOLIDAY5-15`
- Model P: 0.977 · Market P: 0.500 · Edge: 0.477 · EV/contract: $0.4595 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.102 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.477 | >=0.03 | Model edge +47.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4595 | >0.0 | EV/contract $+0.4595 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.102 | <=0.15 | \|P_A - P_B\| = 0.102 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.298 NBA PROP: Donovan Clingan pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-10`
- Model P: 0.569 · Market P: 0.500 · Edge: 0.069 · EV/contract: $0.0512 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.031 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0687 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0512 | >0.0 | EV/contract $+0.0512 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0313 | <=0.15 | \|P_A - P_B\| = 0.031 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.299 NBA PROP: Deni Avdija pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDAVDIJA8-25`
- Model P: 0.640 · Market P: 0.500 · Edge: 0.140 · EV/contract: $0.1225 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.140 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.14 | >=0.03 | Model edge +14.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1225 | >0.0 | EV/contract $+0.1225 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.14 | <=0.15 | \|P_A - P_B\| = 0.140 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.300 NBA PROP: Corey Kispert reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-4`
- Model P: 0.563 · Market P: 0.500 · Edge: 0.063 · EV/contract: $0.0452 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.063 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0627 | >=0.03 | Model edge +6.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0452 | >0.0 | EV/contract $+0.0452 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0627 | <=0.15 | \|P_A - P_B\| = 0.063 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.301 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.678 · Market P: 0.500 · Edge: 0.178 · EV/contract: $0.1602 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.072 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1777 | >=0.03 | Model edge +17.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1602 | >0.0 | EV/contract $+0.1602 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0723 | <=0.15 | \|P_A - P_B\| = 0.072 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.302 NBA PROP: Jrue Holiday reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJHOLIDAY5-4`
- Model P: 0.696 · Market P: 0.265 · Edge: 0.431 · EV/contract: $0.4174 · Price: $0.27 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.054 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.431 | >=0.03 | Model edge +43.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4174 | >0.0 | EV/contract $+0.4174 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.054 | <=0.15 | \|P_A - P_B\| = 0.054 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.51} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.303 NBA PROP: Onyeka Okongwu ast 1.5 (KXNBAAST-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-2`
- Model P: 0.783 · Market P: 0.500 · Edge: 0.283 · EV/contract: $0.2658 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.117 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2833 | >=0.03 | Model edge +28.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2658 | >0.0 | EV/contract $+0.2658 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1167 | <=0.15 | \|P_A - P_B\| = 0.117 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.304 NBA PROP: Trae Young ast 11.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASTYOUNG3-12`
- Model P: 0.766 · Market P: 0.500 · Edge: 0.266 · EV/contract: $0.2488 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.066 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2663 | >=0.03 | Model edge +26.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2488 | >0.0 | EV/contract $+0.2488 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0663 | <=0.15 | \|P_A - P_B\| = 0.066 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.305 NBA PROP: Alex Sarr ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASASARR20-2`
- Model P: 0.587 · Market P: 0.505 · Edge: 0.082 · EV/contract: $0.0648 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.213 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0823 | >=0.03 | Model edge +8.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0648 | >0.0 | EV/contract $+0.0648 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2127 | <=0.15 | \|P_A - P_B\| = 0.213 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.306 NBA PROP: AJ Dybantsa ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASADYBANTSA4-4`
- Model P: 0.592 · Market P: 0.500 · Edge: 0.092 · EV/contract: $0.0742 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.092 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0917 | >=0.03 | Model edge +9.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0742 | >0.0 | EV/contract $+0.0742 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0917 | <=0.15 | \|P_A - P_B\| = 0.092 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.307 NBA PROP: Anthony Davis ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASADAVIS23-4`
- Model P: 0.638 · Market P: 0.500 · Edge: 0.138 · EV/contract: $0.1205 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.138 | >=0.03 | Model edge +13.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1205 | >0.0 | EV/contract $+0.1205 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.013 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.308 NBA PROP: Toumani Camara ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORTCAMARA33-2`
- Model P: 0.529 · Market P: 0.500 · Edge: 0.029 · EV/contract: $0.0115 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.129 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.029 | >=0.03 | Model edge +2.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0115 | >0.0 | EV/contract $+0.0115 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.129 | <=0.15 | \|P_A - P_B\| = 0.129 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.309 NBA PROP: Ja Morant ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORJMORANT1-6`
- Model P: 0.710 · Market P: 0.500 · Edge: 0.210 · EV/contract: $0.1928 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2103 | >=0.03 | Model edge +21.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1928 | >0.0 | EV/contract $+0.1928 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0103 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8799999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.310 NBA PROP: Jrue Holiday ast 5.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORJHOLIDAY5-6`
- Model P: 0.843 · Market P: 0.820 · Edge: 0.023 · EV/contract: $0.0130 · Price: $0.82 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.218 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0233 | >=0.03 | Model edge +2.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.013 | >0.0 | EV/contract $+0.0130 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2183 | <=0.15 | \|P_A - P_B\| = 0.218 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.36} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.311 NBA PROP: Donovan Clingan ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-PORDCLINGAN23-4`
- Model P: 0.858 · Market P: 0.500 · Edge: 0.358 · EV/contract: $0.3408 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.142 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3583 | >=0.03 | Model edge +35.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3408 | >0.0 | EV/contract $+0.3408 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1417 | <=0.15 | \|P_A - P_B\| = 0.142 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.312 NBA PROP: Ja Morant reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-4`
- Model P: 0.690 · Market P: 0.505 · Edge: 0.185 · EV/contract: $0.1675 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.185 | >=0.03 | Model edge +18.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1675 | >0.0 | EV/contract $+0.1675 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.01 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.313 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.345 · Edge: 0.089 · EV/contract: $0.0732 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0732 | >0.0 | EV/contract $+0.0732 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d3f42799-c3f1-5c04-9809-b2cace315754`)

### 5.314 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.460 · Edge: 0.015 · EV/contract: $-0.0023 · Price: $0.46 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0151 | >=0.03 | Model edge +1.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0023 | >0.0 | EV/contract $-0.0023 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.019999999999999962} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `e2416283-0f10-52b0-b58c-0b9977ce82eb`)

### 5.315 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.316 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.595 · Edge: 0.002 · EV/contract: $-0.0146 · Price: $0.59 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0023 | >=0.03 | Model edge +0.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0146 | >0.0 | EV/contract $-0.0146 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.317 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.318 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 406.66, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.319 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 39337.01, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.320 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.321 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.322 NBA PROP: Trae Young pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-20`
- Model P: 0.273 · Market P: 0.215 · Edge: 0.058 · EV/contract: $0.0459 · Price: $0.21 · Units: 0.500 · Contracts: 23
- Estimator disagreement (headline confidence): 0.073 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0577 | >=0.03 | Model edge +5.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0459 | >0.0 | EV/contract $+0.0459 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0727 | <=0.15 | \|P_A - P_B\| = 0.073 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.43} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `cc47feff-0ea6-5ff7-8dd7-20f71cad1870`)

### 5.323 NBA PROP: Alex Sarr pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASASARR20-10`
- Model P: 0.507 · Market P: 0.500 · Edge: 0.007 · EV/contract: $-0.0102 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0073 | >=0.03 | Model edge +0.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0102 | >0.0 | EV/contract $-0.0102 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0073 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.324 NBA PROP: AJ Dybantsa pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADYBANTSA4-20`
- Model P: 0.640 · Market P: 0.500 · Edge: 0.140 · EV/contract: $0.1228 · Price: $0.50 · Units: 1.000 · Contracts: 20
- Estimator disagreement (headline confidence): 0.060 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1403 | >=0.03 | Model edge +14.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1228 | >0.0 | EV/contract $+0.1228 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0597 | <=0.15 | \|P_A - P_B\| = 0.060 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `0a8ddffb-cf0d-51f2-8943-27a28a53592a`)

### 5.325 NBA PROP: Anthony Davis pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-WASADAVIS23-25`
- Model P: 0.661 · Market P: 0.500 · Edge: 0.161 · EV/contract: $0.1432 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1607 | >=0.03 | Model edge +16.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1432 | >0.0 | EV/contract $+0.1432 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0357 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.326 NBA PROP: Toumani Camara pts 19.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORTCAMARA33-20`
- Model P: 0.369 · Market P: 0.110 · Edge: 0.259 · EV/contract: $0.2518 · Price: $0.11 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.031 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2587 | >=0.03 | Model edge +25.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2518 | >0.0 | EV/contract $+0.2518 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0313 | <=0.15 | \|P_A - P_B\| = 0.031 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.22} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.327 NBA PROP: Sidy Cissoko pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORSCISSOKO91-10`
- Model P: 0.919 · Market P: 0.500 · Edge: 0.419 · EV/contract: $0.4015 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.119 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.419 | >=0.03 | Model edge +41.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4015 | >0.0 | EV/contract $+0.4015 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.119 | <=0.15 | \|P_A - P_B\| = 0.119 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.328 NBA PROP: Jrue Holiday pts 14.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORJHOLIDAY5-15`
- Model P: 0.978 · Market P: 0.500 · Edge: 0.478 · EV/contract: $0.4608 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.103 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4783 | >=0.03 | Model edge +47.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4608 | >0.0 | EV/contract $+0.4608 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1033 | <=0.15 | \|P_A - P_B\| = 0.103 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.329 NBA PROP: Donovan Clingan pts 9.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-10`
- Model P: 0.603 · Market P: 0.500 · Edge: 0.103 · EV/contract: $0.0855 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.003 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.103 | >=0.03 | Model edge +10.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0855 | >0.0 | EV/contract $+0.0855 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.003 | <=0.15 | \|P_A - P_B\| = 0.003 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.330 NBA PROP: Deni Avdija pts 24.5 (KXNBAPTS-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PORWAS-PORDAVDIJA8-25`
- Model P: 0.656 · Market P: 0.500 · Edge: 0.156 · EV/contract: $0.1382 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.156 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1557 | >=0.03 | Model edge +15.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1382 | >0.0 | EV/contract $+0.1382 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1557 | <=0.15 | \|P_A - P_B\| = 0.156 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.331 NBA PROP: Ja Morant reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-4`
- Model P: 0.682 · Market P: 0.505 · Edge: 0.177 · EV/contract: $0.1598 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.018 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1773 | >=0.03 | Model edge +17.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1598 | >0.0 | EV/contract $+0.1598 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0177 | <=0.15 | \|P_A - P_B\| = 0.018 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.332 NBA PROP: Corey Kispert reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-4`
- Model P: 0.541 · Market P: 0.500 · Edge: 0.041 · EV/contract: $0.0238 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.041 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0413 | >=0.03 | Model edge +4.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0238 | >0.0 | EV/contract $+0.0238 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0413 | <=0.15 | \|P_A - P_B\| = 0.041 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.333 NBA PROP: Alex Sarr reb 5.5 (KXNBAREB-26DEC26PORWAS) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASASARR20-6`
- Model P: 0.553 · Market P: 0.500 · Edge: 0.053 · EV/contract: $0.0355 · Price: $0.50 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.147 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.053 | >=0.03 | Model edge +5.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0355 | >0.0 | EV/contract $+0.0355 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.147 | <=0.15 | \|P_A - P_B\| = 0.147 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `f05ffffe-5610-5993-8cfd-a820938576b5`)

### 5.334 NBA PROP: AJ Dybantsa reb 9.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-10`
- Model P: 0.737 · Market P: 0.500 · Edge: 0.237 · EV/contract: $0.2195 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.237 | >=0.03 | Model edge +23.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2195 | >0.0 | EV/contract $+0.2195 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.037 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.335 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.697 · Market P: 0.500 · Edge: 0.197 · EV/contract: $0.1792 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.053 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1967 | >=0.03 | Model edge +19.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1792 | >0.0 | EV/contract $+0.1792 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0533 | <=0.15 | \|P_A - P_B\| = 0.053 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.336 NBA PROP: Toumani Camara reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORTCAMARA33-8`
- Model P: 0.843 · Market P: 0.500 · Edge: 0.343 · EV/contract: $0.3255 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.057 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.343 | >=0.03 | Model edge +34.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3255 | >0.0 | EV/contract $+0.3255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.057 | <=0.15 | \|P_A - P_B\| = 0.057 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.337 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.647 · Market P: 0.500 · Edge: 0.147 · EV/contract: $0.1298 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.153 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1473 | >=0.03 | Model edge +14.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1298 | >0.0 | EV/contract $+0.1298 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1527 | <=0.15 | \|P_A - P_B\| = 0.153 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.338 NBA PROP: Sidy Cissoko reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSCISSOKO91-4`
- Model P: 0.587 · Market P: 0.500 · Edge: 0.087 · EV/contract: $0.0692 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.087 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0867 | >=0.03 | Model edge +8.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0692 | >0.0 | EV/contract $+0.0692 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0867 | <=0.15 | \|P_A - P_B\| = 0.087 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.339 NBA PROP: Jrue Holiday reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJHOLIDAY5-4`
- Model P: 0.706 · Market P: 0.280 · Edge: 0.426 · EV/contract: $0.4119 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.426 | >=0.03 | Model edge +42.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4119 | >0.0 | EV/contract $+0.4119 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.044 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.340 NBA PROP: Donovan Clingan reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORDCLINGAN23-12`
- Model P: 0.713 · Market P: 0.325 · Edge: 0.388 · EV/contract: $0.3726 · Price: $0.33 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.388 | >=0.03 | Model edge +38.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3726 | >0.0 | EV/contract $+0.3726 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.013 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.53} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.341 NBA PROP: Deni Avdija reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-PORDAVDIJA8-8`
- Model P: 0.663 · Market P: 0.500 · Edge: 0.163 · EV/contract: $0.1458 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.137 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1633 | >=0.03 | Model edge +16.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1458 | >0.0 | EV/contract $+0.1458 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1367 | <=0.15 | \|P_A - P_B\| = 0.137 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.342 NBA PROP: Onyeka Okongwu ast 1.5 (KXNBAAST-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-2`
- Model P: 0.786 · Market P: 0.500 · Edge: 0.286 · EV/contract: $0.2688 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.114 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2863 | >=0.03 | Model edge +28.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2688 | >0.0 | EV/contract $+0.2688 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1137 | <=0.15 | \|P_A - P_B\| = 0.114 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.343 NBA PROP: Trae Young ast 11.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASTYOUNG3-12`
- Model P: 0.245 · Market P: 0.080 · Edge: 0.165 · EV/contract: $0.1595 · Price: $0.08 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.055 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1647 | >=0.03 | Model edge +16.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1595 | >0.0 | EV/contract $+0.1595 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0553 | <=0.15 | \|P_A - P_B\| = 0.055 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.16} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.344 NBA PROP: Alex Sarr ast 1.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PORWAS-WASASARR20-2`
- Model P: 0.593 · Market P: 0.505 · Edge: 0.088 · EV/contract: $0.0705 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.207 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.088 | >=0.03 | Model edge +8.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0705 | >0.0 | EV/contract $+0.0705 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.207 | <=0.15 | \|P_A - P_B\| = 0.207 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.345 NBA PROP: AJ Dybantsa ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASADYBANTSA4-4`
- Model P: 0.580 · Market P: 0.500 · Edge: 0.080 · EV/contract: $0.0622 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.080 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0797 | >=0.03 | Model edge +8.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0622 | >0.0 | EV/contract $+0.0622 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0797 | <=0.15 | \|P_A - P_B\| = 0.080 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.346 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.345 · Edge: 0.089 · EV/contract: $0.0732 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0732 | >0.0 | EV/contract $+0.0732 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d3f42799-c3f1-5c04-9809-b2cace315754`)

### 5.347 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.348 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.405 · Edge: 0.027 · EV/contract: $0.0100 · Price: $0.41 · Units: 1.000 · Contracts: 24
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0268 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.01 | >0.0 | EV/contract $+0.0100 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `c5da1caf-182d-5280-98a1-d042829f8aa7`)

### 5.349 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.595 · Edge: 0.002 · EV/contract: $-0.0146 · Price: $0.59 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0023 | >=0.03 | Model edge +0.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0146 | >0.0 | EV/contract $-0.0146 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.350 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.351 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 603.46, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.352 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 40911.16, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.353 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.354 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.355 NBA PROP: Miles Bridges pts 19.5 (KXNBAPTS-26DEC26PHXDAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-20`
- Model P: 0.702 · Market P: 0.500 · Edge: 0.202 · EV/contract: $0.1842 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.002 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2017 | >=0.03 | Model edge +20.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1842 | >0.0 | EV/contract $+0.1842 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0017 | <=0.15 | \|P_A - P_B\| = 0.002 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `a0130ac5-8c67-5b2b-b523-7712e88636ec`)

### 5.356 NBA PROP: Khaman Maluach pts 9.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-10`
- Model P: 0.737 · Market P: 0.500 · Edge: 0.237 · EV/contract: $0.2195 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.237 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.237 | >=0.03 | Model edge +23.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2195 | >0.0 | EV/contract $+0.2195 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.237 | <=0.15 | \|P_A - P_B\| = 0.237 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.357 NBA PROP: Dejounte Murray pts 9.5 (KXNBAPTS-26DEC26PHXDAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXDMURRAY5-10`
- Model P: 0.555 · Market P: 0.500 · Edge: 0.055 · EV/contract: $0.0375 · Price: $0.50 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.055 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.055 | >=0.03 | Model edge +5.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0375 | >0.0 | EV/contract $+0.0375 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.055 | <=0.15 | \|P_A - P_B\| = 0.055 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `6924f43d-6e8a-579e-92f3-6daaff2688b6`)

### 5.358 NBA PROP: Devin Booker pts 34.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-35`
- Model P: 0.672 · Market P: 0.500 · Edge: 0.172 · EV/contract: $0.1542 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.028 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1717 | >=0.03 | Model edge +17.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1542 | >0.0 | EV/contract $+0.1542 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0283 | <=0.15 | \|P_A - P_B\| = 0.028 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.359 NBA PROP: Morez Johnson Jr. reb 5.5 (KXNBAREB-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-6`
- Model P: 0.510 · Market P: 0.500 · Edge: 0.010 · EV/contract: $-0.0072 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.110 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0103 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0072 | >0.0 | EV/contract $-0.0072 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1103 | <=0.15 | \|P_A - P_B\| = 0.110 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.360 NBA PROP: Ja Morant reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-4`
- Model P: 0.701 · Market P: 0.505 · Edge: 0.196 · EV/contract: $0.1782 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.001 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1957 | >=0.03 | Model edge +19.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1782 | >0.0 | EV/contract $+0.1782 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0007 | <=0.15 | \|P_A - P_B\| = 0.001 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.361 NBA PROP: Corey Kispert reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-4`
- Model P: 0.550 · Market P: 0.500 · Edge: 0.050 · EV/contract: $0.0325 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.050 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.05 | >=0.03 | Model edge +5.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0325 | >0.0 | EV/contract $+0.0325 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.05 | <=0.15 | \|P_A - P_B\| = 0.050 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.362 NBA PROP: Trae Young reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASTYOUNG3-4`
- Model P: 0.711 · Market P: 0.500 · Edge: 0.211 · EV/contract: $0.1935 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.089 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.211 | >=0.03 | Model edge +21.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1935 | >0.0 | EV/contract $+0.1935 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.089 | <=0.15 | \|P_A - P_B\| = 0.089 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.363 NBA PROP: Alex Sarr reb 5.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASASARR20-6`
- Model P: 0.540 · Market P: 0.500 · Edge: 0.040 · EV/contract: $0.0228 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.160 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0403 | >=0.03 | Model edge +4.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0228 | >0.0 | EV/contract $+0.0228 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1597 | <=0.15 | \|P_A - P_B\| = 0.160 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.364 NBA PROP: AJ Dybantsa reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-8`
- Model P: 0.510 · Market P: 0.500 · Edge: 0.010 · EV/contract: $-0.0075 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.01 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0075 | >0.0 | EV/contract $-0.0075 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.01 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.365 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.677 · Market P: 0.500 · Edge: 0.177 · EV/contract: $0.1598 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.073 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1773 | >=0.03 | Model edge +17.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1598 | >0.0 | EV/contract $+0.1598 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0727 | <=0.15 | \|P_A - P_B\| = 0.073 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.366 NBA PROP: Toumani Camara reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORTCAMARA33-8`
- Model P: 0.843 · Market P: 0.500 · Edge: 0.343 · EV/contract: $0.3252 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.057 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3427 | >=0.03 | Model edge +34.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3252 | >0.0 | EV/contract $+0.3252 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0573 | <=0.15 | \|P_A - P_B\| = 0.057 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.367 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.663 · Market P: 0.500 · Edge: 0.163 · EV/contract: $0.1455 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.137 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.163 | >=0.03 | Model edge +16.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1455 | >0.0 | EV/contract $+0.1455 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.137 | <=0.15 | \|P_A - P_B\| = 0.137 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.368 NBA PROP: Sidy Cissoko reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSCISSOKO91-4`
- Model P: 0.594 · Market P: 0.495 · Edge: 0.099 · EV/contract: $0.0812 · Price: $0.49 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.094 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0987 | >=0.03 | Model edge +9.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0812 | >0.0 | EV/contract $+0.0812 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0937 | <=0.15 | \|P_A - P_B\| = 0.094 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.9099999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.369 NBA PROP: Jrue Holiday reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJHOLIDAY5-4`
- Model P: 0.698 · Market P: 0.500 · Edge: 0.198 · EV/contract: $0.1805 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.052 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.198 | >=0.03 | Model edge +19.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1805 | >0.0 | EV/contract $+0.1805 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.052 | <=0.15 | \|P_A - P_B\| = 0.052 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.370 NBA PROP: Donovan Clingan reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORDCLINGAN23-12`
- Model P: 0.709 · Market P: 0.325 · Edge: 0.384 · EV/contract: $0.3690 · Price: $0.33 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.009 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3843 | >=0.03 | Model edge +38.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.369 | >0.0 | EV/contract $+0.3690 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0093 | <=0.15 | \|P_A - P_B\| = 0.009 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.53} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.371 NBA PROP: Deni Avdija reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-PORDAVDIJA8-8`
- Model P: 0.655 · Market P: 0.500 · Edge: 0.155 · EV/contract: $0.1378 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.145 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1553 | >=0.03 | Model edge +15.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1378 | >0.0 | EV/contract $+0.1378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1447 | <=0.15 | \|P_A - P_B\| = 0.145 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.372 NBA PROP: Miles Bridges ast 1.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26PHXDAL-PHXMBRIDGES22-2`
- Model P: 0.576 · Market P: 0.500 · Edge: 0.076 · EV/contract: $0.0588 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.124 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0763 | >=0.03 | Model edge +7.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0588 | >0.0 | EV/contract $+0.0588 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1237 | <=0.15 | \|P_A - P_B\| = 0.124 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.373 NBA PROP: Dejounte Murray ast 3.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PHXDAL-PHXDMURRAY5-4`
- Model P: 0.655 · Market P: 0.500 · Edge: 0.155 · EV/contract: $0.1372 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1547 | >=0.03 | Model edge +15.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1372 | >0.0 | EV/contract $+0.1372 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0297 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.374 NBA PROP: Devin Booker ast 5.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PHXDAL-PHXDBOOKER15-6`
- Model P: 0.717 · Market P: 0.500 · Edge: 0.217 · EV/contract: $0.1992 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2167 | >=0.03 | Model edge +21.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1992 | >0.0 | EV/contract $+0.1992 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0167 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.375 NBA PROP: Zaccharie Risacher ast 3.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PHXDAL-DALZRISACHER10-4`
- Model P: 0.983 · Market P: 0.500 · Edge: 0.483 · EV/contract: $0.4658 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4833 | >=0.03 | Model edge +48.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4658 | >0.0 | EV/contract $+0.4658 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0167 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.376 NBA PROP: Morez Johnson Jr. ast 3.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PHXDAL-DALMJOHNSON14-4`
- Model P: 0.877 · Market P: 0.500 · Edge: 0.377 · EV/contract: $0.3598 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3773 | >=0.03 | Model edge +37.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3598 | >0.0 | EV/contract $+0.3598 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0227 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.377 NBA PROP: Daniel Gafford ast 3.5 (KXNBAAST-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PHXDAL-DALDGAFFORD21-4`
- Model P: 0.772 · Market P: 0.500 · Edge: 0.272 · EV/contract: $0.2548 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.072 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2723 | >=0.03 | Model edge +27.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2548 | >0.0 | EV/contract $+0.2548 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0723 | <=0.15 | \|P_A - P_B\| = 0.072 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.378 NBA PROP: Onyeka Okongwu ast 1.5 (KXNBAAST-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-2`
- Model P: 0.789 · Market P: 0.500 · Edge: 0.289 · EV/contract: $0.2715 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.111 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.289 | >=0.03 | Model edge +28.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2715 | >0.0 | EV/contract $+0.2715 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.111 | <=0.15 | \|P_A - P_B\| = 0.111 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.379 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.345 · Edge: 0.089 · EV/contract: $0.0732 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0732 | >0.0 | EV/contract $+0.0732 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d3f42799-c3f1-5c04-9809-b2cace315754`)

### 5.380 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.381 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.395 · Edge: 0.037 · EV/contract: $0.0201 · Price: $0.40 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0368 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0201 | >0.0 | EV/contract $+0.0201 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `abec4243-11ca-571e-a01a-53394e4ee18a`)

### 5.382 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **NO_TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.595 · Edge: 0.002 · EV/contract: $-0.0146 · Price: $0.59 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0023 | >=0.03 | Model edge +0.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0146 | >0.0 | EV/contract $-0.0146 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.383 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.384 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 821.75, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.385 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44552.57, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.386 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.387 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.388 NBA PROP: Miles Bridges pts 19.5 (KXNBAPTS-26DEC26PHXDAL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-20`
- Model P: 0.696 · Market P: 0.500 · Edge: 0.196 · EV/contract: $0.1782 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.004 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1957 | >=0.03 | Model edge +19.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1782 | >0.0 | EV/contract $+0.1782 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0043 | <=0.15 | \|P_A - P_B\| = 0.004 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2da511d1-04e9-5817-a8f7-3f49a698bdc1`)

### 5.389 NBA PROP: Khaman Maluach pts 9.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-10`
- Model P: 0.739 · Market P: 0.500 · Edge: 0.239 · EV/contract: $0.2212 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.239 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2387 | >=0.03 | Model edge +23.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2212 | >0.0 | EV/contract $+0.2212 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2387 | <=0.15 | \|P_A - P_B\| = 0.239 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.390 NBA PROP: Ryan Dunn reb 3.5 (KXNBAREB-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PHXDAL-PHXRDUNN0-4`
- Model P: 0.609 · Market P: 0.500 · Edge: 0.109 · EV/contract: $0.0912 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.009 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1087 | >=0.03 | Model edge +10.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0912 | >0.0 | EV/contract $+0.0912 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0087 | <=0.15 | \|P_A - P_B\| = 0.009 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.391 NBA PROP: Ryan Kalkbrenner reb 7.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-8`
- Model P: 0.715 · Market P: 0.500 · Edge: 0.215 · EV/contract: $0.1978 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.015 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2153 | >=0.03 | Model edge +21.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1978 | >0.0 | EV/contract $+0.1978 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0153 | <=0.15 | \|P_A - P_B\| = 0.015 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.392 NBA PROP: Naz Reid reb 9.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-CHANREID0-10`
- Model P: 0.539 · Market P: 0.500 · Edge: 0.039 · EV/contract: $0.0218 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.161 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0393 | >=0.03 | Model edge +3.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0218 | >0.0 | EV/contract $+0.0218 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1607 | <=0.15 | \|P_A - P_B\| = 0.161 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.393 NBA PROP: Brandon Miller reb 5.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-CHABMILLER24-6`
- Model P: 0.569 · Market P: 0.500 · Edge: 0.069 · EV/contract: $0.0512 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.231 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0687 | >=0.03 | Model edge +6.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0512 | >0.0 | EV/contract $+0.0512 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2313 | <=0.15 | \|P_A - P_B\| = 0.231 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.394 NBA PROP: Morez Johnson Jr. reb 5.5 (KXNBAREB-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-6`
- Model P: 0.507 · Market P: 0.500 · Edge: 0.007 · EV/contract: $-0.0108 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.093 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0067 | >=0.03 | Model edge +0.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0108 | >0.0 | EV/contract $-0.0108 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0933 | <=0.15 | \|P_A - P_B\| = 0.093 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.395 NBA PROP: Ja Morant reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJMORANT1-4`
- Model P: 0.699 · Market P: 0.505 · Edge: 0.194 · EV/contract: $0.1765 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.001 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.194 | >=0.03 | Model edge +19.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1765 | >0.0 | EV/contract $+0.1765 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.001 | <=0.15 | \|P_A - P_B\| = 0.001 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8899999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.396 NBA PROP: Onyeka Okongwu reb 7.5 (KXNBAREB-26DEC26CHAATL) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-8`
- Model P: 0.568 · Market P: 0.500 · Edge: 0.068 · EV/contract: $0.0502 · Price: $0.50 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.068 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0677 | >=0.03 | Model edge +6.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0502 | >0.0 | EV/contract $+0.0502 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0677 | <=0.15 | \|P_A - P_B\| = 0.068 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `d7f6318c-a525-54e5-9d8e-f48f4a0a91c3`)

### 5.397 NBA PROP: Nickeil Alexander-Walker reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26CHAATL-ATLNALEXANDERWALKER7-4`
- Model P: 0.576 · Market P: 0.500 · Edge: 0.076 · EV/contract: $0.0585 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.124 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.076 | >=0.03 | Model edge +7.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0585 | >0.0 | EV/contract $+0.0585 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.124 | <=0.15 | \|P_A - P_B\| = 0.124 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.398 NBA PROP: Luguentz Dort reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLLDORT0-4`
- Model P: 0.513 · Market P: 0.500 · Edge: 0.013 · EV/contract: $-0.0048 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.112 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0127 | >=0.03 | Model edge +1.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0048 | >0.0 | EV/contract $-0.0048 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1123 | <=0.15 | \|P_A - P_B\| = 0.112 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.399 NBA PROP: Kingston Flemings reb 3.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLKFLEMINGS4-4`
- Model P: 0.500 · Market P: 0.500 · Edge: 0.000 · EV/contract: $-0.0175 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0 | >=0.03 | Model edge +0.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0175 | >0.0 | EV/contract $-0.0175 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.400 NBA PROP: Dyson Daniels reb 7.5 (KXNBAREB-26DEC26CHAATL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-8`
- Model P: 0.606 · Market P: 0.500 · Edge: 0.106 · EV/contract: $0.0885 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.106 | >=0.03 | Model edge +10.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0885 | >0.0 | EV/contract $+0.0885 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.006 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.401 NBA PROP: Trae Young reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASTYOUNG3-4`
- Model P: 0.713 · Market P: 0.500 · Edge: 0.213 · EV/contract: $0.1952 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.087 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2127 | >=0.03 | Model edge +21.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1952 | >0.0 | EV/contract $+0.1952 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0873 | <=0.15 | \|P_A - P_B\| = 0.087 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.402 NBA PROP: Alex Sarr reb 5.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASASARR20-6`
- Model P: 0.538 · Market P: 0.500 · Edge: 0.038 · EV/contract: $0.0205 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.162 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.038 | >=0.03 | Model edge +3.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0205 | >0.0 | EV/contract $+0.0205 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.162 | <=0.15 | \|P_A - P_B\| = 0.162 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.403 NBA PROP: AJ Dybantsa reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-WASADYBANTSA4-8`
- Model P: 0.509 · Market P: 0.500 · Edge: 0.009 · EV/contract: $-0.0082 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.009 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0093 | >=0.03 | Model edge +0.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0082 | >0.0 | EV/contract $-0.0082 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0093 | <=0.15 | \|P_A - P_B\| = 0.009 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.404 NBA PROP: Anthony Davis reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-WASADAVIS23-12`
- Model P: 0.686 · Market P: 0.500 · Edge: 0.186 · EV/contract: $0.1688 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.064 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1863 | >=0.03 | Model edge +18.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1688 | >0.0 | EV/contract $+0.1688 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0637 | <=0.15 | \|P_A - P_B\| = 0.064 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.405 NBA PROP: Toumani Camara reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORTCAMARA33-8`
- Model P: 0.831 · Market P: 0.500 · Edge: 0.331 · EV/contract: $0.3132 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3307 | >=0.03 | Model edge +33.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3132 | >0.0 | EV/contract $+0.3132 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0693 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.406 NBA PROP: Scoot Henderson reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSHENDERSON00-4`
- Model P: 0.661 · Market P: 0.500 · Edge: 0.161 · EV/contract: $0.1438 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.139 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1613 | >=0.03 | Model edge +16.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1438 | >0.0 | EV/contract $+0.1438 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1387 | <=0.15 | \|P_A - P_B\| = 0.139 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.407 NBA PROP: Sidy Cissoko reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORSCISSOKO91-4`
- Model P: 0.575 · Market P: 0.500 · Edge: 0.075 · EV/contract: $0.0578 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.075 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0753 | >=0.03 | Model edge +7.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0578 | >0.0 | EV/contract $+0.0578 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0753 | <=0.15 | \|P_A - P_B\| = 0.075 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.8999999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.408 NBA PROP: Jrue Holiday reb 3.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORJHOLIDAY5-4`
- Model P: 0.695 · Market P: 0.500 · Edge: 0.195 · EV/contract: $0.1775 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.055 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.195 | >=0.03 | Model edge +19.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1775 | >0.0 | EV/contract $+0.1775 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.055 | <=0.15 | \|P_A - P_B\| = 0.055 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.409 NBA PROP: Donovan Clingan reb 11.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26PORWAS-PORDCLINGAN23-12`
- Model P: 0.710 · Market P: 0.325 · Edge: 0.385 · EV/contract: $0.3696 · Price: $0.33 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.385 | >=0.03 | Model edge +38.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3696 | >0.0 | EV/contract $+0.3696 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.01 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.53} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.410 NBA PROP: Deni Avdija reb 7.5 (KXNBAREB-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26PORWAS-PORDAVDIJA8-8`
- Model P: 0.665 · Market P: 0.500 · Edge: 0.165 · EV/contract: $0.1472 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.135 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1647 | >=0.03 | Model edge +16.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1472 | >0.0 | EV/contract $+0.1472 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1353 | <=0.15 | \|P_A - P_B\| = 0.135 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.411 NBA PROP: AJ Dybantsa ast 3.5 (KXNBAAST-26DEC26PORWAS) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAAST-26DEC26PORWAS-WASADYBANTSA4-4`
- Model P: 0.604 · Market P: 0.495 · Edge: 0.109 · EV/contract: $0.0912 · Price: $0.49 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.104 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1087 | >=0.03 | Model edge +10.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0912 | >0.0 | EV/contract $+0.0912 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1037 | <=0.15 | \|P_A - P_B\| = 0.104 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.9099999999999999} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.412 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.345 · Edge: 0.089 · EV/contract: $0.0732 · Price: $0.34 · Units: 1.000 · Contracts: 28
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.089 | >=0.03 | Model edge +8.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0732 | >0.0 | EV/contract $+0.0732 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d3f42799-c3f1-5c04-9809-b2cace315754`)

### 5.413 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.414 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.395 · Edge: 0.037 · EV/contract: $0.0201 · Price: $0.40 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0368 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0201 | >0.0 | EV/contract $+0.0201 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `abec4243-11ca-571e-a01a-53394e4ee18a`)

### 5.415 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.590 · Edge: 0.007 · EV/contract: $-0.0096 · Price: $0.59 · Units: 0.250 · Contracts: 4
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0073 | >=0.03 | Model edge +0.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0096 | >0.0 | EV/contract $-0.0096 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `2a664aad-b629-57a5-b990-85e86841ddbb`)

### 5.416 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.417 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 703.64, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.418 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 45462.81, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.419 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 5.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.420 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.421 NBA PROP: Ivica Zubac pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDIZUBAC40-20`
- Model P: 0.887 · Market P: 0.500 · Edge: 0.387 · EV/contract: $0.3692 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.013 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3867 | >=0.03 | Model edge +38.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3692 | >0.0 | EV/contract $+0.3692 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0133 | <=0.15 | \|P_A - P_B\| = 0.013 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `c0d55994-7094-5d96-9c6e-09f1cc997033`)

### 5.422 NBA PROP: Yves Missi pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPYMISSI21-5`
- Model P: 0.625 · Market P: 0.500 · Edge: 0.125 · EV/contract: $0.1072 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.025 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1247 | >=0.03 | Model edge +12.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1072 | >0.0 | EV/contract $+0.1072 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0247 | <=0.15 | \|P_A - P_B\| = 0.025 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.423 NBA PROP: Day'Ron Sharpe pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDSHARPE20-5`
- Model P: 0.831 · Market P: 0.500 · Edge: 0.331 · EV/contract: $0.3138 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.054 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3313 | >=0.03 | Model edge +33.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3138 | >0.0 | EV/contract $+0.3138 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0536 | <=0.15 | \|P_A - P_B\| = 0.054 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.424 NBA PROP: Lauri Markkanen pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTALMARKKANEN23-20`
- Model P: 0.642 · Market P: 0.500 · Edge: 0.142 · EV/contract: $0.1248 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.071 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1423 | >=0.03 | Model edge +14.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1248 | >0.0 | EV/contract $+0.1248 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0709 | <=0.15 | \|P_A - P_B\| = 0.071 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.425 NBA PROP: Keyonte George pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAKGEORGE3-20`
- Model P: 0.586 · Market P: 0.500 · Edge: 0.086 · EV/contract: $0.0685 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.014 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.086 | >=0.03 | Model edge +8.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0685 | >0.0 | EV/contract $+0.0685 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.014 | <=0.15 | \|P_A - P_B\| = 0.014 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.426 NBA PROP: Jaren Jackson Jr. pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAJJACKSON20-15`
- Model P: 0.739 · Market P: 0.500 · Edge: 0.239 · EV/contract: $0.2215 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.061 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.239 | >=0.03 | Model edge +23.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2215 | >0.0 | EV/contract $+0.2215 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.061 | <=0.15 | \|P_A - P_B\| = 0.061 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.427 NBA PROP: Ace Bailey pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAABAILEY19-15`
- Model P: 0.723 · Market P: 0.500 · Edge: 0.223 · EV/contract: $0.2055 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.123 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.223 | >=0.03 | Model edge +22.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2055 | >0.0 | EV/contract $+0.2055 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.123 | <=0.15 | \|P_A - P_B\| = 0.123 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.428 NBA PROP: Pascal Siakam pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDPSIAKAM43-25`
- Model P: 0.676 · Market P: 0.500 · Edge: 0.176 · EV/contract: $0.1582 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.224 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1757 | >=0.03 | Model edge +17.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1582 | >0.0 | EV/contract $+0.1582 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2243 | <=0.15 | \|P_A - P_B\| = 0.224 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.429 NBA PROP: Obi Toppin pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDOTOPPIN1-15`
- Model P: 0.710 · Market P: 0.500 · Edge: 0.210 · EV/contract: $0.1922 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.010 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2097 | >=0.03 | Model edge +21.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1922 | >0.0 | EV/contract $+0.1922 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0097 | <=0.15 | \|P_A - P_B\| = 0.010 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.430 NBA PROP: Aaron Nesmith pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANESMITH23-15`
- Model P: 0.727 · Market P: 0.500 · Edge: 0.227 · EV/contract: $0.2092 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.027 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2267 | >=0.03 | Model edge +22.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2092 | >0.0 | EV/contract $+0.2092 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0267 | <=0.15 | \|P_A - P_B\| = 0.027 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.431 NBA PROP: Andrew Nembhard pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANEMBHARD2-15`
- Model P: 0.940 · Market P: 0.500 · Edge: 0.440 · EV/contract: $0.4222 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4397 | >=0.03 | Model edge +44.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4222 | >0.0 | EV/contract $+0.4222 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0397 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.432 NBA PROP: Miles Bridges pts 19.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-20`
- Model P: 0.707 · Market P: 0.500 · Edge: 0.207 · EV/contract: $0.1895 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.207 | >=0.03 | Model edge +20.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1895 | >0.0 | EV/contract $+0.1895 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.007 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.433 NBA PROP: Khaman Maluach pts 4.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-5`
- Model P: 0.840 · Market P: 0.500 · Edge: 0.340 · EV/contract: $0.3225 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.340 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.34 | >=0.03 | Model edge +34.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3225 | >0.0 | EV/contract $+0.3225 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.34 | <=0.15 | \|P_A - P_B\| = 0.340 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.434 NBA PROP: Lauri Markkanen reb 7.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTALMARKKANEN23-8`
- Model P: 0.808 · Market P: 0.500 · Edge: 0.308 · EV/contract: $0.2902 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.050 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3077 | >=0.03 | Model edge +30.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2902 | >0.0 | EV/contract $+0.2902 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0495 | <=0.15 | \|P_A - P_B\| = 0.049 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.435 NBA PROP: Jaren Jackson Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-UTAJJACKSON20-4`
- Model P: 0.514 · Market P: 0.500 · Edge: 0.014 · EV/contract: $-0.0032 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.086 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0143 | >=0.03 | Model edge +1.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0032 | >0.0 | EV/contract $-0.0032 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0857 | <=0.15 | \|P_A - P_B\| = 0.086 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.436 NBA PROP: Brice Sensabaugh reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-UTABSENSABAUGH28-4`
- Model P: 0.627 · Market P: 0.500 · Edge: 0.127 · EV/contract: $0.1092 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.127 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1267 | >=0.03 | Model edge +12.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1092 | >0.0 | EV/contract $+0.1092 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1267 | <=0.15 | \|P_A - P_B\| = 0.127 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.437 NBA PROP: Pascal Siakam reb 5.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDPSIAKAM43-6`
- Model P: 0.729 · Market P: 0.500 · Edge: 0.229 · EV/contract: $0.2118 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.029 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2293 | >=0.03 | Model edge +22.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2118 | >0.0 | EV/contract $+0.2118 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0293 | <=0.15 | \|P_A - P_B\| = 0.029 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.438 NBA PROP: Obi Toppin reb 5.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDOTOPPIN1-6`
- Model P: 0.743 · Market P: 0.500 · Edge: 0.243 · EV/contract: $0.2252 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.057 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2427 | >=0.03 | Model edge +24.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2252 | >0.0 | EV/contract $+0.2252 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0573 | <=0.15 | \|P_A - P_B\| = 0.057 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.439 NBA PROP: Kelly Oubre Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-INDKOUBRE10-4`
- Model P: 0.536 · Market P: 0.500 · Edge: 0.036 · EV/contract: $0.0182 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0357 | >=0.03 | Model edge +3.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0182 | >0.0 | EV/contract $+0.0182 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0357 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.440 NBA PROP: Ivica Zubac reb 11.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDIZUBAC40-12`
- Model P: 0.635 · Market P: 0.500 · Edge: 0.135 · EV/contract: $0.1172 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.035 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1347 | >=0.03 | Model edge +13.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1172 | >0.0 | EV/contract $+0.1172 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0347 | <=0.15 | \|P_A - P_B\| = 0.035 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.441 NBA PROP: Aaron Nesmith reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-INDANESMITH23-4`
- Model P: 0.508 · Market P: 0.500 · Edge: 0.008 · EV/contract: $-0.0098 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.092 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0077 | >=0.03 | Model edge +0.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0098 | >0.0 | EV/contract $-0.0098 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0923 | <=0.15 | \|P_A - P_B\| = 0.092 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.442 NBA PROP: Andrew Nembhard reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDANEMBHARD2-4`
- Model P: 0.602 · Market P: 0.500 · Edge: 0.102 · EV/contract: $0.0845 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.002 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.102 | >=0.03 | Model edge +10.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0845 | >0.0 | EV/contract $+0.0845 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.002 | <=0.15 | \|P_A - P_B\| = 0.002 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.443 NBA PROP: Zion Williamson reb 5.5 (KXNBAREB-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26NOPBKN-NOPZWILLIAMSON1-6`
- Model P: 0.609 · Market P: 0.500 · Edge: 0.109 · EV/contract: $0.0915 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.169 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.109 | >=0.03 | Model edge +10.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0915 | >0.0 | EV/contract $+0.0915 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1688 | <=0.15 | \|P_A - P_B\| = 0.169 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.444 NBA PROP: Yves Missi reb 5.5 (KXNBAREB-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26NOPBKN-NOPYMISSI21-6`
- Model P: 0.586 · Market P: 0.500 · Edge: 0.086 · EV/contract: $0.0688 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.014 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0863 | >=0.03 | Model edge +8.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0688 | >0.0 | EV/contract $+0.0688 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0137 | <=0.15 | \|P_A - P_B\| = 0.014 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.445 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.335 · Edge: 0.099 · EV/contract: $0.0834 · Price: $0.34 · Units: 1.000 · Contracts: 29
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.099 | >=0.03 | Model edge +9.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0834 | >0.0 | EV/contract $+0.0834 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `dbee7602-b348-5946-9b6b-9068a03fa696`)

### 5.446 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.447 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.395 · Edge: 0.037 · EV/contract: $0.0201 · Price: $0.40 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0368 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0201 | >0.0 | EV/contract $+0.0201 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `abec4243-11ca-571e-a01a-53394e4ee18a`)

### 5.448 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.585 · Edge: 0.012 · EV/contract: $-0.0047 · Price: $0.58 · Units: 0.500 · Contracts: 8
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0123 | >=0.03 | Model edge +1.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0047 | >0.0 | EV/contract $-0.0047 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `03614dc6-c14f-528e-9316-456e08de44dc`)

### 5.449 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.450 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 702.01, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.451 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 46563.23, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.452 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 15.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.453 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.454 NBA PROP: Ivica Zubac pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDIZUBAC40-20`
- Model P: 0.902 · Market P: 0.500 · Edge: 0.402 · EV/contract: $0.3842 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.002 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4017 | >=0.03 | Model edge +40.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3842 | >0.0 | EV/contract $+0.3842 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0017 | <=0.15 | \|P_A - P_B\| = 0.002 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `46a93261-215e-5017-bb4d-f6e128783879`)

### 5.455 NBA PROP: Yves Missi pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPYMISSI21-5`
- Model P: 0.633 · Market P: 0.500 · Edge: 0.133 · EV/contract: $0.1155 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.033 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.133 | >=0.03 | Model edge +13.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1155 | >0.0 | EV/contract $+0.1155 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.033 | <=0.15 | \|P_A - P_B\| = 0.033 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.456 NBA PROP: Day'Ron Sharpe pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDSHARPE20-5`
- Model P: 0.837 · Market P: 0.500 · Edge: 0.337 · EV/contract: $0.3195 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.059 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.337 | >=0.03 | Model edge +33.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3195 | >0.0 | EV/contract $+0.3195 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0592 | <=0.15 | \|P_A - P_B\| = 0.059 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.457 NBA PROP: Keyonte George pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAKGEORGE3-20`
- Model P: 0.398 · Market P: 0.280 · Edge: 0.118 · EV/contract: $0.1042 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.002 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1183 | >=0.03 | Model edge +11.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1042 | >0.0 | EV/contract $+0.1042 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0017 | <=0.15 | \|P_A - P_B\| = 0.002 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.56} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.458 NBA PROP: Jaren Jackson Jr. pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAJJACKSON20-15`
- Model P: 0.728 · Market P: 0.500 · Edge: 0.228 · EV/contract: $0.2102 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.072 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2277 | >=0.03 | Model edge +22.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2102 | >0.0 | EV/contract $+0.2102 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0723 | <=0.15 | \|P_A - P_B\| = 0.072 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.459 NBA PROP: Brice Sensabaugh pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTABSENSABAUGH28-25`
- Model P: 0.955 · Market P: 0.500 · Edge: 0.455 · EV/contract: $0.4378 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.055 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4553 | >=0.03 | Model edge +45.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4378 | >0.0 | EV/contract $+0.4378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0553 | <=0.15 | \|P_A - P_B\| = 0.055 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.460 NBA PROP: Ace Bailey pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAABAILEY19-15`
- Model P: 0.698 · Market P: 0.500 · Edge: 0.198 · EV/contract: $0.1802 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.098 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1977 | >=0.03 | Model edge +19.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1802 | >0.0 | EV/contract $+0.1802 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0977 | <=0.15 | \|P_A - P_B\| = 0.098 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.461 NBA PROP: Pascal Siakam pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDPSIAKAM43-25`
- Model P: 0.656 · Market P: 0.500 · Edge: 0.156 · EV/contract: $0.1385 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.244 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.156 | >=0.03 | Model edge +15.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1385 | >0.0 | EV/contract $+0.1385 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.244 | <=0.15 | \|P_A - P_B\| = 0.244 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.462 NBA PROP: Obi Toppin pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDOTOPPIN1-15`
- Model P: 0.722 · Market P: 0.500 · Edge: 0.222 · EV/contract: $0.2048 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.022 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2223 | >=0.03 | Model edge +22.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2048 | >0.0 | EV/contract $+0.2048 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0223 | <=0.15 | \|P_A - P_B\| = 0.022 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.463 NBA PROP: Andrew Nembhard pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANEMBHARD2-15`
- Model P: 0.936 · Market P: 0.505 · Edge: 0.431 · EV/contract: $0.4135 · Price: $0.51 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.036 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.431 | >=0.03 | Model edge +43.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4135 | >0.0 | EV/contract $+0.4135 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.036 | <=0.15 | \|P_A - P_B\| = 0.036 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.99} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.464 NBA PROP: Miles Bridges pts 19.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-20`
- Model P: 0.704 · Market P: 0.500 · Edge: 0.204 · EV/contract: $0.1868 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.004 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2043 | >=0.03 | Model edge +20.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1868 | >0.0 | EV/contract $+0.1868 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0043 | <=0.15 | \|P_A - P_B\| = 0.004 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.465 NBA PROP: Khaman Maluach pts 4.5 (KXNBAPTS-26DEC26PHXDAL) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-5`
- Model P: 0.852 · Market P: 0.500 · Edge: 0.352 · EV/contract: $0.3342 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.352 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3517 | >=0.03 | Model edge +35.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3342 | >0.0 | EV/contract $+0.3342 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.3517 | <=0.15 | \|P_A - P_B\| = 0.352 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.466 NBA PROP: Lauri Markkanen reb 7.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTALMARKKANEN23-8`
- Model P: 0.790 · Market P: 0.500 · Edge: 0.290 · EV/contract: $0.2728 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.067 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2903 | >=0.03 | Model edge +29.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2728 | >0.0 | EV/contract $+0.2728 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0668 | <=0.15 | \|P_A - P_B\| = 0.067 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.467 NBA PROP: Keyonte George reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTAKGEORGE3-4`
- Model P: 0.542 · Market P: 0.500 · Edge: 0.042 · EV/contract: $0.0245 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.042 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.042 | >=0.03 | Model edge +4.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0245 | >0.0 | EV/contract $+0.0245 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.042 | <=0.15 | \|P_A - P_B\| = 0.042 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.468 NBA PROP: Jaren Jackson Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-UTAJJACKSON20-4`
- Model P: 0.524 · Market P: 0.500 · Edge: 0.024 · EV/contract: $0.0068 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.076 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0243 | >=0.03 | Model edge +2.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0068 | >0.0 | EV/contract $+0.0068 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0757 | <=0.15 | \|P_A - P_B\| = 0.076 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.469 NBA PROP: Brice Sensabaugh reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-UTABSENSABAUGH28-4`
- Model P: 0.618 · Market P: 0.500 · Edge: 0.118 · EV/contract: $0.1008 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.118 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1183 | >=0.03 | Model edge +11.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1008 | >0.0 | EV/contract $+0.1008 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1183 | <=0.15 | \|P_A - P_B\| = 0.118 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.470 NBA PROP: Obi Toppin reb 5.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDOTOPPIN1-6`
- Model P: 0.740 · Market P: 0.500 · Edge: 0.240 · EV/contract: $0.2225 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.060 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.24 | >=0.03 | Model edge +24.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2225 | >0.0 | EV/contract $+0.2225 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.06 | <=0.15 | \|P_A - P_B\| = 0.060 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.471 NBA PROP: Kelly Oubre Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-INDKOUBRE10-4`
- Model P: 0.541 · Market P: 0.500 · Edge: 0.041 · EV/contract: $0.0232 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.041 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0407 | >=0.03 | Model edge +4.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0232 | >0.0 | EV/contract $+0.0232 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0407 | <=0.15 | \|P_A - P_B\| = 0.041 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.472 NBA PROP: Ivica Zubac reb 11.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDIZUBAC40-12`
- Model P: 0.648 · Market P: 0.500 · Edge: 0.148 · EV/contract: $0.1305 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.048 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.148 | >=0.03 | Model edge +14.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1305 | >0.0 | EV/contract $+0.1305 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.048 | <=0.15 | \|P_A - P_B\| = 0.048 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.473 NBA PROP: Aaron Nesmith reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDANESMITH23-4`
- Model P: 0.506 · Market P: 0.500 · Edge: 0.006 · EV/contract: $-0.0112 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.106 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0063 | >=0.03 | Model edge +0.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0112 | >0.0 | EV/contract $-0.0112 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1063 | <=0.15 | \|P_A - P_B\| = 0.106 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.474 NBA PROP: Andrew Nembhard reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDANEMBHARD2-4`
- Model P: 0.599 · Market P: 0.500 · Edge: 0.099 · EV/contract: $0.0812 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.001 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0987 | >=0.03 | Model edge +9.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0812 | >0.0 | EV/contract $+0.0812 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0013 | <=0.15 | \|P_A - P_B\| = 0.001 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.475 NBA PROP: Zion Williamson reb 5.5 (KXNBAREB-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26NOPBKN-NOPZWILLIAMSON1-6`
- Model P: 0.605 · Market P: 0.500 · Edge: 0.105 · EV/contract: $0.0872 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.173 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1047 | >=0.03 | Model edge +10.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0872 | >0.0 | EV/contract $+0.0872 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.1731 | <=0.15 | \|P_A - P_B\| = 0.173 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.476 NBA PROP: Yves Missi reb 5.5 (KXNBAREB-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26NOPBKN-NOPYMISSI21-6`
- Model P: 0.563 · Market P: 0.500 · Edge: 0.063 · EV/contract: $0.0452 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0627 | >=0.03 | Model edge +6.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0452 | >0.0 | EV/contract $+0.0452 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0373 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.477 NBA PROP: Saddiq Bey reb 3.5 (KXNBAREB-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26NOPBKN-NOPSBEY41-4`
- Model P: 0.526 · Market P: 0.500 · Edge: 0.026 · EV/contract: $0.0085 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.026 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.026 | >=0.03 | Model edge +2.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0085 | >0.0 | EV/contract $+0.0085 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.026 | <=0.15 | \|P_A - P_B\| = 0.026 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.478 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.335 · Edge: 0.099 · EV/contract: $0.0834 · Price: $0.34 · Units: 1.000 · Contracts: 29
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.099 | >=0.03 | Model edge +9.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0834 | >0.0 | EV/contract $+0.0834 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 399.25, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dbee7602-b348-5946-9b6b-9068a03fa696`)

### 5.479 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.465 · Edge: 0.010 · EV/contract: $-0.0073 · Price: $0.47 · Units: 0.250 · Contracts: 5
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0101 | >=0.03 | Model edge +1.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0073 | >0.0 | EV/contract $-0.0073 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 44.0, 'spread': 0.009999999999999953} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `fb7bddab-fff5-5f4a-96bf-ba2136bd1ed0`)

### 5.480 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.395 · Edge: 0.037 · EV/contract: $0.0201 · Price: $0.40 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0368 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0201 | >0.0 | EV/contract $+0.0201 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 55.07, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `abec4243-11ca-571e-a01a-53394e4ee18a`)

### 5.481 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.590 · Edge: 0.007 · EV/contract: $-0.0096 · Price: $0.59 · Units: 0.250 · Contracts: 4
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0073 | >=0.03 | Model edge +0.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0096 | >0.0 | EV/contract $-0.0096 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 74.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `2a664aad-b629-57a5-b990-85e86841ddbb`)

### 5.482 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 251.0, 'spread': 0.020000000000000018} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.483 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.245 · Edge: 0.430 · EV/contract: $0.4170 · Price: $0.24 · Units: 1.000 · Contracts: 40
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4299 | >=0.03 | Model edge +43.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.417 | >0.0 | EV/contract $+0.4170 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'open_interest': 870.13, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `491e1f40-1263-5b33-b123-545192734327`)

### 5.484 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 46316.73, 'spread': 0.009999999999999981} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.485 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'open_interest': 15.0, 'spread': 0.010000000000000009} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.486 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 6.0, 'spread': 0.27} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.487 NBA PROP: Ivica Zubac pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDIZUBAC40-20`
- Model P: 0.894 · Market P: 0.500 · Edge: 0.394 · EV/contract: $0.3768 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3943 | >=0.03 | Model edge +39.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3768 | >0.0 | EV/contract $+0.3768 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0057 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `f6b76165-8e07-5207-a39c-f7b9d2b150a1`)

### 5.488 NBA PROP: Yves Missi pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPYMISSI21-5`
- Model P: 0.639 · Market P: 0.500 · Edge: 0.139 · EV/contract: $0.1212 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.039 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1387 | >=0.03 | Model edge +13.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1212 | >0.0 | EV/contract $+0.1212 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0387 | <=0.15 | \|P_A - P_B\| = 0.039 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.489 NBA PROP: Day'Ron Sharpe pts 9.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDSHARPE20-10`
- Model P: 0.745 · Market P: 0.500 · Edge: 0.245 · EV/contract: $0.2275 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.033 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.245 | >=0.03 | Model edge +24.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2275 | >0.0 | EV/contract $+0.2275 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0328 | <=0.15 | \|P_A - P_B\| = 0.033 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.490 NBA PROP: Lauri Markkanen pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTALMARKKANEN23-20`
- Model P: 0.635 · Market P: 0.500 · Edge: 0.135 · EV/contract: $0.1175 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.064 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.135 | >=0.03 | Model edge +13.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1175 | >0.0 | EV/contract $+0.1175 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0636 | <=0.15 | \|P_A - P_B\| = 0.064 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.491 NBA PROP: Keyonte George pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAKGEORGE3-20`
- Model P: 0.603 · Market P: 0.500 · Edge: 0.103 · EV/contract: $0.0852 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.003 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1027 | >=0.03 | Model edge +10.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0852 | >0.0 | EV/contract $+0.0852 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0027 | <=0.15 | \|P_A - P_B\| = 0.003 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.492 NBA PROP: Jaren Jackson Jr. pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAJJACKSON20-15`
- Model P: 0.736 · Market P: 0.500 · Edge: 0.236 · EV/contract: $0.2188 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.064 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2363 | >=0.03 | Model edge +23.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2188 | >0.0 | EV/contract $+0.2188 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0637 | <=0.15 | \|P_A - P_B\| = 0.064 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.493 NBA PROP: Brice Sensabaugh pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTABSENSABAUGH28-25`
- Model P: 0.952 · Market P: 0.500 · Edge: 0.452 · EV/contract: $0.4348 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.052 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4523 | >=0.03 | Model edge +45.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4348 | >0.0 | EV/contract $+0.4348 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0523 | <=0.15 | \|P_A - P_B\| = 0.052 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.494 NBA PROP: Ace Bailey pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAABAILEY19-15`
- Model P: 0.294 · Market P: 0.290 · Edge: 0.004 · EV/contract: $-0.0104 · Price: $0.29 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.106 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.004 | >=0.03 | Model edge +0.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0104 | >0.0 | EV/contract $-0.0104 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.106 | <=0.15 | \|P_A - P_B\| = 0.106 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5800000000000001} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.57 (4/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.495 NBA PROP: Pascal Siakam pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDPSIAKAM43-25`
- Model P: 0.675 · Market P: 0.500 · Edge: 0.175 · EV/contract: $0.1575 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.225 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.175 | >=0.03 | Model edge +17.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1575 | >0.0 | EV/contract $+0.1575 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.225 | <=0.15 | \|P_A - P_B\| = 0.225 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.496 NBA PROP: Obi Toppin pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDOTOPPIN1-15`
- Model P: 0.717 · Market P: 0.500 · Edge: 0.217 · EV/contract: $0.1992 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.017 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2167 | >=0.03 | Model edge +21.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1992 | >0.0 | EV/contract $+0.1992 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0167 | <=0.15 | \|P_A - P_B\| = 0.017 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.497 NBA PROP: Aaron Nesmith pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANESMITH23-15`
- Model P: 0.715 · Market P: 0.500 · Edge: 0.215 · EV/contract: $0.1978 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.015 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2153 | >=0.03 | Model edge +21.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1978 | >0.0 | EV/contract $+0.1978 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0153 | <=0.15 | \|P_A - P_B\| = 0.015 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.498 NBA PROP: Andrew Nembhard pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANEMBHARD2-15`
- Model P: 0.934 · Market P: 0.500 · Edge: 0.434 · EV/contract: $0.4165 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.034 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.434 | >=0.03 | Model edge +43.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4165 | >0.0 | EV/contract $+0.4165 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.034 | <=0.15 | \|P_A - P_B\| = 0.034 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.499 NBA PROP: Saddiq Bey pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPSBEY41-20`
- Model P: 0.955 · Market P: 0.500 · Edge: 0.455 · EV/contract: $0.4378 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.055 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4553 | >=0.03 | Model edge +45.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4378 | >0.0 | EV/contract $+0.4378 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0553 | <=0.15 | \|P_A - P_B\| = 0.055 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.500 NBA PROP: Michael Porter Jr. pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPMPORTER17-20`
- Model P: 0.711 · Market P: 0.500 · Edge: 0.211 · EV/contract: $0.1932 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.086 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2107 | >=0.03 | Model edge +21.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1932 | >0.0 | EV/contract $+0.1932 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0857 | <=0.15 | \|P_A - P_B\| = 0.086 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.501 NBA PROP: Jeremiah Fears pts 14.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPJFEARS0-15`
- Model P: 0.609 · Market P: 0.500 · Edge: 0.109 · EV/contract: $0.0918 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.091 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1093 | >=0.03 | Model edge +10.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0918 | >0.0 | EV/contract $+0.0918 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0907 | <=0.15 | \|P_A - P_B\| = 0.091 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.502 NBA PROP: Trey Murphy III pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNTMURPHY25-20`
- Model P: 0.707 · Market P: 0.500 · Edge: 0.207 · EV/contract: $0.1895 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.040 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.207 | >=0.03 | Model edge +20.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1895 | >0.0 | EV/contract $+0.1895 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0403 | <=0.15 | \|P_A - P_B\| = 0.040 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.503 NBA PROP: Julius Randle pts 29.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNJRANDLE30-30`
- Model P: 0.872 · Market P: 0.500 · Edge: 0.372 · EV/contract: $0.3548 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.028 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3723 | >=0.03 | Model edge +37.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3548 | >0.0 | EV/contract $+0.3548 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0277 | <=0.15 | \|P_A - P_B\| = 0.028 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.504 NBA PROP: Danny Wolf pts 14.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDWOLF2-15`
- Model P: 0.892 · Market P: 0.500 · Edge: 0.392 · EV/contract: $0.3742 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.092 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3917 | >=0.03 | Model edge +39.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3742 | >0.0 | EV/contract $+0.3742 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0917 | <=0.15 | \|P_A - P_B\| = 0.092 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.505 NBA PROP: Lauri Markkanen reb 7.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTALMARKKANEN23-8`
- Model P: 0.806 · Market P: 0.500 · Edge: 0.306 · EV/contract: $0.2882 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.051 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3057 | >=0.03 | Model edge +30.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2882 | >0.0 | EV/contract $+0.2882 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0515 | <=0.15 | \|P_A - P_B\| = 0.051 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.506 NBA PROP: Keyonte George reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTAKGEORGE3-4`
- Model P: 0.552 · Market P: 0.250 · Edge: 0.302 · EV/contract: $0.2885 · Price: $0.25 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.052 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3017 | >=0.03 | Model edge +30.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2885 | >0.0 | EV/contract $+0.2885 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0517 | <=0.15 | \|P_A - P_B\| = 0.052 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 0.5} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.507 NBA PROP: Jaren Jackson Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-UTAJJACKSON20-4`
- Model P: 0.527 · Market P: 0.500 · Edge: 0.027 · EV/contract: $0.0092 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.073 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0267 | >=0.03 | Model edge +2.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0092 | >0.0 | EV/contract $+0.0092 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0733 | <=0.15 | \|P_A - P_B\| = 0.073 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.508 NBA PROP: Obi Toppin reb 5.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDOTOPPIN1-6`
- Model P: 0.755 · Market P: 0.500 · Edge: 0.255 · EV/contract: $0.2372 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.045 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2547 | >=0.03 | Model edge +25.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2372 | >0.0 | EV/contract $+0.2372 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0453 | <=0.15 | \|P_A - P_B\| = 0.045 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.509 NBA PROP: Kelly Oubre Jr. reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAREB-26DEC26INDUTA-INDKOUBRE10-4`
- Model P: 0.526 · Market P: 0.500 · Edge: 0.026 · EV/contract: $0.0082 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.026 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0257 | >=0.03 | Model edge +2.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0082 | >0.0 | EV/contract $+0.0082 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0257 | <=0.15 | \|P_A - P_B\| = 0.026 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.510 NBA PROP: Ivica Zubac reb 11.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-INDIZUBAC40-12`
- Model P: 0.649 · Market P: 0.500 · Edge: 0.149 · EV/contract: $0.1312 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.049 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1487 | >=0.03 | Model edge +14.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1312 | >0.0 | EV/contract $+0.1312 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0487 | <=0.15 | \|P_A - P_B\| = 0.049 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'open_interest': 0.0, 'spread': 1.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'daily_risk_units_after': None, 'demo_only': True, 'duplica | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.511 NBA: Charlotte Hornets @ Atlanta Hawks (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Model P: 0.434 · Market P: 0.335 · Edge: 0.099 · EV/contract: $0.0834 · Price: $0.34 · Units: 1.000 · Contracts: 29
- Estimator disagreement (headline confidence): 0.011 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.099 | >=0.03 | Model edge +9.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0834 | >0.0 | EV/contract $+0.0834 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0106 | <=0.15 | \|P_A - P_B\| = 0.011 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 402.25} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dbee7602-b348-5946-9b6b-9068a03fa696`)

### 5.512 NBA: New Orleans Pelicans @ Brooklyn Nets (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Model P: 0.475 · Market P: 0.455 · Edge: 0.020 · EV/contract: $0.0027 · Price: $0.46 · Units: 0.500 · Contracts: 10
- Estimator disagreement (headline confidence): 0.030 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0201 | >=0.03 | Model edge +2.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0027 | >0.0 | EV/contract $+0.0027 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0302 | <=0.15 | \|P_A - P_B\| = 0.030 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 44.0} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.88 (7/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `e2416283-0f10-52b0-b58c-0b9977ce82eb`)

### 5.513 NBA: Toronto Raptors @ Orlando Magic (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26TORORL-TOR`
- Model P: 0.432 · Market P: 0.395 · Edge: 0.037 · EV/contract: $0.0201 · Price: $0.40 · Units: 1.000 · Contracts: 25
- Estimator disagreement (headline confidence): 0.008 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0368 | >=0.03 | Model edge +3.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0201 | >0.0 | EV/contract $+0.0201 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0077 | <=0.15 | \|P_A - P_B\| = 0.008 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 55.07} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `abec4243-11ca-571e-a01a-53394e4ee18a`)

### 5.514 NBA: Detroit Pistons @ Chicago Bulls (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Model P: 0.597 · Market P: 0.585 · Edge: 0.012 · EV/contract: $-0.0047 · Price: $0.58 · Units: 0.500 · Contracts: 8
- Estimator disagreement (headline confidence): 0.044 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0123 | >=0.03 | Model edge +1.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0047 | >0.0 | EV/contract $-0.0047 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0439 | <=0.15 | \|P_A - P_B\| = 0.044 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 602.4} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.030000000000000027, 'open_interest': 74.0} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.75 (6/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `03614dc6-c14f-528e-9316-456e08de44dc`)

### 5.515 NBA: Phoenix Suns @ Dallas Mavericks (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: no · Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Model P: 0.511 · Market P: 0.420 · Edge: 0.091 · EV/contract: $0.0744 · Price: $0.42 · Units: 1.000 · Contracts: 23
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0914 | >=0.03 | Model edge +9.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0744 | >0.0 | EV/contract $+0.0744 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0069 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': -883.5} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'open_interest': 251.0} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `eb4f7cbf-c179-5f84-a9df-696bef85298a`)

### 5.516 NBA: Memphis Grizzlies @ LA Clippers (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NBA_FULL_GAME · Side: yes · Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Model P: 0.675 · Market P: 0.240 · Edge: 0.435 · EV/contract: $0.4222 · Price: $0.24 · Units: 1.000 · Contracts: 41
- Estimator disagreement (headline confidence): 0.069 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4349 | >=0.03 | Model edge +43.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4222 | >0.0 | EV/contract $+0.4222 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0686 | <=0.15 | \|P_A - P_B\| = 0.069 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | PASS | {'rest_diff_days': 0, 'travel_miles_diff': 0.0} | no extreme deficit | Rest diff / travel diff within modelled tolerance. |
| G09 | LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'open_interest': 1109.24} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (8/8 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `6b250f54-b125-55fb-b279-903b32724f90`)

### 5.517 NFL: Cincinnati Bengals @ Indianapolis Colts (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NFL_FULL_GAME · Side: yes · Ticker: `KXNFLGAME-26DEC26CININD-IND`
- Model P: 0.386 · Market P: 0.205 · Edge: 0.180 · EV/contract: $0.1691 · Price: $0.20 · Units: 1.500 · Contracts: 73
- Estimator disagreement (headline confidence): 0.046 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1805 | >=0.03 | Model edge +18.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1691 | >0.0 | EV/contract $+0.1691 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0464 | <=0.15 | \|P_A - P_B\| = 0.046 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'spread': 0.009999999999999981, 'open_interest': 47513.16} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `ba92e673-6719-50fd-9235-237dece8ec24`)

### 5.518 NCAAF: Illinois Fighting Illini @ North Carolina Tar Heels (2026-12-26) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26ILLUNC-UNC`
- Model P: 0.411 · Market P: 0.275 · Edge: 0.137 · EV/contract: $0.1226 · Price: $0.28 · Units: 1.000 · Contracts: 36
- Estimator disagreement (headline confidence): 0.100 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1365 | >=0.03 | Model edge +13.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1226 | >0.0 | EV/contract $+0.1226 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0996 | <=0.15 | \|P_A - P_B\| = 0.100 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 15.0} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `d350a504-80f8-578a-be75-aed3c375b47c`)

### 5.519 NCAAF: Minnesota Golden Gophers @ UCF Knights (2026-12-27) — **TRADE**

- Strategy: `SH-FULLGAME-FADE-BLEND-V1` · Family: NCAAF_FULL_GAME · Side: no · Ticker: `KXNCAAFGAME-26DEC26MINNUCF-UCF`
- Model P: 0.369 · Market P: 0.135 · Edge: 0.234 · EV/contract: $0.2255 · Price: $0.14 · Units: 1.000 · Contracts: 74
- Estimator disagreement (headline confidence): 0.109 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2337 | >=0.03 | Model edge +23.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2255 | >0.0 | EV/contract $+0.2255 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1086 | <=0.15 | \|P_A - P_B\| = 0.109 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 0.27, 'open_interest': 6.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `dee426b5-84df-548b-98a8-65b362c81edf`)

### 5.520 NBA PROP: Ivica Zubac pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDIZUBAC40-20`
- Model P: 0.893 · Market P: 0.500 · Edge: 0.393 · EV/contract: $0.3755 · Price: $0.50 · Units: 1.500 · Contracts: 30
- Estimator disagreement (headline confidence): 0.007 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.393 | >=0.03 | Model edge +39.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3755 | >0.0 | EV/contract $+0.3755 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.007 | <=0.15 | \|P_A - P_B\| = 0.007 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DRY_RUN (client_order_id `4dd508e7-44ae-5d07-be34-62e78a200167`)

### 5.521 NBA PROP: Yves Missi pts 4.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPYMISSI21-5`
- Model P: 0.645 · Market P: 0.500 · Edge: 0.145 · EV/contract: $0.1278 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.045 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1453 | >=0.03 | Model edge +14.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1278 | >0.0 | EV/contract $+0.1278 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0453 | <=0.15 | \|P_A - P_B\| = 0.045 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.522 NBA PROP: Day'Ron Sharpe pts 9.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDSHARPE20-10`
- Model P: 0.755 · Market P: 0.500 · Edge: 0.255 · EV/contract: $0.2375 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.255 | >=0.03 | Model edge +25.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2375 | >0.0 | EV/contract $+0.2375 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0228 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.523 NBA PROP: Lauri Markkanen pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTALMARKKANEN23-20`
- Model P: 0.629 · Market P: 0.500 · Edge: 0.129 · EV/contract: $0.1115 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.058 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.129 | >=0.03 | Model edge +12.9% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1115 | >0.0 | EV/contract $+0.1115 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0576 | <=0.15 | \|P_A - P_B\| = 0.058 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.524 NBA PROP: Keyonte George pts 19.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAKGEORGE3-20`
- Model P: 0.594 · Market P: 0.500 · Edge: 0.094 · EV/contract: $0.0765 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.094 | >=0.03 | Model edge +9.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0765 | >0.0 | EV/contract $+0.0765 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.006 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.525 NBA PROP: Jaren Jackson Jr. pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAJJACKSON20-15`
- Model P: 0.733 · Market P: 0.500 · Edge: 0.233 · EV/contract: $0.2158 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.067 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2333 | >=0.03 | Model edge +23.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2158 | >0.0 | EV/contract $+0.2158 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0667 | <=0.15 | \|P_A - P_B\| = 0.067 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.526 NBA PROP: Brice Sensabaugh pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-UTABSENSABAUGH28-15`
- Model P: 0.533 · Market P: 0.500 · Edge: 0.033 · EV/contract: $0.0158 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.133 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0333 | >=0.03 | Model edge +3.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0158 | >0.0 | EV/contract $+0.0158 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1333 | <=0.15 | \|P_A - P_B\| = 0.133 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.527 NBA PROP: Ace Bailey pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-UTAABAILEY19-15`
- Model P: 0.733 · Market P: 0.500 · Edge: 0.233 · EV/contract: $0.2155 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.133 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.233 | >=0.03 | Model edge +23.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2155 | >0.0 | EV/contract $+0.2155 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.133 | <=0.15 | \|P_A - P_B\| = 0.133 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.528 NBA PROP: Pascal Siakam pts 24.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDPSIAKAM43-25`
- Model P: 0.675 · Market P: 0.500 · Edge: 0.175 · EV/contract: $0.1578 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.225 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.1753 | >=0.03 | Model edge +17.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1578 | >0.0 | EV/contract $+0.1578 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.2247 | <=0.15 | \|P_A - P_B\| = 0.225 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.71 (5/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.529 NBA PROP: Obi Toppin pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDOTOPPIN1-15`
- Model P: 0.706 · Market P: 0.500 · Edge: 0.206 · EV/contract: $0.1885 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.006 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.206 | >=0.03 | Model edge +20.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1885 | >0.0 | EV/contract $+0.1885 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.006 | <=0.15 | \|P_A - P_B\| = 0.006 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.530 NBA PROP: Kelly Oubre Jr. pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDKOUBRE10-15`
- Model P: 0.578 · Market P: 0.500 · Edge: 0.078 · EV/contract: $0.0605 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.122 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.078 | >=0.03 | Model edge +7.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0605 | >0.0 | EV/contract $+0.0605 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.122 | <=0.15 | \|P_A - P_B\| = 0.122 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.531 NBA PROP: Aaron Nesmith pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: yes · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANESMITH23-15`
- Model P: 0.720 · Market P: 0.500 · Edge: 0.220 · EV/contract: $0.2028 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.020 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2203 | >=0.03 | Model edge +22.0% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2028 | >0.0 | EV/contract $+0.2028 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0203 | <=0.15 | \|P_A - P_B\| = 0.020 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.532 NBA PROP: Andrew Nembhard pts 14.5 (KXNBAPTS-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26INDUTA-INDANEMBHARD2-15`
- Model P: 0.932 · Market P: 0.280 · Edge: 0.652 · EV/contract: $0.6376 · Price: $0.28 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.032 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.6517 | >=0.03 | Model edge +65.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.6376 | >0.0 | EV/contract $+0.6376 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0317 | <=0.15 | \|P_A - P_B\| = 0.032 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 0.56, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.533 NBA PROP: Saddiq Bey pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPSBEY41-20`
- Model P: 0.957 · Market P: 0.500 · Edge: 0.457 · EV/contract: $0.4398 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.057 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4573 | >=0.03 | Model edge +45.7% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.4398 | >0.0 | EV/contract $+0.4398 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0573 | <=0.15 | \|P_A - P_B\| = 0.057 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.534 NBA PROP: Michael Porter Jr. pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPMPORTER17-20`
- Model P: 0.703 · Market P: 0.500 · Edge: 0.203 · EV/contract: $0.1858 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.078 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2033 | >=0.03 | Model edge +20.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1858 | >0.0 | EV/contract $+0.1858 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0783 | <=0.15 | \|P_A - P_B\| = 0.078 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.535 NBA PROP: Jalen Green pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPJGREEN4-20`
- Model P: 0.741 · Market P: 0.500 · Edge: 0.241 · EV/contract: $0.2235 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.037 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.241 | >=0.03 | Model edge +24.1% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2235 | >0.0 | EV/contract $+0.2235 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0368 | <=0.15 | \|P_A - P_B\| = 0.037 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.536 NBA PROP: Jeremiah Fears pts 14.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPJFEARS0-15`
- Model P: 0.598 · Market P: 0.500 · Edge: 0.098 · EV/contract: $0.0805 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.102 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.098 | >=0.03 | Model edge +9.8% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0805 | >0.0 | EV/contract $+0.0805 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.102 | <=0.15 | \|P_A - P_B\| = 0.102 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.537 NBA PROP: Derik Queen pts 9.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-NOPDQUEEN22-10`
- Model P: 0.623 · Market P: 0.500 · Edge: 0.123 · EV/contract: $0.1055 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.023 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.123 | >=0.03 | Model edge +12.3% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1055 | >0.0 | EV/contract $+0.1055 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.023 | <=0.15 | \|P_A - P_B\| = 0.023 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.538 NBA PROP: Trey Murphy III pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNTMURPHY25-20`
- Model P: 0.714 · Market P: 0.500 · Edge: 0.214 · EV/contract: $0.1962 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.047 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.2137 | >=0.03 | Model edge +21.4% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.1962 | >0.0 | EV/contract $+0.1962 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.047 | <=0.15 | \|P_A - P_B\| = 0.047 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.539 NBA PROP: Mikel Brown Jr. pts 19.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNMBROWN0-20`
- Model P: 0.502 · Market P: 0.500 · Edge: 0.002 · EV/contract: $-0.0152 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.169 · tier: LOW_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | FAIL | 0.0023 | >=0.03 | Model edge +0.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | FAIL | -0.0152 | >0.0 | EV/contract $-0.0152 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | FAIL | 0.169 | <=0.15 | \|P_A - P_B\| = 0.169 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.43 (3/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.540 NBA PROP: Julius Randle pts 29.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNJRANDLE30-30`
- Model P: 0.865 · Market P: 0.500 · Edge: 0.365 · EV/contract: $0.3478 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.035 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.3653 | >=0.03 | Model edge +36.5% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3478 | >0.0 | EV/contract $+0.3478 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0347 | <=0.15 | \|P_A - P_B\| = 0.035 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.541 NBA PROP: Danny Wolf pts 14.5 (KXNBAPTS-26DEC26NOPBKN) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAPTS-26DEC26NOPBKN-BKNDWOLF2-15`
- Model P: 0.902 · Market P: 0.500 · Edge: 0.402 · EV/contract: $0.3842 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.102 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.4017 | >=0.03 | Model edge +40.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.3842 | >0.0 | EV/contract $+0.3842 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.1017 | <=0.15 | \|P_A - P_B\| = 0.102 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.542 NBA PROP: Lauri Markkanen reb 7.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTALMARKKANEN23-8`
- Model P: 0.806 · Market P: 0.500 · Edge: 0.306 · EV/contract: $0.2885 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.051 · tier: MODERATE_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.306 | >=0.03 | Model edge +30.6% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.2885 | >0.0 | EV/contract $+0.2885 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0511 | <=0.15 | \|P_A - P_B\| = 0.051 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

### 5.543 NBA PROP: Keyonte George reb 3.5 (KXNBAREB-26DEC26INDUTA) — **NO_TRADE**

- Strategy: `SH-PROP-9OF10-V1` · Family: NBA_PLAYER_PROP · Side: no · Ticker: `KXNBAREB-26DEC26INDUTA-UTAKGEORGE3-4`
- Model P: 0.542 · Market P: 0.500 · Edge: 0.042 · EV/contract: $0.0248 · Price: $0.50 · Units: 0.000 · Contracts: 0
- Estimator disagreement (headline confidence): 0.042 · tier: HIGH_AGREEMENT
| Gate | Name | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | PASS | 0.0 | <=48.0h | Inputs retrieved 0.0h ago (limit 48.0h). |
| G02 | PROVENANCE_VERIFIED | PASS | True | True | Source URL, content hash and retrieval time recorded. |
| G03 | EDGE_VS_MARKET | PASS | 0.0423 | >=0.03 | Model edge +4.2% vs market (min 3%). |
| G04 | EXPECTED_VALUE_AFTER_FEES | PASS | 0.0248 | >0.0 | EV/contract $+0.0248 after estimated fees. |
| G05 | ESTIMATOR_AGREEMENT | PASS | 0.0423 | <=0.15 | \|P_A - P_B\| = 0.042 (headline confidence). |
| G06 | LUCK_WITHIN_NOISE_BAND | NA | None | \|z\|<=2.0 | No luck z-scores supplied. |
| G07 | INJURY_STATUS_KNOWN | NA | None | True | No injury-report status supplied for relevant players. |
| G08 | REST_AND_TRAVEL_COMPUTED | NA | None | computed | Rest/travel not computed from official schedule + arena table. |
| G09 | LIQUIDITY | FAIL | {'spread': 1.0, 'open_interest': 0.0} | spread<=0.1 & OI>0 | Spread too wide or no open interest. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 0.86 (6/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).

## 6. Weather markets — forecast vs actual vs price (deep dive)

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 49°F (retrieved 2026-12-26T11:58:13.966794+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC27-T53` Will the maximum temperature be >53° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC27-T46` Will the maximum temperature be <46° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC27-B52.5` Will the maximum temperature be 52-53° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC27-B50.5` Will the maximum temperature be 50-51° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.0
- `KXHIGHNY-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.055
- `KXHIGHNY-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.11499999999999999
- `KXHIGHNY-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.018000000000000002
- `KXHIGHNY-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.225
- `KXHIGHNY-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.575
- `KXHIGHNY-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.10500000000000001
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 27, 2026, is greater than 53° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 44°F (retrieved 2026-12-26T11:58:14.441054+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC27-T49` Will the maximum temperature be >49° on Dec 27, 2026?: $0.0
- `KXHIGHCHI-26DEC27-T42` Will the maximum temperature be <42° on Dec 27, 2026?: $0.0
- `KXHIGHCHI-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.08
- `KXHIGHCHI-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.32
- `KXHIGHCHI-26DEC27-B44.5` Will the maximum temperature be 44-45° on Dec 27, 2026?: $0.4
- `KXHIGHCHI-26DEC27-B42.5` Will the maximum temperature be 42-43° on Dec 27, 2026?: $0.16
- `KXHIGHCHI-26DEC26-T48` Will the maximum temperature be >48° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-T41` Will the maximum temperature be <41° on Dec 26, 2026?: $0.07300000000000001
- `KXHIGHCHI-26DEC26-B47.5` Will the maximum temperature be 47-48° on Dec 26, 2026?: $0.10750000000000001
- `KXHIGHCHI-26DEC26-B45.5` Will the maximum temperature be 45-46° on Dec 26, 2026?: $0.36
- `KXHIGHCHI-26DEC26-B43.5` Will the maximum temperature be 43-44° on Dec 26, 2026?: $0.355
- `KXHIGHCHI-26DEC26-B41.5` Will the maximum temperature be 41-42° on Dec 26, 2026?: $0.0995
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 27, 2026, is greater than 49° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 60°F (retrieved 2026-12-26T11:58:14.916584+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC27-T54` Will the maximum temperature be >54° on Dec 27, 2026?: $0.0
- `KXHIGHDEN-26DEC27-T47` Will the maximum temperature be <47° on Dec 27, 2026?: $0.055
- `KXHIGHDEN-26DEC27-B53.5` Will the maximum temperature be 53-54° on Dec 27, 2026?: $0.11
- `KXHIGHDEN-26DEC27-B51.5` Will the maximum temperature be 51-52° on Dec 27, 2026?: $0.3
- `KXHIGHDEN-26DEC27-B49.5` Will the maximum temperature be 49-50° on Dec 27, 2026?: $0.345
- `KXHIGHDEN-26DEC27-B47.5` Will the maximum temperature be 47-48° on Dec 27, 2026?: $0.16999999999999998
- `KXHIGHDEN-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.475
- `KXHIGHDEN-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.10500000000000001
- `KXHIGHDEN-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.01
- `KXHIGHDEN-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.32
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 27, 2026, is greater than 54° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC26MEMLAC-LAC, KXNBAGAME-26DEC26MEMLAC-MEM, KXNBAGAME-26DEC27INDDEN-IND, KXNFLGAME-26DEC27SFKC-KC, KXNFLGAME-26DEC27SFKC-SF, KXNFLGAME-26DEC27JACDAL-DAL, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXNCAAFGAME-27JAN01IOWAND-IOWA, KXHIGHNY-26DEC26-B46.5, KXHIGHNY-26DEC26-B48.5, KXHIGHNY-26DEC26-B44.5.

## 7. Price-vs-time & live-event tracking

- `KXNBAGAME-26DEC26MEMLAC-LAC`: ticks=7, span=14997s, net change=0.0, mean |tick move|=0.0067, lag-1 autocorr of changes=-0.5 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXNBAGAME-26DEC26MEMLAC-MEM`: ticks=7, span=14997s, net change=0.02, mean |tick move|=0.0067, lag-1 autocorr of changes=0.2667 (positive=>changes tend to persist (momentum-like)), resolved=False (open). Jumps flagged: 0.
- `KXNBAGAME-26DEC27INDDEN-IND`: ticks=11, span=26083s, net change=-0.06, mean |tick move|=0.022, lag-1 autocorr of changes=-0.4797 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXNFLGAME-26DEC27SFKC-KC`: ticks=20, span=52364s, net change=0.01, mean |tick move|=0.0047, lag-1 autocorr of changes=-0.3415 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXNFLGAME-26DEC27SFKC-SF`: ticks=15, span=36859s, net change=-0.01, mean |tick move|=0.0079, lag-1 autocorr of changes=-0.0721 (near zero=>tick changes look ~unpredictable at this sampling), resolved=False (open). Jumps flagged: 0.
- `KXNFLGAME-26DEC27JACDAL-DAL`: ticks=11, span=36859s, net change=0.01, mean |tick move|=0.001, lag-1 autocorr of changes=-0.0111 (near zero=>tick changes look ~unpredictable at this sampling), resolved=False (open). Jumps flagged: 0.
- `KXNCAAFGAME-27JAN01BYUUGA-UGA`: ticks=20, span=52364s, net change=0.0, mean |tick move|=0.0042, lag-1 autocorr of changes=-0.5 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXNCAAFGAME-27JAN01BYUUGA-BYU`: ticks=20, span=52364s, net change=0.0, mean |tick move|=0.0063, lag-1 autocorr of changes=-0.5625 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXNCAAFGAME-27JAN01IOWAND-IOWA`: ticks=10, span=23510s, net change=-0.01, mean |tick move|=0.0056, lag-1 autocorr of changes=-0.6162 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXHIGHNY-26DEC26-B46.5`: ticks=10, span=23510s, net change=0.17, mean |tick move|=0.0189, lag-1 autocorr of changes=-0.1389 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXHIGHNY-26DEC26-B48.5`: ticks=10, span=23510s, net change=-0.07, mean |tick move|=0.0078, lag-1 autocorr of changes=-0.1389 (negative=>changes tend to revert (mean-reversion-like)), resolved=False (open). Jumps flagged: 0.
- `KXHIGHNY-26DEC26-B44.5`: ticks=10, span=23510s, net change=0.0, mean |tick move|=0.0, lag-1 autocorr of changes=0.0 (near zero=>tick changes look ~unpredictable at this sampling), resolved=False (open). Jumps flagged: 0.

## 8. Lessons learned (accumulated, evidence-based)

- Rankings with <30 settled trades are noise-dominated; reports label them provisional.
- Rejections are logged with full gate reasoning — tomorrow's strategy data comes from today's NO_TRADEs.
- Any strategy change requires a new pre-registration version; frozen files are never edited.
- Estimator disagreement (not a blended rating) is the headline confidence signal.

## 9. Suggestions & implemented changes (self-improvement log)

- **SUG-001 [PROPOSED] Collect more settled trades before structural changes** — Evidence: Only 7 settled trades so far; evidence base is thin. Action: Keep placing gate-passing demo trades, settle from verified finals, and re-run this analysis daily. No threshold changes until n>=30 settled per strategy.
- **SUG-002 [PROPOSED] Insufficient sample — prioritise data collection over tuning** — Evidence: settled=7. ROI rankings are noise-dominated at this n. Action: Run live tracking + demo trading to accumulate settled samples; treat all rankings as provisional (labelled as such in reports).

## 10. Open questions to answer (performance research agenda)

- Does P_A - P_B disagreement predict losses out-of-sample, and what threshold maximises ROI?
- Is the pinned home-court (from measured home-win rate) calibrated per league/season, or does it drift?
- Do luck z-scores beyond |2| mean-revert next game (fade) or persist (strength)?
- What rho structure actually governs same-game prop parlays (player-player, player-game)?
- Do Kalshi weather prices react to forecast *revisions* within one tick cycle, or with a lag?
- Do >=$0.10 jumps with verified news persist while news-less jumps revert (price-time study)?
- How much does the market-anchored prior improve log-loss vs the raw model per sport?
- Does injury-minute redistribution in simulation match realised rotation changes (old vs new report diffs)?
- Are closing-line moves informative (do late moves predict the model being wrong)?
- What minimum settled-sample size per strategy makes ROI rankings statistically meaningful (power analysis)?
- Does the 75% gate threshold beat 100% (all gates) and 50% on out-of-sample ROI?
- How do Kalshi fees + spread at execution hour change realised EV vs quoted mid?
- Calibration error is -0.0721 (n=7) — is the bias sport-specific or a global overconfidence pattern?
- SH-FULLGAME-FADE-BLEND-V1 ROI=0.4358 on 7 settled — what sample size is needed before this is distinguishable from luck?
- SH-PROP-9OF10-V1 ROI=None on 0 settled — what sample size is needed before this is distinguishable from luck?

## 11. Limitations & flagged-for-review

- Kalshi fee EV uses the published ~0.07·C·P·(1−P) formula APPROXIMATELY (live schedule rounds to cents) — verify before trusting sub-cent edges.
- GitHub Actions cron is best-effort (delays/drops); '24/7 tracking' via Actions is poll-per-run checkpointing ticks to disk, not a persistent WebSocket. A persistent host gives true streaming.
- ESPN public API is Tier B provenance (reputable, not league-official); official league stats should progressively replace it. Every fetch records its tier.
- NBA injury-report PDFs: URL rotates (NBA_INJURY_PDF_URL), text extraction is heuristic without a PDF parser, and revision_time falls back to retrieval time until PDF-internal timestamps are parsed. G07 blocks blind betting on stale injury data.
- Arena coordinates are approximate public-address geocodes (verified=FALSE rows in data/arena_coords.csv); travel distances are estimates to be verified per arena.
- GitHub Projects board could not be provisioned from the build sandbox (gh build lacks `project`, token lacked secrets scope — HTTP 403 observed); GitHub Issues + docs/LIMITATIONS_AND_REVIEW_LOG.md coordination table is the fallback of record.
- Unique (<sha256-16>__name>) filenames apply to all content artifacts; tool-required entry-point names (index.html, workflow YAML, __init__.py) stay stable but are UID-registered in data/<uid>__FILE_REGISTRY.json.
- Live Estimator-B shooting splits default to a documented approximation when official splits are unavailable (flagged per-projection); football drive profile is derived from points/game.
- Kalshi demo order placement is runner-jurisdiction dependent: GitHub runners geolocated in Washington receive HTTP 403 (Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports...) while other runners fill identical orders (verified live 2026-12-25: 3 SENT, then a WA-runner run fully blocked). Logged as JURISDICTION_BLOCKED_LOGGED; no retry is attempted.
- NBA official injury PDF unavailable: NBA_INJURY_PDF_URL not configured; official injury PDF URL rotates daily and must be set by the refresh workflow.. Injuries surface will show the retrieval banner with this failure rather than stale/guessed statuses (gate G07 -> NA/FAIL).

_Full limitation detail: LIMITATIONS_AND_FLAGGED_FOR_REVIEW report + dashboard 'Limitations' surface._
