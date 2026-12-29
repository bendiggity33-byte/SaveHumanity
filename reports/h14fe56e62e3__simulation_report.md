# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| SEED-NBA-0001 | 0.678 | 0.655 | 0.023 | 0.667 | 0.0061 | +6.2 | 227.4 | +0.030 |
| SEED-NBA-0002 | 0.548 | 0.454 | 0.094 | 0.501 | 0.0064 | +1.7 | 235.2 | -0.026 |
| SEED-NBA-0003 | 0.765 | 0.728 | 0.037 | 0.746 | 0.0056 | +10.2 | 231.7 | +0.149 |
| SEED-NBA-0004 | 0.595 | 0.385 | 0.210 | 0.490 | 0.0064 | +2.8 | 226.5 | +0.003 |
| SEED-NFL-1001 | 0.646 | 0.652 | 0.007 | 0.649 | 0.0063 | +4.5 | 32.9 | +0.082 |
| SEED-NFL-1002 | 0.644 | 0.539 | 0.105 | 0.592 | 0.0063 | +4.4 | 34.1 | +0.084 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

