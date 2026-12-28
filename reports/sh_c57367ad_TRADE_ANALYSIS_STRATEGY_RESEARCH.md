# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2026-12-28T07:52:34Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 150000 rows, 7291 tickers, 9709 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 26696; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 64, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 96 | 0 | None | -1.02 | -0.0148 |
| Crypto | 60 | 0 | None | -0.7008 | -0.0257 |
| Elections/Politics | 248 | 0 | None | -2.372 | -0.0343 |
| Finance | 8 | 0 | None | -0.0804 | -0.0529 |
| NBA | 16054 | 0 | None | -220.8946 | -0.0305 |
| NCAA Football | 72 | 0 | None | -1.1764 | -0.0333 |
| NFL | 9460 | 0 | None | -113.05 | -0.0326 |
| NHL | 148 | 0 | None | -1.948 | -0.0321 |
| Other | 180 | 0 | None | -1.88 | -0.0308 |
| Perps/Futures | 4 | 0 | None | -0.0696 | -0.0319 |
| Soccer | 32 | 0 | None | -0.4556 | -0.0332 |
| Tennis | 180 | 0 | None | -2.4756 | -0.0248 |
| Weather | 154 | 0 | None | -1.8648 | -0.0272 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 6660 | 0 | None | -0.144 | -958.8179 | -0.3424 |
| sharp_momentum_h5 | 6660 | 0 | None | -0.1588 | -1057.3054 | -0.3776 |
| sharp_momentum_h5_quoted | 28 | 0 | None | -0.0155 | -0.4331 | -0.032 |
| sharp_reversion_h20 | 6660 | 0 | None | 0.1179 | 785.0571 | 0.2803 |
| sharp_reversion_h5 | 6660 | 0 | None | 0.1327 | 883.5446 | 0.3155 |
| sharp_reversion_h5_quoted | 28 | 0 | None | -0.0012 | -0.0331 | -0.0024 |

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
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCKWALKER9-25 | YES | $0.50 (50¢) | $0.20 (20¢) | $-0.3175 | Momentum entry after +0.29 jump to $0.50 (50¢); exit after 5 obs at $0.20 (20¢); PnL/contract $-0.3175 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCKWALKER9-25 | NO | $0.20 (20¢) | $0.22 (22¢) | $-0.0262 | Momentum entry after -0.30 jump to $0.20 (20¢); exit after 5 obs at $0.22 (22¢); PnL/contract $-0.0262 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-120 | YES | $0.50 (50¢) | $0.03 (2¢) | $-0.4925 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.03 (2¢); PnL/contract $-0.4925 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-120 | NO | $0.04 (4¢) | $0.02 (2¢) | $+0.0126 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.02 (2¢); PnL/contract $+0.0126 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCCALLEN13-40 | YES | $0.50 (50¢) | $0.06 (6¢) | $-0.4625 | Momentum entry after +0.45 jump to $0.50 (50¢); exit after 1 obs at $0.06 (6¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-100 | YES | $0.50 (50¢) | $0.06 (6¢) | $-0.4625 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.06 (6¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENEAYOMANOR5-100 | NO | $0.06 (6¢) | $0.03 (3¢) | $+0.0214 | Momentum entry after -0.45 jump to $0.06 (6¢); exit after 5 obs at $0.03 (3¢); PnL/contract $+0.0214 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-SFGKITTLE85-110 | NO | $0.03 (3¢) | $0.10 (10¢) | $-0.0720 | Momentum entry after -0.11 jump to $0.03 (3¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0720 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | YES | $0.45 (45¢) | $0.44 (44¢) | $-0.0273 | Momentum entry after +0.18 jump to $0.45 (45¢); exit after 5 obs at $0.44 (44¢); PnL/contract $-0.0273 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | YES | $0.55 (55¢) | $0.55 (55¢) | $-0.0223 | Momentum entry after +0.12 jump to $0.55 (55¢); exit after 5 obs at $0.55 (55¢); PnL/contract $-0.0223 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27SFKC-KCTKELCE87-80 | NO | $0.39 (38¢) | $0.39 (38¢) | $-0.0166 | Momentum entry after -0.16 jump to $0.39 (38¢); exit after 5 obs at $0.39 (38¢); PnL/contract $-0.0166 net of fee approx. |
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
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENGHELM84-60 | YES | $0.30 (30¢) | $0.09 (9¢) | $-0.2247 | Momentum entry after +0.26 jump to $0.30 (30¢); exit after 5 obs at $0.09 (9¢); PnL/contract $-0.2247 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-TENGHELM84-60 | NO | $0.09 (9¢) | $0.16 (16¢) | $-0.0757 | Momentum entry after -0.21 jump to $0.09 (9¢); exit after 5 obs at $0.16 (16¢); PnL/contract $-0.0757 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC27TENLV-TEN5 | NO | $0.05 (5¢) | $0.05 (5¢) | $-0.0033 | Momentum entry after -0.11 jump to $0.05 (5¢); exit after 5 obs at $0.05 (5¢); PnL/contract $-0.0033 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-90 | YES | $0.50 (50¢) | $0.04 (4¢) | $-0.4775 | Momentum entry after +0.48 jump to $0.50 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4775 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-90 | NO | $0.02 (2¢) | $0.02 (2¢) | $-0.0014 | Momentum entry after -0.48 jump to $0.02 (2¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.0014 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-90 | YES | $0.50 (50¢) | $0.01 (2¢) | $-0.5025 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.01 (2¢); PnL/contract $-0.5025 net of fee approx. |
| sharp_momentum_h5 | KXNFLRECYDS-26DEC27TENLV-LVTTUCKER1-90 | NO | $0.03 (2¢) | $0.01 (1¢) | $+0.0133 | Momentum entry after -0.47 jump to $0.03 (2¢); exit after 5 obs at $0.01 (1¢); PnL/contract $+0.0133 net of fee approx. |
| sharp_momentum_h5 | KXNFLRSHYDS-26DEC27CLEBAL-BALJHILL43-80 | YES | $0.51 (50¢) | $0.51 (50¢) | $-0.0175 | Momentum entry after +0.49 jump to $0.51 (50¢); exit after 5 obs at $0.51 (50¢); PnL/contract $-0.0175 net of fee approx. |
| sharp_momentum_h5 | KXNFLRSHYDS-26DEC27CLEBAL-BALJHILL43-80 | NO | $0.01 (1¢) | $0.51 (50¢) | $-0.4957 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.51 (50¢); PnL/contract $-0.4957 net of fee approx. |
| sharp_momentum_h5 | KXNFLRSHYDS-26DEC27CLEBAL-BALJHILL43-80 | YES | $0.51 (50¢) | $0.51 (50¢) | $-0.0175 | Momentum entry after +0.49 jump to $0.51 (50¢); exit after 5 obs at $0.51 (50¢); PnL/contract $-0.0175 net of fee approx. |
| sharp_momentum_h5 | KXNFLTOTAL-26DEC27SFKC-55 | NO | $0.09 (9¢) | $0.10 (10¢) | $-0.0107 | Momentum entry after -0.11 jump to $0.09 (9¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0107 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-LSU | YES | $0.14 (14¢) | $0.03 (3¢) | $-0.1184 | Momentum entry after +0.11 jump to $0.14 (14¢); exit after 5 obs at $0.03 (3¢); PnL/contract $-0.1184 net of fee approx. |

_…plus 26656 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 23 of 372 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 3 | 0.0517 | 0.0 |
| 0.1-0.2 | 1 | 0.175 | 0.0 |
| 0.2-0.3 | 1 | 0.265 | 0.0 |
| 0.4-0.5 | 1 | 0.4 | 0.0 |
| 0.5-0.6 | 1 | 0.595 | 0.0 |
| 0.6-0.7 | 1 | 0.6 | 1.0 |
| 0.9-1.0 | 15 | 0.995 | 0.6 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 70 | 353 | 24 | 0.026 | 2446.0 |
| Cricket | 2 | 2 | 0 | 0.0 | 0.0 |
| Crypto | 249 | 4751 | 20 | 0.0111 | 1.0 |
| Economics | 41 | 518 | 0 | 0.0008 | 2446.0 |
| Elections/Politics | 146 | 9544 | 62 | 0.0051 | 1.0 |
| Esports | 87 | 2276 | 0 | 0.0002 | 1.0 |
| Finance | 119 | 240 | 3 | 0.0088 | 0.0 |
| Intl Hockey | 7 | 7 | 0 | 0.0 | 0.0 |
| Multivariate (MVE) | 24 | 54 | 0 | 0.0529 | 1.0 |
| NBA | 2619 | 24074 | 6286 | 0.0723 | 2.0 |
| NCAA Football | 37 | 1070 | 23 | 0.0196 | 1.0 |
| NCAA Men's Basketball | 10 | 69 | 0 | 0.0028 | 0.0 |
| NCAA Women's Basketball | 5 | 7 | 0 | 0.032 | 0.0 |
| NFL | 2140 | 60199 | 3062 | 0.0301 | 1.0 |
| NHL | 220 | 1199 | 60 | 0.0427 | 1.0 |
| Other | 1132 | 36387 | 54 | 0.0039 | 1.0 |
| Perps/Futures | 5 | 38 | 1 | 0.0113 | 5.0 |
| Politics | 2 | 46 | 0 | 0.0027 | 4.2 |
| Soccer | 146 | 256 | 11 | 0.0083 | 0.0 |
| Tennis | 29 | 165 | 59 | 0.1514 | 2.0 |
| Weather | 201 | 7501 | 44 | 0.0228 | 1.5 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXNBAGAME-26DEC27OKCHOU-HOU | 23:19:01 | 0.995 | $0.01 (0¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27OKCHOU-HOU) |
| KXNBAGAME-26DEC27ATLSAS-ATL | 02:32:15 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27ATLSAS-ATL) |
| KXMARMAD-27-LSU | 22:14:30 | -0.9615 | $0.99 (99¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXMARMAD-27-LSU) |
| KXGDPNOM-RUS26-2.2 | 22:46:30 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGDPNOM-RUS26-2.2) |
| KXNFLRSHYDS-26DEC27TENLV-LVMWASHINGTON4-30 | 22:46:05 | -0.945 | $0.95 (96¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNFLRSHYDS-26DEC27TENLV-LVMWASHINGTON4-30) |
| KXGDPNOM-RUS26-2.2 | 01:44:27 | -0.936 | $0.97 (97¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGDPNOM-RUS26-2.2) |
| KXGDPNOM-RUS26-2.2 | 22:14:30 | 0.8945 | $0.01 (1¢) → $0.90 (90¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGDPNOM-RUS26-2.2) |
| KXRAIN-26DEC28-SLC | 02:32:15 | -0.89 | $1.00 (100¢) → $0.11 (11¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Salt%20Lake%20City%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXRAIN-26DEC28-SLC) |
| KXNBASPREAD-26DEC27OKCHOU-OKC7 | 22:46:05 | 0.88 | $0.09 (9¢) → $0.97 (97¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27OKCHOU-OKC7) |
| KXNBASPREAD-26DEC27OKCHOU-OKC5 | 22:46:06 | 0.875 | $0.12 (12¢) → $0.99 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27OKCHOU-OKC5) |
| KXNBASPREAD-26DEC27OKCHOU-OKC9 | 22:46:07 | 0.865 | $0.06 (6¢) → $0.92 (92¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27OKCHOU-OKC9) |
| KXNBASPREAD-26DEC27PORDET-DET8 | 02:32:37 | -0.86 | $0.87 (87¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27PORDET-DET8) |
| KXNFLFIRSTTD-26DEC27JACDAL-JACBTUTEN33 | 01:44:27 | 0.855 | $0.14 (14¢) → $0.99 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNFLFIRSTTD-26DEC27JACDAL-JACBTUTEN33) |
| KXMARMAD-27-LSU | 22:14:29 | 0.85 | $0.14 (14¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXMARMAD-27-LSU) |
| KXNFL1H-26DEC27SFKC-TIE | 22:46:09 | 0.845 | $0.15 (15¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNFL1H-26DEC27SFKC-TIE) |
| KXNBAGAME-26DEC27CHAMIA-CHA | 01:44:14 | 0.835 | $0.17 (16¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27CHAMIA-CHA) |
| KXHIGHNY-26DEC28-B52.5 | 01:44:14 | 0.83 | $0.09 (9¢) → $0.92 (92¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2052-53%C2%B0%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC28-B52.5) |
| KXNFLRSHYDS-26DEC27SFKC-KCEJOHNSON10-20 | 23:19:32 | 0.825 | $0.16 (16¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNFLRSHYDS-26DEC27SFKC-KCEJOHNSON10-20) |
| KXNBASPREAD-26DEC27PORDET-DET9 | 02:32:35 | -0.825 | $0.84 (84¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27PORDET-DET9) |
| KXNBAGAME-26DEC27BKNNYK-BKN | 01:44:14 | 0.82 | $0.18 (18¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27BKNNYK-BKN) |
| KXNBASPREAD-26DEC27OKCHOU-OKC3 | 22:46:15 | 0.815 | $0.17 (18¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27OKCHOU-OKC3) |
| KXNBAGAME-26DEC27MILORL-MIL | 01:44:14 | 0.815 | $0.18 (18¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Milwaukee%20wins%20Kalshi%20KXNBAGAME-26DEC27MILORL-MIL) |
| KXNBASPREAD-26DEC27OKCHOU-OKC11 | 22:46:04 | 0.805 | $0.04 (4¢) → $0.84 (84¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27OKCHOU-OKC11) |
| KXNBASPREAD-26DEC27PORDET-DET10 | 02:32:36 | -0.805 | $0.82 (82¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBASPREAD-26DEC27PORDET-DET10) |
| KXNBAGAME-26DEC27WASCLE-WAS | 01:44:14 | 0.8 | $0.20 (20¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBAGAME-26DEC27WASCLE-WAS) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 32, "ok": 24, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=6660, mean PnL/contract $-0.1588) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=6660, mean PnL/contract $+0.1327) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
3. Calibration join is only n=23 resolved tickers — collect >=200 resolutions before trusting any price bucket; which series resolve fastest?
4. What is the measured rho between same-game player-prop legs on official NBA/NCAA logs, and does the assumed pace rho=0.10 over/under-price 9-of-10 parlays vs the naive product?
5. Do injury-report revisions (status changes between consecutive PDFs) precede >=$0.10 price moves in the linked Kalshi market within 60 minutes? (Needs the Actions injury-diff pipeline + joined timestamps.)
6. How much of the estimator disagreement on scheduled games is driven by rest/travel vs roster strength — ablate Estimator B inputs one at a time on official schedules.
7. What fee schedule does the demo account actually charge (ceil to cents)? Re-derive EV pennies before any High-tier (1.00u) stake is justified by a $0.05 EV threshold.
8. For weather markets: do NWS forecast revisions lead Kalshi prices, or lag them? Event-study with revision timestamps joined to KXHIGH/KXLOW price series.
9. Are sharp moves >=$0.10 mostly liquidity gaps (wide spread) or information jumps (tight spread)? Split backtest PnL by entry spread bucket.
10. Does the 1-unit ladder's disagreement thresholds (0.03/0.08) match the empirical disagreement distribution on live slates, or should tiers be re-cut by measured quantiles (pre-register v3 first)?

## Limitations & flagged for review
See `docs/sh_c57367ad_LIMITATIONS_AND_FLAGGED_REVIEW.md`. Headlines: sandbox egress blocks Kalshi/NWS/ESPN directly (GitHub Actions is the live path); seed slate is synthetic (provenance hard-fails); fee formula is the canonical approximation pending demo-account verification; archive covers ~35h only.

_Paper/replay records are labeled as such everywhere. No real-money order is possible in this codebase: production hosts are hard-rejected by the canonical client._
