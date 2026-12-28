# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

Generated: 2026-12-28T09:40:49.563930+00:00  |  Trades in audit log: 0 (EXECUTED_DEMO=0, PAPER/dry-run=0)  |  Rejected/no-trade evaluations: 50

> DEMO ONLY. Paper records are simulations, never presented as executed trades. Limitations & unverified items: docs/limitations_and_flagged_review__sh511671696d86147b.md

## 1. Rankings — best/worst trades and event types (simple tables)

### Roi by event type
| Event type | n | Win rate | ROI | Profit USD |
|---|---|---|---|---|

### Best settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

### Worst settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

## 2. Validation-gate performance (out-of-sample)
| Gate | PASS n | PASS precision | FAIL n | FAIL win rate | Lift |
|---|---|---|---|---|---|
| — | 0 | — | 0 | — | No settled trades yet |

Walk-forward threshold check: `{'evaluated_on_n': 0, 'candidates': {0.6: {'n': 0, 'profit_usd': 0}, 0.7: {'n': 0, 'profit_usd': 0}, 0.75: {'n': 0, 'profit_usd': 0}, 0.8: {'n': 0, 'profit_usd': 0}, 0.9: {'n': 0, 'profit_usd': 0}}, 'best_threshold_oos': 0.6, 'warning': 'Descriptive only until n is large; promote via new preregistration + walk-forward, never in-sample.'}`

## 3. Every trade — reasoning (entries, exits, accept/reject)

## 4. Rejected opportunities — why we did NOT trade (kept for strategy testing)

