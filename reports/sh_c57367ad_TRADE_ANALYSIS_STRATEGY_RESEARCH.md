# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2027-01-01T13:22:22Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 315354 rows, 13453 tickers, 10623 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 27278; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 154, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 280 | 0 | None | -2.8476 | -0.0233 |
| Cricket | 48 | 0 | None | -0.5736 | -0.022 |
| Crypto | 1092 | 0 | None | -12.3314 | -0.0283 |
| Economics | 20 | 0 | None | -0.2976 | -0.0256 |
| Elections/Politics | 744 | 0 | None | -6.9208 | -0.0354 |
| Esports | 4 | 0 | None | -0.07 | -0.0347 |
| Finance | 1132 | 0 | None | -15.1676 | -0.0252 |
| Intl Basketball | 620 | 0 | None | -8.1592 | -0.0287 |
| Multivariate (MVE) | 4 | 0 | None | -0.0576 | -0.0497 |
| NBA | 12562 | 0 | None | -175.3262 | -0.0292 |
| NCAA Football | 1596 | 0 | None | -17.2556 | -0.0275 |
| NCAA Men's Basketball | 4040 | 0 | None | -56.738 | -0.0294 |
| NCAA Women's Basketball | 56 | 0 | None | -0.7448 | -0.0246 |
| NFL | 3194 | 0 | None | -36.1372 | -0.0314 |
| NHL | 320 | 0 | None | -4.5044 | -0.0302 |
| Other | 740 | 0 | None | -7.8244 | -0.0296 |
| Perps/Futures | 40 | 0 | None | -0.4456 | -0.0142 |
| Soccer | 272 | 0 | None | -3.1284 | -0.0319 |
| Tennis | 48 | 0 | None | -0.5372 | -0.0203 |
| Weather | 466 | 0 | None | -5.0862 | -0.0263 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 6774 | 0 | None | -0.1546 | -1047.5623 | -0.3457 |
| sharp_momentum_h5 | 6774 | 0 | None | -0.1657 | -1122.6328 | -0.3704 |
| sharp_momentum_h5_quoted | 91 | 0 | None | -0.0043 | -0.3934 | -0.0118 |
| sharp_reversion_h20 | 6774 | 0 | None | 0.1286 | 871.288 | 0.2875 |
| sharp_reversion_h5 | 6774 | 0 | None | 0.1397 | 946.3585 | 0.3123 |
| sharp_reversion_h5_quoted | 91 | 0 | None | -0.0133 | -1.2114 | -0.0363 |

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
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-NYGMFIELDS88-15 | NO | $0.57 (57¢) | $0.56 (56¢) | $-0.0122 | Momentum entry after -0.21 jump to $0.57 (57¢); exit after 5 obs at $0.56 (56¢); PnL/contract $-0.0122 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-TCOT | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5115 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5115 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-TCOT | NO | $0.01 (0¢) | $0.01 (1¢) | $-0.0008 | Momentum entry after -0.49 jump to $0.01 (0¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0008 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-GWHI | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5095 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5095 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-GWHI | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0004 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0004 net of fee approx. |
| sharp_momentum_h5 | KXNASDAQ100U-26DEC29H1600-T27689.99 | NO | $0.50 (50¢) | $0.94 (94¢) | $-0.4525 | Momentum entry after -0.45 jump to $0.50 (50¢); exit after 1 obs at $0.94 (94¢); PnL/contract $-0.4525 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-NYGILIKELY9-25 | NO | $0.50 (50¢) | $0.78 (78¢) | $-0.2975 | Momentum entry after -0.30 jump to $0.50 (50¢); exit after 5 obs at $0.78 (78¢); PnL/contract $-0.2975 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-NYGILIKELY9-25 | YES | $0.79 (78¢) | $0.79 (78¢) | $-0.0118 | Momentum entry after +0.29 jump to $0.79 (78¢); exit after 5 obs at $0.79 (78¢); PnL/contract $-0.0118 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-GNEWS | YES | $0.50 (50¢) | $0.08 (8¢) | $-0.4370 | Momentum entry after +0.42 jump to $0.50 (50¢); exit after 5 obs at $0.08 (8¢); PnL/contract $-0.4370 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-GNEWS | NO | $0.08 (8¢) | $0.08 (8¢) | $-0.0047 | Momentum entry after -0.42 jump to $0.08 (8¢); exit after 5 obs at $0.08 (8¢); PnL/contract $-0.0047 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC28NYGDET-DET10 | YES | $0.57 (57¢) | $0.58 (58¢) | $-0.0072 | Momentum entry after +0.14 jump to $0.57 (57¢); exit after 5 obs at $0.58 (58¢); PnL/contract $-0.0072 net of fee approx. |
| sharp_momentum_h5 | KXNCAAFTEAMTOTAL-26DEC28DUKEARIZ-DUKE10 | NO | $0.47 (47¢) | $0.46 (46¢) | $-0.0124 | Momentum entry after -0.22 jump to $0.47 (47¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.0124 net of fee approx. |
| sharp_momentum_h5 | KXNBAGAME-26DEC28CLEBOS-BOS | YES | $1.00 (100¢) | $0.99 (99¢) | $-0.0100 | Momentum entry after +0.23 jump to $1.00 (100¢); exit after 5 obs at $0.99 (99¢); PnL/contract $-0.0100 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-JSTE | YES | $0.88 (88¢) | $0.00 (0¢) | $-0.8819 | Momentum entry after +0.87 jump to $0.88 (88¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.8819 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-JSTE | NO | $0.00 (0¢) | $0.00 (0¢) | $-0.0003 | Momentum entry after -0.87 jump to $0.00 (0¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.0003 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-DETJWILLIAMS1-100 | NO | $0.11 (11¢) | $0.11 (12¢) | $-0.0119 | Momentum entry after -0.14 jump to $0.11 (11¢); exit after 5 obs at $0.11 (12¢); PnL/contract $-0.0119 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-DETJWILLIAMS1-100 | YES | $0.50 (50¢) | $0.11 (11¢) | $-0.4125 | Momentum entry after +0.39 jump to $0.50 (50¢); exit after 5 obs at $0.11 (11¢); PnL/contract $-0.4125 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-DETJWILLIAMS1-100 | NO | $0.11 (11¢) | $0.10 (10¢) | $-0.0016 | Momentum entry after -0.40 jump to $0.11 (11¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0016 net of fee approx. |
| sharp_momentum_h5 | KXGTA6UNITS-01JAN27-T39000000 | YES | $0.99 (99¢) | $0.04 (4¢) | $-0.9507 | Momentum entry after +0.95 jump to $0.99 (99¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.9507 net of fee approx. |
| sharp_momentum_h5 | KXGTA6UNITS-01JAN27-T39000000 | NO | $0.03 (3¢) | $0.03 (3¢) | $-0.0020 | Momentum entry after -0.96 jump to $0.03 (3¢); exit after 5 obs at $0.03 (3¢); PnL/contract $-0.0020 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-DET | YES | $0.50 (50¢) | $0.03 (3¢) | $-0.4875 | Momentum entry after +0.48 jump to $0.50 (50¢); exit after 5 obs at $0.03 (3¢); PnL/contract $-0.4875 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-DET | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0024 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0024 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-MPEN | YES | $0.50 (50¢) | $0.00 (0¢) | $-0.5135 | Momentum entry after +0.50 jump to $0.50 (50¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.5135 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-MPEN | NO | $0.00 (0¢) | $0.01 (0¢) | $-0.0013 | Momentum entry after -0.50 jump to $0.00 (0¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.0013 net of fee approx. |
| sharp_momentum_h5 | KXNBAMVP-27-CFLAGG32 | YES | $0.50 (50¢) | $0.10 (10¢) | $-0.4175 | Momentum entry after +0.45 jump to $0.50 (50¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.4175 net of fee approx. |
| sharp_momentum_h5 | KXNBAMVP-27-CFLAGG32 | NO | $0.09 (9¢) | $0.10 (10¢) | $-0.0107 | Momentum entry after -0.41 jump to $0.09 (9¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0107 net of fee approx. |
| sharp_momentum_h5 | KXNBAGAME-26DEC28CLEBOS-CLE | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0007 | Momentum entry after -0.22 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0007 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-NYGJHYATT81-15 | YES | $0.99 (99¢) | $0.99 (100¢) | $+0.0043 | Momentum entry after +0.69 jump to $0.99 (99¢); exit after 5 obs at $0.99 (100¢); PnL/contract $+0.0043 net of fee approx. |
| sharp_momentum_h5 | KXNFLTOTAL-26DEC28NYGDET-47 | NO | $0.04 (4¢) | $0.01 (1¢) | $+0.0273 | Momentum entry after -0.57 jump to $0.04 (4¢); exit after 5 obs at $0.01 (1¢); PnL/contract $+0.0273 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-NYGCSKATTEBO44-20 | NO | $0.10 (10¢) | $0.11 (11¢) | $-0.0163 | Momentum entry after -0.15 jump to $0.10 (10¢); exit after 5 obs at $0.11 (11¢); PnL/contract $-0.0163 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC28NYGDET-DETJWILLIAMS1-65 | YES | $0.99 (99¢) | $0.99 (100¢) | $+0.0043 | Momentum entry after +0.47 jump to $0.99 (99¢); exit after 1 obs at $0.99 (100¢); PnL/contract $+0.0043 net of fee approx. |
| sharp_momentum_h5 | KXSB-27-KC | YES | $0.49 (50¢) | $0.08 (8¢) | $-0.4325 | Momentum entry after +0.41 jump to $0.49 (50¢); exit after 5 obs at $0.08 (8¢); PnL/contract $-0.4325 net of fee approx. |
| sharp_momentum_h5 | KXSB-27-KC | NO | $0.08 (8¢) | $0.08 (8¢) | $-0.0002 | Momentum entry after -0.41 jump to $0.08 (8¢); exit after 5 obs at $0.08 (8¢); PnL/contract $-0.0002 net of fee approx. |
| sharp_momentum_h5 | KXNCAAF1HSPREAD-26DEC28DUKEARIZ-ARIZ11 | NO | $0.03 (3¢) | $0.05 (5¢) | $-0.0220 | Momentum entry after -0.21 jump to $0.03 (3¢); exit after 5 obs at $0.05 (5¢); PnL/contract $-0.0220 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-JT | YES | $0.50 (50¢) | $0.00 (0¢) | $-0.5145 | Momentum entry after +0.50 jump to $0.50 (50¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.5145 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-JT | NO | $0.00 (0¢) | $0.00 (0¢) | $-0.0002 | Momentum entry after -0.50 jump to $0.00 (0¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.0002 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-ITRU | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5115 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5115 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-ITRU | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0015 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0015 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-ITRU | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5100 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5100 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMR-28-ITRU | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0010 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0010 net of fee approx. |

_…plus 27238 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 323 of 1443 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 55 | 0.0328 | 0.0 |
| 0.1-0.2 | 13 | 0.1385 | 0.0 |
| 0.2-0.3 | 7 | 0.2386 | 0.1429 |
| 0.3-0.4 | 101 | 0.3354 | 0.0198 |
| 0.4-0.5 | 10 | 0.447 | 0.2 |
| 0.5-0.6 | 8 | 0.5494 | 0.375 |
| 0.6-0.7 | 7 | 0.6386 | 0.8571 |
| 0.7-0.8 | 6 | 0.7383 | 0.8333 |
| 0.8-0.9 | 5 | 0.836 | 1.0 |
| 0.9-1.0 | 111 | 0.9983 | 0.2613 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 542 | 1885 | 86 | 0.0189 | 0.0 |
| Cricket | 16 | 306 | 16 | 0.0409 | 1.0 |
| Crypto | 1598 | 19325 | 442 | 0.0372 | 0.0 |
| Economics | 1963 | 59875 | 7 | 0.0003 | 1.0 |
| Elections/Politics | 149 | 32084 | 186 | 0.0046 | 1.0 |
| Esports | 237 | 4885 | 2 | 0.0003 | 1.0 |
| Finance | 581 | 2209 | 443 | 0.0961 | 6.0 |
| Golf | 2 | 19 | 0 | 0.0 | 1502.0 |
| Intl Basketball | 134 | 598 | 248 | 0.2462 | 4.5 |
| Multivariate (MVE) | 43 | 86 | 5 | 0.0701 | 1.0 |
| NBA | 2528 | 35782 | 5287 | 0.0578 | 1.0 |
| NCAA Football | 959 | 27397 | 453 | 0.0236 | 1.0 |
| NCAA Men's Basketball | 821 | 4847 | 1611 | 0.1467 | 2.0 |
| NCAA Women's Basketball | 106 | 1761 | 17 | 0.0192 | 1.0 |
| NFL | 1574 | 48067 | 1107 | 0.0294 | 1.0 |
| NHL | 544 | 6119 | 145 | 0.0408 | 1.0 |
| Other | 759 | 45584 | 295 | 0.0185 | 1.0 |
| Perps/Futures | 13 | 102 | 12 | 0.0265 | 2.0 |
| Politics | 2 | 2 | 0 | 0.0 | 0.0 |
| Soccer | 300 | 2992 | 114 | 0.0626 | 1.0 |
| Tech/Science | 1 | 2 | 1 | 0.325 | 1.0 |
| Tennis | 92 | 1122 | 21 | 0.0296 | 1.0 |
| Weather | 489 | 14213 | 125 | 0.0151 | 2.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXNBA-27-ATL | 15:17:04 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |
| KXNBA-27-CLE | 11:48:49 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-CLE) |
| KXWTI-26DEC3018-T76.99 | 20:50:32 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2076.99%20USD/Bbl%20on%20Dec%2030%2C%202026%3F%20Kalshi%20KXWTI-26DEC3018-T76.99) |
| KXWTI-26DEC3018-T76.49 | 20:50:32 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2076.49%20USD/Bbl%20on%20Dec%2030%2C%202026%3F%20Kalshi%20KXWTI-26DEC3018-T76.49) |
| KXHIGHNY-26DEC31-B42.5 | 22:18:31 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2042-43%C2%B0%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC31-B42.5) |
| KXRAIN-26DEC31-SATX | 16:11:26 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20San%20Antonio%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXRAIN-26DEC31-SATX) |
| KXNBA-27-ATL | 11:48:49 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |
| KXNBA-27-TOR | 11:48:49 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-TOR) |
| KXNBA-27-CLE | 15:17:04 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-CLE) |
| KXBTC-26DEC3117-B53125 | 15:17:04 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B53125) |
| KXBTC-26DEC3117-B52875 | 15:17:04 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B52875) |
| KXBTC-26DEC3117-B48875 | 15:17:04 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B48875) |
| KXGOLD15M-26DEC311115-15 | 16:12:05 | -0.98 | $0.99 (99¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGOLD15M-26DEC311115-15) |
| KXNBA-27-TOR | 15:17:04 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-TOR) |
| KXBTC-26DEC3117-B51875 | 15:17:04 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B51875) |
| KXBTC-26DEC3117-B49125 | 15:17:04 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B49125) |
| KXHIGHNY-27JAN01-B48.5 | 16:11:26 | 0.97 | $0.01 (1¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2048-49%C2%B0%20on%20Jan%201%2C%202027%3F%20Kalshi%20KXHIGHNY-27JAN01-B48.5) |
| KXGTA6UNITS-01JAN27-T39000000 | 22:48:02 | -0.96 | $0.99 (99¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGTA6UNITS-01JAN27-T39000000) |
| KXWTI-26DEC3118-T84.99 | 11:48:49 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXWTI-26DEC3118-T84.99) |
| KXWTI-26DEC3118-T84.49 | 11:48:49 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXWTI-26DEC3118-T84.49) |
| KXRAIN-26DEC31-MIA | 15:17:04 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Miami%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXRAIN-26DEC31-MIA) |
| KXGTA6UNITS-01JAN27-T39000000 | 22:48:02 | 0.95 | $0.04 (4¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGTA6UNITS-01JAN27-T39000000) |
| KXWTI-26DEC3118-T83.99 | 11:48:49 | -0.95 | $0.98 (98¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXWTI-26DEC3118-T83.99) |
| KXBTC-26DEC3117-B51625 | 15:17:04 | -0.95 | $1.00 (100¢) → $0.05 (5¢) | [search](https://www.google.com/search?q=Bitcoin%20price%20range%20on%20Dec%2031%2C%202026%3F%20Kalshi%20KXBTC-26DEC3117-B51625) |
| KXHIGHNY-27JAN01-B48.5 | 23:57:38 | 0.9405 | $0.06 (6¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2048-49%C2%B0%20on%20Jan%201%2C%202027%3F%20Kalshi%20KXHIGHNY-27JAN01-B48.5) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 56, "ok": 48, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=6774, mean PnL/contract $-0.1657) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=6774, mean PnL/contract $+0.1397) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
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
