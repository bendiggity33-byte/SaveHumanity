# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401910197 | 0.677 | 0.857 | 0.180 | 0.767 | 0.0062 | +5.4 | 227.5 | -0.030 |
| ESPN-401910200 | 0.520 | 0.293 | 0.228 | 0.407 | 0.0065 | +0.5 | 231.0 | -0.004 |
| ESPN-401910199 | 0.781 | 0.864 | 0.083 | 0.822 | 0.0058 | +9.3 | 226.7 | +0.064 |
| ESPN-401910195 | 0.719 | 0.631 | 0.087 | 0.675 | 0.0060 | +7.1 | 229.5 | -0.307 |
| ESPN-401873152 | 0.653 | 0.875 | 0.222 | 0.764 | 0.0063 | +4.8 | 54.8 | +0.108 |
| ESPN-401873153 | 0.562 | 0.284 | 0.278 | 0.423 | 0.0064 | +1.7 | 49.3 | +0.064 |
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0054 | +12.1 | 203.2 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -65.7 | 141.2 | -0.528 |
| ESPN-401915453 | 0.587 | 0.633 | 0.045 | 0.610 | 0.0064 | +2.7 | 81.1 | +0.132 |
| ESPN-401874423 | 0.552 | 0.451 | 0.102 | 0.501 | 0.0064 | +1.9 | 105.9 | +0.079 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.8 | 88.9 | +0.171 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0064 | -3.0 | 88.3 | +0.023 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0064 | -3.5 | 84.6 | -0.116 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.2 | 85.0 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.9 | 85.0 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0062 | +5.8 | 83.4 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0059 | +8.5 | 72.4 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +3.0 | 93.2 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

