# CATEGORY COVERAGE AUDIT & CATEGORY GATE FRAMEWORK — 2026-12-29T02:45:34+00:00

Session `sh_b5c12721` · spec `catgate_v1__shb5c12721` · spec SHA-256 `5a71cb70fe8d91826ef91b174508f743c62e3b41fc12094fc5d219ff2460b63f`

Read-only analysis of `data/savehumanity.db`. P&L is **mark-to-market** from recorded ticks (the DB has 0 settlements / 0 market_resolutions), not verified settlement ROI.

## 1. Coverage & liquidity by category (re-derived with `config.categorize_series`)

| Category | Markets | Series | Two-sided | Active (vol/OI) | Synthetic | Tickers w/ ticks | Tick rows | Jump moves ≥0.10 | News verified / failed | Median snapshot spread | Sufficiency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| NBA | 13107 | 52 | 834 | 526 | 6 | 2970 | 8047 | 2949 | 2617 / 332 | 0.020 | ENOUGH_RAW_JUMPS |
| NFL | 5529 | 63 | 444 | 201 | 1 | 835 | 1890 | 373 | 293 / 80 | 0.090 | ENOUGH_RAW_JUMPS |
| Crypto | 3822 | 26 | 1 | 0 | 0 | 63 | 64 | 0 | 0 / 0 | 0.920 | PRICE_HISTORY_NO_JUMPS |
| Multivariate (MVE) | 1959 | 3 | 0 | 1545 | 0 | 1546 | 1546 | 0 | 0 / 0 | — | PRICE_HISTORY_NO_JUMPS |
| Esports | 1525 | 9 | 23 | 12 | 0 | 1156 | 1949 | 634 | 629 / 5 | 0.510 | ENOUGH_RAW_JUMPS |
| Soccer | 1339 | 94 | 18 | 19 | 0 | 454 | 488 | 50 | 50 / 0 | 0.055 | ENOUGH_RAW_JUMPS |
| Other | 951 | 69 | 64 | 44 | 0 | 67 | 69 | 1 | 1 / 0 | 0.400 | EXPLORATORY_ONLY |
| NHL | 775 | 20 | 0 | 0 | 0 | 27 | 27 | 0 | 0 / 0 | — | PRICE_HISTORY_NO_JUMPS |
| Intl Basketball | 745 | 34 | 5 | 0 | 0 | 411 | 743 | 113 | 113 / 0 | 0.820 | ENOUGH_RAW_JUMPS |
| NCAA Men's Basketball | 664 | 6 | 7 | 13 | 1 | 40 | 85 | 7 | 7 / 0 | 0.010 | EXPLORATORY_ONLY |
| NCAA Football | 633 | 28 | 17 | 39 | 0 | 81 | 238 | 76 | 76 / 0 | 0.010 | ENOUGH_RAW_JUMPS |
| NCAA Women's Basketball | 631 | 4 | 0 | 1 | 0 | 4 | 4 | 0 | 0 / 0 | — | PRICE_HISTORY_NO_JUMPS |
| Weather | 607 | 87 | 35 | 35 | 0 | 37 | 77 | 0 | 0 / 0 | 0.040 | PRICE_HISTORY_NO_JUMPS |
| Commodities | 315 | 53 | 9 | 8 | 0 | 66 | 93 | 0 | 0 / 0 | 0.010 | PRICE_HISTORY_NO_JUMPS |
| Culture | 286 | 3 | 0 | 0 | 0 | 3 | 4 | 1 | 1 / 0 | — | EXPLORATORY_ONLY |
| Baseball | 133 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | — | NO_PRICE_HISTORY |
| Economics | 120 | 11 | 1 | 1 | 0 | 9 | 9 | 0 | 0 / 0 | 0.670 | PRICE_HISTORY_NO_JUMPS |
| Intl Hockey | 96 | 5 | 0 | 0 | 0 | 6 | 6 | 6 | 6 / 0 | — | EXPLORATORY_ONLY |
| Tennis | 80 | 6 | 0 | 17 | 0 | 63 | 80 | 18 | 18 / 0 | — | EXPLORATORY_ONLY |
| Cricket | 54 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | — | NO_PRICE_HISTORY |
| Politics | 47 | 8 | 6 | 7 | 0 | 18 | 18 | 2 | 2 / 0 | 0.955 | EXPLORATORY_ONLY |
| Mentions | 29 | 3 | 6 | 2 | 0 | 7 | 8 | 4 | 4 / 0 | 0.890 | EXPLORATORY_ONLY |
| Perps/Futures | 16 | 1 | 1 | 16 | 0 | 14 | 27 | 8 | 8 / 0 | 0.470 | EXPLORATORY_ONLY |
| Tech/Science | 9 | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 0 / 0 | — | PRICE_HISTORY_NO_JUMPS |

