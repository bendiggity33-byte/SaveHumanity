# TRADE ANALYSIS & STRATEGY RESEARCH — sh_c57367ad

Generated 2027-01-02T13:14:17Z · Venue: **Kalshi DEMO only** (real-money trading is hard-disabled in code) · Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can justify entering a position in any sports market when >=75% of ten validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).

## Executive summary
- Auth check: `PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders`
- Price/time archive: 340146 rows, 12306 tickers, 16701 sharp moves (|Δ| >= $0.10).
- Research-replay trades: 44848; sports simulation evaluations: 4 (0 passed session rule — seed provenance blocks live betting by design).
- Ledger entries: 160, chain VERIFIED.

## Rankings by event type
| Event type | n | Settled n | Win rate | PnL total | ROI on stake |
|---|---|---|---|---|---|
| Commodities | 1236 | 0 | None | -14.8468 | -0.0184 |
| Cricket | 24 | 0 | None | -0.2136 | -0.0157 |
| Crypto | 620 | 0 | None | -7.512 | -0.0265 |
| Economics | 32 | 0 | None | -0.446 | -0.0205 |
| Elections/Politics | 744 | 0 | None | -6.94 | -0.0346 |
| Esports | 32 | 0 | None | -0.458 | -0.0299 |
| Finance | 148 | 0 | None | -2.0764 | -0.0307 |
| Golf | 4 | 0 | None | -0.0448 | -0.056 |
| Intl Basketball | 512 | 0 | None | -6.1016 | -0.0236 |
| Mentions | 8 | 0 | None | -0.1212 | -0.0412 |
| NBA | 24878 | 0 | None | -337.3782 | -0.0287 |
| NCAA Football | 3396 | 0 | None | -43.5632 | -0.0272 |
| NCAA Men's Basketball | 8716 | 0 | None | -128.3604 | -0.0293 |
| NCAA Women's Basketball | 64 | 0 | None | -0.7684 | -0.0249 |
| NFL | 496 | 0 | None | -5.4278 | -0.032 |
| NHL | 1316 | 0 | None | -14.108 | -0.0362 |
| Other | 876 | 0 | None | -9.6076 | -0.0279 |
| Perps/Futures | 60 | 0 | None | -0.8744 | -0.0226 |
| Soccer | 804 | 0 | None | -12.3052 | -0.0322 |
| Tennis | 144 | 0 | None | -2.2068 | -0.0278 |
| Weather | 738 | 0 | None | -6.881 | -0.0217 |

