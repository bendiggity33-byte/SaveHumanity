# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0055 | +11.3 | 203.2 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -66.0 | 140.9 | -0.528 |
| ESPN-401915453 | 0.587 | 0.643 | 0.056 | 0.615 | 0.0064 | +2.5 | 80.7 | +0.148 |
| ESPN-401874423 | 0.552 | 0.435 | 0.117 | 0.494 | 0.0064 | +1.6 | 106.2 | +0.102 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.9 | 88.8 | +0.171 |
| ESPN-401874425 | 0.390 | 0.505 | 0.116 | 0.447 | 0.0063 | -3.9 | 88.3 | +0.045 |
| ESPN-401874428 | 0.391 | 0.575 | 0.185 | 0.483 | 0.0064 | -3.3 | 85.0 | -0.178 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.6 | 84.9 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.4 | 85.4 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0061 | +6.2 | 83.4 | -0.018 |
| ESPN-401923399 | 0.755 | 0.646 | 0.109 | 0.700 | 0.0059 | +8.2 | 72.6 | +0.068 |
| ESPN-401874433 | 0.597 | 0.367 | 0.230 | 0.482 | 0.0064 | +2.8 | 92.7 | -0.250 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

