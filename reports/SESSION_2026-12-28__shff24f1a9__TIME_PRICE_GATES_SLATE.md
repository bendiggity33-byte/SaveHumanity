# TIME-PRICE / WEATHER / GATE-ABLATION / SLATE — session arena/ff24f1a9 (Issue #261)

_Generated 2026-12-28T06:35:12.784636+00:00 from `data/savehumanity.db` (read-only). Labels: SETTLED = verified outcome · MARK = last tradable tick, unsettled · SEED = synthetic provenance · LIVE-SNAPSHOT = public Kalshi demo GET._

## 1. Time × price (price_ticks)
- Ticks: 36,181 total, 5,315 tradable (14.7%); tickers 26,733, with ≥5 tradable ticks 389.
- Window: 2026-12-26T01:15:13.767570+00:00 .. 2026-12-28T05:53:56.366451+00:00.
- price_moves flagged: 4,242, of which ≥$0.10: 4,242; news lookup NO_NEWS_FOUND: 3,804.
- **Finding:** most stored 'jumps' ride placeholder quotes (0/1, 0.01/1). Tradable filtering (0<bid≤ask<1, spread≤$0.20) is mandatory before any jump/news attribution — see Category table `tickers_with_ge_0.10_step`.

| Category | Rich tickers | Median tradable share | Median vol $/√h | Median lag-1 autocorr(Δmid) | Tickers w/ ≥$0.10 step |
|---|---|---|---|---|---|
| NBA | 314 | 0.8571 | 0.0084 | -0.4841 | 26 |
| NFL | 62 | 1.0 | 0.0048 | -0.3279 | 7 |
| NCAA Football | 10 | 1.0 | 0.0029 | -0.3757 | 0 |
| NCAA Men's Basketball | 2 | 0.9118 | 0.0016 | -0.6169 | 0 |
| Other | 1 | 1.0 | 0.0612 | -1.0 | 0 |

### Convergence by seconds-to-close (tradable ticks only)
| Bucket (s to close) | n | Mean |mid−0.5| | Mean |Δtick| |
|---|---|---|---|
| <3600s | 0 | — | — |
| 3600-21600s | 9 | 0.3789 | — |
| 21600-86400s | 0 | — | — |
| 86400-259200s | 3239 | 0.2487 | 0.0156 |
| >259200s | 2067 | 0.1841 | 0.0074 |

### Highest realized volatility (tradable, ≥5 ticks)
| Ticker | Cat | Vol $/√h | n trad | Span s | Net move | Max step | Autocorr |
|---|---|---|---|---|---|---|---|
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-4 | NBA | 0.502 | 5 | 8242.3 | 0.1 | 0.58 | -0.1501 |
| KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 0.2852 | 6 | 7235.7 | 0.57 | 0.44 | 0.9027 |
| KXNBAGAME-26DEC25OKCMIN-MIN | NBA | 0.2694 | 5 | 7235.7 | -0.575 | 0.44 | 0.7523 |
| KXNBAPRA-26DEC25DENGSW-GSWBWILLIAMS10-20 | NBA | 0.2392 | 7 | 8242.4 | -0.015 | 0.27 | -0.3729 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-5 | NBA | 0.1915 | 5 | 6076.1 | 0.13 | 0.165 | -0.5912 |
| KXNBAPTS-26DEC25OKCMIN-MINDDIVINCENZO0-15 | NBA | 0.1842 | 5 | 6076.1 | 0.165 | 0.155 | -0.5 |
| KXNBAPRA-26DEC25DENGSW-GSWBWILLIAMS10-15 | NBA | 0.1837 | 5 | 6097.1 | 0.42 | 0.24 | -0.5593 |
| KXNFLGAME-26DEC25LARSEA-SEA | NFL | 0.1728 | 7 | 8700.3 | 0.15 | 0.185 | -0.1733 |
| KXNBAGAME-26DEC25DENGSW-DEN | NBA | 0.1532 | 13 | 16943.1 | 0.35 | 0.25 | 0.188 |
| KXNBAGAME-26DEC25DENGSW-GSW | NBA | 0.1481 | 11 | 16943.1 | -0.355 | 0.255 | 0.1357 |
| KXNFLRSHYDS-26DEC25LARSEA-SEAJMIXON28-10 | NFL | 0.1334 | 5 | 6088.8 | 0.015 | 0.13 | -0.9317 |
| KXNBA3PT-26DEC25DENGSW-GSWBWILLIAMS10-1 | NBA | 0.1328 | 9 | 10851.9 | -0.41 | 0.19 | -0.2259 |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-6 | NBA | 0.1289 | 6 | 8242.3 | -0.015 | 0.155 | -0.654 |
| KXNBAPTS-26DEC25DENGSW-DENJMURRAY27-35 | NBA | 0.1231 | 9 | 11701.8 | 0.005 | 0.155 | -0.5983 |
| KXNFLRSHYDS-26DEC25LARSEA-SEAJMIXON28-15 | NFL | 0.1199 | 5 | 6088.8 | -0.115 | 0.12 | -0.9979 |

