# file-uid: e317c98cda387feb (over content excluding this line; see FILE_IDENTIFIERS.json)
# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: `2026-12-25T21:26:23Z`
- Provenance: `{"bytes": 44100, "http_status": 200, "retrieved_at": "2026-12-25T21:26:23Z", "sha256": "9d4c82a00a8cdbf7de1ecaa7151483654fdbb038c0203ed6f9f3b460fa6c1459", "source_class": "BUNDLED_SAMPLE_NOT_OFFICIAL", "source_url": "repository:/home/runner/work/SaveHumanity/SaveHumanity/data/fixtures/sample_slate.json", "warning": "Bundled sample for offline code-path verification only. Values are illustrative, NOT official statistics. Live runs in GitHub Actions replace this with fetched official data."}`
- Ledger: `{"entries": 18, "message": "chain intact: 18 entries", "valid": true}`
- Mode note: trades are labelled PAPER / DEMO_API / MOCK in every row. Paper fills assume the quoted price; they are not evidence of executable edge.

## 1. Executive summary
- Decisions recorded: 9 (5 placed, 4 rejected/considered).
- Settled trades: 0; total realised PnL (gross of fees): $0.00.
- Walk-forward backtest: n=54, model log-loss 0.701, market log-loss 0.6598, beats market: False, gross ROI 0.0481.

## 2. Strategy scorecard (self-improvement input)
_No rows._

