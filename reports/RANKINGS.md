# RANKINGS — BEST TRADES & BEST EVENT TYPES

> **ROI SUPERSESSION (2026-12-29, spec `roi-v1`).** The ROI percentages on this page are a
> *snapshot* rendered by the older report generator: they mix settled and exited trades, use a
> single price basis without declaring it, and are not reproducible from a frozen dataset.
> **For any ROI decision use [`reports/ROI_SIMPLE.md`](ROI_SIMPLE.md)** — one bet definition,
> executable prices, declared gates, sample sizes, 90% bootstrap intervals, and a dataset hash
> that `python -m savehumanity.roi verify` re-checks. This page remains as history.

_Generated 2026-12-29 03:25:17Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC', 'espn_scoreboard_tierb']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **19 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

## Best performing trades (by realized PnL)
| # | Ticker | Category | Contracts | Entry $ | Status | Outcome | PnL $ | ROI % |
|---|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 6 | 0.39 | closed | — (exited) | 0.66 | 28.2 |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | 125 | 0.02 | closed | — (exited) | -1.25 | -50.0 |

## Best performing event types (small-n flagged)
| Event type | Realized trades | Wins (settled) | Exited | Win rate (settled) | PnL $ | ROI % | Reliable (n>=5)? |
|---|---|---|---|---|---|---|---|
| NBA | 2 | 0 | 2 | 0.0 | -0.59 | -12.2 | NO — small n, do not trust |

## Signal quality ranking (by EV at decision time)
| Signal | Ticker | Strategy | Model p | Price $ | EV $/ctr | Units | Decision |
|---|---|---|---|---|---|---|---|
| 198 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.248 | 0.25 | REJECT |
| 5 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 13 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 21 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 29 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 37 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 45 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.775 | 0.51 | 0.247 | 5 | REJECT |
| 53 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 61 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 69 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 77 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 130 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 182 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 190 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 248 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.775 | 0.51 | 0.247 | 0.25 | REJECT |
| 81 | KXNBAGAME-26DEC25PHILAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.261 | 0.02 | 0.239 | 0.25 | BET |
| 220 | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.435 | 0.25 | 0.172 | 1 | BET |
| 266 | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0.465 | 0.3 | 0.151 | 1 | REJECT |
| 137 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.411 | 0.25 | 0.148 | 0.25 | REJECT |
| 87 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.401 | 0.25 | 0.138 | 0.25 | BET |
| 106 | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.424 | 0.29 | 0.12 | 0.25 | BET |
| 176 | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.448 | 0.32 | 0.112 | 0.25 | BET |
| 196 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 0.639 | 0.51 | 0.111 | 0.25 | REJECT |
| 156 | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.424 | 0.3 | 0.109 | 0.25 | REJECT |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |

## Event-type ranking from signals (used while settled n = 0)
Trades cannot be ranked by ROI before the first settlement, so the ranking below uses the signal layer instead: how often each event type clears gates, and what EV it claims. This is a *selection* ranking, not a profit ranking — it becomes a profit ranking only after settlements exist.
| Event type | Signals | Median gates passed | Mean EV $/ctr | Bets allowed | Statistically stable? |
|---|---|---|---|---|---|
| NBA | 267 | 7/10 | -0.0529 | 21 | yes |
| NCAA Men's Basketball | 15 | 7/10 | 0.0081 | 0 | NO — small n |
| NFL | 15 | 5/10 | -0.0747 | 0 | NO — small n |

## Gate funnel — how close signals come to the 8-of-10 bar
| Gates passed (of 10) | Signals |
|---|---|
| 4 | 1 |
| 5 | 23 |
| 6 | 95 |
| 7 | 108 |
| 8 | 58 |
| 9 | 9 |
| 10 | 3 |

Signals on file: 297. Bets allowed: 21. Hard gates: PROVENANCE, RISK_LIMITS (both must pass even at 9/10).

## Hard-gate block counts (safety gates — reported, never repaired)
A hard gate failing is a *block*, not a bug to repair. PROVENANCE blocks are an ingestion problem (fixable data); RISK_LIMITS blocks are the execution/risk conditions (demo-only confirmation, unit caps, duplicate-order guards) doing their job. Loosening either one to raise trade count is the failure mode they exist to prevent.
| Hard gate | Signals blocked |
|---|---|
| PROVENANCE | 120 |
| RISK_LIMITS | 239 |

Signals already allowed to bet: 21 of 297. Signals with an incomplete gate list (cannot bet by construction): 0.

## Single-gate repair counterfactual — which fix buys the most tradeable signals
Each row = 'if this one gate had passed and nothing else changed'. A data-pipeline gate (ingestion/provenance/liquidity/freshness) can legitimately be repaired; an edge gate must never be loosened to force volume.
| Gate | Signals unlocked | Share of all signals | Repair type |
|---|---|---|---|
| AGREEMENT | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| CONCENTRATION | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| EDGE_EV | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| EDGE_VS_MARKET | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| EVENT_INTEGRITY | 0 | 0.0% | data-pipeline repair (ingestion), never a threshold change |
| FRESHNESS | 0 | 0.0% | data-pipeline repair (ingestion), never a threshold change |
| INJURY_RISK | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| LIQUIDITY | 0 | 0.0% | data-pipeline repair (ingestion), never a threshold change |
| LUCK_BAND | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |
| SAMPLE_MC | 0 | 0.0% | edge/geometry condition — do not loosen; improve the model |

## Two-gate repair scenarios (PROVENANCE + one other)
| Repair | Signals that would clear 8/10 with both hard gates |
|---|---|
| PROVENANCE + AGREEMENT | 37 |
| PROVENANCE + FRESHNESS | 37 |
| PROVENANCE + SAMPLE_MC | 37 |
| PROVENANCE + CONCENTRATION | 36 |
| PROVENANCE + EDGE_EV | 36 |
| PROVENANCE + INJURY_RISK | 36 |
| PROVENANCE + LIQUIDITY | 36 |
| PROVENANCE + LUCK_BAND | 36 |
| PROVENANCE + EDGE_VS_MARKET | 0 |
| PROVENANCE + EVENT_INTEGRITY | 0 |

Reading: RISK_LIMITS is never patched in these scenarios — forcing a hard safety gate is precisely the failure mode the gate exists to prevent.
