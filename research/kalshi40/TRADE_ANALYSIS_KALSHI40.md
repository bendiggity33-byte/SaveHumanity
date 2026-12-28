# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T07:29:21Z  ·  **Demo only** (no real-money path exists in this package)

This report is the primary output of the project. Predictions are inputs;
the artefact that matters is the ranking below, the reasoning behind every
accept and every rejection, and the list of what the evidence says to do next.

## 1. Headline

| Question | Answer |
|---|---|
| Strategies scored (current universe `u2` / execution `x2`) | 23 (18 ranked hypotheses + 3 null controls) |
| Shared event universe | 14,368 horizon events · 721 settlement events |
| Markets covered | 49,476 tickers · 26 categories |
| Profitable after costs | 0 of 18 hypotheses |
| Statistically significant (p<=0.05, n>=30) | 0 |
| Positive out-of-sample ROI | 0 |
| Best hypothesis (n >= 30) | `K40-MAKER-FLOW-H5` at -1.8% ROI over 2670 trades |
| Unranked (too few trades to judge) | 2 |

The honest summary: **crossing the spread twice on a 15-minute horizon is
negative-sum for every rule tested.**  The interesting results are all on the
settlement side, where only one fee is paid and there is no exit spread.

## 2. Null controls (the bar every hypothesis must clear)

| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | `K40-NULL-ALWAYS-NO-H5` | control | 13051 | -8.3% | -7.9% | -0.7% | -0.0623 | 0.5% | 0.00 | -813.47 | 1.000 | 0.170 | 1.000 | control |
| 13 | `K40-NULL-RANDOM-H5` | control | 13247 | -12.2% | -11.8% | -0.5% | -0.0609 | 0.7% | 0.00 | -806.71 | 1.000 | 0.813 | 0.000 | control |
| 17 | `K40-NULL-ALWAYS-YES-H5` | control | 13474 | -23.5% | -21.9% | -2.8% | -0.0586 | 0.7% | 0.01 | -789.63 | 1.000 | 0.000 | 0.000 | control |

A hypothesis is only evidence of skill if it beats **both** nulls:

* **Dir-null p** — probability that a randomly chosen side, on the *same*
  trades, does at least as well. Low p ⇒ directional skill.
* **Sel-null p** — probability that the same number of trades drawn at random
  from the strategy's *own eligible pool* does at least as well. Low p ⇒ the
  gates selected useful events rather than lucky ones.

## 3. Full leaderboard

| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `K40-MAKER-FLOW-H5` | maker | 2670 | -1.8% | -2.2% | +0.7% | -0.0095 | 3.3% | 0.04 | -25.34 | 1.000 | 0.000 | 0.127 | retired |
| 2 | `K40-MAKER-MOM-H5` | maker | 1100 | -3.3% | -4.1% | +1.5% | -0.0209 | 7.2% | 0.05 | -23.01 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-EXTREME-TREND-H20` | momentum | 503 | -4.2% | -4.7% | +0.8% | -0.0387 | 5.2% | 0.03 | -19.45 | 1.000 | 1.000 | 0.980 | retired |
| 3 | `K40-EXTREME-TREND-H20` | momentum | 503 | -4.2% | -4.7% | +0.8% | -0.0387 | 5.2% | 0.03 | -19.45 | 1.000 | 0.767 | 0.973 | retired |
| 4 | `K40-MAKER-REV-H5` | maker | 1042 | -5.0% | -5.3% | +0.5% | -0.0182 | 6.9% | 0.06 | -19.00 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-FLOW-FADE-H5` | order_flow | 2973 | -5.5% | -6.7% | +2.0% | -0.0274 | 0.4% | 0.00 | -81.39 | 1.000 | 0.867 | 0.000 | retired |
| 5 | `K40-FLOW-FADE-H5` | order_flow | 3015 | -5.5% | -6.7% | +2.0% | -0.0274 | 0.5% | 0.00 | -82.76 | 1.000 | 0.087 | 0.000 | retired |
| unranked | `K40-FLOW-FOLLOW-H5` | order_flow | 3159 | -5.8% | -6.4% | +1.0% | -0.0270 | 0.4% | 0.00 | -85.40 | 1.000 | 1.000 | 0.000 | retired |
| 6 | `K40-FLOW-FOLLOW-H5` | order_flow | 3200 | -5.8% | -6.4% | +0.9% | -0.0272 | 0.3% | 0.00 | -86.96 | 1.000 | 0.900 | 0.000 | retired |
| unranked | `K40-FLOW-FOLLOW-H20` | order_flow | 406 | -6.0% | -6.5% | +0.7% | -0.0291 | 6.9% | 0.14 | -11.82 | 1.000 | 0.233 | 0.000 | retired |
| 7 | `K40-FLOW-FOLLOW-H20` | order_flow | 409 | -6.0% | -6.5% | +0.7% | -0.0292 | 6.9% | 0.14 | -11.93 | 1.000 | 0.030 | 0.000 | retired |
| unranked | `K40-NULL-ALWAYS-NO-H5` | control | 12565 | -6.5% | -6.3% | -0.4% | -0.0495 | 0.6% | 0.00 | -622.56 | 1.000 | 1.000 | 0.000 | retired |
| unranked | `K40-MOM-STAGED-H5` | momentum | 1209 | -6.8% | -7.7% | +1.4% | -0.0434 | 9.4% | 0.14 | -52.43 | 1.000 | 0.027 | 0.000 | retired |
| unranked | `K40-MOM-Z2-H5` | momentum | 2456 | -7.2% | -7.0% | -0.2% | -0.0400 | 2.2% | 0.02 | -98.28 | 1.000 | 0.000 | 0.000 | retired |
| 8 | `K40-MOM-Z2-H5` | momentum | 2482 | -7.2% | -7.2% | -0.1% | -0.0405 | 2.2% | 0.02 | -100.45 | 1.000 | 0.483 | 0.000 | retired |
| 9 | `K40-MOM-STAGED-H5` | momentum | 1253 | -7.4% | -7.8% | +0.8% | -0.0467 | 9.2% | 0.13 | -58.53 | 1.000 | 0.250 | 0.000 | retired |
| 10 | `K40-NULL-ALWAYS-NO-H5` | control | 13051 | -8.3% | -7.9% | -0.7% | -0.0623 | 0.5% | 0.00 | -813.47 | 1.000 | 0.170 | 1.000 | control |
| 11 | `K40-MAKER-EXTREME-H20` | maker | 334 | -8.5% | -10.1% | +2.6% | -0.0070 | 8.7% | 0.25 | -2.35 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-NULL-RANDOM-H5` | control | 12744 | -9.7% | -9.4% | -0.5% | -0.0484 | 0.7% | 0.00 | -617.33 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-REV-Z2-H5` | reversion | 2506 | -9.8% | -11.0% | +1.8% | -0.0400 | 1.7% | 0.01 | -100.19 | 1.000 | 0.000 | 0.013 | retired |
| 12 | `K40-REV-Z2-H5` | reversion | 2536 | -9.9% | -11.0% | +1.8% | -0.0403 | 1.7% | 0.01 | -102.13 | 1.000 | 0.310 | 0.000 | retired |
| unranked | `K40-MOM-JUMP-H5` | momentum | 2202 | -10.5% | -9.4% | -1.9% | -0.0713 | 3.1% | 0.02 | -157.00 | 1.000 | 1.000 | 0.000 | retired |
| 13 | `K40-NULL-RANDOM-H5` | control | 13247 | -12.2% | -11.8% | -0.5% | -0.0609 | 0.7% | 0.00 | -806.71 | 1.000 | 0.813 | 0.000 | control |
| unranked | `K40-REV-STAGED-H5` | reversion | 1275 | -12.9% | -11.5% | -2.2% | -0.0465 | 6.4% | 0.09 | -59.24 | 1.000 | 0.473 | 0.000 | retired |
| 14 | `K40-REV-STAGED-H5` | reversion | 1334 | -13.6% | -12.0% | -2.6% | -0.0490 | 6.2% | 0.08 | -65.31 | 1.000 | 0.633 | 0.000 | retired |
| 15 | `K40-MOM-JUMP-H5` | momentum | 2382 | -13.9% | -10.9% | -5.0% | -0.0955 | 2.9% | 0.01 | -227.50 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-MOM-JUMP-H20` | momentum | 263 | -13.9% | -14.1% | +0.2% | -0.0895 | 38.8% | 0.26 | -23.53 | 1.000 | 1.000 | 1.000 | retired |
| 16 | `K40-MOM-JUMP-H20` | momentum | 271 | -14.7% | -14.4% | -0.5% | -0.0948 | 37.6% | 0.24 | -25.70 | 1.000 | 0.537 | 1.000 | retired |
| unranked | `K40-NULL-ALWAYS-YES-H5` | control | 12967 | -19.5% | -17.8% | -2.9% | -0.0467 | 0.7% | 0.01 | -605.67 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-REV-JUMP-H5` | reversion | 2501 | -22.5% | -19.8% | -4.3% | -0.0779 | 2.6% | 0.02 | -194.91 | 1.000 | 1.000 | 0.000 | retired |
| 17 | `K40-NULL-ALWAYS-YES-H5` | control | 13474 | -23.5% | -21.9% | -2.8% | -0.0586 | 0.7% | 0.01 | -789.63 | 1.000 | 0.000 | 0.000 | control |
| unranked | `K40-REV-JUMP-H20` | reversion | 297 | -29.4% | -28.5% | -1.4% | -0.1241 | 19.5% | 0.23 | -38.02 | 1.000 | 1.000 | 1.000 | retired |
| 18 | `K40-REV-JUMP-H5` | reversion | 2976 | -35.6% | -29.7% | -9.5% | -0.1303 | 2.2% | 0.01 | -387.85 | 1.000 | 0.000 | 1.000 | retired |
| 19 | `K40-REV-JUMP-H20` | reversion | 383 | -44.0% | -39.2% | -8.2% | -0.1896 | 15.4% | 0.13 | -73.76 | 1.000 | 0.030 | 1.000 | retired |
| unranked | `K40-EXTREME-FADE-H20` | reversion | 892 | -44.8% | -51.3% | +10.8% | -0.0382 | 1.7% | 0.05 | -34.03 | 1.000 | 1.000 | 1.000 | retired |
| 20 | `K40-EXTREME-FADE-H20` | reversion | 897 | -45.1% | -51.4% | +10.4% | -0.0385 | 1.7% | 0.05 | -34.50 | 1.000 | 0.207 | 1.000 | retired |
| 21 | `K40-SETTLE-LONGSHOT` | settlement | 40 | -106.8% | -106.7% | -0.2% | -0.0232 | 0.0% | 0.00 | -0.93 | 1.000 | 1.000 | 0.603 | insufficient_sample |
| unranked | `K40-SETTLE-NOFAV` | settlement | 1 | +8.1% | +8.1% | -8.1% | +0.0748 | 100.0% | 999.00 | +0.00 | 1.000 | 0.467 | 0.367 | insufficient_sample |
| unranked | `K40-SETTLE-NOFAV` | settlement | 3 | +6.7% | +6.5% | +0.5% | +0.0623 | 100.0% | 999.00 | +0.00 | 0.000 | 0.000 | 0.287 | insufficient_sample |
| unranked | `K40-SETTLE-FAV` | settlement | 18 | -8.4% | +1.7% | -18.4% | -0.0596 | 66.7% | 0.73 | -2.53 | 0.740 | 0.607 | 0.553 | insufficient_sample |
| unranked | `K40-SETTLE-FAV` | settlement | 22 | -27.5% | -13.4% | -24.3% | -0.2015 | 54.5% | 0.40 | -5.21 | 0.984 | 0.000 | 0.997 | insufficient_sample |
| unranked | `K40-SETTLE-LONGSHOT` | settlement | 1 | -106.4% | -106.4% | +106.4% | -0.0958 | 0.0% | 0.00 | -0.10 | 1.000 | 1.000 | 0.787 | insufficient_sample |

