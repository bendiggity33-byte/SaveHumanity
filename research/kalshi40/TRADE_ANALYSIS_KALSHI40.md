# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T21:11:48Z  ·  **Demo only** (no real-money path exists in this package)

This report is the primary output of the project. Predictions are inputs;
the artefact that matters is the ranking below, the reasoning behind every
accept and every rejection, and the list of what the evidence says to do next.

## 1. Headline

| Question | Answer |
|---|---|
| Strategies scored (current universe `u2` / execution `x4`) | 26 (21 ranked hypotheses + 3 null controls) |
| Shared event universe | 14,368 horizon events · 721 settlement events |
| Markets covered | 49,476 tickers · 26 categories |
| Profitable after costs (zero-cost maker assumption) | 3 of 21 hypotheses |
| Profitable after **stressed** maker fills | 0 of 21 hypotheses |
| Statistically significant (p<=0.05, n>=30) | 3 — all `stress_fragile`: the test measures the zero-cost fill assumption, not an edge |
| Positive out-of-sample ROI | 3 — same 3 `stress_fragile` strategies; out-of-sample agreement does not repair a cost assumption |
| Survives deflated Sharpe (DSR>=0.95) | 0 of 21 ranked hypotheses (N=366 trials, §4e) |
| Best hypothesis under zero-cost fills (n >= 30) | `K40-MAKER2-REV-H5` at +3.9% ROI over 720 trades |
| Unranked (too few trades to judge) | 2 |
| Verdict | no edge — the 3 nominally profitable strategies are `stress_fragile`: they fail at least one canonical stress — a maker fee, one tick of adverse selection, or a realistic queue ahead (§4d); and no hypothesis survives the deflated Sharpe over 366 trials (§4e) |

The honest summary: **crossing the spread twice on a 15-minute horizon is
negative-sum for every rule tested.**  The interesting results are all on the
settlement side, where only one fee is paid and there is no exit spread.

## 2. Null controls (the bar every hypothesis must clear)

| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 13 | `K40-NULL-ALWAYS-NO-H5` | control | 13051 | -8.3% | -7.9% | -0.7% | -0.0623 | 0.5% | 0.00 | -813.47 | 1.000 | 0.170 | 1.000 | control |
| 16 | `K40-NULL-RANDOM-H5` | control | 13247 | -12.2% | -11.8% | -0.5% | -0.0609 | 0.7% | 0.00 | -806.71 | 1.000 | 0.813 | 0.000 | control |
| 20 | `K40-NULL-ALWAYS-YES-H5` | control | 13474 | -23.5% | -21.9% | -2.8% | -0.0586 | 0.7% | 0.01 | -789.63 | 1.000 | 0.000 | 0.000 | control |

A hypothesis is only evidence of skill if it beats **both** nulls:

* **Dir-null p** — probability that a randomly chosen side, on the *same*
  trades, does at least as well. Low p ⇒ directional skill.
* **Sel-null p** — probability that the same number of trades drawn at random
  from the strategy's *own eligible pool* does at least as well. Low p ⇒ the
  gates selected useful events rather than lucky ones.

## 3. Full leaderboard

