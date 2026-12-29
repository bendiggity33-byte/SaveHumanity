# Multi-league market-coverage & readiness audit — sports universe

_Session `arena/8ad98666-savehumanity` · generated 2026-12-29T02:56:43Z · read-only of `/home/user/SaveHumanity/data/savehumanity.db`_

## Headline

| League | Markets | Two-sided % | Signals (BET/REJECT) | Sims | Games | Trades | Resolutions | Tick rows | tickers |
|---|---|---|---|---|---|---|---|---|---|
| NBA | 13,793 | 6.0% | 215 (19/196) | 28 | 39 | 19 | 12 | 17,231 | 9,953 |
| NFL | 5,529 | 8.0% | 14 (0/14) | 14 | 1 | 0 | 16 | 8,269 | 4,905 |
| NCAA Football | 633 | 2.7% | 0 (0/0) | 0 | 0 | 0 | 0 | 533 | 368 |
| NCAA Men's Basketball | 664 | 0.9% | 14 (0/14) | 14 | 1 | 0 | 0 | 386 | 335 |
| NCAA Women's Basketball | 631 | 0.0% | 0 (0/0) | 0 | 0 | 0 | 0 | 100 | 100 |

## Readiness verdict

| League | Verdict | BET signals | Two-sided % | Seed share | Verified games | Failing gates |
|---|---|---|---|---|---|---|
| NBA | partial | 19 | 6.0% | 39% | 0 | RISK_LIMITS, EDGE_EV, LIQUIDITY |
| NFL | blocked | 0 | 8.0% | 100% | 0 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS |
| NCAA Football | blocked | 0 | 2.7% | 0% | 0 | — |
| NCAA Men's Basketball | blocked | 0 | 0.9% | 100% | 0 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| NCAA Women's Basketball | blocked | 0 | 0.0% | 0% | 0 | — |

## Per-league detail
### NBA

Market coverage (stored):

| metric | value |
|---|---|
| rows | 13,793 |
| two-sided books | 835 (6.0%) |
| dead 0/0 books | 10,708 |
| dead 0/100 books | 1,846 |
| one-sided asks | 404 |
| suspect crossed | 0 |
| missing quotes | 0 |
| avg stored mid | 0.3804 |
| mid coverage | 6.0% |

Signals (stored):

- n=215 · decisions: {'REJECT': 196, 'BET': 19}
- by strategy: {'SH-STRAT-005-market-slate-neutral-fullgame-v2': {'n': 42, 'bet': 7, 'reject': 35}, 'SH-STRAT-001-fullgame-dual-estimator-v2': {'n': 16, 'bet': 0, 'reject': 16}, 'SH-STRAT-002-player-prop-edge-z-v2': {'n': 32, 'bet': 0, 'reject': 32}, 'SH-STRAT-005-market-slate-neutral-fullgame-v1': {'n': 89, 'bet': 12, 'reject': 77}, 'SH-STRAT-001-fullgame-dual-estimator': {'n': 12, 'bet': 0, 'reject': 12}, 'SH-STRAT-002-player-prop-edge-z': {'n': 24, 'bet': 0, 'reject': 24}}
- reason prefixes (top 10, truncated rule summary): {'7/10 gates (70%)': 67, '6/10 gates (60%)': 49, '8/10 gates (80%)': 37, '6/10 weighted gates (60%)': 21, '5/10 weighted gates (50%)': 13, '9/10 gates passed (90%) incl. hard gates': 7, '7/10 weighted gates (70%)': 6, '8/10 weighted gates passed (80%) incl. h': 5, '8/10 gates passed (80%) incl. hard gates': 4, '9/10 weighted gates passed (90%) incl. h': 2}
- provenance split: seed_tickers={'n': 84, 'mean_ev': -0.0797, 'mean_price': 0.515, 'total_units': 72.0} · real_tickers={'n': 131, 'mean_ev': -0.0364, 'mean_price': 0.5115, 'total_units': 10.0}
- BET summary: {'n': 19, 'mean_ev': 0.0847, 'min_ev': 0.035317000000000015, 'total_units': 7.5, 'by_strategy': {'SH-STRAT-005-market-slate-neutral-fullgame-v1': 12, 'SH-STRAT-005-market-slate-neutral-fullgame-v2': 7}}

Validation gates (stored, per gate):

| gate | n | passed | rate |
|---|---|---|---|
| AGREEMENT | 215 | 164 | 0.7628 |
| CONCENTRATION | 215 | 215 | 1.0 |
| EDGE_EV | 215 | 70 | 0.3256 |
| EDGE_VS_MARKET | 131 | 98 | 0.7481 |
| EVENT_INTEGRITY | 131 | 131 | 1.0 |
| FRESHNESS | 215 | 198 | 0.9209 |
| INJURY_RISK | 84 | 84 | 1.0 |
| LIQUIDITY | 215 | 79 | 0.3674 |
| LUCK_BAND | 84 | 84 | 1.0 |
| PROVENANCE | 215 | 131 | 0.6093 |
| RISK_LIMITS | 215 | 52 | 0.2419 |
| SAMPLE_MC | 215 | 167 | 0.7767 |

