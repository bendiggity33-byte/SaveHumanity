# GATE-CONFIG SWEEP & SETTLEMENT AUDIT — session shf7b3867f

_Frozen spec sha256 `e192f2325f8adf8c154fe064a64499a972adbb2a041501ccd12be67824e2a724` (strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json). Universe: 63 deduped signals (from 193 stored, latest per strategy/game/ticker/side); profiles: {'market_slate': 47, 'sports': 16}. DB opened read-only._

> **No configuration below is promoted.** Promotion requires ≥30 OOS settled trades under a new frozen preregistration (spec promotion_rule). EV-layer rankings rank *hypotheses*; only the outcome layer measures settlement. Resting-trade PnL is a counterfactual book (fills unverified, demo geo-block L18).

## 1. Threshold × hard-gate sweep (identical stored signals)

| Config | Selected | Sel.% | Mean EV $/ctr | 95% CI mean EV | Units | E[profit $] | E[ROI on stake] |
|---|---:|---:|---:|---|---:|---:|---:|
| thr5__FROZEN_SPORTS | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr6__FROZEN_SPORTS | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr7__FROZEN_SPORTS | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr8__FROZEN_SPORTS | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr9__FROZEN_SPORTS | 3 | 4.8 | 0.1177 | [0.0353, 0.2394] | 0.75 | 30.64 | 408.5% |
| thr10__FROZEN_SPORTS | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr5__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr6__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr7__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr8__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr9__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr10__SLATE_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr5__MARKET_STRICT | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr6__MARKET_STRICT | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr7__MARKET_STRICT | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr8__MARKET_STRICT | 4 | 6.3 | 0.1164 | [0.0546, 0.1991] | 1.0 | 31.52 | 315.2% |
| thr9__MARKET_STRICT | 3 | 4.8 | 0.1177 | [0.0353, 0.2394] | 0.75 | 30.64 | 408.5% |
| thr10__MARKET_STRICT | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr5__PROV_ONLY | 16 | 25.4 | 0.0736 | [0.0452, 0.1057] | 4.0 | 37.72 | 94.3% |
| thr6__PROV_ONLY | 16 | 25.4 | 0.0736 | [0.0452, 0.1057] | 4.0 | 37.72 | 94.3% |
| thr7__PROV_ONLY | 14 | 22.2 | 0.0836 | [0.0571, 0.1164] | 3.5 | 37.67 | 107.6% |
| thr8__PROV_ONLY | 9 | 14.3 | 0.1037 | [0.0719, 0.1444] | 2.25 | 35.74 | 158.9% |
| thr9__PROV_ONLY | 3 | 4.8 | 0.1177 | [0.0353, 0.2394] | 0.75 | 30.64 | 408.5% |
| thr10__PROV_ONLY | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |
| thr5__NONE_DIAGNOSTIC_ONLY | 24 | 38.1 | 0.0828 | [0.056, 0.1138] | 6.0 | 41.73 | 69.5% |
| thr6__NONE_DIAGNOSTIC_ONLY | 24 | 38.1 | 0.0828 | [0.056, 0.1138] | 6.0 | 41.73 | 69.5% |
| thr7__NONE_DIAGNOSTIC_ONLY | 20 | 31.8 | 0.0964 | [0.067, 0.1307] | 5.0 | 41.39 | 82.8% |
| thr8__NONE_DIAGNOSTIC_ONLY | 12 | 19.1 | 0.1113 | [0.0796, 0.1529] | 3.0 | 37.73 | 125.8% |
| thr9__NONE_DIAGNOSTIC_ONLY | 3 | 4.8 | 0.1177 | [0.0353, 0.2394] | 0.75 | 30.64 | 408.5% |
| thr10__NONE_DIAGNOSTIC_ONLY | 1 | 1.6 | 0.0353 | [0.035317000000000015, 0.035317000000000015] | 0.25 | 0.22 | 8.6% |

## 2. EV floors at frozen 8/10 + FROZEN_SPORTS; leave-one-gate-out (≥7 of remaining 9)

| Config | Selected | Mean EV | E[profit $] | E[ROI] |
|---|---:|---:|---:|---:|
| thr8__FROZEN_SPORTS ← FROZEN BASELINE | 4 | 0.1164 | 31.52 | 315.2% |
| thr8__FROZEN_SPORTS__ev>=0.02 | 4 | 0.1164 | 31.52 | 315.2% |
| thr8__FROZEN_SPORTS__ev>=0.05 | 3 | 0.1434 | 31.3 | 417.4% |
| loo8of9__drop_AGREEMENT | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_CONCENTRATION | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_EDGE_EV | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_EDGE_VS_MARKET | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_EVENT_INTEGRITY | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_FRESHNESS | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_INJURY_RISK | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_LIQUIDITY | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_LUCK_BAND | 4 | 0.1164 | 31.52 | 315.2% |
| loo8of9__drop_PROVENANCE | 7 | 0.1239 | 33.51 | 191.5% |
| loo8of9__drop_RISK_LIMITS | 14 | 0.0836 | 37.67 | 107.6% |
| loo8of9__drop_SAMPLE_MC | 4 | 0.1164 | 31.52 | 315.2% |

## 3. Outcome layer (Kalshi demo poll resolutions, exact ticker)

- Deduped signals with a finalized resolution: **19** of 63 (unresolved = future/stale slate, excluded honestly).
- Model Brier 0.2293 vs market Brier 0.2601; model log-loss 0.6492 vs market 0.7144 (side = YES on stored ticker; market_prob as stored at signal time).
- Model direction won 9/19 resolved signals (mean model_prob on resolved subset: 0.4837).