| # | Strategy | Family | Trades | ROI | OOS ROI | Decay | Net/trade | Win | PF | MaxDD | p | Dir-null p | Sel-null p | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `K40-MAKER2-REV-H5` | maker | 720 | +3.9% | +4.0% | -0.3% | +0.0143 | 84.7% | 4.61 | -1.18 | 0.000 | 0.000 | 1.000 | stress_fragile |
| 2 | `K40-MAKER2-FLOW-H5` | maker | 1829 | +2.5% | +2.8% | -0.5% | +0.0127 | 96.9% | 28.97 | -0.16 | 0.000 | 0.000 | 1.000 | stress_fragile |
| 3 | `K40-MAKER2-MOM-H5` | maker | 773 | +1.8% | +1.3% | +0.7% | +0.0113 | 84.5% | 3.68 | -0.70 | 0.000 | 0.000 | 1.000 | stress_fragile |
| 4 | `K40-MAKER-FLOW-H5` | maker | 2670 | -1.8% | -2.2% | +0.7% | -0.0095 | 3.3% | 0.04 | -25.34 | 1.000 | 0.000 | 0.127 | retired |
| 5 | `K40-MAKER-MOM-H5` | maker | 1100 | -3.3% | -4.1% | +1.5% | -0.0209 | 7.2% | 0.05 | -23.01 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-EXTREME-TREND-H20` | momentum | 503 | -4.2% | -4.7% | +0.8% | -0.0387 | 5.2% | 0.03 | -19.45 | 1.000 | 1.000 | 0.980 | retired |
| 6 | `K40-EXTREME-TREND-H20` | momentum | 503 | -4.2% | -4.7% | +0.8% | -0.0387 | 5.2% | 0.03 | -19.45 | 1.000 | 0.767 | 0.973 | retired |
| 7 | `K40-MAKER-REV-H5` | maker | 1042 | -5.0% | -5.3% | +0.5% | -0.0182 | 6.9% | 0.06 | -19.00 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-FLOW-FADE-H5` | order_flow | 2973 | -5.5% | -6.7% | +2.0% | -0.0274 | 0.4% | 0.00 | -81.39 | 1.000 | 0.867 | 0.000 | retired |
| 8 | `K40-FLOW-FADE-H5` | order_flow | 3015 | -5.5% | -6.7% | +2.0% | -0.0274 | 0.5% | 0.00 | -82.76 | 1.000 | 0.087 | 0.000 | retired |
| unranked | `K40-FLOW-FOLLOW-H5` | order_flow | 3159 | -5.8% | -6.4% | +1.0% | -0.0270 | 0.4% | 0.00 | -85.40 | 1.000 | 1.000 | 0.000 | retired |
| 9 | `K40-FLOW-FOLLOW-H5` | order_flow | 3200 | -5.8% | -6.4% | +0.9% | -0.0272 | 0.3% | 0.00 | -86.96 | 1.000 | 0.900 | 0.000 | retired |
| unranked | `K40-FLOW-FOLLOW-H20` | order_flow | 406 | -6.0% | -6.5% | +0.7% | -0.0291 | 6.9% | 0.14 | -11.82 | 1.000 | 0.233 | 0.000 | retired |
| 10 | `K40-FLOW-FOLLOW-H20` | order_flow | 409 | -6.0% | -6.5% | +0.7% | -0.0292 | 6.9% | 0.14 | -11.93 | 1.000 | 0.030 | 0.000 | retired |
| unranked | `K40-NULL-ALWAYS-NO-H5` | control | 12565 | -6.5% | -6.3% | -0.4% | -0.0495 | 0.6% | 0.00 | -622.56 | 1.000 | 1.000 | 0.000 | retired |
| unranked | `K40-MOM-STAGED-H5` | momentum | 1209 | -6.8% | -7.7% | +1.4% | -0.0434 | 9.4% | 0.14 | -52.43 | 1.000 | 0.027 | 0.000 | retired |
| unranked | `K40-MOM-Z2-H5` | momentum | 2456 | -7.2% | -7.0% | -0.2% | -0.0400 | 2.2% | 0.02 | -98.28 | 1.000 | 0.000 | 0.000 | retired |
| 11 | `K40-MOM-Z2-H5` | momentum | 2482 | -7.2% | -7.2% | -0.1% | -0.0405 | 2.2% | 0.02 | -100.45 | 1.000 | 0.483 | 0.000 | retired |
| 12 | `K40-MOM-STAGED-H5` | momentum | 1253 | -7.4% | -7.8% | +0.8% | -0.0467 | 9.2% | 0.13 | -58.53 | 1.000 | 0.250 | 0.000 | retired |
| 13 | `K40-NULL-ALWAYS-NO-H5` | control | 13051 | -8.3% | -7.9% | -0.7% | -0.0623 | 0.5% | 0.00 | -813.47 | 1.000 | 0.170 | 1.000 | control |
| 14 | `K40-MAKER-EXTREME-H20` | maker | 334 | -8.5% | -10.1% | +2.6% | -0.0070 | 8.7% | 0.25 | -2.35 | 1.000 | 0.000 | 1.000 | retired |
| unranked | `K40-NULL-RANDOM-H5` | control | 12744 | -9.7% | -9.4% | -0.5% | -0.0484 | 0.7% | 0.00 | -617.33 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-REV-Z2-H5` | reversion | 2506 | -9.8% | -11.0% | +1.8% | -0.0400 | 1.7% | 0.01 | -100.19 | 1.000 | 0.000 | 0.013 | retired |
| 15 | `K40-REV-Z2-H5` | reversion | 2536 | -9.9% | -11.0% | +1.8% | -0.0403 | 1.7% | 0.01 | -102.13 | 1.000 | 0.310 | 0.000 | retired |
| unranked | `K40-MOM-JUMP-H5` | momentum | 2202 | -10.5% | -9.4% | -1.9% | -0.0713 | 3.1% | 0.02 | -157.00 | 1.000 | 1.000 | 0.000 | retired |
| 16 | `K40-NULL-RANDOM-H5` | control | 13247 | -12.2% | -11.8% | -0.5% | -0.0609 | 0.7% | 0.00 | -806.71 | 1.000 | 0.813 | 0.000 | control |
| unranked | `K40-REV-STAGED-H5` | reversion | 1275 | -12.9% | -11.5% | -2.2% | -0.0465 | 6.4% | 0.09 | -59.24 | 1.000 | 0.473 | 0.000 | retired |
| 17 | `K40-REV-STAGED-H5` | reversion | 1334 | -13.6% | -12.0% | -2.6% | -0.0490 | 6.2% | 0.08 | -65.31 | 1.000 | 0.633 | 0.000 | retired |
| 18 | `K40-MOM-JUMP-H5` | momentum | 2382 | -13.9% | -10.9% | -5.0% | -0.0955 | 2.9% | 0.01 | -227.50 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-MOM-JUMP-H20` | momentum | 263 | -13.9% | -14.1% | +0.2% | -0.0895 | 38.8% | 0.26 | -23.53 | 1.000 | 1.000 | 1.000 | retired |
| 19 | `K40-MOM-JUMP-H20` | momentum | 271 | -14.7% | -14.4% | -0.5% | -0.0948 | 37.6% | 0.24 | -25.70 | 1.000 | 0.537 | 1.000 | retired |
| unranked | `K40-NULL-ALWAYS-YES-H5` | control | 12967 | -19.5% | -17.8% | -2.9% | -0.0467 | 0.7% | 0.01 | -605.67 | 1.000 | 1.000 | 1.000 | retired |
| unranked | `K40-REV-JUMP-H5` | reversion | 2501 | -22.5% | -19.8% | -4.3% | -0.0779 | 2.6% | 0.02 | -194.91 | 1.000 | 1.000 | 0.000 | retired |
| 20 | `K40-NULL-ALWAYS-YES-H5` | control | 13474 | -23.5% | -21.9% | -2.8% | -0.0586 | 0.7% | 0.01 | -789.63 | 1.000 | 0.000 | 0.000 | control |
| unranked | `K40-REV-JUMP-H20` | reversion | 297 | -29.4% | -28.5% | -1.4% | -0.1241 | 19.5% | 0.23 | -38.02 | 1.000 | 1.000 | 1.000 | retired |
| 21 | `K40-REV-JUMP-H5` | reversion | 2976 | -35.6% | -29.7% | -9.5% | -0.1303 | 2.2% | 0.01 | -387.85 | 1.000 | 0.000 | 1.000 | retired |
| 22 | `K40-REV-JUMP-H20` | reversion | 383 | -44.0% | -39.2% | -8.2% | -0.1896 | 15.4% | 0.13 | -73.76 | 1.000 | 0.030 | 1.000 | retired |
| unranked | `K40-EXTREME-FADE-H20` | reversion | 892 | -44.8% | -51.3% | +10.8% | -0.0382 | 1.7% | 0.05 | -34.03 | 1.000 | 1.000 | 1.000 | retired |
| 23 | `K40-EXTREME-FADE-H20` | reversion | 897 | -45.1% | -51.4% | +10.4% | -0.0385 | 1.7% | 0.05 | -34.50 | 1.000 | 0.207 | 1.000 | retired |
| 24 | `K40-SETTLE-LONGSHOT` | settlement | 40 | -106.8% | -106.7% | -0.2% | -0.0232 | 0.0% | 0.00 | -0.93 | 1.000 | 1.000 | 0.603 | insufficient_sample |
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

