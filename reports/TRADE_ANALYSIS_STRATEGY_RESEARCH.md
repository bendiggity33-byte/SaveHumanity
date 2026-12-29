# TRADE ANALYSIS & STRATEGY RESEARCH

_Generated 2026-12-29 06:27:43Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC', 'espn_scoreboard_tierb']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **26 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

## Portfolio summary (Kalshi DEMO)
| Metric | Value |
|---|---|
| Settled trades | 0 |
| Exited early (closed) | 5 |
| Open trades | 21 |
| Cost basis settled ($) | 0 |
| Realized PnL — settled only ($) | 0 |
| Realized PnL — settled + exited ($) | 5.95 |
| ROI on settled cost (%) | 0.0 |
| ROI on realized cost (%) | 40.45 |
| Win rate | 0.0 |
| Bankroll baseline ($) | 1000.0 |
| 1 unit ($) | 10.0 |
| Synthetic settled EXCLUDED from PnL (#108) | 0 |
| Synthetic excluded PnL $ (paper fixture only) | 0 |

## Every trade placed — entry/exit reasoning
| # | Ticker | Side | Contracts | Price $ | Units | Strategy | Status | Outcome | PnL $ | Settled (UTC stamp) | Entry reasoning | Exit reasoning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | closed | — | -1.25 | 2026-12-26 00:45 UTC | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/con | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | closed | — | 0.66 | 2026-12-26 21:18 UTC | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/con | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11  |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | 0.36 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/con | — |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | 0.25 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/con | — |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | 0.37 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/con | — |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | 0.29 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/con | — |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | 0.35 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/con | — |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | 0.27 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/con | — |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | 0.29 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/con | — |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | 0.21 | 0.25 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | executed | — | — | — | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/con | — |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | yes | 14 | 0.35 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | closed | — | 8.96 | 2026-12-29 06:27 UTC | gates 9/10; 9/10 weighted gates passed (90%) incl. hard gates; EV=$0.039/contract at ask $0.35; tier=Medium Medium tier: disagreement=0.0033 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.35 now=$0.99 adverse=$-0.64  |
| 12 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 10 | 0.47 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 9/10; 9/10 weighted gates passed (90%) incl. hard gates; EV=$0.039/contract at ask $0.47; tier=Medium Medium tier: disagreement=0.0280 | — |
| 13 | KXNBAGAME-26DEC29PHISAC-SAC | yes | 20 | 0.24 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.039/contract at ask $0.24; tier=Medium Medium tier: disagreement=0.0246 | — |
| 14 | KXNBAGAME-26DEC29LACIND-LAC | yes | 40 | 0.25 | 1 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.172/contract at ask $0.25; tier=High High tier: disagreement=0.0139 EV= | — |
| 15 | KXNBAGAME-26DEC31MILATL-MIL | yes | 17 | 0.28 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.035/contract at ask $0.28; tier=Medium Medium tier: disagreement=0.0588 | — |
| 16 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 10 | 0.5 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.045/contract at ask $0.50; tier=Medium Medium tier: disagreement=0.0112 | — |
| 17 | KXNBAGAME-26DEC31LACCLE-LAC | yes | 40 | 0.25 | 1 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.080/contract at ask $0.25; tier=High High tier: disagreement=0.0075 EV= | — |
| 18 | KXNBAGAME-26DEC29MIADAL-DAL | no | 5 | 0.45 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | resting | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0740/contract; Low tier: disagreement=0.1500 EV=$0.0740/contract edge_p | — |
| 19 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 5 | 0.47 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | resting | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0390/contract; Low tier: disagreement=0.1500 EV=$0.0390/contract edge_p | — |
| 20 | KXNBAGAME-27JAN03MEMORL-MEM | no | 4 | 0.55 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | resting | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0391/contract; Low tier: disagreement=0.1500 EV=$0.0391/contract edge_p | — |
| 21 | KXNBAGAME-26DEC31ORLIND-IND | no | 5 | 0.5 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | closed | — | -0.08 | 2026-12-29 06:27 UTC | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0555/contract; Low tier: disagreement=0.1500 EV=$0.0555/contract edge_p | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.50 now=$0.48 adverse=$0.01 g |
| 22 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 5 | 0.5 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | executed | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0454/contract; Low tier: disagreement=0.1500 EV=$0.0454/contract edge_p | — |
| 23 | KXNBAGAME-26DEC31MIAOKC-MIA | no | 4 | 0.52 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | resting | — | — | — | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.0389/contract; Low tier: disagreement=0.1500 EV=$0.0389/contract edge_p | — |
| 24 | KXNBAGAME-26DEC28MINDEN-DEN | yes | 13 | 0.19 | 0.25 | SH-9531E0EA-integrated-cycle-v1 | closed | — | -2.34 | 2026-12-29 06:27 UTC | gates 8/10; 8/10 weighted gates passed (80%) incl. hard gates; EV=$0.3885/contract; Low tier: disagreement=0.1500 EV=$0.3885/contract edge_p | HARD_STOP: held-side price <= 50% of entry and adverse move >= $0.05 (penny-noise guard) (entry=$0.19 now=$0.01 adverse=$0.18 gain=$-0.18 EV |
| 25 | KXNBAGAME-26DEC29MILOKC-MIL | yes | 31 | 0.16 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 10/10; 10/10 weighted gates passed (100%) incl. hard gates; EV=$0.043/contract at ask $0.16; tier=Medium Medium tier: disagreement=0.0 | — |
| 26 | KXNBAGAME-26DEC30BOSCHI-CHI | yes | 23 | 0.21 | 0.5 | SH-STRAT-005-market-slate-neutral-fullgame-v2 | executed | — | — | — | gates 10/10; 10/10 weighted gates passed (100%) incl. hard gates; EV=$0.031/contract at ask $0.21; tier=Medium Medium tier: disagreement=0.0 | — |

## Signals considered — accepted vs rejected (with gate reasons)
| Signal | Game | Ticker | Strategy | Model p | Price $ | EV $/ctr | Units | Decision | Gates | Failed gates |
|---|---|---|---|---|---|---|---|---|---|---|
| 351 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.399 | 0.55 | -0.169 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 350 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.531 | 0.59 | -0.076 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 349 | MK-KXNBAGAME-27JAN02LALCHI | KXNBAGAME-27JAN02LALCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.359 | 0.43 | -0.088 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 348 | MK-KXNBAGAME-27JAN02LALCHI | KXNBAGAME-27JAN02LALCHI-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.595 | 0.66 | -0.080 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 347 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.568 | 0.58 | -0.029 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 346 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.407 | 0.47 | -0.080 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 345 | MK-KXNBAGAME-27JAN01ORLDET | KXNBAGAME-27JAN01ORLDET-DET | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.607 | 0.67 | -0.078 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 344 | MK-KXNBAGAME-27JAN01ORLDET | KXNBAGAME-27JAN01ORLDET-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.362 | 0.39 | -0.044 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 343 | MK-KXNBAGAME-27JAN01LACTOR | KXNBAGAME-27JAN01LACTOR-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.397 | 0.37 | 0.011 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 342 | MK-KXNBAGAME-27JAN01LACTOR | KXNBAGAME-27JAN01LACTOR-TOR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.578 | 0.68 | -0.118 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 341 | MK-KXNBAGAME-27JAN01PHIMIL | KXNBAGAME-27JAN01PHIMIL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.351 | 0.33 | 0.006 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 340 | MK-KXNBAGAME-27JAN01PHIMIL | KXNBAGAME-27JAN01PHIMIL-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.629 | 0.71 | -0.096 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 339 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.319 | 0.36 | -0.057 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 338 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.651 | 0.7 | -0.064 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 337 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.657 | 0.76 | -0.116 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 336 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.343 | 0.24 | 0.090 | 1 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 335 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.504 | 0.53 | -0.043 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 334 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.470 | 0.52 | -0.068 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 333 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.427 | 0.53 | -0.120 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 332 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.558 | 0.5 | 0.040 | 0.5 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 331 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.675 | 0.76 | -0.097 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 330 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.314 | 0.26 | 0.041 | 0.5 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 329 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.547 | 0.64 | -0.109 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 328 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.433 | 0.4 | 0.016 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 327 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.414 | 0.49 | -0.094 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 326 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.571 | 0.54 | 0.014 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 325 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.732 | 0.82 | -0.098 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 324 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.252 | 0.21 | 0.031 | 0.5 | BET | 10/10 | none |
| 323 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.448 | 0.44 | -0.009 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 322 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHX | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.536 | 0.59 | -0.071 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 321 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.535 | 0.72 | -0.199 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 320 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.460 | 0.29 | 0.156 | 1 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 319 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.698 | 0.77 | -0.085 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 318 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.292 | 0.25 | 0.028 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 317 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.324 | 0.3 | 0.009 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 316 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.671 | 0.71 | -0.053 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 315 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.516 | 0.51 | -0.012 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 314 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.479 | 0.5 | -0.038 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 313 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.428 | 0.48 | -0.069 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 312 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.567 | 0.53 | 0.019 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 311 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.623 | 0.65 | -0.043 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 310 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.372 | 0.36 | -0.004 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 309 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.543 | 0.55 | -0.025 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 308 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.462 | 0.44 | 0.005 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 307 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.213 | 0.16 | 0.043 | 0.5 | BET | 10/10 | none |
| 306 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.782 | 0.85 | -0.077 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 305 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.744 | 0.66 | 0.068 | 0.25 | REJECT | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE |
| 304 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.558 | 0.47 | 0.071 | 0.25 | REJECT | 8/10 | FRESHNESS, PROVENANCE |
| 303 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.552 | 0.61 | -0.075 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 302 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE |
| 301 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.001 | 0.51 | -0.526 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 300 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.631 | 0.51 | 0.104 | 0.25 | REJECT | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE |
| 299 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.197 | 0.51 | -0.331 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 298 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.592 | 0.58 | -0.005 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 297 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.394 | 0.55 | -0.174 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 296 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.531 | 0.6 | -0.086 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 295 | MK-KXNBAGAME-27JAN02LALCHI | KXNBAGAME-27JAN02LALCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.354 | 0.45 | -0.113 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 294 | MK-KXNBAGAME-27JAN02LALCHI | KXNBAGAME-27JAN02LALCHI-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.585 | 0.67 | -0.100 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 293 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.563 | 0.58 | -0.034 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 292 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.407 | 0.48 | -0.090 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 291 | MK-KXNBAGAME-27JAN01ORLDET | KXNBAGAME-27JAN01ORLDET-DET | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.597 | 0.69 | -0.108 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 290 | MK-KXNBAGAME-27JAN01ORLDET | KXNBAGAME-27JAN01ORLDET-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.352 | 0.41 | -0.075 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 289 | MK-KXNBAGAME-27JAN01LACTOR | KXNBAGAME-27JAN01LACTOR-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.382 | 0.37 | -0.004 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 288 | MK-KXNBAGAME-27JAN01LACTOR | KXNBAGAME-27JAN01LACTOR-TOR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.578 | 0.71 | -0.147 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 287 | MK-KXNBAGAME-27JAN01PHIMIL | KXNBAGAME-27JAN01PHIMIL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.351 | 0.34 | -0.005 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 286 | MK-KXNBAGAME-27JAN01PHIMIL | KXNBAGAME-27JAN01PHIMIL-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.624 | 0.71 | -0.101 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 285 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.334 | 0.39 | -0.073 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 284 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.636 | 0.67 | -0.050 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 283 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.652 | 0.76 | -0.121 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 282 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.343 | 0.25 | 0.080 | 1 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 281 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.534 | 0.57 | -0.053 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 280 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.450 | 0.46 | -0.027 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 279 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.427 | 0.52 | -0.110 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 278 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.563 | 0.5 | 0.045 | 0.5 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 277 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.670 | 0.75 | -0.093 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 276 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.319 | 0.27 | 0.036 | 0.5 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 275 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.532 | 0.64 | -0.124 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 274 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.433 | 0.43 | -0.014 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 273 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.424 | 0.51 | -0.104 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 272 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.561 | 0.52 | 0.024 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 271 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.727 | 0.8 | -0.084 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 270 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.262 | 0.22 | 0.030 | 0.5 | BET | 10/10 | none |
| 269 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.448 | 0.43 | 0.001 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 268 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHX | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.541 | 0.59 | -0.066 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 267 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.530 | 0.71 | -0.195 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 266 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.465 | 0.3 | 0.151 | 1 | REJECT | 8/10 | LIQUIDITY, RISK_LIMITS |
| 265 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.683 | 0.74 | -0.071 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 264 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.307 | 0.28 | 0.013 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 263 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.344 | 0.34 | -0.012 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 262 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.651 | 0.67 | -0.035 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 261 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.511 | 0.51 | -0.017 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 260 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.479 | 0.51 | -0.048 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 259 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.428 | 0.49 | -0.079 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 258 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.562 | 0.53 | 0.014 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 257 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.618 | 0.64 | -0.038 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 256 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.377 | 0.37 | -0.009 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 255 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.523 | 0.54 | -0.035 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 254 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.467 | 0.48 | -0.030 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 253 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.223 | 0.18 | 0.032 | 0.5 | BET | 10/10 | none |
| 252 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.772 | 0.83 | -0.068 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 251 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.744 | 0.66 | 0.068 | 0.25 | REJECT | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE |
| 250 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.538 | 0.47 | 0.051 | 0.25 | REJECT | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE |
| 249 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.552 | 0.61 | -0.075 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 248 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT | 8/10 | FRESHNESS, PROVENANCE |
| 247 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.001 | 0.51 | -0.526 | 0 | REJECT | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 246 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.631 | 0.51 | 0.104 | 0.25 | REJECT | 8/10 | FRESHNESS, PROVENANCE |
| 245 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.197 | 0.51 | -0.331 | 0 | REJECT | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 244 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.573 | 0.58 | -0.024 | 0 | REJECT | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 243 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.444 | 0.52 | -0.094 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 242 | MK-KXNBAGAME-27JAN03MEMORL | KXNBAGAME-27JAN03MEMORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.546 | 0.5 | 0.028 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 241 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.563 | 0.56 | -0.014 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 240 | MK-KXNBAGAME-27JAN02BOSPOR | KXNBAGAME-27JAN02BOSPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.417 | 0.48 | -0.080 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 239 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.330 | 0.37 | -0.057 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 238 | MK-KXNBAGAME-27JAN01DALHOU | KXNBAGAME-27JAN01DALHOU-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.646 | 0.68 | -0.049 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 237 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.651 | 0.76 | -0.122 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 236 | MK-KXNBAGAME-26DEC31LACCLE | KXNBAGAME-26DEC31LACCLE-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.343 | 0.25 | 0.080 | 1 | BET | 8/10 | LIQUIDITY, SAMPLE_MC |
| 235 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.509 | 0.54 | -0.048 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 234 | MK-KXNBAGAME-26DEC31DENMIN | KXNBAGAME-26DEC31DENMIN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.465 | 0.51 | -0.063 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 233 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.427 | 0.52 | -0.110 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 232 | MK-KXNBAGAME-26DEC31ORLIND | KXNBAGAME-26DEC31ORLIND-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.563 | 0.5 | 0.045 | 0.5 | BET | 8/10 | LIQUIDITY, SAMPLE_MC |
| 231 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.665 | 0.73 | -0.078 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 230 | MK-KXNBAGAME-26DEC31MILATL | KXNBAGAME-26DEC31MILATL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.330 | 0.28 | 0.035 | 0.5 | BET | 8/10 | LIQUIDITY, SAMPLE_MC |
| 229 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.502 | 0.62 | -0.135 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 228 | MK-KXNBAGAME-26DEC31BKNSAC | KXNBAGAME-26DEC31BKNSAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.442 | 0.49 | -0.065 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 227 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.429 | 0.53 | -0.119 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 226 | MK-KXNBAGAME-26DEC31MIAOKC | KXNBAGAME-26DEC31MIAOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.551 | 0.51 | 0.024 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 225 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.718 | 0.79 | -0.084 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 224 | MK-KXNBAGAME-26DEC30BOSCHI | KXNBAGAME-26DEC30BOSCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.268 | 0.24 | 0.016 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 223 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.513 | 0.57 | -0.074 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 222 | MK-KXNBAGAME-26DEC30PHIPHX | KXNBAGAME-26DEC30PHIPHX-PHX | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.471 | 0.46 | -0.006 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 221 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.555 | 0.77 | -0.228 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 220 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.435 | 0.25 | 0.172 | 1 | BET | 8/10 | LIQUIDITY, SAMPLE_MC |
| 219 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.703 | 0.77 | -0.079 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 218 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.292 | 0.24 | 0.039 | 0.5 | BET | 8/10 | LIQUIDITY, SAMPLE_MC |
| 217 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.329 | 0.32 | -0.006 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS, SAMPLE_MC |
| 216 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.661 | 0.7 | -0.054 | 0 | REJECT | 7/10 | EDGE_EV, RISK_LIMITS, SAMPLE_MC |
| 215 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.541 | 0.57 | -0.047 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 214 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.450 | 0.45 | -0.018 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 213 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.459 | 0.56 | -0.119 | 0 | REJECT | 7/10 | EDGE_EV, RISK_LIMITS, SAMPLE_MC |
| 212 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.526 | 0.47 | 0.039 | 0.5 | BET | 9/10 | SAMPLE_MC |
| 211 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.633 | 0.68 | -0.062 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 210 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.357 | 0.34 | 0.002 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 209 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.512 | 0.53 | -0.035 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 208 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.472 | 0.5 | -0.045 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 207 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.249 | 0.23 | 0.007 | 0 | REJECT | 5/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 206 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.747 | 0.78 | -0.045 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS, SAMPLE_MC |
| 205 | MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.650 | 0.77 | -0.132 | 0 | REJECT | 7/10 | EDGE_EV, RISK_LIMITS, SAMPLE_MC |
| 204 | MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.345 | 0.24 | 0.092 | 0.5 | REJECT | 8/10 | RISK_LIMITS, SAMPLE_MC |
| 203 | MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.589 | 0.66 | -0.086 | 0 | REJECT | 7/10 | EDGE_EV, RISK_LIMITS, SAMPLE_MC |
| 202 | MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.405 | 0.35 | 0.039 | 0.5 | BET | 9/10 | SAMPLE_MC |
| 201 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.680 | 0.66 | 0.004 | 0 | REJECT | 5/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 200 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.538 | 0.47 | 0.051 | 0.25 | REJECT | 6/10 | AGREEMENT, FRESHNESS, PROVENANCE, SAMPLE_MC |
| 199 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.552 | 0.61 | -0.075 | 0 | REJECT | 4/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 198 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.248 | 0.25 | REJECT | 7/10 | FRESHNESS, PROVENANCE, SAMPLE_MC |
| 197 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.002 | 0.51 | -0.526 | 0 | REJECT | 5/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 196 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.639 | 0.51 | 0.111 | 0.25 | REJECT | 7/10 | FRESHNESS, PROVENANCE, SAMPLE_MC |
| 195 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.200 | 0.51 | -0.327 | 0 | REJECT | 5/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 194 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.573 | 0.58 | -0.024 | 0 | REJECT | 5/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 193 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.679 | 0.66 | 0.004 | 0 | REJECT | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 192 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.538 | 0.47 | 0.051 | 0.25 | REJECT | 6/10 | AGREEMENT, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 191 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.552 | 0.61 | -0.075 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 190 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 189 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.001 | 0.51 | -0.526 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 188 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.631 | 0.51 | 0.104 | 0.25 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 187 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.197 | 0.51 | -0.331 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 186 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.573 | 0.58 | -0.024 | 0 | REJECT | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 185 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.679 | 0.66 | 0.004 | 0 | REJECT | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 184 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.538 | 0.47 | 0.051 | 0.25 | REJECT | 6/10 | AGREEMENT, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 183 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.552 | 0.61 | -0.075 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS |
| 182 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 181 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.001 | 0.51 | -0.526 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 180 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.631 | 0.51 | 0.104 | 0.25 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 179 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.197 | 0.51 | -0.331 | 0 | REJECT | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 178 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 0.573 | 0.58 | -0.024 | 0 | REJECT | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 177 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-IND | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.537 | 0.71 | -0.188 | 0 | REJECT | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 176 | MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.448 | 0.32 | 0.112 | 0.25 | BET | 8/10 | AGREEMENT, LIQUIDITY |
| 175 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.671 | 0.76 | -0.101 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 174 | MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-SAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.313 | 0.27 | 0.029 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 173 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-BKN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.333 | 0.34 | -0.022 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 172 | MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-POR | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.636 | 0.72 | -0.098 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 171 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.514 | 0.53 | -0.033 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 170 | MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.460 | 0.52 | -0.077 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 169 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.444 | 0.51 | -0.083 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 168 | MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.540 | 0.52 | 0.003 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 167 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.619 | 0.69 | -0.086 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 166 | MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.361 | 0.35 | -0.005 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 165 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.540 | 0.58 | -0.057 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 164 | MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.439 | 0.46 | -0.038 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 163 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.267 | 0.25 | 0.004 | 0 | REJECT | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS |
| 162 | MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.722 | 0.77 | -0.060 | 0 | REJECT | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 161 | MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-BOS | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.646 | 0.77 | -0.137 | 0 | REJECT | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 160 | MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.344 | 0.25 | 0.080 | 0.25 | REJECT | 8/10 | AGREEMENT, RISK_LIMITS |
| 159 | MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.540 | 0.6 | -0.077 | 0 | REJECT | 8/10 | EDGE_EV, RISK_LIMITS |
| 158 | MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.439 | 0.44 | -0.018 | 0 | REJECT | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 157 | MK-KXNBAGAME-26DEC27OKCHOU | KXNBAGAME-26DEC27OKCHOU-HOU | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.566 | 0.72 | -0.168 | 0 | REJECT | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 156 | MK-KXNBAGAME-26DEC27OKCHOU | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.424 | 0.3 | 0.109 | 0.25 | REJECT | 7/10 | AGREEMENT, LIQUIDITY, RISK_LIMITS |
| 155 | MK-KXNBAGAME-26DEC27MILORL | KXNBAGAME-26DEC27MILORL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.335 | 0.27 | 0.051 | 0.25 | REJECT | 7/10 | AGREEMENT, LIQUIDITY, RISK_LIMITS |
| 154 | MK-KXNBAGAME-26DEC27MILORL | KXNBAGAME-26DEC27MILORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.655 | 0.75 | -0.109 | 0 | REJECT | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 153 | MK-KXNBAGAME-26DEC27CHAMIA | KXNBAGAME-26DEC27CHAMIA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.409 | 0.3 | 0.094 | 0.25 | REJECT | 8/10 | AGREEMENT, RISK_LIMITS |
| 152 | MK-KXNBAGAME-26DEC27CHAMIA | KXNBAGAME-26DEC27CHAMIA-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.585 | 0.71 | -0.140 | 0 | REJECT | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS |

## Standardized 1-unit staking (v2 tiers)
Every v2 signal is sized by the same confidence ladder (1 unit = 1% of bankroll; never more than 1 unit): High 1.0u when estimator disagreement <= 0.03 and EV >= $0.05/contract; Medium 0.5u when disagreement <= 0.08 and EV >= $0.02; Low 0.25u when EV > 0; 0 when EV <= 0. Fractional Kelly is logged in each signal's reason as a cross-check only.
| Units staked | Signals |
|---|---|
| 5 | 6 |
| 4 | 6 |
| 2 | 6 |
| 1 | 6 |
| 0.5 | 14 |
| 0.25 | 52 |
| 0 | 261 |

## Exit discipline
Pre-registered exit rules are evaluated for every open position every cycle (HARD_STOP <=50% of entry AND adverse >= $0.05 — v3 penny-noise guard, session sh20e0bddf; STOP_LOSS adverse >= $0.10; THESIS_INVALIDATED model EV<0 at current price; TAKE_PROFIT gain >= $0.30 or price >= $0.90). First match wins; every exit carries reasoning and a hash-chained ledger entry. Resting/unfilled orders are never blindly sold (exit deferred until an exchange fill is confirmed). Positions on final+verified games are resolved by settlement at expiry value, never by the exiter.
| Trade | Ticker | Side | Contracts | Entry $ | Units | Realized PnL $ | Exit reasoning |
|---|---|---|---|---|---|---|---|
| 24 | KXNBAGAME-26DEC28MINDEN-DEN | yes | 13 | 0.19 | 0.25 | -2.34 | HARD_STOP: held-side price <= 50% of entry and adverse move >= $0.05 (penny-noise guard) (entry=$0.19 now=$0.01 adverse=$0.18 gain=$-0.18 EV_now=$0.579) [exit_c |
| 21 | KXNBAGAME-26DEC31ORLIND-IND | no | 5 | 0.5 | 0.25 | -0.08 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.50 now=$0.48 adverse=$0.01 gain=$-0.01 EV_now=$- |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | yes | 14 | 0.35 | 0.5 | 8.96 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.35 now=$0.99 adverse=$-0.64 gain=$0.64 EV_now=$- |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | 0.25 | 0.66 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$- |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | 0.25 | -1.25 | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5] |

## Signal strength
| Game | Est A | Est B | Disagreement (headline) | Blend | Market | Final | Injury swing |
|---|---|---|---|---|---|---|---|
| ESPN-NBA-401910219 | 0.613 | 0.268 | 0.344 | 0.441 | — | 0.441 | 0 |
| ESPN-NBA-401910218 | 0.509 | 0.187 | 0.322 | 0.348 | — | 0.348 | 0 |
| ESPN-NBA-401910217 | 0.798 | 0.381 | 0.417 | 0.589 | — | 0.589 | 0 |
| ESPN-NBA-401910216 | 0.876 | 0.379 | 0.497 | 0.627 | — | 0.627 | 0 |
| ESPN-NBA-401910215 | 0.434 | 0.167 | 0.267 | 0.3 | — | 0.3 | 0 |
| ESPN-NBA-401910214 | 0.541 | 0.158 | 0.383 | 0.35 | — | 0.35 | 0 |
| ESPN-NBA-401910213 | 0.52 | 0.228 | 0.292 | 0.374 | — | 0.374 | 0 |
| ESPN-NBA-401910212 | 0.728 | 0.254 | 0.473 | 0.491 | — | 0.491 | 0 |
| ESPN-NBA-401910211 | 0.773 | 0.286 | 0.487 | 0.529 | — | 0.529 | 0 |
| SEED-NBA-20261227-HAR-LAK | 0.605 | 0.688 | 0.083 | 0.646 | 0.47 | 0.558 | 0 |
| SEED-NBA-20261226-AUR-EMP | 0.695 | 0.513 | 0.183 | 0.604 | 0.58 | 0.592 | 0.081 |
| ESPN-NCAWB-401922063 | 0.874 | 0.357 | 0.517 | 0.615 | — | 0.615 | 0 |
| ESPN-NCAAMB-401926140 | 0.988 | 0.23 | 0.758 | 0.609 | — | 0.609 | 0 |
| ESPN-NCAAMB-401917592 | 0.996 | 0.403 | 0.594 | 0.699 | — | 0.699 | 0 |
| ESPN-NCAAMB-401920815 | 0.995 | 0.386 | 0.61 | 0.69 | — | 0.69 | 0 |
| ESPN-NCAAMB-401918094 | 0.993 | 0.22 | 0.773 | 0.607 | — | 0.607 | 0 |
| ESPN-NCAAMB-401909795 | 0.997 | 0.261 | 0.736 | 0.629 | — | 0.629 | 0 |
| ESPN-NCAAMB-401921830 | 1.0 | 0.478 | 0.521 | 0.739 | — | 0.739 | 0 |
| ESPN-NCAAMB-401921190 | 0.997 | 0.302 | 0.695 | 0.649 | — | 0.649 | 0 |
| ESPN-NCAAMB-401906875 | 0.998 | 0.437 | 0.561 | 0.717 | — | 0.717 | 0 |
| ESPN-NCAAMB-401906859 | 0.996 | 0.294 | 0.702 | 0.645 | — | 0.645 | 0 |
| ESPN-NCAAMB-401913534 | 0.997 | 0.421 | 0.576 | 0.709 | — | 0.709 | 0 |
| ESPN-NCAAF-401874426 | 0.666 | 0.309 | 0.356 | 0.488 | — | 0.488 | 0 |
| ESPN-NBA-401910219 | 0.533 | 0.268 | 0.265 | 0.401 | — | 0.401 | 0 |
| ESPN-NBA-401910218 | 0.428 | 0.187 | 0.241 | 0.307 | — | 0.307 | 0 |
| ESPN-NBA-401910217 | 0.736 | 0.381 | 0.355 | 0.559 | — | 0.559 | 0 |
| ESPN-NBA-401910216 | 0.829 | 0.379 | 0.45 | 0.604 | — | 0.604 | 0 |
| ESPN-NBA-401910215 | 0.356 | 0.167 | 0.189 | 0.261 | — | 0.261 | 0 |
| ESPN-NBA-401910214 | 0.46 | 0.158 | 0.302 | 0.309 | — | 0.309 | 0 |
| ESPN-NBA-401910213 | 0.439 | 0.228 | 0.212 | 0.334 | — | 0.334 | 0 |
| ESPN-NBA-401910212 | 0.656 | 0.254 | 0.402 | 0.455 | — | 0.455 | 0 |
| ESPN-NBA-401910211 | 0.707 | 0.286 | 0.421 | 0.496 | — | 0.496 | 0 |
| ESPN-NCAWB-401921858 | 0.904 | 0.354 | 0.55 | 0.629 | — | 0.629 | 0 |
| ESPN-NCAWB-401921857 | 0.887 | 0.253 | 0.634 | 0.57 | — | 0.57 | 0 |
| ESPN-NCAWB-401922062 | 0.757 | 0.221 | 0.536 | 0.489 | — | 0.489 | 0 |
| ESPN-NCAWB-401921856 | 0.852 | 0.255 | 0.598 | 0.553 | — | 0.553 | 0 |
| ESPN-NCAAMB-401906778 | 0.998 | 0.445 | 0.553 | 0.722 | — | 0.722 | 0 |
| ESPN-NCAAMB-401925102 | 0.997 | 0.327 | 0.67 | 0.662 | — | 0.662 | 0 |
| ESPN-NCAAMB-401918095 | 0.983 | 0.136 | 0.847 | 0.559 | — | 0.559 | 0 |
| ESPN-NCAAF-401874425 | 0.427 | 0.017 | 0.41 | 0.222 | — | 0.222 | 0 |
| ESPN-NCAAF-401874424 | 0.694 | 0.442 | 0.252 | 0.568 | — | 0.568 | 0 |
| ESPN-NBA-401910210 | 0.619 | 0.301 | 0.318 | 0.46 | — | 0.46 | 0 |
| SEED-NCAA-20261228-GLK-PAC | 0.997 | 0.66 | 0.337 | 0.828 | 0.66 | 0.744 | 0 |
| SEED-NCAA-20261228-GLK-PAC | 0.738 | 0.66 | 0.078 | 0.699 | 0.66 | 0.68 | 0 |
| SEED-NBA-20261227-HAR-LAK | 0.525 | 0.687 | 0.163 | 0.606 | 0.47 | 0.538 | 0 |
| SEED-NFL-20261227-MTN-SUM | 0.687 | 0.301 | 0.386 | 0.494 | 0.61 | 0.552 | 0 |
| SEED-NBA-20261226-AUR-EMP | 0.621 | 0.513 | 0.108 | 0.567 | 0.58 | 0.573 | 0.081 |
| SEED-NCAA-20261228-GLK-PAC | 0.738 | 0.66 | 0.078 | 0.699 | 0.66 | 0.679 | 0 |
| SEED-NBA-20261227-HAR-LAK | 0.525 | 0.688 | 0.163 | 0.606 | 0.47 | 0.538 | 0 |
| SEED-NFL-20261227-MTN-SUM | 0.687 | 0.301 | 0.386 | 0.494 | 0.61 | 0.552 | 0 |
Reading: disagreement is the headline confidence signal. When A and B disagree, the 1-unit ladder automatically stakes less (see staking.py). The blended/final probability is printed underneath, never as the headline.

## Injury flow — minutes & production redistribution, win-prob swings
From the latest simulations (`simulations.notes.injury_flow`): per-player expected-points delta after minutes redistribution (injured players produce at their status factor; healthy teammates absorb lost minutes at 85% replacement efficiency), team expected-points deltas, and the home win-probability trajectory injured-vs-healthy. Trajectory assumption: injury impact uniform across quarters (no per-quarter rotation feed exists yet).
| Game | Player | Team | Status | Min share before | Min share after | Δ expected pts |
|---|---|---|---|---|---|---|
| SEED-NBA-20261226-AUR-EMP | Robin Sample 1 | Aurora Aces | QUESTIONABLE | 0.26 | 0.182 | -7.38 |
| SEED-NBA-20261226-AUR-EMP | Casey Testman 6 | Aurora Aces | — | 0.07 | 0.0774 | 0.593 |
| SEED-NBA-20261226-AUR-EMP | Alex Example 5 | Aurora Aces | — | 0.11 | 0.1216 | 0.932 |
| SEED-NBA-20261226-AUR-EMP | Avery Mock 4 | Aurora Aces | — | 0.15 | 0.1658 | 1.272 |
| SEED-NBA-20261226-AUR-EMP | Alex Armchair 3 | Aurora Aces | — | 0.19 | 0.21 | 1.611 |
| SEED-NBA-20261226-AUR-EMP | Alex Fiction 2 | Aurora Aces | — | 0.22 | 0.2432 | 1.865 |
| SEED-NBA-20261226-AUR-EMP | Jamie Example 25 | Empire Statesmen | OUT | 0.26 | 0.0 | -23.7 |
| SEED-NBA-20261226-AUR-EMP | Taylor Placeholder 30 | Empire Statesmen | — | 0.07 | 0.0946 | 1.906 |
| SEED-NBA-20261226-AUR-EMP | Alex Synthetic 29 | Empire Statesmen | — | 0.11 | 0.1486 | 2.995 |
| SEED-NBA-20261226-AUR-EMP | Casey Armchair 28 | Empire Statesmen | — | 0.15 | 0.2027 | 4.083 |
| SEED-NBA-20261226-AUR-EMP | Avery Synthetic 27 | Empire Statesmen | — | 0.19 | 0.2568 | 5.172 |
| SEED-NBA-20261226-AUR-EMP | Casey Armchair 26 | Empire Statesmen | — | 0.22 | 0.2973 | 5.989 |
| SEED-NBA-20261226-AUR-EMP | Robin Sample 1 | Aurora Aces | QUESTIONABLE | 0.26 | 0.182 | -7.38 |
| SEED-NBA-20261226-AUR-EMP | Casey Testman 6 | Aurora Aces | — | 0.07 | 0.0774 | 0.593 |
| SEED-NBA-20261226-AUR-EMP | Alex Example 5 | Aurora Aces | — | 0.11 | 0.1216 | 0.932 |
| SEED-NBA-20261226-AUR-EMP | Avery Mock 4 | Aurora Aces | — | 0.15 | 0.1658 | 1.272 |
| SEED-NBA-20261226-AUR-EMP | Alex Armchair 3 | Aurora Aces | — | 0.19 | 0.21 | 1.611 |
| SEED-NBA-20261226-AUR-EMP | Alex Fiction 2 | Aurora Aces | — | 0.22 | 0.2432 | 1.865 |
| SEED-NBA-20261226-AUR-EMP | Jamie Example 25 | Empire Statesmen | OUT | 0.26 | 0.0 | -23.7 |
| SEED-NBA-20261226-AUR-EMP | Taylor Placeholder 30 | Empire Statesmen | — | 0.07 | 0.0946 | 1.906 |
| SEED-NBA-20261226-AUR-EMP | Alex Synthetic 29 | Empire Statesmen | — | 0.11 | 0.1486 | 2.995 |
| SEED-NBA-20261226-AUR-EMP | Casey Armchair 28 | Empire Statesmen | — | 0.15 | 0.2027 | 4.083 |
| SEED-NBA-20261226-AUR-EMP | Avery Synthetic 27 | Empire Statesmen | — | 0.19 | 0.2568 | 5.172 |
| SEED-NBA-20261226-AUR-EMP | Casey Armchair 26 | Empire Statesmen | — | 0.22 | 0.2973 | 5.989 |

Home win-prob trajectory (healthy vs injured, uniform-across-quarters assumption):
| Game | Point | P(home) healthy | P(home) injured | Injury swing |
|---|---|---|---|---|
| ESPN-NBA-401910219 | Q1 | 0.5184 | 0.5184 | 0.0 |
| ESPN-NBA-401910219 | half | 0.5261 | 0.5261 | 0.0 |
| ESPN-NBA-401910219 | Q3 | 0.5319 | 0.5319 | 0.0 |
| ESPN-NBA-401910219 | final | 0.5368 | 0.5368 | 0.0 |
| ESPN-NBA-401910218 | Q1 | 0.4358 | 0.4358 | 0.0 |
| ESPN-NBA-401910218 | half | 0.4096 | 0.4096 | 0.0 |
| ESPN-NBA-401910218 | Q3 | 0.3898 | 0.3898 | 0.0 |
| ESPN-NBA-401910218 | final | 0.3733 | 0.3733 | 0.0 |
| ESPN-NBA-401910217 | Q1 | 0.6392 | 0.6392 | 0.0 |
| ESPN-NBA-401910217 | half | 0.6928 | 0.6928 | 0.0 |
| ESPN-NBA-401910217 | Q3 | 0.7314 | 0.7314 | 0.0 |
| ESPN-NBA-401910217 | final | 0.7619 | 0.7619 | 0.0 |
| ESPN-NBA-401910216 | Q1 | 0.6367 | 0.6367 | 0.0 |
| ESPN-NBA-401910216 | half | 0.6895 | 0.6895 | 0.0 |
| ESPN-NBA-401910216 | Q3 | 0.7276 | 0.7276 | 0.0 |
| ESPN-NBA-401910216 | final | 0.7578 | 0.7578 | 0.0 |
| ESPN-NBA-401910215 | Q1 | 0.4149 | 0.4149 | 0.0 |
| ESPN-NBA-401910215 | half | 0.3806 | 0.3806 | 0.0 |
| ESPN-NBA-401910215 | Q3 | 0.3548 | 0.3548 | 0.0 |
| ESPN-NBA-401910215 | final | 0.3336 | 0.3336 | 0.0 |
| ESPN-NBA-401910214 | Q1 | 0.4054 | 0.4054 | 0.0 |
| ESPN-NBA-401910214 | half | 0.3675 | 0.3675 | 0.0 |
| ESPN-NBA-401910214 | Q3 | 0.3392 | 0.3392 | 0.0 |
| ESPN-NBA-401910214 | final | 0.3161 | 0.3161 | 0.0 |
| ESPN-NBA-401910213 | Q1 | 0.4777 | 0.4777 | 0.0 |
| ESPN-NBA-401910213 | half | 0.4685 | 0.4685 | 0.0 |
| ESPN-NBA-401910213 | Q3 | 0.4614 | 0.4614 | 0.0 |
| ESPN-NBA-401910213 | final | 0.4555 | 0.4555 | 0.0 |
| ESPN-NBA-401910212 | Q1 | 0.5045 | 0.5045 | 0.0 |
| ESPN-NBA-401910212 | half | 0.5063 | 0.5063 | 0.0 |
| ESPN-NBA-401910212 | Q3 | 0.5077 | 0.5077 | 0.0 |
| ESPN-NBA-401910212 | final | 0.5089 | 0.5089 | 0.0 |
| ESPN-NBA-401910211 | Q1 | 0.5358 | 0.5358 | 0.0 |
| ESPN-NBA-401910211 | half | 0.5506 | 0.5506 | 0.0 |
| ESPN-NBA-401910211 | Q3 | 0.5619 | 0.5619 | 0.0 |
| ESPN-NBA-401910211 | final | 0.5714 | 0.5714 | 0.0 |
| SEED-NBA-20261227-HAR-LAK | Q1 | 0.6179 | 0.6179 | 0.0 |
| SEED-NBA-20261227-HAR-LAK | half | 0.6643 | 0.6643 | 0.0 |
| SEED-NBA-20261227-HAR-LAK | Q3 | 0.6983 | 0.6983 | 0.0 |
| SEED-NBA-20261227-HAR-LAK | final | 0.7257 | 0.7257 | 0.0 |

## Correlations between event categories (settled-trade PnL)
No settled trades yet — correlations require settled history (n>=3 per pair).

## Lessons (auto-derived from rejections)
- Gate `RISK_LIMITS` blocked 287 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `EDGE_EV` blocked 261 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `LIQUIDITY` blocked 195 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `PROVENANCE` blocked 128 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `AGREEMENT` blocked 64 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `EDGE_VS_MARKET` blocked 60 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `FRESHNESS` blocked 47 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `SAMPLE_MC` blocked 43 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).

## Weather markets — what to watch
See WEATHER_RESEARCH.md: forecast revisions precede price moves; the event study estimates Δprice per unit forecast revision. Unexpected weather (actuals far from forecast) resolves threshold contracts abruptly — injury-style swing analysis applies: price the contract off the forecast distribution, never off a point forecast.

---

## Appendix — historical walk-forward evidence (session sh73ffd36c, 2026-12-29)

Verified historical backtest over Pinnacle open/close odds (20,401 games), SBR 2011–2021 (16,828), FiveThirtyEight NBA 1946–2015 (63,138): 195 pre-registered configs, identical test games, fee-adjusted ROI. Full report: [BACKTEST_TOURNAMENT__sh73ffd36c.md](BACKTEST_TOURNAMENT__sh73ffd36c.md); session report: [SESSION_2026-12-29__sh73ffd36c__BACKTEST_AND_410FIX.md](SESSION_2026-12-29__sh73ffd36c__BACKTEST_AND_410FIX.md).

- **Vs sharp Pinnacle prices nothing survives fees** (best −0.98% fee-adj, t=−0.11). Gates improve ROI (−6.75% → −4.70% at 75%) but create no edge vs the open.
- **Vs softer 2011–2021 consensus lines** one family is gross-positive (+10.3% gross / +5.8% fee-adj, t=1.01, CI includes 0, decaying H2) — hypothesis only, NOT promoted to emitting.
- Market close logloss (0.619 pinnacle / 0.603 sbr) beats all our estimators; blend collapses only in tennis.
- Kalshi live path was broken by the exchange-side 410 read-endpoint migration; fixed with read-host routing (orders hard-refused on read host). Live confirmation pending next Actions cycle.
### Addendum (session sh36463c76, second post-live re-run)

Live run 52463068054 (branch arena/36463c76-savehumanity) added 54 signals,
2 executed demo bets (#25 MILOKC @0.16, #26 BOSCHI @0.21), and 615 net-new
resolutions. Frozen v2 replay re-run (`--allow-different-db`, deviation in
report header) now settles **57 signals / 15 distinct games** (all S1):

- Stored-BET ladder: n=11, net **−$0.30** (−1.16% ROI, p=0.996) — the prior
  +$2.13 has fully regressed to zero with one more settled BET.
- Grid: 20/144 net-positive, 0 STABLE, 0 significant.
- Brier model 0.1955 vs market 0.1967 (15 games) — tied; no skill evidence.

Nothing promotable. Keep accumulating to ≥30 distinct games; emitting
configuration stays frozen. Detail: `SESSION_LOG__sh36463c76.md`.
