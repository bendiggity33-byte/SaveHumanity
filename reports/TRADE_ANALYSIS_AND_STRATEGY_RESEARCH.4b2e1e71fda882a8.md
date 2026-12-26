# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: `2026-12-26T21:20:13Z`
- Provenance: `{"enrichment": {"historical_finals": 1, "injury_rows": 107, "markets_seen": 100, "mode": "espn_fallback", "note": "ESPN unofficial (stats.nba.com unreachable from runners). Demo execution stays blocked by G04; projections/paper only.", "prop_diag": {"attached": 1248, "markets_seen": 1845, "modeling": {"errors": [], "gamelogs_fetched": 60, "players_matched": 63, "props_modeled": 120, "rosters_fetched": 10, "skipped_no_price": 1103}, "parsed": 1783, "series_counts": {"KXNBA3PT": 377, "KXNBAAST": 283, "KXNBABLK": 65, "KXNBAPRA": 244, "KXNBAPTS": 334, "KXNBAREB": 369, "KXNBASTL": 173}, "unmatched": 535, "unparsed_sample": ["KXNBAPTS-26DEC26DETCHI-DETKHUERTERSF-5", "KXNBAPTS-26DEC26DETCHI-DETKHUERTERSF-20", "KXNBAPTS-26DEC26DETCHI-DETKHUERTERSF-15", "KXNBAPTS-26DEC26DETCHI-DETKHUERTERSF-10", "KXNBAPTS-26DEC26DETCHI-DETIJOESF-25", "KXNBAPTS-26DEC26DETCHI-DETIJOESF-20", "KXNBAPTS-26DEC26DETCHI-DETIJOESF-15", "KXNBAPTS-26DEC26DETCHI-DETIJOESF-10", "KXNBAPTS-26DEC26CHAATL-CHADSCHRODERPG-20", "KXNBAPTS-26DEC26CHAATL-CHADSCHRODERPG-15"]}, "slate_meta": {"games_built": 15, "note": "schedule_dates left empty in live slate (rest computed downstream only when schedule history supplied); player props require per-market parsing and are added only via matched Kalshi prop markets (not invented).", "skipped": [{"game": "WSH@CLE", "reason": "no Kalshi demo market matched both teams"}]}, "teams_rated": 30, "weather_diag": {"built": 28, "forecasts_ok": 7, "markets_seen": 84}, "weather_markets": 28}, "http_status": 200, "retrieved_at": "2026-12-26T21:20:12Z", "sha256": "b61c4db5fca3c9e9afc26d7db32bfbfd634d16e1a6af7bc3094c64d0b061ec2d", "source_class": "UNOFFICIAL_FLAGGED_ESPN", "source_url": "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"}`
- Ledger: `{"entries": 334, "message": "chain intact: 334 entries", "valid": true}`
- Mode note: trades are labelled PAPER / DEMO_API / MOCK in every row. Paper fills assume the quoted price; they are not evidence of executable edge.

## 1. Executive summary
- Decisions recorded: 279 (0 placed, 279 rejected/considered).
- Settled trades: 0; total realised PnL (gross of fees): $0.00.

## 2. Strategy scorecard (self-improvement input)
_No rows._

