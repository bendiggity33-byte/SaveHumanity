# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401910197 | 0.677 | 0.857 | 0.180 | 0.767 | 0.0062 | +5.5 | 227.6 | -0.030 |
| ESPN-401910200 | 0.520 | 0.293 | 0.228 | 0.407 | 0.0065 | +0.6 | 231.2 | -0.004 |
| ESPN-401910199 | 0.781 | 0.864 | 0.083 | 0.822 | 0.0057 | +9.7 | 226.9 | +0.064 |
| ESPN-401910195 | 0.719 | 0.902 | 0.183 | 0.810 | 0.0060 | +7.4 | 229.5 | +0.089 |
| ESPN-401873149 | 0.574 | 0.576 | 0.002 | 0.575 | 0.0064 | +2.4 | 48.8 | +0.414 |
| ESPN-401873152 | 0.653 | 0.831 | 0.177 | 0.742 | 0.0063 | +4.5 | 54.6 | +0.042 |
| ESPN-401873153 | 0.562 | 0.279 | 0.283 | 0.421 | 0.0064 | +1.8 | 49.7 | +0.057 |
| ESPN-401874320 | 0.838 | 0.635 | 0.202 | 0.736 | 0.0055 | +11.4 | 203.0 | -0.036 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -66.3 | 141.4 | -0.528 |
| ESPN-401915453 | 0.587 | 0.633 | 0.045 | 0.610 | 0.0064 | +3.0 | 80.9 | +0.132 |
| ESPN-401874423 | 0.552 | 0.451 | 0.102 | 0.501 | 0.0064 | +1.8 | 106.1 | +0.079 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.7 | 88.7 | +0.171 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0064 | -3.3 | 88.2 | +0.023 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0063 | -3.6 | 84.9 | -0.116 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.4 | 85.0 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.5 | 85.3 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0061 | +6.0 | 83.3 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0059 | +8.4 | 72.4 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +2.8 | 93.1 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