## 2. Stored `markets.category` vs recomputed category

The stored column is stale. Rows stored as `Other` are re-mapped to real categories below.

| Stored | Recomputed → count |
|---|---|
| NBA | NBA 13107 |
| Other | Crypto 3467, Multivariate (MVE) 1959, Soccer 1288, Esports 1254, Other 951, Intl Basketball 700, Weather 487, NHL 353, Commodities 315, Culture 283, Economics 120, Tennis 80, Baseball 70, Politics 47, Intl Hockey 46, Cricket 36, Mentions 21, Perps/Futures 14, Tech/Science 9 |
| NFL | NFL 5529 |
| NCAA Men's Basketball | NCAA Men's Basketball 664 |
| NCAA Football | NCAA Football 633 |
| NCAA Women's Basketball | NCAA Women's Basketball 631 |
| NHL | NHL 422 |
| Crypto | Crypto 355 |
| Esports | Esports 271 |
| Weather | Weather 120 |
| Baseball | Baseball 63 |
| Soccer | Soccer 51 |
| Intl Hockey | Intl Hockey 50 |
| Intl Basketball | Intl Basketball 45 |
| Cricket | Cricket 18 |
| Mentions | Mentions 8 |
| Culture | Culture 3 |
| Perps/Futures | Perps/Futures 2 |

## 3. Frozen gate framework — marginal gate pass rates (full universe, diagnostic only)

Eligible jump records (|move|≥0.10): **4242**

| Gate | Passed | Of | Pass rate |
|---|---:|---:|---:|
| G1_real_source | 3024 | 3024 | 1.000 |
| G2_active_market | 833 | 3024 | 0.275 |
| G3_two_sided_tight | 761 | 3024 | 0.252 |
| G4_entry_band | 2820 | 3024 | 0.933 |
| G5_clean_jump | 0 | 3024 | 0.000 |
| G6_subsequent_tick | 3024 | 3024 | 1.000 |
| G7_time_to_close_ge_1h | 3020 | 3024 | 0.999 |
| G8_news_verified | 2684 | 3024 | 0.888 |
| G9_isolated_move | 1961 | 3024 | 0.648 |
| G10_strong_move | 2830 | 3024 | 0.936 |

## 4. Gate-count sweep per category (final-tick MTM, 1 unit)

Primary spec `catgate_v1__shb5c12721`: k = 0..10 cumulative. Post-hoc variant `exploratory_waive_G5` is shown beneath each category where n>0.

Columns: n = moves passing all first k gates; FADE / FOLLOW mean delta per unit, win rate, t-stat. `insuf` = n < 30.

### Esports (universe 461)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 461 | 137 | 0.008 | 0.751 | 3.32 | 2.37 | -0.008 | 0.026 | -3.32 | 0.016 / -0.015 |
| 1 | 461 | 137 | 0.008 | 0.751 | 3.32 | 2.37 | -0.008 | 0.026 | -3.32 | 0.016 / -0.015 |
| 2 | 7 insuf | 3 | 0.014 | 0.571 | 1.21 | — | -0.014 | 0.000 | -1.21 | 0.029 / -0.028 |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 461 | 0.008 | 0.751 | 3.32 | -0.008 | 0.026 | -3.32 |
| 1 | 461 | 0.008 | 0.751 | 3.32 | -0.008 | 0.026 | -3.32 |
| 2 | 7 | 0.014 | 0.571 | 1.21 | -0.014 | 0.000 | -1.21 |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 377 | 0.004 | 0.721 | -0.004 | 0.011 |
| development | 2 | 5 | 0.020 | 0.800 | -0.020 | 0.000 |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 84 | 0.024 | 0.881 | -0.024 | 0.095 |
| test | 2 | 2 | 0.000 | 0.000 | 0.000 | 0.000 |
| test | 4 | 0 | — | — | — | — |

