# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401910197 | 0.677 | 0.855 | 0.177 | 0.766 | 0.0062 | +5.6 | 227.8 | -0.026 |
| ESPN-401910200 | 0.520 | 0.298 | 0.222 | 0.409 | 0.0065 | +0.6 | 230.7 | +0.004 |
| ESPN-401910199 | 0.781 | 0.864 | 0.083 | 0.822 | 0.0057 | +9.5 | 227.1 | +0.064 |
| ESPN-401910195 | 0.719 | 0.891 | 0.173 | 0.805 | 0.0061 | +6.9 | 229.2 | +0.073 |
| ESPN-401873149 | 0.563 | 0.495 | 0.068 | 0.529 | 0.0064 | +2.1 | 49.2 | +0.370 |
| ESPN-401873152 | 0.653 | 0.735 | 0.081 | 0.694 | 0.0062 | +5.0 | 54.6 | -0.101 |
| ESPN-401873153 | 0.562 | 0.219 | 0.343 | 0.391 | 0.0064 | +2.0 | 49.4 | -0.027 |
| ESPN-401874320 | 0.838 | 0.635 | 0.202 | 0.736 | 0.0054 | +11.6 | 203.3 | -0.036 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -65.9 | 141.2 | -0.528 |
| ESPN-401915453 | 0.587 | 0.588 | 0.001 | 0.588 | 0.0064 | +2.5 | 80.7 | +0.067 |
| ESPN-401874423 | 0.552 | 0.458 | 0.094 | 0.505 | 0.0064 | +1.3 | 105.9 | +0.068 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.5 | 89.2 | +0.171 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0063 | -3.7 | 88.1 | +0.023 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0064 | -3.2 | 84.9 | -0.116 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.4 | 85.2 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.8 | 85.1 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0062 | +5.5 | 83.2 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0058 | +8.6 | 71.9 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +2.9 | 93.1 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

