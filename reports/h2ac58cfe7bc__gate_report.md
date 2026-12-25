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
<<<<<<< HEAD
| SEED-NBA-0001 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.023, EV=+0.030, luck_z=+4.40 |
| SEED-NBA-0002 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.094, EV=-0.026, luck_z=+1.61 |
| SEED-NBA-0003 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.037, EV=+0.149, luck_z=+2.60 |
| SEED-NBA-0004 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.210, EV=+0.003, luck_z=+1.09 |
| SEED-NFL-1001 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.007, EV=+0.082, luck_z=+1.76 |
| SEED-NFL-1002 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.105, EV=+0.084, luck_z=+3.55 |
=======
| ESPN-401909098 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.115, EV=+0.147, luck_z=+1.55 |
| ESPN-401909099 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.042, EV=-0.067, luck_z=+2.24 |
| ESPN-401873145 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.346, EV=+0.068, luck_z=-0.56 |
| ESPN-401873144 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.099, EV=+0.142, luck_z=+0.51 |
| ESPN-401873146 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.173, EV=-0.048, luck_z=-0.96 |
| ESPN-401873142 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.188, EV=-0.010, luck_z=+1.56 |
| ESPN-401873148 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.101, EV=-0.068, luck_z=+0.85 |
| ESPN-401873149 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.229, EV=+0.137, luck_z=+0.73 |
| ESPN-401873150 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.159, EV=+0.154, luck_z=-1.17 |
| ESPN-401873151 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.242, EV=-0.118, luck_z=-0.65 |
| ESPN-401873152 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.066, EV=-0.116, luck_z=-0.63 |
| ESPN-401873153 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.335, EV=-0.010, luck_z=+1.32 |
| ESPN-401874320 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.202, EV=-0.034, luck_z=+23.22 |
| ESPN-401874342 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.690, EV=-0.530, luck_z=+24.25 |
| ESPN-401874418 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.188, EV=-0.099, luck_z=+1.61 |
| ESPN-401874419 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.159, EV=+0.017, luck_z=+2.24 |
| ESPN-401874420 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.278, EV=-0.202, luck_z=+4.90 |
| ESPN-401915453 | 10/10 | 100% | TRADE | 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.072, luck_z=+1.13 |
| ESPN-401874423 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.011, EV=-0.043, luck_z=+1.67 |
| ESPN-401874427 | 9/10 | 90% | TRADE | 9/10 gates passed (90% vs required 75%); disagreement=0.190, EV=+0.176, luck_z=+1.85 |
| ESPN-401874425 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.100, EV=+0.030, luck_z=+2.51 |
| ESPN-401874428 | 5/10 | 50% | NO_TRADE | 5/10 gates passed (50% vs required 75%); disagreement=0.141, EV=-0.109, luck_z=+2.49 |
| ESPN-401874429 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.302, EV=+0.180, luck_z=+1.72 |
| ESPN-401874430 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.181, EV=-0.100, luck_z=+1.55 |
| ESPN-401874396 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.122, EV=-0.012, luck_z=+1.63 |
| ESPN-401923399 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.077, luck_z=+1.93 |
| ESPN-401874433 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.206, EV=-0.214, luck_z=+1.32 |
| ESPN-401912976 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.239, EV=+0.330, luck_z=+5.14 |
>>>>>>> origin/main
