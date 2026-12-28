# TRADE ANALYSIS & STRATEGY RESEARCH — session arena/d1c84515-savehumanity

Issue #256 · generated read-only from `data/savehumanity.db` · DB snapshot 2026-12-28T05:53:43Z · demo only, no orders placed by this session.

## Headline findings
- Decision-rule replica (10 gates, >=75%, hard PROVENANCE+RISK_LIMITS) reproduces persisted decisions on **193/193 signals** (1.0).
- Trades in DB: 10; closed with realised PnL: 2; closed PnL $-0.59; re-priced under the standardized 1-unit ladder $-0.59.
- Price-time archive: 36181 ticks over 26733 tickers (median 1 tick(s)/ticker — breadth, not depth); 4242 stored >=$0.10 moves, 3804 (89.7%) NO_NEWS_FOUND.
- Stale-resting guard (S1) flags 7 open trade(s) at snapshot time.
- Tamper-evident ledger verify: `{"ok": true, "entries": 672, "first_bad_seq": null, "reason": ""}`
- Weather: 0 real weather events, 0 real revisions, 0 actuals in DB (synthetic seed rows split out — see Weather section).

## Every trade — ranking + reasoning (closed first, by realised PnL)
| id | ticker | status | price $ | contracts | stake $ | pnl $ | ROI | entry reasoning (trunc) | exit reasoning (trunc) |
|---|---|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | closed | 0.39 | 6 | 2.34 | 0.66 | 0.2821 | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$ |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | closed | 0.02 | 125 | 2.5 | -1.25 | -0.5 | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0 | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh |

### Open (resting) trades marked from latest stored tick/market
| id | ticker | entry $ | mark $ | unrealised $ | market close | status |
|---|---|---|---|---|---|---|
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | 0.36 | 0.42 | 0.36 | 2026-12-29T01:00:00Z | resting |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | 0.25 | 0.235 | -0.15 | 2026-12-29T03:30:00Z | resting |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | 0.37 | 0.335 | -0.21 | 2026-12-28T20:30:00Z | resting |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | 0.29 | 0.185 | -0.84 | 2026-12-30T02:00:00Z | resting |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | 0.35 | 0.29000000000000004 | -0.42 | 2026-12-29T23:00:00Z | resting |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | 0.27 | 0.255 | -0.135 | 2026-12-29T23:00:00Z | resting |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | 0.29 | 0.305 | 0.12 | 2026-12-29T20:30:00Z | resting |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | 0.21 | 0.225 | 0.165 | 2026-12-31T01:00:00Z | resting |

### Ranking by event type / category
| event type | trades | closed | realised $ | units |
|---|---|---|---|---|
| NBA | 10 | 2 | -0.59 | 2.5 |

### Ranking by strategy
| strategy | trades | closed | realised $ |
|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 10 | 2 | -0.59 |

## Signals by strategy × decision
| strategy | decision | n | avg EV/contract $ | units |
|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator | REJECT | 24 | -0.0109 | 12 |
| SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 28 | -0.0109 | 1.75 |
| SH-STRAT-002-player-prop-edge-z | REJECT | 24 | -0.1265 | 54 |
| SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 28 | -0.1265 | 3.5 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | BET | 12 | 0.0966 | 3.0 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | REJECT | 77 | -0.0571 | 2.0 |

## Validation gates — pass rates + ablation (75% rule, 10 gates/event)
| gate | hard | n | pass rate | extra BETs if dropped | extra BETs if flipped to PASS |
|---|---|---|---|---|---|
| AGREEMENT | False | 193 | 0.6736 | 0 | 0 |
| CONCENTRATION | False | 193 | 1.0 | 0 | 0 |
| EDGE_EV | False | 193 | 0.3057 | 0 | 0 |
| EDGE_VS_MARKET | False | 89 | 0.7528 | 0 | 0 |
| EVENT_INTEGRITY | False | 89 | 1.0 | 0 | 0 |
| FRESHNESS | False | 193 | 0.8808 | 0 | 0 |
| INJURY_RISK | False | 104 | 1.0 | 0 | 0 |
| LIQUIDITY | False | 193 | 0.4715 | 0 | 0 |
| LUCK_BAND | False | 104 | 1.0 | 0 | 0 |
| PROVENANCE | True | 193 | 0.4611 | 0 | 30 |
| RISK_LIMITS | True | 193 | 0.2176 | 0 | 56 |
| SAMPLE_MC | False | 193 | 1.0 | 0 | 0 |