### Intl Basketball (universe 33)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 33 | 6 | -0.004 | 0.970 | -0.31 | — | 0.004 | 0.030 | 0.31 | -0.007 / 0.007 |
| 1 | 33 | 6 | -0.004 | 0.970 | -0.31 | — | 0.004 | 0.030 | 0.31 | -0.007 / 0.007 |
| 2 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 33 | -0.004 | 0.970 | -0.31 | 0.004 | 0.030 | 0.31 |
| 1 | 33 | -0.004 | 0.970 | -0.31 | 0.004 | 0.030 | 0.31 |
| 2 | 0 | — | — | — | — | — | — |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 31 | 0.005 | 1.000 | -0.005 | 0.000 |
| development | 2 | 0 | — | — | — | — |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 2 | -0.138 | 0.500 | 0.138 | 0.500 |
| test | 2 | 0 | — | — | — | — |
| test | 4 | 0 | — | — | — | — |

### Mentions (universe 1)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 1 insuf | 1 | -0.010 | 0.000 | — | — | 0.010 | 1.000 | — | -0.023 / 0.018 |
| 1 | 1 insuf | 1 | -0.010 | 0.000 | — | — | 0.010 | 1.000 | — | -0.023 / 0.018 |
| 2 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | -0.010 | 0.000 | — | 0.010 | 1.000 | — |
| 1 | 1 | -0.010 | 0.000 | — | 0.010 | 1.000 | — |
| 2 | 0 | — | — | — | — | — | — |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 0 | — | — | — | — |
| development | 2 | 0 | — | — | — | — |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 1 | -0.010 | 0.000 | 0.010 | 1.000 |
| test | 2 | 0 | — | — | — | — |
| test | 4 | 0 | — | — | — | — |

### NBA (universe 2107)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 2107 | 132 | 0.041 | 0.572 | 11.20 | 5.37 | -0.041 | 0.262 | -11.20 | 0.088 / -0.077 |
| 1 | 2107 | 132 | 0.041 | 0.572 | 11.20 | 5.37 | -0.041 | 0.262 | -11.20 | 0.088 / -0.077 |
| 2 | 568 | 45 | 0.054 | 0.505 | 6.32 | 3.10 | -0.054 | 0.421 | -6.32 | 0.122 / -0.096 |
| 3 | 388 | 28 | 0.003 | 0.436 | 0.76 | 0.30 | -0.003 | 0.477 | -0.76 | 0.006 / -0.006 |
| 4 | 352 | 28 | 0.005 | 0.469 | 1.05 | 0.46 | -0.005 | 0.443 | -1.05 | 0.008 / -0.011 |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2107 | 0.041 | 0.572 | 11.20 | -0.041 | 0.262 | -11.20 |
| 1 | 2107 | 0.041 | 0.572 | 11.20 | -0.041 | 0.262 | -11.20 |
| 2 | 568 | 0.054 | 0.505 | 6.32 | -0.054 | 0.421 | -6.32 |
| 3 | 388 | 0.003 | 0.436 | 0.76 | -0.003 | 0.477 | -0.76 |
| 4 | 352 | 0.005 | 0.469 | 1.05 | -0.005 | 0.443 | -1.05 |
| 5 | 352 | 0.005 | 0.469 | 1.05 | -0.005 | 0.443 | -1.05 |
| 6 | 352 | 0.005 | 0.469 | 1.05 | -0.005 | 0.443 | -1.05 |
| 7 | 236 | 0.004 | 0.403 | 0.60 | -0.004 | 0.534 | -0.60 |
| 8 | 118 | 0.012 | 0.381 | 1.20 | -0.012 | 0.585 | -1.20 |
| 9 | 94 | 0.001 | 0.372 | 0.18 | -0.001 | 0.585 | -0.18 |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 698 | 0.031 | 0.682 | -0.031 | 0.248 |
| development | 2 | 220 | 0.085 | 0.545 | -0.085 | 0.400 |
| development | 4 | 105 | 0.016 | 0.438 | -0.016 | 0.514 |
| test | 0 | 1409 | 0.046 | 0.517 | -0.046 | 0.268 |
| test | 2 | 348 | 0.034 | 0.480 | -0.034 | 0.434 |
| test | 4 | 247 | -0.000 | 0.482 | 0.000 | 0.413 |