## 2. Weather forecast revisions → price
- weather_events=6, weather_actuals=0, Weather markets in DB=689.
- **Verdict:** SEED-ONLY provenance: every weather revision on file is SEED_SYNTHETIC; betas below describe the seed generator, not NWS->Kalshi transmission. Real study needs live NWS forecast+actual ingestion (flagged, not faked).
| Ticker | Sources | Revisions | β/°F 15m | n | corr | β/°F 1h | n | corr |
|---|---|---|---|---|---|---|---|---|
| KXHIGH-SEED-DEMO | SEED_SYNTHETIC | 18 | 0.0 | 3 | — | 0.0102 | 3 | 0.9791 |
- Attention (spec): weather is a first-class strategy family in the brief, but canonical ingestion today stores only the SEED generator. Live NWS forecast revisions + station actuals from the Actions runner are the blocking build (flagged in LIMITATIONS).

## 3. Validation-gate ablation (rule: BET iff ≥8/10 incl. hard gates)
- Signals: 193. Funnel (gates passed → signals): 5/10:8, 6/10:62, 7/10:74, 8/10:41, 9/10:7, 10/10:1
- Always-hard violations among BETs (PROVENANCE/RISK_LIMITS/below-8-of-10): **0** ✓ none
- Post-incident slate-hard AGREEMENT flags (legal when placed Dec-26, hard today): 11 signals — the fix that trade #1 (disagreement 0.52) motivated; kept as audit history, not counted as live violations.
- Gate failure counts: {'risk_limits': 151, 'edge_ev': 134, 'provenance': 104, 'liquidity': 102, 'agreement': 63, 'freshness': 23, 'edge_vs_market': 22}
- Sole-blocker near misses (would pass 8/10 if that one gate passed): {'would_pass_if_risk_limits_passed': 69, 'would_pass_if_edge_ev_passed': 60, 'would_pass_if_liquidity_passed': 33, 'would_pass_if_provenance_passed': 30, 'would_pass_if_agreement_passed': 17, 'would_pass_if_edge_vs_market_passed': 8, 'would_pass_if_freshness_passed': 5}
| Strategy | Signals | BETs | Passed-count hist |
|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | {6: 6, 7: 12, 8: 6} |
| SH-STRAT-001-fullgame-dual-estimator-v2 | 28 | 0 | {5: 6, 6: 11, 7: 10, 8: 1} |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | {6: 12, 8: 12} |
| SH-STRAT-002-player-prop-edge-z-v2 | 28 | 0 | {5: 2, 6: 12, 7: 8, 8: 6} |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | {6: 21, 7: 44, 8: 16, 9: 7, 10: 1} |
- Ablation = counterfactual only. Loosening a gate requires a NEW pre-registered strategy version; never edit thresholds to make historical rejects pass.