One-away REJECTs (exactly one failed gate): 0 — []

Reading: dropping any single gate from the roster changes few/no decisions when several gates fail together; flipping a hard gate to PASS is the binding counterfactual for PROVENANCE/RISK_LIMITS. Both views are printed so neither can be cherry-picked.

## Standardized 1-unit confidence repricing (canonical ladder)
| trade | ticker | actual units | std tier | std units | disagreement | src | actual $ | standardized $ |
|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | 0.25 | Low | 0.25 | 0.5215 | entry_reason | -1.25 | -1.25 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.25 | Low | 0.25 | 0.2101 | entry_reason | 0.66 | 0.66 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | 0.25 | Low | 0.25 | 0.2308 | entry_reason | None | None |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | 0.25 | Low | 0.25 | 0.3626 | entry_reason | None | None |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | 0.25 | Low | 0.25 | 0.1671 | entry_reason | None | None |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | 0.25 | Low | 0.25 | 0.2641 | entry_reason | None | None |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | 0.25 | Low | 0.25 | 0.1981 | entry_reason | None | None |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | 0.25 | Low | 0.25 | 0.1805 | entry_reason | None | None |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | 0.25 | Low | 0.25 | 0.2883 | entry_reason | None | None |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | 0.25 | Low | 0.25 | 0.2672 | entry_reason | None | None |

## Stale resting trades (S1 guard, implemented here)
| trade | ticker | status | reasons |
|---|---|---|---|
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | resting | ticker game date 2026-12-26 already past at snapshot 2026-12-28T05:53:43Z — verify official resolution / settlement sweep |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | resting | ticker game date 2026-12-26 already past at snapshot 2026-12-28T05:53:43Z — verify official resolution / settlement sweep |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | resting | ticker game date 2026-12-26 already past at snapshot 2026-12-28T05:53:43Z — verify official resolution / settlement sweep |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | resting | ticker game date 2026-12-27 already past at snapshot 2026-12-28T05:53:43Z — verify official resolution / settlement sweep |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | resting | held-side market last_price pinned at 0.99 (decided-looking) but trade still resting; ticker game date 2026-12-27 already past at snapshot 2026-12-28T05:53:43Z  |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | resting | held-side market last_price pinned at 0.01 (decided-looking) but trade still resting; ticker game date 2026-12-27 already past at snapshot 2026-12-28T05:53:43Z  |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | resting | ticker game date 2026-12-27 already past at snapshot 2026-12-28T05:53:43Z — verify official resolution / settlement sweep |

## Time × price microstructure (deep tickers only, >=5 ticks)
| ticker | series | ticks | span s | first $ | last $ | drift $ | vol $ | max jump $ | jumps>=.10 | corr(price,sec-to-close) |
|---|---|---|---|---|---|---|---|---|---|---|
| KXNBAPRA-26DEC25DENGSW-GSWCBASSEY28-10 | KXNBAPRA | 11 | 13692.2 | 0.0 | 0.015 | 0.015 | 0.2375 | 0.505 | 8 | 0.1767 |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-4 | KXNBAREB | 11 | 16875.0 | 0.0 | 0.5 | 0.5 | 0.4039 | 0.745 | 8 | -0.5124 |
| KXNBA4QTOTAL-26DEC26PORWAS-52 | KXNBA4QTOTAL | 9 | 9427.4 | 0.29 | 0.5 | 0.21 | 0.2308 | 0.28 | 7 | -0.1436 |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-3 | KXNBA3PT | 8 | 14317.4 | 0.505 | 0.5 | -0.005 | 0.3472 | 0.375 | 6 | 0.2869 |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-6 | KXNBAREB | 11 | 16875.0 | 0.0 | 0.5 | 0.5 | 0.2797 | 0.505 | 6 | 0.0336 |
| KXNBAREB-26DEC26PORWAS-PORJMORANT1-8 | KXNBAREB | 9 | 16504.9 | 0.505 | 0.5 | -0.005 | 0.402 | 0.47 | 6 | 0.0627 |
| KXNBA2D-26DEC26PORWAS-WASASARR20 | KXNBA2D | 7 | 14317.8 | 0.305 | 0.5 | 0.195 | 0.359 | 0.43 | 5 | 0.2229 |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-5 | KXNBA3PT | 7 | 8700.1 | 0.0 | 0.02 | 0.02 | 0.179 | 0.3 | 5 | -0.0935 |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-4 | KXNBA3PT | 7 | 14317.5 | 0.305 | 0.5 | 0.195 | 0.345 | 0.415 | 5 | 0.106 |
| KXNBA3QSPREAD-26DEC26CHAATL-ATL4 | KXNBA3QSPREAD | 7 | 8295.4 | 0.0 | 0.5 | 0.5 | 0.2637 | 0.5 | 5 | -0.7492 |
| KXNBA3QSPREAD-26DEC26PORWAS-WAS3 | KXNBA3QSPREAD | 6 | 7341.6 | 0.64 | 0.5 | -0.14 | 0.2196 | 0.31 | 5 | 0.1484 |
| KXNBA4QTOTAL-26DEC26CHAATL-56 | KXNBA4QTOTAL | 7 | 8295.4 | 0.0 | 0.63 | 0.63 | 0.2581 | 0.63 | 5 | -0.6977 |
| KXNBA4QTOTAL-26DEC26CHAATL-62 | KXNBA4QTOTAL | 7 | 9427.7 | 0.0 | 0.5 | 0.5 | 0.3801 | 0.425 | 5 | -0.4397 |
| KXNBA4QTOTAL-26DEC26PORWAS-42 | KXNBA4QTOTAL | 7 | 8295.4 | 0.9450000000000001 | 0.5 | -0.445 | 0.3985 | 0.445 | 5 | 0.2447 |
| KXNBA4QTOTAL-26DEC26PORWAS-46 | KXNBA4QTOTAL | 7 | 9427.4 | 0.895 | 0.5 | -0.395 | 0.3536 | 0.395 | 5 | 0.2702 |