Only strategies with at least 30 trades are ranked; anything smaller is listed
as *unranked* because a 3-trade result is a coin flip, not a champion.
Ranking is by realised ROI; **out-of-sample ROI (OOS)** is the number to
believe. `Decay` is in-sample minus out-of-sample ROI: a large positive decay
is textbook overfitting. `Status` comes from `leaderboard._retirement` — a
large-sample strategy with an insignificant p-value and non-positive OOS ROI
is retired in writing, and stays in this file forever.

## 4. Gate-count ablation (the core experiment)

Every strategy was priced **once** (no gates), then re-selected at each gate
count k = 0…len(ladder) on that identical priced set. The curves below are
therefore comparable across strategies: the only thing that changes between
rows is how many validation gates were demanded.

### `K40-MAKER-FLOW-H5` — 9 gate ladder (selected at k=1)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 3896 | -1.9% | -0.0100 | +4.1% | -38.99 | 1.000 |
| 1 | 2670 | -1.8% | -0.0095 | +3.3% | -25.34 | 1.000 |
| 2 | 1625 | -2.5% | -0.0142 | +3.4% | -23.02 | 1.000 |
| 3 | 1625 | -2.5% | -0.0142 | +3.4% | -23.02 | 1.000 |
| 4 | 1589 | -2.5% | -0.0143 | +3.3% | -22.67 | 1.000 |
| 5 | 112 | -3.5% | -0.0193 | +3.6% | -2.17 | 1.000 |
| 6 | 112 | -3.5% | -0.0193 | +3.6% | -2.17 | 1.000 |
| 7 | 112 | -3.5% | -0.0193 | +3.6% | -2.17 | 1.000 |
| 8 | 112 | -3.5% | -0.0193 | +3.6% | -2.17 | 1.000 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| LIQUIDITY | 365 | -2.2% | +1.4% | -0.0122 |
| STALENESS | 1589 | -2.5% | +1.0% | -0.0143 |
| PRICE_BAND | 147 | -2.9% | +0.6% | -0.0153 |
| VOL_FILTER | 122 | -3.2% | +0.3% | -0.0182 |
| FLOW_CONFIRM | 112 | -3.5% | +0.0% | -0.0193 |
| TIME_TO_CLOSE | 112 | -3.5% | +0.0% | -0.0193 |
| CATEGORY_ALLOW | 112 | -3.5% | +0.0% | -0.0193 |
| EXIT_AVAILABLE | 112 | -3.5% | +0.0% | -0.0193 |

### `K40-MAKER-MOM-H5` — 11 gate ladder (selected at k=2)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 2070 | -2.5% | -0.0172 | +8.0% | -35.59 | 1.000 |
| 1 | 1328 | -2.6% | -0.0178 | +7.9% | -23.60 | 1.000 |
| 2 | 1100 | -3.3% | -0.0209 | +7.2% | -23.01 | 1.000 |
| 3 | 1100 | -3.3% | -0.0209 | +7.2% | -23.01 | 1.000 |
| 4 | 1057 | -3.3% | -0.0212 | +7.2% | -22.43 | 1.000 |
| 5 | 994 | -3.5% | -0.0219 | +6.9% | -21.78 | 1.000 |
| 6 | 364 | -3.3% | -0.0213 | +7.1% | -7.76 | 1.000 |
| 7 | 38 | -4.3% | -0.0283 | +2.6% | -1.08 | 1.000 |
| 8 | 38 | -4.3% | -0.0283 | +2.6% | -1.08 | 1.000 |
| 9 | 38 | -4.3% | -0.0283 | +2.6% | -1.08 | 1.000 |
| 10 | 38 | -4.3% | -0.0283 | +2.6% | -1.08 | 1.000 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| LIQUIDITY | 129 | -2.8% | +1.4% | -0.0185 |
| STALENESS | 364 | -3.3% | +1.0% | -0.0213 |
| VOL_FILTER | 40 | -3.8% | +0.5% | -0.0255 |
| PRICE_BAND | 40 | -4.0% | +0.3% | -0.0270 |
| JUMP_Z | 39 | -4.1% | +0.1% | -0.0274 |
| JUMP_SIZE | 38 | -4.3% | +0.0% | -0.0283 |
| TIME_TO_CLOSE | 38 | -4.3% | +0.0% | -0.0283 |
| CATEGORY_ALLOW | 38 | -4.3% | +0.0% | -0.0283 |
| EXIT_AVAILABLE | 38 | -4.3% | +0.0% | -0.0283 |
| FLOW_CONFIRM | 136 | -4.3% | -0.0% | -0.0265 |

