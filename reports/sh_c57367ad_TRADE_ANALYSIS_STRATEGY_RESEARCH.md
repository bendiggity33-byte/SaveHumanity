# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2026-12-27T07:39:45Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 240284 rows, 7825 tickers, 13053 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 32658; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 40, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 124 | 0 | None | -1.1348 | -0.0157 |
| Cricket | 24 | 0 | None | -0.1508 | -0.0125 |
| Crypto | 750 | 0 | None | -6.2816 | -0.014 |
| Economics | 8 | 0 | None | -0.1008 | -0.0403 |
| Elections/Politics | 316 | 0 | None | -3.0028 | -0.0371 |
| Finance | 148 | 0 | None | -2.0308 | -0.0242 |
| Intl Basketball | 56 | 0 | None | -0.7796 | -0.0226 |
| Mentions | 8 | 0 | None | -0.092 | -0.0146 |
| NBA | 22360 | 0 | None | -303.996 | -0.0296 |
| NCAA Football | 96 | 0 | None | -1.3644 | -0.0362 |
| NFL | 7340 | 0 | None | -86.5484 | -0.035 |
| Other | 564 | 0 | None | -6.8236 | -0.0274 |
| Perps/Futures | 8 | 0 | None | -0.0816 | -0.0125 |
| Soccer | 416 | 0 | None | -4.456 | -0.0317 |
| Tennis | 24 | 0 | None | -0.23 | -0.0201 |
| Weather | 416 | 0 | None | -3.1146 | -0.0128 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 8145 | 0 | None | -0.1461 | -1189.7349 | -0.3365 |
| sharp_momentum_h5 | 8145 | 0 | None | -0.1597 | -1300.4909 | -0.3678 |
| sharp_momentum_h5_quoted | 39 | 0 | None | -0.0978 | -3.8141 | -0.3163 |
| sharp_reversion_h20 | 8145 | 0 | None | 0.1203 | 980.0351 | 0.2772 |
| sharp_reversion_h5 | 8145 | 0 | None | 0.1339 | 1090.7911 | 0.3085 |
| sharp_reversion_h5_quoted | 39 | 0 | None | 0.0776 | 3.0259 | 0.2509 |

