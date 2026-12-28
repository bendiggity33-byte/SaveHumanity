# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

Generated: 2026-12-28T05:27:43.212266+00:00  |  Trades in audit log: 1 (EXECUTED_DEMO=0, PAPER/dry-run=1)  |  Rejected/no-trade evaluations: 239

> DEMO ONLY. Paper records are simulations, never presented as executed trades. Limitations & unverified items: docs/limitations_and_flagged_review__sh511671696d86147b.md

## 1. Rankings — best/worst trades and event types (simple tables)

### Roi by event type
| Event type | n | Win rate | ROI | Profit USD |
|---|---|---|---|---|
| sports_nba | 1 | 0.0 | None | 0.0 |

### Best settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

### Worst settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

## 2. Validation-gate performance (out-of-sample)
| Gate | PASS n | PASS precision | FAIL n | FAIL win rate | Lift |
|---|---|---|---|---|---|
| G01_FRESHNESS_PROVENANCE | 1 | 0.0 | 0 | None | 0 |
| G02_PRICE_LIQUIDITY | 1 | 0.0 | 0 | None | 0 |
| G03_NET_EDGE_AFTER_FEES | 1 | 0.0 | 0 | None | 0 |
| G04_ESTIMATOR_AGREEMENT | 0 | None | 0 | None | 0 |
| G05_OOS_STRATEGY_PRECISION | 0 | None | 0 | None | 0 |
| G06_LUCK_NOT_OUTSIDE_NOISE | 0 | None | 0 | None | 0 |
| G07_REST_TRAVEL_INJURY | 0 | None | 0 | None | 0 |
| G08_MARKET_PRIOR_SANITY | 1 | 0.0 | 0 | None | 0 |
| G09_DUPLICATE_EXPOSURE_SAFETY | 1 | 0.0 | 0 | None | 0 |
| G10_SIMULATION_SAMPLE_CALIBRATION | 1 | 0.0 | 0 | None | 0 |

Walk-forward threshold check: `{'evaluated_on_n': 1, 'candidates': {0.6: {'n': 1, 'profit_usd': 0.0}, 0.7: {'n': 1, 'profit_usd': 0.0}, 0.75: {'n': 1, 'profit_usd': 0.0}, 0.8: {'n': 1, 'profit_usd': 0.0}, 0.9: {'n': 1, 'profit_usd': 0.0}}, 'best_threshold_oos': 0.6, 'warning': 'Descriptive only until n is large; promote via new preregistration + walk-forward, never in-sample.'}`

## 3. Every trade — reasoning (entries, exits, accept/reject)

### Trade 1: KXNBAGAME-26DEC31DENMIN-DEN (sports_nba) — PAPER
- **side**: yes
- **price**: 0.51
- **p_a**: 0.6345592479315528
- **p_b**: None
- **disagreement**: None
- **blended_p**: 0.6345592479315528
- **gate_pass_rate**: 1.0
- **threshold**: 0.75
- **won**: None
- **roi**: None
- **event_start**: 2027-01-01T00:00:00Z
- **client_order_id**: None
- **Reasoning**: Estimator A (Denver @Minnesota): exp 82.8-78.7, P(home)=0.365 | 6/6 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
- **Gates**: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=PASS; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=PASS; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

## 4. Rejected opportunities — why we did NOT trade (kept for strategy testing)