## Daily slate snapshot — latest price (USD) × seconds-to-close
Snapshot 2026-12-28T05:53:43Z; 33472 latest markets by league/category: `{"Other": 11500, "Intl Hockey": 50, "Soccer": 51, "Intl Basketball": 45, "Crypto": 355, "Perps/Futures": 2, "Esports": 271, "Weather": 120, "Baseball": 63, "NBA": 13107, "NCAA-FB": 633, "NCAA Men's Basketball": 1, "NCAA-MB": 663, "NCAA-WB": 631, "NFL": 5529, "NHL": 422, "Cricket": 18, "Mentions": 8, "Culture": 3}`. Sports rows shown: 61 of 20564.
| league | ticker | price $ | bid | ask | OI | vol | sec-to-close | close |
|---|---|---|---|---|---|---|---|---|
| NBA | KXNBA3PT-26DEC25MIABOS-BOSJTATUM0-7 | 0.015 | 0.01 | 0.02 | 990 | 990 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-1 | 0.2 | 0.14 | 0.26 | 12 | 22 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-2 | 0.06 | 0.05 | 0.07 | 0 | 0 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-3 | 0.02 | 0.01 | 0.03 | 30 | 30 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-4 | 0.015 | 0.0 | 0.03 | 30 | 30 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-5 | 0.005 | 0.0 | 0.01 | 926 | 926 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-1 | 0.015 | 0.01 | 0.02 | 10 | 30 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-2 | 0.01 | 0.0 | 0.02 | 10 | 10 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-3 | 0.005 | 0.0 | 0.01 | 20 | 20 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-4 | 0.005 | 0.0 | 0.01 | 20 | 20 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-1 | 0.995 | 0.99 | 1.0 | 0 | 0 | -37423 | 2026-12-27T19:30:00Z |
| NBA | KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-2 | 0.32 | 0.31 | 0.33 | 12 | 22 | -37423 | 2026-12-27T19:30:00Z |
| NCAA Men's Basketball | KXNCAAM-SEED-GLKPA | 0.66 | 0.64 | 0.68 | 500 | 1000 | 65176 | 2026-12-29T00:00:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26UVANW-NW | 0.57 | 0.56 | 0.58 | 21140.79 | 472345.5 | 39976 | 2026-12-28T17:00:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26UVANW-UVA | 0.43 | 0.42 | 0.44 | 21481.63 | 487673.45 | 39976 | 2026-12-28T17:00:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26JMUPITT-JMU | 0.725 | 0.72 | 0.73 | 1177.65 | 55930.48 | 47176 | 2026-12-28T19:00:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26JMUPITT-PITT | 0.275 | 0.27 | 0.28 | 1234.31 | 70591.4 | 47176 | 2026-12-28T19:00:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26ILLUNC-ILL | 0.275 | 0.27 | 0.28 | 44 | 44 | 52576 | 2026-12-28T20:30:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26ILLUNC-UNC | 0.725 | 0.72 | 0.73 | 15 | 15 | 52576 | 2026-12-28T20:30:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26MRSHCMU-CMU | 0.5 | 0.0 | 1.0 | 0 | 0 | 59776 | 2026-12-28T22:30:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26MRSHCMU-MRSH | 0.5 | 0.0 | 1.0 | 1 | 1 | 59776 | 2026-12-28T22:30:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26MINNUCF-MINN | 0.5 | 0.0 | 1.0 | 26 | 26 | 66976 | 2026-12-29T00:30:00Z |
| NCAA-FB | KXNCAAFGAME-26DEC26MINNUCF-UCF | 0.865 | 0.73 | 1.0 | 6 | 6 | 66976 | 2026-12-29T00:30:00Z |
| NCAA-FB | KXNCAAF1Q-26DEC28ARMYVT-ARMY | 0.0 | 0.0 | 0.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-FB | KXNCAAF1Q-26DEC28ARMYVT-TIE | 0.0 | 0.0 | 0.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28CAIRDREX-CAIR | 0.5 | 0.0 | 1.0 | 0 | 0 | 212776 | 2026-12-30T17:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28CAIRDREX-DREX | 0.0 | 0.0 | 0.0 | 0 | 0 | 212776 | 2026-12-30T17:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28MANVFDU-FDU | 0.5 | 0.0 | 1.0 | 1 | 1 | 212776 | 2026-12-30T17:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28MANVFDU-MANV | 0.0 | 0.0 | 0.0 | 0 | 0 | 212776 | 2026-12-30T17:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28STUBFAU-FAU | 0.5 | 0.0 | 1.0 | 0 | 0 | 216376 | 2026-12-30T18:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28STUBFAU-STUB | 0.0 | 0.0 | 0.0 | 0 | 0 | 216376 | 2026-12-30T18:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28FITFGCU-FGCU | 0.985 | 0.98 | 0.99 | 66240.8 | 1475765.1 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28FITFGCU-FIT | 0.015 | 0.01 | 0.02 | 60781.46 | 1491044.42 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28RWCSBON-RWC | 0.5 | 0.0 | 1.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28RWCSBON-SBON | 0.0 | 0.0 | 0.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28TRUENCCU-NCCU | 0.5 | 0.0 | 1.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-MB | KXNCAAMBGAME-26DEC28TRUENCCU-TRUE | 0.0 | 0.0 | 0.0 | 0 | 0 | 219976 | 2026-12-30T19:00:00Z |
| NCAA-WB | KXNCAAWBGAME-26DEC27ALCNLSU-ALCN | 0.5 | 0.0 | 1.0 | 0 | 0 | 137176 | 2026-12-29T20:00:00Z |
| NCAA-WB | KXNCAAWBGAME-26DEC27ALCNLSU-LSU | 0.5 | 0.0 | 1.0 | 0 | 46 | 137176 | 2026-12-29T20:00:00Z |
| NCAA-WB | KXNCAAWBGAME-26DEC27MVSUMISS-MISS | 0.5 | 0.0 | 1.0 | 0 | 0 | 137176 | 2026-12-29T20:00:00Z |