## Every sports-simulation evaluation (entry reasoning + gates)
### KXNRA-SEED-AUREMP-AUR — Empire Statesmen @ Aurora Aces (scheduled)
- Side: **Aurora Aces** at $0.60 (60¢) · A=0.532 B=0.513 · **disagreement 0.019 (headline)** · tier None (0.0u) · EV/contract $-0.1040 · Kelly cross-check 0.000 (never sizes)
- Decision: **NO_TRADE** — 7/10 gates passed (70% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04 did not pass.
- Reasoning: Estimator A=0.532 vs Estimator B=0.513; HEADLINE disagreement=0.019 -> None tier (0.0 unit(s), 1-unit ladder). Model edge -0.087 vs ask $0.60 (60¢); EV/contract $-0.1040. HCA pinned at 0.0 pts from measured home-win rate 50.0%. Injury swing 0.081. 7/10 gates passed (70% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04 did not pass.

### KXNRA-SEED-HARLAK-HAR — Lakeside Otters @ Harbor City Tides (scheduled)
- Side: **Harbor City Tides** at $0.49 (49¢) · A=0.434 B=0.688 · **disagreement 0.254 (headline)** · tier Low (0.25u) · EV/contract $+0.1806 · Kelly cross-check 0.388 (never sizes)
- Decision: **NO_TRADE** — 8/10 gates passed (80% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G05 did not pass.
- Reasoning: Estimator A=0.434 vs Estimator B=0.688; HEADLINE disagreement=0.254 -> Low tier (0.25 unit(s), 1-unit ladder). Model edge +0.198 vs ask $0.49 (49¢); EV/contract $+0.1806. HCA pinned at 0.0 pts from measured home-win rate 50.0%. Injury swing 0.000. 8/10 gates passed (80% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G05 did not pass.

### KXNFL-SEED-MTNSUM-MTN — Summit Peaks @ Mountain Lions (scheduled)
- Side: **Mountain Lions** at $0.63 (63¢) · A=0.678 B=0.301 · **disagreement 0.377 (headline)** · tier None (0.0u) · EV/contract $-0.3452 · Kelly cross-check 0.000 (never sizes)
- Decision: **NO_TRADE** — 6/10 gates passed (60% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04, G05 did not pass.
- Reasoning: Estimator A=0.678 vs Estimator B=0.301; HEADLINE disagreement=0.377 -> None tier (0.0 unit(s), 1-unit ladder). Model edge -0.329 vs ask $0.63 (63¢); EV/contract $-0.3452. HCA pinned at 2.7 pts from measured home-win rate 58.0%. Injury swing 0.000. 6/10 gates passed (60% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04, G05 did not pass.

### KXNCAAM-SEED-GLKPA — Pacific Current @ Great Lakes Whitecaps (scheduled)
- Side: **Great Lakes Whitecaps** at $0.68 (68¢) · A=0.729 B=0.660 · **disagreement 0.070 (headline)** · tier None (0.0u) · EV/contract $-0.0353 · Kelly cross-check 0.000 (never sizes)
- Decision: **NO_TRADE** — 7/10 gates passed (70% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04 did not pass.
- Reasoning: Estimator A=0.729 vs Estimator B=0.660; HEADLINE disagreement=0.069 -> None tier (0.0 unit(s), 1-unit ladder). Model edge -0.020 vs ask $0.68 (68¢); EV/contract $-0.0353. HCA pinned at 2.2 pts from measured home-win rate 58.0%. Injury swing 0.000. 7/10 gates passed (70% of ten; need >=8). Hard gates G02+G10 BLOCKED. Not taken: G02, G03, G04 did not pass.

## Research-replay trades on the real demo price archive (sample)
Walk-forward, no lookahead: enter at the post-jump observation, exit mark-to-market 5 observations later. These are REPLAYS for signal selection, never presented as placed demo orders.

> **Data-quality caveat (found in-run):** many raw >=$0.10 jumps in the archive are midquote resets to exactly $0.50 with no two-sided quote. The `*_quoted` strategy variants (entry requires a real ask/bid with spread <= $0.10) were implemented as the remedy and ranked alongside the raw variants — compare them before trusting either. Headline result of run 1: raw momentum loses heavily (mean PnL/contract < 0) while raw reversion profits; whether that survives the quote filter is the out-of-sample question.
| Strategy | Ticker | Side | Entry | Exit | PnL/contract | Reasoning |
|---|---|---|---|---|---|---|
| sharp_momentum_h5 | KXBTC-26DEC2617-B50125 | NO | $0.04 (4¢) | $0.05 (5¢) | $-0.0127 | Momentum entry after -0.96 jump to $0.04 (4¢); exit after 2 obs at $0.05 (5¢); PnL/contract $-0.0127 net of fee approx. |
| sharp_momentum_h5 | KXBTC-26DEC2617-B49625 | NO | $0.09 (9¢) | $0.17 (16¢) | $-0.0807 | Momentum entry after -0.91 jump to $0.09 (9¢); exit after 3 obs at $0.17 (16¢); PnL/contract $-0.0807 net of fee approx. |
| sharp_momentum_h5 | KXBTC-26DEC2617-B49375 | NO | $0.12 (12¢) | $0.23 (24¢) | $-0.1224 | Momentum entry after -0.88 jump to $0.12 (12¢); exit after 2 obs at $0.23 (24¢); PnL/contract $-0.1224 net of fee approx. |
| sharp_momentum_h5 | KXBTC-26DEC2617-B49125 | NO | $0.14 (14¢) | $0.20 (20¢) | $-0.0684 | Momentum entry after -0.86 jump to $0.14 (14¢); exit after 3 obs at $0.20 (20¢); PnL/contract $-0.0684 net of fee approx. |
| sharp_momentum_h5 | KXBTC-26DEC2617-B48875 | NO | $0.15 (15¢) | $0.11 (11¢) | $+0.0361 | Momentum entry after -0.85 jump to $0.15 (15¢); exit after 2 obs at $0.11 (11¢); PnL/contract $+0.0361 net of fee approx. |
| sharp_momentum_h5 | KXBTC-26DEC2617-B47875 | NO | $0.04 (4¢) | $0.04 (4¢) | $+0.0023 | Momentum entry after -0.96 jump to $0.04 (4¢); exit after 2 obs at $0.04 (4¢); PnL/contract $+0.0023 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T51 | YES | $0.93 (93¢) | $0.93 (93¢) | $-0.0046 | Momentum entry after +0.80 jump to $0.93 (93¢); exit after 4 obs at $0.93 (93¢); PnL/contract $-0.0046 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T51 | NO | $0.09 (9¢) | $0.93 (93¢) | $-0.8457 | Momentum entry after -0.84 jump to $0.09 (9¢); exit after 3 obs at $0.93 (93¢); PnL/contract $-0.8457 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T51 | YES | $0.92 (92¢) | $0.93 (93¢) | $+0.0048 | Momentum entry after +0.83 jump to $0.92 (92¢); exit after 1 obs at $0.93 (93¢); PnL/contract $+0.0048 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | NO | $0.15 (15¢) | $1.00 (100¢) | $-0.8589 | Momentum entry after -0.19 jump to $0.15 (15¢); exit after 5 obs at $1.00 (100¢); PnL/contract $-0.8589 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | YES | $0.48 (48¢) | $0.29 (29¢) | $-0.2075 | Momentum entry after +0.28 jump to $0.48 (48¢); exit after 5 obs at $0.29 (29¢); PnL/contract $-0.2075 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | YES | $1.00 (100¢) | $0.20 (20¢) | $-0.8000 | Momentum entry after +0.52 jump to $1.00 (100¢); exit after 5 obs at $0.20 (20¢); PnL/contract $-0.8000 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | NO | $0.12 (12¢) | $0.20 (20¢) | $-0.0874 | Momentum entry after -0.88 jump to $0.12 (12¢); exit after 3 obs at $0.20 (20¢); PnL/contract $-0.0874 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | YES | $0.47 (47¢) | $0.20 (20¢) | $-0.2874 | Momentum entry after +0.35 jump to $0.47 (47¢); exit after 2 obs at $0.20 (20¢); PnL/contract $-0.2874 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-T44 | NO | $0.29 (29¢) | $0.20 (20¢) | $+0.0756 | Momentum entry after -0.18 jump to $0.29 (29¢); exit after 1 obs at $0.20 (20¢); PnL/contract $+0.0756 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B50.5 | YES | $0.19 (19¢) | $0.02 (2¢) | $-0.1808 | Momentum entry after +0.14 jump to $0.19 (19¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.1808 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B50.5 | YES | $1.00 (100¢) | $1.00 (100¢) | $+0.0000 | Momentum entry after +0.81 jump to $1.00 (100¢); exit after 4 obs at $1.00 (100¢); PnL/contract $+0.0000 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B50.5 | NO | $0.02 (2¢) | $1.00 (100¢) | $-0.9814 | Momentum entry after -0.98 jump to $0.02 (2¢); exit after 3 obs at $1.00 (100¢); PnL/contract $-0.9814 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B50.5 | YES | $1.00 (100¢) | $1.00 (100¢) | $+0.0000 | Momentum entry after +0.98 jump to $1.00 (100¢); exit after 1 obs at $1.00 (100¢); PnL/contract $+0.0000 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B48.5 | NO | $0.11 (11¢) | $0.13 (13¢) | $-0.0269 | Momentum entry after -0.17 jump to $0.11 (11¢); exit after 4 obs at $0.13 (13¢); PnL/contract $-0.0269 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B46.5 | YES | $0.73 (73¢) | $0.76 (76¢) | $+0.0162 | Momentum entry after +0.20 jump to $0.73 (73¢); exit after 3 obs at $0.76 (76¢); PnL/contract $+0.0162 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B44.5 | YES | $0.92 (92¢) | $0.24 (24¢) | $-0.6852 | Momentum entry after +0.71 jump to $0.92 (92¢); exit after 5 obs at $0.24 (24¢); PnL/contract $-0.6852 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC26-B44.5 | NO | $0.24 (24¢) | $0.24 (24¢) | $-0.0128 | Momentum entry after -0.68 jump to $0.24 (24¢); exit after 5 obs at $0.24 (24¢); PnL/contract $-0.0128 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-T58 | YES | $0.50 (50¢) | $0.01 (0¢) | $-0.5125 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 3 obs at $0.01 (0¢); PnL/contract $-0.5125 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-T58 | NO | $0.01 (0¢) | $0.01 (0¢) | $-0.0003 | Momentum entry after -0.49 jump to $0.01 (0¢); exit after 2 obs at $0.01 (0¢); PnL/contract $-0.0003 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-T51 | YES | $1.00 (100¢) | $1.00 (100¢) | $+0.0000 | Momentum entry after +0.94 jump to $1.00 (100¢); exit after 3 obs at $1.00 (100¢); PnL/contract $+0.0000 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-B53.5 | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5075 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5075 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-B53.5 | NO | $0.01 (0¢) | $0.01 (0¢) | $-0.0003 | Momentum entry after -0.49 jump to $0.01 (0¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.0003 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-B51.5 | YES | $0.99 (99¢) | $1.00 (100¢) | $+0.0093 | Momentum entry after +0.93 jump to $0.99 (99¢); exit after 4 obs at $1.00 (100¢); PnL/contract $+0.0093 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-B51.5 | NO | $0.50 (50¢) | $1.00 (100¢) | $-0.5175 | Momentum entry after -0.49 jump to $0.50 (50¢); exit after 3 obs at $1.00 (100¢); PnL/contract $-0.5175 net of fee approx. |
| sharp_momentum_h5 | KXHIGHNY-26DEC25-B51.5 | YES | $1.00 (100¢) | $1.00 (100¢) | $+0.0000 | Momentum entry after +0.50 jump to $1.00 (100¢); exit after 2 obs at $1.00 (100¢); PnL/contract $+0.0000 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-POR | YES | $0.50 (50¢) | $0.02 (2¢) | $-0.4975 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.4975 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-POR | NO | $0.02 (2¢) | $0.01 (1¢) | $+0.0086 | Momentum entry after -0.48 jump to $0.02 (2¢); exit after 5 obs at $0.01 (1¢); PnL/contract $+0.0086 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-OKC | YES | $0.50 (50¢) | $0.07 (6¢) | $-0.4525 | Momentum entry after +0.44 jump to $0.50 (50¢); exit after 5 obs at $0.07 (6¢); PnL/contract $-0.4525 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-OKC | NO | $0.07 (6¢) | $0.07 (7¢) | $-0.0093 | Momentum entry after -0.43 jump to $0.07 (6¢); exit after 5 obs at $0.07 (7¢); PnL/contract $-0.0093 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-NYK | YES | $0.50 (50¢) | $0.04 (4¢) | $-0.4725 | Momentum entry after +0.45 jump to $0.50 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4725 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-NYK | NO | $0.04 (4¢) | $0.05 (5¢) | $-0.0080 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.05 (5¢); PnL/contract $-0.0080 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-LAL | YES | $0.50 (50¢) | $0.06 (6¢) | $-0.4625 | Momentum entry after +0.45 jump to $0.50 (50¢); exit after 5 obs at $0.06 (6¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-LAL | NO | $0.06 (6¢) | $0.05 (5¢) | $+0.0014 | Momentum entry after -0.45 jump to $0.06 (6¢); exit after 5 obs at $0.05 (5¢); PnL/contract $+0.0014 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-HOU | YES | $0.49 (50¢) | $0.06 (6¢) | $-0.4525 | Momentum entry after +0.43 jump to $0.49 (50¢); exit after 5 obs at $0.06 (6¢); PnL/contract $-0.4525 net of fee approx. |

_…plus 32618 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 39 of 66 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 16 | 0.0057 | 0.0 |
| 0.1-0.2 | 1 | 0.19 | 0.0 |
| 0.2-0.3 | 1 | 0.27 | 0.0 |
| 0.3-0.4 | 1 | 0.38 | 1.0 |
| 0.6-0.7 | 1 | 0.62 | 0.0 |
| 0.7-0.8 | 1 | 0.73 | 1.0 |
| 0.8-0.9 | 1 | 0.815 | 1.0 |
| 0.9-1.0 | 17 | 0.9976 | 0.5882 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 96 | 2170 | 33 | 0.0205 | 2472.0 |
| Cricket | 8 | 225 | 6 | 0.0139 | 1.0 |
| Crypto | 312 | 9776 | 213 | 0.0568 | 3.0 |
| Economics | 49 | 560 | 3 | 0.01 | 1759.0 |
| Elections/Politics | 146 | 21301 | 80 | 0.0034 | 1.0 |
| Esports | 556 | 15670 | 0 | 0.0002 | 1.0 |
| Finance | 43 | 198 | 51 | 0.128 | 3.0 |
| Intl Basketball | 91 | 2011 | 18 | 0.0211 | 1.0 |
| Mentions | 5 | 171 | 3 | 0.0951 | 1.0 |
| Multivariate (MVE) | 39 | 75 | 1 | 0.0472 | 1.0 |
| NBA | 3085 | 50707 | 9574 | 0.07 | 1.0 |
| NCAA Football | 123 | 8003 | 26 | 0.0074 | 1.0 |
| NCAA Men's Basketball | 2 | 467 | 0 | 0.0052 | 1.0 |
| NFL | 2025 | 56728 | 2603 | 0.037 | 1.0 |
| NHL | 22 | 144 | 2 | 0.015 | 0.0 |
| Other | 406 | 38329 | 192 | 0.0273 | 1.0 |
| Perps/Futures | 9 | 79 | 2 | 0.0138 | 3.0 |
| Politics | 2 | 30 | 0 | 0.0 | 0.5 |
| Soccer | 449 | 16063 | 130 | 0.0104 | 1.0 |
| Tennis | 35 | 1013 | 7 | 0.0065 | 1.0 |
| Weather | 322 | 11787 | 109 | 0.043 | 2.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXRAIN-26DEC27-SGF | 15:56:34 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Springfield%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SGF) |
| KXRAIN-26DEC27-DEN | 15:56:34 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Denver%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-DEN) |
| KXHIGHNY-26DEC26-B50.5 | 14:59:09 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC26-B50.5) |
| KXHIGHNY-26DEC26-B50.5 | 15:56:34 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC26-B50.5) |
| KXRAIN-26DEC26-WPB | 16:24:27 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20West%20Palm%20Beach%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXRAIN-26DEC26-WPB) |
| KXBTC-26DEC2617-B47375 | 06:07:20 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47375) |
| KXRAIN-26DEC26-ORL | 14:59:09 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Orlando%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXRAIN-26DEC26-ORL) |
| KXECCOMPACT-30 | 15:26:26 | -0.98 | $0.99 (99¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXECCOMPACT-30) |
| KXRAIN-26DEC27-MCI | 15:56:34 | 0.975 | $0.03 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Kansas%20City%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-MCI) |
| KXBTC-26DEC2617-B47625 | 06:07:20 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47625) |
| KXRAIN-26DEC27-SFO | 15:56:34 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20San%20Francisco%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SFO) |
| KXRAIN-26DEC27-BOS | 15:56:34 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Boston%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-BOS) |
| KXBTC-26DEC2617-B50125 | 06:07:20 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B50125) |
| KXBTC-26DEC2617-B47875 | 06:07:20 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47875) |
| KXWTI-26DEC2818-T81.49 | 02:00:10 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2081.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T81.49) |
| KXRAIN-26DEC27-PVD | 15:56:34 | 0.96 | $0.04 (4¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Providence%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-PVD) |
| KXWTI-26DEC2918-T79.99 | 03:21:55 | -0.95 | $0.98 (98¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2079.99%20USD/Bbl%20on%20Dec%2029%2C%202026%3F%20Kalshi%20KXWTI-26DEC2918-T79.99) |
| KXBTCY-27JAN0100-B72500 | 16:25:08 | -0.945 | $0.95 (95¢) → $0.01 (0¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXBTCY-27JAN0100-B72500) |
| KXBTC-26DEC2617-B49875 | 06:07:20 | -0.94 | $1.00 (100¢) → $0.06 (6¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B49875) |
| KXHIGHNY-26DEC25-T51 | 01:59:44 | 0.94 | $0.06 (6¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%20%3C51%C2%B0%20on%20Dec%2025%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC25-T51) |
| KXBTCY-27JAN0100-B72500 | 16:25:07 | 0.94 | $0.01 (1¢) → $0.95 (95¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXBTCY-27JAN0100-B72500) |
| KXRAIN-26DEC25-SLC | 06:07:20 | 0.935 | $0.07 (6¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Salt%20Lake%20City%20on%20Dec%2025%2C%202026%3F%20Kalshi%20KXRAIN-26DEC25-SLC) |
| KXBTC-26DEC2617-B42875 | 15:26:27 | -0.935 | $1.00 (100¢) → $0.07 (6¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B42875) |
| KXBTC-26DEC2617-B41375 | 15:26:43 | -0.935 | $1.00 (100¢) → $0.07 (6¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B41375) |
| KXHIGHNY-26DEC25-B51.5 | 01:59:44 | 0.93 | $0.06 (6¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2051-52%C2%B0%20on%20Dec%2025%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC25-B51.5) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 24, "ok": 16, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=8145, mean PnL/contract $-0.1597) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=8145, mean PnL/contract $+0.1339) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
3. What is the measured rho between same-game player-prop legs on official NBA/NCAA logs, and does the assumed pace rho=0.10 over/under-price 9-of-10 parlays vs the naive product?
4. Do injury-report revisions (status changes between consecutive PDFs) precede >=$0.10 price moves in the linked Kalshi market within 60 minutes? (Needs the Actions injury-diff pipeline + joined timestamps.)
5. How much of the estimator disagreement on scheduled games is driven by rest/travel vs roster strength — ablate Estimator B inputs one at a time on official schedules.
6. What fee schedule does the demo account actually charge (ceil to cents)? Re-derive EV pennies before any High-tier (1.00u) stake is justified by a $0.05 EV threshold.
7. For weather markets: do NWS forecast revisions lead Kalshi prices, or lag them? Event-study with revision timestamps joined to KXHIGH/KXLOW price series.
8. Are sharp moves >=$0.10 mostly liquidity gaps (wide spread) or information jumps (tight spread)? Split backtest PnL by entry spread bucket.
9. Does the 1-unit ladder's disagreement thresholds (0.03/0.08) match the empirical disagreement distribution on live slates, or should tiers be re-cut by measured quantiles (pre-register v3 first)?

## Limitations & flagged for review
See `docs/sh_c57367ad_LIMITATIONS_AND_FLAGGED_REVIEW.md`. Headlines: sandbox egress blocks Kalshi/NWS/ESPN directly (GitHub Actions is the live path); seed slate is synthetic (provenance hard-fails); fee formula is the canonical approximation pending demo-account verification; archive covers ~35h only.

_Paper/replay records are labeled as such everywhere. No real-money order is possible in this codebase: production hosts are hard-rejected by the canonical client._
