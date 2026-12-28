# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401910197 | 0.677 | 0.930 | 0.253 | 0.804 | 0.0062 | +5.8 | 227.4 | -0.126 |
| ESPN-401910200 | 0.520 | 0.119 | 0.402 | 0.319 | 0.0065 | +0.6 | 231.2 | -0.240 |
| ESPN-401910199 | 0.781 | 0.910 | 0.129 | 0.846 | 0.0057 | +9.4 | 227.3 | +0.001 |
| ESPN-401873152 | 0.653 | 0.932 | 0.279 | 0.793 | 0.0063 | +4.8 | 54.8 | +0.197 |
| ESPN-401873153 | 0.562 | 0.536 | 0.026 | 0.549 | 0.0064 | +1.6 | 49.6 | +0.440 |
| ESPN-401874320 | 0.838 | 0.638 | 0.200 | 0.738 | 0.0055 | +11.5 | 203.3 | -0.040 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -66.0 | 141.8 | -0.528 |
| ESPN-401915453 | 0.587 | 0.633 | 0.045 | 0.610 | 0.0064 | +2.7 | 80.9 | +0.132 |
| ESPN-401874423 | 0.552 | 0.451 | 0.102 | 0.501 | 0.0064 | +1.5 | 105.9 | +0.079 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -3.0 | 89.0 | +0.171 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0064 | -3.2 | 88.4 | +0.023 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0063 | -3.5 | 85.0 | -0.116 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.1 | 84.9 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.7 | 84.9 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0062 | +5.7 | 83.6 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0060 | +8.0 | 72.2 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +2.9 | 93.5 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

