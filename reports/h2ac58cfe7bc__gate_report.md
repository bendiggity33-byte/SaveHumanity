# VALIDATION GATE REPORT

Ten gates per event. A trade is allowed when **≥ 75% (8 of 10)** gates pass.
Every gate records its evidence and the reasoning behind the pass/fail, for both
accepted and rejected opportunities.

## Gate roster

| # | Gate | What it protects against |
|---|------|--------------------------|
| 1 | `data_freshness_provenance` | Stale or unofficial inputs |
| 2 | `simulation_convergence` | Monte Carlo noise dominating the edge |
| 3 | `estimator_agreement` | A single model being wrong with confidence |
| 4 | `expected_value_edge` | Paying fees for no edge |
| 5 | `luck_band` | Leaning on a team whose record is noise |
| 6 | `injury_certainty` | Trading into unresolved key-player status |
| 7 | `rest_travel_sanity` | Ignoring fatigue/travel effects |
| 8 | `market_liquidity` | Not being able to exit |
| 9 | `risk_reward` | Bad payoff geometry |
| 10 | `preregistration_ledger` | Post-hoc rationalisation |

## Per-event results

| Event | Passed | Fraction | Decision | Reasoning |
|-------|--------|----------|----------|-----------|
| ESPN-401910197 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.180, EV=-0.030, luck_z=+1.55 |
| ESPN-401910200 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.222, EV=+0.004, luck_z=-0.75 |
| ESPN-401910199 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.083, EV=+0.064, luck_z=-0.44 |
| ESPN-401910195 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.162, EV=+0.057, luck_z=-0.59 |
| ESPN-401873144 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.304, EV=+0.444, luck_z=+0.51 |
| ESPN-401873146 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.368, EV=-0.317, luck_z=-0.96 |
| ESPN-401873148 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.037, EV=-0.255, luck_z=+0.85 |
| ESPN-401873149 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.302, EV=+0.026, luck_z=+0.73 |
| ESPN-401873150 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.242, EV=+0.272, luck_z=-1.17 |
| ESPN-401873151 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.046, EV=-0.362, luck_z=-0.88 |
| ESPN-401873152 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.060, EV=-0.131, luck_z=-0.63 |
| ESPN-401873153 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.299, EV=+0.035, luck_z=+1.32 |
| ESPN-401874320 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.202, EV=-0.036, luck_z=+23.22 |
| ESPN-401874342 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.690, EV=-0.528, luck_z=+24.25 |
| ESPN-401915453 | 10/10 | 100% | TRADE | 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.067, luck_z=+1.13 |
| ESPN-401874423 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.083, EV=+0.053, luck_z=+1.67 |
| ESPN-401874427 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.190, EV=+0.171, luck_z=+1.85 |
| ESPN-401874425 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.100, EV=+0.023, luck_z=+2.51 |
| ESPN-401874428 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.141, EV=-0.116, luck_z=+2.49 |
| ESPN-401874429 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.302, EV=+0.173, luck_z=+1.72 |
| ESPN-401874430 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.181, EV=-0.108, luck_z=+1.55 |
| ESPN-401874396 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.122, EV=-0.018, luck_z=+1.63 |
| ESPN-401923399 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.076, luck_z=+1.93 |
| ESPN-401874433 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.206, EV=-0.218, luck_z=+1.32 |