### `K40-MAKER2-REV-H5` — 11 gate ladder (selected at k=2)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 1302 | +9.1% | +0.0289 | +88.0% | +37.63 | 0.000 |
| 1 | 829 | +4.7% | +0.0150 | +85.5% | +12.45 | 0.000 |
| 2 | 720 | +3.9% | +0.0143 | +84.7% | +10.26 | 0.000 |
| 3 | 720 | +3.9% | +0.0143 | +84.7% | +10.26 | 0.000 |
| 4 | 695 | +3.9% | +0.0143 | +84.5% | +9.97 | 0.000 |
| 5 | 656 | +4.0% | +0.0148 | +84.9% | +9.73 | 0.000 |
| 6 | 19 | +1.8% | +0.0079 | +84.2% | +0.15 | 0.113 |
| 7 | 14 | +1.0% | +0.0036 | +78.6% | +0.05 | 0.297 |
| 8 | 14 | +1.0% | +0.0036 | +78.6% | +0.05 | 0.297 |
| 9 | 14 | +1.0% | +0.0036 | +78.6% | +0.05 | 0.297 |
| 10 | 14 | +1.0% | +0.0036 | +78.6% | +0.05 | 0.297 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| PRICE_BAND | 16 | +6.2% | +5.2% | +0.0200 |
| LIQUIDITY | 44 | +5.0% | +4.0% | +0.0205 |
| FLOW_CONFIRM | 79 | +4.5% | +3.5% | +0.0170 |
| STALENESS | 19 | +1.8% | +0.8% | +0.0079 |
| JUMP_SIZE | 14 | +1.0% | +0.0% | +0.0036 |
| JUMP_Z | 14 | +1.0% | +0.0% | +0.0036 |
| VOL_FILTER | 14 | +1.0% | +0.0% | +0.0036 |
| TIME_TO_CLOSE | 14 | +1.0% | +0.0% | +0.0036 |
| CATEGORY_ALLOW | 14 | +1.0% | +0.0% | +0.0036 |
| EXIT_AVAILABLE | 14 | +1.0% | +0.0% | +0.0036 |

### `K40-MAKER2-FLOW-H5` — 9 gate ladder (selected at k=1)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 2577 | +3.6% | +0.0185 | +96.2% | +47.59 | 0.000 |
| 1 | 1829 | +2.5% | +0.0127 | +96.9% | +23.21 | 0.000 |
| 2 | 1153 | +2.5% | +0.0139 | +95.3% | +16.04 | 0.000 |
| 3 | 1153 | +2.5% | +0.0139 | +95.3% | +16.04 | 0.000 |
| 4 | 1129 | +2.4% | +0.0137 | +95.3% | +15.45 | 0.000 |
| 5 | 62 | +1.2% | +0.0065 | +77.4% | +0.40 | 0.007 |
| 6 | 62 | +1.2% | +0.0065 | +77.4% | +0.40 | 0.007 |
| 7 | 62 | +1.2% | +0.0065 | +77.4% | +0.40 | 0.007 |
| 8 | 62 | +1.2% | +0.0065 | +77.4% | +0.40 | 0.007 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| LIQUIDITY | 198 | +2.7% | +1.5% | +0.0151 |
| STALENESS | 1129 | +2.4% | +1.3% | +0.0137 |
| PRICE_BAND | 81 | +2.1% | +0.9% | +0.0112 |
| VOL_FILTER | 70 | +1.4% | +0.3% | +0.0084 |
| FLOW_CONFIRM | 62 | +1.2% | +0.0% | +0.0065 |
| TIME_TO_CLOSE | 62 | +1.2% | +0.0% | +0.0065 |
| CATEGORY_ALLOW | 62 | +1.2% | +0.0% | +0.0065 |
| EXIT_AVAILABLE | 62 | +1.2% | +0.0% | +0.0065 |

### `K40-MAKER2-MOM-H5` — 11 gate ladder (selected at k=2)