### Suggestions generated this cycle (see docs/SUGGESTIONS_AND_CHANGES.md)
- **SUG-2026-12-26-NONE** [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.

## 3. Ranking — best performing event types
_No rows._

## 4. Ranking — best placed trades (settled)
_No rows._

## 5. Every trade & opportunity — reasoning (entries, exits, rejections)
### Decision #1 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #2 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 260739.21} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=260739.21 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #3 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #4 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #5 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #6 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.42 | Edge: 0.2036 | EV/contract: 0.2036
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.42; edge +0.204. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 35.1% -> half-Kelly x confidence x0.7 (HIGH) = 12.29 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.203612 | 0.04 | edge +0.204 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #7 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #8 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #9 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #10 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #11 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #12 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 261381.04} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=261381.04 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #13 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #14 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #15 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #16 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #17 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #18 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #19 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #20 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #21 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #22 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #23 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #24 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #25 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #26 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #27 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #28 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #29 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #30 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #31 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #32 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #33 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #34 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #35 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #36 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #37 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #38 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.9772 | Market price (USD): 0.39 | Edge: 0.5872 | EV/contract: 0.5872
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.977; market $0.39; edge +0.587. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 96.3% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.33 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.58725 | 0.06 | edge +0.587 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #39 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0098 | Market price (USD): 0.0 | Edge: 0.0098 | EV/contract: 0.0098
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.010; market $0.00; edge +0.010. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.009815 | 0.06 | edge +0.010 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #40 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #41 — KXHIGHPHIL-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHPHIL) | Model prob: 0.0478 | Market price (USD): 0.02 | Edge: 0.0278 | EV/contract: 0.0278
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.02; edge +0.028. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 2.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.51 raw units -> capped/rounded 0.50 units = 250 contracts at $0.02
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02779 | 0.06 | edge +0.028 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #42 — KXHIGHPHIL-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHPHIL) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #43 — KXHIGHPHIL-26DEC25-T52 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T52`
- Selection: YES above 52.0F (KXHIGHPHIL) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 52.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #44 — KXHIGHPHIL-26DEC25-T45 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T45`
- Selection: YES above 45.0F (KXHIGHPHIL) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 45.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #45 — KXHIGHMIA-26DEC26-T80 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T80`
- Selection: YES above 80.0F (KXHIGHMIA) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 80.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #46 — KXHIGHMIA-26DEC26-T73 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T73`
- Selection: YES above 73.0F (KXHIGHMIA) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 73.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #47 — KXHIGHMIA-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHMIA) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #48 — KXHIGHMIA-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHMIA) | Model prob: 0.9902 | Market price (USD): 0.01 | Edge: 0.9802 | EV/contract: 0.9802
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.990; market $0.01; edge +0.980. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.82 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.980185 | 0.06 | edge +0.980 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #49 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #50 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 261691.95} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=261691.95 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #51 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #52 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #53 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #54 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #55 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #56 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #57 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #58 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #59 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #60 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #61 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #62 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #63 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #64 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #65 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #66 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #67 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #68 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #69 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #70 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #71 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #72 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #73 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #74 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #75 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #76 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.9772 | Market price (USD): 0.48 | Edge: 0.4972 | EV/contract: 0.4972
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.977; market $0.48; edge +0.497. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 95.6% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.21 raw units -> capped/rounded 3.00 units = 62 contracts at $0.48
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.49725 | 0.06 | edge +0.497 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #77 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0098 | Market price (USD): 0.0 | Edge: 0.0098 | EV/contract: 0.0098
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.010; market $0.00; edge +0.010. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.009815 | 0.06 | edge +0.010 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #78 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #79 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.39 | Edge: 0.335 | EV/contract: 0.335
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.39; edge +0.335. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.9% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.38 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.335034 | 0.04 | edge +0.335 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.03999999999999998, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03999999999999998 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #80 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 266383.37} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=266383.37 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #81 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.43 | Edge: 0.1138 | EV/contract: 0.1138
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.43; edge +0.114. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 20.0% -> half-Kelly x confidence x0.7 (HIGH) = 6.99 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.113846 | 0.04 | edge +0.114 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #82 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #83 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #84 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #85 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.34 | Edge: 0.2758 | EV/contract: 0.2758
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.34; edge +0.276. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 41.8% -> half-Kelly x confidence x0.7 (HIGH) = 14.62 raw units -> capped/rounded 3.00 units = 88 contracts at $0.34 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.275766 | 0.04 | edge +0.276 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.03999999999999998, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03999999999999998 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #86 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #87 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #88 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #89 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #90 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #91 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #92 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #93 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #94 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #95 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #96 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #97 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #98 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #99 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #100 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #101 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #102 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #103 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #104 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #105 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #106 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.7475 | Market price (USD): 0.39 | Edge: 0.3575 | EV/contract: 0.3575
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.39; edge +0.358. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 58.6% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.55 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357507 | 0.06 | edge +0.358 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #107 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0001 | Market price (USD): 0.0 | Edge: 0.0001 | EV/contract: 0.0001
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.000123 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #108 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #109 — KXHIGHPHIL-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHPHIL) | Model prob: 0.0478 | Market price (USD): 0.02 | Edge: 0.0278 | EV/contract: 0.0278
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.02; edge +0.028. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 2.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.51 raw units -> capped/rounded 0.50 units = 250 contracts at $0.02
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02779 | 0.06 | edge +0.028 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #110 — KXHIGHPHIL-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHPHIL) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #111 — KXHIGHPHIL-26DEC25-T52 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T52`
- Selection: YES above 52.0F (KXHIGHPHIL) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 52.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #112 — KXHIGHPHIL-26DEC25-T45 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T45`
- Selection: YES above 45.0F (KXHIGHPHIL) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 45.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #113 — KXHIGHMIA-26DEC26-T80 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T80`
- Selection: YES above 80.0F (KXHIGHMIA) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 80.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #114 — KXHIGHMIA-26DEC26-T73 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T73`
- Selection: YES above 73.0F (KXHIGHMIA) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 73.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #115 — KXHIGHMIA-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHMIA) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #116 — KXHIGHMIA-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHMIA) | Model prob: 0.9902 | Market price (USD): 0.01 | Edge: 0.9802 | EV/contract: 0.9802
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.990; market $0.01; edge +0.980. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.82 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.980185 | 0.06 | edge +0.980 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #117 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.35 | Edge: 0.3672 | EV/contract: 0.3672
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.35; edge +0.367. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 56.5% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.86 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.367193 | 0.04 | edge +0.367 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 54165.9} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #118 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|points>24.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 24.5 points | Model prob: 0.0444 | Market price (USD): 0.07 | Edge: -0.0256 | EV/contract: -0.0256
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.4 sd=6.0 P(over)=0.044 (MC 0.038); empirical 9/10 flag=False (hit rate 10%); market $0.07; edge -0.026. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.025625 | 0.05 | edge -0.026 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005875 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #119 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 19.5 points | Model prob: 0.1939 | Market price (USD): 0.24 | Edge: -0.0461 | EV/contract: -0.0461
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.4 sd=6.0 P(over)=0.194 (MC 0.194); empirical 9/10 flag=False (hit rate 30%); market $0.24; edge -0.046. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.046069 | 0.05 | edge -0.046 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000431 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #120 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 14.5 points | Model prob: 0.49 | Market price (USD): 0.62 | Edge: -0.13 | EV/contract: -0.13
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.4 sd=6.0 P(over)=0.490 (MC 0.496); empirical 9/10 flag=False (hit rate 70%); market $0.62; edge -0.130. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.129963 | 0.05 | edge -0.130 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.006463 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #121 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 9.5 points | Model prob: 0.792 | Market price (USD): 0.93 | Edge: -0.138 | EV/contract: -0.138
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.4 sd=6.0 P(over)=0.792 (MC 0.792); empirical 9/10 flag=True (hit rate 90%); market $0.93; edge -0.138. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.137951 | 0.05 | edge -0.138 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000201 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #122 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 7.5 rebounds | Model prob: 0.4849 | Market price (USD): 0.3 | Edge: 0.1849 | EV/contract: 0.1849
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.4 P(over)=0.485 (MC 0.491); empirical 9/10 flag=False (hit rate 50%); market $0.30; edge +0.185. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 26.4% -> half-Kelly x confidence x1.0 (HIGH) = 13.21 raw units -> capped/rounded 3.00 units = 100 contracts at $0.30 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.184936 | 0.05 | edge +0.185 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005814 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #123 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 5.5 rebounds | Model prob: 0.7075 | Market price (USD): 0.62 | Edge: 0.0875 | EV/contract: 0.0875
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.4 P(over)=0.708 (MC 0.707); empirical 9/10 flag=False (hit rate 50%); market $0.62; edge +0.088. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 23.0% -> half-Kelly x confidence x1.0 (HIGH) = 11.51 raw units -> capped/rounded 3.00 units = 48 contracts at $0.62 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.087503 | 0.05 | edge +0.088 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000253 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #124 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 3.5 rebounds | Model prob: 0.8708 | Market price (USD): 0.89 | Edge: -0.0192 | EV/contract: -0.0192
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.4 P(over)=0.871 (MC 0.870); empirical 9/10 flag=True (hit rate 90%); market $0.89; edge -0.019. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.019242 | 0.05 | edge -0.019 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001258 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #125 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|rebounds>11.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 11.5 rebounds | Model prob: 0.114 | Market price (USD): 0.03 | Edge: 0.084 | EV/contract: 0.084
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.4 P(over)=0.114 (MC 0.114); empirical 9/10 flag=False (hit rate 10%); market $0.03; edge +0.084. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 8.7% -> half-Kelly x confidence x1.0 (HIGH) = 4.33 raw units -> capped/rounded 3.00 units = 1000 contracts at $0.03 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.084002 | 0.05 | edge +0.084 vs floor +0.050 |
| G02_AGREEMENT | PASS | 2e-06 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #126 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|rebounds>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 9.5 rebounds | Model prob: 0.2671 | Market price (USD): 0.12 | Edge: 0.1471 | EV/contract: 0.1471
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.4 P(over)=0.267 (MC 0.266); empirical 9/10 flag=False (hit rate 30%); market $0.12; edge +0.147. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 16.7% -> half-Kelly x confidence x1.0 (HIGH) = 8.36 raw units -> capped/rounded 3.00 units = 250 contracts at $0.12 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147088 | 0.05 | edge +0.147 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001088 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #127 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 3.5 assists | Model prob: 0.3554 | Market price (USD): 0.19 | Edge: 0.1654 | EV/contract: 0.1654
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=2.1 P(over)=0.355 (MC 0.358); empirical 9/10 flag=False (hit rate 20%); market $0.19; edge +0.165. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 20.4% -> half-Kelly x confidence x1.0 (HIGH) = 10.21 raw units -> capped/rounded 3.00 units = 157 contracts at $0.19 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.16541 | 0.05 | edge +0.165 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00234 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #128 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|assists>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 1.5 assists | Model prob: 0.7266 | Market price (USD): 0.75 | Edge: -0.0234 | EV/contract: -0.0234
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=2.1 P(over)=0.727 (MC 0.727); empirical 9/10 flag=True (hit rate 90%); market $0.75; edge -0.023. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.023396 | 0.05 | edge -0.023 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000146 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #129 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|threes>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 4.5 threes | Model prob: 0.0939 | Market price (USD): 0.05 | Edge: 0.0439 | EV/contract: 0.0439
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=2.0 P(over)=0.094 (MC 0.090); empirical 9/10 flag=False (hit rate 20%); market $0.05; edge +0.044. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 4.6% -> half-Kelly x confidence x1.0 (HIGH) = 2.31 raw units -> capped/rounded 2.25 units = 450 contracts at $0.05 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.043907 | 0.05 | edge +0.044 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003907 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #130 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 3.5 threes | Model prob: 0.2102 | Market price (USD): 0.13 | Edge: 0.0802 | EV/contract: 0.0802
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=2.0 P(over)=0.210 (MC 0.211); empirical 9/10 flag=False (hit rate 30%); market $0.13; edge +0.080. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 9.2% -> half-Kelly x confidence x1.0 (HIGH) = 4.61 raw units -> capped/rounded 3.00 units = 230 contracts at $0.13 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.080244 | 0.05 | edge +0.080 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000506 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #131 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 2.5 threes | Model prob: 0.3843 | Market price (USD): 0.34 | Edge: 0.0443 | EV/contract: 0.0443
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=2.0 P(over)=0.384 (MC 0.393); empirical 9/10 flag=False (hit rate 50%); market $0.34; edge +0.044. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 6.7% -> half-Kelly x confidence x1.0 (HIGH) = 3.36 raw units -> capped/rounded 3.00 units = 88 contracts at $0.34 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.044349 | 0.05 | edge +0.044 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.008401 | 0.15 | estimator disagreement 0.008 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #132 — NBA|2026-12-26|CHA@ATL|Onyeka Okongwu|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Onyeka Okongwu OVER 1.5 threes | Model prob: 0.5861 | Market price (USD): 0.71 | Edge: -0.1239 | EV/contract: -0.1239
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=2.0 P(over)=0.586 (MC 0.588); empirical 9/10 flag=False (hit rate 60%); market $0.71; edge -0.124. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.123942 | 0.05 | edge -0.124 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002192 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #133 — NBA|2026-12-26|CHA@ATL|Naz Reid|points>24.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 24.5 points | Model prob: 0.271 | Market price (USD): 0.15 | Edge: 0.121 | EV/contract: 0.121
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.4 P(over)=0.271 (MC 0.270); empirical 9/10 flag=False (hit rate 10%); market $0.15; edge +0.121. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 14.2% -> half-Kelly x confidence x1.0 (HIGH) = 7.12 raw units -> capped/rounded 3.00 units = 200 contracts at $0.15 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.121015 | 0.05 | edge +0.121 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001015 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #134 — NBA|2026-12-26|CHA@ATL|Naz Reid|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 19.5 points | Model prob: 0.4943 | Market price (USD): 0.44 | Edge: 0.0543 | EV/contract: 0.0543
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.4 P(over)=0.494 (MC 0.501); empirical 9/10 flag=False (hit rate 40%); market $0.44; edge +0.054. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 9.7% -> half-Kelly x confidence x1.0 (HIGH) = 4.85 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.054332 | 0.05 | edge +0.054 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.006418 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #135 — NBA|2026-12-26|CHA@ATL|Naz Reid|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 14.5 points | Model prob: 0.7195 | Market price (USD): 0.76 | Edge: -0.0405 | EV/contract: -0.0405
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.4 P(over)=0.719 (MC 0.718); empirical 9/10 flag=False (hit rate 50%); market $0.76; edge -0.041. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.040509 | 0.05 | edge -0.041 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001241 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #136 — NBA|2026-12-26|CHA@ATL|Naz Reid|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 9.5 points | Model prob: 0.8804 | Market price (USD): 0.92 | Edge: -0.0396 | EV/contract: -0.0396
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.4 P(over)=0.880 (MC 0.880); empirical 9/10 flag=False (hit rate 60%); market $0.92; edge -0.040. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.039624 | 0.05 | edge -0.040 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000626 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #137 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 3.5 rebounds | Model prob: 0.9244 | Market price (USD): 0.97 | Edge: -0.0456 | EV/contract: -0.0456
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.924 (MC 0.927); empirical 9/10 flag=True (hit rate 90%); market $0.97; edge -0.046. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.045569 | 0.05 | edge -0.046 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003069 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #138 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 7.5 rebounds | Model prob: 0.669 | Market price (USD): 0.56 | Edge: 0.109 | EV/contract: 0.109
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.669 (MC 0.674); empirical 9/10 flag=False (hit rate 80%); market $0.56; edge +0.109. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 24.8% -> half-Kelly x confidence x1.0 (HIGH) = 12.39 raw units -> capped/rounded 3.00 units = 53 contracts at $0.56 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.109036 | 0.05 | edge +0.109 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005214 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #139 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 5.5 rebounds | Model prob: 0.8255 | Market price (USD): 0.85 | Edge: -0.0245 | EV/contract: -0.0245
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.825 (MC 0.827); empirical 9/10 flag=True (hit rate 90%); market $0.85; edge -0.025. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.024537 | 0.05 | edge -0.025 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001287 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #140 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>13.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 13.5 rebounds | Model prob: 0.1445 | Market price (USD): 0.03 | Edge: 0.1145 | EV/contract: 0.1145
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.145 (MC 0.144); empirical 9/10 flag=False (hit rate 30%); market $0.03; edge +0.115. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 11.8% -> half-Kelly x confidence x1.0 (HIGH) = 5.90 raw units -> capped/rounded 3.00 units = 1000 contracts at $0.03 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.114538 | 0.05 | edge +0.115 vs floor +0.050 |
| G02_AGREEMENT | PASS | 3.8e-05 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #141 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>11.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 11.5 rebounds | Model prob: 0.2874 | Market price (USD): 0.12 | Edge: 0.1674 | EV/contract: 0.1674
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.287 (MC 0.287); empirical 9/10 flag=False (hit rate 30%); market $0.12; edge +0.167. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.0% -> half-Kelly x confidence x1.0 (HIGH) = 9.51 raw units -> capped/rounded 3.00 units = 250 contracts at $0.12 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.167393 | 0.05 | edge +0.167 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000393 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #142 — NBA|2026-12-26|CHA@ATL|Naz Reid|rebounds>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 9.5 rebounds | Model prob: 0.4753 | Market price (USD): 0.28 | Edge: 0.1953 | EV/contract: 0.1953
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.3 sd=4.0 P(over)=0.475 (MC 0.482); empirical 9/10 flag=False (hit rate 30%); market $0.28; edge +0.195. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 27.1% -> half-Kelly x confidence x1.0 (HIGH) = 13.56 raw units -> capped/rounded 3.00 units = 107 contracts at $0.28 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.195328 | 0.05 | edge +0.195 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.006672 | 0.15 | estimator disagreement 0.007 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #143 — NBA|2026-12-26|CHA@ATL|Naz Reid|assists>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 5.5 assists | Model prob: 0.0407 | Market price (USD): 0.17 | Edge: -0.1293 | EV/contract: -0.1293
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.8 sd=1.6 P(over)=0.041 (MC 0.036); empirical 9/10 flag=False (hit rate 10%); market $0.17; edge -0.129. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.129334 | 0.05 | edge -0.129 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004916 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #144 — NBA|2026-12-26|CHA@ATL|Naz Reid|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 3.5 assists | Model prob: 0.3204 | Market price (USD): 0.79 | Edge: -0.4696 | EV/contract: -0.4696
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.8 sd=1.6 P(over)=0.320 (MC 0.322); empirical 9/10 flag=False (hit rate 20%); market $0.79; edge -0.470. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.469642 | 0.05 | edge -0.470 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001642 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #145 — NBA|2026-12-26|CHA@ATL|Naz Reid|threes>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 4.5 threes | Model prob: 0.1418 | Market price (USD): 0.06 | Edge: 0.0818 | EV/contract: 0.0818
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.7 P(over)=0.142 (MC 0.143); empirical 9/10 flag=False (hit rate 10%); market $0.06; edge +0.082. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 8.7% -> half-Kelly x confidence x1.0 (HIGH) = 4.35 raw units -> capped/rounded 3.00 units = 500 contracts at $0.06 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.081787 | 0.05 | edge +0.082 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001213 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #146 — NBA|2026-12-26|CHA@ATL|Naz Reid|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 3.5 threes | Model prob: 0.3126 | Market price (USD): 0.19 | Edge: 0.1226 | EV/contract: 0.1226
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.7 P(over)=0.313 (MC 0.315); empirical 9/10 flag=False (hit rate 20%); market $0.19; edge +0.123. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 15.1% -> half-Kelly x confidence x1.0 (HIGH) = 7.57 raw units -> capped/rounded 3.00 units = 157 contracts at $0.19 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.122615 | 0.05 | edge +0.123 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002385 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #147 — NBA|2026-12-26|CHA@ATL|Naz Reid|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 2.5 threes | Model prob: 0.538 | Market price (USD): 0.41 | Edge: 0.128 | EV/contract: 0.128
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.7 P(over)=0.538 (MC 0.542); empirical 9/10 flag=False (hit rate 40%); market $0.41; edge +0.128. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.7% -> half-Kelly x confidence x1.0 (HIGH) = 10.85 raw units -> capped/rounded 3.00 units = 73 contracts at $0.41 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.128011 | 0.05 | edge +0.128 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004489 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #148 — NBA|2026-12-26|CHA@ATL|Naz Reid|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Naz Reid OVER 1.5 threes | Model prob: 0.7515 | Market price (USD): 0.73 | Edge: 0.0215 | EV/contract: 0.0215
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.7 P(over)=0.752 (MC 0.750); empirical 9/10 flag=False (hit rate 70%); market $0.73; edge +0.022. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 8.0% -> half-Kelly x confidence x1.0 (HIGH) = 3.99 raw units -> capped/rounded 3.00 units = 41 contracts at $0.73 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.021525 | 0.05 | edge +0.022 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001525 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #149 — NBA|2026-12-26|CHA@ATL|Brandon Miller|points>29.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 29.5 points | Model prob: 0.1104 | Market price (USD): 0.33 | Edge: -0.2196 | EV/contract: -0.2196
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.2 P(over)=0.110 (MC 0.109); empirical 9/10 flag=False (hit rate 10%); market $0.33; edge -0.220. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.219643 | 0.05 | edge -0.220 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001107 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #150 — NBA|2026-12-26|CHA@ATL|Brandon Miller|points>24.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 24.5 points | Model prob: 0.2691 | Market price (USD): 0.64 | Edge: -0.3709 | EV/contract: -0.3709
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.2 P(over)=0.269 (MC 0.268); empirical 9/10 flag=False (hit rate 20%); market $0.64; edge -0.371. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.370887 | 0.05 | edge -0.371 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000863 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #151 — NBA|2026-12-26|CHA@ATL|Brandon Miller|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 19.5 points | Model prob: 0.4975 | Market price (USD): 0.9 | Edge: -0.4025 | EV/contract: -0.4025
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=19.4 sd=8.2 P(over)=0.497 (MC 0.502); empirical 9/10 flag=False (hit rate 40%); market $0.90; edge -0.403. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.40254 | 0.05 | edge -0.403 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00504 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #152 — NBA|2026-12-26|CHA@ATL|Brandon Miller|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 7.5 rebounds | Model prob: 0.181 | Market price (USD): 0.11 | Edge: 0.071 | EV/contract: 0.071
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.5 sd=3.3 P(over)=0.181 (MC 0.178); empirical 9/10 flag=False (hit rate 20%); market $0.11; edge +0.071. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 8.0% -> half-Kelly x confidence x1.0 (HIGH) = 3.99 raw units -> capped/rounded 3.00 units = 272 contracts at $0.11 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.070979 | 0.05 | edge +0.071 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002979 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #153 — NBA|2026-12-26|CHA@ATL|Brandon Miller|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 5.5 rebounds | Model prob: 0.3799 | Market price (USD): 0.37 | Edge: 0.0099 | EV/contract: 0.0099
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.5 sd=3.3 P(over)=0.380 (MC 0.388); empirical 9/10 flag=False (hit rate 20%); market $0.37; edge +0.010. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 1.6% -> half-Kelly x confidence x1.0 (HIGH) = 0.78 raw units -> capped/rounded 0.75 units = 20 contracts at $0.37 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.009856 | 0.05 | edge +0.010 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.007644 | 0.15 | estimator disagreement 0.008 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #154 — NBA|2026-12-26|CHA@ATL|Brandon Miller|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 3.5 rebounds | Model prob: 0.6179 | Market price (USD): 0.78 | Edge: -0.1621 | EV/contract: -0.1621
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.5 sd=3.3 P(over)=0.618 (MC 0.620); empirical 9/10 flag=False (hit rate 70%); market $0.78; edge -0.162. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.162118 | 0.05 | edge -0.162 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001868 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #155 — NBA|2026-12-26|CHA@ATL|Brandon Miller|assists>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 7.5 assists | Model prob: 0.0004 | Market price (USD): 0.09 | Edge: -0.0896 | EV/contract: -0.0896
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.0 sd=1.3 P(over)=0.000 (MC 0.000); empirical 9/10 flag=False (hit rate 0%); market $0.09; edge -0.090. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.089574 | 0.05 | edge -0.090 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000426 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #156 — NBA|2026-12-26|CHA@ATL|Brandon Miller|assists>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 5.5 assists | Model prob: 0.0329 | Market price (USD): 0.38 | Edge: -0.3471 | EV/contract: -0.3471
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.0 sd=1.3 P(over)=0.033 (MC 0.028); empirical 9/10 flag=False (hit rate 10%); market $0.38; edge -0.347. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.347132 | 0.05 | edge -0.347 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005368 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #157 — NBA|2026-12-26|CHA@ATL|Brandon Miller|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 3.5 assists | Model prob: 0.3651 | Market price (USD): 0.89 | Edge: -0.5249 | EV/contract: -0.5249
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.0 sd=1.3 P(over)=0.365 (MC 0.368); empirical 9/10 flag=False (hit rate 40%); market $0.89; edge -0.525. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.524912 | 0.05 | edge -0.525 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003412 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #158 — NBA|2026-12-26|CHA@ATL|Brandon Miller|threes>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 5.5 threes | Model prob: 0.0041 | Market price (USD): 0.04 | Edge: -0.0359 | EV/contract: -0.0359
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.1 P(over)=0.004 (MC 0.003); empirical 9/10 flag=False (hit rate 0%); market $0.04; edge -0.036. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.035877 | 0.05 | edge -0.036 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001373 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #159 — NBA|2026-12-26|CHA@ATL|Brandon Miller|threes>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 4.5 threes | Model prob: 0.0448 | Market price (USD): 0.13 | Edge: -0.0852 | EV/contract: -0.0852
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.1 P(over)=0.045 (MC 0.039); empirical 9/10 flag=False (hit rate 0%); market $0.13; edge -0.085. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.085229 | 0.05 | edge -0.085 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005521 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #160 — NBA|2026-12-26|CHA@ATL|Brandon Miller|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 3.5 threes | Model prob: 0.2255 | Market price (USD): 0.3 | Edge: -0.0745 | EV/contract: -0.0745
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.1 P(over)=0.225 (MC 0.225); empirical 9/10 flag=False (hit rate 20%); market $0.30; edge -0.075. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.074529 | 0.05 | edge -0.075 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000221 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #161 — NBA|2026-12-26|CHA@ATL|Brandon Miller|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 2.5 threes | Model prob: 0.5754 | Market price (USD): 0.55 | Edge: 0.0254 | EV/contract: 0.0254
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.1 P(over)=0.575 (MC 0.579); empirical 9/10 flag=False (hit rate 30%); market $0.55; edge +0.025. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 5.6% -> half-Kelly x confidence x1.0 (HIGH) = 2.82 raw units -> capped/rounded 2.75 units = 49 contracts at $0.55 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.025396 | 0.05 | edge +0.025 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003854 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #162 — NBA|2026-12-26|CHA@ATL|Brandon Miller|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Brandon Miller OVER 1.5 threes | Model prob: 0.8716 | Market price (USD): 0.84 | Edge: 0.0316 | EV/contract: 0.0316
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.1 P(over)=0.872 (MC 0.870); empirical 9/10 flag=False (hit rate 80%); market $0.84; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.8% -> half-Kelly x confidence x1.0 (HIGH) = 9.88 raw units -> capped/rounded 3.00 units = 35 contracts at $0.84 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.031625 | 0.05 | edge +0.032 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001375 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #163 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|points>29.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 29.5 points | Model prob: 0.0958 | Market price (USD): 0.13 | Edge: -0.0342 | EV/contract: -0.0342
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=21.5 sd=6.1 P(over)=0.096 (MC 0.092); empirical 9/10 flag=False (hit rate 10%); market $0.13; edge -0.034. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.034183 | 0.05 | edge -0.034 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003567 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #164 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|points>24.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 24.5 points | Model prob: 0.3129 | Market price (USD): 0.31 | Edge: 0.0029 | EV/contract: 0.0029
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=21.5 sd=6.1 P(over)=0.313 (MC 0.315); empirical 9/10 flag=False (hit rate 10%); market $0.31; edge +0.003. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 0.4% -> half-Kelly x confidence x1.0 (HIGH) = 0.21 raw units -> capped/rounded 0.00 units = 0 contracts at $0.31 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.002928 | 0.05 | edge +0.003 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002072 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #165 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 19.5 points | Model prob: 0.6295 | Market price (USD): 0.67 | Edge: -0.0405 | EV/contract: -0.0405
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=21.5 sd=6.1 P(over)=0.630 (MC 0.631); empirical 9/10 flag=False (hit rate 60%); market $0.67; edge -0.040. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.040463 | 0.05 | edge -0.040 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001713 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #166 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 14.5 points | Model prob: 0.8747 | Market price (USD): 0.87 | Edge: 0.0047 | EV/contract: 0.0047
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=21.5 sd=6.1 P(over)=0.875 (MC 0.875); empirical 9/10 flag=True (hit rate 90%); market $0.87; edge +0.005. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.6% -> half-Kelly x confidence x1.0 (HIGH) = 1.80 raw units -> capped/rounded 1.75 units = 20 contracts at $0.87 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.004685 | 0.05 | edge +0.005 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000185 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #167 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 5.5 rebounds | Model prob: 0.1596 | Market price (USD): 0.09 | Edge: 0.0696 | EV/contract: 0.0696
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.6 sd=1.9 P(over)=0.160 (MC 0.158); empirical 9/10 flag=False (hit rate 20%); market $0.09; edge +0.070. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.7% -> half-Kelly x confidence x1.0 (HIGH) = 3.83 raw units -> capped/rounded 3.00 units = 333 contracts at $0.09 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.069638 | 0.05 | edge +0.070 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001888 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #168 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 3.5 rebounds | Model prob: 0.5251 | Market price (USD): 0.33 | Edge: 0.1951 | EV/contract: 0.1951
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.6 sd=1.9 P(over)=0.525 (MC 0.530); empirical 9/10 flag=False (hit rate 30%); market $0.33; edge +0.195. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 29.1% -> half-Kelly x confidence x1.0 (HIGH) = 14.56 raw units -> capped/rounded 3.00 units = 90 contracts at $0.33 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.19514 | 0.05 | edge +0.195 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00511 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #169 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|rebounds>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 1.5 rebounds | Model prob: 0.8691 | Market price (USD): 0.72 | Edge: 0.1491 | EV/contract: 0.1491
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.6 sd=1.9 P(over)=0.869 (MC 0.868); empirical 9/10 flag=True (hit rate 90%); market $0.72; edge +0.149. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 53.2% -> half-Kelly x confidence x1.0 (HIGH) = 26.62 raw units -> capped/rounded 3.00 units = 41 contracts at $0.72 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.149083 | 0.05 | edge +0.149 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000833 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #170 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 3.5 assists | Model prob: 0.421 | Market price (USD): 0.3 | Edge: 0.121 | EV/contract: 0.121
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.2 sd=1.3 P(over)=0.421 (MC 0.433); empirical 9/10 flag=False (hit rate 40%); market $0.30; edge +0.121. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 17.3% -> half-Kelly x confidence x1.0 (HIGH) = 8.64 raw units -> capped/rounded 3.00 units = 100 contracts at $0.30 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.121009 | 0.05 | edge +0.121 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.012491 | 0.15 | estimator disagreement 0.012 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #171 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|assists>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 1.5 assists | Model prob: 0.9001 | Market price (USD): 0.82 | Edge: 0.0801 | EV/contract: 0.0801
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.2 sd=1.3 P(over)=0.900 (MC 0.902); empirical 9/10 flag=True (hit rate 100%); market $0.82; edge +0.080. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 44.5% -> half-Kelly x confidence x1.0 (HIGH) = 22.26 raw units -> capped/rounded 3.00 units = 36 contracts at $0.82 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.080128 | 0.05 | edge +0.080 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001872 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #172 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|threes>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 5.5 threes | Model prob: 0.0616 | Market price (USD): 0.05 | Edge: 0.0116 | EV/contract: 0.0116
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.3 sd=1.4 P(over)=0.062 (MC 0.057); empirical 9/10 flag=False (hit rate 0%); market $0.05; edge +0.012. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 1.2% -> half-Kelly x confidence x1.0 (HIGH) = 0.61 raw units -> capped/rounded 0.50 units = 100 contracts at $0.05 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.011606 | 0.05 | edge +0.012 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004606 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #173 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|threes>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 4.5 threes | Model prob: 0.1999 | Market price (USD): 0.13 | Edge: 0.0699 | EV/contract: 0.0699
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.3 sd=1.4 P(over)=0.200 (MC 0.199); empirical 9/10 flag=False (hit rate 10%); market $0.13; edge +0.070. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 8.0% -> half-Kelly x confidence x1.0 (HIGH) = 4.02 raw units -> capped/rounded 3.00 units = 230 contracts at $0.13 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.069878 | 0.05 | edge +0.070 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000628 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #174 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 3.5 threes | Model prob: 0.4433 | Market price (USD): 0.32 | Edge: 0.1233 | EV/contract: 0.1233
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.3 sd=1.4 P(over)=0.443 (MC 0.452); empirical 9/10 flag=False (hit rate 10%); market $0.32; edge +0.123. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 18.1% -> half-Kelly x confidence x1.0 (HIGH) = 9.06 raw units -> capped/rounded 3.00 units = 93 contracts at $0.32 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123273 | 0.05 | edge +0.123 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.008227 | 0.15 | estimator disagreement 0.008 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #175 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 2.5 threes | Model prob: 0.7111 | Market price (USD): 0.59 | Edge: 0.1211 | EV/contract: 0.1211
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.3 sd=1.4 P(over)=0.711 (MC 0.709); empirical 9/10 flag=False (hit rate 60%); market $0.59; edge +0.121. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 29.5% -> half-Kelly x confidence x1.0 (HIGH) = 14.77 raw units -> capped/rounded 3.00 units = 50 contracts at $0.59 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.121134 | 0.05 | edge +0.121 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002384 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #176 — NBA|2026-12-26|CHA@ATL|Nickeil Alexander-Walker|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Nickeil Alexander-Walker OVER 1.5 threes | Model prob: 0.8955 | Market price (USD): 0.84 | Edge: 0.0555 | EV/contract: 0.0555
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.3 sd=1.4 P(over)=0.895 (MC 0.897); empirical 9/10 flag=False (hit rate 70%); market $0.84; edge +0.055. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.7% -> half-Kelly x confidence x1.0 (HIGH) = 17.33 raw units -> capped/rounded 3.00 units = 35 contracts at $0.84 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.055457 | 0.05 | edge +0.055 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001543 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #177 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 19.5 points | Model prob: 0.0957 | Market price (USD): 0.05 | Edge: 0.0457 | EV/contract: 0.0457
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=11.8 sd=5.9 P(over)=0.096 (MC 0.092); empirical 9/10 flag=False (hit rate 0%); market $0.05; edge +0.046. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 4.8% -> half-Kelly x confidence x1.0 (HIGH) = 2.40 raw units -> capped/rounded 2.25 units = 450 contracts at $0.05 Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04568 | 0.05 | edge +0.046 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00368 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #178 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 14.5 points | Model prob: 0.3229 | Market price (USD): 0.25 | Edge: 0.0729 | EV/contract: 0.0729
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=11.8 sd=5.9 P(over)=0.323 (MC 0.325); empirical 9/10 flag=False (hit rate 30%); market $0.25; edge +0.073. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 9.7% -> half-Kelly x confidence x1.0 (HIGH) = 4.86 raw units -> capped/rounded 3.00 units = 120 contracts at $0.25 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.072928 | 0.05 | edge +0.073 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002072 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #179 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 9.5 points | Model prob: 0.6508 | Market price (USD): 0.69 | Edge: -0.0392 | EV/contract: -0.0392
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=11.8 sd=5.9 P(over)=0.651 (MC 0.653); empirical 9/10 flag=False (hit rate 70%); market $0.69; edge -0.039. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.039188 | 0.05 | edge -0.039 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001938 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #180 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 5.5 rebounds | Model prob: 0.2062 | Market price (USD): 0.03 | Edge: 0.1762 | EV/contract: 0.1762
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.8 sd=2.1 P(over)=0.206 (MC 0.205); empirical 9/10 flag=False (hit rate 30%); market $0.03; edge +0.176. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 18.2% -> half-Kelly x confidence x1.0 (HIGH) = 9.08 raw units -> capped/rounded 3.00 units = 1000 contracts at $0.03 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.176241 | 0.05 | edge +0.176 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000991 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #181 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 3.5 rebounds | Model prob: 0.5509 | Market price (USD): 0.24 | Edge: 0.3109 | EV/contract: 0.3109
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.8 sd=2.1 P(over)=0.551 (MC 0.556); empirical 9/10 flag=False (hit rate 60%); market $0.24; edge +0.311. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x1.0 (HIGH) = 20.45 raw units -> capped/rounded 3.00 units = 125 contracts at $0.24 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.310912 | 0.05 | edge +0.311 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005338 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #182 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|rebounds>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 1.5 rebounds | Model prob: 0.8589 | Market price (USD): 0.28 | Edge: 0.5789 | EV/contract: 0.5789
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.8 sd=2.1 P(over)=0.859 (MC 0.857); empirical 9/10 flag=True (hit rate 90%); market $0.28; edge +0.579. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 80.4% -> half-Kelly x confidence x1.0 (HIGH) = 40.20 raw units -> capped/rounded 3.00 units = 107 contracts at $0.28 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.578917 | 0.05 | edge +0.579 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001667 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #183 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|assists>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 7.5 assists | Model prob: 0.4036 | Market price (USD): 0.71 | Edge: -0.3064 | EV/contract: -0.3064
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.5 sd=4.3 P(over)=0.404 (MC 0.413); empirical 9/10 flag=False (hit rate 30%); market $0.71; edge -0.306. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.306372 | 0.05 | edge -0.306 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.009622 | 0.15 | estimator disagreement 0.010 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #184 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|assists>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 5.5 assists | Model prob: 0.5886 | Market price (USD): 0.96 | Edge: -0.3714 | EV/contract: -0.3714
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.5 sd=4.3 P(over)=0.589 (MC 0.593); empirical 9/10 flag=False (hit rate 50%); market $0.96; edge -0.371. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.371385 | 0.05 | edge -0.371 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004135 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #185 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|assists>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 9.5 assists | Model prob: 0.2383 | Market price (USD): 0.41 | Edge: -0.1717 | EV/contract: -0.1717
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.5 sd=4.3 P(over)=0.238 (MC 0.240); empirical 9/10 flag=False (hit rate 10%); market $0.41; edge -0.172. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.171742 | 0.05 | edge -0.172 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002242 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #186 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 1.5 threes | Model prob: 0.2438 | Market price (USD): 0.1 | Edge: 0.1438 | EV/contract: 0.1438
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=0.9 sd=0.8 P(over)=0.244 (MC 0.246); empirical 9/10 flag=False (hit rate 20%); market $0.10; edge +0.144. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 16.0% -> half-Kelly x confidence x1.0 (HIGH) = 7.99 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.143773 | 0.05 | edge +0.144 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002227 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #187 — NBA|2026-12-26|CHA@ATL|Kingston Flemings|threes>0.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Kingston Flemings OVER 0.5 threes | Model prob: 0.6853 | Market price (USD): 0.33 | Edge: 0.3553 | EV/contract: 0.3553
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=0.9 sd=0.8 P(over)=0.685 (MC 0.691); empirical 9/10 flag=False (hit rate 30%); market $0.33; edge +0.355. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 53.0% -> half-Kelly x confidence x1.0 (HIGH) = 26.51 raw units -> capped/rounded 3.00 units = 90 contracts at $0.33 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.355267 | 0.05 | edge +0.355 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005483 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #188 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 19.5 points | Model prob: 0.0428 | Market price (USD): 0.25 | Edge: -0.2072 | EV/contract: -0.2072
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.4 sd=5.9 P(over)=0.043 (MC 0.037); empirical 9/10 flag=False (hit rate 0%); market $0.25; edge -0.207. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.207194 | 0.05 | edge -0.207 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005306 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #189 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 14.5 points | Model prob: 0.1926 | Market price (USD): 0.75 | Edge: -0.5574 | EV/contract: -0.5574
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.4 sd=5.9 P(over)=0.193 (MC 0.192); empirical 9/10 flag=False (hit rate 20%); market $0.75; edge -0.557. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.557386 | 0.05 | edge -0.557 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000864 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #190 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 7.5 rebounds | Model prob: 0.5991 | Market price (USD): 0.94 | Edge: -0.3409 | EV/contract: -0.3409
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=8.3 sd=3.1 P(over)=0.599 (MC 0.602); empirical 9/10 flag=False (hit rate 60%); market $0.94; edge -0.341. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.340929 | 0.05 | edge -0.341 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002429 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #191 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|rebounds>11.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 11.5 rebounds | Model prob: 0.1521 | Market price (USD): 0.41 | Edge: -0.2579 | EV/contract: -0.2579
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=8.3 sd=3.1 P(over)=0.152 (MC 0.151); empirical 9/10 flag=False (hit rate 10%); market $0.41; edge -0.258. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.257915 | 0.05 | edge -0.258 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000585 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #192 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|rebounds>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 9.5 rebounds | Model prob: 0.3489 | Market price (USD): 0.73 | Edge: -0.3811 | EV/contract: -0.3811
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=8.3 sd=3.1 P(over)=0.349 (MC 0.352); empirical 9/10 flag=False (hit rate 40%); market $0.73; edge -0.381. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.381101 | 0.05 | edge -0.381 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002851 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #193 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|assists>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 7.5 assists | Model prob: 0.237 | Market price (USD): 0.52 | Edge: -0.283 | EV/contract: -0.283
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=5.7 sd=2.4 P(over)=0.237 (MC 0.239); empirical 9/10 flag=False (hit rate 20%); market $0.52; edge -0.283. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.283043 | 0.05 | edge -0.283 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002043 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #194 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|assists>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 5.5 assists | Model prob: 0.54 | Market price (USD): 0.86 | Edge: -0.32 | EV/contract: -0.32
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=5.7 sd=2.4 P(over)=0.540 (MC 0.544); empirical 9/10 flag=False (hit rate 60%); market $0.86; edge -0.320. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.320025 | 0.05 | edge -0.320 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004525 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #195 — NBA|2026-12-26|CHA@ATL|Dyson Daniels|assists>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Dyson Daniels OVER 9.5 assists | Model prob: 0.0627 | Market price (USD): 0.25 | Edge: -0.1873 | EV/contract: -0.1873
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=5.7 sd=2.4 P(over)=0.063 (MC 0.058); empirical 9/10 flag=False (hit rate 10%); market $0.25; edge -0.187. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.187316 | 0.05 | edge -0.187 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004434 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #196 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 19.5 points | Model prob: 0.1596 | Market price (USD): 0.45 | Edge: -0.2904 | EV/contract: -0.2904
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=12.3 sd=7.2 P(over)=0.160 (MC 0.158); empirical 9/10 flag=False (hit rate 10%); market $0.45; edge -0.290. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.290365 | 0.05 | edge -0.290 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001885 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #197 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 14.5 points | Model prob: 0.3803 | Market price (USD): 0.85 | Edge: -0.4697 | EV/contract: -0.4697
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=12.3 sd=7.2 P(over)=0.380 (MC 0.388); empirical 9/10 flag=False (hit rate 40%); market $0.85; edge -0.470. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.469711 | 0.05 | edge -0.470 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.007711 | 0.15 | estimator disagreement 0.008 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #198 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 5.5 rebounds | Model prob: 0.3299 | Market price (USD): 0.14 | Edge: 0.1899 | EV/contract: 0.1899
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.3 sd=2.7 P(over)=0.330 (MC 0.333); empirical 9/10 flag=False (hit rate 20%); market $0.14; edge +0.190. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 22.1% -> half-Kelly x confidence x1.0 (HIGH) = 11.04 raw units -> capped/rounded 3.00 units = 214 contracts at $0.14 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.189904 | 0.05 | edge +0.190 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002846 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #199 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 3.5 rebounds | Model prob: 0.6139 | Market price (USD): 0.45 | Edge: 0.1639 | EV/contract: 0.1639
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.3 sd=2.7 P(over)=0.614 (MC 0.616); empirical 9/10 flag=False (hit rate 60%); market $0.45; edge +0.164. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 29.8% -> half-Kelly x confidence x1.0 (HIGH) = 14.90 raw units -> capped/rounded 3.00 units = 66 contracts at $0.45 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.16393 | 0.05 | edge +0.164 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00232 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #200 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|rebounds>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 1.5 rebounds | Model prob: 0.846 | Market price (USD): 0.71 | Edge: 0.136 | EV/contract: 0.136
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.3 sd=2.7 P(over)=0.846 (MC 0.844); empirical 9/10 flag=False (hit rate 80%); market $0.71; edge +0.136. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 46.9% -> half-Kelly x confidence x1.0 (HIGH) = 23.44 raw units -> capped/rounded 3.00 units = 42 contracts at $0.71 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.135978 | 0.05 | edge +0.136 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001728 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #201 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|assists>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 1.5 assists | Model prob: 0.5809 | Market price (USD): 0.26 | Edge: 0.3209 | EV/contract: 0.3209
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.8 sd=1.4 P(over)=0.581 (MC 0.586); empirical 9/10 flag=False (hit rate 30%); market $0.26; edge +0.321. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 43.4% -> half-Kelly x confidence x1.0 (HIGH) = 21.68 raw units -> capped/rounded 3.00 units = 115 contracts at $0.26 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.320866 | 0.05 | edge +0.321 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004634 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #202 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|threes>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 4.5 threes | Model prob: 0.0201 | Market price (USD): 0.14 | Edge: -0.1199 | EV/contract: -0.1199
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.0 sd=1.2 P(over)=0.020 (MC 0.018); empirical 9/10 flag=False (hit rate 0%); market $0.14; edge -0.120. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.119933 | 0.05 | edge -0.120 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002567 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #203 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 3.5 threes | Model prob: 0.1118 | Market price (USD): 0.39 | Edge: -0.2782 | EV/contract: -0.2782
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.0 sd=1.2 P(over)=0.112 (MC 0.113); empirical 9/10 flag=False (hit rate 10%); market $0.39; edge -0.278. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.278218 | 0.05 | edge -0.278 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000718 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #204 — NBA|2026-12-26|CHA@ATL|Luguentz Dort|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Luguentz Dort OVER 2.5 threes | Model prob: 0.3513 | Market price (USD): 0.73 | Edge: -0.3787 | EV/contract: -0.3787
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.0 sd=1.2 P(over)=0.351 (MC 0.354); empirical 9/10 flag=False (hit rate 30%); market $0.73; edge -0.379. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.378709 | 0.05 | edge -0.379 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003209 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #205 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|points>4.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 4.5 points | Model prob: 0.6749 | Market price (USD): 0.45 | Edge: 0.2249 | EV/contract: 0.2249
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.6 sd=4.6 P(over)=0.675 (MC 0.679); empirical 9/10 flag=False (hit rate 50%); market $0.45; edge +0.225. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x1.0 (HIGH) = 20.44 raw units -> capped/rounded 3.00 units = 66 contracts at $0.45 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.224889 | 0.05 | edge +0.225 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004111 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #206 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 9.5 points | Model prob: 0.2666 | Market price (USD): 0.11 | Edge: 0.1566 | EV/contract: 0.1566
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.6 sd=4.6 P(over)=0.267 (MC 0.266); empirical 9/10 flag=False (hit rate 20%); market $0.11; edge +0.157. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 17.6% -> half-Kelly x confidence x1.0 (HIGH) = 8.80 raw units -> capped/rounded 3.00 units = 272 contracts at $0.11 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.156575 | 0.05 | edge +0.157 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000575 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #207 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 7.5 rebounds | Model prob: 0.4393 | Market price (USD): 0.2 | Edge: 0.2393 | EV/contract: 0.2393
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.9 sd=3.7 P(over)=0.439 (MC 0.449); empirical 9/10 flag=False (hit rate 30%); market $0.20; edge +0.239. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 29.9% -> half-Kelly x confidence x1.0 (HIGH) = 14.96 raw units -> capped/rounded 3.00 units = 150 contracts at $0.20 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.239312 | 0.05 | edge +0.239 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.009188 | 0.15 | estimator disagreement 0.009 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #208 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 5.5 rebounds | Model prob: 0.6528 | Market price (USD): 0.44 | Edge: 0.2128 | EV/contract: 0.2128
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.9 sd=3.7 P(over)=0.653 (MC 0.656); empirical 9/10 flag=False (hit rate 50%); market $0.44; edge +0.213. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 38.0% -> half-Kelly x confidence x1.0 (HIGH) = 19.00 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.212827 | 0.05 | edge +0.213 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.003423 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #209 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 3.5 rebounds | Model prob: 0.826 | Market price (USD): 0.75 | Edge: 0.076 | EV/contract: 0.076
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.9 sd=3.7 P(over)=0.826 (MC 0.828); empirical 9/10 flag=False (hit rate 70%); market $0.75; edge +0.076. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 30.4% -> half-Kelly x confidence x1.0 (HIGH) = 15.21 raw units -> capped/rounded 3.00 units = 40 contracts at $0.75 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.076044 | 0.05 | edge +0.076 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001456 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #210 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|rebounds>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 9.5 rebounds | Model prob: 0.2425 | Market price (USD): 0.06 | Edge: 0.1825 | EV/contract: 0.1825
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.9 sd=3.7 P(over)=0.242 (MC 0.245); empirical 9/10 flag=False (hit rate 20%); market $0.06; edge +0.182. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.4% -> half-Kelly x confidence x1.0 (HIGH) = 9.71 raw units -> capped/rounded 3.00 units = 500 contracts at $0.06 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.182465 | 0.05 | edge +0.182 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002285 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #211 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 3.5 assists | Model prob: 0.1643 | Market price (USD): 0.04 | Edge: 0.1243 | EV/contract: 0.1243
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.7 sd=1.8 P(over)=0.164 (MC 0.163); empirical 9/10 flag=False (hit rate 10%); market $0.04; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 13.0% -> half-Kelly x confidence x1.0 (HIGH) = 6.48 raw units -> capped/rounded 3.00 units = 750 contracts at $0.04 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.124337 | 0.05 | edge +0.124 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001837 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #212 — NBA|2026-12-26|CHA@ATL|Ryan Kalkbrenner|assists>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Ryan Kalkbrenner OVER 1.5 assists | Model prob: 0.5465 | Market price (USD): 0.26 | Edge: 0.2865 | EV/contract: 0.2865
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.7 sd=1.8 P(over)=0.547 (MC 0.551); empirical 9/10 flag=False (hit rate 50%); market $0.26; edge +0.287. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 38.7% -> half-Kelly x confidence x1.0 (HIGH) = 19.36 raw units -> capped/rounded 3.00 units = 115 contracts at $0.26 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.286504 | 0.05 | edge +0.287 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004996 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #213 — NBA|2026-12-26|CHA@ATL|Christian Anderson|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Christian Anderson OVER 3.5 threes | Model prob: 0.1577 | Market price (USD): 0.09 | Edge: 0.0677 | EV/contract: 0.0677
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.7 sd=1.8 P(over)=0.158 (MC 0.155); empirical 9/10 flag=False (hit rate 30%); market $0.09; edge +0.068. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.4% -> half-Kelly x confidence x1.0 (HIGH) = 3.72 raw units -> capped/rounded 3.00 units = 333 contracts at $0.09 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.06768 | 0.05 | edge +0.068 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00268 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #214 — NBA|2026-12-26|CHA@ATL|Corey Kispert|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 14.5 points | Model prob: 0.4589 | Market price (USD): 0.07 | Edge: 0.3889 | EV/contract: 0.3889
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.0 sd=4.6 P(over)=0.459 (MC 0.464); empirical 9/10 flag=False (hit rate 40%); market $0.07; edge +0.389. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 41.8% -> half-Kelly x confidence x1.0 (HIGH) = 20.91 raw units -> capped/rounded 3.00 units = 428 contracts at $0.07 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.388883 | 0.05 | edge +0.389 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005367 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #215 — NBA|2026-12-26|CHA@ATL|Corey Kispert|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 9.5 points | Model prob: 0.8363 | Market price (USD): 0.25 | Edge: 0.5863 | EV/contract: 0.5863
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.0 sd=4.6 P(over)=0.836 (MC 0.837); empirical 9/10 flag=False (hit rate 60%); market $0.25; edge +0.586. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 78.2% -> half-Kelly x confidence x1.0 (HIGH) = 39.09 raw units -> capped/rounded 3.00 units = 120 contracts at $0.25 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.58628 | 0.05 | edge +0.586 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00022 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #216 — NBA|2026-12-26|CHA@ATL|Corey Kispert|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 5.5 rebounds | Model prob: 0.2849 | Market price (USD): 0.05 | Edge: 0.2349 | EV/contract: 0.2349
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.0 sd=2.7 P(over)=0.285 (MC 0.284); empirical 9/10 flag=False (hit rate 30%); market $0.05; edge +0.235. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 24.7% -> half-Kelly x confidence x1.0 (HIGH) = 12.36 raw units -> capped/rounded 3.00 units = 600 contracts at $0.05 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.234909 | 0.05 | edge +0.235 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000909 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #217 — NBA|2026-12-26|CHA@ATL|Corey Kispert|rebounds>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 3.5 rebounds | Model prob: 0.5676 | Market price (USD): 0.25 | Edge: 0.3176 | EV/contract: 0.3176
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.0 sd=2.7 P(over)=0.568 (MC 0.570); empirical 9/10 flag=False (hit rate 50%); market $0.25; edge +0.318. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 42.3% -> half-Kelly x confidence x1.0 (HIGH) = 21.17 raw units -> capped/rounded 3.00 units = 120 contracts at $0.25 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.317585 | 0.05 | edge +0.318 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002665 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #218 — NBA|2026-12-26|CHA@ATL|Corey Kispert|rebounds>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 1.5 rebounds | Model prob: 0.8183 | Market price (USD): 0.75 | Edge: 0.0683 | EV/contract: 0.0683
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.0 sd=2.7 P(over)=0.818 (MC 0.819); empirical 9/10 flag=True (hit rate 90%); market $0.75; edge +0.068. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 27.3% -> half-Kelly x confidence x1.0 (HIGH) = 13.65 raw units -> capped/rounded 3.00 units = 40 contracts at $0.75 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.068266 | 0.05 | edge +0.068 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000984 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #219 — NBA|2026-12-26|CHA@ATL|Corey Kispert|assists>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 3.5 assists | Model prob: 0.1462 | Market price (USD): 0.04 | Edge: 0.1062 | EV/contract: 0.1062
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=1.5 P(over)=0.146 (MC 0.145); empirical 9/10 flag=False (hit rate 10%); market $0.04; edge +0.106. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 11.1% -> half-Kelly x confidence x1.0 (HIGH) = 5.53 raw units -> capped/rounded 3.00 units = 750 contracts at $0.04 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.106161 | 0.05 | edge +0.106 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001161 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #220 — NBA|2026-12-26|CHA@ATL|Corey Kispert|assists>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 1.5 assists | Model prob: 0.6123 | Market price (USD): 0.54 | Edge: 0.0723 | EV/contract: 0.0723
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.9 sd=1.5 P(over)=0.612 (MC 0.615); empirical 9/10 flag=False (hit rate 30%); market $0.54; edge +0.072. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 15.7% -> half-Kelly x confidence x1.0 (HIGH) = 7.86 raw units -> capped/rounded 3.00 units = 55 contracts at $0.54 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.072277 | 0.05 | edge +0.072 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002973 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #221 — NBA|2026-12-26|CHA@ATL|Corey Kispert|threes>3.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 3.5 threes | Model prob: 0.26 | Market price (USD): 0.03 | Edge: 0.23 | EV/contract: 0.23
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.2 P(over)=0.260 (MC 0.260); empirical 9/10 flag=False (hit rate 20%); market $0.03; edge +0.230. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 23.7% -> half-Kelly x confidence x1.0 (HIGH) = 11.86 raw units -> capped/rounded 3.00 units = 1000 contracts at $0.03 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.229998 | 0.05 | edge +0.230 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.000252 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #222 — NBA|2026-12-26|CHA@ATL|Corey Kispert|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 2.5 threes | Model prob: 0.5761 | Market price (USD): 0.12 | Edge: 0.4561 | EV/contract: 0.4561
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.2 P(over)=0.576 (MC 0.581); empirical 9/10 flag=False (hit rate 20%); market $0.12; edge +0.456. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 51.8% -> half-Kelly x confidence x1.0 (HIGH) = 25.91 raw units -> capped/rounded 3.00 units = 250 contracts at $0.12 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.456097 | 0.05 | edge +0.456 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004403 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #223 — NBA|2026-12-26|CHA@ATL|Corey Kispert|threes>1.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 1.5 threes | Model prob: 0.8478 | Market price (USD): 0.35 | Edge: 0.4978 | EV/contract: 0.4978
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.2 P(over)=0.848 (MC 0.845); empirical 9/10 flag=False (hit rate 50%); market $0.35; edge +0.498. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 76.6% -> half-Kelly x confidence x1.0 (HIGH) = 38.29 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.497834 | 0.05 | edge +0.498 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002584 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #224 — NBA|2026-12-26|CHA@ATL|Corey Kispert|threes>0.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Corey Kispert OVER 0.5 threes | Model prob: 0.9687 | Market price (USD): 0.63 | Edge: 0.3387 | EV/contract: 0.3387
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.2 P(over)=0.969 (MC 0.970); empirical 9/10 flag=True (hit rate 100%); market $0.63; edge +0.339. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 91.5% -> half-Kelly x confidence x1.0 (HIGH) = 45.77 raw units -> capped/rounded 3.00 units = 47 contracts at $0.63 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.338731 | 0.05 | edge +0.339 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001269 | 0.15 | estimator disagreement 0.001 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 54165.9} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=54165.9 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #225 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.56 | Edge: 0.0123 | EV/contract: 0.0123
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.56; edge +0.012. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 2.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 0.59 raw units -> capped/rounded 0.50 units = 8 contracts at $0.56 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.012267 | 0.04 | edge +0.012 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 19326.48} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=19326.48 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #226 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.45 | Edge: 0.1736 | EV/contract: 0.1736
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.45; edge +0.174. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 31.6% -> half-Kelly x confidence x0.7 (HIGH) = 11.05 raw units -> capped/rounded 3.00 units = 66 contracts at $0.45 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.173612 | 0.04 | edge +0.174 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 68012.77} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=68012.77 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #227 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.030000000000000027, 'volume': 158.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.030000000000000027 volume=158.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #228 — NBA|2026-12-27|TOR@ORL|Immanuel Quickley|points>19.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Immanuel Quickley OVER 19.5 points | Model prob: 0.3959 | Market price (USD): 0.6 | Edge: -0.2041 | EV/contract: -0.2041
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=16.9 sd=10.0 P(over)=0.396 (MC 0.406); empirical 9/10 flag=False (hit rate 20%); market $0.60; edge -0.204. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.204136 | 0.05 | edge -0.204 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.010636 | 0.15 | estimator disagreement 0.011 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 158.0} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=158.0 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #229 — NBA|2026-12-27|TOR@ORL|Jalen Suggs|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Jalen Suggs OVER 5.5 rebounds | Model prob: 0.5777 | Market price (USD): 0.36 | Edge: 0.2177 | EV/contract: 0.2177
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.0 sd=2.6 P(over)=0.578 (MC 0.582); empirical 9/10 flag=False (hit rate 50%); market $0.36; edge +0.218. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x1.0 (HIGH) = 17.01 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.21772 | 0.05 | edge +0.218 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00428 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 158.0} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=158.0 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #230 — NBA|2026-12-27|TOR@ORL|Allen Graves|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Allen Graves OVER 5.5 rebounds | Model prob: 0.5792 | Market price (USD): 0.37 | Edge: 0.2092 | EV/contract: 0.2092
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=6.0 sd=2.5 P(over)=0.579 (MC 0.584); empirical 9/10 flag=False (hit rate 50%); market $0.37; edge +0.209. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 33.2% -> half-Kelly x confidence x1.0 (HIGH) = 16.60 raw units -> capped/rounded 3.00 units = 81 contracts at $0.37 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.209162 | 0.05 | edge +0.209 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004338 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 158.0} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=158.0 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #231 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.39 | Edge: 0.1579 | EV/contract: 0.1579
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.39; edge +0.158. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 25.9% -> half-Kelly x confidence x0.42 (MEDIUM) = 5.44 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.157904 | 0.04 | edge +0.158 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 148.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=148.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #232 — NBA|2026-12-27|DET@CHI|Matas Buzelis|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Matas Buzelis OVER 14.5 points | Model prob: 0.5344 | Market price (USD): 0.07 | Edge: 0.4644 | EV/contract: 0.4644
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=14.8 sd=3.9 P(over)=0.534 (MC 0.539); empirical 9/10 flag=False (hit rate 40%); market $0.07; edge +0.464. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.9% -> half-Kelly x confidence x1.0 (HIGH) = 24.97 raw units -> capped/rounded 3.00 units = 428 contracts at $0.07 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.464395 | 0.05 | edge +0.464 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004605 | 0.15 | estimator disagreement 0.005 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 148.0} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=148.0 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #233 — NBA|2026-12-27|DET@CHI|John Collins|points>14.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: John Collins OVER 14.5 points | Model prob: 0.4144 | Market price (USD): 0.59 | Edge: -0.1756 | EV/contract: -0.1756
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=13.7 sd=3.9 P(over)=0.414 (MC 0.425); empirical 9/10 flag=False (hit rate 50%); market $0.59; edge -0.176. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.175567 | 0.05 | edge -0.176 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.010567 | 0.15 | estimator disagreement 0.011 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 148.0} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=148.0 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #234 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.44 | Edge: 0.2289 | EV/contract: 0.2289
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.44; edge +0.229. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 11.44 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.228873 | 0.04 | edge +0.229 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 21523.41} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #235 — NBA|2026-12-27|PHX@DAL|Dejounte Murray|assists>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dejounte Murray OVER 5.5 assists | Model prob: 0.1393 | Market price (USD): 0.19 | Edge: -0.0507 | EV/contract: -0.0507
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=3.8 sd=1.6 P(over)=0.139 (MC 0.139); empirical 9/10 flag=False (hit rate 0%); market $0.19; edge -0.051. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.050683 | 0.05 | edge -0.051 vs floor +0.050 |
| G02_AGREEMENT | PASS | 6.7e-05 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 21523.41} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #236 — NBA|2026-12-27|PHX@DAL|Devin Booker|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Devin Booker OVER 2.5 threes | Model prob: 0.4075 | Market price (USD): 0.42 | Edge: -0.0125 | EV/contract: -0.0125
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.1 sd=1.6 P(over)=0.407 (MC 0.417); empirical 9/10 flag=False (hit rate 40%); market $0.42; edge -0.013. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.012507 | 0.05 | edge -0.013 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.009257 | 0.15 | estimator disagreement 0.009 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 21523.41} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #237 — NBA|2026-12-27|PHX@DAL|Miles Bridges|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Miles Bridges OVER 5.5 rebounds | Model prob: 0.8269 | Market price (USD): 0.05 | Edge: 0.7769 | EV/contract: 0.7769
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.1 sd=1.7 P(over)=0.827 (MC 0.829); empirical 9/10 flag=False (hit rate 40%); market $0.05; edge +0.777. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 81.8% -> half-Kelly x confidence x1.0 (HIGH) = 40.89 raw units -> capped/rounded 3.00 units = 600 contracts at $0.05 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.776945 | 0.05 | edge +0.777 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001555 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 21523.41} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #238 — NBA|2026-12-27|PHX@DAL|Morez Johnson Jr.|rebounds>7.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Morez Johnson Jr. OVER 7.5 rebounds | Model prob: 0.4857 | Market price (USD): 0.41 | Edge: 0.0757 | EV/contract: 0.0757
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=7.4 sd=3.8 P(over)=0.486 (MC 0.491); empirical 9/10 flag=False (hit rate 40%); market $0.41; edge +0.076. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 12.8% -> half-Kelly x confidence x1.0 (HIGH) = 6.41 raw units -> capped/rounded 3.00 units = 73 contracts at $0.41 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.075658 | 0.05 | edge +0.076 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.005592 | 0.15 | estimator disagreement 0.006 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 21523.41} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #239 — NBA|2026-12-27|PHX@DAL|Santi Aldama|points>9.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Santi Aldama OVER 9.5 points | Model prob: 0.5348 | Market price (USD): 0.62 | Edge: -0.0852 | EV/contract: -0.0852
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=10.1 sd=7.1 P(over)=0.535 (MC 0.539); empirical 9/10 flag=False (hit rate 40%); market $0.62; edge -0.085. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.085212 | 0.05 | edge -0.085 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.004462 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 21523.41} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=21523.41 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #240 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.24 | Edge: 0.4698 | EV/contract: 0.4698
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.24; edge +0.470. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 61.8% -> half-Kelly x confidence x0.245 (LOW) = 7.57 raw units -> capped/rounded 3.00 units = 125 contracts at $0.24 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.469795 | 0.04 | edge +0.470 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 169248.33} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=169248.33 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #241 — NBA|2026-12-27|MEM@LAC|Cedric Coward|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Cedric Coward OVER 2.5 threes | Model prob: 0.5277 | Market price (USD): 0.05 | Edge: 0.4777 | EV/contract: 0.4777
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.6 sd=2.1 P(over)=0.528 (MC 0.532); empirical 9/10 flag=False (hit rate 60%); market $0.05; edge +0.478. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 50.3% -> half-Kelly x confidence x1.0 (HIGH) = 25.14 raw units -> capped/rounded 3.00 units = 600 contracts at $0.05 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.47766 | 0.05 | edge +0.478 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.00409 | 0.15 | estimator disagreement 0.004 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 169248.33} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=169248.33 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #242 — NBA|2026-12-27|MEM@LAC|Cam Spencer|threes>2.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Cam Spencer OVER 2.5 threes | Model prob: 0.5675 | Market price (USD): 0.05 | Edge: 0.5175 | EV/contract: 0.5175
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=2.7 sd=1.4 P(over)=0.567 (MC 0.570); empirical 9/10 flag=False (hit rate 60%); market $0.05; edge +0.517. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.5% -> half-Kelly x confidence x1.0 (HIGH) = 27.24 raw units -> capped/rounded 3.00 units = 600 contracts at $0.05 Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.517465 | 0.05 | edge +0.517 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002785 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 169248.33} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=169248.33 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #243 — NBA|2026-12-27|MEM@LAC|Aaron Gordon|rebounds>5.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Aaron Gordon OVER 5.5 rebounds | Model prob: 0.3604 | Market price (USD): 0.43 | Edge: -0.0696 | EV/contract: -0.0696
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=4.8 sd=2.0 P(over)=0.360 (MC 0.363); empirical 9/10 flag=False (hit rate 40%); market $0.43; edge -0.070. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.069599 | 0.05 | edge -0.070 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002849 | 0.15 | estimator disagreement 0.003 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 169248.33} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=169248.33 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #244 — NBA|2026-12-27|OKC@HOU [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27OKCHOU-OKC`
- Selection: Houston Rockets (YES) | Model prob: 0.7174 | Market price (USD): 0.28 | Edge: 0.4374 | EV/contract: 0.4374
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.677 disagreement=0.081 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.667; market-anchored blended=0.717; side price $0.28; edge +0.437. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 12.76 raw units -> capped/rounded 3.00 units = 107 contracts at $0.28 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.437427 | 0.04 | edge +0.437 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08122 | 0.12 | estimator disagreement 0.081 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.009999999999999953, 'volume': 420.67} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=420.67 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #245 — NBA|2026-12-27|CHA@MIA [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27CHAMIA-MIA`
- Selection: Miami Heat (YES) | Model prob: 0.6927 | Market price (USD): 0.77 | Edge: -0.0773 | EV/contract: -0.0773
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.691 disagreement=0.003 (HIGH_AGREEMENT); MonteCarlo home WP=0.662; market-anchored blended=0.693; side price $0.77; edge -0.077. no positive edge / invalid inputs — zero size Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.07725 | 0.04 | edge -0.077 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.003151 | 0.12 | estimator disagreement 0.003 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 821.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=821.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | -1.8 | 2.5 | unadjusted rest/travel disadvantage -1.80 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #246 — NBA|2026-12-27|BKN@NY [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27BKNNYK-NYK`
- Selection: New York Knicks (YES) | Model prob: 0.7306 | Market price (USD): 0.74 | Edge: -0.0094 | EV/contract: -0.0094
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.746 B=0.715 disagreement=0.031 (HIGH_AGREEMENT); MonteCarlo home WP=0.675; market-anchored blended=0.731; side price $0.74; edge -0.009. no positive edge / invalid inputs — zero size Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.009441 | 0.04 | edge -0.009 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.031053 | 0.12 | estimator disagreement 0.031 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 356.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=356.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | -1.8 | 2.5 | unadjusted rest/travel disadvantage -1.80 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #247 — NBA|2026-12-27|MIL@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MILORL-ORL`
- Selection: Orlando Magic (YES) | Model prob: 0.7914 | Market price (USD): 0.74 | Edge: 0.0514 | EV/contract: 0.0514
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.847 B=0.735 disagreement=0.112 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.713; market-anchored blended=0.791; side price $0.74; edge +0.051. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.15 raw units -> capped/rounded 3.00 units = 40 contracts at $0.74 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.051419 | 0.04 | edge +0.051 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.111886 | 0.12 | estimator disagreement 0.112 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 64.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=64.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #248 — NBA|2026-12-27|UTAH@SAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27UTASAC-UTA`
- Selection: Utah Jazz (NO) | Model prob: 0.5224 | Market price (USD): 0.44 | Edge: 0.0824 | EV/contract: 0.0824
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.407 B=0.548 disagreement=0.140 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.544; market-anchored blended=0.478; side price $0.44; edge +0.082. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 14.7% -> half-Kelly x confidence x0.245 (LOW) = 1.80 raw units -> capped/rounded 1.75 units = 39 contracts at $0.44 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.082389 | 0.04 | edge +0.082 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.140295 | 0.12 | estimator disagreement 0.140 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 699.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=699.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | -1.8 | 2.5 | unadjusted rest/travel disadvantage -1.80 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #249 — NBA|2026-12-28|POR@DET [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27PORDET-POR`
- Selection: Detroit Pistons (YES) | Model prob: 0.5789 | Market price (USD): 0.41 | Edge: 0.1689 | EV/contract: 0.1689
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.606 B=0.551 disagreement=0.055 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.557; market-anchored blended=0.579; side price $0.41; edge +0.169. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 28.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 8.01 raw units -> capped/rounded 3.00 units = 73 contracts at $0.41 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.168882 | 0.04 | edge +0.169 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.05479 | 0.12 | estimator disagreement 0.055 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.030000000000000027, 'volume': 186.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.030000000000000027 volume=186.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 1.8 | 2.5 | unadjusted rest/travel disadvantage +1.80 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #250 — NBA|2026-12-28|ATL@SA [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27ATLSAS-SAS`
- Selection: San Antonio Spurs (YES) | Model prob: 0.7207 | Market price (USD): 0.79 | Edge: -0.0693 | EV/contract: -0.0693
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.763 B=0.678 disagreement=0.085 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.671; market-anchored blended=0.721; side price $0.79; edge -0.069. no positive edge / invalid inputs — zero size Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.069318 | 0.04 | edge -0.069 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.085285 | 0.12 | estimator disagreement 0.085 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 291.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=291.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #251 — NBA|2026-12-28|IND@DEN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28MINDEN-MIN`
- Selection: Denver Nuggets (YES) | Model prob: 0.5934 | Market price (USD): 0.4 | Edge: 0.1934 | EV/contract: 0.1934
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.594 B=0.593 disagreement=0.001 (HIGH_AGREEMENT); MonteCarlo home WP=0.585; market-anchored blended=0.593; side price $0.40; edge +0.193. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 32.2% -> half-Kelly x confidence x0.7 (HIGH) = 11.28 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 1.0 (n=1). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193421 | 0.04 | edge +0.193 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.001104 | 0.12 | estimator disagreement 0.001 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 150.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=150.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #252 — KXHIGHNY-26DEC27-T53 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC27-T53`
- Selection: YES above 53.0F (KXHIGHNY) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 53.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #253 — KXHIGHNY-26DEC27-T46 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC27-T46`
- Selection: YES above 46.0F (KXHIGHNY) | Model prob: 0.7475 | Market price (USD): 0.16 | Edge: 0.5875 | EV/contract: 0.5875
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 46.0F (sd 3.0F) -> P(YES)=0.748; market $0.16; edge +0.588. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 69.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 12.59 raw units -> capped/rounded 3.00 units = 187 contracts at $0.16
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.587507 | 0.06 | edge +0.588 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #254 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #255 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.9088 | Market price (USD): 0.1 | Edge: 0.8088 | EV/contract: 0.8088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.909; market $0.10; edge +0.809. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 89.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 16.18 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.808789 | 0.06 | edge +0.809 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #256 — KXHIGHCHI-26DEC27-T49 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC27-T49`
- Selection: YES above 49.0F (KXHIGHCHI) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 49.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #257 — KXHIGHCHI-26DEC27-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC27-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.02 | Edge: 0.7275 | EV/contract: 0.7275
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.02; edge +0.728. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 74.2% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 13.36 raw units -> capped/rounded 3.00 units = 1500 contracts at $0.02
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.727507 | 0.06 | edge +0.728 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #258 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #259 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #260 — KXHIGHLAX-26DEC27-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC27-T78`
- Selection: YES above 78.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 73.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #261 — KXHIGHLAX-26DEC27-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC27-T71`
- Selection: YES above 71.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.14 | Edge: 0.6075 | EV/contract: 0.6075
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 73.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.748; market $0.14; edge +0.608. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 70.6% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 12.72 raw units -> capped/rounded 3.00 units = 214 contracts at $0.14
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.607507 | 0.06 | edge +0.608 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #262 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 73.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #263 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.9772 | Market price (USD): 0.15 | Edge: 0.8272 | EV/contract: 0.8272
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 73.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.977; market $0.15; edge +0.827. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 97.3% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.52 raw units -> capped/rounded 3.00 units = 200 contracts at $0.15
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.82725 | 0.06 | edge +0.827 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #264 — KXHIGHAUS-26DEC27-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC27-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #265 — KXHIGHAUS-26DEC27-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC27-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.0 | Edge: 1.0 | EV/contract: 1.0
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.00; edge +1.000. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.999998 | 0.06 | edge +1.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #266 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #267 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.19 | Edge: 0.7188 | EV/contract: 0.7188
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.19; edge +0.719. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 88.7% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 15.97 raw units -> capped/rounded 3.00 units = 157 contracts at $0.19
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.718789 | 0.06 | edge +0.719 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #268 — KXHIGHDEN-26DEC27-T54 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC27-T54`
- Selection: YES above 54.0F (KXHIGHDEN) | Model prob: 0.1587 | Market price (USD): 0.11 | Edge: 0.0487 | EV/contract: 0.0487
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 51.0F vs strike 54.0F (sd 3.0F) -> P(YES)=0.159; market $0.11; edge +0.049. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 5.5% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.98 raw units -> capped/rounded 0.75 units = 68 contracts at $0.11
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.048655 | 0.06 | edge +0.049 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #269 — KXHIGHDEN-26DEC27-T47 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC27-T47`
- Selection: YES above 47.0F (KXHIGHDEN) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 51.0F vs strike 47.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #270 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 51.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #271 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 51.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #272 — KXHIGHPHIL-26DEC27-T53 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC27-T53`
- Selection: YES above 53.0F (KXHIGHPHIL) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 53.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #273 — KXHIGHPHIL-26DEC27-T46 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC27-T46`
- Selection: YES above 46.0F (KXHIGHPHIL) | Model prob: 0.7475 | Market price (USD): 0.06 | Edge: 0.6875 | EV/contract: 0.6875
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 46.0F (sd 3.0F) -> P(YES)=0.748; market $0.06; edge +0.688. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 73.1% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 13.17 raw units -> capped/rounded 3.00 units = 500 contracts at $0.06
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.687507 | 0.06 | edge +0.688 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #274 — KXHIGHPHIL-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHPHIL) | Model prob: 0.1587 | Market price (USD): 0.01 | Edge: 0.1487 | EV/contract: 0.1487
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.159; market $0.01; edge +0.149. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 15.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 2.70 raw units -> capped/rounded 2.50 units = 2500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.148655 | 0.06 | edge +0.149 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #275 — KXHIGHPHIL-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHPHIL) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 48.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #276 — KXHIGHMIA-26DEC27-T83 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC27-T83`
- Selection: YES above 83.0F (KXHIGHMIA) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 79.0F vs strike 83.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #277 — KXHIGHMIA-26DEC27-T76 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC27-T76`
- Selection: YES above 76.0F (KXHIGHMIA) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 79.0F vs strike 76.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #278 — KXHIGHMIA-26DEC26-T80 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T80`
- Selection: YES above 80.0F (KXHIGHMIA) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 79.0F vs strike 80.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #279 — KXHIGHMIA-26DEC26-T73 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T73`
- Selection: YES above 73.0F (KXHIGHMIA) | Model prob: 0.9772 | Market price (USD): 0.0 | Edge: 0.9772 | EV/contract: 0.9772
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 79.0F vs strike 73.0F (sd 3.0F) -> P(YES)=0.977; market $0.00; edge +0.977. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.97725 | 0.06 | edge +0.977 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