## Live read-only snapshot (fetch tool, this session — public GET, no auth, no orders)
| ticker | title | last $ | bid $ | ask $ | OI | vol | close |
|---|---|---|---|---|---|---|---|
| KXNBAGAME-27JAN02BOSPOR-POR | Portland wins (vs Boston, Jan 2) | 0.47 | 0.44 | 0.48 | 4 | 26 | 2027-01-05T03:00:00Z |
| KXNBAGAME-27JAN02BOSPOR-BOS | Boston wins (vs Portland, Jan 2) | 0.52 | 0.52 | 0.56 | 4 | 4 | 2027-01-05T03:00:00Z |
| KXNBAGAME-26DEC31NYKPHX-PHX | Phoenix wins (vs New York, Dec 31) | 0.00 | 0.41 | 0.50 | 0 | 0 | 2027-01-03T02:00:00Z |
| KXNBAGAME-26DEC31NYKPHX-NYK | New York wins (vs Phoenix, Dec 31) | 0.00 | 0.43 | 0.50 | 0 | 0 | 2027-01-03T02:00:00Z |

## Weather markets — forecast revision study
- weather_events: 6 total (6 SEED_SYNTHETIC dup rows, 0 real); weather_revisions: 18 (0 real); weather_actuals: 0.
- Seed-ticker revision->next-tick price pairs available: 16 (synthetic only — no real forecast->price elasticity is estimable from this DB).
| series | markets | avg mid $ | avg last $ | n with OI>0 |
|---|---|---|---|---|
| KXLOWCVHHH | 6 | 0.0 | 0.0 | 0 |
| KXLOWCSBGR | 6 | 0.0 | 0.0 | 0 |
| KXLOWCRKSI | 6 | 0.0 | 0.0 | 0 |
| KXLOWCRJTT | 6 | 0.0 | 0.0 | 0 |
| KXLOWCLTFM | 6 | 0.0 | 0.0 | 0 |
| KXLOWCLSGG | 6 | 0.0 | 0.0 | 0 |
| KXLOWCEHAM | 6 | 0.0 | 0.0 | 0 |
| KXLOWCEGLL | 6 | 0.0 | 0.0 | 0 |
| KXLOWCEDDB | 6 | 0.0 | 0.0 | 0 |
| KXLOWCEBBR | 6 | 0.0 | 0.0 | 0 |
| KXHIGHCVHHH | 6 | 0.0 | 0.0 | 0 |
| KXHIGHCSBGR | 6 | 0.0 | 0.0 | 0 |

