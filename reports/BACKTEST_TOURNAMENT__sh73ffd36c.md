# BACKTEST TOURNAMENT — historical walk-forward (session sh73ffd36c)
_Generated 2026-12-29T03:01:49.255350+00:00 · spec sha256 `1d8de28bf36b66fb…` · 195 pre-registered configs · DEMO/paper units only._

> **How to read this:** every strategy was frozen (hash above) BEFORE evaluation and run over identical test games. Entry-at-close ROI is the hardest test (beating the sharp closing price). With hundreds of configs, the top ROI is inflated by selection (winner's curse) — trust t-stats, bootstrap CIs, split-half stability, and the Bonferroni flag, not rank 1.

## Dataset: pinnacle
Coverage: {"total": 10158, "skipped_3way": 10243, "skipped_bad": 0, "leagues": 6} · test games: 6097

### Estimator probability quality (test slice, all games)

| Estimator | n | Brier | Logloss | Accuracy |
|---|---|---|---|---|
| elo | 6097 | 0.2390 | 0.6703 | 0.581 |
| diff | 6097 | 0.2340 | 0.6598 | 0.605 |
| blend | 6097 | 0.2426 | 0.6776 | 0.550 |
| margin | 6097 | 0.2425 | 0.6775 | 0.550 |
| market_open | 6097 | 0.2173 | 0.6219 | 0.641 |
| market_close | 6097 | 0.2159 | 0.6190 | 0.648 |

Monte Carlo check: analytic vs 20,000-draw MC on 300 games — mean |Δ| 0.00279, max |Δ| 0.01007.

### Strategy leaderboard (pinnacle) — top 25 by fee-adjusted ROI
Bonferroni-style |t| threshold for 195 configs ≈ 3.25 (rough).

| # | Strategy | Bets | Win% | ROI gross | ROI fee-adj | t | MaxDD (units) | 95% boot CI | H1/H2 ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `blend_shrunk_open|open|edge0.10|gates0.90` | 553 | 23.0% | +4.42% | -0.98% | -0.11 | -29.2 | [-0.174, +0.169] | -2.85%/+0.88% |
| 2 | `BASE|favorite_close|always` ★ | 6015 | 64.4% | -2.24% | -4.63% | -4.77 | -302.0 | [-0.065, -0.027] | -3.33%/-5.92% |
| 3 | `elo|open|edge0.10|gates1.00` | 419 | 38.4% | -0.33% | -4.64% | -0.70 | -48.9 | [-0.168, +0.084] | +8.20%/-17.41% |
| 4 | `blend|open|edge0.03|gates0.75` | 3144 | 40.1% | -0.48% | -4.70% | -2.05 | -184.5 | [-0.092, -0.002] | -11.16%/+1.76% |
| 5 | `blend|open|edge0.03|gates0.80` | 3144 | 40.1% | -0.48% | -4.70% | -2.05 | -184.5 | [-0.092, -0.002] | -11.16%/+1.76% |
| 6 | `blend|open|edge0.03|gates0.60` | 3214 | 40.0% | -0.76% | -4.97% | -2.20 | -188.6 | [-0.093, -0.007] | -11.04%/+1.10% |
| 7 | `elo|close|edge0.06|gates1.00` | 1057 | 40.9% | -0.91% | -5.07% | -1.27 | -89.5 | [-0.126, +0.032] | -8.46%/-1.68% |
| 8 | `blend|open|edge0.03|gates0.90` | 2761 | 40.1% | -0.87% | -5.07% | -2.08 | -173.0 | [-0.101, -0.002] | -10.81%/+0.66% |
| 9 | `BASE|home_close|always` ★ | 6043 | 52.6% | -2.18% | -5.43% | -3.82 | -339.9 | [-0.082, -0.025] | -4.17%/-6.69% |
| 10 | `elo|open|edge0.03|gates0.90` | 2847 | 41.1% | -1.48% | -5.58% | -2.38 | -173.9 | [-0.101, -0.009] | -9.42%/-1.75% |
| 11 | `blend_shrunk_open|open|edge0.00|gates0.90` | 3572 | 37.5% | -1.26% | -5.60% | -2.39 | -233.4 | [-0.101, -0.010] | -11.77%/+0.56% |
| 12 | `blend_shrunk_open|open|edge0.00|gates0.75` | 4425 | 37.1% | -1.31% | -5.69% | -2.68 | -254.6 | [-0.098, -0.015] | -9.90%/-1.49% |
| 13 | `blend_shrunk_open|open|edge0.00|gates0.80` | 4425 | 37.1% | -1.31% | -5.69% | -2.68 | -254.6 | [-0.098, -0.015] | -9.90%/-1.49% |
| 14 | `elo|open|edge0.03|gates0.75` | 3249 | 40.7% | -1.57% | -5.70% | -2.59 | -198.5 | [-0.098, -0.015] | -8.15%/-3.25% |
| 15 | `elo|open|edge0.03|gates0.80` | 3249 | 40.7% | -1.57% | -5.70% | -2.59 | -198.5 | [-0.098, -0.015] | -8.15%/-3.25% |
| 16 | `blend|open|edge0.00|gates0.90` | 3629 | 41.5% | -1.66% | -5.73% | -2.78 | -213.5 | [-0.097, -0.016] | -10.24%/-1.23% |
| 17 | `blend|open|edge0.00|gates0.60` | 4344 | 41.3% | -1.69% | -5.77% | -3.07 | -262.4 | [-0.095, -0.020] | -9.54%/-1.99% |
| 18 | `blend|open|edge0.00|gates0.75` | 4175 | 41.3% | -1.79% | -5.87% | -3.06 | -258.0 | [-0.096, -0.020] | -10.15%/-1.59% |
| 19 | `blend|open|edge0.00|gates0.80` | 4175 | 41.3% | -1.79% | -5.87% | -3.06 | -258.0 | [-0.096, -0.020] | -10.15%/-1.59% |
| 20 | `diff|open|edge0.00|gates0.90` | 3735 | 39.9% | -1.75% | -5.93% | -2.77 | -223.4 | [-0.101, -0.019] | -10.39%/-1.47% |
| 21 | `elo|open|edge0.03|gates0.60` | 3345 | 40.5% | -1.82% | -5.96% | -2.75 | -212.7 | [-0.103, -0.019] | -8.45%/-3.47% |
| 22 | `diff|open|edge0.03|gates0.90` | 2891 | 37.6% | -1.65% | -5.99% | -2.35 | -175.1 | [-0.110, -0.012] | -10.31%/-1.66% |
| 23 | `elo|open|edge0.06|gates0.90` | 1943 | 38.7% | -1.72% | -5.99% | -2.04 | -136.5 | [-0.119, -0.001] | -8.96%/-3.02% |
| 24 | `blend_shrunk_open|open|edge0.03|gates0.90` | 2183 | 32.7% | -1.36% | -6.05% | -1.83 | -157.9 | [-0.125, +0.004] | -13.07%/+0.97% |
| 25 | `BASE|favorite_open|always` ★ | 6018 | 63.6% | -3.71% | -6.09% | -6.27 | -393.6 | [-0.081, -0.042] | -4.36%/-7.81% |

Baselines (always-bet) for scale:

- `BASE|favorite_close|always`: 6015 bets, ROI fee-adj -4.63%, t=-4.77
- `BASE|home_close|always`: 6043 bets, ROI fee-adj -5.43%, t=-3.82
- `BASE|favorite_open|always`: 6018 bets, ROI fee-adj -6.09%, t=-6.27

### Gate-threshold curve (blend estimator, entry=open, min_edge=0.03)

| Gates required | Bets | ROI fee-adj | t |
|---|---|---|---|
| 0% | 4348 | -6.75% | -2.94 |
| 60% | 3214 | -4.97% | -2.20 |
| 75% | 3144 | -4.70% | -2.05 |
| 80% | 3144 | -4.70% | -2.05 |
| 90% | 2761 | -5.07% | -2.08 |
| 100% | 1635 | -6.24% | -1.96 |

## Dataset: sbr
Coverage: {"total": 16828, "leagues": 2, "note": "entry@open uses spread-implied prob with 2%/side vig assumption; entry@close uses closing ML exactly"} · test games: 10098

### Estimator probability quality (test slice, all games)

| Estimator | n | Brier | Logloss | Accuracy |
|---|---|---|---|---|
| elo | 10098 | 0.2195 | 0.6289 | 0.648 |
| diff | 10098 | 0.2401 | 0.6736 | 0.586 |
| blend | 10098 | 0.2195 | 0.6289 | 0.647 |
| margin | 10098 | 0.2195 | 0.6285 | 0.646 |
| market_open | 10098 | 0.2104 | 0.6088 | 0.671 |
| market_close | 10098 | 0.2080 | 0.6030 | 0.672 |

Monte Carlo check: analytic vs 20,000-draw MC on 300 games — mean |Δ| 0.00262, max |Δ| 0.00934.

### Strategy leaderboard (sbr) — top 25 by fee-adjusted ROI
Bonferroni-style |t| threshold for 195 configs ≈ 3.25 (rough).

| # | Strategy | Bets | Win% | ROI gross | ROI fee-adj | t | MaxDD (units) | 95% boot CI | H1/H2 ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `blend_shrunk_open|open|edge0.10|gates0.00` | 780 | 39.2% | +10.26% | +5.78% | 1.01 | -40.7 | [-0.045, +0.175] | +11.23%/+0.33% |
| 2 | `blend_shrunk_open|open|edge0.10|gates0.90` | 721 | 39.8% | +8.00% | +3.56% | 0.67 | -35.3 | [-0.068, +0.139] | +6.37%/+0.76% |
| 3 | `blend_shrunk_open|open|edge0.10|gates0.60` | 744 | 39.5% | +7.74% | +3.29% | 0.62 | -40.3 | [-0.068, +0.140] | +7.49%/-0.91% |
| 4 | `blend_shrunk_open|open|edge0.10|gates0.75` | 744 | 39.5% | +7.74% | +3.29% | 0.62 | -40.3 | [-0.068, +0.140] | +7.49%/-0.91% |
| 5 | `blend_shrunk_open|open|edge0.10|gates0.80` | 744 | 39.5% | +7.74% | +3.29% | 0.62 | -40.3 | [-0.068, +0.140] | +7.49%/-0.91% |
| 6 | `blend_shrunk_open|open|edge0.10|gates1.00` | 448 | 40.6% | +7.20% | +2.80% | 0.43 | -27.2 | [-0.099, +0.159] | +4.10%/+1.50% |
| 7 | `blend_shrunk_open|open|edge0.06|gates0.00` | 2648 | 42.9% | +6.47% | +2.33% | 0.84 | -49.1 | [-0.031, +0.077] | +7.39%/-2.73% |
| 8 | `market_open|open|edge0.00|gates1.00` | 1329 | 80.3% | +3.73% | +2.15% | 1.51 | -19.7 | [-0.006, +0.050] | +5.95%/-1.65% |
| 9 | `blend|open|edge0.10|gates0.00` | 3126 | 42.7% | +6.05% | +1.90% | 0.74 | -53.7 | [-0.032, +0.071] | +6.38%/-2.59% |
| 10 | `blend_shrunk_open|open|edge0.06|gates0.75` | 2609 | 43.1% | +5.82% | +1.70% | 0.63 | -52.5 | [-0.037, +0.072] | +6.48%/-3.08% |
| 11 | `blend_shrunk_open|open|edge0.06|gates0.80` | 2609 | 43.1% | +5.82% | +1.70% | 0.63 | -52.5 | [-0.037, +0.072] | +6.48%/-3.08% |
| 12 | `blend_shrunk_open|open|edge0.06|gates0.60` | 2610 | 43.1% | +5.78% | +1.66% | 0.61 | -53.5 | [-0.037, +0.071] | +6.39%/-3.08% |
| 13 | `elo|open|edge0.06|gates0.00` | 5575 | 47.4% | +5.13% | +1.29% | 0.73 | -74.8 | [-0.022, +0.046] | +1.61%/+0.98% |
| 14 | `blend|open|edge0.10|gates0.75` | 2434 | 44.2% | +5.23% | +1.20% | 0.43 | -40.2 | [-0.039, +0.068] | +2.30%/+0.09% |
| 15 | `blend|open|edge0.10|gates0.80` | 2434 | 44.2% | +5.23% | +1.20% | 0.43 | -40.2 | [-0.039, +0.068] | +2.30%/+0.09% |
| 16 | `blend|open|edge0.10|gates0.60` | 2435 | 44.2% | +5.19% | +1.15% | 0.41 | -40.2 | [-0.042, +0.068] | +2.30%/+0.01% |
| 17 | `blend|open|edge0.06|gates0.00` | 5591 | 45.4% | +5.08% | +1.12% | 0.61 | -72.9 | [-0.024, +0.048] | +1.19%/+1.04% |
| 18 | `market_open|open|edge0.00|gates0.00` | 2904 | 80.1% | +2.46% | +0.94% | 0.98 | -31.2 | [-0.009, +0.029] | +3.09%/-1.22% |
| 19 | `elo|open|edge0.10|gates0.00` | 3121 | 44.2% | +4.85% | +0.81% | 0.33 | -72.8 | [-0.038, +0.059] | +2.25%/-0.62% |
| 20 | `blend_shrunk_open|open|edge0.03|gates0.00` | 6367 | 47.1% | +4.62% | +0.78% | 0.47 | -80.4 | [-0.026, +0.040] | +0.87%/+0.68% |
| 21 | `blend|open|edge0.06|gates0.75` | 4889 | 46.6% | +4.54% | +0.66% | 0.35 | -57.7 | [-0.032, +0.044] | +0.70%/+0.63% |
| 22 | `blend|open|edge0.06|gates0.80` | 4889 | 46.6% | +4.54% | +0.66% | 0.35 | -57.7 | [-0.032, +0.044] | +0.70%/+0.63% |
| 23 | `blend_shrunk_open|open|edge0.03|gates0.75` | 6309 | 47.3% | +4.43% | +0.60% | 0.37 | -80.5 | [-0.025, +0.037] | +1.28%/-0.08% |
| 24 | `blend_shrunk_open|open|edge0.03|gates0.80` | 6309 | 47.3% | +4.43% | +0.60% | 0.37 | -80.5 | [-0.025, +0.037] | +1.28%/-0.08% |
| 25 | `blend|open|edge0.06|gates0.60` | 4892 | 46.6% | +4.47% | +0.60% | 0.32 | -58.7 | [-0.032, +0.043] | +0.73%/+0.46% |

Baselines (always-bet) for scale:

- `BASE|favorite_open|always`: 10096 bets, ROI fee-adj -0.13%, t=-0.18
- `BASE|home_close|always`: 9913 bets, ROI fee-adj -6.66%, t=-6.28
- `BASE|favorite_close|always`: 9895 bets, ROI fee-adj -6.91%, t=-9.85

### Gate-threshold curve (blend estimator, entry=open, min_edge=0.03)

| Gates required | Bets | ROI fee-adj | t |
|---|---|---|---|
| 0% | 8152 | +0.13% | 0.09 |
| 60% | 7426 | -0.46% | -0.31 |
| 75% | 7422 | -0.43% | -0.28 |
| 80% | 7422 | -0.43% | -0.28 |
| 90% | 7178 | -1.27% | -0.84 |
| 100% | 4499 | -2.04% | -1.12 |

## Dataset: elo538
Games: 63138 (1946–2015). Walk-forward home-win probability quality by decade (our plain Elo vs FiveThirtyEight's published forecast):

| Decade | n | Ours logloss | 538 logloss | Ours Brier | 538 Brier |
|---|---|---|---|---|---|
| 1940s | 1187 | 0.6255 | 0.5977 | 0.2176 | 0.2055 |
| 1950s | 3488 | 0.6484 | 0.6015 | 0.2281 | 0.2075 |
| 1960s | 5450 | 0.6398 | 0.6110 | 0.2232 | 0.2112 |
| 1970s | 11173 | 0.6395 | 0.6025 | 0.2241 | 0.2077 |
| 1980s | 10037 | 0.6164 | 0.5775 | 0.2135 | 0.1971 |
| 1990s | 11687 | 0.5965 | 0.5708 | 0.2048 | 0.1942 |
| 2000s | 12954 | 0.6270 | 0.6034 | 0.2177 | 0.2084 |
| 2010s | 7162 | 0.6178 | 0.5995 | 0.2138 | 0.2068 |

## Limitations (see reports/LIMITATIONS.md + FLAGGED FOR REVIEW)
- INJURY_RISK gate is N/A-pass here: historical sources carry no injury feed. Live gates use the real injury reports.
- SBR entry@open uses spread-implied probabilities (literature margin SDs) with a 2%/side vig assumption — treat SBR-open as sensitivity, SBR-close (real closing ML) as the hard result.
- Pinnacle 3-way soccer (10,243 games) excluded from binary ROI.
- Flat 1-unit stakes for every config (cross-config comparability); tiered/Kelly sizing was NOT evaluated in this run — see SUGGESTIONS.
- Historical odds are as published by dataset authors; spot-verified against MANIFEST hashes, not re-scraped from Pinnacle (API closed 2025-07).