## 4. Standardized 1-unit confidence staking — signal audit (MARK, unsettled)
- 1 unit = $10.00 (1% of $1,000 bankroll). BET signals: 12. **Settlements in DB: 0** — MARK pnl is last-tradable-tick minus entry, fees excluded, NOT settlement. Zero settlements on file: staking performance is unproven until verified finals resolve.
| Signal | Ticker | Units | Entry $ | Last tradable mid | Mark PnL $ (unsettled) | Placed? |
|---|---|---|---|---|---|---|
| 81 | KXNBAGAME-26DEC25PHILAL-LAL | 0.25 | 0.02 | — | — | 1 |
| 82 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.25 | 0.39 | 0.955 | 3.39 | 2 |
| 84 | KXNBAGAME-26DEC26PHXDAL-PHX | 0.25 | 0.36 | 0.42 | 0.36 | 3 |
| 87 | KXNBAGAME-26DEC26MEMLAC-LAC | 0.25 | 0.25 | 0.235 | -0.15 | 4 |
| 88 | KXNBAGAME-26DEC26CHAATL-CHA | 0.25 | 0.37 | 0.335 | -0.21 | 5 |
| 101 | KXNBAGAME-26DEC27PHILAC-LAC | 0.25 | 0.29 | 0.185 | -0.84 | 6 |
| 103 | KXNBAGAME-26DEC27CHAMIA-CHA | 0.25 | 0.35 | 0.29000000000000004 | -0.42 | 7 |
| 105 | KXNBAGAME-26DEC27MILORL-MIL | 0.25 | 0.27 | 0.255 | -0.135 | 8 |
| 106 | KXNBAGAME-26DEC27OKCHOU-OKC | 0.25 | 0.29 | 0.305 | 0.12 | 9 |
| 110 | KXNBAGAME-26DEC28CLEBOS-CLE | 0.25 | 0.21 | 0.225 | 0.165 | 10 |
| 140 | KXNBAGAME-26DEC26TORORL-TOR | 0.25 | 0.41 | 0.395 | -0.09 | — |
| 176 | KXNBAGAME-26DEC29LACIND-LAC | 0.25 | 0.32 | 0.26 | -0.42 | — |

## 5. Best / worst trades & event types (SETTLED+exited only rank)
- Trades total 10, with realized PnL 2.
| # | Ticker | Cat | Contracts | Entry $ | Status | Outcome | PnL $ |
|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 6 | 0.39 | closed | — | 0.66 |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | 125 | 0.02 | closed | — | -1.25 |
| Event type | Trades | Realized n | PnL $ | Reliable (n≥5)? |
|---|---|---|---|---|
| NBA | 10 | 2 | -0.59 | False |

## 6. Daily slate 2026-12-28 → 2026-12-30 (price USD + seconds-to-close at ingest)
- Markets in window: 10321 (full-game '…wins': 68, tradable-quote full-game: 46, prop-like: 8505). By category: {'NBA': 7811, 'NCAA Football': 10, "NCAA Men's Basketball": 1, "NCAA Women's Basketball": 4, 'NFL': 2495}.
- player_game_stats rows: **0** → 9-of-10 parlay legs require per-player game logs; player_game_stats rows on file decide availability.