## Daily 9-of-10 parlay engine — data readiness
DB inputs: `{"player_game_stats": 0, "players": 60, "player_prop_markets_latest": 4, "prop_signals": 52}`. `parlay_9of10()` prints the naive product next to the Gaussian-copula joint at measured rho (S3). With no verified per-game player stats, no real card is priced in this session — the engine is tested on a clearly-labelled synthetic fixture only.

## Open questions (ranked by expected performance impact)
- **Q1 (P0)** Why are settled-vs-resting books divergent: 8 resting trades on games dated 2026-12-26/27 while the DB snapshot is 2026-12-28T05:53Z — which official finals / Kalshi resolutions close each ticker, and when does the sweep next run?  
  _Data needed:_ Verified finals (games.verified=1) + market_resolutions rows per traded ticker; expected effect: converts phantom open exposure into realised ROI and unblocks every downstream performance statistic.
- **Q2 (P0)** Is the 75% gate rule actually selecting edge, or is it selecting the market-slate profile's hard-gate survivors? Replica matches 193/193 persisted decisions — what would OUT-OF-SAMPLE settled outcomes say about BET vs near-miss REJECTs?  
  _Data needed:_ Closed trades per profile over >=100 settlements; effect: direct estimate of gate-rule value-add vs always/never betting.
- **Q3 (P0)** EDGE_EV is the binding weighted gate (pass 30.6%) and RISK_LIMITS 21.8% — which sub-condition binds inside each, and is the fee model (7% of c(1-c)) calibrated to Kalshi demo fills?  
  _Data needed:_ Persisted gate detail values + demo fill prices vs limit; effect: recalibrating one fee parameter could move dozens of signals across the EV line.
- **Q4 (P1)** All 10 demo trades are one strategy (SH-STRAT-005 market-slate v1), all Low tier 0.25u, all NBA YES — is estimator disagreement on slate games (0.17–0.52 in entry reasons) measuring model error or the market-complement construction?  
  _Data needed:_ Per-trade disagreement decomposition (MC vs market-complement) vs realised outcome; effect: explains why High tier never fires and whether the 1-unit ladder is mis-calibrated for slate.
- **Q5 (P1)** Time×price: with median ~1 tick/ticker, is price formation even observable at current collect cadence for full-game markets — what does the >=5-tick subset's corr(price, seconds_to_close) look like by series, and does drift concentrate in the final hour?  
  _Data needed:_ Dense tick archives (canonical */15 collect) per series; effect: enables time-to-close conditioned entry (buy late certainty vs early edge).
- **Q6 (P1)** 4,242 stored >=$0.10 moves, 89.7% with news_status=NO_NEWS_FOUND — how many are real news vs stale/bad ticks (e.g. 0.065->0.50 artefacts), and what fraction link to an identifiable headline within 15 minutes?  
  _Data needed:_ News-linking + tick-validity filter audit; effect: jump-following strategies are untestable until artefacts are excluded.
- **Q7 (P1)** Weather: zero real revisions/actuals in DB (only SEED_SYNTHETIC), and Weather-category markets sit at avg mid ~0.00 — is that a geo/eligibility artefact of the demo feed, a stale-snapshot artefact, or true no-liquidity?  
  _Data needed:_ Live Actions-egress weather series fetch + NWS forecast/actual archive; effect: decides whether SH-STRAT-004 is testable at all on demo.