### NCAA Football (universe 75)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 75 | 11 | 0.012 | 0.493 | 1.88 | 1.53 | -0.012 | 0.040 | -1.88 | 0.025 / -0.023 |
| 1 | 75 | 11 | 0.012 | 0.493 | 1.88 | 1.53 | -0.012 | 0.040 | -1.88 | 0.025 / -0.023 |
| 2 | 9 insuf | 5 | 0.073 | 0.333 | 1.47 | — | -0.073 | 0.222 | -1.47 | 0.217 / -0.110 |
| 3 | 6 insuf | 4 | 0.048 | 0.333 | 0.96 | — | -0.048 | 0.333 | -0.96 | 0.140 / -0.074 |
| 4 | 6 insuf | 4 | 0.048 | 0.333 | 0.96 | — | -0.048 | 0.333 | -0.96 | 0.140 / -0.074 |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 75 | 0.012 | 0.493 | 1.88 | -0.012 | 0.040 | -1.88 |
| 1 | 75 | 0.012 | 0.493 | 1.88 | -0.012 | 0.040 | -1.88 |
| 2 | 9 | 0.073 | 0.333 | 1.47 | -0.073 | 0.222 | -1.47 |
| 3 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 4 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 5 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 6 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 7 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 8 | 6 | 0.048 | 0.333 | 0.96 | -0.048 | 0.333 | -0.96 |
| 9 | 5 | 0.056 | 0.200 | 0.92 | -0.056 | 0.400 | -0.92 |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 70 | 0.013 | 0.514 | -0.013 | 0.014 |
| development | 2 | 4 | 0.166 | 0.500 | -0.166 | 0.000 |
| development | 4 | 1 | 0.300 | 1.000 | -0.300 | 0.000 |
| test | 0 | 5 | -0.002 | 0.200 | 0.002 | 0.400 |
| test | 2 | 5 | -0.002 | 0.200 | 0.002 | 0.400 |
| test | 4 | 5 | -0.002 | 0.200 | 0.002 | 0.400 |

