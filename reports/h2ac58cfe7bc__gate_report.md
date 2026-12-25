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
| ESPN-401873148 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.101, EV=-0.068, luck_z=+0.85 |
| ESPN-401873152 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.066, EV=-0.116, luck_z=-0.63 |
| ESPN-401873153 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.335, EV=-0.010, luck_z=+1.32 |
| ESPN-401874320 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.202, EV=-0.034, luck_z=+23.22 |
| ESPN-401874420 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.278, EV=-0.202, luck_z=+4.90 |
| ESPN-401915453 | 10/10 | 100% | TRADE | 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.072, luck_z=+1.13 |
| ESPN-401874423 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.011, EV=-0.043, luck_z=+1.67 |
| ESPN-401874425 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.100, EV=+0.030, luck_z=+2.51 |
| ESPN-401874428 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.141, EV=-0.109, luck_z=+2.49 |
| ESPN-401923399 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.077, luck_z=+1.93 |
| ESPN-401874433 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.206, EV=-0.214, luck_z=+1.32 |
| ESPN-401912976 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.239, EV=+0.330, luck_z=+5.14 |