| Gates | Trades | ROI | Net/trade | Win | Total net | p |
|---|---|---|---|---|---|---|
| 0 | 1332 | +3.4% | +0.0223 | +87.2% | +29.65 | 0.000 |
| 1 | 850 | +1.7% | +0.0114 | +85.3% | +9.73 | 0.000 |
| 2 | 773 | +1.8% | +0.0113 | +84.5% | +8.70 | 0.000 |
| 3 | 773 | +1.8% | +0.0113 | +84.5% | +8.70 | 0.000 |
| 4 | 744 | +1.7% | +0.0110 | +84.1% | +8.16 | 0.000 |
| 5 | 699 | +1.7% | +0.0105 | +83.5% | +7.37 | 0.000 |
| 6 | 252 | +2.1% | +0.0141 | +83.3% | +3.55 | 0.000 |
| 7 | 27 | +0.4% | +0.0026 | +59.3% | +0.07 | 0.260 |
| 8 | 27 | +0.4% | +0.0026 | +59.3% | +0.07 | 0.260 |
| 9 | 27 | +0.4% | +0.0026 | +59.3% | +0.07 | 0.260 |
| 10 | 27 | +0.4% | +0.0026 | +59.3% | +0.07 | 0.260 |

**Leave-one-out from the full ladder** (positive ΔROI means the gate *costs* money):

| Gate dropped | Trades | ROI | ΔROI vs all gates | Net/trade |
|---|---|---|---|---|
| STALENESS | 252 | +2.1% | +1.7% | +0.0141 |
| LIQUIDITY | 81 | +1.8% | +1.4% | +0.0117 |
| VOL_FILTER | 28 | +1.0% | +0.6% | +0.0068 |
| FLOW_CONFIRM | 83 | +0.7% | +0.3% | +0.0041 |
| PRICE_BAND | 29 | +0.4% | +0.1% | +0.0031 |
| JUMP_SIZE | 27 | +0.4% | +0.0% | +0.0026 |
| JUMP_Z | 27 | +0.4% | +0.0% | +0.0026 |
| TIME_TO_CLOSE | 27 | +0.4% | +0.0% | +0.0026 |
| CATEGORY_ALLOW | 27 | +0.4% | +0.0% | +0.0026 |
| EXIT_AVAILABLE | 27 | +0.4% | +0.0% | +0.0026 |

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

## 4d. Maker execution stress test (S-40-01)

The maker strategies are profitable **only** under the base assumption:
a zero maker fee and no adverse selection. Both are assumptions, not
measurements — Kalshi's maker fee is flagged VERIFY, and a resting order is
filled preferentially when the market is moving against it. The matrix below
re-prices each passive strategy under progressively pessimistic fills; a
result that dies in every stressed column is not an edge.

The last four rows are the **queue-position model (S-40-04)**: a passive fill
is credited only once cumulative traded volume at/through the posted price
clears an assumed queue ahead of us (25/100/400 contracts, spanning the
archive's print-size distribution — median print 9 contracts, p90 ≈ 86;
chosen from sizes, never from outcomes). Two warnings. First, archive quotes
carry no book depth, so queue position is inferred from print volume only.
Second, queue rows are **not** trade-for-trade comparable with the fee/adverse
rows: gating on queue survival changes *which* trades exist (fewer fills,
selected on volume arrival), so a queue ROI can exceed base on a smaller set
without the strategy being tradeable at that ROI. `stress_fragile` (execution
x4) now means: profitable at base but failing at least one *canonical*
dimension — maker fee, 1-tick adverse selection, or the 100-contract queue.