### Suggestions generated this cycle (see docs/SUGGESTIONS_AND_CHANGES.md)
- **SUG-2026-12-25-OOS** [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.

## 3. Ranking — best performing event types
_No rows._

## 4. Ranking — best placed trades (settled)
_No rows._

## 5. Every trade & opportunity — reasoning (entries, exits, rejections)
### Decision #1 — NBA|2026-12-26|BOS@NYK [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE`
- Selection: Boston Sample (NO) | Model prob: 0.5245 | Market price (USD): 0.53 | Edge: -0.0055 | EV/contract: -0.0055
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.449 B=0.513 disagreement=0.064 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.513; market-anchored blended=0.475; side price $0.53; edge -0.005. no positive edge / invalid inputs — zero size Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 6.13 pts PINNED to measured home-win rate 0.675 (n=40). NOT PLACED: gates <75% or no positive edge
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.005453 | 0.04 | edge -0.005 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.064171 | 0.12 | estimator disagreement 0.064 vs max 0.120 |
| G03_SAMPLE | PASS | 31 | 15 | sample 31 vs floor 15 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.03, 'volume': 4200} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03 volume=4200 |
| G06_INJURY | FAIL | 0.41 | 0.35 | injury uncertainty 0.41 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | PASS | 1.178 | |z| <= 2.0 | max |luck z| 1.18 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #2 — NBA|2026-12-26|BOS@NYK|Guard Alpha|points>24.5 [PLACED_PAPER]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE`
- Selection: Guard Alpha OVER 24.5 points | Model prob: 0.9028 | Market price (USD): 0.58 | Edge: 0.3228 | EV/contract: 0.3228
- Gates: 9/10 passed (0.9); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 3.0 units, 51.0 contracts, unit $10.0
- Reasoning: Prop projection mean=27.7 sd=2.5 P(over)=0.903 (MC 0.905); empirical 9/10 flag=True (hit rate 100%); market $0.58; edge +0.323. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 76.8% -> half-Kelly x confidence x1.0 (HIGH) = 38.42 raw units -> capped/rounded 3.00 units = 51 contracts at $0.58 Gates 9/10: 9/10 gates passed (90%); required >=75% with no hard fail — ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.322765 | 0.05 | edge +0.323 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.002235 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 4200} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=4200 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | PASS | 1.178 | |z| <= 2.0 | max |luck z| 1.18 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #3 — NBA|2026-12-26|BOS@NYK|Forward Gamma|rebounds>8.5 [PLACED_PAPER]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE`
- Selection: Forward Gamma OVER 8.5 rebounds | Model prob: 0.8117 | Market price (USD): 0.61 | Edge: 0.2017 | EV/contract: 0.2017
- Gates: 9/10 passed (0.9); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 3.0 units, 49.0 contracts, unit $10.0
- Reasoning: Prop projection mean=9.7 sd=1.4 P(over)=0.812 (MC 0.812); empirical 9/10 flag=True (hit rate 90%); market $0.61; edge +0.202. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 51.7% -> half-Kelly x confidence x1.0 (HIGH) = 25.86 raw units -> capped/rounded 3.00 units = 49 contracts at $0.61 Gates 9/10: 9/10 gates passed (90%); required >=75% with no hard fail — ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.201738 | 0.05 | edge +0.202 vs floor +0.050 |
| G02_AGREEMENT | PASS | 1.2e-05 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 4200} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=4200 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | PASS | 1.178 | |z| <= 2.0 | max |luck z| 1.18 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #4 — NBA|2026-12-26|BOS@NYK|Wing Beta|points>18.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE`
- Selection: Wing Beta OVER 18.5 points | Model prob: 0.0045 | Market price (USD): 0.55 | Edge: -0.5455 | EV/contract: -0.5455
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=11.6 sd=2.7 P(over)=0.005 (MC 0.003); empirical 9/10 flag=False (hit rate 80%); market $0.55; edge -0.545. no positive edge / invalid inputs — zero size Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.545458 | 0.05 | edge -0.545 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001792 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 4200} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=4200 |
| G06_INJURY | FAIL | 0.41 | 0.25 | injury uncertainty 0.41 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | PASS | 1.178 | |z| <= 2.0 | max |luck z| 1.18 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #5 — NBA|2026-12-26|DAL@LAL [PLACED_PAPER]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE2`
- Selection: Los Angeles Sample (YES) | Model prob: 0.7264 | Market price (USD): 0.62 | Edge: 0.1064 | EV/contract: 0.1064
- Gates: 8/10 passed (0.8); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 3.0 units, 48.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.827 B=0.852 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.817; market-anchored blended=0.726; side price $0.62; edge +0.106. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 28.0% -> half-Kelly x confidence x0.28 (HIGH) = 3.92 raw units -> capped/rounded 3.00 units = 48 contracts at $0.62 Gate verdict: 8/10 gates passed (80%); required >=75% with no hard fail — ALLOWED. Home edge 6.13 pts PINNED to measured home-win rate 0.675 (n=40).
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.10642 | 0.04 | edge +0.106 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025582 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 2800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=2800 |
| G06_INJURY | PASS | 0.05 | 0.35 | injury uncertainty 0.05 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | FAIL | 2.84 | |z| <= 2.0 | max |luck z| 2.84 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #6 — NBA|2026-12-26|DAL@LAL|Star Delta|points>28.5 [REJECTED]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE2`
- Selection: Star Delta OVER 28.5 points | Model prob: 0.0 | Market price (USD): 0.6 | Edge: -0.6 | EV/contract: -0.6
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Prop projection mean=1.5 sd=2.6 P(over)=0.000 (MC 0.000); empirical 9/10 flag=False (hit rate 80%); market $0.60; edge -0.600. no positive edge / invalid inputs — zero size Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | -0.6 | 0.05 | edge -0.600 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.0 | 0.15 | estimator disagreement 0.000 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 2800} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=2800 |
| G06_INJURY | FAIL | 0.4 | 0.25 | injury uncertainty 0.40 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | FAIL | 2.84 | |z| <= 2.0 | max |luck z| 2.84 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #7 — NBA|2026-12-26|DAL@LAL|Guard Epsilon|points>21.5 [PLACED_PAPER]
- Strategy `STRAT-PROP-9OF10` | League/category: NBA/sports | Ticker: `KXN_MESSAGESAMPLE2`
- Selection: Guard Epsilon OVER 21.5 points | Model prob: 0.992 | Market price (USD): 0.57 | Edge: 0.422 | EV/contract: 0.422
- Gates: 8/10 passed (0.8); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 3.0 units, 52.0 contracts, unit $10.0
- Reasoning: Prop projection mean=25.9 sd=1.8 P(over)=0.992 (MC 0.994); empirical 9/10 flag=False (hit rate 80%); market $0.57; edge +0.422. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 98.1% -> half-Kelly x confidence x1.0 (HIGH) = 49.07 raw units -> capped/rounded 3.00 units = 52 contracts at $0.57 Gates 8/10: 8/10 gates passed (80%); required >=75% with no hard fail — ALLOWED.
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.421998 | 0.05 | edge +0.422 vs floor +0.050 |
| G02_AGREEMENT | PASS | 0.001502 | 0.15 | estimator disagreement 0.002 vs max 0.150 |
| G03_SAMPLE | PASS | 40 | 10 | sample 40 vs floor 10 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 2800} | {'max_spread': 0.08, 'min_volume': 20} | spread=0.04 volume=2800 |
| G06_INJURY | PASS | 0.0 | 0.25 | injury uncertainty 0.00 vs max 0.25 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | FAIL | 2.84 | |z| <= 2.0 | max |luck z| 2.84 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #8 — NFL|2026-12-27|KC@BUF-sample [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NFL/sports | Ticker: `KXNFLSAMPLE`
- Selection: Buffalo Sample (YES) | Model prob: 0.5576 | Market price (USD): 0.55 | Edge: 0.0076 | EV/contract: 0.0076
- Gates: 8/10 passed (0.8); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.569 B=0.563 disagreement=0.006 (HIGH_AGREEMENT); MonteCarlo home WP=0.557; market-anchored blended=0.558; side price $0.55; edge +0.008. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 1.7% -> half-Kelly x confidence x0.18 (HIGH) = 0.15 raw units -> capped/rounded 0.00 units = 0 contracts at $0.55 Gate verdict: 8/10 gates passed (80%); required >=75% with no hard fail — ALLOWED. Home edge 2.0 pts PINNED to measured home-win rate 0.5588 (n=34).
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.007617 | 0.04 | edge +0.008 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.005662 | 0.12 | estimator disagreement 0.006 vs max 0.120 |
| G03_SAMPLE | PASS | 15 | 15 | sample 15 vs floor 15 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.03, 'volume': 9500} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03 volume=9500 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | FAIL | 0.701 | < market 0.6598 | strategy OOS log-loss does NOT beat market |
| G08_LUCK_BAND | PASS | 0.367 | |z| <= 2.0 | max |luck z| 0.37 (refuse to lean on a team outside the noise band) |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #9 — KXHIGHNY-26DEC26-T55 [PLACED_PAPER]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T55`
- Selection: YES above 55F (KXHIGHNY) | Model prob: 0.8257 | Market price (USD): 0.44 | Edge: 0.3857 | EV/contract: 0.3857
- Gates: 8/10 passed (0.8); required >=75% with no hard fail. Hard failures: None
- Sizing (1-unit system): 3.0 units, 68.0 contracts, unit $10.0
- Reasoning: Forecast high 58F vs strike 55F (sd 3.2F) -> P(YES)=0.826; market $0.44; edge +0.386. Station/source must be confirmed in live market rules (CLINYC (Central Park) — VERIFY IN LIVE RULES). Gates 8/10: 8/10 gates passed (80%); required >=75% with no hard fail — ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 68.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 12.40 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.385749 | 0.06 | edge +0.386 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | PASS | {'fresh': True, 'provenance_ok': True} | {'fresh': True, 'provenance_ok': True} | inputs fresh and provenance-verified |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