Simulations & games:

- simulations: n=28 · A non-null=28 · B non-null=28 · C non-null=0 · final_home_win non-null=28
- mean blended=0.5867 · mean market=0.525 · mean disagreement=0.1357
- games: total=39 · by status/verified={'final|verified=0': 2, 'scheduled|verified=0': 37}

Trades & resolutions:

- trades: n=19 · by status={'closed': 2, 'executed': 15, 'resting': 2} · by source={'kalshi_demo': 19} · avg price=0.3189 · total units=7.5
- resolutions: n=12 · yes=2 · no=10 · yes-rate=0.1667

Price ticks (stored):

- rows=17,231 · distinct tickers=9,953 · earliest=1798247715.0478284 · latest=1798511391.9137278

### NFL

Market coverage (stored):

| metric | value |
|---|---|
| rows | 5,529 |
| two-sided books | 444 (8.0%) |
| dead 0/0 books | 4,556 |
| dead 0/100 books | 337 |
| one-sided asks | 192 |
| suspect crossed | 0 |
| missing quotes | 0 |
| avg stored mid | 0.358 |
| mid coverage | 8.0% |

Signals (stored):

- n=14 · decisions: {'REJECT': 14}
- by strategy: {'SH-STRAT-001-fullgame-dual-estimator-v2': {'n': 8, 'bet': 0, 'reject': 8}, 'SH-STRAT-001-fullgame-dual-estimator': {'n': 6, 'bet': 0, 'reject': 6}}
- reason prefixes (top 10, truncated rule summary): {'6/10 gates (60%)': 7, '5/10 gates (50%)': 6, '4/10 weighted gates (40%)': 1}
- provenance split: seed_tickers={'n': 14, 'mean_ev': -0.0747, 'mean_price': 0.61, 'total_units': 0} · real_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0}
- BET summary: {'n': 0, 'mean_ev': None, 'min_ev': None, 'total_units': 0, 'by_strategy': {}}

Validation gates (stored, per gate):

| gate | n | passed | rate |
|---|---|---|---|
| AGREEMENT | 14 | 0 | 0.0 |
| CONCENTRATION | 14 | 14 | 1.0 |
| EDGE_EV | 14 | 0 | 0.0 |
| FRESHNESS | 14 | 7 | 0.5 |
| INJURY_RISK | 14 | 14 | 1.0 |
| LIQUIDITY | 14 | 14 | 1.0 |
| LUCK_BAND | 14 | 14 | 1.0 |
| PROVENANCE | 14 | 0 | 0.0 |
| RISK_LIMITS | 14 | 0 | 0.0 |
| SAMPLE_MC | 14 | 13 | 0.9286 |

Simulations & games:

- simulations: n=14 · A non-null=14 · B non-null=14 · C non-null=0 · final_home_win non-null=14
- mean blended=0.494 · mean market=0.61 · mean disagreement=0.3857
- games: total=1 · by status/verified={'scheduled|verified=0': 1}

Trades & resolutions:

- trades: n=0 · by status={} · by source={} · avg price=None · total units=0
- resolutions: n=16 · yes=0 · no=16 · yes-rate=0.0

Price ticks (stored):

- rows=8,269 · distinct tickers=4,905 · earliest=1798247715.039297 · latest=1798511391.9115043

### NCAA Football

Market coverage (stored):

| metric | value |
|---|---|
| rows | 633 |
| two-sided books | 17 (2.7%) |
| dead 0/0 books | 552 |
| dead 0/100 books | 42 |
| one-sided asks | 22 |
| suspect crossed | 0 |
| missing quotes | 0 |
| avg stored mid | 0.5068 |
| mid coverage | 2.7% |

Signals (stored):

- n=0 · decisions: {}
- by strategy: {}
- reason prefixes (top 10, truncated rule summary): {}
- provenance split: seed_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0} · real_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0}
- BET summary: {'n': 0, 'mean_ev': None, 'min_ev': None, 'total_units': 0, 'by_strategy': {}}

Validation gates (stored, per gate):

| gate | n | passed | rate |
|---|---|---|---|

Simulations & games:

- simulations: n=0 · A non-null=0 · B non-null=0 · C non-null=0 · final_home_win non-null=0
- mean blended=None · mean market=None · mean disagreement=None
- games: total=0 · by status/verified={}

Trades & resolutions:

- trades: n=0 · by status={} · by source={} · avg price=None · total units=0
- resolutions: n=0 · yes=0 · no=0 · yes-rate=None

Price ticks (stored):

- rows=533 · distinct tickers=368 · earliest=1798247715.288145 · latest=1798441937.1995912

### NCAA Men's Basketball

Market coverage (stored):

| metric | value |
|---|---|
| rows | 664 |
| two-sided books | 6 (0.9%) |
| dead 0/0 books | 534 |
| dead 0/100 books | 113 |
| one-sided asks | 11 |
| suspect crossed | 0 |
| missing quotes | 0 |
| avg stored mid | 0.6075 |
| mid coverage | 0.9% |

Signals (stored):

