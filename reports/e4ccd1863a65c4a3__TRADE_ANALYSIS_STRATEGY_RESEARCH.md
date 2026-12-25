# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: 2026-12-25T21:21:30.934638+00:00
- Run mode: **LIVE**  (Live demo collection. Orders only if KALSHI_DEMO_LIVE=1 with credentials.)
- Ledger entries: 130 · tip hash `f7a20a9cb2973e09…` · chain verification: **OK**
- Evaluations: 27 · trades (gate-passing): 22 · rejections: 5 · settled: 6

> **How to read this report.** Every evaluated opportunity appears below — accepted (gates passed ≥75%) and rejected — with the full gate table as reasoning. Projections (model probabilities) and Bets (gated decisions) are reported in separate sections and are never mixed. Unrealised rows are labelled; nothing here is presented as settled unless a verified final exists.

## 1. Strategy ranking (measured performance)

| Strategy | Evals | Settled | Win rate | Stake $ | PnL $ | ROI | Mean EV |
|---|---|---|---|---|---|---|---|
| SH-FULLGAME-FADE-BLEND-V1 | 27 | 6 | 0.83 | 74.25 | 54.94 | 0.740 | 0.0370 |

## 2. Event-type ranking (measured performance)

| Event family | Evals | Settled | Win rate | PnL $ | ROI |
|---|---|---|---|---|---|
| NFL_FULL_GAME | 8 | 1 | 1.00 | 15.69 | 1.588 |
| NCAAMB_FULL_GAME | 2 | 1 | 1.00 | 21.58 | 1.458 |
| NBA_FULL_GAME | 17 | 4 | 0.75 | 17.67 | 0.356 |

## 3. Best trades (settled, ranked by ROI)

| Event | Strategy | Side | Price $ | Contracts | Model P | Outcome YES? | PnL $ | ROI |
|---|---|---|---|---|---|---|---|---|
| Chicago (SYN) @ Los Angeles (SYN) (2026-12-22, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | no | 0.38 | 26 | 0.482 | False | 15.69 | 1.588 |
| Los Angeles (SYN) @ Chicago (SYN) (2026-12-21, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.40 | 37 | 0.757 | True | 21.58 | 1.458 |
| Denver (SYN) @ Miami (SYN) (2026-12-19, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.44 | 34 | 0.554 | True | 18.45 | 1.234 |
| Miami (SYN) @ Denver (SYN) (2026-12-20, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.55 | 18 | 0.717 | True | 7.79 | 0.787 |
| New York (SYN) @ Boston (SYN) (2026-12-24, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.58 | 17 | 0.714 | True | 6.85 | 0.695 |
| Boston (SYN) @ New York (SYN) (2026-12-23, SYNTHETIC settled history) | SH-FULLGAME-FADE-BLEND-V1 | yes | 0.45 | 33 | 0.565 | False | -15.42 | -1.038 |

## 4. Signal strength, calibration & correlations

- Calibration: n=6, mean predicted=0.638, mean outcome=0.667, mean error=-0.029, log-loss=0.5167
- Pearson(gate pass-fraction, win) = n/a — Positive correlation = higher gate pass-fraction actually predicts wins; near-zero/negative = gates are not discriminating and must be redesigned.
- Pearson(predicted EV, realised PnL/contract) = 0.297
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
- Settled: **pending** (no verified final/resolution matched yet).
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
| G09 | LIQUIDITY | PASS | {'spread': 0.009999999999999953, 'open_interest': 43189.57} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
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
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 2002.56} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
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
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 14003.24} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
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
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 61575.03} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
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
| G09 | LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'open_interest': 45520.21} | spread<=0.1 & OI>0 | Spread/OI acceptable for exit. |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | PASS | {'demo_only': True, 'duplicate': False, 'daily_risk_units_af | demo_only & !duplicate & daily<=10.0u | Demo-only confirmed; no duplicate client_order_id; daily risk within cap. |
- Pass fraction: 1.00 (7/7 applicable)
- Settled: **pending** (no verified final/resolution matched yet).
- Order: DUPLICATE_PREVENTED (client_order_id `b1189b13-3049-5d9c-9999-ef63ca87ea2a`)

## 6. Weather markets — forecast vs actual vs price (deep dive)

Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: (none configured).

## 7. Price-vs-time & live-event tracking

Sample mode: no live polls executed. Live mode polls configured Kalshi demo tickers, appends (price, epoch-seconds) ticks, flags ≥$0.10 moves within 15 minutes, and attaches news-search links to each jump.

## 8. Lessons learned (accumulated, evidence-based)

- Rankings with <30 settled trades are noise-dominated; reports label them provisional.
- Rejections are logged with full gate reasoning — tomorrow's strategy data comes from today's NO_TRADEs.
- Any strategy change requires a new pre-registration version; frozen files are never edited.
- Estimator disagreement (not a blended rating) is the headline confidence signal.

## 9. Suggestions & implemented changes (self-improvement log)

- **SUG-001 [PROPOSED] Collect more settled trades before structural changes** — Evidence: Only 6 settled trades so far; evidence base is thin. Action: Keep placing gate-passing demo trades, settle from verified finals, and re-run this analysis daily. No threshold changes until n>=30 settled per strategy.
- **SUG-002 [PROPOSED] Insufficient sample — prioritise data collection over tuning** — Evidence: settled=6. ROI rankings are noise-dominated at this n. Action: Run live tracking + demo trading to accumulate settled samples; treat all rankings as provisional (labelled as such in reports).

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
- Calibration error is -0.0291 (n=6) — is the bias sport-specific or a global overconfidence pattern?
- SH-FULLGAME-FADE-BLEND-V1 ROI=0.7399 on 6 settled — what sample size is needed before this is distinguishable from luck?

## 11. Limitations & flagged-for-review

- Kalshi fee EV uses the published ~0.07·C·P·(1−P) formula APPROXIMATELY (live schedule rounds to cents) — verify before trusting sub-cent edges.
- GitHub Actions cron is best-effort (delays/drops); '24/7 tracking' via Actions is poll-per-run checkpointing ticks to disk, not a persistent WebSocket. A persistent host gives true streaming.
- ESPN public API is Tier B provenance (reputable, not league-official); official league stats should progressively replace it. Every fetch records its tier.
- NBA injury-report PDFs: URL rotates (NBA_INJURY_PDF_URL), text extraction is heuristic without a PDF parser, and revision_time falls back to retrieval time until PDF-internal timestamps are parsed. G07 blocks blind betting on stale injury data.
- Arena coordinates are approximate public-address geocodes (verified=FALSE rows in data/arena_coords.csv); travel distances are estimates to be verified per arena.
- GitHub Projects board could not be provisioned from the build sandbox (gh build lacks `project`, token lacked secrets scope — HTTP 403 observed); GitHub Issues + docs/LIMITATIONS_AND_REVIEW_LOG.md coordination table is the fallback of record.
- Unique (<sha256-16>__name>) filenames apply to all content artifacts; tool-required entry-point names (index.html, workflow YAML, __init__.py) stay stable but are UID-registered in data/<uid>__FILE_REGISTRY.json.
- Live Estimator-B shooting splits default to a documented approximation when official splits are unavailable (flagged per-projection); football drive profile is derived from points/game.
- NBA official injury PDF unavailable: NBA_INJURY_PDF_URL not configured; official injury PDF URL rotates daily and must be set by the refresh workflow.. Injuries surface will show the retrieval banner with this failure rather than stale/guessed statuses (gate G07 -> NA/FAIL).

_Full limitation detail: LIMITATIONS_AND_FLAGGED_FOR_REVIEW report + dashboard 'Limitations' surface._
