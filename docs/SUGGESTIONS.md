# Suggestions & Change Log — SaveHumanity

Each suggestion states rationale and a test. Implemented items must cite their test result; rejected/low-performing ideas stay here for review (never deleted).

| ID | Status | Suggestion | Rationale | Test / result |
|---|---|---|---|---|
| S1 | Implemented | Headline = A/B disagreement, blend underneath | Single blended rating hid model uncertainty | Unit test `test_two_estimators_disagreement_headline`; dashboard separates surfaces |
| S2 | Implemented | Pin home advantage to measured home-win rate | Free fitting overfits small samples | `pinned_home_advantage_pts`; league rate from verified finals only |
| S3 | Implemented | Market-anchored prior weighted by OOS log-loss | Model-only probabilities ignore market info | `market_anchor_blend` inverse-logloss weights from walk-forward backtest |
| S4 | Implemented | Parlay copula price + naive product printed | Naive product misprices correlated legs | `test_copula_vs_naive`; measured-rho phi from gamelog co-hits when n≥100 |
| S5 | Implemented | 1-unit confidence staking (≤1 unit/event, heat cap) | Standardizes sizing; prevents martingale blow-ups | `test_staking_cap_one_unit` |
| S6 | Implemented | Sealed hash-chain ledger before tip | Tamper-evident audit trail | `test_ledger_tamper_evident` |
| S7 | Proposed | Ablate rest/travel priors OOS; drop if harmful | Priors are documented guesses | Backtest harness ready; needs live season data |
| S8 | Proposed | Calibrate weather forecast sd from NWS revision history | sd=3°F prior may misprice buckets | Forecast table accumulating in Actions runs |
| S9 | Proposed | Event-study ≥$0.10 jumps vs settlement direction | Jumps may be news (informative) or noise | `jump_flags` table + news search links |
| S10 | Proposed | Enable websockets tick tracker in Actions | Finer price-time series than 3h polling | Needs `websockets` dep + long-running job |