Tradable full-game markets (first 60):
| Ticker | Title | Bid $ | Ask $ | Mid $ | Spread $ | s-to-close @ingest | Close (UTC) |
|---|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC25DENGSW-DEN | Denver wins | 0.98 | 0.99 | 0.985 | 0.01 | 163954 | 2026-12-28T03:30:00Z |
| KXNBAGAME-26DEC25DENGSW-GSW | Golden State wins | 0.01 | 0.03 | 0.02 | 0.02 | 163954 | 2026-12-28T03:30:00Z |
| KXNBAGAME-26DEC26PORWAS-POR | Portland wins | 0.67 | 0.69 | 0.68 | 0.02 | 197094 | 2026-12-28T18:00:00Z |
| KXNBAGAME-26DEC26PORWAS-WAS | Washington wins | 0.32 | 0.33 | 0.325 | 0.01 | 197094 | 2026-12-28T18:00:00Z |
| KXNBAGAME-26DEC26CHAATL-ATL | Atlanta wins | 0.66 | 0.67 | 0.665 | 0.01 | 206094 | 2026-12-28T20:30:00Z |
| KXNBAGAME-26DEC26CHAATL-CHA | Charlotte wins | 0.33 | 0.34 | 0.335 | 0.01 | 206094 | 2026-12-28T20:30:00Z |
| KXNBAGAME-26DEC26INDUTA-IND | Indiana wins | 0.56 | 0.58 | 0.57 | 0.02 | 211494 | 2026-12-28T22:00:00Z |
| KXNBAGAME-26DEC26INDUTA-UTA | Utah wins | 0.43 | 0.44 | 0.435 | 0.01 | 211494 | 2026-12-28T22:00:00Z |
| KXNBAGAME-26DEC26NOPBKN-BKN | Brooklyn wins | 0.53 | 0.54 | 0.535 | 0.01 | 215094 | 2026-12-28T23:00:00Z |
| KXNBAGAME-26DEC26NOPBKN-NOP | New Orleans wins | 0.46 | 0.47 | 0.465 | 0.01 | 215094 | 2026-12-28T23:00:00Z |
| KXNBAGAME-26DEC26TORORL-ORL | Orlando wins | 0.6 | 0.61 | 0.605 | 0.01 | 218694 | 2026-12-29T00:00:00Z |
| KXNBAGAME-26DEC26TORORL-TOR | Toronto wins | 0.39 | 0.4 | 0.395 | 0.01 | 218694 | 2026-12-29T00:00:00Z |
| KXNBAGAME-26DEC26DETCHI-CHI | Chicago wins | 0.41 | 0.43 | 0.42 | 0.02 | 222294 | 2026-12-29T01:00:00Z |
| KXNBAGAME-26DEC26DETCHI-DET | Detroit wins | 0.58 | 0.6 | 0.59 | 0.02 | 222294 | 2026-12-29T01:00:00Z |
| KXNBAGAME-26DEC26PHXDAL-DAL | Dallas wins | 0.57 | 0.59 | 0.58 | 0.02 | 222294 | 2026-12-29T01:00:00Z |
| KXNBAGAME-26DEC26PHXDAL-PHX | Phoenix wins | 0.41 | 0.43 | 0.42 | 0.02 | 222294 | 2026-12-29T01:00:00Z |
| KXNBAGAME-26DEC26MEMLAC-LAC | Los Angeles C wins | 0.23 | 0.24 | 0.235 | 0.01 | 231294 | 2026-12-29T03:30:00Z |
| KXNBAGAME-26DEC26MEMLAC-MEM | Memphis wins | 0.75 | 0.76 | 0.755 | 0.01 | 231294 | 2026-12-29T03:30:00Z |
| KXNBAGAME-26DEC27OKCHOU-HOU | Houston wins | 0.7 | 0.71 | 0.705 | 0.01 | 292494 | 2026-12-29T20:30:00Z |
| KXNBAGAME-26DEC27OKCHOU-OKC | Oklahoma City wins | 0.3 | 0.31 | 0.305 | 0.01 | 292494 | 2026-12-29T20:30:00Z |
| KXNCAAFGAME-26DEC26UVANW-NW | Northwestern wins | 0.56 | 0.58 | 0.57 | 0.02 | 193494 | 2026-12-28T17:00:00Z |
| KXNCAAFGAME-26DEC26UVANW-UVA | Virginia wins | 0.42 | 0.44 | 0.43 | 0.02 | 193494 | 2026-12-28T17:00:00Z |
| KXNCAAFGAME-26DEC26JMUPITT-JMU | James Madison wins | 0.72 | 0.73 | 0.725 | 0.01 | 200694 | 2026-12-28T19:00:00Z |
| KXNCAAFGAME-26DEC26JMUPITT-PITT | Pittsburgh wins | 0.27 | 0.28 | 0.275 | 0.01 | 200694 | 2026-12-28T19:00:00Z |
| KXNCAAFGAME-26DEC26ILLUNC-ILL | Illinois wins | 0.27 | 0.28 | 0.275 | 0.01 | 206094 | 2026-12-28T20:30:00Z |
| KXNCAAFGAME-26DEC26ILLUNC-UNC | North Carolina wins | 0.72 | 0.73 | 0.725 | 0.01 | 206094 | 2026-12-28T20:30:00Z |
| KXNFLGAME-26DEC26CININD-CIN | Cincinnati wins | 0.79 | 0.8 | 0.795 | 0.01 | 209694 | 2026-12-28T21:30:00Z |
| KXNFLGAME-26DEC26CININD-IND | Indianapolis wins | 0.2 | 0.21 | 0.205 | 0.01 | 209694 | 2026-12-28T21:30:00Z |
| KXNFLGAME-26DEC26WASMIN-MIN | Minnesota wins | 0.75 | 0.76 | 0.755 | 0.01 | 222294 | 2026-12-29T01:00:00Z |
| KXNFLGAME-26DEC26WASMIN-WAS | Washington wins | 0.24 | 0.25 | 0.245 | 0.01 | 222294 | 2026-12-29T01:00:00Z |
| KXNFLGAME-26DEC27ARINO-ARI | Arizona wins | 0.27 | 0.28 | 0.275 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27ARINO-NO | New Orleans wins | 0.72 | 0.73 | 0.725 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27CARPIT-CAR | Carolina wins | 0.59 | 0.6 | 0.595 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27CARPIT-PIT | Pittsburgh wins | 0.4 | 0.41 | 0.405 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27CLEBAL-BAL | Baltimore wins | 0.6 | 0.61 | 0.605 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27CLEBAL-CLE | Cleveland wins | 0.38 | 0.39 | 0.385 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27LACMIA-LAC | Los Angeles C wins | 0.66 | 0.67 | 0.665 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27LACMIA-MIA | Miami wins | 0.32 | 0.33 | 0.325 | 0.01 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27NENYJ-NE | New England wins | 0.41 | 0.43 | 0.42 | 0.02 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27NENYJ-NYJ | New York J wins | 0.56 | 0.58 | 0.57 | 0.02 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27TBATL-ATL | Atlanta wins | 0.38 | 0.4 | 0.39 | 0.02 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27TBATL-TB | Tampa Bay wins | 0.6 | 0.62 | 0.61 | 0.02 | 283494 | 2026-12-29T18:00:00Z |
| KXNFLGAME-26DEC27TENLV-LV | Las Vegas wins | 0.59 | 0.6 | 0.595 | 0.01 | 294594 | 2026-12-29T21:05:00Z |
| KXNFLGAME-26DEC27TENLV-TEN | Tennessee wins | 0.42 | 0.43 | 0.425 | 0.01 | 294594 | 2026-12-29T21:05:00Z |
| KXNFLGAME-26DEC27SFKC-KC | Kansas City wins | 0.4 | 0.41 | 0.405 | 0.01 | 295794 | 2026-12-29T21:25:00Z |
| KXNFLGAME-26DEC27SFKC-SF | San Francisco wins | 0.59 | 0.6 | 0.595 | 0.01 | 295794 | 2026-12-29T21:25:00Z |