| Strategy | Scenario | Trades | ROI | Net/trade | Win | Avg win | Avg loss |
|---|---|---|---|---|---|---|---|
| `K40-MAKER2-REV-H5` | base_zero_cost | 720 | +3.9% | +0.0143 | 84.7% | +0.0215 | -0.0424 |
| `K40-MAKER2-REV-H5` | maker_fee_at_taker_rate | 720 | -2.8% | -0.0101 | 23.3% | +0.0259 | -0.0211 |
| `K40-MAKER2-REV-H5` | adverse_1_tick_per_leg | 720 | -1.5% | -0.0057 | 17.5% | +0.0367 | -0.0182 |
| `K40-MAKER2-REV-H5` | adverse_2_ticks_per_leg | 720 | -6.7% | -0.0257 | 6.8% | +0.0535 | -0.0327 |
| `K40-MAKER2-REV-H5` | adverse_1_tick_plus_fee | 720 | -8.0% | -0.0302 | 8.3% | +0.0422 | -0.0367 |
| `K40-MAKER2-REV-H5` | queue_25_contracts | 340 | +2.2% | +0.0080 | 80.9% | +0.0171 | -0.0483 |
| `K40-MAKER2-REV-H5` | queue_100_contracts | 112 | +0.2% | +0.0007 | 71.4% | +0.0144 | -0.0535 |
| `K40-MAKER2-REV-H5` | queue_400_contracts | 3 | +0.0% | +0.0000 | 0.0% | +0.0000 | +0.0000 |
| `K40-MAKER2-REV-H5` | queue_100_plus_1tick_adverse | 112 | -5.3% | -0.0193 | 8.0% | +0.0200 | -0.0246 |
| `K40-MAKER2-FLOW-H5` | base_zero_cost | 1829 | +2.5% | +0.0127 | 96.9% | +0.0136 | -0.0296 |
| `K40-MAKER2-FLOW-H5` | maker_fee_at_taker_rate | 1829 | -0.3% | -0.0018 | 43.6% | +0.0118 | -0.0123 |
| `K40-MAKER2-FLOW-H5` | adverse_1_tick_per_leg | 1829 | -1.4% | -0.0071 | 7.9% | +0.0346 | -0.0128 |
| `K40-MAKER2-FLOW-H5` | adverse_2_ticks_per_leg | 1829 | -4.9% | -0.0263 | 2.2% | +0.0693 | -0.0291 |
| `K40-MAKER2-FLOW-H5` | adverse_1_tick_plus_fee | 1829 | -4.1% | -0.0215 | 4.9% | +0.0377 | -0.0246 |
| `K40-MAKER2-FLOW-H5` | queue_25_contracts | 930 | +2.2% | +0.0111 | 96.3% | +0.0121 | -0.0320 |
| `K40-MAKER2-FLOW-H5` | queue_100_contracts | 292 | +1.8% | +0.0095 | 93.8% | +0.0109 | -0.0314 |
| `K40-MAKER2-FLOW-H5` | queue_400_contracts | 0 | +0.0% | +0.0000 | 0.0% | +0.0000 | +0.0000 |
| `K40-MAKER2-FLOW-H5` | queue_100_plus_1tick_adverse | 292 | -2.0% | -0.0104 | 4.1% | +0.0150 | -0.0133 |
| `K40-MAKER2-MOM-H5` | base_zero_cost | 773 | +1.8% | +0.0113 | 84.5% | +0.0183 | -0.0401 |
| `K40-MAKER2-MOM-H5` | maker_fee_at_taker_rate | 773 | -1.9% | -0.0121 | 25.2% | +0.0175 | -0.0221 |
| `K40-MAKER2-MOM-H5` | adverse_1_tick_per_leg | 773 | -1.3% | -0.0087 | 13.2% | +0.0286 | -0.0186 |
| `K40-MAKER2-MOM-H5` | adverse_2_ticks_per_leg | 773 | -4.3% | -0.0287 | 4.8% | +0.0359 | -0.0329 |
| `K40-MAKER2-MOM-H5` | adverse_1_tick_plus_fee | 773 | -4.9% | -0.0321 | 7.0% | +0.0267 | -0.0365 |
| `K40-MAKER2-MOM-H5` | queue_25_contracts | 396 | +1.6% | +0.0099 | 81.8% | +0.0170 | -0.0322 |
| `K40-MAKER2-MOM-H5` | queue_100_contracts | 123 | +1.0% | +0.0062 | 69.9% | +0.0170 | -0.0318 |
| `K40-MAKER2-MOM-H5` | queue_400_contracts | 0 | +0.0% | +0.0000 | 0.0% | +0.0000 | +0.0000 |
| `K40-MAKER2-MOM-H5` | queue_100_plus_1tick_adverse | 123 | -2.2% | -0.0138 | 6.5% | +0.0387 | -0.0214 |
| `K40-MAKER-FLOW-H5` | base_zero_cost | 2670 | -1.8% | -0.0095 | 3.3% | +0.0132 | -0.0103 |
| `K40-MAKER-FLOW-H5` | maker_fee_at_taker_rate | 2670 | -3.1% | -0.0165 | 2.1% | +0.0144 | -0.0172 |
| `K40-MAKER-FLOW-H5` | adverse_1_tick_per_leg | 2670 | -3.6% | -0.0194 | 0.8% | +0.0274 | -0.0198 |
| `K40-MAKER-FLOW-H5` | adverse_2_ticks_per_leg | 2670 | -5.3% | -0.0290 | 0.4% | +0.0332 | -0.0293 |
| `K40-MAKER-FLOW-H5` | adverse_1_tick_plus_fee | 2670 | -4.9% | -0.0264 | 0.6% | +0.0281 | -0.0267 |
| `K40-MAKER-FLOW-H5` | queue_25_contracts | 2164 | -1.8% | -0.0098 | 2.6% | +0.0100 | -0.0104 |
| `K40-MAKER-FLOW-H5` | queue_100_contracts | 1329 | -1.9% | -0.0105 | 2.0% | +0.0115 | -0.0109 |
| `K40-MAKER-FLOW-H5` | queue_400_contracts | 86 | -3.3% | -0.0174 | 0.0% | +0.0000 | -0.0174 |
| `K40-MAKER-FLOW-H5` | queue_100_plus_1tick_adverse | 1329 | -3.7% | -0.0204 | 0.4% | +0.0195 | -0.0205 |
| `K40-MAKER-MOM-H5` | base_zero_cost | 1100 | -3.3% | -0.0209 | 7.2% | +0.0144 | -0.0237 |
| `K40-MAKER-MOM-H5` | maker_fee_at_taker_rate | 1100 | -5.1% | -0.0327 | 3.0% | +0.0196 | -0.0344 |
| `K40-MAKER-MOM-H5` | adverse_1_tick_per_leg | 1100 | -4.7% | -0.0309 | 2.5% | +0.0246 | -0.0323 |
| `K40-MAKER-MOM-H5` | adverse_2_ticks_per_leg | 1100 | -6.2% | -0.0409 | 1.5% | +0.0273 | -0.0419 |
| `K40-MAKER-MOM-H5` | adverse_1_tick_plus_fee | 1100 | -6.5% | -0.0425 | 1.6% | +0.0240 | -0.0436 |
| `K40-MAKER-MOM-H5` | queue_25_contracts | 892 | -3.5% | -0.0224 | 4.8% | +0.0145 | -0.0243 |
| `K40-MAKER-MOM-H5` | queue_100_contracts | 568 | -4.2% | -0.0264 | 3.2% | +0.0152 | -0.0277 |
| `K40-MAKER-MOM-H5` | queue_400_contracts | 51 | -5.2% | -0.0351 | 0.0% | +0.0000 | -0.0351 |
| `K40-MAKER-MOM-H5` | queue_100_plus_1tick_adverse | 568 | -5.6% | -0.0364 | 0.9% | +0.0317 | -0.0370 |
| `K40-MAKER-REV-H5` | base_zero_cost | 1042 | -5.0% | -0.0182 | 6.9% | +0.0164 | -0.0208 |
| `K40-MAKER-REV-H5` | maker_fee_at_taker_rate | 1042 | -8.3% | -0.0303 | 4.0% | +0.0142 | -0.0322 |
| `K40-MAKER-REV-H5` | adverse_1_tick_per_leg | 1042 | -7.5% | -0.0282 | 3.9% | +0.0158 | -0.0300 |
| `K40-MAKER-REV-H5` | adverse_2_ticks_per_leg | 1042 | -10.0% | -0.0382 | 2.3% | +0.0137 | -0.0395 |
| `K40-MAKER-REV-H5` | adverse_1_tick_plus_fee | 1042 | -10.8% | -0.0405 | 2.0% | +0.0131 | -0.0416 |
| `K40-MAKER-REV-H5` | queue_25_contracts | 821 | -5.6% | -0.0205 | 4.5% | +0.0134 | -0.0222 |
| `K40-MAKER-REV-H5` | queue_100_contracts | 502 | -6.0% | -0.0222 | 2.0% | +0.0206 | -0.0231 |
| `K40-MAKER-REV-H5` | queue_400_contracts | 53 | -10.2% | -0.0399 | 0.0% | +0.0000 | -0.0399 |
| `K40-MAKER-REV-H5` | queue_100_plus_1tick_adverse | 502 | -8.5% | -0.0322 | 1.2% | +0.0208 | -0.0329 |
| `K40-MAKER-EXTREME-H20` | base_zero_cost | 334 | -8.5% | -0.0070 | 8.7% | +0.0272 | -0.0103 |
| `K40-MAKER-EXTREME-H20` | maker_fee_at_taker_rate | 334 | -14.9% | -0.0124 | 6.0% | +0.0324 | -0.0152 |
| `K40-MAKER-EXTREME-H20` | adverse_1_tick_per_leg | 334 | -18.3% | -0.0170 | 4.5% | +0.0390 | -0.0197 |
| `K40-MAKER-EXTREME-H20` | adverse_2_ticks_per_leg | 334 | -26.2% | -0.0270 | 2.1% | +0.0705 | -0.0291 |
| `K40-MAKER-EXTREME-H20` | adverse_1_tick_plus_fee | 334 | -24.7% | -0.0229 | 2.4% | +0.0643 | -0.0251 |
| `K40-MAKER-EXTREME-H20` | queue_25_contracts | 222 | -8.2% | -0.0071 | 12.2% | +0.0289 | -0.0121 |
| `K40-MAKER-EXTREME-H20` | queue_100_contracts | 152 | -9.8% | -0.0086 | 9.9% | +0.0326 | -0.0131 |
| `K40-MAKER-EXTREME-H20` | queue_400_contracts | 18 | -26.3% | -0.0261 | 11.1% | +0.0065 | -0.0301 |
| `K40-MAKER-EXTREME-H20` | queue_100_plus_1tick_adverse | 152 | -18.9% | -0.0186 | 5.3% | +0.0483 | -0.0223 |

