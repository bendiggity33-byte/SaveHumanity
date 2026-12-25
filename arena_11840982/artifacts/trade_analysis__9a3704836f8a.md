# TRADE ANALYSIS & STRATEGY RESEARCH

Generated: 2026-12-25T21:15:26.983009Z
Data as of: 2026-12-25T21:00:00Z
Scope: isolated research session `arena-11840982-savehumanity`.
**Research/paper only. No real-money trades. No order is placed by report generation.**

## Portfolio and decision summary

- Assessments recorded: **2**
- Eligible demo candidates: **0**
- Verified demo orders placed by this module: **0** (the core is read-only/research-only)
- Ledger verification is required separately before using any ledger entry as evidence.

## Ranked trades and assessments

Ranking uses expected ROI first, then expected value. Rejected assessments remain visible so rejected opportunities can be studied.

| Rank | Event | Type | Side | Price USD | Model side prob. | EV | Exp. ROI | Gates | Decision | Outcome | Entry reasoning | Exit reasoning |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| 1 | SYNTHETIC-NBA-001 | full_game | YES | 0.58 | 63.24% | 0.0524 | 9.03% | 7/10 | REJECT | not settled | Not entered. YES model probability=0.6324; market price=$0.58.; Expected value=0.0524 in probability units; expected ROI=9.03%.; Target team=Synthetic Alpha; YES team=Synthetic Alpha; two-estimator disagreement=0.0484; simulation disagreement=0.2444. Disagreement is the primary confidence signal.; Validation passed 7/10 gates (70.0%); mandatory gates passed=False.; Sizing is a standardized one-unit paper/demo candidate only when all gates pass; no order is placed by this function. Concerns: G01_verified_provenance: Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order.; G03_estimator_disagreement: Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal.; G07_out_of_sample_performance: A passing out-of-sample backtest is required; in-sample results do not qualify. | No exit because no order was placed. |
| 2 | SYNTHETIC-NFL-001 | full_game | YES | 0.52 | 52.07% | 0.0007 | 0.13% | 5/10 | REJECT | not settled | Not entered. YES model probability=0.5207; market price=$0.52.; Expected value=0.0007 in probability units; expected ROI=0.13%.; Target team=Synthetic Gamma; YES team=Synthetic Gamma; two-estimator disagreement=0.0352; simulation disagreement=0.1327. Disagreement is the primary confidence signal.; Validation passed 5/10 gates (50.0%); mandatory gates passed=False.; Sizing is a standardized one-unit paper/demo candidate only when all gates pass; no order is placed by this function. Concerns: G01_verified_provenance: Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order.; G03_estimator_disagreement: Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal.; G04_positive_value: Expected value is missing, negative, or below threshold.; G05_confidence_floor: Selected-side probability is below the confidence floor.; G07_out_of_sample_performance: A passing out-of-sample backtest is required; in-sample results do not qualify. | No exit because no order was placed. |

### Validation gate audit

Every gate is shown, including passes, so the 75% calculation can be reproduced.