Placeholder-quote full-game sample (excluded from tradable stats — 0/1 quotes):
| Ticker | Title | Bid $ | Ask $ | Close (UTC) |
|---|---|---|---|---|
| KXNBAGAME-26DEC25OKCMIN-MIN | Minnesota wins | 0.99 | 1.0 | 2026-12-28T01:00:00Z |
| KXNBAGAME-26DEC25OKCMIN-OKC | Oklahoma City wins | 0.0 | 1.0 | 2026-12-28T01:00:00Z |
| KXNBAGAME-26DEC27BKNNYK-BKN | Brooklyn wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27BKNNYK-NYK | New York wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27CHAMIA-CHA | Charlotte wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27CHAMIA-MIA | Miami wins | 0.0 | 0.35 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27MILORL-MIL | Milwaukee wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27MILORL-ORL | Orlando wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27UTASAC-SAC | Sacramento wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |
| KXNBAGAME-26DEC27UTASAC-UTA | Utah wins | 0.0 | 1.0 | 2026-12-29T23:00:00Z |

Prop-like sample (first 15; full prop economics need game logs — see §7 Q6):
| Ticker | Title | Bid $ | Ask $ | s-to-close @ingest |
|---|---|---|---|---|
| KXNBA2D-26DEC25OKCMIN-MINTLYLES41 | Trey Lyles: Double Double | 0.0 | 0.0 | 176264 |
| KXNBA2DPROT-26DEC25OKCMIN-MINTLYLES41 | Trey Lyles: Double Double | 0.0 | 0.0 | 176264 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1 | Donte DiVincenzo: 1+ threes | 0.01 | 1.0 | 168647 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-2 | Donte DiVincenzo: 2+ threes | 0.56 | 1.0 | 164666 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-3 | Donte DiVincenzo: 3+ threes | 0.99 | 1.0 | 163199 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-4 | Donte DiVincenzo: 4+ threes | 0.99 | 1.0 | 163199 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-5 | Donte DiVincenzo: 5+ threes | 0.0 | 0.04 | 163199 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-6 | Donte DiVincenzo: 6+ threes | 0.0 | 0.01 | 163199 |
| KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-1 | Isaiah Hartenstein: 1+ threes | 0.01 | 1.0 | 184738 |
| KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-2 | Isaiah Hartenstein: 2+ threes | 0.01 | 0.08 | 184738 |
| KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-3 | Isaiah Hartenstein: 3+ threes | 0.01 | 1.0 | 184738 |
| KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-4 | Isaiah Hartenstein: 4+ threes | 0.01 | 1.0 | 184738 |
| KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-6 | Jared McCain: 6+ threes | 0.0 | 0.01 | 163199 |
| KXNBA3PTPROT-26DEC25OKCMIN-MINDDIVINCENZO0-1 | Donte DiVincenzo: 1+ threes | 0.01 | 1.0 | 168647 |
| KXNBA3PTPROT-26DEC25OKCMIN-MINDDIVINCENZO0-2 | Donte DiVincenzo: 2+ threes | 0.0 | 1.0 | 164666 |