## Rankings by strategy (best performing signals only)
| Strategy | n | Settled n | Win rate | Mean PnL/contract | PnL total | ROI |
|---|---|---|---|---|---|---|
| sharp_momentum_h20 | 11149 | 0 | None | -0.1499 | -1671.7909 | -0.3177 |
| sharp_momentum_h5 | 11149 | 0 | None | -0.1561 | -1740.3969 | -0.3307 |
| sharp_momentum_h5_quoted | 126 | 0 | None | -0.0372 | -4.6894 | -0.0814 |
| sharp_reversion_h20 | 11149 | 0 | None | 0.1231 | 1372.7611 | 0.2608 |
| sharp_reversion_h5 | 11149 | 0 | None | 0.1293 | 1441.3671 | 0.2739 |
| sharp_reversion_h5_quoted | 126 | 0 | None | 0.0199 | 2.5076 | 0.0435 |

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
| sharp_momentum_h5 | KXNCAAFSPREAD-26DEC31SMUUCLA-SMU15 | YES | $0.50 (50¢) | $0.04 (4¢) | $-0.4825 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4825 net of fee approx. |
| sharp_momentum_h5 | KXNCAAFSPREAD-26DEC31SMUUCLA-SMU15 | NO | $0.04 (4¢) | $0.03 (3¢) | $+0.0026 | Momentum entry after -0.46 jump to $0.04 (4¢); exit after 5 obs at $0.03 (3¢); PnL/contract $+0.0026 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | NO | $0.49 (50¢) | $0.50 (50¢) | $-0.0225 | Momentum entry after -0.17 jump to $0.49 (50¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.0225 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | YES | $0.67 (67¢) | $0.50 (50¢) | $-0.1855 | Momentum entry after +0.17 jump to $0.67 (67¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.1855 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | NO | $0.50 (50¢) | $0.01 (2¢) | $+0.4675 | Momentum entry after -0.17 jump to $0.50 (50¢); exit after 5 obs at $0.01 (2¢); PnL/contract $+0.4675 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | YES | $0.67 (67¢) | $0.01 (2¢) | $-0.6705 | Momentum entry after +0.17 jump to $0.67 (67¢); exit after 4 obs at $0.01 (2¢); PnL/contract $-0.6705 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | NO | $0.50 (50¢) | $0.01 (2¢) | $+0.4675 | Momentum entry after -0.17 jump to $0.50 (50¢); exit after 3 obs at $0.01 (2¢); PnL/contract $+0.4675 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | YES | $0.67 (66¢) | $0.01 (2¢) | $-0.6656 | Momentum entry after +0.17 jump to $0.67 (66¢); exit after 2 obs at $0.01 (2¢); PnL/contract $-0.6656 net of fee approx. |
| sharp_momentum_h5 | KXNBA3PT-26DEC31LACCLE-LACAGORDON32-2 | NO | $0.50 (50¢) | $0.01 (2¢) | $+0.4675 | Momentum entry after -0.17 jump to $0.50 (50¢); exit after 1 obs at $0.01 (2¢); PnL/contract $+0.4675 net of fee approx. |
| sharp_momentum_h5 | KXSAUDIPLTOTAL-26DEC31AKHHAZ-4 | YES | $0.41 (41¢) | $0.43 (43¢) | $+0.0031 | Momentum entry after +0.18 jump to $0.41 (41¢); exit after 5 obs at $0.43 (43¢); PnL/contract $+0.0031 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-REMA | YES | $0.51 (50¢) | $0.02 (2¢) | $-0.5025 | Momentum entry after +0.48 jump to $0.51 (50¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.5025 net of fee approx. |
| sharp_momentum_h5 | KXPRESNOMD-28-REMA | NO | $0.02 (2¢) | $0.02 (2¢) | $-0.0016 | Momentum entry after -0.48 jump to $0.02 (2¢); exit after 5 obs at $0.02 (2¢); PnL/contract $-0.0016 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-ARK | YES | $0.50 (50¢) | $0.01 (0¢) | $-0.5135 | Momentum entry after +0.49 jump to $0.50 (50¢); exit after 5 obs at $0.01 (0¢); PnL/contract $-0.5135 net of fee approx. |
| sharp_momentum_h5 | KXMARMAD-27-ARK | NO | $0.01 (0¢) | $0.01 (1¢) | $-0.0013 | Momentum entry after -0.50 jump to $0.01 (0¢); exit after 5 obs at $0.01 (1¢); PnL/contract $-0.0013 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-27JAN03DETCHI-DET15 | YES | $0.50 (50¢) | $0.04 (4¢) | $-0.4775 | Momentum entry after +0.46 jump to $0.50 (50¢); exit after 5 obs at $0.04 (4¢); PnL/contract $-0.4775 net of fee approx. |
| sharp_momentum_h5 | KXNFLSPREAD-27JAN03DETCHI-DET15 | NO | $0.05 (5¢) | $0.04 (4¢) | $+0.0017 | Momentum entry after -0.45 jump to $0.05 (5¢); exit after 5 obs at $0.04 (4¢); PnL/contract $+0.0017 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | NO | $0.50 (50¢) | $0.50 (50¢) | $-0.0175 | Momentum entry after -0.13 jump to $0.50 (50¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.0175 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | YES | $0.63 (63¢) | $0.63 (63¢) | $-0.0163 | Momentum entry after +0.13 jump to $0.63 (63¢); exit after 5 obs at $0.63 (63¢); PnL/contract $-0.0163 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | NO | $0.50 (50¢) | $0.63 (63¢) | $-0.1475 | Momentum entry after -0.13 jump to $0.50 (50¢); exit after 5 obs at $0.63 (63¢); PnL/contract $-0.1475 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | YES | $0.63 (63¢) | $0.50 (50¢) | $-0.1463 | Momentum entry after +0.13 jump to $0.63 (63¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.1463 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | NO | $0.50 (50¢) | $0.63 (63¢) | $-0.1475 | Momentum entry after -0.13 jump to $0.50 (50¢); exit after 5 obs at $0.63 (63¢); PnL/contract $-0.1475 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | YES | $0.63 (63¢) | $0.50 (50¢) | $-0.1463 | Momentum entry after +0.13 jump to $0.63 (63¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.1463 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | NO | $0.50 (50¢) | $0.63 (63¢) | $-0.1475 | Momentum entry after -0.13 jump to $0.50 (50¢); exit after 5 obs at $0.63 (63¢); PnL/contract $-0.1475 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | YES | $0.63 (63¢) | $0.50 (50¢) | $-0.1463 | Momentum entry after +0.13 jump to $0.63 (63¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.1463 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | NO | $0.50 (50¢) | $0.63 (63¢) | $-0.1475 | Momentum entry after -0.13 jump to $0.50 (50¢); exit after 5 obs at $0.63 (63¢); PnL/contract $-0.1475 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QSPREAD-26DEC31LALNOP-NOP3 | YES | $0.63 (63¢) | $0.50 (50¢) | $-0.1463 | Momentum entry after +0.13 jump to $0.63 (63¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.1463 net of fee approx. |
| sharp_momentum_h5 | KXNCAAFSPREAD-26DEC31SMUUCLA-UCLA11 | YES | $0.98 (98¢) | $0.99 (100¢) | $+0.0136 | Momentum entry after +0.48 jump to $0.98 (98¢); exit after 5 obs at $0.99 (100¢); PnL/contract $+0.0136 net of fee approx. |
| sharp_momentum_h5 | KXINXU-26DEC31H1600-T7224.9999 | NO | $0.69 (68¢) | $0.69 (70¢) | $-0.0251 | Momentum entry after -0.10 jump to $0.69 (68¢); exit after 5 obs at $0.69 (70¢); PnL/contract $-0.0251 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | YES | $0.50 (50¢) | $0.50 (50¢) | $-0.0175 | Momentum entry after +0.40 jump to $0.50 (50¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.0175 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | NO | $0.10 (10¢) | $0.10 (10¢) | $-0.0066 | Momentum entry after -0.40 jump to $0.10 (10¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0066 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | YES | $0.50 (50¢) | $0.50 (50¢) | $-0.0175 | Momentum entry after +0.40 jump to $0.50 (50¢); exit after 5 obs at $0.50 (50¢); PnL/contract $-0.0175 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | NO | $0.10 (10¢) | $0.10 (10¢) | $-0.0066 | Momentum entry after -0.40 jump to $0.10 (10¢); exit after 5 obs at $0.10 (10¢); PnL/contract $-0.0066 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | YES | $0.50 (50¢) | $0.10 (10¢) | $-0.4125 | Momentum entry after +0.40 jump to $0.50 (50¢); exit after 3 obs at $0.10 (10¢); PnL/contract $-0.4125 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | NO | $0.10 (10¢) | $0.10 (10¢) | $-0.0066 | Momentum entry after -0.40 jump to $0.10 (10¢); exit after 2 obs at $0.10 (10¢); PnL/contract $-0.0066 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-62 | YES | $0.50 (50¢) | $0.10 (10¢) | $-0.4125 | Momentum entry after +0.40 jump to $0.50 (50¢); exit after 1 obs at $0.10 (10¢); PnL/contract $-0.4125 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-56 | YES | $0.50 (50¢) | $0.41 (41¢) | $-0.1075 | Momentum entry after +0.27 jump to $0.50 (50¢); exit after 5 obs at $0.41 (41¢); PnL/contract $-0.1075 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-56 | NO | $0.23 (23¢) | $0.68 (68¢) | $-0.4624 | Momentum entry after -0.27 jump to $0.23 (23¢); exit after 5 obs at $0.68 (68¢); PnL/contract $-0.4624 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-56 | YES | $0.41 (41¢) | $0.23 (23¢) | $-0.1969 | Momentum entry after +0.18 jump to $0.41 (41¢); exit after 5 obs at $0.23 (23¢); PnL/contract $-0.1969 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-56 | NO | $0.23 (23¢) | $0.23 (23¢) | $-0.0124 | Momentum entry after -0.27 jump to $0.23 (23¢); exit after 4 obs at $0.23 (23¢); PnL/contract $-0.0124 net of fee approx. |
| sharp_momentum_h5 | KXNBA4QTOTAL-26DEC31LALNOP-56 | YES | $0.41 (41¢) | $0.23 (23¢) | $-0.1969 | Momentum entry after +0.18 jump to $0.41 (41¢); exit after 3 obs at $0.23 (23¢); PnL/contract $-0.1969 net of fee approx. |

_…plus 44808 more replay trades in the machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._

## Gate ablation (settled sports paper bets)
_No settled sports bets in this run; ablation appears once finals settle._

## Market calibration on resolved tickers (last price vs realized)
Joined 252 of 1823 resolutions to archive tickers.
| Last-price bucket | n | Mean last price | Empirical YES rate |
|---|---|---|---|
| 0.0-0.1 | 53 | 0.0317 | 0.0 |
| 0.1-0.2 | 11 | 0.1359 | 0.0 |
| 0.2-0.3 | 6 | 0.2425 | 0.0 |
| 0.3-0.4 | 67 | 0.3288 | 0.0149 |
| 0.4-0.5 | 3 | 0.4567 | 0.3333 |
| 0.5-0.6 | 7 | 0.5293 | 0.2857 |
| 0.7-0.8 | 2 | 0.7475 | 1.0 |
| 0.8-0.9 | 4 | 0.8425 | 0.75 |
| 0.9-1.0 | 99 | 0.9981 | 0.3737 |

## Time vs price relationships
| Category | Tickers | Obs | Sharp moves | Mean |step| | Median gap (s) |
|---|---|---|---|---|---|
| Commodities | 252 | 3772 | 335 | 0.0533 | 34.5 |
| Cricket | 14 | 207 | 6 | 0.0187 | 1.2 |
| Crypto | 639 | 19644 | 199 | 0.0198 | 1.0 |
| Culture | 1 | 2 | 0 | 0.0 | 15.0 |
| Economics | 262 | 10527 | 10 | 0.0031 | 1.0 |
| Elections/Politics | 154 | 36688 | 186 | 0.0041 | 1.0 |
| Esports | 757 | 21771 | 9 | 0.0003 | 1.0 |
| Finance | 242 | 675 | 80 | 0.05 | 1.0 |
| Golf | 3 | 25 | 3 | 0.2105 | 7.0 |
| Intl Basketball | 119 | 1106 | 212 | 0.1911 | 2.0 |
| Mentions | 7 | 18 | 3 | 0.0266 | 1.0 |
| Multivariate (MVE) | 32 | 64 | 3 | 0.0636 | 1.0 |
| NBA | 3950 | 75490 | 9719 | 0.0583 | 1.0 |
| NCAA Football | 911 | 42235 | 945 | 0.027 | 1.0 |
| NCAA Men's Basketball | 801 | 10868 | 3484 | 0.095 | 2.5 |
| NCAA Women's Basketball | 145 | 3065 | 19 | 0.0115 | 1.0 |
| NFL | 1331 | 36229 | 181 | 0.0138 | 1.0 |
| NHL | 832 | 13936 | 397 | 0.034 | 1.0 |
| Other | 944 | 36532 | 302 | 0.0174 | 1.0 |
| Perps/Futures | 12 | 121 | 17 | 0.0435 | 1.0 |
| Politics | 2 | 3 | 0 | 0.005 | 5.0 |
| Soccer | 407 | 7889 | 371 | 0.019 | 1.0 |
| Tennis | 58 | 690 | 44 | 0.0448 | 1.0 |
| Weather | 431 | 14501 | 176 | 0.0202 | 2.0 |

Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):
| Ticker | Time (UTC) | Δ | Before → After | News search |
|---|---|---|---|---|
| KXHIGHNY-26DEC31-B42.5 | 22:18:31 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXHIGHNY-26DEC31-B42.5) |
| KXNBA-27-ATL | 22:27:54 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |
| KXNBAGAME-27JAN01SASWAS-WAS | 00:35:03 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Washington%20wins%20Kalshi%20KXNBAGAME-27JAN01SASWAS-WAS) |
| KXRAIN-27JAN01-WPB | 03:09:48 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20West%20Palm%20Beach%20on%20Jan%201%2C%202027%3F%20Kalshi%20KXRAIN-27JAN01-WPB) |
| KXRAIN-27JAN01-DAL | 21:58:37 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Dallas%20on%20Jan%201%2C%202027%3F%20Kalshi%20KXRAIN-27JAN01-DAL) |
| KXRAIN-27JAN02-CLL | 11:56:18 | 0.99 | $0.01 (1¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20College%20Station%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-CLL) |
| KXRAIN-27JAN02-CLL | 12:25:00 | -0.99 | $1.00 (100¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20College%20Station%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-CLL) |
| KXNBA-27-ATL | 22:27:14 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |
| KXRAIN-27JAN02-PVD | 11:56:18 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Providence%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-PVD) |
| KXRAIN-27JAN02-NOLA | 11:56:18 | 0.985 | $0.01 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20New%20Orleans%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-NOLA) |
| KXNBA-27-CLE | 11:56:18 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-CLE) |
| KXNBA-27-CLE | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-CLE) |
| KXNBA-27-TOR | 11:56:18 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-TOR) |
| KXNBA-27-TOR | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-TOR) |
| KXNBA-27-DAL | 11:56:18 | 0.98 | $0.02 (2¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-DAL) |
| KXGOLD15M-26DEC311115-15 | 16:12:05 | -0.98 | $0.99 (99¢) → $0.01 (1¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXGOLD15M-26DEC311115-15) |
| KXNBA-27-POR | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-POR) |
| KXNBA-27-ATL | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |
| KXRAIN-27JAN02-PVD | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Providence%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-PVD) |
| KXRAIN-27JAN02-NOLA | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20New%20Orleans%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-NOLA) |
| KXRAIN-27JAN02-CLT | 12:25:00 | -0.98 | $1.00 (100¢) → $0.02 (2¢) | [search](https://www.google.com/search?q=Will%20it%20rain%20in%20Charlotte%20on%20Jan%202%2C%202027%3F%20Kalshi%20KXRAIN-27JAN02-CLT) |
| KXNBA-27-DEN | 11:56:18 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-DEN) |
| KXNBA-27-DAL | 12:25:00 | -0.97 | $1.00 (100¢) → $0.03 (3¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-DAL) |
| KXNBA-27-POR | 11:56:18 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-POR) |
| KXNBA-27-ATL | 11:56:18 | 0.97 | $0.03 (3¢) → $1.00 (100¢) | [search](https://www.google.com/search?q=%20Kalshi%20KXNBA-27-ATL) |

## Weather markets
- Seed-demo event study (synthetic, method only): {"ticker": "KXHIGH-SEED-DEMO", "threshold": 60.0, "unit": "F", "station": "SEED-STATION", "revisions": [{"offset_s": -7200, "forecast_value": 58.5}, {"offset_s": -3600, "forecast_value": 61.0}, {"offset_s": -10, "forecast_value": 60.2}], "final_forecast": 60.2, "forecast_outcome_over": true, "revision_range": 2.5, "note": "SYNTHETIC demo for method validation only \u2014 not a market observation."}
- Real NWS fetch census from collected file: {"attempts": 64, "ok": 56, "failed": 8, "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).

## Parlays (9-of-10 legs, copula vs naive)
- Legs: Sam Synthetic 56 over 12 (p=0.587, 10/10); Morgan Synthetic 55 over 16 (p=0.559, 9/10); Drew Example 13 over 23 (p=0.542, 9/10); Jamie Example 25 over 23 (p=0.537, 10/10)
- Naive product = **0.0954** · Gaussian-copula (rho=0.1) = **0.1210** over 20000 draws. Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration on official player logs; canonical simulation measures rho from shared pace directly).

## Open questions (answer these to materially increase performance)
1. Does the momentum sharp-move replay (n=11149, mean PnL/contract $-0.1561) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=11149, mean PnL/contract $+0.1293) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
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