## 6. Daily parlays (9-of-10 legs; measured-rho price vs naive product)
- Event `NBA|2026-12-26|CHA@ATL`: legs=4, naive fair 0.7051 vs measured-rho copula fair 0.7086 (rho=0.0, uplift x1.005). Legs: Corey Kispert > 0.5, Naz Reid > 3.5, Nickeil Alexander-Walker > 1.5, Nickeil Alexander-Walker > 14.5
- Event `NBA|2026-12-27|TOR@ORL`: legs=0, naive fair None vs measured-rho copula fair None (rho=None, uplift xNone). Legs: 
- Event `NBA|2026-12-27|DET@CHI`: legs=0, naive fair None vs measured-rho copula fair None (rho=None, uplift xNone). Legs: 
- Event `NBA|2026-12-27|PHX@DAL`: legs=0, naive fair None vs measured-rho copula fair None (rho=None, uplift xNone). Legs: 
- Event `NBA|2026-12-27|MEM@LAC`: legs=0, naive fair None vs measured-rho copula fair None (rho=None, uplift xNone). Legs: 

## 7. Today's player props — every listed market (price USD + retrieval time)
- 1248 Kalshi NBA prop listings matched to today's slate games, retrieved 2026-12-26T21:20:13Z. UNPRICED: per-player season/career stat inputs are not yet wired into the live slate (limitation L17), so no model probability is shown — prices below are the market's own YES price at retrieval.
| Game | Ticker | Player (jersey, team) | Stat | Line (YES if >=) | YES price USD |
|---|---|---|---|---|---|
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-1 | BMILLER (#24, CHA) | threes | 1+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-2 | BMILLER (#24, CHA) | threes | 2+ | $0.84 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-3 | BMILLER (#24, CHA) | threes | 3+ | $0.55 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-4 | BMILLER (#24, CHA) | threes | 4+ | $0.30 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-5 | BMILLER (#24, CHA) | threes | 5+ | $0.13 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHABMILLER24-6 | BMILLER (#24, CHA) | threes | 6+ | $0.04 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHACANDERSON5-1 | CANDERSON (#5, CHA) | threes | 1+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHACANDERSON5-2 | CANDERSON (#5, CHA) | threes | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHACANDERSON5-3 | CANDERSON (#5, CHA) | threes | 3+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHACANDERSON5-4 | CANDERSON (#5, CHA) | threes | 4+ | $0.09 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHACANDERSON5-5 | CANDERSON (#5, CHA) | threes | 5+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLCKISPERT24-1 | CKISPERT (#24, ATL) | threes | 1+ | $0.63 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLCKISPERT24-2 | CKISPERT (#24, ATL) | threes | 2+ | $0.35 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLCKISPERT24-3 | CKISPERT (#24, ATL) | threes | 3+ | $0.12 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLCKISPERT24-4 | CKISPERT (#24, ATL) | threes | 4+ | $0.03 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLCKISPERT24-5 | CKISPERT (#24, ATL) | threes | 5+ | $0.02 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLDDANIELS5-1 | DDANIELS (#5, ATL) | threes | 1+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLDDANIELS5-2 | DDANIELS (#5, ATL) | threes | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLDDANIELS5-3 | DDANIELS (#5, ATL) | threes | 3+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLDDANIELS5-4 | DDANIELS (#5, ATL) | threes | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHAGWILLIAMS2-1 | GWILLIAMS (#2, CHA) | threes | 1+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHAGWILLIAMS2-2 | GWILLIAMS (#2, CHA) | threes | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHAGWILLIAMS2-3 | GWILLIAMS (#2, CHA) | threes | 3+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHAGWILLIAMS2-4 | GWILLIAMS (#2, CHA) | threes | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHAGWILLIAMS2-5 | GWILLIAMS (#2, CHA) | threes | 5+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLKFLEMINGS4-1 | KFLEMINGS (#4, ATL) | threes | 1+ | $0.33 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLKFLEMINGS4-2 | KFLEMINGS (#4, ATL) | threes | 2+ | $0.10 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLKFLEMINGS4-3 | KFLEMINGS (#4, ATL) | threes | 3+ | $0.02 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLKFLEMINGS4-4 | KFLEMINGS (#4, ATL) | threes | 4+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLLDORT0-1 | LDORT (#0, ATL) | threes | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLLDORT0-2 | LDORT (#0, ATL) | threes | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLLDORT0-3 | LDORT (#0, ATL) | threes | 3+ | $0.73 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLLDORT0-4 | LDORT (#0, ATL) | threes | 4+ | $0.39 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLLDORT0-5 | LDORT (#0, ATL) | threes | 5+ | $0.14 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLNALEXANDERWALKER7-2 | NALEXANDERWALKER (#7, ATL) | threes | 2+ | $0.84 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLNALEXANDERWALKER7-3 | NALEXANDERWALKER (#7, ATL) | threes | 3+ | $0.59 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLNALEXANDERWALKER7-4 | NALEXANDERWALKER (#7, ATL) | threes | 4+ | $0.32 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLNALEXANDERWALKER7-5 | NALEXANDERWALKER (#7, ATL) | threes | 5+ | $0.13 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLNALEXANDERWALKER7-6 | NALEXANDERWALKER (#7, ATL) | threes | 6+ | $0.05 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHANREID0-1 | NREID (#0, CHA) | threes | 1+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHANREID0-2 | NREID (#0, CHA) | threes | 2+ | $0.73 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHANREID0-3 | NREID (#0, CHA) | threes | 3+ | $0.41 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHANREID0-4 | NREID (#0, CHA) | threes | 4+ | $0.19 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-CHANREID0-5 | NREID (#0, CHA) | threes | 5+ | $0.06 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLOOKONGWU17-1 | OOKONGWU (#17, ATL) | threes | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLOOKONGWU17-2 | OOKONGWU (#17, ATL) | threes | 2+ | $0.71 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLOOKONGWU17-3 | OOKONGWU (#17, ATL) | threes | 3+ | $0.34 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLOOKONGWU17-4 | OOKONGWU (#17, ATL) | threes | 4+ | $0.13 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLOOKONGWU17-5 | OOKONGWU (#17, ATL) | threes | 5+ | $0.05 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLZEJIOFOR20-1 | ZEJIOFOR (#20, ATL) | threes | 1+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLZEJIOFOR20-2 | ZEJIOFOR (#20, ATL) | threes | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLZEJIOFOR20-3 | ZEJIOFOR (#20, ATL) | threes | 3+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBA3PT-26DEC26CHAATL-ATLZEJIOFOR20-4 | ZEJIOFOR (#20, ATL) | threes | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHABMILLER24-2 | BMILLER (#24, CHA) | assists | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHABMILLER24-4 | BMILLER (#24, CHA) | assists | 4+ | $0.89 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHABMILLER24-6 | BMILLER (#24, CHA) | assists | 6+ | $0.38 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHABMILLER24-8 | BMILLER (#24, CHA) | assists | 8+ | $0.09 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHACANDERSON5-2 | CANDERSON (#5, CHA) | assists | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHACANDERSON5-4 | CANDERSON (#5, CHA) | assists | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHACANDERSON5-6 | CANDERSON (#5, CHA) | assists | 6+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHACANDERSON5-8 | CANDERSON (#5, CHA) | assists | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLCKISPERT24-2 | CKISPERT (#24, ATL) | assists | 2+ | $0.54 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLCKISPERT24-4 | CKISPERT (#24, ATL) | assists | 4+ | $0.04 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLCKISPERT24-6 | CKISPERT (#24, ATL) | assists | 6+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLDDANIELS5-4 | DDANIELS (#5, ATL) | assists | 4+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLDDANIELS5-6 | DDANIELS (#5, ATL) | assists | 6+ | $0.86 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLDDANIELS5-8 | DDANIELS (#5, ATL) | assists | 8+ | $0.52 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLDDANIELS5-10 | DDANIELS (#5, ATL) | assists | 10+ | $0.25 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLKFLEMINGS4-2 | KFLEMINGS (#4, ATL) | assists | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLKFLEMINGS4-4 | KFLEMINGS (#4, ATL) | assists | 4+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLKFLEMINGS4-6 | KFLEMINGS (#4, ATL) | assists | 6+ | $0.96 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLKFLEMINGS4-8 | KFLEMINGS (#4, ATL) | assists | 8+ | $0.71 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLKFLEMINGS4-10 | KFLEMINGS (#4, ATL) | assists | 10+ | $0.41 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLLDORT0-2 | LDORT (#0, ATL) | assists | 2+ | $0.26 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLLDORT0-4 | LDORT (#0, ATL) | assists | 4+ | $0.02 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLLDORT0-6 | LDORT (#0, ATL) | assists | 6+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLNALEXANDERWALKER7-2 | NALEXANDERWALKER (#7, ATL) | assists | 2+ | $0.82 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLNALEXANDERWALKER7-4 | NALEXANDERWALKER (#7, ATL) | assists | 4+ | $0.30 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLNALEXANDERWALKER7-6 | NALEXANDERWALKER (#7, ATL) | assists | 6+ | $0.02 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHANREID0-2 | NREID (#0, CHA) | assists | 2+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHANREID0-4 | NREID (#0, CHA) | assists | 4+ | $0.79 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHANREID0-6 | NREID (#0, CHA) | assists | 6+ | $0.17 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-2 | OOKONGWU (#17, ATL) | assists | 2+ | $0.75 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-4 | OOKONGWU (#17, ATL) | assists | 4+ | $0.19 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-ATLOOKONGWU17-6 | OOKONGWU (#17, ATL) | assists | 6+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHARKALKBRENNER11-2 | RKALKBRENNER (#11, CHA) | assists | 2+ | $0.26 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHARKALKBRENNER11-4 | RKALKBRENNER (#11, CHA) | assists | 4+ | $0.04 |
| CHA@ATL 2026-12-26 | KXNBAAST-26DEC26CHAATL-CHARKALKBRENNER11-6 | RKALKBRENNER (#11, CHA) | assists | 6+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-ATLOOKONGWU17-1 | OOKONGWU (#17, ATL) | blocks | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-ATLOOKONGWU17-2 | OOKONGWU (#17, ATL) | blocks | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-ATLOOKONGWU17-3 | OOKONGWU (#17, ATL) | blocks | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-CHARKALKBRENNER11-1 | RKALKBRENNER (#11, CHA) | blocks | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-CHARKALKBRENNER11-2 | RKALKBRENNER (#11, CHA) | blocks | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBABLK-26DEC26CHAATL-CHARKALKBRENNER11-3 | RKALKBRENNER (#11, CHA) | blocks | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHABMILLER24-25 | BMILLER (#24, CHA) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHABMILLER24-30 | BMILLER (#24, CHA) | points+rebounds+assists | 30+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHABMILLER24-35 | BMILLER (#24, CHA) | points+rebounds+assists | 35+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHACANDERSON5-15 | CANDERSON (#5, CHA) | points+rebounds+assists | 15+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHACANDERSON5-20 | CANDERSON (#5, CHA) | points+rebounds+assists | 20+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHACANDERSON5-25 | CANDERSON (#5, CHA) | points+rebounds+assists | 25+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLCKISPERT24-15 | CKISPERT (#24, ATL) | points+rebounds+assists | 15+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLCKISPERT24-20 | CKISPERT (#24, ATL) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLCKISPERT24-25 | CKISPERT (#24, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLDDANIELS5-20 | DDANIELS (#5, ATL) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLDDANIELS5-25 | DDANIELS (#5, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLDDANIELS5-30 | DDANIELS (#5, ATL) | points+rebounds+assists | 30+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLKFLEMINGS4-15 | KFLEMINGS (#4, ATL) | points+rebounds+assists | 15+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLKFLEMINGS4-20 | KFLEMINGS (#4, ATL) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLKFLEMINGS4-25 | KFLEMINGS (#4, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLLDORT0-15 | LDORT (#0, ATL) | points+rebounds+assists | 15+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLLDORT0-20 | LDORT (#0, ATL) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLLDORT0-25 | LDORT (#0, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLNALEXANDERWALKER7-25 | NALEXANDERWALKER (#7, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLNALEXANDERWALKER7-30 | NALEXANDERWALKER (#7, ATL) | points+rebounds+assists | 30+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLNALEXANDERWALKER7-35 | NALEXANDERWALKER (#7, ATL) | points+rebounds+assists | 35+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHANREID0-25 | NREID (#0, CHA) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHANREID0-30 | NREID (#0, CHA) | points+rebounds+assists | 30+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHANREID0-35 | NREID (#0, CHA) | points+rebounds+assists | 35+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLOOKONGWU17-20 | OOKONGWU (#17, ATL) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLOOKONGWU17-25 | OOKONGWU (#17, ATL) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-ATLOOKONGWU17-30 | OOKONGWU (#17, ATL) | points+rebounds+assists | 30+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHARKALKBRENNER11-15 | RKALKBRENNER (#11, CHA) | points+rebounds+assists | 15+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHARKALKBRENNER11-20 | RKALKBRENNER (#11, CHA) | points+rebounds+assists | 20+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPRA-26DEC26CHAATL-CHARKALKBRENNER11-25 | RKALKBRENNER (#11, CHA) | points+rebounds+assists | 25+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHABMILLER24-15 | BMILLER (#24, CHA) | points | 15+ | $0.98 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHABMILLER24-20 | BMILLER (#24, CHA) | points | 20+ | $0.90 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHABMILLER24-25 | BMILLER (#24, CHA) | points | 25+ | $0.64 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHABMILLER24-30 | BMILLER (#24, CHA) | points | 30+ | $0.33 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHACANDERSON5-10 | CANDERSON (#5, CHA) | points | 10+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHACANDERSON5-15 | CANDERSON (#5, CHA) | points | 15+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHACANDERSON5-20 | CANDERSON (#5, CHA) | points | 20+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLCKISPERT24-10 | CKISPERT (#24, ATL) | points | 10+ | $0.25 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLCKISPERT24-15 | CKISPERT (#24, ATL) | points | 15+ | $0.07 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLCKISPERT24-20 | CKISPERT (#24, ATL) | points | 20+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLDDANIELS5-10 | DDANIELS (#5, ATL) | points | 10+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLDDANIELS5-15 | DDANIELS (#5, ATL) | points | 15+ | $0.75 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLDDANIELS5-20 | DDANIELS (#5, ATL) | points | 20+ | $0.25 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHAGWILLIAMS2-5 | GWILLIAMS (#2, CHA) | points | 5+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHAGWILLIAMS2-10 | GWILLIAMS (#2, CHA) | points | 10+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHAGWILLIAMS2-15 | GWILLIAMS (#2, CHA) | points | 15+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLKFLEMINGS4-10 | KFLEMINGS (#4, ATL) | points | 10+ | $0.69 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLKFLEMINGS4-15 | KFLEMINGS (#4, ATL) | points | 15+ | $0.25 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLKFLEMINGS4-20 | KFLEMINGS (#4, ATL) | points | 20+ | $0.05 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLLDORT0-10 | LDORT (#0, ATL) | points | 10+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLLDORT0-15 | LDORT (#0, ATL) | points | 15+ | $0.85 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLLDORT0-20 | LDORT (#0, ATL) | points | 20+ | $0.45 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLNALEXANDERWALKER7-15 | NALEXANDERWALKER (#7, ATL) | points | 15+ | $0.87 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLNALEXANDERWALKER7-20 | NALEXANDERWALKER (#7, ATL) | points | 20+ | $0.67 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLNALEXANDERWALKER7-25 | NALEXANDERWALKER (#7, ATL) | points | 25+ | $0.31 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLNALEXANDERWALKER7-30 | NALEXANDERWALKER (#7, ATL) | points | 30+ | $0.13 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHANREID0-10 | NREID (#0, CHA) | points | 10+ | $0.92 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHANREID0-15 | NREID (#0, CHA) | points | 15+ | $0.76 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHANREID0-20 | NREID (#0, CHA) | points | 20+ | $0.44 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHANREID0-25 | NREID (#0, CHA) | points | 25+ | $0.15 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHANREID0-30 | NREID (#0, CHA) | points | 30+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLOOKONGWU17-10 | OOKONGWU (#17, ATL) | points | 10+ | $0.93 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLOOKONGWU17-15 | OOKONGWU (#17, ATL) | points | 15+ | $0.62 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLOOKONGWU17-20 | OOKONGWU (#17, ATL) | points | 20+ | $0.24 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLOOKONGWU17-25 | OOKONGWU (#17, ATL) | points | 25+ | $0.07 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHARKALKBRENNER11-5 | RKALKBRENNER (#11, CHA) | points | 5+ | $0.45 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHARKALKBRENNER11-10 | RKALKBRENNER (#11, CHA) | points | 10+ | $0.11 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-CHARKALKBRENNER11-15 | RKALKBRENNER (#11, CHA) | points | 15+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLZEJIOFOR20-5 | ZEJIOFOR (#20, ATL) | points | 5+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLZEJIOFOR20-10 | ZEJIOFOR (#20, ATL) | points | 10+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAPTS-26DEC26CHAATL-ATLZEJIOFOR20-15 | ZEJIOFOR (#20, ATL) | points | 15+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHABMILLER24-2 | BMILLER (#24, CHA) | rebounds | 2+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHABMILLER24-4 | BMILLER (#24, CHA) | rebounds | 4+ | $0.78 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHABMILLER24-6 | BMILLER (#24, CHA) | rebounds | 6+ | $0.37 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHABMILLER24-8 | BMILLER (#24, CHA) | rebounds | 8+ | $0.11 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHACANDERSON5-2 | CANDERSON (#5, CHA) | rebounds | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHACANDERSON5-4 | CANDERSON (#5, CHA) | rebounds | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHACANDERSON5-6 | CANDERSON (#5, CHA) | rebounds | 6+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHACANDERSON5-8 | CANDERSON (#5, CHA) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-2 | CKISPERT (#24, ATL) | rebounds | 2+ | $0.75 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-4 | CKISPERT (#24, ATL) | rebounds | 4+ | $0.25 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-6 | CKISPERT (#24, ATL) | rebounds | 6+ | $0.05 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLCKISPERT24-8 | CKISPERT (#24, ATL) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-4 | DDANIELS (#5, ATL) | rebounds | 4+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-6 | DDANIELS (#5, ATL) | rebounds | 6+ | $0.99 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-8 | DDANIELS (#5, ATL) | rebounds | 8+ | $0.94 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-10 | DDANIELS (#5, ATL) | rebounds | 10+ | $0.73 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLDDANIELS5-12 | DDANIELS (#5, ATL) | rebounds | 12+ | $0.41 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHAGWILLIAMS2-2 | GWILLIAMS (#2, CHA) | rebounds | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHAGWILLIAMS2-4 | GWILLIAMS (#2, CHA) | rebounds | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHAGWILLIAMS2-6 | GWILLIAMS (#2, CHA) | rebounds | 6+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHAGWILLIAMS2-8 | GWILLIAMS (#2, CHA) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLKFLEMINGS4-2 | KFLEMINGS (#4, ATL) | rebounds | 2+ | $0.28 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLKFLEMINGS4-4 | KFLEMINGS (#4, ATL) | rebounds | 4+ | $0.24 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLKFLEMINGS4-6 | KFLEMINGS (#4, ATL) | rebounds | 6+ | $0.03 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLKFLEMINGS4-8 | KFLEMINGS (#4, ATL) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLLDORT0-2 | LDORT (#0, ATL) | rebounds | 2+ | $0.71 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLLDORT0-4 | LDORT (#0, ATL) | rebounds | 4+ | $0.45 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLLDORT0-6 | LDORT (#0, ATL) | rebounds | 6+ | $0.14 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLLDORT0-8 | LDORT (#0, ATL) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLNALEXANDERWALKER7-2 | NALEXANDERWALKER (#7, ATL) | rebounds | 2+ | $0.72 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLNALEXANDERWALKER7-4 | NALEXANDERWALKER (#7, ATL) | rebounds | 4+ | $0.33 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLNALEXANDERWALKER7-6 | NALEXANDERWALKER (#7, ATL) | rebounds | 6+ | $0.09 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLNALEXANDERWALKER7-8 | NALEXANDERWALKER (#7, ATL) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-4 | NREID (#0, CHA) | rebounds | 4+ | $0.97 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-6 | NREID (#0, CHA) | rebounds | 6+ | $0.85 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-8 | NREID (#0, CHA) | rebounds | 8+ | $0.56 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-10 | NREID (#0, CHA) | rebounds | 10+ | $0.28 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-12 | NREID (#0, CHA) | rebounds | 12+ | $0.12 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHANREID0-14 | NREID (#0, CHA) | rebounds | 14+ | $0.03 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-4 | OOKONGWU (#17, ATL) | rebounds | 4+ | $0.89 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-6 | OOKONGWU (#17, ATL) | rebounds | 6+ | $0.62 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-8 | OOKONGWU (#17, ATL) | rebounds | 8+ | $0.30 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-10 | OOKONGWU (#17, ATL) | rebounds | 10+ | $0.12 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLOOKONGWU17-12 | OOKONGWU (#17, ATL) | rebounds | 12+ | $0.03 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-4 | RKALKBRENNER (#11, CHA) | rebounds | 4+ | $0.75 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-6 | RKALKBRENNER (#11, CHA) | rebounds | 6+ | $0.44 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-8 | RKALKBRENNER (#11, CHA) | rebounds | 8+ | $0.20 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-10 | RKALKBRENNER (#11, CHA) | rebounds | 10+ | $0.06 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-CHARKALKBRENNER11-12 | RKALKBRENNER (#11, CHA) | rebounds | 12+ | $0.02 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLZEJIOFOR20-2 | ZEJIOFOR (#20, ATL) | rebounds | 2+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLZEJIOFOR20-4 | ZEJIOFOR (#20, ATL) | rebounds | 4+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLZEJIOFOR20-6 | ZEJIOFOR (#20, ATL) | rebounds | 6+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBAREB-26DEC26CHAATL-ATLZEJIOFOR20-8 | ZEJIOFOR (#20, ATL) | rebounds | 8+ | $0.01 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHABMILLER24-1 | BMILLER (#24, CHA) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHABMILLER24-2 | BMILLER (#24, CHA) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHABMILLER24-3 | BMILLER (#24, CHA) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLDDANIELS5-2 | DDANIELS (#5, ATL) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLDDANIELS5-3 | DDANIELS (#5, ATL) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLDDANIELS5-4 | DDANIELS (#5, ATL) | steals | 4+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLKFLEMINGS4-1 | KFLEMINGS (#4, ATL) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLKFLEMINGS4-2 | KFLEMINGS (#4, ATL) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLKFLEMINGS4-3 | KFLEMINGS (#4, ATL) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLLDORT0-1 | LDORT (#0, ATL) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLLDORT0-2 | LDORT (#0, ATL) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLLDORT0-3 | LDORT (#0, ATL) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLNALEXANDERWALKER7-1 | NALEXANDERWALKER (#7, ATL) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLNALEXANDERWALKER7-2 | NALEXANDERWALKER (#7, ATL) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLNALEXANDERWALKER7-3 | NALEXANDERWALKER (#7, ATL) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHANREID0-1 | NREID (#0, CHA) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHANREID0-2 | NREID (#0, CHA) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHANREID0-3 | NREID (#0, CHA) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLOOKONGWU17-1 | OOKONGWU (#17, ATL) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLOOKONGWU17-2 | OOKONGWU (#17, ATL) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-ATLOOKONGWU17-3 | OOKONGWU (#17, ATL) | steals | 3+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHARKALKBRENNER11-1 | RKALKBRENNER (#11, CHA) | steals | 1+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHARKALKBRENNER11-2 | RKALKBRENNER (#11, CHA) | steals | 2+ | $0.00 |
| CHA@ATL 2026-12-26 | KXNBASTL-26DEC26CHAATL-CHARKALKBRENNER11-3 | RKALKBRENNER (#11, CHA) | steals | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHICWILSON8-1 | CWILSON (#8, CHI) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHICWILSON8-2 | CWILSON (#8, CHI) | threes | 2+ | $0.02 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHICWILSON8-3 | CWILSON (#8, CHI) | threes | 3+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHICWILSON8-4 | CWILSON (#8, CHI) | threes | 4+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHICWILSON8-5 | CWILSON (#8, CHI) | threes | 5+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDJENKINS24-1 | DJENKINS (#24, DET) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDJENKINS24-2 | DJENKINS (#24, DET) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDJENKINS24-3 | DJENKINS (#24, DET) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDJENKINS24-4 | DJENKINS (#24, DET) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDJENKINS24-5 | DJENKINS (#24, DET) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-1 | DROBINSON (#55, DET) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-2 | DROBINSON (#55, DET) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-3 | DROBINSON (#55, DET) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-4 | DROBINSON (#55, DET) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-5 | DROBINSON (#55, DET) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETDROBINSON55-6 | DROBINSON (#55, DET) | threes | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIIOKORO35-1 | IOKORO (#35, CHI) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIIOKORO35-2 | IOKORO (#35, CHI) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIIOKORO35-3 | IOKORO (#35, CHI) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIIOKORO35-4 | IOKORO (#35, CHI) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIIOKORO35-5 | IOKORO (#35, CHI) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETJCOLLINS20-1 | JCOLLINS (#20, DET) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETJCOLLINS20-2 | JCOLLINS (#20, DET) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETJCOLLINS20-3 | JCOLLINS (#20, DET) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETJCOLLINS20-4 | JCOLLINS (#20, DET) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-DETJCOLLINS20-5 | JCOLLINS (#20, DET) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIJGIDDEY3-1 | JGIDDEY (#3, CHI) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIJGIDDEY3-2 | JGIDDEY (#3, CHI) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIJGIDDEY3-3 | JGIDDEY (#3, CHI) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIJGIDDEY3-4 | JGIDDEY (#3, CHI) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIJGIDDEY3-5 | JGIDDEY (#3, CHI) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIMBUZELIS14-1 | MBUZELIS (#14, CHI) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIMBUZELIS14-2 | MBUZELIS (#14, CHI) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIMBUZELIS14-3 | MBUZELIS (#14, CHI) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIMBUZELIS14-4 | MBUZELIS (#14, CHI) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHIMBUZELIS14-5 | MBUZELIS (#14, CHI) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHINPOWELL24-1 | NPOWELL (#24, CHI) | threes | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHINPOWELL24-2 | NPOWELL (#24, CHI) | threes | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHINPOWELL24-3 | NPOWELL (#24, CHI) | threes | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHINPOWELL24-4 | NPOWELL (#24, CHI) | threes | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBA3PT-26DEC26DETCHI-CHINPOWELL24-5 | NPOWELL (#24, CHI) | threes | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETATHOMPSON9-2 | ATHOMPSON (#9, DET) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETATHOMPSON9-4 | ATHOMPSON (#9, DET) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETATHOMPSON9-6 | ATHOMPSON (#9, DET) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETATHOMPSON9-8 | ATHOMPSON (#9, DET) | assists | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDJENKINS24-2 | DJENKINS (#24, DET) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDJENKINS24-4 | DJENKINS (#24, DET) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDJENKINS24-6 | DJENKINS (#24, DET) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDJENKINS24-8 | DJENKINS (#24, DET) | assists | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDROBINSON55-2 | DROBINSON (#55, DET) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDROBINSON55-4 | DROBINSON (#55, DET) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETDROBINSON55-6 | DROBINSON (#55, DET) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIIOKORO35-2 | IOKORO (#35, CHI) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIIOKORO35-4 | IOKORO (#35, CHI) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIIOKORO35-6 | IOKORO (#35, CHI) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIJGIDDEY3-4 | JGIDDEY (#3, CHI) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIJGIDDEY3-6 | JGIDDEY (#3, CHI) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIJGIDDEY3-8 | JGIDDEY (#3, CHI) | assists | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIJGIDDEY3-10 | JGIDDEY (#3, CHI) | assists | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIJGIDDEY3-12 | JGIDDEY (#3, CHI) | assists | 12+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIMBUZELIS14-2 | MBUZELIS (#14, CHI) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIMBUZELIS14-4 | MBUZELIS (#14, CHI) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHIMBUZELIS14-6 | MBUZELIS (#14, CHI) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINCLAXTON9-2 | NCLAXTON (#9, CHI) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINCLAXTON9-4 | NCLAXTON (#9, CHI) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINCLAXTON9-6 | NCLAXTON (#9, CHI) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINPOWELL24-2 | NPOWELL (#24, CHI) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINPOWELL24-4 | NPOWELL (#24, CHI) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHINPOWELL24-6 | NPOWELL (#24, CHI) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETPREED7-2 | PREED (#7, DET) | assists | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETPREED7-4 | PREED (#7, DET) | assists | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-DETPREED7-6 | PREED (#7, DET) | assists | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHITJONES30-2 | TJONES (#30, CHI) | assists | 2+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHITJONES30-4 | TJONES (#30, CHI) | assists | 4+ | $0.02 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHITJONES30-6 | TJONES (#30, CHI) | assists | 6+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBAAST-26DEC26DETCHI-CHITJONES30-8 | TJONES (#30, CHI) | assists | 8+ | $0.01 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETATHOMPSON9-1 | ATHOMPSON (#9, DET) | blocks | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETATHOMPSON9-2 | ATHOMPSON (#9, DET) | blocks | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETATHOMPSON9-3 | ATHOMPSON (#9, DET) | blocks | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETJCOLLINS20-1 | JCOLLINS (#20, DET) | blocks | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETJCOLLINS20-2 | JCOLLINS (#20, DET) | blocks | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETJCOLLINS20-3 | JCOLLINS (#20, DET) | blocks | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHIMBUZELIS14-1 | MBUZELIS (#14, CHI) | blocks | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHIMBUZELIS14-2 | MBUZELIS (#14, CHI) | blocks | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHIMBUZELIS14-3 | MBUZELIS (#14, CHI) | blocks | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHINCLAXTON9-1 | NCLAXTON (#9, CHI) | blocks | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHINCLAXTON9-2 | NCLAXTON (#9, CHI) | blocks | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-CHINCLAXTON9-3 | NCLAXTON (#9, CHI) | blocks | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETPREED7-1 | PREED (#7, DET) | blocks | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETPREED7-2 | PREED (#7, DET) | blocks | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBABLK-26DEC26DETCHI-DETPREED7-3 | PREED (#7, DET) | blocks | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETATHOMPSON9-20 | ATHOMPSON (#9, DET) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETATHOMPSON9-25 | ATHOMPSON (#9, DET) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETATHOMPSON9-30 | ATHOMPSON (#9, DET) | points+rebounds+assists | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDJENKINS24-20 | DJENKINS (#24, DET) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDJENKINS24-25 | DJENKINS (#24, DET) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDJENKINS24-30 | DJENKINS (#24, DET) | points+rebounds+assists | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDROBINSON55-15 | DROBINSON (#55, DET) | points+rebounds+assists | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDROBINSON55-20 | DROBINSON (#55, DET) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETDROBINSON55-25 | DROBINSON (#55, DET) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIIOKORO35-10 | IOKORO (#35, CHI) | points+rebounds+assists | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIIOKORO35-15 | IOKORO (#35, CHI) | points+rebounds+assists | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIIOKORO35-20 | IOKORO (#35, CHI) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIJGIDDEY3-20 | JGIDDEY (#3, CHI) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIJGIDDEY3-25 | JGIDDEY (#3, CHI) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIJGIDDEY3-30 | JGIDDEY (#3, CHI) | points+rebounds+assists | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIJGIDDEY3-35 | JGIDDEY (#3, CHI) | points+rebounds+assists | 35+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIMBUZELIS14-15 | MBUZELIS (#14, CHI) | points+rebounds+assists | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIMBUZELIS14-20 | MBUZELIS (#14, CHI) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIMBUZELIS14-25 | MBUZELIS (#14, CHI) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHIMBUZELIS14-30 | MBUZELIS (#14, CHI) | points+rebounds+assists | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHINPOWELL24-20 | NPOWELL (#24, CHI) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHINPOWELL24-25 | NPOWELL (#24, CHI) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHINPOWELL24-30 | NPOWELL (#24, CHI) | points+rebounds+assists | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-CHINPOWELL24-35 | NPOWELL (#24, CHI) | points+rebounds+assists | 35+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETPREED7-15 | PREED (#7, DET) | points+rebounds+assists | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETPREED7-20 | PREED (#7, DET) | points+rebounds+assists | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPRA-26DEC26DETCHI-DETPREED7-25 | PREED (#7, DET) | points+rebounds+assists | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETATHOMPSON9-10 | ATHOMPSON (#9, DET) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETATHOMPSON9-15 | ATHOMPSON (#9, DET) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETATHOMPSON9-20 | ATHOMPSON (#9, DET) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHICWILSON8-10 | CWILSON (#8, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHICWILSON8-15 | CWILSON (#8, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHICWILSON8-20 | CWILSON (#8, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDJENKINS24-10 | DJENKINS (#24, DET) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDJENKINS24-15 | DJENKINS (#24, DET) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDJENKINS24-20 | DJENKINS (#24, DET) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDJENKINS24-25 | DJENKINS (#24, DET) | points | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDROBINSON55-10 | DROBINSON (#55, DET) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDROBINSON55-15 | DROBINSON (#55, DET) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDROBINSON55-20 | DROBINSON (#55, DET) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETDROBINSON55-25 | DROBINSON (#55, DET) | points | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIIOKORO35-5 | IOKORO (#35, CHI) | points | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIIOKORO35-10 | IOKORO (#35, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIIOKORO35-15 | IOKORO (#35, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETJCOLLINS20-10 | JCOLLINS (#20, DET) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETJCOLLINS20-15 | JCOLLINS (#20, DET) | points | 15+ | $0.59 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETJCOLLINS20-20 | JCOLLINS (#20, DET) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETJCOLLINS20-25 | JCOLLINS (#20, DET) | points | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIJGIDDEY3-10 | JGIDDEY (#3, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIJGIDDEY3-15 | JGIDDEY (#3, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIJGIDDEY3-20 | JGIDDEY (#3, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIMBUZELIS14-10 | MBUZELIS (#14, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIMBUZELIS14-15 | MBUZELIS (#14, CHI) | points | 15+ | $0.07 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIMBUZELIS14-20 | MBUZELIS (#14, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHIMBUZELIS14-25 | MBUZELIS (#14, CHI) | points | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINCLAXTON9-5 | NCLAXTON (#9, CHI) | points | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINCLAXTON9-10 | NCLAXTON (#9, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINCLAXTON9-15 | NCLAXTON (#9, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINCLAXTON9-20 | NCLAXTON (#9, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINPOWELL24-15 | NPOWELL (#24, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINPOWELL24-20 | NPOWELL (#24, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINPOWELL24-25 | NPOWELL (#24, CHI) | points | 25+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHINPOWELL24-30 | NPOWELL (#24, CHI) | points | 30+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETPREED7-5 | PREED (#7, DET) | points | 5+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETPREED7-10 | PREED (#7, DET) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETPREED7-15 | PREED (#7, DET) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-DETPREED7-20 | PREED (#7, DET) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHITJONES30-10 | TJONES (#30, CHI) | points | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHITJONES30-15 | TJONES (#30, CHI) | points | 15+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAPTS-26DEC26DETCHI-CHITJONES30-20 | TJONES (#30, CHI) | points | 20+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETATHOMPSON9-4 | ATHOMPSON (#9, DET) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETATHOMPSON9-6 | ATHOMPSON (#9, DET) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETATHOMPSON9-8 | ATHOMPSON (#9, DET) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETATHOMPSON9-10 | ATHOMPSON (#9, DET) | rebounds | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETATHOMPSON9-12 | ATHOMPSON (#9, DET) | rebounds | 12+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHICWILSON8-2 | CWILSON (#8, CHI) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHICWILSON8-4 | CWILSON (#8, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHICWILSON8-6 | CWILSON (#8, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHICWILSON8-8 | CWILSON (#8, CHI) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDJENKINS24-2 | DJENKINS (#24, DET) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDJENKINS24-4 | DJENKINS (#24, DET) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDJENKINS24-6 | DJENKINS (#24, DET) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDJENKINS24-8 | DJENKINS (#24, DET) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDROBINSON55-2 | DROBINSON (#55, DET) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDROBINSON55-4 | DROBINSON (#55, DET) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETDROBINSON55-6 | DROBINSON (#55, DET) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIIOKORO35-2 | IOKORO (#35, CHI) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIIOKORO35-4 | IOKORO (#35, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIIOKORO35-6 | IOKORO (#35, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETJCOLLINS20-2 | JCOLLINS (#20, DET) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETJCOLLINS20-4 | JCOLLINS (#20, DET) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETJCOLLINS20-6 | JCOLLINS (#20, DET) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETJCOLLINS20-8 | JCOLLINS (#20, DET) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETJCOLLINS20-10 | JCOLLINS (#20, DET) | rebounds | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIJGIDDEY3-4 | JGIDDEY (#3, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIJGIDDEY3-6 | JGIDDEY (#3, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIJGIDDEY3-8 | JGIDDEY (#3, CHI) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIJGIDDEY3-10 | JGIDDEY (#3, CHI) | rebounds | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIJGIDDEY3-12 | JGIDDEY (#3, CHI) | rebounds | 12+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIMBUZELIS14-2 | MBUZELIS (#14, CHI) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIMBUZELIS14-4 | MBUZELIS (#14, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIMBUZELIS14-6 | MBUZELIS (#14, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHIMBUZELIS14-8 | MBUZELIS (#14, CHI) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINCLAXTON9-2 | NCLAXTON (#9, CHI) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINCLAXTON9-4 | NCLAXTON (#9, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINCLAXTON9-6 | NCLAXTON (#9, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINCLAXTON9-8 | NCLAXTON (#9, CHI) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINCLAXTON9-10 | NCLAXTON (#9, CHI) | rebounds | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINPOWELL24-2 | NPOWELL (#24, CHI) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINPOWELL24-4 | NPOWELL (#24, CHI) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-CHINPOWELL24-6 | NPOWELL (#24, CHI) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETPREED7-2 | PREED (#7, DET) | rebounds | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETPREED7-4 | PREED (#7, DET) | rebounds | 4+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETPREED7-6 | PREED (#7, DET) | rebounds | 6+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETPREED7-8 | PREED (#7, DET) | rebounds | 8+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBAREB-26DEC26DETCHI-DETPREED7-10 | PREED (#7, DET) | rebounds | 10+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETATHOMPSON9-1 | ATHOMPSON (#9, DET) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETATHOMPSON9-2 | ATHOMPSON (#9, DET) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETATHOMPSON9-3 | ATHOMPSON (#9, DET) | steals | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDJENKINS24-1 | DJENKINS (#24, DET) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDJENKINS24-2 | DJENKINS (#24, DET) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDJENKINS24-3 | DJENKINS (#24, DET) | steals | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDROBINSON55-1 | DROBINSON (#55, DET) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDROBINSON55-2 | DROBINSON (#55, DET) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETDROBINSON55-3 | DROBINSON (#55, DET) | steals | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHIJGIDDEY3-1 | JGIDDEY (#3, CHI) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHIJGIDDEY3-2 | JGIDDEY (#3, CHI) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHIMBUZELIS14-1 | MBUZELIS (#14, CHI) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHIMBUZELIS14-2 | MBUZELIS (#14, CHI) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHINPOWELL24-1 | NPOWELL (#24, CHI) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHINPOWELL24-2 | NPOWELL (#24, CHI) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-CHINPOWELL24-3 | NPOWELL (#24, CHI) | steals | 3+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETPREED7-1 | PREED (#7, DET) | steals | 1+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETPREED7-2 | PREED (#7, DET) | steals | 2+ | $0.00 |
| DET@CHI 2026-12-26 | KXNBASTL-26DEC26DETCHI-DETPREED7-3 | PREED (#7, DET) | steals | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACAGORDON32-1 | AGORDON (#32, LAC) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACAGORDON32-2 | AGORDON (#32, LAC) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACAGORDON32-3 | AGORDON (#32, LAC) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACAGORDON32-4 | AGORDON (#32, LAC) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACAGORDON32-5 | AGORDON (#32, LAC) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBINGRAM7-1 | BINGRAM (#7, LAC) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBINGRAM7-2 | BINGRAM (#7, LAC) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBINGRAM7-3 | BINGRAM (#7, LAC) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBINGRAM7-4 | BINGRAM (#7, LAC) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBINGRAM7-5 | BINGRAM (#7, LAC) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBLOPEZ11-1 | BLOPEZ (#11, LAC) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBLOPEZ11-2 | BLOPEZ (#11, LAC) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBLOPEZ11-3 | BLOPEZ (#11, LAC) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBLOPEZ11-4 | BLOPEZ (#11, LAC) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACBLOPEZ11-5 | BLOPEZ (#11, LAC) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCBOOZER27-1 | CBOOZER (#27, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCBOOZER27-2 | CBOOZER (#27, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCBOOZER27-3 | CBOOZER (#27, MEM) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCBOOZER27-4 | CBOOZER (#27, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCBOOZER27-5 | CBOOZER (#27, MEM) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCCOWARD23-1 | CCOWARD (#23, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCCOWARD23-2 | CCOWARD (#23, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCCOWARD23-3 | CCOWARD (#23, MEM) | threes | 3+ | $0.05 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCCOWARD23-4 | CCOWARD (#23, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCCOWARD23-5 | CCOWARD (#23, MEM) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCSPENCER24-1 | CSPENCER (#24, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCSPENCER24-2 | CSPENCER (#24, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCSPENCER24-3 | CSPENCER (#24, MEM) | threes | 3+ | $0.05 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCSPENCER24-4 | CSPENCER (#24, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMCSPENCER24-5 | CSPENCER (#24, MEM) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJGRANT9-1 | JGRANT (#9, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJGRANT9-2 | JGRANT (#9, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJGRANT9-3 | JGRANT (#9, MEM) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJGRANT9-4 | JGRANT (#9, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJGRANT9-5 | JGRANT (#9, MEM) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJWELLS0-1 | JWELLS (#0, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJWELLS0-2 | JWELLS (#0, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJWELLS0-3 | JWELLS (#0, MEM) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJWELLS0-4 | JWELLS (#0, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMJWELLS0-5 | JWELLS (#0, MEM) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMKMURRAY24-1 | KMURRAY (#24, MEM) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMKMURRAY24-2 | KMURRAY (#24, MEM) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMKMURRAY24-3 | KMURRAY (#24, MEM) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-MEMKMURRAY24-4 | KMURRAY (#24, MEM) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKSANDERS4-1 | KSANDERS (#4, LAC) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKSANDERS4-2 | KSANDERS (#4, LAC) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKSANDERS4-3 | KSANDERS (#4, LAC) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKSANDERS4-4 | KSANDERS (#4, LAC) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKSANDERS4-5 | KSANDERS (#4, LAC) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKWAGLER1-1 | KWAGLER (#1, LAC) | threes | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKWAGLER1-2 | KWAGLER (#1, LAC) | threes | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKWAGLER1-3 | KWAGLER (#1, LAC) | threes | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKWAGLER1-4 | KWAGLER (#1, LAC) | threes | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBA3PT-26DEC26MEMLAC-LACKWAGLER1-5 | KWAGLER (#1, LAC) | threes | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACAGORDON32-2 | AGORDON (#32, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACAGORDON32-4 | AGORDON (#32, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACAGORDON32-6 | AGORDON (#32, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBINGRAM7-2 | BINGRAM (#7, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBINGRAM7-4 | BINGRAM (#7, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBINGRAM7-6 | BINGRAM (#7, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBINGRAM7-8 | BINGRAM (#7, LAC) | assists | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBLOPEZ11-2 | BLOPEZ (#11, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBLOPEZ11-4 | BLOPEZ (#11, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBLOPEZ11-6 | BLOPEZ (#11, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBMILLER18-2 | BMILLER (#18, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBMILLER18-4 | BMILLER (#18, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACBMILLER18-6 | BMILLER (#18, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCBOOZER27-2 | CBOOZER (#27, MEM) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCBOOZER27-4 | CBOOZER (#27, MEM) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCBOOZER27-6 | CBOOZER (#27, MEM) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCBOOZER27-8 | CBOOZER (#27, MEM) | assists | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCCOWARD23-2 | CCOWARD (#23, MEM) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCCOWARD23-4 | CCOWARD (#23, MEM) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCCOWARD23-6 | CCOWARD (#23, MEM) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCCOWARD23-8 | CCOWARD (#23, MEM) | assists | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCSPENCER24-4 | CSPENCER (#24, MEM) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCSPENCER24-6 | CSPENCER (#24, MEM) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCSPENCER24-8 | CSPENCER (#24, MEM) | assists | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMCSPENCER24-10 | CSPENCER (#24, MEM) | assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMJWELLS0-2 | JWELLS (#0, MEM) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMJWELLS0-4 | JWELLS (#0, MEM) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMJWELLS0-6 | JWELLS (#0, MEM) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMKMURRAY24-2 | KMURRAY (#24, MEM) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMKMURRAY24-4 | KMURRAY (#24, MEM) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-MEMKMURRAY24-6 | KMURRAY (#24, MEM) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKSANDERS4-2 | KSANDERS (#4, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKSANDERS4-4 | KSANDERS (#4, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKSANDERS4-6 | KSANDERS (#4, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKWAGLER1-2 | KWAGLER (#1, LAC) | assists | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKWAGLER1-4 | KWAGLER (#1, LAC) | assists | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAAST-26DEC26MEMLAC-LACKWAGLER1-6 | KWAGLER (#1, LAC) | assists | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBABLK-26DEC26MEMLAC-LACBLOPEZ11-1 | BLOPEZ (#11, LAC) | blocks | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBABLK-26DEC26MEMLAC-LACBLOPEZ11-2 | BLOPEZ (#11, LAC) | blocks | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBABLK-26DEC26MEMLAC-MEMZEDEY14-1 | ZEDEY (#14, MEM) | blocks | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBABLK-26DEC26MEMLAC-MEMZEDEY14-2 | ZEDEY (#14, MEM) | blocks | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBABLK-26DEC26MEMLAC-MEMZEDEY14-3 | ZEDEY (#14, MEM) | blocks | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACAGORDON32-15 | AGORDON (#32, LAC) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACAGORDON32-20 | AGORDON (#32, LAC) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACAGORDON32-25 | AGORDON (#32, LAC) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACAGORDON32-30 | AGORDON (#32, LAC) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBINGRAM7-25 | BINGRAM (#7, LAC) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBINGRAM7-30 | BINGRAM (#7, LAC) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBINGRAM7-35 | BINGRAM (#7, LAC) | points+rebounds+assists | 35+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBLOPEZ11-10 | BLOPEZ (#11, LAC) | points+rebounds+assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBLOPEZ11-15 | BLOPEZ (#11, LAC) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBLOPEZ11-20 | BLOPEZ (#11, LAC) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBMILLER18-10 | BMILLER (#18, LAC) | points+rebounds+assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBMILLER18-15 | BMILLER (#18, LAC) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACBMILLER18-20 | BMILLER (#18, LAC) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCBOOZER27-15 | CBOOZER (#27, MEM) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCBOOZER27-20 | CBOOZER (#27, MEM) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCBOOZER27-25 | CBOOZER (#27, MEM) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCBOOZER27-30 | CBOOZER (#27, MEM) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCCOWARD23-25 | CCOWARD (#23, MEM) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCCOWARD23-30 | CCOWARD (#23, MEM) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCCOWARD23-35 | CCOWARD (#23, MEM) | points+rebounds+assists | 35+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCSPENCER24-20 | CSPENCER (#24, MEM) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCSPENCER24-25 | CSPENCER (#24, MEM) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMCSPENCER24-30 | CSPENCER (#24, MEM) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMJWELLS0-10 | JWELLS (#0, MEM) | points+rebounds+assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMJWELLS0-15 | JWELLS (#0, MEM) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMJWELLS0-20 | JWELLS (#0, MEM) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMKMURRAY24-10 | KMURRAY (#24, MEM) | points+rebounds+assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-MEMKMURRAY24-15 | KMURRAY (#24, MEM) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKSANDERS4-10 | KSANDERS (#4, LAC) | points+rebounds+assists | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKSANDERS4-15 | KSANDERS (#4, LAC) | points+rebounds+assists | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKSANDERS4-20 | KSANDERS (#4, LAC) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKWAGLER1-20 | KWAGLER (#1, LAC) | points+rebounds+assists | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKWAGLER1-25 | KWAGLER (#1, LAC) | points+rebounds+assists | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPRA-26DEC26MEMLAC-LACKWAGLER1-30 | KWAGLER (#1, LAC) | points+rebounds+assists | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACAGORDON32-10 | AGORDON (#32, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACAGORDON32-15 | AGORDON (#32, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACAGORDON32-20 | AGORDON (#32, LAC) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBINGRAM7-10 | BINGRAM (#7, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBINGRAM7-15 | BINGRAM (#7, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBINGRAM7-20 | BINGRAM (#7, LAC) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBINGRAM7-25 | BINGRAM (#7, LAC) | points | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBINGRAM7-30 | BINGRAM (#7, LAC) | points | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBLOPEZ11-5 | BLOPEZ (#11, LAC) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBLOPEZ11-10 | BLOPEZ (#11, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBLOPEZ11-15 | BLOPEZ (#11, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBLOPEZ11-20 | BLOPEZ (#11, LAC) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBMILLER18-5 | BMILLER (#18, LAC) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBMILLER18-10 | BMILLER (#18, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBMILLER18-15 | BMILLER (#18, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACBMILLER18-20 | BMILLER (#18, LAC) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCBOOZER27-10 | CBOOZER (#27, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCBOOZER27-15 | CBOOZER (#27, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCBOOZER27-20 | CBOOZER (#27, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCCOWARD23-10 | CCOWARD (#23, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCCOWARD23-15 | CCOWARD (#23, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCCOWARD23-20 | CCOWARD (#23, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCCOWARD23-25 | CCOWARD (#23, MEM) | points | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCCOWARD23-30 | CCOWARD (#23, MEM) | points | 30+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCSPENCER24-10 | CSPENCER (#24, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCSPENCER24-15 | CSPENCER (#24, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCSPENCER24-20 | CSPENCER (#24, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMCSPENCER24-25 | CSPENCER (#24, MEM) | points | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJGRANT9-10 | JGRANT (#9, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJGRANT9-15 | JGRANT (#9, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJGRANT9-20 | JGRANT (#9, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJWELLS0-5 | JWELLS (#0, MEM) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJWELLS0-10 | JWELLS (#0, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJWELLS0-15 | JWELLS (#0, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMJWELLS0-20 | JWELLS (#0, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMKMURRAY24-5 | KMURRAY (#24, MEM) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMKMURRAY24-10 | KMURRAY (#24, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMKMURRAY24-15 | KMURRAY (#24, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKSANDERS4-5 | KSANDERS (#4, LAC) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKSANDERS4-10 | KSANDERS (#4, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKSANDERS4-15 | KSANDERS (#4, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKWAGLER1-10 | KWAGLER (#1, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKWAGLER1-15 | KWAGLER (#1, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKWAGLER1-20 | KWAGLER (#1, LAC) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACKWAGLER1-25 | KWAGLER (#1, LAC) | points | 25+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACYNIEDERHAUSER14-5 | YNIEDERHAUSER (#14, LAC) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACYNIEDERHAUSER14-10 | YNIEDERHAUSER (#14, LAC) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-LACYNIEDERHAUSER14-15 | YNIEDERHAUSER (#14, LAC) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMZEDEY14-5 | ZEDEY (#14, MEM) | points | 5+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMZEDEY14-10 | ZEDEY (#14, MEM) | points | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMZEDEY14-15 | ZEDEY (#14, MEM) | points | 15+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAPTS-26DEC26MEMLAC-MEMZEDEY14-20 | ZEDEY (#14, MEM) | points | 20+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACAGORDON32-2 | AGORDON (#32, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACAGORDON32-4 | AGORDON (#32, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACAGORDON32-6 | AGORDON (#32, LAC) | rebounds | 6+ | $0.43 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACAGORDON32-8 | AGORDON (#32, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBINGRAM7-2 | BINGRAM (#7, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBINGRAM7-4 | BINGRAM (#7, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBINGRAM7-6 | BINGRAM (#7, LAC) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBINGRAM7-8 | BINGRAM (#7, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBLOPEZ11-2 | BLOPEZ (#11, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBLOPEZ11-4 | BLOPEZ (#11, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBLOPEZ11-6 | BLOPEZ (#11, LAC) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBLOPEZ11-8 | BLOPEZ (#11, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBMILLER18-2 | BMILLER (#18, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBMILLER18-4 | BMILLER (#18, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBMILLER18-6 | BMILLER (#18, LAC) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACBMILLER18-8 | BMILLER (#18, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCBOOZER27-4 | CBOOZER (#27, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCBOOZER27-6 | CBOOZER (#27, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCBOOZER27-8 | CBOOZER (#27, MEM) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCBOOZER27-10 | CBOOZER (#27, MEM) | rebounds | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCCOWARD23-4 | CCOWARD (#23, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCCOWARD23-6 | CCOWARD (#23, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCCOWARD23-8 | CCOWARD (#23, MEM) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCCOWARD23-10 | CCOWARD (#23, MEM) | rebounds | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCCOWARD23-12 | CCOWARD (#23, MEM) | rebounds | 12+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCSPENCER24-2 | CSPENCER (#24, MEM) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCSPENCER24-4 | CSPENCER (#24, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCSPENCER24-6 | CSPENCER (#24, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMCSPENCER24-8 | CSPENCER (#24, MEM) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJGRANT9-2 | JGRANT (#9, MEM) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJGRANT9-4 | JGRANT (#9, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJGRANT9-6 | JGRANT (#9, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJWELLS0-2 | JWELLS (#0, MEM) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJWELLS0-4 | JWELLS (#0, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMJWELLS0-6 | JWELLS (#0, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMKMURRAY24-2 | KMURRAY (#24, MEM) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMKMURRAY24-4 | KMURRAY (#24, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMKMURRAY24-6 | KMURRAY (#24, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMKMURRAY24-8 | KMURRAY (#24, MEM) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKSANDERS4-2 | KSANDERS (#4, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKSANDERS4-4 | KSANDERS (#4, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKSANDERS4-6 | KSANDERS (#4, LAC) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKWAGLER1-2 | KWAGLER (#1, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKWAGLER1-4 | KWAGLER (#1, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKWAGLER1-6 | KWAGLER (#1, LAC) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACKWAGLER1-8 | KWAGLER (#1, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACYNIEDERHAUSER14-2 | YNIEDERHAUSER (#14, LAC) | rebounds | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACYNIEDERHAUSER14-4 | YNIEDERHAUSER (#14, LAC) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACYNIEDERHAUSER14-6 | YNIEDERHAUSER (#14, LAC) | rebounds | 6+ | $0.06 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-LACYNIEDERHAUSER14-8 | YNIEDERHAUSER (#14, LAC) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMZEDEY14-4 | ZEDEY (#14, MEM) | rebounds | 4+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMZEDEY14-6 | ZEDEY (#14, MEM) | rebounds | 6+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMZEDEY14-8 | ZEDEY (#14, MEM) | rebounds | 8+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMZEDEY14-10 | ZEDEY (#14, MEM) | rebounds | 10+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBAREB-26DEC26MEMLAC-MEMZEDEY14-12 | ZEDEY (#14, MEM) | rebounds | 12+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACAGORDON32-1 | AGORDON (#32, LAC) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACAGORDON32-2 | AGORDON (#32, LAC) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACBINGRAM7-1 | BINGRAM (#7, LAC) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACBINGRAM7-2 | BINGRAM (#7, LAC) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCCOWARD23-1 | CCOWARD (#23, MEM) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCCOWARD23-2 | CCOWARD (#23, MEM) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCCOWARD23-3 | CCOWARD (#23, MEM) | steals | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCSPENCER24-1 | CSPENCER (#24, MEM) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCSPENCER24-2 | CSPENCER (#24, MEM) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMCSPENCER24-3 | CSPENCER (#24, MEM) | steals | 3+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMKMURRAY24-1 | KMURRAY (#24, MEM) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-MEMKMURRAY24-2 | KMURRAY (#24, MEM) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACKSANDERS4-1 | KSANDERS (#4, LAC) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACKSANDERS4-2 | KSANDERS (#4, LAC) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACKWAGLER1-1 | KWAGLER (#1, LAC) | steals | 1+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACKWAGLER1-2 | KWAGLER (#1, LAC) | steals | 2+ | $0.00 |
| MEM@LAC 2026-12-26 | KXNBASTL-26DEC26MEMLAC-LACKWAGLER1-3 | KWAGLER (#1, LAC) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCFLAGG32-1 | CFLAGG (#32, DAL) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCFLAGG32-2 | CFLAGG (#32, DAL) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCFLAGG32-3 | CFLAGG (#32, DAL) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCFLAGG32-4 | CFLAGG (#32, DAL) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCFLAGG32-5 | CFLAGG (#32, DAL) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCMARTIN16-1 | CMARTIN (#16, DAL) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCMARTIN16-2 | CMARTIN (#16, DAL) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCMARTIN16-3 | CMARTIN (#16, DAL) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCMARTIN16-4 | CMARTIN (#16, DAL) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALCMARTIN16-5 | CMARTIN (#16, DAL) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDBOOKER15-1 | DBOOKER (#15, PHX) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDBOOKER15-2 | DBOOKER (#15, PHX) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDBOOKER15-3 | DBOOKER (#15, PHX) | threes | 3+ | $0.42 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDBOOKER15-4 | DBOOKER (#15, PHX) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDBOOKER15-5 | DBOOKER (#15, PHX) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDMURRAY5-1 | DMURRAY (#5, PHX) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDMURRAY5-2 | DMURRAY (#5, PHX) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDMURRAY5-3 | DMURRAY (#5, PHX) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDMURRAY5-4 | DMURRAY (#5, PHX) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXDMURRAY5-5 | DMURRAY (#5, PHX) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXJGOODWIN23-1 | JGOODWIN (#23, PHX) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXJGOODWIN23-2 | JGOODWIN (#23, PHX) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXJGOODWIN23-3 | JGOODWIN (#23, PHX) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXJGOODWIN23-4 | JGOODWIN (#23, PHX) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXJGOODWIN23-5 | JGOODWIN (#23, PHX) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXMBRIDGES22-1 | MBRIDGES (#22, PHX) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXMBRIDGES22-2 | MBRIDGES (#22, PHX) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXMBRIDGES22-3 | MBRIDGES (#22, PHX) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXMBRIDGES22-4 | MBRIDGES (#22, PHX) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXMBRIDGES22-5 | MBRIDGES (#22, PHX) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALMJOHNSON14-1 | MJOHNSON (#14, DAL) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALMJOHNSON14-2 | MJOHNSON (#14, DAL) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALMJOHNSON14-3 | MJOHNSON (#14, DAL) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALMJOHNSON14-4 | MJOHNSON (#14, DAL) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXRDUNN0-1 | RDUNN (#0, PHX) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXRDUNN0-2 | RDUNN (#0, PHX) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXRDUNN0-3 | RDUNN (#0, PHX) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-PHXRDUNN0-4 | RDUNN (#0, PHX) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALSALDAMA34-1 | SALDAMA (#34, DAL) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALSALDAMA34-2 | SALDAMA (#34, DAL) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALSALDAMA34-3 | SALDAMA (#34, DAL) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALSALDAMA34-4 | SALDAMA (#34, DAL) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALSALDAMA34-5 | SALDAMA (#34, DAL) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALZRISACHER10-1 | ZRISACHER (#10, DAL) | threes | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALZRISACHER10-2 | ZRISACHER (#10, DAL) | threes | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALZRISACHER10-3 | ZRISACHER (#10, DAL) | threes | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALZRISACHER10-4 | ZRISACHER (#10, DAL) | threes | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBA3PT-26DEC26PHXDAL-DALZRISACHER10-5 | ZRISACHER (#10, DAL) | threes | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCFLAGG32-4 | CFLAGG (#32, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCFLAGG32-6 | CFLAGG (#32, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCFLAGG32-8 | CFLAGG (#32, DAL) | assists | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCFLAGG32-10 | CFLAGG (#32, DAL) | assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCFLAGG32-12 | CFLAGG (#32, DAL) | assists | 12+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCMARTIN16-2 | CMARTIN (#16, DAL) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCMARTIN16-4 | CMARTIN (#16, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCMARTIN16-6 | CMARTIN (#16, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALCMARTIN16-8 | CMARTIN (#16, DAL) | assists | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDBOOKER15-2 | DBOOKER (#15, PHX) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDBOOKER15-4 | DBOOKER (#15, PHX) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDBOOKER15-6 | DBOOKER (#15, PHX) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDBOOKER15-8 | DBOOKER (#15, PHX) | assists | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALDGAFFORD21-2 | DGAFFORD (#21, DAL) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALDGAFFORD21-4 | DGAFFORD (#21, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALDGAFFORD21-6 | DGAFFORD (#21, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDMURRAY5-2 | DMURRAY (#5, PHX) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDMURRAY5-4 | DMURRAY (#5, PHX) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDMURRAY5-6 | DMURRAY (#5, PHX) | assists | 6+ | $0.19 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXDMURRAY5-8 | DMURRAY (#5, PHX) | assists | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXMBRIDGES22-2 | MBRIDGES (#22, PHX) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXMBRIDGES22-4 | MBRIDGES (#22, PHX) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXMBRIDGES22-6 | MBRIDGES (#22, PHX) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALMJOHNSON14-2 | MJOHNSON (#14, DAL) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALMJOHNSON14-4 | MJOHNSON (#14, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALMJOHNSON14-6 | MJOHNSON (#14, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXRDUNN0-2 | RDUNN (#0, PHX) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXRDUNN0-4 | RDUNN (#0, PHX) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-PHXRDUNN0-6 | RDUNN (#0, PHX) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALSALDAMA34-2 | SALDAMA (#34, DAL) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALSALDAMA34-4 | SALDAMA (#34, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALSALDAMA34-6 | SALDAMA (#34, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALZRISACHER10-2 | ZRISACHER (#10, DAL) | assists | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALZRISACHER10-4 | ZRISACHER (#10, DAL) | assists | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAAST-26DEC26PHXDAL-DALZRISACHER10-6 | ZRISACHER (#10, DAL) | assists | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALCFLAGG32-1 | CFLAGG (#32, DAL) | blocks | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALCFLAGG32-2 | CFLAGG (#32, DAL) | blocks | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALDGAFFORD21-1 | DGAFFORD (#21, DAL) | blocks | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALDGAFFORD21-2 | DGAFFORD (#21, DAL) | blocks | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALDGAFFORD21-3 | DGAFFORD (#21, DAL) | blocks | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-PHXKMALUACH10-1 | KMALUACH (#10, PHX) | blocks | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-PHXKMALUACH10-2 | KMALUACH (#10, PHX) | blocks | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-PHXKMALUACH10-3 | KMALUACH (#10, PHX) | blocks | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALZRISACHER10-1 | ZRISACHER (#10, DAL) | blocks | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALZRISACHER10-2 | ZRISACHER (#10, DAL) | blocks | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBABLK-26DEC26PHXDAL-DALZRISACHER10-3 | ZRISACHER (#10, DAL) | blocks | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCFLAGG32-40 | CFLAGG (#32, DAL) | points+rebounds+assists | 40+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCFLAGG32-45 | CFLAGG (#32, DAL) | points+rebounds+assists | 45+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCFLAGG32-50 | CFLAGG (#32, DAL) | points+rebounds+assists | 50+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCMARTIN16-10 | CMARTIN (#16, DAL) | points+rebounds+assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCMARTIN16-15 | CMARTIN (#16, DAL) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALCMARTIN16-20 | CMARTIN (#16, DAL) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDBOOKER15-35 | DBOOKER (#15, PHX) | points+rebounds+assists | 35+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDBOOKER15-40 | DBOOKER (#15, PHX) | points+rebounds+assists | 40+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDBOOKER15-45 | DBOOKER (#15, PHX) | points+rebounds+assists | 45+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALDGAFFORD21-20 | DGAFFORD (#21, DAL) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALDGAFFORD21-25 | DGAFFORD (#21, DAL) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALDGAFFORD21-30 | DGAFFORD (#21, DAL) | points+rebounds+assists | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDMURRAY5-20 | DMURRAY (#5, PHX) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDMURRAY5-25 | DMURRAY (#5, PHX) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXDMURRAY5-30 | DMURRAY (#5, PHX) | points+rebounds+assists | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXJGOODWIN23-10 | JGOODWIN (#23, PHX) | points+rebounds+assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXJGOODWIN23-15 | JGOODWIN (#23, PHX) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXJGOODWIN23-20 | JGOODWIN (#23, PHX) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXKMALUACH10-10 | KMALUACH (#10, PHX) | points+rebounds+assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXKMALUACH10-15 | KMALUACH (#10, PHX) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXKMALUACH10-20 | KMALUACH (#10, PHX) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXMBRIDGES22-20 | MBRIDGES (#22, PHX) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXMBRIDGES22-25 | MBRIDGES (#22, PHX) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXMBRIDGES22-30 | MBRIDGES (#22, PHX) | points+rebounds+assists | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALMJOHNSON14-15 | MJOHNSON (#14, DAL) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALMJOHNSON14-20 | MJOHNSON (#14, DAL) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALMJOHNSON14-25 | MJOHNSON (#14, DAL) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALMJOHNSON14-30 | MJOHNSON (#14, DAL) | points+rebounds+assists | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXRDUNN0-10 | RDUNN (#0, PHX) | points+rebounds+assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-PHXRDUNN0-15 | RDUNN (#0, PHX) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALSALDAMA34-10 | SALDAMA (#34, DAL) | points+rebounds+assists | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALSALDAMA34-15 | SALDAMA (#34, DAL) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALSALDAMA34-20 | SALDAMA (#34, DAL) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALSALDAMA34-25 | SALDAMA (#34, DAL) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALZRISACHER10-15 | ZRISACHER (#10, DAL) | points+rebounds+assists | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALZRISACHER10-20 | ZRISACHER (#10, DAL) | points+rebounds+assists | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPRA-26DEC26PHXDAL-DALZRISACHER10-25 | ZRISACHER (#10, DAL) | points+rebounds+assists | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCFLAGG32-20 | CFLAGG (#32, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCFLAGG32-25 | CFLAGG (#32, DAL) | points | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCFLAGG32-30 | CFLAGG (#32, DAL) | points | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCFLAGG32-35 | CFLAGG (#32, DAL) | points | 35+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCFLAGG32-40 | CFLAGG (#32, DAL) | points | 40+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCMARTIN16-5 | CMARTIN (#16, DAL) | points | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCMARTIN16-10 | CMARTIN (#16, DAL) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCMARTIN16-15 | CMARTIN (#16, DAL) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALCMARTIN16-20 | CMARTIN (#16, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-20 | DBOOKER (#15, PHX) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-25 | DBOOKER (#15, PHX) | points | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-30 | DBOOKER (#15, PHX) | points | 30+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-35 | DBOOKER (#15, PHX) | points | 35+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDBOOKER15-40 | DBOOKER (#15, PHX) | points | 40+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALDGAFFORD21-10 | DGAFFORD (#21, DAL) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALDGAFFORD21-15 | DGAFFORD (#21, DAL) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALDGAFFORD21-20 | DGAFFORD (#21, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDMURRAY5-10 | DMURRAY (#5, PHX) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDMURRAY5-15 | DMURRAY (#5, PHX) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDMURRAY5-20 | DMURRAY (#5, PHX) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXDMURRAY5-25 | DMURRAY (#5, PHX) | points | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXJGOODWIN23-5 | JGOODWIN (#23, PHX) | points | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXJGOODWIN23-10 | JGOODWIN (#23, PHX) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXJGOODWIN23-15 | JGOODWIN (#23, PHX) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-5 | KMALUACH (#10, PHX) | points | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-10 | KMALUACH (#10, PHX) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXKMALUACH10-15 | KMALUACH (#10, PHX) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-10 | MBRIDGES (#22, PHX) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-15 | MBRIDGES (#22, PHX) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-20 | MBRIDGES (#22, PHX) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXMBRIDGES22-25 | MBRIDGES (#22, PHX) | points | 25+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALMJOHNSON14-10 | MJOHNSON (#14, DAL) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALMJOHNSON14-15 | MJOHNSON (#14, DAL) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALMJOHNSON14-20 | MJOHNSON (#14, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXRDUNN0-5 | RDUNN (#0, PHX) | points | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-PHXRDUNN0-10 | RDUNN (#0, PHX) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALSALDAMA34-5 | SALDAMA (#34, DAL) | points | 5+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALSALDAMA34-10 | SALDAMA (#34, DAL) | points | 10+ | $0.62 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALSALDAMA34-15 | SALDAMA (#34, DAL) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALSALDAMA34-20 | SALDAMA (#34, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALZRISACHER10-10 | ZRISACHER (#10, DAL) | points | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALZRISACHER10-15 | ZRISACHER (#10, DAL) | points | 15+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAPTS-26DEC26PHXDAL-DALZRISACHER10-20 | ZRISACHER (#10, DAL) | points | 20+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCFLAGG32-4 | CFLAGG (#32, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCFLAGG32-6 | CFLAGG (#32, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCFLAGG32-8 | CFLAGG (#32, DAL) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCFLAGG32-10 | CFLAGG (#32, DAL) | rebounds | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCFLAGG32-12 | CFLAGG (#32, DAL) | rebounds | 12+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCMARTIN16-2 | CMARTIN (#16, DAL) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCMARTIN16-4 | CMARTIN (#16, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCMARTIN16-6 | CMARTIN (#16, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALCMARTIN16-8 | CMARTIN (#16, DAL) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDBOOKER15-2 | DBOOKER (#15, PHX) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDBOOKER15-4 | DBOOKER (#15, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDBOOKER15-6 | DBOOKER (#15, PHX) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDBOOKER15-8 | DBOOKER (#15, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALDGAFFORD21-4 | DGAFFORD (#21, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALDGAFFORD21-6 | DGAFFORD (#21, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALDGAFFORD21-8 | DGAFFORD (#21, DAL) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALDGAFFORD21-10 | DGAFFORD (#21, DAL) | rebounds | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALDGAFFORD21-12 | DGAFFORD (#21, DAL) | rebounds | 12+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDMURRAY5-2 | DMURRAY (#5, PHX) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDMURRAY5-4 | DMURRAY (#5, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDMURRAY5-6 | DMURRAY (#5, PHX) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXDMURRAY5-8 | DMURRAY (#5, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXJGOODWIN23-2 | JGOODWIN (#23, PHX) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXJGOODWIN23-4 | JGOODWIN (#23, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXJGOODWIN23-6 | JGOODWIN (#23, PHX) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXJGOODWIN23-8 | JGOODWIN (#23, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXKMALUACH10-4 | KMALUACH (#10, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXKMALUACH10-6 | KMALUACH (#10, PHX) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXKMALUACH10-8 | KMALUACH (#10, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXKMALUACH10-10 | KMALUACH (#10, PHX) | rebounds | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXKMALUACH10-12 | KMALUACH (#10, PHX) | rebounds | 12+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXMBRIDGES22-2 | MBRIDGES (#22, PHX) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXMBRIDGES22-4 | MBRIDGES (#22, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXMBRIDGES22-6 | MBRIDGES (#22, PHX) | rebounds | 6+ | $0.05 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXMBRIDGES22-8 | MBRIDGES (#22, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-4 | MJOHNSON (#14, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-6 | MJOHNSON (#14, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-8 | MJOHNSON (#14, DAL) | rebounds | 8+ | $0.41 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-10 | MJOHNSON (#14, DAL) | rebounds | 10+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALMJOHNSON14-12 | MJOHNSON (#14, DAL) | rebounds | 12+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXRDUNN0-2 | RDUNN (#0, PHX) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXRDUNN0-4 | RDUNN (#0, PHX) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXRDUNN0-6 | RDUNN (#0, PHX) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-PHXRDUNN0-8 | RDUNN (#0, PHX) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALSALDAMA34-2 | SALDAMA (#34, DAL) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALSALDAMA34-4 | SALDAMA (#34, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALSALDAMA34-6 | SALDAMA (#34, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALSALDAMA34-8 | SALDAMA (#34, DAL) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALZRISACHER10-2 | ZRISACHER (#10, DAL) | rebounds | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALZRISACHER10-4 | ZRISACHER (#10, DAL) | rebounds | 4+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALZRISACHER10-6 | ZRISACHER (#10, DAL) | rebounds | 6+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBAREB-26DEC26PHXDAL-DALZRISACHER10-8 | ZRISACHER (#10, DAL) | rebounds | 8+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCFLAGG32-1 | CFLAGG (#32, DAL) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCFLAGG32-2 | CFLAGG (#32, DAL) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCFLAGG32-3 | CFLAGG (#32, DAL) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCMARTIN16-1 | CMARTIN (#16, DAL) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCMARTIN16-2 | CMARTIN (#16, DAL) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALCMARTIN16-3 | CMARTIN (#16, DAL) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXDBOOKER15-1 | DBOOKER (#15, PHX) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXDBOOKER15-2 | DBOOKER (#15, PHX) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALDGAFFORD21-1 | DGAFFORD (#21, DAL) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALDGAFFORD21-2 | DGAFFORD (#21, DAL) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALDGAFFORD21-3 | DGAFFORD (#21, DAL) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXDMURRAY5-1 | DMURRAY (#5, PHX) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXDMURRAY5-2 | DMURRAY (#5, PHX) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXDMURRAY5-3 | DMURRAY (#5, PHX) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXJGOODWIN23-1 | JGOODWIN (#23, PHX) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXJGOODWIN23-2 | JGOODWIN (#23, PHX) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXJGOODWIN23-3 | JGOODWIN (#23, PHX) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXMBRIDGES22-1 | MBRIDGES (#22, PHX) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXMBRIDGES22-2 | MBRIDGES (#22, PHX) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXMBRIDGES22-3 | MBRIDGES (#22, PHX) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALMJOHNSON14-1 | MJOHNSON (#14, DAL) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALMJOHNSON14-2 | MJOHNSON (#14, DAL) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALMJOHNSON14-3 | MJOHNSON (#14, DAL) | steals | 3+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXRDUNN0-1 | RDUNN (#0, PHX) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-PHXRDUNN0-2 | RDUNN (#0, PHX) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALZRISACHER10-1 | ZRISACHER (#10, DAL) | steals | 1+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALZRISACHER10-2 | ZRISACHER (#10, DAL) | steals | 2+ | $0.00 |
| PHX@DAL 2026-12-26 | KXNBASTL-26DEC26PHXDAL-DALZRISACHER10-3 | ZRISACHER (#10, DAL) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLABLACK0-1 | ABLACK (#0, ORL) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLABLACK0-2 | ABLACK (#0, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLABLACK0-3 | ABLACK (#0, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLABLACK0-4 | ABLACK (#0, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLABLACK0-5 | ABLACK (#0, ORL) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORAGRAVES22-1 | AGRAVES (#22, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORAGRAVES22-2 | AGRAVES (#22, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORAGRAVES22-3 | AGRAVES (#22, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORAGRAVES22-4 | AGRAVES (#22, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORAGRAVES22-5 | AGRAVES (#22, TOR) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORCMURRAYBOYLES30-1 | CMURRAYBOYLES (#30, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORCMURRAYBOYLES30-2 | CMURRAYBOYLES (#30, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORCMURRAYBOYLES30-3 | CMURRAYBOYLES (#30, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORCMURRAYBOYLES30-4 | CMURRAYBOYLES (#30, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLDBANE3-2 | DBANE (#3, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLDBANE3-3 | DBANE (#3, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLDBANE3-4 | DBANE (#3, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLDBANE3-5 | DBANE (#3, ORL) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLDBANE3-6 | DBANE (#3, ORL) | threes | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-1 | IQUICKLEY (#5, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-2 | IQUICKLEY (#5, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-3 | IQUICKLEY (#5, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-4 | IQUICKLEY (#5, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-5 | IQUICKLEY (#5, TOR) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORIQUICKLEY5-6 | IQUICKLEY (#5, TOR) | threes | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJSHEAD1-1 | JSHEAD (#1, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJSHEAD1-2 | JSHEAD (#1, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJSHEAD1-3 | JSHEAD (#1, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJSHEAD1-4 | JSHEAD (#1, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJSHEAD1-5 | JSHEAD (#1, TOR) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLJSUGGS4-1 | JSUGGS (#4, ORL) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLJSUGGS4-2 | JSUGGS (#4, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLJSUGGS4-3 | JSUGGS (#4, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLJSUGGS4-4 | JSUGGS (#4, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLJSUGGS4-5 | JSUGGS (#4, ORL) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJWALTER14-1 | JWALTER (#14, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJWALTER14-2 | JWALTER (#14, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJWALTER14-3 | JWALTER (#14, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJWALTER14-4 | JWALTER (#14, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORJWALTER14-5 | JWALTER (#14, TOR) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLKPORTER7-1 | KPORTER (#7, ORL) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLKPORTER7-2 | KPORTER (#7, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLKPORTER7-3 | KPORTER (#7, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLKPORTER7-4 | KPORTER (#7, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORRBARRETT9-1 | RBARRETT (#9, TOR) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORRBARRETT9-2 | RBARRETT (#9, TOR) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORRBARRETT9-3 | RBARRETT (#9, TOR) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORRBARRETT9-4 | RBARRETT (#9, TOR) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-TORRBARRETT9-5 | RBARRETT (#9, TOR) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLTDASILVA23-1 | TDASILVA (#23, ORL) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLTDASILVA23-2 | TDASILVA (#23, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLTDASILVA23-3 | TDASILVA (#23, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLTDASILVA23-4 | TDASILVA (#23, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLTDASILVA23-5 | TDASILVA (#23, ORL) | threes | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLWCARTER34-1 | WCARTER (#34, ORL) | threes | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLWCARTER34-2 | WCARTER (#34, ORL) | threes | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLWCARTER34-3 | WCARTER (#34, ORL) | threes | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBA3PT-26DEC26TORORL-ORLWCARTER34-4 | WCARTER (#34, ORL) | threes | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLABLACK0-2 | ABLACK (#0, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLABLACK0-4 | ABLACK (#0, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLABLACK0-6 | ABLACK (#0, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLABLACK0-8 | ABLACK (#0, ORL) | assists | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORAGRAVES22-2 | AGRAVES (#22, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORAGRAVES22-4 | AGRAVES (#22, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORAGRAVES22-6 | AGRAVES (#22, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORCMURRAYBOYLES30-2 | CMURRAYBOYLES (#30, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORCMURRAYBOYLES30-4 | CMURRAYBOYLES (#30, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORCMURRAYBOYLES30-6 | CMURRAYBOYLES (#30, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLDBANE3-2 | DBANE (#3, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLDBANE3-4 | DBANE (#3, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLDBANE3-6 | DBANE (#3, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORIQUICKLEY5-2 | IQUICKLEY (#5, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORIQUICKLEY5-4 | IQUICKLEY (#5, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORIQUICKLEY5-6 | IQUICKLEY (#5, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORIQUICKLEY5-8 | IQUICKLEY (#5, TOR) | assists | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORIQUICKLEY5-10 | IQUICKLEY (#5, TOR) | assists | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJSHEAD1-2 | JSHEAD (#1, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJSHEAD1-4 | JSHEAD (#1, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJSHEAD1-6 | JSHEAD (#1, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJSHEAD1-8 | JSHEAD (#1, TOR) | assists | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLJSUGGS4-2 | JSUGGS (#4, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLJSUGGS4-4 | JSUGGS (#4, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLJSUGGS4-6 | JSUGGS (#4, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLJSUGGS4-8 | JSUGGS (#4, ORL) | assists | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJWALTER14-2 | JWALTER (#14, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJWALTER14-4 | JWALTER (#14, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORJWALTER14-6 | JWALTER (#14, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLKPORTER7-2 | KPORTER (#7, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLKPORTER7-4 | KPORTER (#7, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLKPORTER7-6 | KPORTER (#7, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLNVUCEVIC9-2 | NVUCEVIC (#9, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLNVUCEVIC9-4 | NVUCEVIC (#9, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLNVUCEVIC9-6 | NVUCEVIC (#9, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORRBARRETT9-2 | RBARRETT (#9, TOR) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORRBARRETT9-4 | RBARRETT (#9, TOR) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORRBARRETT9-6 | RBARRETT (#9, TOR) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-TORRBARRETT9-8 | RBARRETT (#9, TOR) | assists | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLTDASILVA23-2 | TDASILVA (#23, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLTDASILVA23-4 | TDASILVA (#23, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLTDASILVA23-6 | TDASILVA (#23, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLWCARTER34-2 | WCARTER (#34, ORL) | assists | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLWCARTER34-4 | WCARTER (#34, ORL) | assists | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAAST-26DEC26TORORL-ORLWCARTER34-6 | WCARTER (#34, ORL) | assists | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-ORLABLACK0-1 | ABLACK (#0, ORL) | blocks | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-ORLABLACK0-2 | ABLACK (#0, ORL) | blocks | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-TORCMURRAYBOYLES30-1 | CMURRAYBOYLES (#30, TOR) | blocks | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-TORCMURRAYBOYLES30-2 | CMURRAYBOYLES (#30, TOR) | blocks | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-TORCMURRAYBOYLES30-3 | CMURRAYBOYLES (#30, TOR) | blocks | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-ORLWCARTER34-1 | WCARTER (#34, ORL) | blocks | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBABLK-26DEC26TORORL-ORLWCARTER34-2 | WCARTER (#34, ORL) | blocks | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLABLACK0-15 | ABLACK (#0, ORL) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLABLACK0-20 | ABLACK (#0, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLABLACK0-25 | ABLACK (#0, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORCMURRAYBOYLES30-20 | CMURRAYBOYLES (#30, TOR) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORCMURRAYBOYLES30-25 | CMURRAYBOYLES (#30, TOR) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORCMURRAYBOYLES30-30 | CMURRAYBOYLES (#30, TOR) | points+rebounds+assists | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLDBANE3-20 | DBANE (#3, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLDBANE3-25 | DBANE (#3, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLDBANE3-30 | DBANE (#3, ORL) | points+rebounds+assists | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLDBANE3-35 | DBANE (#3, ORL) | points+rebounds+assists | 35+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORIQUICKLEY5-25 | IQUICKLEY (#5, TOR) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORIQUICKLEY5-30 | IQUICKLEY (#5, TOR) | points+rebounds+assists | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORIQUICKLEY5-35 | IQUICKLEY (#5, TOR) | points+rebounds+assists | 35+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORJSHEAD1-15 | JSHEAD (#1, TOR) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORJSHEAD1-20 | JSHEAD (#1, TOR) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORJSHEAD1-25 | JSHEAD (#1, TOR) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLJSUGGS4-25 | JSUGGS (#4, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLJSUGGS4-30 | JSUGGS (#4, ORL) | points+rebounds+assists | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLJSUGGS4-35 | JSUGGS (#4, ORL) | points+rebounds+assists | 35+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLKPORTER7-10 | KPORTER (#7, ORL) | points+rebounds+assists | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLKPORTER7-15 | KPORTER (#7, ORL) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLKPORTER7-20 | KPORTER (#7, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLNVUCEVIC9-15 | NVUCEVIC (#9, ORL) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLNVUCEVIC9-20 | NVUCEVIC (#9, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLNVUCEVIC9-25 | NVUCEVIC (#9, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORRBARRETT9-25 | RBARRETT (#9, TOR) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORRBARRETT9-30 | RBARRETT (#9, TOR) | points+rebounds+assists | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-TORRBARRETT9-35 | RBARRETT (#9, TOR) | points+rebounds+assists | 35+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLTDASILVA23-15 | TDASILVA (#23, ORL) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLTDASILVA23-20 | TDASILVA (#23, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLTDASILVA23-25 | TDASILVA (#23, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLWCARTER34-15 | WCARTER (#34, ORL) | points+rebounds+assists | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLWCARTER34-20 | WCARTER (#34, ORL) | points+rebounds+assists | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPRA-26DEC26TORORL-ORLWCARTER34-25 | WCARTER (#34, ORL) | points+rebounds+assists | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLABLACK0-10 | ABLACK (#0, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLABLACK0-15 | ABLACK (#0, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLABLACK0-20 | ABLACK (#0, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLABLACK0-25 | ABLACK (#0, ORL) | points | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORAGRAVES22-5 | AGRAVES (#22, TOR) | points | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORAGRAVES22-10 | AGRAVES (#22, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORAGRAVES22-15 | AGRAVES (#22, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORCMURRAYBOYLES30-10 | CMURRAYBOYLES (#30, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORCMURRAYBOYLES30-15 | CMURRAYBOYLES (#30, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORCMURRAYBOYLES30-20 | CMURRAYBOYLES (#30, TOR) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLDBANE3-10 | DBANE (#3, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLDBANE3-15 | DBANE (#3, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLDBANE3-20 | DBANE (#3, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLDBANE3-25 | DBANE (#3, ORL) | points | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLDBANE3-30 | DBANE (#3, ORL) | points | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORIQUICKLEY5-10 | IQUICKLEY (#5, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORIQUICKLEY5-15 | IQUICKLEY (#5, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORIQUICKLEY5-20 | IQUICKLEY (#5, TOR) | points | 20+ | $0.60 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORIQUICKLEY5-25 | IQUICKLEY (#5, TOR) | points | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORIQUICKLEY5-30 | IQUICKLEY (#5, TOR) | points | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJSHEAD1-5 | JSHEAD (#1, TOR) | points | 5+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJSHEAD1-10 | JSHEAD (#1, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJSHEAD1-15 | JSHEAD (#1, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJSHEAD1-20 | JSHEAD (#1, TOR) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLJSUGGS4-10 | JSUGGS (#4, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLJSUGGS4-15 | JSUGGS (#4, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLJSUGGS4-20 | JSUGGS (#4, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLJSUGGS4-25 | JSUGGS (#4, ORL) | points | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJWALTER14-10 | JWALTER (#14, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJWALTER14-15 | JWALTER (#14, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORJWALTER14-20 | JWALTER (#14, TOR) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLKPORTER7-10 | KPORTER (#7, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLKPORTER7-15 | KPORTER (#7, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLKPORTER7-20 | KPORTER (#7, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLNVUCEVIC9-10 | NVUCEVIC (#9, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLNVUCEVIC9-15 | NVUCEVIC (#9, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLNVUCEVIC9-20 | NVUCEVIC (#9, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORRBARRETT9-10 | RBARRETT (#9, TOR) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORRBARRETT9-15 | RBARRETT (#9, TOR) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORRBARRETT9-20 | RBARRETT (#9, TOR) | points | 20+ | $0.01 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORRBARRETT9-25 | RBARRETT (#9, TOR) | points | 25+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-TORRBARRETT9-30 | RBARRETT (#9, TOR) | points | 30+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLTDASILVA23-10 | TDASILVA (#23, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLTDASILVA23-15 | TDASILVA (#23, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLTDASILVA23-20 | TDASILVA (#23, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLWCARTER34-10 | WCARTER (#34, ORL) | points | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLWCARTER34-15 | WCARTER (#34, ORL) | points | 15+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAPTS-26DEC26TORORL-ORLWCARTER34-20 | WCARTER (#34, ORL) | points | 20+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLABLACK0-2 | ABLACK (#0, ORL) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLABLACK0-4 | ABLACK (#0, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLABLACK0-6 | ABLACK (#0, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLABLACK0-8 | ABLACK (#0, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORAGRAVES22-2 | AGRAVES (#22, TOR) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORAGRAVES22-4 | AGRAVES (#22, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORAGRAVES22-6 | AGRAVES (#22, TOR) | rebounds | 6+ | $0.37 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORAGRAVES22-8 | AGRAVES (#22, TOR) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORCMURRAYBOYLES30-4 | CMURRAYBOYLES (#30, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORCMURRAYBOYLES30-6 | CMURRAYBOYLES (#30, TOR) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORCMURRAYBOYLES30-8 | CMURRAYBOYLES (#30, TOR) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORCMURRAYBOYLES30-10 | CMURRAYBOYLES (#30, TOR) | rebounds | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLDBANE3-2 | DBANE (#3, ORL) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLDBANE3-4 | DBANE (#3, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLDBANE3-6 | DBANE (#3, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLDBANE3-8 | DBANE (#3, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORIQUICKLEY5-2 | IQUICKLEY (#5, TOR) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORIQUICKLEY5-4 | IQUICKLEY (#5, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORIQUICKLEY5-6 | IQUICKLEY (#5, TOR) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORIQUICKLEY5-8 | IQUICKLEY (#5, TOR) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJSHEAD1-2 | JSHEAD (#1, TOR) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJSHEAD1-4 | JSHEAD (#1, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJSHEAD1-6 | JSHEAD (#1, TOR) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLJSUGGS4-2 | JSUGGS (#4, ORL) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLJSUGGS4-4 | JSUGGS (#4, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLJSUGGS4-6 | JSUGGS (#4, ORL) | rebounds | 6+ | $0.36 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLJSUGGS4-8 | JSUGGS (#4, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJWALTER14-2 | JWALTER (#14, TOR) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJWALTER14-4 | JWALTER (#14, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJWALTER14-6 | JWALTER (#14, TOR) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORJWALTER14-8 | JWALTER (#14, TOR) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLKPORTER7-2 | KPORTER (#7, ORL) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLKPORTER7-4 | KPORTER (#7, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLKPORTER7-6 | KPORTER (#7, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLKPORTER7-8 | KPORTER (#7, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLNVUCEVIC9-4 | NVUCEVIC (#9, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLNVUCEVIC9-6 | NVUCEVIC (#9, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLNVUCEVIC9-8 | NVUCEVIC (#9, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLNVUCEVIC9-10 | NVUCEVIC (#9, ORL) | rebounds | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLNVUCEVIC9-12 | NVUCEVIC (#9, ORL) | rebounds | 12+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORRBARRETT9-2 | RBARRETT (#9, TOR) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORRBARRETT9-4 | RBARRETT (#9, TOR) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORRBARRETT9-6 | RBARRETT (#9, TOR) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-TORRBARRETT9-8 | RBARRETT (#9, TOR) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLTDASILVA23-2 | TDASILVA (#23, ORL) | rebounds | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLTDASILVA23-4 | TDASILVA (#23, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLTDASILVA23-6 | TDASILVA (#23, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLTDASILVA23-8 | TDASILVA (#23, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLWCARTER34-4 | WCARTER (#34, ORL) | rebounds | 4+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLWCARTER34-6 | WCARTER (#34, ORL) | rebounds | 6+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLWCARTER34-8 | WCARTER (#34, ORL) | rebounds | 8+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLWCARTER34-10 | WCARTER (#34, ORL) | rebounds | 10+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBAREB-26DEC26TORORL-ORLWCARTER34-12 | WCARTER (#34, ORL) | rebounds | 12+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLABLACK0-1 | ABLACK (#0, ORL) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLABLACK0-2 | ABLACK (#0, ORL) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLABLACK0-3 | ABLACK (#0, ORL) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORAGRAVES22-1 | AGRAVES (#22, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORAGRAVES22-2 | AGRAVES (#22, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORCMURRAYBOYLES30-1 | CMURRAYBOYLES (#30, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORCMURRAYBOYLES30-2 | CMURRAYBOYLES (#30, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORCMURRAYBOYLES30-3 | CMURRAYBOYLES (#30, TOR) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLDBANE3-1 | DBANE (#3, ORL) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLDBANE3-2 | DBANE (#3, ORL) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORIQUICKLEY5-1 | IQUICKLEY (#5, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORIQUICKLEY5-2 | IQUICKLEY (#5, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJSHEAD1-1 | JSHEAD (#1, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJSHEAD1-2 | JSHEAD (#1, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJSHEAD1-3 | JSHEAD (#1, TOR) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLJSUGGS4-1 | JSUGGS (#4, ORL) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLJSUGGS4-2 | JSUGGS (#4, ORL) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLJSUGGS4-3 | JSUGGS (#4, ORL) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJWALTER14-1 | JWALTER (#14, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJWALTER14-2 | JWALTER (#14, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORJWALTER14-3 | JWALTER (#14, TOR) | steals | 3+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLKPORTER7-1 | KPORTER (#7, ORL) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLKPORTER7-2 | KPORTER (#7, ORL) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORRBARRETT9-1 | RBARRETT (#9, TOR) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-TORRBARRETT9-2 | RBARRETT (#9, TOR) | steals | 2+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLTDASILVA23-1 | TDASILVA (#23, ORL) | steals | 1+ | $0.00 |
| TOR@ORL 2026-12-26 | KXNBASTL-26DEC26TORORL-ORLTDASILVA23-2 | TDASILVA (#23, ORL) | steals | 2+ | $0.00 |

## 8. Weather markets — forecasts, revisions, actuals
- `KXHIGHNY-26DEC27-T53` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC27-T46` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.16, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC26-T51` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC26-T44` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.1, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC27-T49` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC27-T42` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.02, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T48` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0912, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T41` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.8413, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC27-T78` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC27-T71` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.14, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T74` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.3694, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T67` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9772, market 0.15, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC27-T68` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9902, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC27-T61` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 1.0, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T78` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T71` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.19, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC27-T54` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.11, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC27-T47` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T51` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.5, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T44` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9902, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC27-T53` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC27-T46` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.06, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC26-T51` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC26-T44` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC27-T83` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0912, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC27-T76` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.8413, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC26-T80` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.3694, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC26-T73` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9772, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 5, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- Settlement caution: settle only from the source named in live market rules (currently The Weather Company); NWS CLI station values are cross-checks.

## 9. Price as a function of time — jumps >= $0.10 and news attribution
- _No >=$0.10 jumps detected in tracked ticks this cycle._

## 10. Lessons learned
- Paper/mock fills do not validate executable liquidity (G05) or fees; promote paper-positive strategies only after demo-API fills confirm prices.
- Estimator disagreement predicts variance better than either estimator: contested events get minimum size or no trade.
- Pre-tip ledger hashes + frozen pre-registrations make post-hoc rationalisation detectable; keep both immutable.

## 11. Limitations (summary — full log in docs/LIMITATIONS_AND_FLAGGED_REVIEW.md)
- Sandbox egress (github/pypi only) blocks live Kalshi/NBA calls locally; GitHub Actions with secrets performs live collection and the read-only auth check.
- Bundled sample fixtures validate code paths end-to-end but are NOT official data; the BET dashboard surface stays empty on sample data.

## 12. Open questions to answer next (ranked by expected performance impact)
1. Does the blended model beat the Kalshi closing line out-of-sample (log-loss)? If not, which estimator/input is dragging?
2. What is ROI net of Kalshi fees (~2c/contract at standard rates) — gross ROI in this report overstates edge by roughly that amount per contract?
3. How much of the edge is closing-line value (price at entry vs close) vs final outcome luck? (Requires recording closing prices per event.)
4. Are 9-of-10 prop clearers persistent skill or hot-streak noise? Test: next-10 hit rate of 9-of-10 cohorts out-of-sample.
5. Does measured rho for parlays stay stable across weeks, or does the naive product beat copula pricing net of leg correlation spikes in blowouts?
6. For weather: what is the median minutes between a >=2F forecast revision and the contract repricing >=$0.05? (Needs revision-stamped forecast feed.)
7. For >=$0.10 jumps: what share are news-explained within 15 minutes (links attached) vs unexplained/overreaction?
8. Which gates block eventual winners most often? (GateHealth table below; tune thresholds only via new pre-registration versions.)
9. Injury handling: does the minutes-redistribution model over/understate teammate prop moves when a star is Out (compare projected vs actual usage)?
10. Rest/travel: is the 1.8pt back-to-back penalty calibrated per league, or should NBA/NCAAM differ?
11. Luck band: are strategies refusing to lean on |z|>2 teams losing value on genuinely strong teams mid-season?
12. Sample sizes per league (NFL/NCAAF props history is thin): minimum n before each strategy's thresholds can be trusted?
13. Correlation between simultaneous positions (same game/team exposure): is the 4%-of-bankroll exposure cap binding in practice?
14. Demo-vs-live behaviour: do Kalshi demo books have enough volume for G05 liquidity to pass honestly, or is paper trading inflating fill assumptions?
15. No settled trades yet in this journal: which upcoming events will provide the first settlement-grade evidence, and are their pre-tip ledger hashes published?

_Report content hash (sha256-16): b0f294c580d1b519_
