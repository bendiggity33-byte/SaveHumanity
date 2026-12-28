# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2026-12-28T19:15:59Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `NO_LIVE_CONNECTION (no credentials and/or egress blocked) -> paper mode; research continues on collected archive`
- Price/time archive: 324269 rows, 12045 tickers, 19129 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 47446; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 82, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 580 | 0 | None | -4.9512 | -0.0158 |
| Cricket | 28 | 0 | None | -0.2504 | -0.0164 |
| Crypto | 660 | 0 | None | -8.1656 | -0.0274 |
| Elections/Politics | 456 | 0 | None | -4.316 | -0.0351 |
| Esports | 4 | 0 | None | -0.0636 | -0.0245 |
| Finance | 512 | 0 | None | -6.8372 | -0.0295 |
| Intl Basketball | 224 | 0 | None | -2.8584 | -0.0262 |
| Intl Hockey | 8 | 0 | None | -0.0252 | -0.0064 |
| Mentions | 4 | 0 | None | -0.0316 | -0.0091 |
| NBA | 25792 | 0 | None | -361.116 | -0.031 |
| NCAA Football | 3880 | 0 | None | -58.0256 | -0.0298 |
| NCAA Men's Basketball | 3048 | 0 | None | -40.3836 | -0.0264 |
| NFL | 9960 | 0 | None | -118.6672 | -0.0326 |
| NHL | 180 | 0 | None | -1.994 | -0.0325 |
| Other | 1220 | 0 | None | -15.3292 | -0.0269 |
| Perps/Futures | 16 | 0 | None | -0.1996 | -0.0169 |
| Soccer | 164 | 0 | None | -2.1188 | -0.0308 |
| Tennis | 308 | 0 | None | -4.2084 | -0.0257 |
| Weather | 402 | 0 | None | -4.2866 | -0.0234 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 11820 | 0 | None | -0.1504 | -1777.7778 | -0.341 |
| sharp_momentum_h5 | 11820 | 0 | None | -0.172 | -2033.0673 | -0.39 |
| sharp_momentum_h5_quoted | 83 | 0 | None | -0.146 | -12.1145 | -0.4056 |
| sharp_reversion_h20 | 11820 | 0 | None | 0.1237 | 1461.5732 | 0.2804 |
| sharp_reversion_h5 | 11820 | 0 | None | 0.1453 | 1716.8627 | 0.3293 |
| sharp_reversion_h5_quoted | 83 | 0 | None | 0.1289 | 10.6955 | 0.3581 |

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
| sharp_momentum_h5 | KXMARMAD-27-ILL | YES | $0.49 (50¢) | $0.26 (26¢) | $-0.2525 | Momentum entry after +0.23 jump to $0.49 (50¢); exit after 5 obs at $0.26 (26¢); PnL/contract $-0.2525 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-ILL | NO | $0.27 (26¢) | $0.27 (26¢) | $-0.0136 | Momentum entry after -0.23 jump to $0.27 (26¢); exit after 5 obs at $0.27 (26¢); PnL/contract $-0.0136 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCKWALKER9-25 | YES | $0.50 (50¢) | $0.20 (20¢) | $-0.3175 | Momentum entry after +0.29 jump to $0.50 (50¢); exit after 5 obs at $0.20 (20¢); PnL/contract $-0.3175 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCKWALKER9-25 | NO | $0.20 (20¢) | $0.22 (22¢) | $-0.0262 | Momentum entry after -0.30 jump to $0.20 (20¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.0262 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-120 | YES | $0.50 (50¢) | $0.03 (2¢) | $-0.4925 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.03 (2¢); PnL/contract $-0.4925 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-120 | NO | $0.04 (4¢) | $0.02 (2¢) | $+0.0126 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.02 (2¢); PnL/contract $+0.0126 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCCALLEN13-40 | YES | $0.50 (50¢) | $0.06 (6¢) | $-0.4625 | Momentum entry after +0.45 jump to $0.50 (50¢); exit after 1 obs at $0.06 (6¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNCAAF-27-ND | YES | $0.50 (50¢) | $0.22 (22¢) | $-0.2975 | Momentum entry after +0.30 jump to $0.50 (50¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.2975 net of fee approx. |
| sharp_momentum_h5 | KXNCAAF-27-ND | NO | $0.21 (22¢) | $0.22 (22¢) | $-0.0168 | Momentum entry after -0.29 jump to $0.21 (22¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.0168 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-100 | YES | $0.50 (50¢) | $0.06 (6¢) | $-0.4625 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.06 (6¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-100 | NO | $0.06 (6¢) | $0.03 (3¢) | $+0.0214 | Momentum entry after -0.45 jump to $0.06 (6¢); exit after 5 obs at $0.03 (3¢); PnL/contract $+0.0214 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-SFGKITTLE85-110 | NO | $0.03 (3¢) | $0.10 (10¢) | $-0.0720 | Momentum entry after -0.11 jump to $0.03 (3¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0720 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | YES | $0.45 (45¢) | $0.44 (44¢) | $-0.0273 | Momentum entry after +0.18 jump to $0.45 (45¢); exit after 5 obs at $0.44 (44¢); PnL/contract $-0.0273 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | YES | $0.55 (55¢) | $0.55 (55¢) | $-0.0223 | Momentum entry after +0.12 jump to $0.55 (55¢); exit after 5 obs at $0.55 (55¢); PnL/contract $-0.0223 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | NO | $0.39 (38¢) | $0.39 (38¢) | $-0.0166 | Momentum entry after -0.16 jump to $0.39 (38¢); exit after 5 obs at $0.39 (38¢); PnL/contract $-0.0166 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-AB | YES | $0.49 (50¢) | $0.04 (4¢) | $-0.4715 | Momentum entry after +0.45 jump to $0.49 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4715 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-AB | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0038 | Momentum entry after -0.45 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0038 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-SSMI | YES | $0.50 (50¢) | $0.00 (0¢) | $-0.5155 | Momentum entry after +0.50 jump to $0.50 (50¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.5155 net of fee approx. |
| sharp_momentum_h5 | KXPRESPERSON-28-SSMI | NO | $0.00 (0¢) | $0.00 (0¢) | $-0.0011 | Momentum entry after -0.50 jump to $0.00 (0¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.0011 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-25 | YES | $0.99 (99¢) | $0.99 (100¢) | $+0.0043 | Momentum entry after +0.12 jump to $0.99 (99¢); exit after 5 obs at $0.99 (100¢); PnL/contract $+0.0043 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCEJOHNSON10-15 | YES | $0.49 (49¢) | $0.50 (50¢) | $-0.0075 | Momentum entry after +0.17 jump to $0.49 (49¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.0075 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCEJOHNSON10-15 | NO | $0.38 (38¢) | $0.38 (38¢) | $-0.0165 | Momentum entry after -0.12 jump to $0.38 (38¢); exit after 5 obs at $0.38 (38¢); PnL/contract $-0.0165 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCEJOHNSON10-15 | NO | $0.23 (24¢) | $0.23 (23¢) | $-0.0076 | Momentum entry after -0.15 jump to $0.23 (24¢); exit after 5 obs at $0.23 (23¢); PnL/contract $-0.0076 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVBBOWERS89-80 | NO | $0.20 (20¢) | $0.21 (21¢) | $-0.0212 | Momentum entry after -0.28 jump to $0.20 (20¢); exit after 5 obs at $0.21 (21¢); PnL/contract $-0.0212 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC27SFKC-KC3 | YES | $0.50 (50¢) | $0.47 (47¢) | $-0.0475 | Momentum entry after +0.10 jump to $0.50 (50¢); exit after 5 obs at $0.47 (47¢); PnL/contract $-0.0475 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC27SFKC-KC3 | NO | $0.39 (38¢) | $0.46 (46¢) | $-0.0966 | Momentum entry after -0.11 jump to $0.39 (38¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.0966 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-SFCMCCAFFREY23-40 | NO | $0.31 (31¢) | $0.30 (30¢) | $-0.0050 | Momentum entry after -0.15 jump to $0.31 (31¢); exit after 5 obs at $0.30 (30¢); PnL/contract $-0.0050 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENXRESTREPO87-70 | NO | $0.12 (12¢) | $0.14 (14¢) | $-0.0274 | Momentum entry after -0.10 jump to $0.12 (12¢); exit after 5 obs at $0.14 (14¢); PnL/contract $-0.0274 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-10 | NO | $0.63 (63¢) | $0.64 (64¢) | $-0.0213 | Momentum entry after -0.14 jump to $0.63 (63¢); exit after 5 obs at $0.64 (64¢); PnL/contract $-0.0213 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-10 | NO | $0.35 (35¢) | $0.34 (34¢) | $-0.0059 | Momentum entry after -0.19 jump to $0.35 (35¢); exit after 5 obs at $0.34 (34¢); PnL/contract $-0.0059 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | YES | $0.56 (56¢) | $0.22 (22¢) | $-0.3572 | Momentum entry after +0.22 jump to $0.56 (56¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.3572 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | NO | $0.34 (34¢) | $0.20 (20¢) | $+0.1194 | Momentum entry after -0.23 jump to $0.34 (34¢); exit after 5 obs at $0.20 (20¢); PnL/contract $+0.1194 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | NO | $0.21 (22¢) | $0.22 (22¢) | $-0.0168 | Momentum entry after -0.12 jump to $0.21 (22¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.0168 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | YES | $0.50 (50¢) | $0.11 (11¢) | $-0.4075 | Momentum entry after +0.28 jump to $0.50 (50¢); exit after 5 obs at $0.11 (11¢); PnL/contract $-0.4075 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | NO | $0.22 (22¢) | $0.10 (10¢) | $+0.1032 | Momentum entry after -0.28 jump to $0.22 (22¢); exit after 5 obs at $0.10 (10¢); PnL/contract $+0.1032 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVJBECH18-25 | NO | $0.09 (9¢) | $0.11 (11¢) | $-0.0257 | Momentum entry after -0.13 jump to $0.09 (9¢); exit after 5 obs at $0.11 (11¢); PnL/contract $-0.0257 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-UK | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5115 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5115 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-UK | NO | $0.00 (0¢) | $0.00 (0¢) | $-0.0003 | Momentum entry after -0.50 jump to $0.00 (0¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.0003 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENGHELM84-60 | YES | $0.30 (30¢) | $0.09 (9¢) | $-0.2247 | Momentum entry after +0.26 jump to $0.30 (30¢); exit after 5 obs at $0.09 (9¢); PnL/contract $-0.2247 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENGHELM84-60 | NO | $0.09 (9¢) | $0.16 (16¢) | $-0.0757 | Momentum entry after -0.21 jump to $0.09 (9¢); exit after 5 obs at $0.16 (16¢); PnL/contract $-0.0757 net of fee approx. |

_…plus 47406 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 83 of 523 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 20 | 0.018 | 0.05 |
| 0.1-0.2 | 2 | 0.1575 | 0.0 |
| 0.2-0.3 | 6 | 0.2592 | 0.0 |
| 0.3-0.4 | 1 | 0.315 | 0.0 |
| 0.4-0.5 | 3 | 0.4467 | 0.3333 |
| 0.5-0.6 | 6 | 0.525 | 0.5 |
| 0.6-0.7 | 1 | 0.6 | 1.0 |
| 0.7-0.8 | 3 | 0.745 | 1.0 |
| 0.8-0.9 | 1 | 0.82 | 0.0 |
| 0.9-1.0 | 40 | 0.9925 | 0.65 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 114 | 1177 | 135 | 0.0693 | 3087.0 |
| Cricket | 10 | 373 | 8 | 0.0346 | 1.0 |
| Crypto | 495 | 20783 | 188 | 0.0203 | 1.0 |
| Economics | 53 | 1437 | 1 | 0.013 | 3316.0 |
| Elections/Politics | 149 | 24988 | 114 | 0.0041 | 1.0 |
| Esports | 349 | 8994 | 3 | 0.0002 | 1.0 |
| Finance | 284 | 1216 | 168 | 0.0578 | 25.0 |
| Intl Basketball | 57 | 346 | 69 | 0.0672 | 1.0 |
| Intl Hockey | 16 | 49 | 2 | 0.0028 | 0.0 |
| Mentions | 5 | 34 | 1 | 0.0136 | 1.0 |
| Multivariate (MVE) | 44 | 94 | 1 | 0.0584 | 1.0 |
| NBA | 3320 | 38419 | 11726 | 0.084 | 2.0 |
| NCAA Football | 492 | 13281 | 1553 | 0.0521 | 1.0 |
| NCAA Men's Basketball | 337 | 2490 | 1183 | 0.1283 | 2.0 |
| NCAA Women's Basketball | 36 | 77 | 2 | 0.016 | 0.0 |
| NFL | 2487 | 87971 | 3193 | 0.0275 | 1.0 |
| NHL | 307 | 2556 | 70 | 0.032 | 1.0 |
| Other | 2819 | 97932 | 450 | 0.0129 | 1.0 |
| Perps/Futures | 14 | 86 | 5 | 0.0174 | 4.2 |
| Politics | 5 | 74 | 1 | 0.0828 | 4.0 |
| Soccer | 280 | 1387 | 55 | 0.0231 | 0.0 |
| Tennis | 49 | 454 | 95 | 0.1192 | 1.0 |
| Weather | 323 | 16554 | 106 | 0.027 | 2.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXNBAGAME-26DEC27OKCHOU-HOU | 23:19:01 | 0.995 | $0.01 (0¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27OKCHOU-HOU) |
| KXNBAGAME-26DEC27ATLSAS-ATL | 02:32:15 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27ATLSAS-ATL) |
| KXRAIN-26DEC28-SDF | 08:03:58 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Louisville%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXRAIN-26DEC28-SDF) |
| KXHIGHNY-26DEC29-T53 | 17:51:36 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%20%3E53%C2%B0%20on%20Dec%2029%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC29-T53) |
| KXRAIN-26DEC28-CHI | 17:51:36 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Chicago%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXRAIN-26DEC28-CHI) |
| KXGOLD15M-26DEC280315-15 | 08:04:51 | 0.97 | $0.02 (2¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGOLD15M-26DEC280315-15) |
| KXWTI-26DEC2818-T85.49 | 13:39:19 | 0.965 | $0.01 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2085.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T85.49) |
| KXWTI-26DEC2818-T84.99 | 13:39:19 | 0.965 | $0.01 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.99) |
| KXWTI-26DEC2818-T84.49 | 13:39:19 | 0.965 | $0.01 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.49) |
| KXWTI-26DEC2818-T83.99 | 13:39:19 | 0.965 | $0.01 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.99) |
| KXMARMAD-27-LSU | 22:14:30 | -0.9615 | $0.99 (99¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXMARMAD-27-LSU) |
| KXGDPNOM-RUS26-2.2 | 22:46:30 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGDPNOM-RUS26-2.2) |
| KXHIGHNY-26DEC28-B50.5 | 12:29:06 | -0.96 | $1.00 (100¢) → $0.04 (4¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC28-B50.5) |
| KXWTI-26DEC2818-T85.49 | 12:29:06 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2085.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T85.49) |
| KXWTI-26DEC2818-T85.49 | 14:30:46 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2085.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T85.49) |
| KXWTI-26DEC2818-T85.49 | 15:26:02 | 0.96 | $0.02 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2085.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T85.49) |
| KXWTI-26DEC2818-T84.99 | 12:29:06 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.99) |
| KXWTI-26DEC2818-T84.49 | 12:29:06 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.49) |
| KXWTI-26DEC2818-T83.99 | 12:29:06 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.99) |
| KXWTI-26DEC2818-T83.99 | 14:30:46 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.99) |
| KXWTI-26DEC2818-T83.99 | 15:26:02 | 0.96 | $0.02 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.99) |
| KXWTI-26DEC2818-T84.99 | 14:30:46 | -0.95 | $0.98 (98¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.99) |
| KXWTI-26DEC2818-T84.99 | 15:26:02 | 0.95 | $0.03 (3¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.99) |
| KXWTI-26DEC2818-T84.49 | 14:30:46 | -0.95 | $0.98 (98¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.49) |
| KXWTI-26DEC2818-T84.49 | 15:26:02 | 0.95 | $0.03 (3¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.49) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 32, "ok": 24, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=11820, mean PnL/contract $-0.1720) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=11820, mean PnL/contract $+0.1453) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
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
