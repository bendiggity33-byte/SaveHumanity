# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2026-12-30T07:53:28Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 368679 rows, 11607 tickers, 13015 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 32030; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 130, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 364 | 0 | None | -3.1792 | -0.0168 |
| Cricket | 68 | 0 | None | -0.7172 | -0.0191 |
| Crypto | 864 | 0 | None | -10.6944 | -0.0282 |
| Economics | 12 | 0 | None | -0.2 | -0.0329 |
| Elections/Politics | 688 | 0 | None | -6.3096 | -0.0355 |
| Esports | 4 | 0 | None | -0.0636 | -0.0245 |
| Finance | 2346 | 0 | None | -32.5406 | -0.0261 |
| Intl Basketball | 544 | 0 | None | -7.242 | -0.0293 |
| Intl Hockey | 8 | 0 | None | -0.0252 | -0.0064 |
| Multivariate (MVE) | 8 | 0 | None | -0.1276 | -0.0404 |
| NBA | 10432 | 0 | None | -145.3762 | -0.0311 |
| NCAA Football | 5424 | 0 | None | -74.4212 | -0.0289 |
| NCAA Men's Basketball | 5208 | 0 | None | -70.4808 | -0.0278 |
| NCAA Women's Basketball | 144 | 0 | None | -1.6632 | -0.0272 |
| NFL | 3488 | 0 | None | -38.9132 | -0.0322 |
| NHL | 876 | 0 | None | -9.8652 | -0.0367 |
| Other | 1000 | 0 | None | -11.4552 | -0.0273 |
| Perps/Futures | 52 | 0 | None | -0.596 | -0.0147 |
| Soccer | 156 | 0 | None | -1.8108 | -0.0247 |
| Tennis | 72 | 0 | None | -0.9548 | -0.0262 |
| Weather | 272 | 0 | None | -2.7788 | -0.0194 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 7982 | 0 | None | -0.1511 | -1206.4382 | -0.3379 |
| sharp_momentum_h5 | 7982 | 0 | None | -0.1768 | -1411.4302 | -0.3953 |
| sharp_momentum_h5_quoted | 51 | 0 | None | 0.0046 | 0.2357 | 0.01 |
| sharp_reversion_h20 | 7982 | 0 | None | 0.1249 | 997.1601 | 0.2792 |
| sharp_reversion_h5 | 7982 | 0 | None | 0.1506 | 1202.1521 | 0.3367 |
| sharp_reversion_h5_quoted | 51 | 0 | None | -0.0215 | -1.0943 | -0.0465 |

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
| sharp_momentum_h5 | KXLLM1-26DEC31-GOOG | YES | $0.40 (40¢) | $0.14 (14¢) | $-0.2798 | Momentum entry after +0.26 jump to $0.40 (40¢); exit after 5 obs at $0.14 (14¢); PnL/contract $-0.2798 net of fee approx. |
| sharp_momentum_h5 | KXLLM1-26DEC31-GOOG | NO | $0.13 (13¢) | $0.14 (14¢) | $-0.0182 | Momentum entry after -0.27 jump to $0.13 (13¢); exit after 5 obs at $0.14 (14¢); PnL/contract $-0.0182 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | NO | $0.46 (46¢) | $0.89 (89¢) | $-0.4524 | Momentum entry after -0.43 jump to $0.46 (46¢); exit after 5 obs at $0.89 (89¢); PnL/contract $-0.4524 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | YES | $0.89 (89¢) | $0.46 (46¢) | $-0.4419 | Momentum entry after +0.43 jump to $0.89 (89¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.4419 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | NO | $0.46 (46¢) | $0.89 (89¢) | $-0.4524 | Momentum entry after -0.43 jump to $0.46 (46¢); exit after 5 obs at $0.89 (89¢); PnL/contract $-0.4524 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | YES | $0.89 (89¢) | $0.46 (46¢) | $-0.4419 | Momentum entry after +0.43 jump to $0.89 (89¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.4419 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | NO | $0.46 (46¢) | $0.89 (89¢) | $-0.4524 | Momentum entry after -0.43 jump to $0.46 (46¢); exit after 5 obs at $0.89 (89¢); PnL/contract $-0.4524 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | YES | $0.89 (89¢) | $0.46 (46¢) | $-0.4419 | Momentum entry after +0.43 jump to $0.89 (89¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.4419 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | NO | $0.46 (46¢) | $0.90 (90¢) | $-0.4574 | Momentum entry after -0.43 jump to $0.46 (46¢); exit after 5 obs at $0.90 (90¢); PnL/contract $-0.4574 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | YES | $0.89 (89¢) | $0.46 (46¢) | $-0.4419 | Momentum entry after +0.43 jump to $0.89 (89¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.4419 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | NO | $0.46 (46¢) | $0.91 (90¢) | $-0.4674 | Momentum entry after -0.43 jump to $0.46 (46¢); exit after 5 obs at $0.91 (90¢); PnL/contract $-0.4674 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28STETCARK-CARK | YES | $0.89 (89¢) | $0.46 (46¢) | $-0.4419 | Momentum entry after +0.43 jump to $0.89 (89¢); exit after 5 obs at $0.46 (46¢); PnL/contract $-0.4419 net of fee approx. |
| sharp_momentum_h5 | KXNFLSBOUTCOME-27-CARJAC | YES | $0.50 (50¢) | $0.00 (0¢) | $-0.5145 | Momentum entry after +0.50 jump to $0.50 (50¢); exit after 5 obs at $0.00 (0¢); PnL/contract $-0.5145 net of fee approx. |
| sharp_momentum_h5 | KXNFLSBOUTCOME-27-CARJAC | NO | $0.00 (0¢) | $0.01 (0¢) | $-0.0022 | Momentum entry after -0.50 jump to $0.00 (0¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.0022 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-BUFDET | YES | $0.50 (50¢) | $0.05 (5¢) | $-0.4675 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.05 (5¢); PnL/contract $-0.4675 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-BUFDET | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0030 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0030 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-BUFDET | YES | $0.50 (50¢) | $0.04 (4¢) | $-0.4775 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4775 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-BUFDET | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0027 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0027 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-CLE | YES | $0.50 (50¢) | $0.01 (2¢) | $-0.5025 | Momentum entry after +0.48 jump to $0.50 (50¢); exit after 5 obs at $0.01 (2¢); PnL/contract $-0.5025 net of fee approx. |
| sharp_momentum_h5 | KXNBA-27-CLE | NO | $0.01 (2¢) | $0.02 (2¢) | $-0.0060 | Momentum entry after -0.48 jump to $0.01 (2¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.0060 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | YES | $0.50 (50¢) | $0.01 (0¢) | $-0.5125 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.5125 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | NO | $0.01 (0¢) | $0.01 (1¢) | $-0.0053 | Momentum entry after -0.49 jump to $0.01 (0¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0053 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5075 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5075 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | NO | $0.01 (1¢) | $0.01 (0¢) | $+0.0043 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (0¢); PnL/contract $+0.0043 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | YES | $0.50 (50¢) | $0.01 (0¢) | $-0.5125 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.5125 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-EWAR | NO | $0.01 (0¢) | $0.01 (1¢) | $-0.0053 | Momentum entry after -0.49 jump to $0.01 (0¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0053 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28MVSUTTU-MVSU | NO | $0.08 (8¢) | $0.08 (8¢) | $-0.0049 | Momentum entry after -0.45 jump to $0.08 (8¢); exit after 2 obs at $0.08 (8¢); PnL/contract $-0.0049 net of fee approx. |
| sharp_momentum_h5 | KXNCAAMBGAME-26DEC28MVSUTTU-MVSU | YES | $0.52 (52¢) | $0.08 (8¢) | $-0.4625 | Momentum entry after +0.45 jump to $0.52 (52¢); exit after 1 obs at $0.08 (8¢); PnL/contract $-0.4625 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC28NYGDET-DET21 | YES | $0.50 (50¢) | $0.14 (14¢) | $-0.3775 | Momentum entry after +0.35 jump to $0.50 (50¢); exit after 2 obs at $0.14 (14¢); PnL/contract $-0.3775 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-26DEC28NYGDET-DET21 | NO | $0.13 (13¢) | $0.14 (14¢) | $-0.0179 | Momentum entry after -0.37 jump to $0.13 (13¢); exit after 1 obs at $0.14 (14¢); PnL/contract $-0.0179 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-RW | YES | $0.81 (81¢) | $0.04 (4¢) | $-0.7806 | Momentum entry after +0.77 jump to $0.81 (81¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.7806 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-RW | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0039 | Momentum entry after -0.77 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0039 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-RW | YES | $0.41 (41¢) | $0.04 (4¢) | $-0.3809 | Momentum entry after +0.36 jump to $0.41 (41¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.3809 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-RW | NO | $0.04 (4¢) | $0.04 (4¢) | $-0.0039 | Momentum entry after -0.36 jump to $0.04 (4¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.0039 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-DENMIN | YES | $0.50 (50¢) | $0.01 (0¢) | $-0.5125 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.5125 net of fee approx. |
| sharp_momentum_h5 | KXNFLMATCHUP-27SB-DENMIN | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0007 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0007 net of fee approx. |
| sharp_momentum_h5 | KXNFLTD-26DEC28NYGDET-DETJGIBBS0-3 | YES | $0.27 (27¢) | $0.26 (26¢) | $-0.0238 | Momentum entry after +0.17 jump to $0.27 (27¢); exit after 5 obs at $0.26 (26¢); PnL/contract $-0.0238 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-AOC | YES | $0.50 (50¢) | $0.01 (1¢) | $-0.5100 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.5100 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-AOC | NO | $0.01 (1¢) | $0.01 (1¢) | $-0.0010 | Momentum entry after -0.49 jump to $0.01 (1¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0010 net of fee approx. |
| sharp_momentum_h5 | KXNFLCOTY-27-JOHAR | NO | $0.02 (2¢) | $0.03 (3¢) | $-0.0114 | Momentum entry after -0.15 jump to $0.02 (2¢); exit after 5 obs at $0.03 (3¢); PnL/contract $-0.0114 net of fee approx. |

_…plus 31990 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 117 of 845 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 18 | 0.0236 | 0.0 |
| 0.1-0.2 | 2 | 0.145 | 0.0 |
| 0.3-0.4 | 28 | 0.3496 | 0.0 |
| 0.5-0.6 | 5 | 0.508 | 0.4 |
| 0.6-0.7 | 1 | 0.625 | 1.0 |
| 0.7-0.8 | 1 | 0.75 | 1.0 |
| 0.8-0.9 | 2 | 0.85 | 1.0 |
| 0.9-1.0 | 60 | 0.998 | 0.3333 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 354 | 2001 | 101 | 0.0226 | 1.0 |
| Cricket | 18 | 513 | 21 | 0.0386 | 1.0 |
| Crypto | 1301 | 24184 | 266 | 0.0095 | 0.0 |
| Economics | 2570 | 71102 | 6 | 0.0005 | 1.0 |
| Elections/Politics | 150 | 38220 | 172 | 0.004 | 1.0 |
| Esports | 252 | 4942 | 5 | 0.0009 | 1.0 |
| Finance | 648 | 2973 | 744 | 0.0818 | 12.0 |
| Golf | 2 | 32 | 0 | 0.0 | 1169.2 |
| Intl Basketball | 74 | 573 | 176 | 0.1627 | 5.2 |
| Intl Hockey | 8 | 41 | 2 | 0.0056 | 0.0 |
| Mentions | 2 | 5 | 0 | 0.0042 | 2.5 |
| Multivariate (MVE) | 46 | 93 | 5 | 0.0607 | 1.0 |
| NBA | 1645 | 24573 | 5368 | 0.085 | 2.0 |
| NCAA Football | 720 | 31096 | 1949 | 0.0536 | 1.0 |
| NCAA Men's Basketball | 694 | 5966 | 2120 | 0.1445 | 1.0 |
| NCAA Women's Basketball | 118 | 1040 | 44 | 0.0436 | 1.0 |
| NFL | 1181 | 63458 | 1169 | 0.037 | 1.0 |
| NHL | 391 | 4055 | 298 | 0.0601 | 6.0 |
| Other | 767 | 58928 | 383 | 0.0244 | 1.0 |
| Perps/Futures | 17 | 163 | 15 | 0.0287 | 1.5 |
| Politics | 3 | 13 | 0 | 0.0015 | 0.0 |
| Soccer | 221 | 2701 | 68 | 0.0505 | 0.5 |
| Tech/Science | 1 | 2 | 1 | 0.325 | 1.0 |
| Tennis | 60 | 879 | 26 | 0.0434 | 1.0 |
| Weather | 364 | 24039 | 76 | 0.0169 | 1.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXHIGHNY-26DEC29-T53 | 17:51:36 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%20%3E53%C2%B0%20on%20Dec%2029%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC29-T53) |
| KXHIGHNY-26DEC29-T53 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%20%3E53%C2%B0%20on%20Dec%2029%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC29-T53) |
| KXRAIN-26DEC28-CHI | 17:51:36 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Chicago%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXRAIN-26DEC28-CHI) |
| KXWTI-26DEC2818-T82.49 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2082.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T82.49) |
| KXWTI-26DEC2818-T81.99 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2081.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T81.99) |
| KXWTI-26DEC2818-T81.49 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2081.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T81.49) |
| KXWTI-26DEC2818-T80.99 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2080.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T80.99) |
| KXWTI-26DEC2818-T80.49 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2080.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T80.49) |
| KXWTI-26DEC2818-T79.99 | 23:28:59 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2079.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T79.99) |
| KXGDPNOM-RUS26-2.2 | 22:47:41 | -0.96 | $0.98 (98¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGDPNOM-RUS26-2.2) |
| KXGTA6UNITS-01JAN27-T39000000 | 22:48:02 | -0.96 | $0.99 (99¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGTA6UNITS-01JAN27-T39000000) |
| KXWTI-26DEC2818-T85.49 | 15:26:02 | 0.96 | $0.02 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2085.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T85.49) |
| KXWTI-26DEC2818-T83.99 | 15:26:02 | 0.96 | $0.02 (2¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.99) |
| KXGTA6UNITS-01JAN27-T39000000 | 22:48:02 | 0.95 | $0.04 (4¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGTA6UNITS-01JAN27-T39000000) |
| KXWTI-26DEC2818-T84.99 | 15:26:02 | 0.95 | $0.03 (3¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.99) |
| KXWTI-26DEC2818-T84.49 | 15:26:02 | 0.95 | $0.03 (3¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2084.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T84.49) |
| KXWTI-26DEC2818-T83.49 | 15:26:02 | 0.95 | $0.03 (3¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2083.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T83.49) |
| KXWTI-26DEC2818-T82.49 | 16:14:41 | -0.95 | $0.98 (98¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2082.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T82.49) |
| KXWTI-26DEC2818-T82.49 | 15:26:02 | 0.945 | $0.04 (4¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2082.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T82.49) |
| KXHIGHNY-26DEC28-B50.5 | 17:51:36 | 0.94 | $0.06 (6¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20the%20maximum%20temperature%20be%2050-51%C2%B0%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXHIGHNY-26DEC28-B50.5) |
| KXWTI-26DEC2818-T82.99 | 15:26:02 | 0.93 | $0.05 (5¢) → $0.98 (98¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2082.99%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T82.99) |
| KXNBATOTAL-26DEC28CLEBOS-248 | 03:35:19 | 0.91 | $0.08 (8¢) → $0.99 (99¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBATOTAL-26DEC28CLEBOS-248) |
| KXWTI-26DEC2818-T81.49 | 16:14:41 | -0.91 | $0.94 (94¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=Will%20the%20WTI%20crude%20oil%20settlement%20price%20be%20above%2081.49%20USD/Bbl%20on%20Dec%2028%2C%202026%3F%20Kalshi%20KXWTI-26DEC2818-T81.49) |
| KXNBATOTAL-26DEC28CLEBOS-250 | 03:35:18 | 0.905 | $0.07 (6¢) → $0.97 (97¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBATOTAL-26DEC28CLEBOS-250) |
| KXNFLTDPROT-26DEC28NYGDET-DETTMARTIN17-1 | 03:35:17 | 0.9 | $0.02 (2¢) → $0.92 (92¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNFLTDPROT-26DEC28NYGDET-DETTMARTIN17-1) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 48, "ok": 40, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=7982, mean PnL/contract $-0.1768) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=7982, mean PnL/contract $+0.1506) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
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