### `K40-EXTREME-TREND-H20` — 8 gate ladder (selected at k=2)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 1564 | -3.5% | -0.0337 | +3.3% | -52.70 | 1.000 |
| 1 | 1429 | -3.5% | -0.0341 | +2.1% | -48.66 | 1.000 |
| 2 | 503 | -4.2% | -0.0387 | +5.2% | -19.45 | 1.000 |
| 3 | 494 | -4.1% | -0.0377 | +5.3% | -18.62 | 1.000 |
| 4 | 10 | -2.5% | -0.0227 | +10.0% | -0.23 | 0.995 |
| 5 | 10 | -2.5% | -0.0227 | +10.0% | -0.23 | 0.995 |
| 6 | 10 | -2.5% | -0.0227 | +10.0% | -0.23 | 0.995 |
| 7 | 10 | -2.5% | -0.0227 | +10.0% | -0.23 | 0.995 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| PRICE_BAND | 13 | -2.5% | +0.0% | -0.0231 |
| VOL_FILTER | 10 | -2.5% | +0.0% | -0.0227 |
| TIME_TO_CLOSE | 10 | -2.5% | +0.0% | -0.0227 |
| CATEGORY_ALLOW | 10 | -2.5% | +0.0% | -0.0227 |
| EXIT_AVAILABLE | 10 | -2.5% | +0.0% | -0.0227 |
| LIQUIDITY | 19 | -2.9% | -0.3% | -0.0260 |
| STALENESS | 494 | -4.1% | -1.6% | -0.0377 |

### `K40-MAKER-REV-H5` — 11 gate ladder (selected at k=2)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 1889 | -3.5% | -0.0111 | +9.2% | -21.05 | 1.000 |
| 1 | 1193 | -5.1% | -0.0163 | +7.0% | -19.39 | 1.000 |
| 2 | 1042 | -5.0% | -0.0182 | +6.9% | -19.00 | 1.000 |
| 3 | 1042 | -5.0% | -0.0182 | +6.9% | -19.00 | 1.000 |
| 4 | 1003 | -5.0% | -0.0183 | +7.1% | -18.34 | 1.000 |
| 5 | 936 | -4.9% | -0.0180 | +7.5% | -16.89 | 1.000 |
| 6 | 33 | -3.9% | -0.0162 | +0.0% | -0.53 | 1.000 |
| 7 | 26 | -4.4% | -0.0166 | +0.0% | -0.43 | 1.000 |
| 8 | 26 | -4.4% | -0.0166 | +0.0% | -0.43 | 1.000 |
| 9 | 26 | -4.4% | -0.0166 | +0.0% | -0.43 | 1.000 |
| 10 | 26 | -4.4% | -0.0166 | +0.0% | -0.43 | 1.000 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| LIQUIDITY | 81 | -3.4% | +1.0% | -0.0140 |
| STALENESS | 33 | -3.9% | +0.6% | -0.0162 |
| FLOW_CONFIRM | 122 | -4.1% | +0.3% | -0.0163 |
| JUMP_SIZE | 26 | -4.4% | +0.0% | -0.0166 |
| JUMP_Z | 26 | -4.4% | +0.0% | -0.0166 |
| VOL_FILTER | 26 | -4.4% | +0.0% | -0.0166 |
| TIME_TO_CLOSE | 26 | -4.4% | +0.0% | -0.0166 |
| CATEGORY_ALLOW | 26 | -4.4% | +0.0% | -0.0166 |
| EXIT_AVAILABLE | 26 | -4.4% | +0.0% | -0.0166 |
| PRICE_BAND | 28 | -4.4% | -0.0% | -0.0156 |

### `K40-FLOW-FADE-H5` — 9 gate ladder (selected at k=1)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 4392 | -7.2% | -0.0359 | +0.5% | -157.68 | 1.000 |
| 1 | 3015 | -5.5% | -0.0274 | +0.5% | -82.76 | 1.000 |
| 2 | 1762 | -8.8% | -0.0384 | +0.8% | -67.59 | 1.000 |
| 3 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |
| 4 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |
| 5 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |
| 6 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |
| 7 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |
| 8 | 0 | +0.0% | +0.0000 | +0.0% | +0.00 | 1.000 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| LIQUIDITY | 0 | +0.0% | +0.0% | +0.0000 |
| PRICE_BAND | 0 | +0.0% | +0.0% | +0.0000 |
| VOL_FILTER | 0 | +0.0% | +0.0% | +0.0000 |
| STALENESS | 0 | +0.0% | +0.0% | +0.0000 |
| TIME_TO_CLOSE | 0 | +0.0% | +0.0% | +0.0000 |
| CATEGORY_ALLOW | 0 | +0.0% | +0.0% | +0.0000 |
| EXIT_AVAILABLE | 0 | +0.0% | +0.0% | +0.0000 |
| FLOW_CONFIRM | 115 | -7.4% | -7.4% | -0.0327 |