### NFL (universe 297)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 297 | 28 | 0.088 | 0.657 | 8.40 | 3.53 | -0.088 | 0.219 | -8.40 | 0.233 / -0.140 |
| 1 | 297 | 28 | 0.088 | 0.657 | 8.40 | 3.53 | -0.088 | 0.219 | -8.40 | 0.233 / -0.140 |
| 2 | 222 | 15 | 0.108 | 0.671 | 8.16 | 4.21 | -0.108 | 0.279 | -8.16 | 0.309 / -0.167 |
| 3 | 26 insuf | 5 | 0.030 | 0.500 | 1.90 | — | -0.030 | 0.423 | -1.90 | 0.109 / -0.042 |
| 4 | 21 insuf | 5 | 0.040 | 0.571 | 2.12 | — | -0.040 | 0.429 | -2.12 | 0.122 / -0.061 |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 297 | 0.088 | 0.657 | 8.40 | -0.088 | 0.219 | -8.40 |
| 1 | 297 | 0.088 | 0.657 | 8.40 | -0.088 | 0.219 | -8.40 |
| 2 | 222 | 0.108 | 0.671 | 8.16 | -0.108 | 0.279 | -8.16 |
| 3 | 26 | 0.030 | 0.500 | 1.90 | -0.030 | 0.423 | -1.90 |
| 4 | 21 | 0.040 | 0.571 | 2.12 | -0.040 | 0.429 | -2.12 |
| 5 | 21 | 0.040 | 0.571 | 2.12 | -0.040 | 0.429 | -2.12 |
| 6 | 21 | 0.040 | 0.571 | 2.12 | -0.040 | 0.429 | -2.12 |
| 7 | 13 | 0.001 | 0.385 | 0.11 | -0.001 | 0.615 | -0.11 |
| 8 | 9 | 0.007 | 0.556 | 0.46 | -0.007 | 0.444 | -0.46 |
| 9 | 3 | 0.022 | 1.000 | 6.50 | -0.022 | 0.000 | -6.50 |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 292 | 0.086 | 0.654 | -0.086 | 0.219 |
| development | 2 | 218 | 0.106 | 0.670 | -0.106 | 0.280 |
| development | 4 | 19 | 0.045 | 0.579 | -0.045 | 0.421 |
| test | 0 | 5 | 0.198 | 0.800 | -0.198 | 0.200 |
| test | 2 | 4 | 0.246 | 0.750 | -0.246 | 0.250 |
| test | 4 | 2 | -0.003 | 0.500 | 0.003 | 0.500 |

### Other (universe 1)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 1 insuf | 1 | 0.000 | 0.000 | — | — | 0.000 | 0.000 | — | 0.000 / 0.000 |
| 1 | 1 insuf | 1 | 0.000 | 0.000 | — | — | 0.000 | 0.000 | — | 0.000 / 0.000 |
| 2 | 1 insuf | 1 | 0.000 | 0.000 | — | — | 0.000 | 0.000 | — | 0.000 / 0.000 |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 0.000 | 0.000 | — | 0.000 | 0.000 | — |
| 1 | 1 | 0.000 | 0.000 | — | 0.000 | 0.000 | — |
| 2 | 1 | 0.000 | 0.000 | — | 0.000 | 0.000 | — |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 1 | 0.000 | 0.000 | 0.000 | 0.000 |
| development | 2 | 1 | 0.000 | 0.000 | 0.000 | 0.000 |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 0 | — | — | — | — |
| test | 2 | 0 | — | — | — | — |
| test | 4 | 0 | — | — | — | — |

### Perps/Futures (universe 3)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 3 insuf | 3 | 0.208 | 1.000 | 1.70 | — | -0.208 | 0.000 | -1.70 | 0.451 / -0.387 |
| 1 | 3 insuf | 3 | 0.208 | 1.000 | 1.70 | — | -0.208 | 0.000 | -1.70 | 0.451 / -0.387 |
| 2 | 3 insuf | 3 | 0.208 | 1.000 | 1.70 | — | -0.208 | 0.000 | -1.70 | 0.451 / -0.387 |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3 | 0.208 | 1.000 | 1.70 | -0.208 | 0.000 | -1.70 |
| 1 | 3 | 0.208 | 1.000 | 1.70 | -0.208 | 0.000 | -1.70 |
| 2 | 3 | 0.208 | 1.000 | 1.70 | -0.208 | 0.000 | -1.70 |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 2 | 0.095 | 1.000 | -0.095 | 0.000 |
| development | 2 | 2 | 0.095 | 1.000 | -0.095 | 0.000 |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 1 | 0.435 | 1.000 | -0.435 | 0.000 |
| test | 2 | 1 | 0.435 | 1.000 | -0.435 | 0.000 |
| test | 4 | 0 | — | — | — | — |