1. **KXNBAGAME-27JAN02BOSPOR-POR** (sports_nba) price=0.48 — No team ratings yet for Boston/Portland (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

2. **KXNBAGAME-27JAN02BOSPOR-BOS** (sports_nba) price=0.56 — No team ratings yet for Boston/Portland (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

3. **KXNBAGAME-26DEC31NYKPHX-PHX** (sports_nba) price=0.47 — No team ratings yet for New York/Phoenix (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

4. **KXNBAGAME-26DEC31NYKPHX-NYK** (sports_nba) price=0.58 — No team ratings yet for New York/Phoenix (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

5. **KXNBAGAME-27JAN01DALHOU-HOU** (sports_nba) price=0.68 — No team ratings yet for Dallas/Houston (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

6. **KXNBAGAME-27JAN01DALHOU-DAL** (sports_nba) price=0.33 — No team ratings yet for Dallas/Houston (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

7. **KXNBAGAME-27JAN03MEMORL-ORL** (sports_nba) price=0.51 — No team ratings yet for Memphis/Orlando (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

8. **KXNBAGAME-27JAN03MEMORL-MEM** (sports_nba) price=0.53 — No team ratings yet for Memphis/Orlando (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

9. **KXNBAGAME-26DEC31MIAOKC-OKC** (sports_nba) price=0.52 — No team ratings yet for Miami/Oklahoma City (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

10. **KXNBAGAME-26DEC31MIAOKC-MIA** (sports_nba) price=0.51 — No team ratings yet for Miami/Oklahoma City (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

11. **KXNBAGAME-26DEC31LALNOP-NOP** (sports_nba) price=0.31 — No team ratings yet for Los Angeles L/New Orleans (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

12. **KXNBAGAME-26DEC31LALNOP-LAL** (sports_nba) price=0.73 — No team ratings yet for Los Angeles L/New Orleans (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

13. **KXNBAGAME-26DEC31BKNSAC-SAC** (sports_nba) price=0.44 — No team ratings yet for Brooklyn/Sacramento (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

14. **KXNBAGAME-26DEC31BKNSAC-BKN** (sports_nba) price=0.62 — No team ratings yet for Brooklyn/Sacramento (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

15. **KXNBAGAME-26DEC31MILATL-MIL** (sports_nba) price=0.29 — No team ratings yet for Milwaukee/Atlanta (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

16. **KXNBAGAME-26DEC31MILATL-ATL** (sports_nba) price=0.73 — No team ratings yet for Milwaukee/Atlanta (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

17. **KXNBAGAME-26DEC31ORLIND-ORL** (sports_nba) price=0.51 — No team ratings yet for Orlando/Indiana (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

18. **KXNBAGAME-26DEC31ORLIND-IND** (sports_nba) price=0.52 — No team ratings yet for Orlando/Indiana (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

19. **KXNBAGAME-26DEC31SASCHA-SAS** (sports_nba) price=0.72 — No team ratings yet for San Antonio/Charlotte (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

20. **KXNBAGAME-26DEC31SASCHA-CHA** (sports_nba) price=0.31 — No team ratings yet for San Antonio/Charlotte (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

21. **KXNBAGAME-26DEC31DENMIN-MIN** (sports_nba) price=0.53 — Estimator A (Denver @Minnesota): exp 82.8-78.7, P(home)=0.365 | 5/6 applicable gates passed (83.3%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=FAIL; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=PASS; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

22. **KXNBAGAME-26DEC30PHIPHX-PHX** (sports_nba) price=0.45 — No team ratings yet for Philadelphia/Phoenix (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

23. **KXNBAGAME-26DEC30PHIPHX-PHI** (sports_nba) price=0.57 — No team ratings yet for Philadelphia/Phoenix (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

24. **KXNBAGAME-26DEC30HOUGSW-HOU** (sports_nba) price=0.63 — No team ratings yet for Houston/Golden State (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

25. **KXNBAGAME-26DEC30HOUGSW-GSW** (sports_nba) price=0.39 — No team ratings yet for Houston/Golden State (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

26. **KXNBAGAME-26DEC30BOSCHI-CHI** (sports_nba) price=0.24 — No team ratings yet for Boston/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

27. **KXNBAGAME-26DEC30BOSCHI-BOS** (sports_nba) price=0.79 — No team ratings yet for Boston/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

28. **KXNBAGAME-26DEC31LACCLE-LAC** (sports_nba) price=0.25 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

29. **KXNBAGAME-26DEC31LACCLE-CLE** (sports_nba) price=0.76 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

30. **KXNFLGAME-27JAN02KCLAC-LAC** (sports_nfl) price=0.23 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

31. **KXNFLGAME-27JAN02KCLAC-KC** (sports_nfl) price=0.79 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

32. **KXNFLGAME-27JAN02WASJAC-WAS** (sports_nfl) price=0.27 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

33. **KXNFLGAME-27JAN02WASJAC-JAC** (sports_nfl) price=0.75 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

34. **KXNFLGAME-27JAN03DENNE-NE** (sports_nfl) price=0.39 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

35. **KXNFLGAME-27JAN03DENNE-DEN** (sports_nfl) price=0.63 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

36. **KXNFLGAME-27JAN03LARTB-TB** (sports_nfl) price=0.36 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

37. **KXNFLGAME-27JAN03LARTB-LAR** (sports_nfl) price=0.66 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

38. **KXNFLGAME-27JAN03DETCHI-DET** (sports_nfl) price=0.38 — No team ratings yet for Detroit/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

39. **KXNFLGAME-27JAN03DETCHI-CHI** (sports_nfl) price=0.64 — No team ratings yet for Detroit/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

40. **KXNFLGAME-27JAN03PHISF-SF** (sports_nfl) price=0.92 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

41. **KXNFLGAME-27JAN03PHISF-PHI** (sports_nfl) price=0.1 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

42. **KXNFLGAME-27JAN04HOUGB-HOU** (sports_nfl) price=0.36 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

43. **KXNFLGAME-27JAN04HOUGB-GB** (sports_nfl) price=0.67 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

44. **KXNFLGAME-26DEC31BALCIN-CIN** (sports_nfl) price=0.77 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

45. **KXNFLGAME-26DEC31BALCIN-BAL** (sports_nfl) price=0.23 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

46. **KXNFLGAME-27JAN03BUFMIA-MIA** (sports_nfl) price=0.1 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

47. **KXNFLGAME-27JAN03BUFMIA-BUF** (sports_nfl) price=0.91 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

48. **KXNFLGAME-27JAN03NOATL-NO** (sports_nfl) price=0.6 — No team ratings yet for New Orleans/Atlanta (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

49. **KXNFLGAME-27JAN03NOATL-ATL** (sports_nfl) price=0.43 — No team ratings yet for New Orleans/Atlanta (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

50. **KXNFLGAME-27JAN03INDCLE-IND** (sports_nfl) price=0.32 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

_…and 189 more rejected evaluations in the audit log._

## 5. Correlations & lessons learned
- Gate lift table (§2) is the primary correlation evidence: gates with PASS precision barely above FAIL win-rate add no information and are flagged by the self-improvement engine.
- Estimator disagreement vs outcome, rest/travel vs margin residual, and weather-revision latency are tracked in the price-time archive; see open questions.

## 6. Questions to answer to significantly increase performance
- Does estimator disagreement predict losses better than gate pass-rate alone? (needs >=100 settled demo trades)
- What is the measured rho between same-game player-prop legs, and does copula pricing beat naive-product pricing OOS?
- How many seconds after an NWS forecast revision does the Kalshi weather price reach its new level (reaction latency)?
- Is the 75% gate threshold optimal OOS, or does walk-forward evidence favour 70%/80%?
- Does pinning HCA to the measured home-win rate beat freely-fitted HCA out-of-sample (log-loss)?
- How large is the weather forecast-error sd by city/season, and does calibrating it improve weather-contract log-loss vs market?
- Do back-to-back / 3-in-4 / travel-distance adjustments improve estimator B log-loss, or are they already in the market price?
- Which injury-status changes (OUT->DOUBTFUL etc.) move prices >=$0.10, and how fast?
- For NFL/NCAAF, does player-prop empirical hit-rate (last-10) beat the normal-model probability OOS?
- Are sharp >=$0.10 jumps followed by reversal or continuation in the next hour? (price-time momentum vs overreaction)
- G01_FRESHNESS_PROVENANCE: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G02_PRICE_LIQUIDITY: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G03_NET_EDGE_AFTER_FEES: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G04_ESTIMATOR_AGREEMENT: only n=0 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G05_OOS_STRATEGY_PRECISION: only n=0 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G06_LUCK_NOT_OUTSIDE_NOISE: only n=0 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G07_REST_TRAVEL_INJURY: only n=0 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G08_MARKET_PRIOR_SANITY: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G09_DUPLICATE_EXPOSURE_SAFETY: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.
- G10_SIMULATION_SAMPLE_CALIBRATION: only n=1 PASS observations — precision estimate is unreliable; collect more demo data before trusting it.

## 7. Limitations
- See docs/limitations_and_flagged_review__sh511671696d86147b.md (tool limits, unverified endpoints/fees, demo-liquidity caveats). Flagged items do not block publication but block *staking* confidence until resolved.