- **Q8 (P1)** 9-of-10 parlays: player_game_stats is empty and only 4 player_prop markets are linked — what is the measured pairwise rho of clear indicators within a game (shared pace/script), and does rho-adjustment change which parlays clear the EV bar?  
  _Data needed:_ Verified per-game player stats for the slate; effect: naive-product parlays are systematically mispriced by the copula gap.
- **Q9 (P2)** Injury flow: injuries table holds seed rows only in this snapshot — when official reports land, what is the distribution of inj_swing on simulations, and does swing>0.10 predict price moves >=$0.10 within 2h?  
  _Data needed:_ Official injury PDFs diffed over >=14 days joined to ticks; effect: injury-timing entry rule.
- **Q10 (P2)** Rest/travel: is the G08-style extreme-deficit rule (rest<=-2 or travel<=-2000mi) ever binding on real slates, and does measured home-win-rate HCA leave residual rest effects?  
  _Data needed:_ Rest/travel per signal joined to outcomes; effect: may justify promoting rest_travel from advisory to weighted (or retiring it).
- **Q11 (P2)** Portfolio: bankroll snapshots are flat $1,000 with open exposure ~$18.71 — is demo balance actually being polled, and do resting-order counts vs DB open trades (reconcile_latest: 4 vs 8) diverge because of the lost-cycle incident #182 or ongoing drift?  
  _Data needed:_ Auth-check/balance snapshots from Actions + reconcile history; effect: trust in dedup and risk caps.
- **Q12 (P2)** Which of NFL/NCAA-FB/NCAA-MB/NCAA-WB markets in the latest snapshot carry enough OI/volume to pass the liquidity gate at all — is the sports universe effectively NBA-only on demo?  
  _Data needed:_ Per-league OI/volume distribution from latest markets; effect: universe definition for pre-registrations.

## Suggestions & changes
- **S1 (IMPLEMENTED here)** Stale resting-trade guard: flag open trades past market close or pinned at 0/1 marks before sizing new risk.  
  _Status:_ Implemented as stale_open_trades() + tests in this module; canonical pipeline adoption is an integration-owner change (see Flagged).
- **S2** Tick-depth precondition for time×price signals: require >=5 ticks/ticker before any drift/jump statistic is computed.  
  _Status:_ Codified as min_ticks=5 default here; deep tickers cover a small minority — breadth-first collection should become depth-first for tracked universes.
- **S3** Print rho-adjusted parlay joint probability next to the naive product (never withhold the price).  
  _Status:_ Implemented in parlay_9of10(); canonical SH-STRAT-003 should adopt the same dual reporting.
- **S4** Gate-detail persistence: store the numeric value behind EDGE_EV/RISK_LIMITS failures so the binding sub-condition is queryable.  
  _Status:_ validation_gates.value exists — audit shows pass/fail only is used in reports; extend reports to group by value buckets.
- **S5** News-linkage SLA for >=$0.10 moves: alert when NO_NEWS_FOUND share exceeds 50% over 24h (currently 89.7%).  
  _Status:_ Needs a news source joined in the collect step; until then treat jumps as unverified artefacts by default.
- **S6** Retire or quarantine SEED_SYNTHETIC weather/injury rows from every aggregate (they currently satisfy naive table scans).  
  _Status:_ Filter source NOT LIKE '%SEED%' in canonical reports; this module splits real vs synthetic explicitly.

## Flagged for review / limitations
- Sandbox bash egress to Kalshi/ESPN/NWS fails TLS (curl 35); public GETs were retrieved via the fetch tool instead. Authenticated demo calls require Actions egress (repo secrets) — see Issue #256 and canonical auth-check workflow.
- No demo orders were placed by this session: no credentials in sandbox env, and canonical live dispatch from a feature branch was deliberately avoided (incident #182 persistence lesson).
- `games.verified=1` rows: none in snapshot DB (2 finals are SEED_SYNTHETIC, verified=0) — settlement truth still depends on the canonical official ingest.
- 76 workflow files exist on main; canonical consolidated workflow is the only scheduled writer. Consolidation/retirement remains an owner action (Issue #71).
- Master-links/registry regeneration for this session's files is performed for `file_registry.json` (test invariant); the giant SUPREME_MASTER_RESEARCH_LINKS.md rewrite is left to the integration owner to avoid parallel-agent merge collisions.