## 6. Daily parlays (9-of-10 legs; measured-rho price vs naive product)
- Event `NBA|2026-12-26|BOS@NYK`: legs=2, naive fair 0.7328 vs measured-rho copula fair 0.7359 (rho=0.0, uplift x1.004). Legs: Guard Alpha > 24.5, Forward Gamma > 8.5
- Event `NBA|2026-12-26|DAL@LAL`: legs=0, naive fair None vs measured-rho copula fair None (rho=None, uplift xNone). Legs: 

## 7. Weather markets — forecasts, revisions, actuals
- `KXHIGHNY-26DEC26-T55` (KXHIGHNY, CLINYC (Central Park) — VERIFY IN LIVE RULES): model YES prob 0.8257, market 0.44, decision PLACED_PAPER. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- Settlement caution: settle only from the source named in live market rules (currently The Weather Company); NWS CLI station values are cross-checks.

## 8. Price as a function of time — jumps >= $0.10 and news attribution
- `SAMPLE-PRICE-SERIES-A` 2026-12-25T12:15:00Z -> 2026-12-25T12:20:00Z: $0.55 -> $0.67 (+0.12 USD in 300s). News: https://news.google.com/search?q=SAMPLE-PRICE-SERIES-A&hl=en-US&gl=US&ceid=US:en | GDELT: https://api.gdeltproject.org/api/v2/doc/doc?query=SAMPLE-PRICE-SERIES-A&mode=artlist&maxrecords=10&format=json&timespan=48h
- `SAMPLE-PRICE-SERIES-A` ticks=10 span=2700s corr(price,time)=0.8457 range=$0.18 maxDD=$0.04 velocity median=$0.004/min p95=$0.024/min.
- `KXHIGHNY-26DEC26-T55` ticks=8 span=2100s corr(price,time)=0.9534 range=$0.18 maxDD=$0.01 velocity median=$0.006/min p95=$0.01/min.

