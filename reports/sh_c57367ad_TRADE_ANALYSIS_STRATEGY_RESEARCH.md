# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2026-12-27T19:06:59Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 316479 rows, 10524 tickers, 17424 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 45010; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 52, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 136 | 0 | None | -1.218 | -0.0164 |
| Cricket | 24 | 0 | None | -0.1508 | -0.0125 |
| Crypto | 898 | 0 | None | -8.1344 | -0.0161 |
| Economics | 12 | 0 | None | -0.1656 | -0.0329 |
| Elections/Politics | 364 | 0 | None | -3.4824 | -0.0371 |
| Finance | 148 | 0 | None | -2.0308 | -0.0242 |
| Intl Basketball | 300 | 0 | None | -4.3872 | -0.0284 |
| Mentions | 8 | 0 | None | -0.092 | -0.0146 |
| NBA | 33058 | 0 | None | -454.0682 | -0.0297 |
| NCAA Football | 100 | 0 | None | -1.3764 | -0.0363 |
| NFL | 7740 | 0 | None | -91.552 | -0.035 |
| Other | 876 | 0 | None | -10.8696 | -0.0276 |
| Perps/Futures | 20 | 0 | None | -0.2656 | -0.0193 |
| Soccer | 500 | 0 | None | -5.2588 | -0.0301 |
| Tennis | 168 | 0 | None | -2.416 | -0.0318 |
| Weather | 658 | 0 | None | -5.7482 | -0.0171 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 11216 | 0 | None | -0.1524 | -1709.0427 | -0.3447 |
| sharp_momentum_h5 | 11216 | 0 | None | -0.1687 | -1892.6247 | -0.3817 |
| sharp_momentum_h5_quoted | 73 | 0 | None | -0.0656 | -4.7886 | -0.1963 |
| sharp_reversion_h20 | 11216 | 0 | None | 0.1261 | 1414.1883 | 0.2852 |
| sharp_reversion_h5 | 11216 | 0 | None | 0.1425 | 1597.7703 | 0.3223 |
| sharp_reversion_h5_quoted | 73 | 0 | None | 0.045 | 3.2814 | 0.1345 |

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

_…plus 44970 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 152 of 185 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 29 | 0.0218 | 0.0 |
| 0.1-0.2 | 12 | 0.1342 | 0.0 |
| 0.2-0.3 | 7 | 0.2321 | 0.1429 |
| 0.3-0.4 | 4 | 0.3563 | 0.75 |
| 0.4-0.5 | 4 | 0.4313 | 0.0 |
| 0.5-0.6 | 7 | 0.5286 | 0.4286 |
| 0.6-0.7 | 5 | 0.643 | 0.4 |
| 0.7-0.8 | 5 | 0.761 | 0.8 |
| 0.8-0.9 | 1 | 0.815 | 1.0 |
| 0.9-1.0 | 78 | 0.9986 | 0.141 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 104 | 3029 | 37 | 0.0266 | 3313.5 |
| Cricket | 10 | 297 | 6 | 0.0121 | 1.0 |
| Crypto | 407 | 12866 | 257 | 0.0521 | 3.0 |
| Economics | 72 | 1105 | 4 | 0.0075 | 1103.2 |
| Elections/Politics | 148 | 28321 | 91 | 0.0031 | 1.0 |
| Esports | 774 | 21785 | 0 | 0.0002 | 1.0 |
| Finance | 56 | 246 | 51 | 0.0983 | 4.0 |
| Intl Basketball | 139 | 2360 | 91 | 0.0427 | 1.0 |
| Mentions | 5 | 171 | 3 | 0.0951 | 1.0 |
| Multivariate (MVE) | 45 | 87 | 1 | 0.0483 | 1.0 |
| NBA | 3900 | 61948 | 13458 | 0.077 | 2.0 |
| NCAA Football | 128 | 8563 | 26 | 0.0071 | 1.0 |
| NCAA Men's Basketball | 29 | 1199 | 0 | 0.0028 | 1.0 |
| NCAA Women's Basketball | 6 | 174 | 0 | 0.0 | 1.0 |
| NFL | 2841 | 83202 | 2719 | 0.0292 | 1.0 |
| NHL | 51 | 294 | 3 | 0.012 | 0.0 |
| Other | 663 | 46897 | 286 | 0.0256 | 1.0 |
| Perps/Futures | 11 | 93 | 6 | 0.0275 | 2.0 |
| Politics | 7 | 36 | 0 | 0.0 | 0.0 |
| Soccer | 661 | 20860 | 164 | 0.0083 | 1.0 |
| Tennis | 56 | 1320 | 58 | 0.0633 | 1.0 |
| Weather | 411 | 16188 | 163 | 0.0331 | 2.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXRAIN-26DEC27-STL | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20St.%20Louis%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-STL) |
| KXRAIN-26DEC27-SFO | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20San%20Francisco%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SFO) |
| KXRAIN-26DEC27-PVD | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Providence%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-PVD) |
| KXRAIN-26DEC27-BOS | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Boston%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-BOS) |
| KXRAIN-26DEC27-SGF | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Springfield%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SGF) |
| KXRAIN-26DEC27-MCI | 15:43:03 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Kansas%20City%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-MCI) |
| KXRAIN-26DEC27-SGF | 15:56:34 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Springfield%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SGF) |
| KXRAIN-26DEC27-DEN | 15:56:34 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Denver%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-DEN) |
| KXHIGHNY-26DEC26-B50.5 | 14:59:09 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC26-B50.5) |
| KXHIGHNY-26DEC26-B50.5 | 15:56:34 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC26-B50.5) |
| KXRAIN-26DEC26-WPB | 16:24:27 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20West%20Palm%20Beach%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXRAIN-26DEC26-WPB) |
| KXBTC-26DEC2617-B47375 | 06:07:20 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47375) |
| KXRAIN-26DEC26-ORL | 14:59:09 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Orlando%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXRAIN-26DEC26-ORL) |
| KXECCOMPACT-30 | 15:26:26 | -0.98 | $0.99 (99¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXECCOMPACT-30) |
| KXHIGHNY-26DEC27-B50.5 | 15:43:03 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC27-B50.5) |
| KXBTCY-27JAN0100-B77500 | 17:25:28 | -0.975 | $0.98 (98¢) → $0.01 (0¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXBTCY-27JAN0100-B77500) |
| KXRAIN-26DEC27-MCI | 15:56:34 | 0.975 | $0.03 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Kansas%20City%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-MCI) |
| KXBTCY-27JAN0100-B77500 | 17:25:28 | 0.97 | $0.01 (1¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXBTCY-27JAN0100-B77500) |
| KXBTC-26DEC2617-B47625 | 06:07:20 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47625) |
| KXRAIN-26DEC27-SLC | 15:43:03 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Salt%20Lake%20City%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SLC) |
| KXRAIN-26DEC27-SFO | 15:56:34 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20San%20Francisco%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-SFO) |
| KXRAIN-26DEC27-BOS | 15:56:34 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Boston%20on%20Dec%2027%2C%202026%3F%20Kalshi%20KXRAIN-26DEC27-BOS) |
| KXBTC-26DEC2617-B50125 | 06:07:20 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B50125) |
| KXBTC-26DEC2617-B47875 | 06:07:20 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2026%2C%202026%3F%20Kalshi%20KXBTC-26DEC2617-B47875) |
| KXWTI-26DEC2818-T81.49 | 02:00:10 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2081.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T81.49) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 24, "ok": 16, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=11216, mean PnL/contract $-0.1687) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=11216, mean PnL/contract $+0.1425) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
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