### `K40-FLOW-FOLLOW-H5` — 9 gate ladder (selected at k=1)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 4607 | -7.6% | -0.0368 | +0.4% | -169.35 | 1.000 |
| 1 | 3200 | -5.8% | -0.0272 | +0.3% | -86.96 | 1.000 |
| 2 | 1719 | -7.6% | -0.0399 | +0.6% | -68.56 | 1.000 |
| 3 | 1719 | -7.6% | -0.0399 | +0.6% | -68.56 | 1.000 |
| 4 | 1680 | -7.6% | -0.0399 | +0.6% | -67.02 | 1.000 |
| 5 | 114 | -8.7% | -0.0438 | +0.0% | -4.99 | 1.000 |
| 6 | 114 | -8.7% | -0.0438 | +0.0% | -4.99 | 1.000 |
| 7 | 114 | -8.7% | -0.0438 | +0.0% | -4.99 | 1.000 |
| 8 | 114 | -8.7% | -0.0438 | +0.0% | -4.99 | 1.000 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| PRICE_BAND | 157 | -6.9% | +1.8% | -0.0367 |
| STALENESS | 1680 | -7.6% | +1.0% | -0.0399 |
| VOL_FILTER | 123 | -8.2% | +0.5% | -0.0429 |
| FLOW_CONFIRM | 114 | -8.7% | +0.0% | -0.0438 |
| TIME_TO_CLOSE | 114 | -8.7% | +0.0% | -0.0438 |
| CATEGORY_ALLOW | 114 | -8.7% | +0.0% | -0.0438 |
| EXIT_AVAILABLE | 114 | -8.7% | +0.0% | -0.0438 |
| LIQUIDITY | 384 | -10.0% | -1.3% | -0.0519 |

## 4b. Market calibration study (does price predict outcome?)

**Design effect:** 721 decision points collapse to
35 independent two-outcome events
(20.6 decisions per event). Every interval
below is therefore computed per **event**, not per decision — a binomial test
on decisions would overstate precision by roughly the square root of that
factor.

**Verdict:** insufficient independent events (cheap n=4, rich n=1, need 20)

| Price bucket (YES ask) | Events | Realised YES | Wilson 95% CI | EV buy YES | Price inside CI? |
|---|---|---|---|---|---|
| 0.00-0.05 | 4 | 0.000 | [0.00, 0.49] | -0.013 | yes |
| 0.20-0.35 | 8 | 0.250 | [0.07, 0.59] | -0.030 | yes |
| 0.35-0.50 | 8 | 0.250 | [0.07, 0.59] | -0.164 | yes |
| 0.50-0.65 | 8 | 0.875 | [0.53, 0.98] | +0.275 | yes |
| 0.65-0.80 | 6 | 0.500 | [0.19, 0.81] | -0.218 | yes |
| 0.80-0.90 | 1 | 1.000 | [0.21, 1.00] | +0.200 | yes |

**Brier score** 0.14361 vs base-rate 0.23594
(skill 0.3913) over 721 decisions:
the quote carries real information about the outcome. That is not the same as
tradability — the *ask* is what you pay, and the EV column is measured against
it.

### Does accuracy improve as resolution approaches?

Counts below are **decision points**, not independent events — read them as a description of the tape, not as evidence.

| Time to resolution | Decisions | Mean ask | Realised YES | Abs. calibration error |
|---|---|---|---|---|
| <1h | 61 | 0.324 | 0.295 | 0.029 |
| 1-6h | 283 | 0.416 | 0.392 | 0.024 |
| 6-24h | 291 | 0.446 | 0.361 | 0.085 |
| >24h | 86 | 0.489 | 0.477 | 0.012 |

## 4c. Threshold sweeps (which configuration, not just how many gates)

Each row re-prices the same strategy on the same events with one
parameter changed. These are additional configurations tested and are counted
in the multiple-comparisons correction.

### `K40-EXTREME-FADE-H20`

**max_spread**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.01 | 263 | -22.1% | -23.1% | -0.0189 | 4.6% | 1.000 | -4.98 |
| 0.02 | 314 | -23.7% | -25.1% | -0.0209 | 4.1% | 1.000 | -6.57 |
| 0.03 | 326 | -24.6% | -26.7% | -0.0218 | 4.0% | 1.000 | -7.12 |
| 0.05 | 884 | -44.9% | -50.4% | -0.0382 | 1.6% | 1.000 | -33.73 |
| 0.08 | 891 | -45.3% | -51.2% | -0.0385 | 1.6% | 1.000 | -34.31 |
| 0.12 | 897 | -45.1% | -51.4% | -0.0385 | 1.7% | 1.000 | -34.50 |

**horizon_quotes**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 5 | 3014 | -39.3% | -39.9% | -0.0344 | 0.4% | 1.000 | -103.66 |
| 20 | 897 | -45.1% | -51.4% | -0.0385 | 1.7% | 1.000 | -34.50 |
| 60 | 2 | +258.9% | +490.7% | +0.2848 | 50.0% | 0.297 | -0.02 |

### `K40-FLOW-FOLLOW-H5`

**max_spread**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.01 | 2401 | -4.5% | -4.8% | -0.0204 | 0.3% | 1.000 | -49.07 |
| 0.02 | 2866 | -5.1% | -5.4% | -0.0232 | 0.4% | 1.000 | -66.47 |
| 0.03 | 2999 | -5.3% | -5.7% | -0.0246 | 0.3% | 1.000 | -73.75 |
| 0.05 | 3162 | -5.7% | -6.2% | -0.0265 | 0.3% | 1.000 | -83.76 |
| 0.08 | 3178 | -5.7% | -6.2% | -0.0266 | 0.4% | 1.000 | -84.57 |
| 0.12 | 3200 | -5.8% | -6.4% | -0.0272 | 0.3% | 1.000 | -86.96 |