## 9. Lessons learned
- Paper/mock fills do not validate executable liquidity (G05) or fees; promote paper-positive strategies only after demo-API fills confirm prices.
- Estimator disagreement predicts variance better than either estimator: contested events get minimum size or no trade.
- Pre-tip ledger hashes + frozen pre-registrations make post-hoc rationalisation detectable; keep both immutable.

## 10. Limitations (summary — full log in docs/LIMITATIONS_AND_FLAGGED_REVIEW.md)
- Sandbox egress (github/pypi only) blocks live Kalshi/NBA calls locally; GitHub Actions with secrets performs live collection and the read-only auth check.
- Bundled sample fixtures validate code paths end-to-end but are NOT official data; the BET dashboard surface stays empty on sample data.

## 11. Open questions to answer next (ranked by expected performance impact)
1. URGENT: walk-forward model log-loss (0.701) is WORSE than market (0.6598). What specifically regresses? Calibration buckets below show where.
2. Does the blended model beat the Kalshi closing line out-of-sample (log-loss)? If not, which estimator/input is dragging?
3. What is ROI net of Kalshi fees (~2c/contract at standard rates) — gross ROI in this report overstates edge by roughly that amount per contract?
4. How much of the edge is closing-line value (price at entry vs close) vs final outcome luck? (Requires recording closing prices per event.)
5. Are 9-of-10 prop clearers persistent skill or hot-streak noise? Test: next-10 hit rate of 9-of-10 cohorts out-of-sample.
6. Does measured rho for parlays stay stable across weeks, or does the naive product beat copula pricing net of leg correlation spikes in blowouts?
7. For weather: what is the median minutes between a >=2F forecast revision and the contract repricing >=$0.05? (Needs revision-stamped forecast feed.)
8. For >=$0.10 jumps: what share are news-explained within 15 minutes (links attached) vs unexplained/overreaction?
9. Which gates block eventual winners most often? (GateHealth table below; tune thresholds only via new pre-registration versions.)
10. Injury handling: does the minutes-redistribution model over/understate teammate prop moves when a star is Out (compare projected vs actual usage)?
11. Rest/travel: is the 1.8pt back-to-back penalty calibrated per league, or should NBA/NCAAM differ?
12. Luck band: are strategies refusing to lean on |z|>2 teams losing value on genuinely strong teams mid-season?
13. Sample sizes per league (NFL/NCAAF props history is thin): minimum n before each strategy's thresholds can be trusted?
14. Correlation between simultaneous positions (same game/team exposure): is the 4%-of-bankroll exposure cap binding in practice?
15. Demo-vs-live behaviour: do Kalshi demo books have enough volume for G05 liquidity to pass honestly, or is paper trading inflating fill assumptions?
16. No settled trades yet in this journal: which upcoming events will provide the first settlement-grade evidence, and are their pre-tip ledger hashes published?

_Report content hash (sha256-16): 49fa56d92315ac5c_