**Verdict: 3 of 7 passive strategies are
`stress_fragile`** — each is profitable at zero cost and fails at least one
canonical stress (maker fee, 1-tick adverse selection, or the 100-contract
queue). The high win rate in the base column (85–97%) is the tell: the model
captures the spread on most trades and gives it back in the loss tail, which
is exactly what a passive fill looks like when you ignore queue position and
adverse selection. Queue rows shrink the trade count by construction; if a
queue row is positive for a `stress_fragile` strategy, read it as "the fills
that survive a queue are less adversely selected", not as a tradeable ROI —
the fee and adverse dimensions still fail.

Queue-100 detail (zero fee, zero adverse): `K40-MAKER2-REV-H5` 112 trades at +0.2%; `K40-MAKER2-FLOW-H5` 292 trades at +1.8%; `K40-MAKER2-MOM-H5` 123 trades at +1.0%. Even those survivors keep only a fraction of the base trade count, and every queue-100-plus-1-tick-adverse row is non-positive — the base-case profit does not survive pairing a realistic queue with even one tick of adverse selection, let alone the maker fee dimension.

## 4e. Multiple-testing correction — deflated Sharpe (S-40-03)

The Bonferroni-adjusted p-value in §3 corrects one mean test at a time.
It does not price **selection**: the best of 366 tried configurations
(every ladder level of every roster strategy plus every sweep configuration;
``n_tests``) will look skilled by chance alone. The deflated Sharpe ratio
(Bailey & López de Prado 2014) benchmarks each strategy against the expected
best-of-N Sharpe under the null:

* per-event Sharpe `SR`, skewness `γ3`, excess kurtosis `γ4−3` from the
  **event-level** PnL series (settlement strategies aggregate per ticker —
  decision points of one market are one observation, D-40-06);
* expected-max benchmark `SR0 = 1.315952` from
  `√V·[(1−γ)·Φ⁻¹(1−1/N) + γ·Φ⁻¹(1−1/(Ne))]`, `V` = variance of the roster's
  event-level Sharpes = `0.19798798`, `N = 366`;
* `PSR = Φ((SR−SR*)·√(n−1)/√(1−γ3·SR+(γ4−1)/4·SR²))`, and **DSR = PSR(SR0)**.

`N` counts correlated configurations (mirror twins, adjacent gate counts) as
independent trials, which over-deflates — the conservative direction, stated
rather than hidden. Survival (DSR ≥ 0.95) is necessary, not sufficient: it
rules out pure selection luck, not a wrong cost model (§4d).

**Verdict: 0 of 26 scored strategies survive
deflation at 0.95.** No strategy's event-level Sharpe clears the best-of-N benchmark — the leaderboard's winners are consistent with selection over 366 trials plus the cost assumptions of §4d.