**horizon_quotes**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 5 | 3200 | -5.8% | -6.4% | -0.0272 | 0.3% | 1.000 | -86.96 |
| 20 | 409 | -6.0% | -6.5% | -0.0292 | 6.9% | 1.000 | -11.93 |
| 60 | 0 | +0.0% | +0.0% | +0.0000 | 0.0% | 1.000 | +0.00 |

### `K40-MAKER-FLOW-H5`

**max_spread**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.01 | 2059 | -1.7% | -2.1% | -0.0086 | 1.6% | 1.000 | -17.78 |
| 0.02 | 2439 | -1.7% | -2.2% | -0.0091 | 2.6% | 1.000 | -22.18 |
| 0.03 | 2547 | -1.8% | -2.4% | -0.0096 | 2.9% | 1.000 | -24.41 |
| 0.05 | 2644 | -1.8% | -2.4% | -0.0096 | 3.0% | 1.000 | -25.47 |
| 0.08 | 2654 | -1.8% | -2.3% | -0.0096 | 3.1% | 1.000 | -25.39 |
| 0.12 | 2670 | -1.8% | -2.2% | -0.0095 | 3.3% | 1.000 | -25.34 |

**horizon_quotes**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 5 | 2670 | -1.8% | -2.2% | -0.0095 | 3.3% | 1.000 | -25.34 |
| 20 | 348 | -0.8% | +0.2% | -0.0039 | 15.2% | 0.940 | -2.38 |
| 60 | 0 | +0.0% | +0.0% | +0.0000 | 0.0% | 1.000 | +0.00 |

### `K40-MOM-JUMP-H5`

**max_spread**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.01 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.02 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.03 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.05 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.08 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.12 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |

**min_jump_usd**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.02 | 3279 | -12.8% | -10.1% | -0.0869 | 2.4% | 1.000 | -285.05 |
| 0.05 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 0.1 | 1504 | -13.7% | -12.5% | -0.0954 | 3.3% | 1.000 | -143.53 |
| 0.15 | 1025 | -14.3% | -12.3% | -0.1026 | 3.9% | 1.000 | -105.19 |
| 0.25 | 522 | -13.5% | -12.8% | -0.1044 | 4.6% | 1.000 | -54.51 |
| 0.4 | 259 | -7.5% | -5.7% | -0.0626 | 7.0% | 1.000 | -16.20 |

**horizon_quotes**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 5 | 2382 | -13.9% | -10.9% | -0.0955 | 2.9% | 1.000 | -227.50 |
| 20 | 271 | -14.7% | -14.4% | -0.0948 | 37.6% | 1.000 | -25.70 |
| 60 | 8 | -52.1% | -37.8% | -0.4495 | 12.5% | 0.995 | -3.60 |

### `K40-REV-JUMP-H5`

**max_spread**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.01 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.02 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.03 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.05 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.08 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.12 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |

**min_jump_usd**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 0.02 | 3934 | -31.1% | -26.1% | -0.1146 | 1.9% | 1.000 | -450.81 |
| 0.05 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 0.1 | 2069 | -40.8% | -33.4% | -0.1461 | 2.5% | 1.000 | -302.25 |
| 0.15 | 1535 | -47.0% | -37.4% | -0.1608 | 2.8% | 1.000 | -246.88 |
| 0.25 | 871 | -53.3% | -42.5% | -0.1504 | 2.2% | 1.000 | -131.10 |
| 0.4 | 421 | -50.1% | -34.9% | -0.1044 | 2.9% | 1.000 | -44.05 |

**horizon_quotes**

| Value | Trades | ROI | OOS ROI | Net/trade | Win | p | MaxDD |
|---|---|---|---|---|---|---|---|
| 5 | 2976 | -35.6% | -29.7% | -0.1303 | 2.2% | 1.000 | -387.85 |
| 20 | 383 | -44.0% | -39.2% | -0.1896 | 15.4% | 1.000 | -73.76 |
| 60 | 12 | +107.5% | +65.8% | +0.2374 | 66.7% | 0.033 | -0.55 |

## 5. Per-category performance

### `K40-MAKER-FLOW-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 3 | -1.7% | -0.0100 | 0.0% |
| Cricket | 2 | +0.4% | +0.0040 | 50.0% |
| Crypto | 136 | -1.6% | -0.0082 | 1.5% |
| Economics | 7 | -1.1% | -0.0048 | 0.0% |
| Elections/Politics | 485 | -0.7% | -0.0027 | 1.0% |
| Mentions | 1 | -6.8% | -0.0027 | 0.0% |
| NBA | 101 | -1.8% | -0.0118 | 20.8% |
| NCAA Football | 140 | -2.2% | -0.0110 | 1.4% |

### `K40-MAKER-MOM-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 2 | -0.9% | -0.0043 | 50.0% |
| Crypto | 103 | -2.7% | -0.0162 | 3.9% |
| Elections/Politics | 5 | -0.9% | -0.0078 | 0.0% |
| Mentions | 1 | -0.8% | -0.0053 | 0.0% |
| NBA | 131 | -4.5% | -0.0313 | 15.3% |
| NCAA Football | 5 | -3.9% | -0.0161 | 0.0% |
| NFL | 778 | -3.2% | -0.0206 | 6.3% |
| NHL | 3 | -2.9% | -0.0190 | 0.0% |

