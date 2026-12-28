# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0054 | +11.7 | 203.0 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -66.4 | 141.6 | -0.528 |
| ESPN-401915453 | 0.587 | 0.638 | 0.050 | 0.613 | 0.0064 | +2.7 | 80.7 | +0.140 |
| ESPN-401874423 | 0.552 | 0.435 | 0.117 | 0.494 | 0.0064 | +1.5 | 106.0 | +0.102 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.7 | 88.9 | +0.171 |
| ESPN-401874425 | 0.390 | 0.505 | 0.116 | 0.447 | 0.0064 | -3.4 | 88.4 | +0.045 |
| ESPN-401874428 | 0.391 | 0.575 | 0.185 | 0.483 | 0.0064 | -3.3 | 84.9 | -0.178 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.4 | 84.7 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.2 | 84.5 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0062 | +5.9 | 83.6 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0059 | +8.3 | 72.7 | +0.076 |
| ESPN-401874433 | 0.597 | 0.365 | 0.232 | 0.481 | 0.0064 | +3.0 | 93.1 | -0.254 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