- n=14 · decisions: {'REJECT': 14}
- by strategy: {'SH-STRAT-001-fullgame-dual-estimator-v2': {'n': 8, 'bet': 0, 'reject': 8}, 'SH-STRAT-001-fullgame-dual-estimator': {'n': 6, 'bet': 0, 'reject': 6}}
- reason prefixes (top 10, truncated rule summary): {'7/10 gates (70%)': 7, '6/10 gates (60%)': 6, '5/10 weighted gates (50%)': 1}
- provenance split: seed_tickers={'n': 14, 'mean_ev': 0.0037, 'mean_price': 0.66, 'total_units': 0} · real_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0}
- BET summary: {'n': 0, 'mean_ev': None, 'min_ev': None, 'total_units': 0, 'by_strategy': {}}

Validation gates (stored, per gate):

| gate | n | passed | rate |
|---|---|---|---|
| AGREEMENT | 14 | 14 | 1.0 |
| CONCENTRATION | 14 | 14 | 1.0 |
| EDGE_EV | 14 | 0 | 0.0 |
| FRESHNESS | 14 | 7 | 0.5 |
| INJURY_RISK | 14 | 14 | 1.0 |
| LIQUIDITY | 14 | 14 | 1.0 |
| LUCK_BAND | 14 | 14 | 1.0 |
| PROVENANCE | 14 | 0 | 0.0 |
| RISK_LIMITS | 14 | 0 | 0.0 |
| SAMPLE_MC | 14 | 13 | 0.9286 |

Simulations & games:

- simulations: n=14 · A non-null=14 · B non-null=14 · C non-null=0 · final_home_win non-null=14
- mean blended=0.6989 · mean market=0.66 · mean disagreement=0.0779
- games: total=1 · by status/verified={'scheduled|verified=0': 1}

Trades & resolutions:

- trades: n=0 · by status={} · by source={} · avg price=None · total units=0
- resolutions: n=0 · yes=0 · no=0 · yes-rate=None

Price ticks (stored):

- rows=386 · distinct tickers=335 · earliest=1798247715.301679 · latest=1798441937.4944804

### NCAA Women's Basketball

Market coverage (stored):

| metric | value |
|---|---|
| rows | 631 |
| two-sided books | 0 (0.0%) |
| dead 0/0 books | 617 |
| dead 0/100 books | 12 |
| one-sided asks | 2 |
| suspect crossed | 0 |
| missing quotes | 0 |
| avg stored mid | None |
| mid coverage | 0.0% |

Signals (stored):

- n=0 · decisions: {}
- by strategy: {}
- reason prefixes (top 10, truncated rule summary): {}
- provenance split: seed_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0} · real_tickers={'n': 0, 'mean_ev': None, 'mean_price': None, 'total_units': 0}
- BET summary: {'n': 0, 'mean_ev': None, 'min_ev': None, 'total_units': 0, 'by_strategy': {}}

Validation gates (stored, per gate):

| gate | n | passed | rate |
|---|---|---|---|

Simulations & games:

- simulations: n=0 · A non-null=0 · B non-null=0 · C non-null=0 · final_home_win non-null=0
- mean blended=None · mean market=None · mean disagreement=None
- games: total=0 · by status/verified={}

Trades & resolutions:

- trades: n=0 · by status={} · by source={} · avg price=None · total units=0
- resolutions: n=0 · yes=0 · no=0 · yes-rate=None

Price ticks (stored):

- rows=100 · distinct tickers=100 · earliest=1798247715.3071241 · latest=1798250977.0508115

## Key findings

1. Market-to-bet coverage mismatch across leagues. NBA stores 13,793 markets with 19 BET signals; non-NBA leagues store 5,529/633/664/631 markets (NFL/NCAAF/NCAA-MB/NCAA-WB) but 4/4 leagues have zero BET signals.
2. SEED fixtures: 112 of the stored signals are on SEED-ticker markets; 131 are on real tickers, all in NBA. Real non-NBA market tickers stored in the DB carry no signals — they are not in the stored games/slate the pipeline evaluates.
3. BET slate: 19 real-ticker BET signals across leagues (total 7.5 units; min EV $0.035 (when present), mean EV $0.085); BETs sit in NBA.
4. Stored simulations carry estimator_c_home_win non-null for 0/56 rows across all leagues (A=56, B=56, C=0).
5. Two-sided book share (stored): NBA 6.0% (835/13793), NFL 8.0% (444/5529), NCAA Football 2.7% (17/633), NCAA Men's Basketball 0.9% (6/664), NCAA Women's Basketball 0.0% (0/631).
6. Games: 41 stored games are verified=0 across final/scheduled statuses; no verified external final settles a trade from the stored DB.
7. Resting/executed trades in 1 events hold opposing sides of the same event (same ticker-prefix, mixed yes/no sides). Flagged for the #298 exposure/dup audit; not fixed here.

## Provenance & scope

Read-only audit of the stored canonical DB. Markets carry kalshi_demo provenance; signals/simulations carry SEED provenance for NBA seed games (final=unverified). No live API calls were made; all numbers are frozen at the stored timestamps.

_This report is evidence only. No order was placed or simulated here. All gate-pass rates reflect stored snapshots, not live state._