### Politics (universe 2)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 2 insuf | 1 | 0.003 | 0.500 | 1.00 | — | -0.003 | 0.000 | -1.00 | 0.005 / -0.005 |
| 1 | 2 insuf | 1 | 0.003 | 0.500 | 1.00 | — | -0.003 | 0.000 | -1.00 | 0.005 / -0.005 |
| 2 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2 | 0.003 | 0.500 | 1.00 | -0.003 | 0.000 | -1.00 |
| 1 | 2 | 0.003 | 0.500 | 1.00 | -0.003 | 0.000 | -1.00 |
| 2 | 0 | — | — | — | — | — | — |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 2 | 0.003 | 0.500 | -0.003 | 0.000 |
| development | 2 | 0 | — | — | — | — |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 0 | — | — | — | — |
| test | 2 | 0 | — | — | — | — |
| test | 4 | 0 | — | — | — | — |

### Soccer (universe 27)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 27 insuf | 8 | 0.017 | 0.444 | 0.65 | — | -0.017 | 0.444 | -0.65 | 0.027 / -0.048 |
| 1 | 27 insuf | 8 | 0.017 | 0.444 | 0.65 | — | -0.017 | 0.444 | -0.65 | 0.027 / -0.048 |
| 2 | 23 insuf | 6 | 0.019 | 0.348 | 0.60 | — | -0.019 | 0.522 | -0.60 | 0.029 / -0.054 |
| 3 | 7 insuf | 2 | 0.005 | 0.714 | 3.24 | — | -0.005 | 0.000 | -3.24 | 0.008 / -0.014 |
| 4 | 7 insuf | 2 | 0.005 | 0.714 | 3.24 | — | -0.005 | 0.000 | -3.24 | 0.008 / -0.014 |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27 | 0.017 | 0.444 | 0.65 | -0.017 | 0.444 | -0.65 |
| 1 | 27 | 0.017 | 0.444 | 0.65 | -0.017 | 0.444 | -0.65 |
| 2 | 23 | 0.019 | 0.348 | 0.60 | -0.019 | 0.522 | -0.60 |
| 3 | 7 | 0.005 | 0.714 | 3.24 | -0.005 | 0.000 | -3.24 |
| 4 | 7 | 0.005 | 0.714 | 3.24 | -0.005 | 0.000 | -3.24 |
| 5 | 7 | 0.005 | 0.714 | 3.24 | -0.005 | 0.000 | -3.24 |
| 6 | 7 | 0.005 | 0.714 | 3.24 | -0.005 | 0.000 | -3.24 |
| 7 | 7 | 0.005 | 0.714 | 3.24 | -0.005 | 0.000 | -3.24 |
| 8 | 4 | 0.004 | 0.750 | 3.00 | -0.004 | 0.000 | -3.00 |
| 9 | 4 | 0.004 | 0.750 | 3.00 | -0.004 | 0.000 | -3.00 |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 22 | -0.002 | 0.364 | 0.002 | 0.500 |
| development | 2 | 19 | -0.003 | 0.263 | 0.003 | 0.579 |
| development | 4 | 7 | 0.005 | 0.714 | -0.005 | 0.000 |
| test | 0 | 5 | 0.100 | 0.800 | -0.100 | 0.200 |
| test | 2 | 4 | 0.124 | 0.750 | -0.124 | 0.250 |
| test | 4 | 0 | — | — | — | — |

### Tennis (universe 17)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 17 insuf | 4 | 0.003 | 0.529 | 3.92 | — | -0.003 | 0.000 | -3.92 | 0.006 / -0.006 |
| 1 | 17 insuf | 4 | 0.003 | 0.529 | 3.92 | — | -0.003 | 0.000 | -3.92 | 0.006 / -0.006 |
| 2 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 3 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 4 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 17 | 0.003 | 0.529 | 3.92 | -0.003 | 0.000 | -3.92 |
| 1 | 17 | 0.003 | 0.529 | 3.92 | -0.003 | 0.000 | -3.92 |
| 2 | 0 | — | — | — | — | — | — |
| 3 | 0 | — | — | — | — | — | — |
| 4 | 0 | — | — | — | — | — | — |
| 5 | 0 | — | — | — | — | — | — |
| 6 | 0 | — | — | — | — | — | — |
| 7 | 0 | — | — | — | — | — | — |
| 8 | 0 | — | — | — | — | — | — |
| 9 | 0 | — | — | — | — | — | — |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 17 | 0.003 | 0.529 | -0.003 | 0.000 |
| development | 2 | 0 | — | — | — | — |
| development | 4 | 0 | — | — | — | — |
| test | 0 | 0 | — | — | — | — |
| test | 2 | 0 | — | — | — | — |
| test | 4 | 0 | — | — | — | — |

