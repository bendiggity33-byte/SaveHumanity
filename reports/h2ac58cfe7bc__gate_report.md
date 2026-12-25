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
| ESPN-401909099 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.109, EV=-0.288, luck_z=+2.24 |
| ESPN-401873145 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.346, EV=+0.066, luck_z=-0.56 |
| ESPN-401873144 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.099, EV=+0.135, luck_z=+0.51 |
| ESPN-401873146 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.173, EV=-0.055, luck_z=-0.96 |
| ESPN-401873142 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.131, EV=-0.099, luck_z=+1.56 |
| ESPN-401873148 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.101, EV=-0.072, luck_z=+0.85 |
| ESPN-401873149 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.224, EV=+0.137, luck_z=+0.73 |
| ESPN-401873150 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.159, EV=+0.148, luck_z=-1.17 |
| ESPN-401873151 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.240, EV=-0.129, luck_z=-0.65 |
| ESPN-401873152 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.063, EV=-0.127, luck_z=-0.63 |
| ESPN-401873153 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.335, EV=-0.016, luck_z=+1.32 |
| ESPN-401874320 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.202, EV=-0.036, luck_z=+23.22 |
| ESPN-401874342 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.690, EV=-0.528, luck_z=+24.25 |
| ESPN-401874418 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.188, EV=-0.107, luck_z=+1.61 |
| ESPN-401874419 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.159, EV=+0.010, luck_z=+2.24 |
| ESPN-401874420 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.278, EV=-0.208, luck_z=+4.90 |
| ESPN-401915453 | 10/10 | 100% | TRADE | 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.067, luck_z=+1.13 |
| ESPN-401874423 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.011, EV=-0.050, luck_z=+1.67 |
| ESPN-401874427 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.190, EV=+0.171, luck_z=+1.85 |
| ESPN-401874425 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.100, EV=+0.023, luck_z=+2.51 |
| ESPN-401874428 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.141, EV=-0.116, luck_z=+2.49 |
| ESPN-401874429 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.302, EV=+0.173, luck_z=+1.72 |
| ESPN-401874430 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.181, EV=-0.108, luck_z=+1.55 |
| ESPN-401874396 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.122, EV=-0.018, luck_z=+1.63 |
| ESPN-401923399 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.076, luck_z=+1.93 |
| ESPN-401874433 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.206, EV=-0.218, luck_z=+1.32 |
| ESPN-401912976 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.239, EV=+0.323, luck_z=+5.14 |