### `K40-EXTREME-TREND-H20`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 1 | -2.0% | -0.0170 | 0.0% |
| Crypto | 24 | -3.9% | -0.0353 | 25.0% |
| Economics | 3 | -3.4% | -0.0306 | 0.0% |
| Elections/Politics | 24 | -1.6% | -0.0145 | 0.0% |
| NBA | 28 | -2.1% | -0.0196 | 14.3% |
| NCAA Football | 27 | -2.9% | -0.0262 | 0.0% |
| NFL | 107 | -2.9% | -0.0264 | 12.2% |
| Other | 285 | -5.3% | -0.0494 | 0.0% |

### `K40-MAKER-REV-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 2 | -1.9% | -0.0092 | 0.0% |
| Crypto | 94 | -3.7% | -0.0135 | 2.1% |
| Elections/Politics | 4 | -5.9% | -0.0083 | 0.0% |
| Mentions | 1 | -8.0% | -0.0247 | 0.0% |
| NBA | 129 | -9.7% | -0.0321 | 13.2% |
| NCAA Football | 7 | -3.1% | -0.0176 | 0.0% |
| NFL | 735 | -4.5% | -0.0167 | 6.9% |
| NHL | 1 | -5.6% | -0.0117 | 0.0% |

## 6. Rejected opportunities (what the gates refused, and why)

Gates exist to refuse trades. The table below quantifies the refusals that
mattered: for each strategy, the eligible pool minus the selected set, with
the ROI the refused trades *would* have delivered. A strategy whose refused
trades were profitable is being gated too hard; one whose refused trades were
catastrophic is earning its keep.

| Strategy | Eligible | Traded | Refused | ROI traded | ROI refused | Verdict |
|---|---|---|---|---|---|---|
| `K40-MAKER-FLOW-H5` | 3896 | 2670 | 1226 | -1.8% | -2.1% | gates earn their keep |
| `K40-MAKER-MOM-H5` | 2070 | 1100 | 970 | -3.3% | -1.8% | neutral |
| `K40-EXTREME-TREND-H20` | 1564 | 503 | 1061 | -4.2% | -3.2% | neutral |
| `K40-MAKER-REV-H5` | 1889 | 1042 | 847 | -5.0% | -0.9% | neutral |
| `K40-FLOW-FADE-H5` | 4392 | 3015 | 1377 | -5.5% | -11.2% | gates earn their keep |
| `K40-FLOW-FOLLOW-H5` | 4607 | 3200 | 1407 | -5.8% | -11.1% | gates earn their keep |
| `K40-FLOW-FOLLOW-H20` | 568 | 409 | 159 | -6.0% | -8.7% | gates earn their keep |
| `K40-MOM-Z2-H5` | 4851 | 2482 | 2369 | -7.2% | -11.3% | gates earn their keep |
| `K40-MOM-STAGED-H5` | 2419 | 1253 | 1166 | -7.4% | -19.8% | gates earn their keep |
| `K40-MAKER-EXTREME-H20` | 1031 | 334 | 697 | -8.5% | -7.8% | neutral |
| `K40-REV-Z2-H5` | 5196 | 2536 | 2660 | -9.9% | -18.6% | gates earn their keep |
| `K40-REV-STAGED-H5` | 3088 | 1334 | 1754 | -13.6% | -55.2% | gates earn their keep |
| `K40-MOM-JUMP-H5` | 2382 | 2382 | 0 | -13.9% | — | — |
| `K40-MOM-JUMP-H20` | 271 | 271 | 0 | -14.7% | — | — |
| `K40-REV-JUMP-H5` | 2976 | 2976 | 0 | -35.6% | — | — |
| `K40-REV-JUMP-H20` | 383 | 383 | 0 | -44.0% | — | — |
| `K40-EXTREME-FADE-H20` | 1628 | 897 | 731 | -45.1% | -48.4% | gates earn their keep |
| `K40-SETTLE-LONGSHOT` | 145 | 40 | 105 | -106.8% | -39.5% | neutral |

## 7. Correlations and relationships investigated

| Relationship | Method | Result |
|---|---|---|
| Price move → next move (momentum vs reversion) | mirror-pair strategies on identical events | see §3: both sides negative after fees; the prior "+0.134/contract reversion edge" from session `sh_c57367ad` is a **mirror-pair artefact** — its momentum twin lost 0.16/contract on the same events |
| Trade flow → next quote | signed print imbalance (Lee–Ready) vs 5/20-quote forward return | see `K40-FLOW-*` |
| Distance from 0/1 → settlement | favourite/longshot buckets held to resolution | see `K40-SETTLE-*` |
| Spread → profitability | per-trade spread vs realised PnL | wide books dominate the loss distribution |
| Time to close → price drift | `time_to_close_s` bucketed | see per-category tables |

## 8. Lessons

1. **Costs decide everything at short horizons.** Across this universe the
   median spread is $0.01 and the measured round-trip cost (spread plus
   both taker fees) at the median ask of $0.14 is **$0.04** — about
   25.3% of the contract price. Every horizon strategy must recover that
   before it earns a cent, and none does.
2. **The spread is the market, not an inefficiency.** Strategies that assumed
   mid-price fills looked profitable in earlier sessions. The maker twins in
   this roster quantify the gap: removing the entry-side spread is worth
   several points of ROI (flow: −5.8% taker vs −1.8% maker) and still leaves
   the rule unprofitable.