1. **KXNBAGAME-27JAN02BOSPOR-POR** (sports_nba) price=0.48 — No team ratings yet for Boston/Portland (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

2. **KXNBAGAME-27JAN02BOSPOR-BOS** (sports_nba) price=0.56 — No team ratings yet for Boston/Portland (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

3. **KXNBAGAME-26DEC31NYKPHX-PHX** (sports_nba) price=0.51 — No team ratings yet for New York/Phoenix (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

4. **KXNBAGAME-26DEC31NYKPHX-NYK** (sports_nba) price=0.57 — No team ratings yet for New York/Phoenix (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

5. **KXNBAGAME-27JAN01DALHOU-HOU** (sports_nba) price=0.68 — No team ratings yet for Dallas/Houston (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

6. **KXNBAGAME-27JAN01DALHOU-DAL** (sports_nba) price=0.41 — No team ratings yet for Dallas/Houston (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

7. **KXNBAGAME-27JAN03MEMORL-ORL** (sports_nba) price=0.5 — No team ratings yet for Memphis/Orlando (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

8. **KXNBAGAME-27JAN03MEMORL-MEM** (sports_nba) price=0.55 — No team ratings yet for Memphis/Orlando (need >=3 verified finals each); projection only. | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

9. **KXNBAGAME-26DEC31MIAOKC-OKC** (sports_nba) price=0.51 — No team ratings yet for Miami/Oklahoma City (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

10. **KXNBAGAME-26DEC31MIAOKC-MIA** (sports_nba) price=0.53 — No team ratings yet for Miami/Oklahoma City (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

11. **KXNFLGAME-27JAN02KCLAC-LAC** (sports_nfl) price=0.23 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

12. **KXNFLGAME-27JAN02KCLAC-KC** (sports_nfl) price=0.78 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

13. **KXNFLGAME-27JAN02WASJAC-WAS** (sports_nfl) price=0.26 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

14. **KXNFLGAME-27JAN02WASJAC-JAC** (sports_nfl) price=0.75 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

15. **KXNFLGAME-27JAN03DENNE-NE** (sports_nfl) price=0.4 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

16. **KXNFLGAME-27JAN03DENNE-DEN** (sports_nfl) price=0.62 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

17. **KXNFLGAME-27JAN03LARTB-TB** (sports_nfl) price=0.36 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

18. **KXNFLGAME-27JAN03LARTB-LAR** (sports_nfl) price=0.66 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

19. **KXNFLGAME-27JAN03DETCHI-DET** (sports_nfl) price=0.38 — No team ratings yet for Detroit/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

20. **KXNFLGAME-27JAN03DETCHI-CHI** (sports_nfl) price=0.64 — No team ratings yet for Detroit/Chicago (need >=3 verified finals each); projection only. | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

21. **KXNCAAMBGAME-26DEC31TNSTUSI-USI** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

22. **KXNCAAMBGAME-26DEC31TNSTUSI-TNST** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

23. **KXNCAAMBGAME-26DEC31UTUIDHO-UTU** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

24. **KXNCAAMBGAME-26DEC31UTUIDHO-IDHO** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

25. **KXNCAAMBGAME-26DEC31UCSBCBU-UCSB** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

26. **KXNCAAMBGAME-26DEC31UCSBCBU-CBU** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

27. **KXNCAAMBGAME-26DEC31CORGONZ-GONZ** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

28. **KXNCAAMBGAME-26DEC31CORGONZ-COR** (sports_ncaam) price=1.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

29. **KXNCAAMBGAME-26DEC31UNTWICH-WICH** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

30. **KXNCAAMBGAME-26DEC31UNTWICH-UNT** (sports_ncaam) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

31. **KXNCAAWBGAME-26DEC31EWUSUU-SUU** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

32. **KXNCAAWBGAME-26DEC31EWUSUU-EWU** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

33. **KXNCAAWBGAME-26DEC31ARKVAN-VAN** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

34. **KXNCAAWBGAME-26DEC31ARKVAN-ARK** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

35. **KXNCAAWBGAME-26DEC31CCARLT-LT** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

36. **KXNCAAWBGAME-26DEC31CCARLT-CCAR** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

37. **KXNCAAWBGAME-26DEC31GASTUSA-USA** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

38. **KXNCAAWBGAME-26DEC31GASTUSA-GAST** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

39. **KXNCAAWBGAME-26DEC31DUKEUVA-UVA** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

40. **KXNCAAWBGAME-26DEC31DUKEUVA-DUKE** (sports_ncaaw) price=0.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

41. **KXNCAAFGAME-26DEC30MIAUTAH-UTAH** (sports_ncaaf) price=0.5 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

42. **KXNCAAFGAME-26DEC30MIAUTAH-MIA** (sports_ncaaf) price=0.51 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

43. **KXNCAAFGAME-27JAN11SDSTMTST-SDST** (sports_ncaaf) price=1.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

44. **KXNCAAFGAME-27JAN11SDSTMTST-MTST** (sports_ncaaf) price=1.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

45. **KXNCAAFGAME-27JAN01TEXWAKE-WAKE** (sports_ncaaf) price=1.0 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

46. **KXNCAAFGAME-27JAN01TEXWAKE-TEX** (sports_ncaaf) price=0.63 — Could not parse matchup teams from market rules (flagged for review). | 3/4 applicable gates passed (75.0%); threshold 75%; hard-veto failures: ['G02_PRICE_LIQUIDITY']; decision=NO_TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=FAIL; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

47. **KXNCAAFGAME-27JAN01IOWAND-ND** (sports_ncaaf) price=0.77 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

48. **KXNCAAFGAME-27JAN01IOWAND-IOWA** (sports_ncaaf) price=0.24 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

49. **KXNCAAFGAME-27JAN01BYUUGA-UGA** (sports_ncaaf) price=0.87 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

50. **KXNCAAFGAME-27JAN01BYUUGA-BYU** (sports_ncaaf) price=0.14 — Could not parse matchup teams from market rules (flagged for review). | 4/4 applicable gates passed (100.0%); threshold 75%; hard-veto failures: none; decision=TRADE.
   Gates: G01_FRESHNESS_PROVENANCE=PASS; G02_PRICE_LIQUIDITY=PASS; G03_NET_EDGE_AFTER_FEES=NA; G04_ESTIMATOR_AGREEMENT=NA; G05_OOS_STRATEGY_PRECISION=NA; G06_LUCK_NOT_OUTSIDE_NOISE=NA; G07_REST_TRAVEL_INJURY=NA; G08_MARKET_PRIOR_SANITY=NA; G09_DUPLICATE_EXPOSURE_SAFETY=PASS; G10_SIMULATION_SAMPLE_CALIBRATION=PASS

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

## 7. Limitations
- See docs/limitations_and_flagged_review__sh511671696d86147b.md (tool limits, unverified endpoints/fees, demo-liquidity caveats). Flagged items do not block publication but block *staking* confidence until resolved.