| Strategy | Events | SR/event | Skew | Kurt(excess) | PSR vs 0 | DSR | ≥0.95? |
|---|---|---|---|---|---|---|---|
| `K40-SETTLE-NOFAV` | 2 | 2.359 | -0.00 | -2.00 | 0.991 | 0.851 | no |
| `K40-MAKER2-REV-H5` | 720 | 0.401 | 2.94 | 32.79 | 1.000 | 0.000 | no |
| `K40-MAKER2-FLOW-H5` | 1829 | 0.514 | 14.80 | 317.92 | 1.000 | 0.000 | no |
| `K40-MAKER2-MOM-H5` | 773 | 0.316 | -10.03 | 207.72 | 0.998 | 0.000 | no |
| `K40-MAKER-FLOW-H5` | 2670 | -0.399 | -13.77 | 306.21 | 0.000 | 0.000 | no |
| `K40-MAKER-MOM-H5` | 1100 | -0.470 | -7.90 | 91.35 | 0.000 | 0.000 | no |
| `K40-EXTREME-TREND-H20` | 503 | -0.941 | -6.51 | 72.73 | 0.000 | 0.000 | no |
| `K40-MAKER-REV-H5` | 1042 | -0.500 | -11.50 | 213.49 | 0.000 | 0.000 | no |
| `K40-FLOW-FADE-H5` | 3015 | -0.945 | -7.88 | 127.70 | 0.000 | 0.000 | no |
| `K40-FLOW-FOLLOW-H5` | 3200 | -0.938 | -7.51 | 133.87 | 0.000 | 0.000 | no |
| `K40-FLOW-FOLLOW-H20` | 409 | -0.566 | -0.07 | 30.38 | 0.000 | 0.000 | no |
| `K40-MOM-Z2-H5` | 2482 | -1.116 | -5.13 | 72.87 | 0.000 | 0.000 | no |
| `K40-MOM-STAGED-H5` | 1253 | -0.526 | -2.48 | 28.77 | 0.000 | 0.000 | no |
| `K40-NULL-ALWAYS-NO-H5` | 13051 | -0.487 | -4.87 | 25.01 | 0.000 | 0.000 | no |
| `K40-MAKER-EXTREME-H20` | 334 | -0.296 | 3.40 | 46.00 | 0.001 | 0.000 | no |
| `K40-REV-Z2-H5` | 2536 | -1.071 | -9.01 | 162.95 | 0.000 | 0.000 | no |
| `K40-NULL-RANDOM-H5` | 13247 | -0.490 | -4.96 | 26.33 | 0.000 | 0.000 | no |
| `K40-REV-STAGED-H5` | 1334 | -0.641 | -2.11 | 35.85 | 0.000 | 0.000 | no |
| `K40-MOM-JUMP-H5` | 2382 | -0.555 | -3.16 | 9.78 | 0.000 | 0.000 | no |
| `K40-MOM-JUMP-H20` | 271 | -0.408 | -1.32 | 2.92 | 0.000 | 0.000 | no |
| `K40-NULL-ALWAYS-YES-H5` | 13474 | -0.489 | -4.98 | 28.55 | 0.000 | 0.000 | no |
| `K40-REV-JUMP-H5` | 2976 | -0.630 | -1.97 | 3.57 | 0.000 | 0.000 | no |
| `K40-REV-JUMP-H20` | 383 | -0.674 | 0.04 | 1.20 | 0.000 | 0.000 | no |
| `K40-EXTREME-FADE-H20` | 897 | -1.162 | 7.73 | 94.16 | 0.000 | 0.000 | no |
| `K40-SETTLE-LONGSHOT` | 23 | -0.945 | -2.77 | 7.36 | 0.000 | 0.000 | no |
| `K40-SETTLE-FAV` | 18 | -0.312 | -1.33 | 0.70 | 0.055 | 0.000 | no |

**Estimator sensitivity (read before quoting the verdict).** SR0 above uses
V = variance of the roster's own Sharpes (trials with ≥30 event observations
only, so a 2-observation Sharpe cannot set the benchmark). Because the roster
mixes genuinely different cost structures, that V absorbs real dispersion —
mostly *losers* being very negative — not just sampling noise, which pushes
SR0 up. The anti-conservative bound assumes every trial is null, so each
Sharpe estimate has variance ≈ 1/(n−1): V = 0.001058, SR0 = 0.096.
Under that variant 3 of 26 strategies would survive
(`K40-MAKER2-REV-H5`, `K40-MAKER2-FLOW-H5`, `K40-MAKER2-MOM-H5`).
The truth about selection sits between the two benchmarks; what does **not**
move is §4d: a strategy can pass deflation and still be `stress_fragile`,
because deflation tests selection luck, not the fill-cost model. The headline
verdict (no proven edge) rests on §4d and needs neither estimator.


## 5. Per-category performance

### `K40-MAKER2-REV-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 1 | +6.7% | +0.0100 | 100.0% |
| Crypto | 63 | +3.1% | +0.0111 | 88.9% |
| Elections/Politics | 3 | +4.3% | +0.0070 | 100.0% |
| NBA | 98 | -2.6% | -0.0085 | 46.9% |
| NCAA Football | 1 | +4.3% | +0.0300 | 100.0% |
| NFL | 495 | +4.9% | +0.0186 | 90.3% |
| Other | 16 | +7.9% | +0.0262 | 100.0% |
| Soccer | 13 | +3.5% | +0.0108 | 100.0% |

### `K40-MAKER2-FLOW-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 2 | +2.3% | +0.0100 | 100.0% |
| Cricket | 1 | +1.0% | +0.0100 | 100.0% |
| Crypto | 92 | +2.2% | +0.0115 | 98.9% |
| Economics | 5 | +2.4% | +0.0100 | 100.0% |
| Elections/Politics | 313 | +0.8% | +0.0028 | 100.0% |
| Mentions | 1 | +50.0% | +0.0200 | 100.0% |
| NBA | 63 | +0.7% | +0.0041 | 69.8% |
| NCAA Football | 92 | +2.5% | +0.0125 | 100.0% |

