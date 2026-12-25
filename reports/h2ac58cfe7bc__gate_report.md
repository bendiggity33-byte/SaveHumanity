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
| SEED-NBA-0001 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.023, EV=+0.037, luck_z=+4.40 |
| SEED-NBA-0002 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.094, EV=-0.019, luck_z=+1.61 |
| SEED-NBA-0003 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.037, EV=+0.156, luck_z=+2.60 |
| SEED-NBA-0004 | 6/10 | 60% | NO_TRADE | 6/10 gates passed (60% vs required 75%); disagreement=0.210, EV=+0.010, luck_z=+1.09 |
| SEED-NFL-1001 | 8/10 | 80% | TRADE | 8/10 gates passed (80% vs required 75%); disagreement=0.007, EV=+0.089, luck_z=+1.76 |
| SEED-NFL-1002 | 7/10 | 70% | NO_TRADE | 7/10 gates passed (70% vs required 75%); disagreement=0.105, EV=+0.092, luck_z=+3.55 |
