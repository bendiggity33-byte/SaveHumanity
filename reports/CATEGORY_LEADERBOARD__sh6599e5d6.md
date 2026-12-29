# CATEGORY LEADERBOARD — per-category models, gates & realized ROI

_Generated 2026-12-29T02:49:28Z UTC (session arena/6599e5d6). Realized ROI is computed ONLY from trades/signals joined to verified settlements on file; `—` means no settled sample yet, not zero._

| Category | Markets | Ticks | Resolutions | Settled (–wins/–losses) | Realized PnL | Realized ROI | Market calib (n, Brier, logloss) |
|---|---:|---:|---:|---|---:|---:|---|
| Commodities | 330 | 342 | 0 | 0W/0L | $+0.00 | — | — |
| Companies | 0 | 0 | 0 | 0W/0L | $+0.00 | — | — |
| Crypto | 3822 | 3731 | 46 | 0W/0L | $+0.00 | — | — |
| Culture | 336 | 284 | 0 | 0W/0L | $+0.00 | — | — |
| Economics | 1070 | 120 | 0 | 0W/0L | $+0.00 | — | — |
| Elections/Politics | 47 | 47 | 0 | 0W/0L | $+0.00 | — | — |
| Exclude (MVE) | 1959 | 1959 | 0 | 0W/0L | $+0.00 | — | — |
| Finance | 2792 | 693 | 0 | 0W/0L | $+0.00 | — | — |
| Mentions | 29 | 41 | 0 | 0W/0L | $+0.00 | — | — |
| Other | 171 | 148 | 454 | 0W/0L | $+0.00 | — | 2, 0.25, 0.6931 |
| Perps/Futures | 17 | 28 | 3 | 0W/0L | $+0.00 | — | — |
| Sports | 26203 | 31903 | 97 | 1W/1L | $-0.59 | -12.19% | — |
| Tech/Science | 9 | 9 | 0 | 0W/0L | $+0.00 | — | — |
| Weather | 687 | 655 | 0 | 0W/0L | $+0.00 | — | — |

## Gate-count sweep (stored signals, model-implied — NOT realized ROI)

Each stored signal replayed at k>=5..10 of 10 with the real 1-unit ladder. Disagreement caps are off here because disagreement is not stored per signal (see FLAGGED FOR REVIEW). `model_roi` is at frozen model probabilities.

### NBA (NBA, n_signals=215)

| Required passes | Bets | Stake | Model-implied PnL | Model ROI | MTM ROI | Stable |
|---|---:|---:|---:|---:|---:|---|
| k>=5 | 19 | $45.19 | $+41.10 | 90.95% | — | True |
| k>=6 | 19 | $45.19 | $+41.10 | 90.95% | — | True |
| k>=7 | 19 | $45.19 | $+41.10 | 90.95% | — | True |
| k>=8 | 19 | $45.19 | $+41.10 | 90.95% | — | True |
| k>=9 | 10 | $23.90 | $+34.98 | 146.36% | — | True |
| k>=10 | 1 | $2.46 | $+0.21 | 8.61% | — | False |

### NCAA Men's Basketball (NCAA Men's Basketball, n_signals=14)

| Required passes | Bets | Stake | Model-implied PnL | Model ROI | MTM ROI | Stable |
|---|---:|---:|---:|---:|---:|---|
| k>=5 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=6 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=7 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=8 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=9 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=10 | 0 | $0.00 | $+0.00 | 0.00% | — | False |

### NFL (NFL, n_signals=14)

| Required passes | Bets | Stake | Model-implied PnL | Model ROI | MTM ROI | Stable |
|---|---:|---:|---:|---:|---:|---|
| k>=5 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=6 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=7 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=8 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=9 | 0 | $0.00 | $+0.00 | 0.00% | — | False |
| k>=10 | 0 | $0.00 | $+0.00 | 0.00% | — | False |

## Model families (pre-registered, this session)

| Category | Strategy | Estimator A | Estimator B | Min sample |
|---|---|---|---|---|
| Weather | SH-STRAT-007-weather-threshold-v1 | latest forecast N(forecast, sigma) | previous revision | 1 revision |
| Culture | SH-STRAT-008-culture-baserate-v1 | same-series Beta base rate | category/recent-half base rate | 10 settlements |
| Elections/Politics | SH-STRAT-009-elections-pollavg-v1 | recency-weighted poll logit mean | unweighted shrunk logit mean | 3 polls |
| Mentions | SH-STRAT-010-mentions-poisson-v1 | Poisson daily-count rate | Negative-binomial (overdispersed) | 7 daily counts |
| Crypto/Finance/Commodities/Economics/Companies/Tech | SH-STRAT-011-numeric-threshold-v1 | driftless lognormal, supplied vol | historical/stressed vol | spot+strike+vol |