### `K40-MAKER2-MOM-H5`

| Category | Trades | ROI | Net/trade | Win |
|---|---|---|---|---|
| Commodities | 1 | +2.4% | +0.0200 | 100.0% |
| Crypto | 80 | +1.2% | +0.0071 | 81.2% |
| Elections/Politics | 2 | +0.2% | +0.0015 | 100.0% |
| NBA | 93 | -1.7% | -0.0122 | 49.5% |
| NCAA Football | 1 | +7.1% | +0.0200 | 100.0% |
| NFL | 532 | +2.4% | +0.0150 | 89.7% |
| Other | 15 | +4.0% | +0.0260 | 100.0% |
| Soccer | 14 | +1.4% | +0.0100 | 100.0% |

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

## 5b. Category matrix (pooled across strategies)

Trades and net PnL below are **summed across strategies** — the same
event traded by five strategies counts five times, so this is a descriptive
map of where the roster's losses concentrate, not a portfolio. `Best (n>=100)`
is the highest-ROI single strategy in that category with at least 100 trades;
a positive entry there is a lead to investigate, not an edge claim (see
cost/selection corrections in §4d/§4e, which apply per strategy).

| Category | Trades (summed) | Net USD (summed) | Strategies | Best ROI (n>=100) | Best strategy |
|---|---|---|---|---|---|
| Politics | 6 | -0.07 | 3 | — | --- |
| Cricket | 35 | -0.97 | 13 | — | --- |
| Mentions | 27 | -1.04 | 15 | — | --- |
| Intl Basketball | 11 | -1.28 | 5 | — | --- |
| Tennis | 51 | -1.61 | 17 | — | --- |
| Economics | 94 | -1.63 | 13 | — | --- |
| NHL | 48 | -1.74 | 14 | — | --- |
| NCAA Men's Basketball | 96 | -3.49 | 8 | — | --- |
| Commodities | 198 | -3.64 | 23 | — | --- |
| Perps/Futures | 15 | -6.97 | 5 | — | --- |
| Esports | 49 | -42.28 | 5 | — | --- |
| Elections/Politics | 6,980 | -45.71 | 23 | +0.8% | `K40-MAKER2-FLOW-H5` |
| Soccer | 796 | -58.95 | 23 | -13.2% | `K40-NULL-ALWAYS-NO-H5` |
| NCAA Football | 2,238 | -77.74 | 23 | -2.2% | `K40-MAKER-FLOW-H5` |
| Crypto | 3,364 | -81.27 | 24 | -1.6% | `K40-MAKER-FLOW-H5` |
| Weather | 5,200 | -339.73 | 25 | -13.7% | `K40-NULL-ALWAYS-NO-H5` |
| Other | 11,269 | -529.35 | 23 | +2.1% | `K40-MAKER2-FLOW-H5` |
| NFL | 31,086 | -1235.06 | 26 | +4.9% | `K40-MAKER2-REV-H5` |
| NBA | 8,383 | -1285.62 | 25 | -1.8% | `K40-MAKER-FLOW-H5` |
Archive categories with markets but **zero traded events** this run: Baseball, Culture, Finance, Intl Hockey, Multivariate (MVE), NCAA Women's Basketball, Tech/Science — the horizon universe produced no executable candidates there (thin/absent print evidence in the committed archive); the live collector is what will fill these in.

## 6. Rejected opportunities (what the gates refused, and why)

Gates exist to refuse trades. The table below quantifies the refusals that
mattered: for each strategy, the eligible pool minus the selected set, with
the ROI the refused trades *would* have delivered. A strategy whose refused
trades were profitable is being gated too hard; one whose refused trades were
catastrophic is earning its keep.

| Strategy | Eligible | Traded | Refused | ROI traded | ROI refused | Verdict |
|---|---|---|---|---|---|---|
| `K40-MAKER2-REV-H5` | 1302 | 720 | 582 | +3.9% | +18.2% | gating too hard |
| `K40-MAKER2-FLOW-H5` | 2577 | 1829 | 748 | +2.5% | +6.1% | gating too hard |
| `K40-MAKER2-MOM-H5` | 1332 | 773 | 559 | +1.8% | +5.6% | gating too hard |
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
| 24 | `K40-SETTLE-LONGSHOT` | settlement | 40 | -106.8% | -106.7% | -0.2% | -0.0232 | 0.0% | 0.00 | -0.93 | 1.000 | 1.000 | 0.603 | insufficient_sample |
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


1. **Grow the resolved-market sample (S-40-02).** The collector and its scheduled workflow are implemented; they need their first Actions runs, then re-run the calibration study on the enlarged sample. Settlement is the only
   structure whose costs allow an edge, and 35 independent events cannot
   decide anything. This is the binding constraint on the whole project.
2. **Run the maker-fee probe, then verify queue rules against the live demo API
   (S-40-01 remainder).** The entire §4d matrix hinges on the maker fee being
   0.00 and fills being queue-fair; both are flagged VERIFY. The read-only
   instruments exist (`demo_probe.py` fees/orderbooks modes); they are only
   settleable from GitHub Actions with the demo credentials.
3. **Verify the queue model against live book depth (S-40-04 remainder).**
   The queue scenarios infer queue position from print volume because the
   archive has no book sizes. On the demo API, compare model fills against
   actual order-book depth before trusting any queue-scenario ROI.
4. **Keep the horizon families running as a negative control.** They document
   how much a strategy loses purely from costs, which is the reference every
   future "edge" claim must beat.

Done since the last edition of this list: passive maker exits + the §4d stress
matrix (S-40-01 core), the deflated Sharpe over the full search (S-40-03,
§4e), and the queue-position fill scenarios (S-40-04 core, execution x4).

