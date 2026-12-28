# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0054 | +11.6 | 203.2 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -66.3 | 141.2 | -0.528 |
| ESPN-401915453 | 0.587 | 0.638 | 0.050 | 0.613 | 0.0064 | +2.6 | 80.9 | +0.140 |
| ESPN-401874423 | 0.552 | 0.435 | 0.117 | 0.494 | 0.0064 | +1.6 | 106.1 | +0.102 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.7 | 88.6 | +0.171 |
| ESPN-401874425 | 0.390 | 0.505 | 0.116 | 0.447 | 0.0064 | -3.4 | 88.6 | +0.045 |
| ESPN-401874428 | 0.391 | 0.578 | 0.187 | 0.484 | 0.0064 | -3.4 | 84.7 | -0.182 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.6 | 84.7 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.7 | 85.1 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0061 | +5.9 | 83.3 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0059 | +8.5 | 72.4 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +2.5 | 93.1 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