| Event | Gate | Passed | Mandatory | Reason | Metrics |
|---|---|---|---|---|---|
| SYNTHETIC-NBA-001 | G01_verified_provenance | False | True | Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order. | {'event_source_verified': False, 'games_verified': False, 'simulation_verified': False} |
| SYNTHETIC-NBA-001 | G02_minimum_history | True | False | Historical game count meets 30. | {'sample_size': 36, 'minimum': 30} |
| SYNTHETIC-NBA-001 | G03_estimator_disagreement | False | False | Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal. | {'disagreement': 0.048373133684742387, 'simulation_disagreement': 0.24437370134529512, 'maximum': 0.12} |
| SYNTHETIC-NBA-001 | G04_positive_value | True | False | Expected value meets the configured threshold. | {'expected_value': 0.052373701345295176, 'minimum': 0.03, 'side': 'YES'} |
| SYNTHETIC-NBA-001 | G05_confidence_floor | True | False | Selected side clears the confidence floor. | {'side_probability': 0.6323737013452951, 'minimum': 0.6} |
| SYNTHETIC-NBA-001 | G06_risk_limit | True | True | Position size and notional are inside risk limits. | {'units': 1.0, 'max_units': 1.0, 'notional_usd': 0.58, 'max_notional_usd': 10.0} |
| SYNTHETIC-NBA-001 | G07_out_of_sample_performance | False | True | A passing out-of-sample backtest is required; in-sample results do not qualify. | {'log_loss': 0.6, 'out_of_sample': True, 'source_verified': False, 'roi': 0.08, 'sample_size': 40, 'synthetic': True} |
| SYNTHETIC-NBA-001 | G08_luck_noise_band | True | False | Team luck is inside the +/-2 z-score noise band. | {'z_score': 1.4230249470757703, 'noise_band': [-2.0, 2.0]} |
| SYNTHETIC-NBA-001 | G09_market_liquidity | True | False | Market liquidity clears configured floors. | {'volume': 500, 'open_interest': 200, 'min_volume': 100, 'min_open_interest': 50} |
| SYNTHETIC-NBA-001 | G10_freshness_and_open_event | True | True | Data is fresh and the event is unresolved. | {'age_seconds': 0.0, 'injury_age_seconds': None, 'settled': False, 'final_score_verified': False} |
| SYNTHETIC-NFL-001 | G01_verified_provenance | False | True | Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order. | {'event_source_verified': False, 'games_verified': False, 'simulation_verified': False} |
| SYNTHETIC-NFL-001 | G02_minimum_history | True | False | Historical game count meets 30. | {'sample_size': 36, 'minimum': 30} |
| SYNTHETIC-NFL-001 | G03_estimator_disagreement | False | False | Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal. | {'disagreement': 0.03515637888935763, 'simulation_disagreement': 0.13266460919776524, 'maximum': 0.12} |
| SYNTHETIC-NFL-001 | G04_positive_value | False | False | Expected value is missing, negative, or below threshold. | {'expected_value': 0.0006646091977652313, 'minimum': 0.03, 'side': 'YES'} |
| SYNTHETIC-NFL-001 | G05_confidence_floor | False | False | Selected-side probability is below the confidence floor. | {'side_probability': 0.5206646091977652, 'minimum': 0.6} |
| SYNTHETIC-NFL-001 | G06_risk_limit | True | True | Position size and notional are inside risk limits. | {'units': 1.0, 'max_units': 1.0, 'notional_usd': 0.52, 'max_notional_usd': 10.0} |
| SYNTHETIC-NFL-001 | G07_out_of_sample_performance | False | True | A passing out-of-sample backtest is required; in-sample results do not qualify. | {'log_loss': 0.61, 'out_of_sample': True, 'source_verified': False, 'roi': 0.04, 'sample_size': 40, 'synthetic': True} |
| SYNTHETIC-NFL-001 | G08_luck_noise_band | True | False | Team luck is inside the +/-2 z-score noise band. | {'z_score': -0.9486832980505135, 'noise_band': [-2.0, 2.0]} |
| SYNTHETIC-NFL-001 | G09_market_liquidity | True | False | Market liquidity clears configured floors. | {'volume': 250, 'open_interest': 100, 'min_volume': 100, 'min_open_interest': 50} |
| SYNTHETIC-NFL-001 | G10_freshness_and_open_event | True | True | Data is fresh and the event is unresolved. | {'age_seconds': 0.0, 'injury_age_seconds': None, 'settled': False, 'final_score_verified': False} |

### Concerns and rejected opportunities

- **SYNTHETIC-NBA-001:** G01_verified_provenance: Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order.
- **SYNTHETIC-NBA-001:** G03_estimator_disagreement: Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal.
- **SYNTHETIC-NBA-001:** G07_out_of_sample_performance: A passing out-of-sample backtest is required; in-sample results do not qualify.
- **SYNTHETIC-NFL-001:** G01_verified_provenance: Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order.
- **SYNTHETIC-NFL-001:** G03_estimator_disagreement: Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal.
- **SYNTHETIC-NFL-001:** G04_positive_value: Expected value is missing, negative, or below threshold.
- **SYNTHETIC-NFL-001:** G05_confidence_floor: Selected-side probability is below the confidence floor.
- **SYNTHETIC-NFL-001:** G07_out_of_sample_performance: A passing out-of-sample backtest is required; in-sample results do not qualify.

