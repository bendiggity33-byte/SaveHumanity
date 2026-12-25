# SIMULATION REPORT

Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.
Home-court advantage is pinned to the measured home-win rate, never fitted freely.

| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |
|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|
| ESPN-401873148 | 0.718 | 0.617 | 0.101 | 0.667 | 0.0086 | +7.2 | 53.0 | -0.068 |
| ESPN-401873152 | 0.653 | 0.719 | 0.066 | 0.686 | 0.0088 | +5.1 | 54.5 | -0.116 |
| ESPN-401873153 | 0.562 | 0.227 | 0.335 | 0.395 | 0.0091 | +2.2 | 49.5 | -0.010 |
| ESPN-401874320 | 0.838 | 0.635 | 0.202 | 0.736 | 0.0078 | +11.2 | 203.1 | -0.034 |
| ESPN-401874420 | 0.721 | 0.443 | 0.278 | 0.582 | 0.0086 | +6.6 | 91.2 | -0.202 |
| ESPN-401915453 | 0.587 | 0.588 | 0.001 | 0.588 | 0.0090 | +2.6 | 81.1 | +0.072 |
| ESPN-401874423 | 0.552 | 0.542 | 0.011 | 0.547 | 0.0091 | +1.7 | 106.3 | -0.043 |
| ESPN-401874425 | 0.390 | 0.490 | 0.100 | 0.440 | 0.0090 | -3.2 | 88.4 | +0.030 |
| ESPN-401874428 | 0.391 | 0.531 | 0.141 | 0.461 | 0.0090 | -3.3 | 85.3 | -0.109 |
| ESPN-401923399 | 0.755 | 0.651 | 0.104 | 0.703 | 0.0083 | +8.7 | 72.4 | +0.077 |
| ESPN-401874433 | 0.597 | 0.391 | 0.206 | 0.494 | 0.0090 | +3.0 | 92.9 | -0.214 |
| ESPN-401912976 | 1.000 | 0.760 | 0.239 | 0.880 | 0.0012 | +39.9 | 139.5 | +0.330 |

## Method

- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.
- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.
- Monte Carlo: 3000 games simulated with Gaussian scoring noise; SE must clear the convergence gate.
- Injury adjustments redistribute minutes/production between teammates before simulating.