### LIVE-SNAPSHOT (public Kalshi demo GET, approx 2026-12-28T06:33Z — no orders)
| Ticker | Title | Yes bid $ | Yes ask $ | Last $ | Close (UTC) | s-to-close @fetch |
|---|---|---|---|---|---|---|
| KXNBAGAME-27JAN02BOSPOR-POR | Portland wins | 0.4400 | 0.4800 | 0.4700 | 2027-01-05T03:00:00Z | 678420 |
| KXNBAGAME-27JAN02BOSPOR-BOS | Boston wins | 0.5200 | 0.5600 | 0.5200 | 2027-01-05T03:00:00Z | 678420 |
| KXNBAGAME-26DEC31NYKPHX-PHX | Phoenix wins | 0.4100 | 0.5000 | 0.0000 | 2027-01-03T02:00:00Z | 502020 |
| KXNBAGAME-26DEC31NYKPHX-NYK | New York wins | 0.4100 | 0.5000 | 0.0000 | 2027-01-03T02:00:00Z | 502020 |

## 7. Open questions (ranked by expected performance gain)
1. **Does estimator disagreement predict calibration error once settlements exist?**
   - Test: Regress |model_p - outcome| on disagreement over SETTLED trades only; today settled n=0, so NO threshold change is licensed yet.
2. **What share of >=$0.10 'jumps' are placeholder-quote artefacts vs real moves?**
   - Test: price_moves=4242 flagged, 3804 with NO_NEWS_FOUND; tradable-tick share overall=0.147. Re-run jump detection on tradable ticks only and compare counts (time_price_study).
3. **Do prices converge to final outcome as seconds_to_close->0?**
   - Test: convergence_bins: mean |mid-0.5| by seconds-to-close bucket. Needs resolved tickers (market_resolutions) to score against outcome, not 0.5.
4. **Which single gate most blocks near-miss signals, and would flipping it have created +EV or just more trades?**
   - Test: sole_blocker_near_misses={'would_pass_if_risk_limits_passed': 69, 'would_pass_if_edge_ev_passed': 60, 'would_pass_if_liquidity_passed': 33, 'would_pass_if_provenance_passed': 30, 'would_pass_if_agreement_passed': 17, 'would_pass_if_edge_vs_market_passed': 8, 'would_pass_if_freshness_passed': 5}. Counterfactual must be scored at settlement before any pre-registered v-next loosens it.
5. **Weather: what is Δprice per NWS forecast revision, and does price lag the forecast?**
   - Test: Today every revision on file is SEED_SYNTHETIC (SEED-ONLY provenance: every weather revision on file is SEED). Ingest live NWS forecast+actuals from Actions, then re-run weather_revision_study; beta on seed data is a generator diagnostic only.
6. **9-of-10 prop legs: persistent skill or multiple-testing noise?**
   - Test: player_game_stats rows=0. Until official game logs exist the parlay builder has no inputs; then permutation-test hit rates with BH correction.
7. **Is the 1-unit ladder calibrated per event type?**
   - Test: BET signals by units=12, all MARK (unsettled). Promote/demote tiers only on settled ROI by category with n>=30/event type.
8. **Rest/travel and injury-swing magnitudes: fitted or assumed?**
   - Test: Regress margin residuals on rest/travel/injury features from verified finals; injury_diffs timestamps allow a 15-min price-response event study.
9. **Fee model: does 7%%*p(1-p) match actual demo fills?**
   - Test: Join trades.price_usd vs order fills when live mode settles; refit fee_rate before trusting sub-$0.02 EV edges.
10. **Slate neutral-venue (HCA=0) cost for NBA market-slate signals?**
   - Test: Re-simulate identical margins with cfg-pinned HCA once venue is sourced; compare gate pass-rate and MARK pnl.

## 8. Category backfill plan (stored category vs current categorizer)
- Rows to update: 0. By series→target: {}
- Evidence titles are stored in the session artifacts JSON; every mapping was title-verified in DB before coding (see config.py fourth-wave comment).

_Method note: this session changed no gate thresholds, no staking tiers, and placed no orders. Ablation/counterfactuals are diagnostics for a future pre-registered strategy version._
