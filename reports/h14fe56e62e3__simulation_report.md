# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0055 | +11.6 | 203.6 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0002 | -65.8 | 141.6 | -0.528 |
| ESPN-401915453 | 0.587 | 0.643 | 0.056 | 0.615 | 0.0064 | +2.8 | 81.2 | +0.148 |
| ESPN-401874423 | 0.552 | 0.432 | 0.120 | 0.492 | 0.0064 | +1.3 | 106.2 | +0.106 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.7 | 88.7 | +0.171 |
| ESPN-401874425 | 0.390 | 0.505 | 0.116 | 0.447 | 0.0064 | -3.3 | 88.0 | +0.045 |
| ESPN-401874428 | 0.391 | 0.575 | 0.185 | 0.483 | 0.0064 | -3.4 | 85.2 | -0.178 |
| ESPN-401874429 | 0.761 | 0.474 | 0.287 | 0.617 | 0.0058 | +8.5 | 84.8 | +0.150 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.7 | 85.2 | -0.108 |
| ESPN-401874396 | 0.689 | 0.614 | 0.075 | 0.652 | 0.0062 | +6.2 | 83.0 | -0.082 |
| ESPN-401923399 | 0.755 | 0.643 | 0.112 | 0.699 | 0.0059 | +8.5 | 72.4 | +0.064 |
| ESPN-401874433 | 0.597 | 0.365 | 0.232 | 0.481 | 0.0064 | +3.3 | 93.1 | -0.254 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

