# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401910197 | 0.677 | 0.878 | 0.201 | 0.778 | 0.0062 | +5.4 | 227.6 | -0.057 |
| ESPN-401910200 | 0.520 | 0.191 | 0.329 | 0.356 | 0.0065 | +0.4 | 230.8 | -0.143 |
| ESPN-401910199 | 0.781 | 0.905 | 0.124 | 0.843 | 0.0057 | +9.8 | 226.6 | +0.008 |
| ESPN-401910195 | 0.700 | 0.422 | 0.278 | 0.561 | 0.0061 | +6.4 | 229.4 | -0.533 |
| ESPN-401873152 | 0.653 | 0.888 | 0.235 | 0.771 | 0.0063 | +4.7 | 54.5 | +0.128 |
| ESPN-401873153 | 0.562 | 0.404 | 0.158 | 0.483 | 0.0064 | +2.0 | 49.3 | +0.238 |
| ESPN-401874320 | 0.838 | 0.635 | 0.202 | 0.736 | 0.0053 | +12.3 | 203.6 | -0.036 |
| ESPN-401874342 | 0.000 | 0.690 | 0.690 | 0.345 | 0.0000 | -65.6 | 141.6 | -0.528 |
| ESPN-401915453 | 0.587 | 0.633 | 0.045 | 0.610 | 0.0064 | +2.6 | 80.8 | +0.132 |
| ESPN-401874423 | 0.552 | 0.445 | 0.107 | 0.499 | 0.0064 | +1.9 | 106.0 | +0.087 |
| ESPN-401874427 | 0.409 | 0.599 | 0.190 | 0.504 | 0.0064 | -2.4 | 88.9 | +0.171 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0064 | -3.4 | 88.3 | +0.023 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0063 | -3.1 | 84.5 | -0.116 |
| ESPN-401874429 | 0.761 | 0.458 | 0.302 | 0.610 | 0.0059 | +8.5 | 84.8 | +0.173 |
| ESPN-401874430 | 0.681 | 0.500 | 0.181 | 0.590 | 0.0062 | +5.9 | 84.9 | -0.108 |
| ESPN-401874396 | 0.689 | 0.568 | 0.122 | 0.628 | 0.0062 | +5.6 | 82.8 | -0.018 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0059 | +8.2 | 72.4 | +0.076 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0064 | +3.1 | 92.9 | -0.218 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 6000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