3. **Mirror-pair tests are mandatory.** Any strategy and its exact opposite
   cannot both be profitable. Session 3.0's reversion result failed this test.
4. **Gate count is a cost/benefit dial, not a quality dial.** More gates
   always shrink the sample; the ablation shows where the marginal gate stops
   paying for itself.
5. **Settlement side is where the remaining edge lives.** One fee, no exit
   spread, and a genuine behavioural bias (favourite–longshot) to test.

## 9. Settlement study (hold to resolution)

| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 21 | `K40-SETTLE-LONGSHOT` | settlement | 40 | -106.8% | -106.7% | -0.2% | -0.0232 | 0.0% | 0.00 | -0.93 | 1.000 | 1.000 | 0.603 | insufficient_sample |
| unranked | `K40-SETTLE-NOFAV` | settlement | 3 | +6.7% | +6.5% | +0.5% | +0.0623 | 100.0% | 999.00 | +0.00 | 0.000 | 0.000 | 0.287 | insufficient_sample |
| unranked | `K40-SETTLE-FAV` | settlement | 22 | -27.5% | -13.4% | -24.3% | -0.2015 | 54.5% | 0.40 | -5.21 | 0.984 | 0.000 | 0.997 | insufficient_sample |

Settlement trades pay **one** fee and no exit spread, so they are the only
structure in which a small per-contract edge can survive. Sample size is the
binding constraint: only resolved markets with a verified outcome and a live
quote before resolution can be used, and that is
721 decision points across 157 markets.

## 9b. Historical entries (previous universe/execution versions)

Results from earlier versions are kept forever and listed
separately. They are **not** comparable with the current table: the universe,
the fee model or the sampling changed between versions, and mixing them would
manufacture fake improvements.

| Run | Strategy | Universe | Exec | Trades | ROI | OOS ROI |
|---|---|---|---|---|---|---|
| 9200c08f94f7a5c2 | `K40-SETTLE-NOFAV` | u1 | x1 | 1 | +8.1% | +8.1% |
| 9200c08f94f7a5c2 | `K40-EXTREME-TREND-H20` | u1 | x1 | 503 | -4.2% | -4.7% |
| 9200c08f94f7a5c2 | `K40-FLOW-FADE-H5` | u1 | x1 | 2973 | -5.5% | -6.7% |
| 9200c08f94f7a5c2 | `K40-FLOW-FOLLOW-H5` | u1 | x1 | 3159 | -5.8% | -6.4% |
| 9200c08f94f7a5c2 | `K40-FLOW-FOLLOW-H20` | u1 | x1 | 406 | -6.0% | -6.5% |
| 9200c08f94f7a5c2 | `K40-NULL-ALWAYS-NO-H5` | u1 | x1 | 12565 | -6.5% | -6.3% |
| 9200c08f94f7a5c2 | `K40-MOM-STAGED-H5` | u1 | x1 | 1209 | -6.8% | -7.7% |
| 9200c08f94f7a5c2 | `K40-MOM-Z2-H5` | u1 | x1 | 2456 | -7.2% | -7.0% |
| 9200c08f94f7a5c2 | `K40-SETTLE-FAV` | u1 | x1 | 18 | -8.4% | +1.7% |
| 9200c08f94f7a5c2 | `K40-NULL-RANDOM-H5` | u1 | x1 | 12744 | -9.7% | -9.4% |
| 9200c08f94f7a5c2 | `K40-REV-Z2-H5` | u1 | x1 | 2506 | -9.8% | -11.0% |
| 9200c08f94f7a5c2 | `K40-MOM-JUMP-H5` | u1 | x1 | 2202 | -10.5% | -9.4% |
| 9200c08f94f7a5c2 | `K40-REV-STAGED-H5` | u1 | x1 | 1275 | -12.9% | -11.5% |
| 9200c08f94f7a5c2 | `K40-MOM-JUMP-H20` | u1 | x1 | 263 | -13.9% | -14.1% |
| 9200c08f94f7a5c2 | `K40-NULL-ALWAYS-YES-H5` | u1 | x1 | 12967 | -19.5% | -17.8% |
| 9200c08f94f7a5c2 | `K40-REV-JUMP-H5` | u1 | x1 | 2501 | -22.5% | -19.8% |
| 9200c08f94f7a5c2 | `K40-REV-JUMP-H20` | u1 | x1 | 297 | -29.4% | -28.5% |
| 9200c08f94f7a5c2 | `K40-EXTREME-FADE-H20` | u1 | x1 | 892 | -44.8% | -51.3% |
| 9200c08f94f7a5c2 | `K40-SETTLE-LONGSHOT` | u1 | x1 | 1 | -106.4% | -106.4% |


## 10. What we would do next (owner-independent, evidence-ranked)


1. **Grow the resolved-market sample (S-40-02).** Settlement is the only
   structure whose costs allow an edge, and 35 independent events cannot
   decide anything. This is the binding constraint on the whole project.
2. **Extend the maker model to exits and verify the maker fee (S-40-01).**
   Maker *entries* are implemented this session and already recover several
   points of ROI (−1.8% vs −5.8% for the flow rule). Exits are still taker and
   the maker fee is assumed 0.00, flagged VERIFY.
3. **Deflated Sharpe across the roster (S-40-03)** — the adjusted p-values are
   a Bonferroni guard, not a full multiple-testing correction.
4. **Keep the horizon families running as a negative control.** They document
   how much a strategy loses purely from costs, which is the reference every
   future "edge" claim must beat.