### ALL (universe 3024)

| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 3024 | 332 | 0.039 | 0.608 | 13.84 | 6.63 | -0.039 | 0.213 | -13.84 | 0.084 / -0.073 |
| 1 | 3024 | 332 | 0.039 | 0.608 | 13.84 | 6.63 | -0.039 | 0.213 | -13.84 | 0.084 / -0.073 |
| 2 | 833 | 78 | 0.068 | 0.545 | 9.77 | 5.10 | -0.068 | 0.378 | -9.77 | 0.160 / -0.117 |
| 3 | 427 | 39 | 0.005 | 0.443 | 1.39 | 1.69 | -0.005 | 0.464 | -1.39 | 0.011 / -0.011 |
| 4 | 386 | 39 | 0.007 | 0.477 | 1.70 | 1.82 | -0.007 | 0.433 | -1.70 | 0.014 / -0.016 |
| 5 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 6 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 7 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 8 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 9 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |
| 10 | 0 insuf | 0 | — | — | — | — | — | — | — | — / — |

Post-hoc variant `exploratory_waive_G5` (exploratory, NOT the primary spec):

| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3024 | 0.039 | 0.608 | 13.84 | -0.039 | 0.213 | -13.84 |
| 1 | 3024 | 0.039 | 0.608 | 13.84 | -0.039 | 0.213 | -13.84 |
| 2 | 833 | 0.068 | 0.545 | 9.77 | -0.068 | 0.378 | -9.77 |
| 3 | 427 | 0.005 | 0.443 | 1.39 | -0.005 | 0.464 | -1.39 |
| 4 | 386 | 0.007 | 0.477 | 1.70 | -0.007 | 0.433 | -1.70 |
| 5 | 386 | 0.007 | 0.477 | 1.70 | -0.007 | 0.433 | -1.70 |
| 6 | 386 | 0.007 | 0.477 | 1.70 | -0.007 | 0.433 | -1.70 |
| 7 | 262 | 0.005 | 0.408 | 0.79 | -0.005 | 0.519 | -0.79 |
| 8 | 137 | 0.013 | 0.401 | 1.46 | -0.013 | 0.547 | -1.46 |
| 9 | 106 | 0.005 | 0.396 | 0.62 | -0.005 | 0.538 | -0.62 |

Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.

| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |
|---|---:|---:|---:|---:|---:|---:|
| development | 0 | 1512 | 0.033 | 0.679 | -0.033 | 0.167 |
| development | 2 | 469 | 0.091 | 0.595 | -0.091 | 0.341 |
| development | 4 | 132 | 0.022 | 0.477 | -0.022 | 0.470 |
| test | 0 | 1512 | 0.045 | 0.538 | -0.045 | 0.259 |
| test | 2 | 364 | 0.038 | 0.481 | -0.038 | 0.426 |
| test | 4 | 254 | -0.000 | 0.476 | 0.000 | 0.413 |

## 5. Reading the results

* Categories with fewer than 30 gated jumps are exploratory only and cannot support an ROI claim.
* FADE and FOLLOW are mirror images under MTM (FOLLOW delta = −FADE delta), so their mean deltas are exact negatives; ROI differs only through cost basis. The sign of one arm is the whole result.
* t-stats assume independent jumps. Many jumps share an event (one game, one prop slate), so the event-clustered t-stat is the more conservative significance measure; use it, not the naive one, for claims.
* MTM deltas are not settlement P&L. A positive FADE result here means prices reverted by the last recorded tick; it does not prove a settled YES/NO return.
* The same DB was used to design the earlier replay (`time_price_replay__shb5c12721`), so this is in-sample. The chronological split is the only held-out check available until new ticks accrue.