Realized 1-unit PnL by threshold (resolved subset only, fees estimated):

| Threshold (FROZEN_SPORTS) | Signals taken | W/L | Net PnL $ | ROI on cost % |
|---|---:|---|---:|---:|
| >=5/10 | 3 | 1/2 | -1.67 | -22.9 |
| >=6/10 | 3 | 1/2 | -1.67 | -22.9 |
| >=7/10 | 3 | 1/2 | -1.67 | -22.9 |
| >=8/10 | 3 | 1/2 | -1.67 | -22.9 |
| >=9/10 | 3 | 1/2 | -1.67 | -22.9 |
| >=10/10 | 1 | 0/1 | -2.56 | -104.1 |

## 4. The 10 DB trades — booked book vs counterfactual book

Booked = realized exits already in DB. Counterfactual = resting trades settled *as if filled* at stored price (outcome: Kalshi resolution, else ESPN finals feed via games join; both checked when available).

| Trade | Ticker | Status | Booked PnL $ | Outcome | Source | ESPN agrees | CF net $ (if filled) |
|---:|---|---|---:|---|---|---|---:|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | closed | -1.25 | False | kalshi_demo_poll_resolution | True | — |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | closed | 0.66 | True | kalshi_demo_poll_resolution | True | — |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | resting | — | False | kalshi_demo_poll_resolution | True | -2.26 |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | resting | — | False | kalshi_demo_poll_resolution | True | -2.63 |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | resting | — | True | kalshi_demo_poll_resolution | True | 3.68 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | resting | — | False | espn_finals_feed | None | -2.44 |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | resting | — | True | kalshi_demo_poll_resolution | True | 4.44 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | resting | — | False | kalshi_demo_poll_resolution | True | -2.55 |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | resting | — | True | kalshi_demo_poll_resolution | True | 5.56 |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | resting | — | None | — | None | — |

**Counterfactual book (resting trades with known outcome): 3W/4L, net 3.8 $ on cost 16.4 $ (ROI 23.2%), fees est. 0.8 $.** Unresolved trades excluded: [10]. This book is signal-quality evidence only until demo fill status is confirmed by read-only order sync in Actions (S23/A4).

## 5. Time × price (DB price_ticks, init ticks excluded)

- Consecutive moves counted: 7600; series-init moves excluded: 1848.

| Seconds to close | Moves | Jumps ≥$0.10 | Jump rate | Mean |move| |
|---|---:|---:|---:|---:|
| [0,60) | 0 | 0 | None | None |
| [60,300) | 5 | 1 | 0.2 | 0.071 |
| [300,900) | 3 | 1 | 0.33333 | 0.17 |
| [900,3600) | 6 | 3 | 0.5 | 0.09333 |
| [3600,21600) | 0 | 0 | None | None |
| [21600,86400) | 1 | 0 | 0.0 | 0.01 |
| [86400,inf) | 7583 | 1057 | 0.13939 | 0.04987 |

### 5b. Exploratory addendum — WebSocket tick file (post-freeze)

Source `data/sh8b3f2a9c_8753329b_time_price.jsonl` joined to markets.close_time; tickers matched: 946; moves counted: 8215; init excluded: 0; identical-price excluded: 9880; after-close excluded: 0.

| Seconds to close | Moves | Jumps ≥$0.10 | Jump rate | Mean |move| |
|---|---:|---:|---:|---:|
| [0,60) | 0 | 0 | None | None |
| [60,300) | 0 | 0 | None | None |
| [300,900) | 19 | 5 | 0.26316 | 0.055 |
| [900,3600) | 115 | 0 | 0.0 | 0.00613 |
| [3600,21600) | 165 | 0 | 0.0 | 0.02024 |
| [21600,86400) | 227 | 0 | 0.0 | 0.02018 |
| [86400,inf) | 7689 | 1234 | 0.16049 | 0.05729 |

## 6. Findings & queued work

- Frozen baseline (8/10 + PROVENANCE/RISK_LIMITS) selects 4 of 63 deduped signals; mean EV $0.1164/contract (bootstrap CI (0.0546, 0.1991)).
- Gate funnel on the deduped universe: >=8/10 pass = 16, PROVENANCE pass = 47, RISK_LIMITS pass = 7, both hard = 4. RISK_LIMITS is the binding constraint on latest-per-key rows (stored detail includes dup/used_today/execution_ready evaluated at each cycle), so thresholds 5-8 select identically — the fraction is not what binds; the hard gates are. A first-signal-per-key universe is queued as sweep v2 (S27).
- Sub-$0.10 entries among frozen-selected signals: ['KXNBAGAME-26DEC25PHILAL-LAL']. Stored gate evaluations predate the $0.10 entry floor / $0.20 gap cap (a0e84508), so EV-layer ROI on those rows is penny-price inflation, not a tradable edge; the floor itself is queued for sweep v2 (S27).
- 1 closed trade(s) were exited early and their tickers later resolved YES for the held side (trade_ids [2]): booked exit PnL stands, and the forfeited hold-to-settlement value is shown only as a counterfactual — evidence for the queued exit-rule review (S26), not a retroactive rewrite.
- Resting trades past their game date with known outcomes are stale-risk flags until read-only demo order-status sync confirms fills (Actions; this sandbox has no Kalshi egress or credentials).
- No sweep configuration is promoted: outcome-layer n is small and the promotion rule requires ≥30 OOS settled trades under a new preregistration.

_Generated by savehumanity/gate_sweep__shf7b3867f.py (read-only). Regenerate: python3 -m savehumanity.gate_sweep__shf7b3867f