## Event-type ranking

| Event type | Assessments | Eligible | Settled | Wins | Losses | Profit units | ROI | Avg. gate pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full_game | 2 | 0 | 0 | 0 | 0 | 0.0000 | — | 60.00% |

## Simulation results

Synthetic simulations are labeled and are not evidence of a live edge.

| Event | Type | Iterations | Target probability | Mean score / prop mean | Source verified | Synthetic |
|---|---|---:|---:|---:|---|---|
| SYNTHETIC-NBA-001 | full_game | 2000 | 38.80% | 100.9985 | False | True |
| SYNTHETIC-NFL-001 | full_game | 2000 | 38.80% | 100.9985 | False | True |

### Player-prop simulations

| Player / event | Line | Side | Selected probability | Mean | Source verified | Synthetic |
|---|---:|---|---:|---:|---|---|
| SYNTHETIC-NBA-001 / SYNTHETIC-PLAYER-001 | 20.5 | over | 48.25% | 20.34359940046426 | False | True |
| SYNTHETIC-NFL-001 / SYNTHETIC-PLAYER-001 | 20.5 | over | 48.25% | 20.34359940046426 | False | True |

## Time / price analysis

- Observations: **5**
- Pearson correlation(time seconds, price cents): **0.0**
- Slope: **0.0 cents/hour**
- Absolute jumps >= $0.10: **2**
- A price jump is not attributed to news without an independently verified source.
  - SYNTHETIC-NBA-001: -11.00 cents; no news link supplied; cause unverified; news=none
  - SYNTHETIC-NBA-001: +10.00 cents; no news link supplied; cause unverified; news=none

### Price observations in USD and elapsed seconds

| Event | Timestamp | Elapsed seconds | Price USD | News URL |
|---|---|---:|---:|---|
| SYNTHETIC-NBA-001 | 2026-12-25T20:00:00Z | 0.0 | 0.50 | none |
| SYNTHETIC-NBA-001 | 2026-12-25T20:10:00Z | 600.0 | 0.52 | none |
| SYNTHETIC-NBA-001 | 2026-12-25T20:20:00Z | 1200.0 | 0.55 | none |
| SYNTHETIC-NBA-001 | 2026-12-25T20:30:00Z | 1800.0 | 0.44 | none |
| SYNTHETIC-NBA-001 | 2026-12-25T20:40:00Z | 2400.0 | 0.54 | none |

## Questions to answer to significantly increase performance

1. Do the two estimators remain calibrated out of sample across each sport and event type?
2. Which weather forecast revisions precede contract moves of at least $0.10, and which moves have no verified news cause?
3. How do injury-report revision time and retrieval time affect minutes, game flow, and within-game win-probability swings?
4. Does the one-unit policy outperform confidence-scaled sizing after costs and out-of-sample validation?
5. What measured rho is required for each parlay, and how large is the error versus the naive product?
6. Does the market-anchored prior improve log loss without leaking closing-line information?
7. Which sports, player props, and event types have enough verified history for a 75% gate decision?
8. How do rest, back-to-backs, three-in-four schedules, and travel distance change out-of-sample performance?
9. Which low-performing ideas should be removed, and which replacement ideas have passed pre-registration?
10. Can every published pick hash be verified after official final-score settlement?

## Limitations and flagged for review

- This isolated module does not modify the shared dashboard or master-link document owned by the integration agent.
- Kalshi and official sports feeds are not reachable from this sandbox unless a separate verified connection succeeds.
- No KALSHI credentials are present in the local environment; no live/demo authentication or order has been verified.
- Synthetic fixtures demonstrate code paths only and must never be used as evidence of profitability.
- The normal-margin and player-adjustment models are simplifying assumptions, not official statistics.
- Hash chains detect tampering only when the head/hash is independently preserved; they are not external notarization.

## Suggested changes for review

- Keep projection and bet surfaces separate; publish estimator disagreement as the headline and the blend underneath.
- Add verified official result feeds before enabling settlement or any order path.
- Replace heuristic player adjustments with out-of-sample tested injury/minutes models.
- Record every rejected idea and promote replacements only after pre-registration and out-of-sample tests.
