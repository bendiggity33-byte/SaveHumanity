# RANKINGS — BEST TRADES, TRADE TYPES & EVENT TYPES

_Generated 2026-12-26 21:33:18Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Rankings are computed over **resolved** trades only (expiry settlement from a verified final, or a pre-registered exit rule). Every bucket carries an explicit small-n label: a bucket with n<5 is noise and must not be promoted into a strategy.
| Resolution | Trades | Wins | PnL $ | ROI % |
|---|---|---|---|---|
| exit rule | 2 | 1 | -0.59 | -12.2 |

## Best performing trades (by realized PnL)
| # | Ticker | Category | Contracts | Entry $ | Resolution | Outcome | PnL $ | ROI % |
|---|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 6 | 0.39 | exit rule | win | 0.66 | 28.2 |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | 125 | 0.02 | exit rule | loss | -1.25 | -50.0 |

## Worst performing trades (what to stop doing)
| # | Ticker | Strategy | Exit rule / settlement | Outcome | PnL $ |
|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.0 | loss | -1.25 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports t | win | 0.66 |

## Best performing trade types (strategy x league) — small-n flagged
| Strategy | Event type | Trades | Wins | Win rate | PnL $ | ROI % | Reliable (n>=5)? |
|---|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | NBA | 2 | 1 | 0.5 | -0.59 | -12.19 | NO — small n, do not trust |

## Best performing event types (category) — small-n flagged
| Event type | Trades | Wins | Win rate | PnL $ | ROI % | Reliable (n>=5)? |
|---|---|---|---|---|---|---|
| NBA | 2 | 1 | 0.5 | -0.59 | -12.2 | NO — small n, do not trust |

## Signal → bet conversion by strategy (research throughput)
| Strategy | Signals | Bets | Bet rate | Mean EV $/ctr | Mean price $ | Mean units |
|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | 0.135 | -0.0364 | 0.51 | 0.056 |
| SH-STRAT-002-player-prop-edge-z-v2 | 28 | 0 | 0.0 | -0.1265 | 0.51 | 0.125 |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | 0.0 | -0.1265 | 0.51 | 2.25 |
| SH-STRAT-001-fullgame-dual-estimator-v2 | 28 | 0 | 0.0 | -0.0109 | 0.58 | 0.062 |
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | 0.0 | -0.0109 | 0.58 | 0.5 |

## Signal quality ranking (by EV at decision time)
| Signal | Ticker | Strategy | Model p | Price $ | EV $/ctr | Units | Decision |
|---|---|---|---|---|---|---|---|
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
| 81 | KXNBAGAME-26DEC25PHILAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.261 | 0.02 | 0.239 | 0.25 | BET |
| 137 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.411 | 0.25 | 0.148 | 0.25 | REJECT |
| 87 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.401 | 0.25 | 0.138 | 0.25 | BET |
| 106 | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.424 | 0.29 | 0.12 | 0.25 | BET |
| 176 | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.448 | 0.32 | 0.112 | 0.25 | BET |
| 156 | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.424 | 0.3 | 0.109 | 0.25 | REJECT |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
| 11 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
| 19 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
| 27 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
| 35 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
| 43 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.631 | 0.51 | 0.104 | 4 | REJECT |
