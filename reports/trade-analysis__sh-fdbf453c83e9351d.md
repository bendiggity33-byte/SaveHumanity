# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2027-01-02T11:54:22.868577+00:00 by the autonomous cycle (engine.run_cycle). Data provenance: **Live ingest partially succeeded — see §10 ingest log; un-fetched inputs remain sample-labelled.**. Kalshi DEMO only — no real-money orders._

## 1. Headline result

- Candidates evaluated: **7** games, **21** player props.
- Demo trades placed/attempted: **0** (settled: 0; demo P&L $0; ROI on settled stake: None; hit rate: None).
- Kalshi demo auth check (read-only, always first): {'ok': False, 'error': 'HTTPError: HTTP Error 410: Gone'}
- Tamper-evident ledger: chain intact: 10 entries, head 2d69ad2720c4...

## 2. Ranked tables

### 2a. Best-performing settled trades (demo $)

_No settled demo trades yet in this cycle — rankings populate after official finals settle picks (see §7)._

### 2b. Event types ranked by average model edge

| event_type | n | avg_edge | trades_allowed |
|---|---|---|---|
| NCAAWB | 1 | 0.0754 | 0 |
| NBA | 3 | 0.0706 | 0 |
| NCAAMB | 1 | 0.0697 | 0 |
| NFL | 1 | 0.0569 | 0 |
| NCAAF | 1 | 0.0213 | 0 |

## 3. Every candidate: reasoning for entry, exit, and rejection

### Boston Celtics @ Los Angeles Lakers (NBA, tip 2026-12-26T01:30:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.1572** (A team-rating p=0.5316, B player-minutes p=0.6887).
- Blend (published underneath, never the headline): p=0.6102; market-anchored prior: p=0.5591; market price: 0.44; edge +0.1191; EV per 1 unit: $2.62 demo.
- **Totals market:** line 224.5 vs model total 223.86 -> P(over)=0.4858 vs market over-price 0.52 (edge -0.0342). Entry still gated by the 10-gate verdict below (totals shown for signal research).
- **Spread market:** home line -2.5 vs anchored margin 1.78 -> P(home cover)=0.6395 vs market 0.52 (edge +0.1195).
- Luck z-scores: home 0.8, away 0.67 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 0, 'back_to_back': True, 'games_last_4d': 3, 'third_game_in_four': True}.
- Gate verdict: 6/10 gates passed (60%); allowed=False · stake 1.0 units (C (standard 1 unit)), confidence 0.518, full-Kelly (reporting only) 0.2127.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE — live Actions re-reads traditional/opponent/advanced pages)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.559 vs price=0.440 -> edge +0.119 (min 0.05) |
| 4_estimator_agreement | False | |pA-pB|=0.157 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.80 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.051 (tol 0.15); blend=0.610 anchored=0.559 |
| 7_injury_certainty | False | max key-player minutes impact=0.40 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | False | 3rd game in 4 days on one side; travel 4176km > 2500km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.44 no duplicate |

**Why no position:** 4 gate(s) not passed (1_freshness, 4_estimator_agreement, 7_injury_certainty, 8_rest_travel) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Denver Nuggets @ Golden State Warriors (NBA, tip 2026-12-26T03:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.074** (A team-rating p=0.4273, B player-minutes p=0.3533).
- Blend (published underneath, never the headline): p=0.3903; market-anchored prior: p=0.4142; market price: 0.47; edge +0.0558; EV per 1 unit: $1.0 demo.
- **Spread market:** home line +1.5 vs anchored margin -2.6 -> P(home cover)=0.3663 vs market 0.55 (edge -0.1837).
- Luck z-scores: home 0.14, away 0.18 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 7/10 gates passed (70%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.0 units (C (standard 1 unit)), confidence 0.512, full-Kelly (reporting only) 0.1187.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.586 vs price=0.530 -> edge +0.056 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.074 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | away luck z=+0.18 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.024 (tol 0.15); blend=0.390 anchored=0.414 |
| 7_injury_certainty | False | max key-player minutes impact=1.00 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=2d; max travel 1521km |
| 10_risk_liquidity | False | duplicate open position on KXNBGAME-26DEC25GSWDEN-GSW — order blocked |

**Why no position:** 3 gate(s) not passed (1_freshness, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Miami Heat @ New York Knicks (NBA, tip 2026-12-26T00:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.0198** (A team-rating p=0.5629, B player-minutes p=0.5828).
- Blend (published underneath, never the headline): p=0.5728; market-anchored prior: p=0.557; market price: 0.52; edge +0.037; EV per 1 unit: $0.7 demo.
- **Totals market:** line 218.5 vs model total 224.12 -> P(over)=0.6225 vs market over-price 0.49 (edge +0.1325). Entry still gated by the 10-gate verdict below (totals shown for signal research).
- Luck z-scores: home -0.07, away -0.16 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 6/10 gates passed (60%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.0 units (C (standard 1 unit)), confidence 0.525, full-Kelly (reporting only) 0.0771.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | False | backed-side anchored p=0.557 vs price=0.520 -> edge +0.037 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.020 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=-0.07 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.016 (tol 0.15); blend=0.573 anchored=0.557 |
| 7_injury_certainty | False | max key-player minutes impact=0.00 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=2d; max travel 1760km |
| 10_risk_liquidity | False | duplicate open position on KXNBGAME-26DEC25NYKMIA-NYK — order blocked |

**Why no position:** 4 gate(s) not passed (1_freshness, 3_simulation_edge, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Buffalo Bills @ Kansas City Chiefs (NFL, tip 2026-12-25T21:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.0354** (A team-rating p=0.5465, B player-minutes p=0.5111).
- Blend (published underneath, never the headline): p=0.5288; market-anchored prior: p=0.5531; market price: 0.61; edge +0.0569; EV per 1 unit: $1.42 demo.
- Luck z-scores: home 0.27, away -0.01 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False}.
- Gate verdict: 7/10 gates passed (70%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.0 units (C (standard 1 unit)), confidence 0.568, full-Kelly (reporting only) 0.0932.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official NFL schedule/stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.447 vs price=0.390 -> edge +0.057 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.035 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.27 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.024 (tol 0.15); blend=0.529 anchored=0.553 |
| 7_injury_certainty | False | max key-player minutes impact=0.00 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=3d; max travel 1380km |
| 10_risk_liquidity | False | duplicate open position on KXNFLGAME-26DEC25KCBUF-KC — order blocked |

**Why no position:** 3 gate(s) not passed (1_freshness, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### UConn Huskies @ Duke Blue Devils (NCAAMB, tip 2026-12-25T23:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.0278** (A team-rating p=0.5744, B player-minutes p=0.5466).
- Blend (published underneath, never the headline): p=0.5605; market-anchored prior: p=0.5903; market price: 0.66; edge +0.0697; EV per 1 unit: $2.02 demo.
- Luck z-scores: home 0.48, away -0.08 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 1, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 7/10 gates passed (70%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.5 units (B), confidence 0.608, full-Kelly (reporting only) 0.1056.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official school/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.410 vs price=0.340 -> edge +0.070 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.028 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.48 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.030 (tol 0.15); blend=0.560 anchored=0.590 |
| 7_injury_certainty | False | max key-player minutes impact=0.00 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=2d away=1d; max travel 866km |
| 10_risk_liquidity | False | duplicate open position on KXNCAAMBGAME-DUKEUCONN-DUKE — order blocked |

**Why no position:** 3 gate(s) not passed (1_freshness, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Iowa Hawkeyes @ South Carolina Gamecocks (NCAAWB, tip 2026-12-25T22:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.0309** (A team-rating p=0.6477, B player-minutes p=0.6168).
- Blend (published underneath, never the headline): p=0.6323; market-anchored prior: p=0.6646; market price: 0.74; edge +0.0754; EV per 1 unit: $2.87 demo.
- Luck z-scores: home 0.99, away -0.24 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 1, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 7/10 gates passed (70%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.5 units (B), confidence 0.616, full-Kelly (reporting only) 0.1019.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official school/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.335 vs price=0.260 -> edge +0.075 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.031 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.99 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.032 (tol 0.15); blend=0.632 anchored=0.665 |
| 7_injury_certainty | False | max key-player minutes impact=0.75 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=2d away=1d; max travel 1254km |
| 10_risk_liquidity | False | duplicate open position on KXNCAAWBGAME-SCIOWA-SC — order blocked |

**Why no position:** 3 gate(s) not passed (1_freshness, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Ohio State Buckeyes @ Georgia Bulldogs (NCAAF, tip 2026-12-26T01:00:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.0468** (A team-rating p=0.5629, B player-minutes p=0.5161).
- Blend (published underneath, never the headline): p=0.5395; market-anchored prior: p=0.5487; market price: 0.57; edge +0.0213; EV per 1 unit: $0.49 demo.
- Luck z-scores: home 0.52, away 0.01 (gate refuses |z|>1.5). Rest home {'rest_days': 5, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False} / away {'rest_days': 4, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False}.
- Gate verdict: 6/10 gates passed (60%); allowed=False; blockers=['duplicate_order_prevented'] · stake 1.0 units (C (standard 1 unit)), confidence 0.452, full-Kelly (reporting only) 0.0374.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | False | data age 190.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official NCAA/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | False | backed-side anchored p=0.451 vs price=0.430 -> edge +0.021 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.047 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.52 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.009 (tol 0.15); blend=0.540 anchored=0.549 |
| 7_injury_certainty | False | max key-player minutes impact=0.00 (cap 0.25); injury report revised 192.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=5d away=4d; max travel 673km |
| 10_risk_liquidity | False | duplicate open position on KXNCAAGAME-26DEC25UGAOSU-UGA — order blocked |

**Why no position:** 4 gate(s) not passed (1_freshness, 3_simulation_edge, 7_injury_certainty, 10_risk_liquidity) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

## 4. Placed demo trades — entry/exit reasoning

_None this cycle — either no candidate cleared >=75% of gates with positive EV, or data was sample-only and provenance gate correctly refused._

### Exit review (informational flags; v1 rule = hold to settlement)

_No open position has moved >=10c for/against since entry in the tracked series._

## 5. Player props & the 9-of-10 daily parlay

| player | team | line | status | adj_mean | p_over_analytic | p_over_MC | cleared_last_10 |
|---|---|---|---|---|---|---|---|
| L. James (SAMPLE) | Los Angeles Lakers | 24.5 | active | 25.8 | 0.5844 | 0.5223 | 9 |
| A. Davis (SAMPLE) | Los Angeles Lakers | 23.5 | active | 24.6 | 0.5807 | 0.5282 | 8 |
| A. Reaves (SAMPLE) | Los Angeles Lakers | 18.5 | questionable | 13.91 | 0.1389 | 0.1763 | 7 |
| J. Tatum (SAMPLE) | Boston Celtics | 26.5 | active | 27.03 | 0.5355 | 0.4767 | 8 |
| J. Brown (SAMPLE) | Boston Celtics | 22.5 | active | 23.38 | 0.5681 | 0.5105 | 7 |
| S. Curry (SAMPLE) | Golden State Warriors | 26.5 | active | 27.65 | 0.5713 | 0.5161 | 8 |
| A. Wiggins (SAMPLE) | Golden State Warriors | 16.5 | out | 7.0 | 0.0088 | 0.0266 | 8 |
| N. Jokic (SAMPLE) | Denver Nuggets | 27.5 | active | 28.55 | 0.5535 | 0.5033 | 9 |
| J. Murray (SAMPLE) | Denver Nuggets | 20.5 | active | 21.3 | 0.5611 | 0.5083 | 8 |
| J. Brunson (SAMPLE) | New York Knicks | 25.5 | active | 26.0 | 0.5362 | 0.4812 | 8 |
| K. Towns (SAMPLE) | New York Knicks | 22.5 | active | 23.67 | 0.5776 | 0.5319 | 8 |
| T. Herro (SAMPLE) | Miami Heat | 21.5 | active | 22.47 | 0.573 | 0.5196 | 8 |
| B. Adebayo (SAMPLE) | Miami Heat | 18.5 | active | 19.02 | 0.5427 | 0.4943 | 7 |
| P. Mahomes passing yards (SAMPLE) | Kansas City Chiefs | 249.5 | active | 259.75 | 0.5964 | 0.4833 | 9 |
| J. Allen passing yards (SAMPLE) | Buffalo Bills | 259.5 | active | 271.0 | 0.5947 | 0.4985 | 9 |
| C. Flagg-style FR (SAMPLE) | Duke Blue Devils | 18.5 | active | 19.35 | 0.5766 | 0.5234 | 9 |
| Huskies lead G (SAMPLE) | UConn Huskies | 17.5 | active | 18.17 | 0.5654 | 0.5127 | 8 |
| Gamecocks F (SAMPLE) | South Carolina Gamecocks | 16.5 | active | 17.67 | 0.6155 | 0.5574 | 10 |
| Hawkeyes G (SAMPLE) | Iowa Hawkeyes | 20.5 | doubtful | 10.58 | 0.0065 | 0.0313 | 9 |
| Bulldogs QB passing yards (SAMPLE) | Georgia Bulldogs | 259.5 | active | 270.75 | 0.5873 | 0.4903 | 9 |
| Buckeyes QB passing yards (SAMPLE) | Ohio State Buckeyes | 251.5 | active | 264.0 | 0.6049 | 0.5053 | 9 |

**Prop signal ranking (model P(over), descending; sample props carry no market prices so no edge column):**

| rank | player | line | status | p_over | cleared_last_10 |
|---|---|---|---|---|---|
| 1 | Gamecocks F (SAMPLE) | 16.5 | active | 0.6155 | 10 |
| 2 | Buckeyes QB passing yards (SAMPLE) | 251.5 | active | 0.6049 | 9 |
| 3 | P. Mahomes passing yards (SAMPLE) | 249.5 | active | 0.5964 | 9 |
| 4 | J. Allen passing yards (SAMPLE) | 259.5 | active | 0.5947 | 9 |
| 5 | Bulldogs QB passing yards (SAMPLE) | 259.5 | active | 0.5873 | 9 |
| 6 | L. James (SAMPLE) | 24.5 | active | 0.5844 | 9 |
| 7 | A. Davis (SAMPLE) | 23.5 | active | 0.5807 | 8 |
| 8 | K. Towns (SAMPLE) | 22.5 | active | 0.5776 | 8 |

9-of-10 parlay candidates: [{'player': 'Gamecocks F (SAMPLE)', 'team': 'South Carolina Gamecocks', 'line': 16.5, 'cleared_last_10': 10, 'hit_rate_last10': 1.0, 'status': 'active'}, {'player': 'Buckeyes QB passing yards (SAMPLE)', 'team': 'Ohio State Buckeyes', 'line': 251.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}, {'player': 'Bulldogs QB passing yards (SAMPLE)', 'team': 'Georgia Bulldogs', 'line': 259.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}, {'player': 'C. Flagg-style FR (SAMPLE)', 'team': 'Duke Blue Devils', 'line': 18.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}]
**Priced with measured rho=-0.492: copula P(all hit)=0.1261 vs naive product=0.1261** (correlation adjustment -0.0). Both prices printed — the price is never withheld.

## 6. Weather markets deep-dive

- Mean model-minus-price gap: **0.2525** (positive => market underprices the forecast-implied probability).
- Correlation(forecast revision, price move): **0.845**
- Forecast errors (actual − forecast): [0.0]
- Lesson: price chases forecast revisions with a lag when corr(revision, price move) is high but the contemporaneous gap stays positive — trade the revision, not the level

Revision-lag backtest (mean model-edge still available after the lag):

| lag_minutes | n_revisions | mean_edge_capture | note |
|---|---|---|---|
| 0 | 4 | 0.3244 | edge survives this delay |
| 60 | 4 | 0.2794 | edge survives this delay |
| 180 | 4 | 0.2794 | edge survives this delay |
| 360 | 4 | 0.2444 | edge survives this delay |

- Mechanism: NWS forecast revisions move the true probability immediately; the contract price adjusts with a lag and around threshold round-numbers. Unexpected weather (heat bursts, storm tracks) creates the largest gaps — the tracker flags the resulting >=$0.10 jumps in §8.

## 7. Settlement & resolutions

- No picks settled this cycle (settlement occurs only after verified official finals; sample results are labelled and never silently treated as live).
- KXNBGAME-26DEC24LALBOS-LAL: resolved yes at 2026-12-25T05:30:00+00:00 — SAMPLE bundled snapshot — live runs settle from Kalshi demo market result + official finals

## 8. Price-as-a-function-of-time & sharp jumps (>= $0.10)

| ticker | obs | span_sec | first_c | last_c | min_c | max_c |
|---|---|---|---|---|---|---|
| KXBTCD-26DEC25 | 4 | 14400 | 40 | 33 | 29 | 41 |
| KXBTCMAXH-BTC-26DEC2801-4830000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4840000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4850000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4860000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4870000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4880000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4890000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2801-4900000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4840000 | 1788 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4850000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4860000 | 905 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4870000 | 905 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4880000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4890000 | 904 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4900000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMAXH-BTC-26DEC2803-4910000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4750000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4760000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4770000 | 112 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4780000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4790000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4800000 | 113 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4810000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2801-4820000 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4760000 | 169 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4770000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4780000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4790000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4800000 | 904 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4810000 | 905 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4820000 | 891 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXBTCMINH-BTC-26DEC2803-4830000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXDEMOFUTHOURLY-26DEC28H06-UP | 29 | 116 | 55.00000000000001 | 55.00000000000001 | 55.00000000000001 | 55.00000000000001 |
| KXDEMOFUTHOURLY-26DEC28H07-UP | 34 | 697 | 62.0 | 62.0 | 62.0 | 62.0 |
| KXDEMOFUTHOURLY-26DEC28H10-UP | 567 | 2765 | 62.0 | 62.0 | 62.0 | 62.0 |
| KXDEMOFUTHOURLY-26DEC28H12-UP | 679 | 2994 | 56.00000000000001 | 56.00000000000001 | 56.00000000000001 | 56.00000000000001 |
| KXDEMOFUTHOURLY-26DEC28H14-UP | 414 | 2786 | 57.99999999999999 | 57.99999999999999 | 57.99999999999999 | 57.99999999999999 |
| KXETHMAXH-ETH-26DEC2801-155700 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-156000 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-156300 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-156600 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-156900 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-157200 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-157500 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2801-157800 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-155100 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-155400 | 913 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-155700 | 896 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-156000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-156300 | 913 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-156600 | 899 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMAXH-ETH-26DEC2803-156900 | 913 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-153300 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-153600 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-153900 | 111 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-154200 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-154500 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-154800 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-155100 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2801-155400 | 120 | 119 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-152400 | 904 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-152700 | 913 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-153000 | 898 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-153300 | 906 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-153600 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-153900 | 904 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-154200 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXETHMINH-ETH-26DEC2803-154500 | 905 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXNBASPREAD-26DEC28GSWPHX-PHX16 | 2 | 1 | 31.0 | 31.0 | 31.0 | 31.0 |
| KXNBGAME-26DEC25LALBOS-LAL | 5 | 14400 | 54 | 71 | 54 | 71 |
| KXQUICKSETTLE-28DEC26H0120-2 | 12 | 106 | 70.0 | 70.0 | 70.0 | 70.0 |
| KXQUICKSETTLE-28DEC26H0130-2 | 6 | 45 | 30.0 | 30.0 | 30.0 | 30.0 |
| KXSOLMAXH-SOL-26DEC2803-5955 | 888 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXSOLMAXH-SOL-26DEC2803-5970 | 913 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXSOLMAXH-SOL-26DEC2803-5985 | 904 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXSOLMAXH-SOL-26DEC2803-6000 | 912 | 912 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXSOLMINH-SOL-26DEC2801-5895 | 119 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXSOLMINH-SOL-26DEC2801-5910 | 111 | 118 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNH15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNH15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNH15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNH15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNY15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNY15M-26DEC280415-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNY15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCNY15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCZK15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCZK15M-26DEC280415-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCZK15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDCZK15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHKD15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHKD15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHKD15M-26DEC280615-30 | 12 | 541 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHKD15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHUF15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHUF15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHUF15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDHUF15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDIDR15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDIDR15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDIDR15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDIDR15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDKRW15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDKRW15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDKRW15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDKRW15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDMYR15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDMYR15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDMYR15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDMYR15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHP15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHP15M-26DEC280415-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHP15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHP15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.2600 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.2800 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.3000 | 170 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.3200 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.3400 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.3600 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.3800 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.4000 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC280700-64.4200 | 179 | 702 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.2000 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.2200 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.2400 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.2600 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.2800 | 1786 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.3000 | 1769 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.3200 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.3400 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.3600 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.3800 | 1795 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.4000 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.4200 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.4400 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281000-64.4600 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.2800 | 1801 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.3000 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.3200 | 1785 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.3400 | 1794 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.3600 | 1793 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.3800 | 1784 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.4000 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.4200 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.4400 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.4600 | 1786 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.4800 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.5000 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.5200 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281200-64.5400 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.5200 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.5400 | 1786 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.5600 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.5800 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.6000 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.6200 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.6400 | 1786 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.6600 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.6800 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.7000 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.7200 | 1785 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.7400 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.7600 | 1785 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPHPAH-26DEC281400-64.7800 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPLN15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPLN15M-26DEC280415-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPLN15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDPLN15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGD15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGD15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGD15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGD15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2988 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2990 | 170 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2992 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2994 | 170 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2996 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.2998 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3000 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3002 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3004 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3006 | 179 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3008 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3010 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3012 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3014 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3016 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3018 | 171 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3020 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3022 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3024 | 169 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC280700-1.3026 | 178 | 701 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.2998 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3000 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3002 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3004 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3006 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3008 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3010 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3012 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3014 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3016 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3018 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3020 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3022 | 1785 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3024 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3026 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3028 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3030 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3032 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3034 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281000-1.3036 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.2990 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.2992 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.2994 | 1810 | 1809 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.2996 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.2998 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3000 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3002 | 1793 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3004 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3006 | 1801 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3008 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3010 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3012 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3014 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3016 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3018 | 1792 | 1809 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3020 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3022 | 1810 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3024 | 1802 | 1810 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3026 | 1795 | 2395 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281200-1.3028 | 1812 | 2399 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.2994 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.2996 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.2998 | 1777 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3000 | 1794 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3002 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3004 | 1802 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3006 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3008 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3010 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3012 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3014 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3016 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3018 | 1785 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3020 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3022 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3024 | 1793 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3026 | 1786 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3028 | 1801 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3030 | 1779 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDSGDAH-26DEC281400-1.3032 | 1809 | 1808 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTHB15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTHB15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTHB15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTHB15M-26DEC280815-30 | 4 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTRY15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTRY15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTRY15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTRY15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTWD15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTWD15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTWD15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDTWD15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDZAR15M-26DEC280130-30 | 1 | 0 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDZAR15M-26DEC280245-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDZAR15M-26DEC280415-30 | 10 | 9 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDZAR15M-26DEC280615-30 | 9 | 8 | 0.0 | 0.0 | 0.0 | 0.0 |
| KXUSDZAR15M-26DEC280815-30 | 8 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |

Time–price relationship by ticker (drift / microstructure / realised vol):

| ticker | group | span_h | corr(price,time) | lag1_autocorr | vol_c/sqrt(h) | structure |
|---|---|---|---|---|---|---|
| KXBTCD-26DEC25 | KXBTCD | 4.0 | -0.655 | None | 7.365 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4830000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4840000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4850000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4860000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4870000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4880000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4890000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2801-4900000 | KXBTCMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4840000 | KXBTCMAXH | 0.502 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4850000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4860000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4870000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4880000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4890000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4900000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMAXH-BTC-26DEC2803-4910000 | KXBTCMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4750000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4760000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4770000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4780000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4790000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4800000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4810000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2801-4820000 | KXBTCMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4760000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4770000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4780000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4790000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4800000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4810000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4820000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXBTCMINH-BTC-26DEC2803-4830000 | KXBTCMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXDEMOFUTHOURLY-26DEC28H06-UP | KXDEMOFUTHOURLY | 0.032 | None | None | 0.0 | random-walk-like |
| KXDEMOFUTHOURLY-26DEC28H07-UP | KXDEMOFUTHOURLY | 0.194 | None | None | 0.0 | random-walk-like |
| KXDEMOFUTHOURLY-26DEC28H10-UP | KXDEMOFUTHOURLY | 0.768 | None | None | 0.0 | random-walk-like |
| KXDEMOFUTHOURLY-26DEC28H12-UP | KXDEMOFUTHOURLY | 0.832 | 0.0 | None | 0.0 | random-walk-like |
| KXDEMOFUTHOURLY-26DEC28H14-UP | KXDEMOFUTHOURLY | 0.774 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-155700 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-156000 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-156300 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-156600 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-156900 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-157200 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-157500 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2801-157800 | KXETHMAXH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-155100 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-155400 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-155700 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-156000 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-156300 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-156600 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMAXH-ETH-26DEC2803-156900 | KXETHMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-153300 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-153600 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-153900 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-154200 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-154500 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-154800 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-155100 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2801-155400 | KXETHMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-152400 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-152700 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-153000 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-153300 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-153600 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-153900 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-154200 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXETHMINH-ETH-26DEC2803-154500 | KXETHMINH | 0.253 | None | None | 0.0 | random-walk-like |
| KXNBGAME-26DEC25LALBOS-LAL | KXNBGAME | 4.0 | 0.923 | -0.798 | 6.131 | drift |
| KXQUICKSETTLE-28DEC26H0120-2 | KXQUICKSETTLE | 0.029 | None | None | 0.0 | random-walk-like |
| KXQUICKSETTLE-28DEC26H0130-2 | KXQUICKSETTLE | 0.013 | None | None | 0.0 | random-walk-like |
| KXSOLMAXH-SOL-26DEC2803-5955 | KXSOLMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXSOLMAXH-SOL-26DEC2803-5970 | KXSOLMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXSOLMAXH-SOL-26DEC2803-5985 | KXSOLMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXSOLMAXH-SOL-26DEC2803-6000 | KXSOLMAXH | 0.253 | None | None | 0.0 | random-walk-like |
| KXSOLMINH-SOL-26DEC2801-5895 | KXSOLMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXSOLMINH-SOL-26DEC2801-5910 | KXSOLMINH | 0.033 | None | None | 0.0 | random-walk-like |
| KXUSDCNH15M-26DEC280245-30 | KXUSDCNH15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDCNH15M-26DEC280415-30 | KXUSDCNH15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDCNH15M-26DEC280615-30 | KXUSDCNH15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCNH15M-26DEC280815-30 | KXUSDCNH15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCNY15M-26DEC280245-30 | KXUSDCNY15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDCNY15M-26DEC280415-30 | KXUSDCNY15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCNY15M-26DEC280615-30 | KXUSDCNY15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCNY15M-26DEC280815-30 | KXUSDCNY15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCZK15M-26DEC280245-30 | KXUSDCZK15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDCZK15M-26DEC280415-30 | KXUSDCZK15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCZK15M-26DEC280615-30 | KXUSDCZK15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDCZK15M-26DEC280815-30 | KXUSDCZK15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDHKD15M-26DEC280245-30 | KXUSDHKD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDHKD15M-26DEC280415-30 | KXUSDHKD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDHKD15M-26DEC280615-30 | KXUSDHKD15M | 0.15 | None | None | 0.0 | random-walk-like |
| KXUSDHKD15M-26DEC280815-30 | KXUSDHKD15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDHUF15M-26DEC280245-30 | KXUSDHUF15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDHUF15M-26DEC280415-30 | KXUSDHUF15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDHUF15M-26DEC280615-30 | KXUSDHUF15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDHUF15M-26DEC280815-30 | KXUSDHUF15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDIDR15M-26DEC280245-30 | KXUSDIDR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDIDR15M-26DEC280415-30 | KXUSDIDR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDIDR15M-26DEC280615-30 | KXUSDIDR15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDIDR15M-26DEC280815-30 | KXUSDIDR15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDKRW15M-26DEC280245-30 | KXUSDKRW15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDKRW15M-26DEC280415-30 | KXUSDKRW15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDKRW15M-26DEC280615-30 | KXUSDKRW15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDKRW15M-26DEC280815-30 | KXUSDKRW15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDMYR15M-26DEC280245-30 | KXUSDMYR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDMYR15M-26DEC280415-30 | KXUSDMYR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDMYR15M-26DEC280615-30 | KXUSDMYR15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDMYR15M-26DEC280815-30 | KXUSDMYR15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPHP15M-26DEC280245-30 | KXUSDPHP15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDPHP15M-26DEC280415-30 | KXUSDPHP15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPHP15M-26DEC280615-30 | KXUSDPHP15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPHP15M-26DEC280815-30 | KXUSDPHP15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.2600 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.2800 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.3000 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.3200 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.3400 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.3600 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.3800 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.4000 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC280700-64.4200 | KXUSDPHPAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.2000 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.2200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.2400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.2600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.2800 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.3000 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.3200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.3400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.3600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.3800 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.4000 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.4200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.4400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281000-64.4600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.2800 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.3000 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.3200 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.3400 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.3600 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.3800 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.4000 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.4200 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.4400 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.4600 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.4800 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.5000 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.5200 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281200-64.5400 | KXUSDPHPAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.5200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.5400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.5600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.5800 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.6000 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.6200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.6400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.6600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.6800 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.7000 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.7200 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.7400 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.7600 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPHPAH-26DEC281400-64.7800 | KXUSDPHPAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDPLN15M-26DEC280245-30 | KXUSDPLN15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDPLN15M-26DEC280415-30 | KXUSDPLN15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPLN15M-26DEC280615-30 | KXUSDPLN15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDPLN15M-26DEC280815-30 | KXUSDPLN15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDSGD15M-26DEC280245-30 | KXUSDSGD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDSGD15M-26DEC280415-30 | KXUSDSGD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDSGD15M-26DEC280615-30 | KXUSDSGD15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDSGD15M-26DEC280815-30 | KXUSDSGD15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2988 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2990 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2992 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2994 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2996 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.2998 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3000 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3002 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3004 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3006 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3008 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3010 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3012 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3014 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3016 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3018 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3020 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3022 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3024 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC280700-1.3026 | KXUSDSGDAH | 0.195 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.2998 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3000 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3002 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3004 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3006 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3008 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3010 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3012 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3014 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3016 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3018 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3020 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3022 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3024 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3026 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3028 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3030 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3032 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3034 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281000-1.3036 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.2990 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.2992 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.2994 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.2996 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.2998 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3000 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3002 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3004 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3006 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3008 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3010 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3012 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3014 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3016 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3018 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3020 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3022 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3024 | KXUSDSGDAH | 0.503 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3026 | KXUSDSGDAH | 0.665 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281200-1.3028 | KXUSDSGDAH | 0.666 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.2994 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.2996 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.2998 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3000 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3002 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3004 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3006 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3008 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3010 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3012 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3014 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3016 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3018 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3020 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3022 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3024 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3026 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3028 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3030 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDSGDAH-26DEC281400-1.3032 | KXUSDSGDAH | 0.502 | None | None | 0.0 | random-walk-like |
| KXUSDTHB15M-26DEC280245-30 | KXUSDTHB15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTHB15M-26DEC280415-30 | KXUSDTHB15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTHB15M-26DEC280615-30 | KXUSDTHB15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDTHB15M-26DEC280815-30 | KXUSDTHB15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDTRY15M-26DEC280245-30 | KXUSDTRY15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTRY15M-26DEC280415-30 | KXUSDTRY15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTRY15M-26DEC280615-30 | KXUSDTRY15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDTRY15M-26DEC280815-30 | KXUSDTRY15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDTWD15M-26DEC280245-30 | KXUSDTWD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTWD15M-26DEC280415-30 | KXUSDTWD15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDTWD15M-26DEC280615-30 | KXUSDTWD15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDTWD15M-26DEC280815-30 | KXUSDTWD15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDZAR15M-26DEC280245-30 | KXUSDZAR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDZAR15M-26DEC280415-30 | KXUSDZAR15M | 0.003 | None | None | 0.0 | random-walk-like |
| KXUSDZAR15M-26DEC280615-30 | KXUSDZAR15M | 0.002 | None | None | 0.0 | random-walk-like |
| KXUSDZAR15M-26DEC280815-30 | KXUSDZAR15M | 0.002 | None | None | 0.0 | random-walk-like |

- **KXNBGAME-26DEC25LALBOS-LAL 55c -> 67c (+12c)** between epoch 1766672400 and 1766676000. Candidate-cause search: https://news.google.com/search?q=KXNBGAME-26DEC25LALBOS-LAL%202025-12-25%20news (open, verify timestamp, then cite — currently UNVERIFIED).
- **KXBTCD-26DEC25 41c -> 29c (-12c)** between epoch 1766672400 and 1766676000. Candidate-cause search: https://news.google.com/search?q=KXBTCD-26DEC25%202025-12-25%20news (open, verify timestamp, then cite — currently UNVERIFIED).

## 9. Correlations & lessons learned

- Estimator disagreement vs outcome is logged per pick (calibration.json) so the log-loss weighting can replace the provisional 50/50 blend after 30 settled picks.
- Rest/travel and injury-minutes effects are applied identically in both estimators' inputs where structural, but the estimators remain independent in their probability path (ratings vs bottom-up player production) — that independence is what makes disagreement meaningful.
- Rejected candidates are retained with full gate evidence: threshold ablation (70% vs 75%) is measured on this rejection log, never by editing history.

## 10. Ingest / freshness log

- nba_traditional: FAILED — TimeoutError: The read operation timed out (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Base&PerMode=PerGame)
- nba_opponent: FAILED — TimeoutError: The read operation timed out (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Opponent&PerMode=PerGame)
- nba_advanced: FAILED — TimeoutError: The read operation timed out (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&PerMode=PerGame)
- espn_scoreboard: OK (https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard)
- nws_alerts: FAILED — HTTPError: HTTP Error 400: Bad Request (https://api.weather.gov/alerts/active?limit=5)
- Any live source succeeded: True (sandbox restricts egress to github/pypi; GitHub Actions performs live refresh).

## 11. Questions to answer to significantly increase performance

1. Does the 75% gate threshold maximise out-of-sample log-loss vs 70%? (revisit only via a NEW pre-registration)
2. Which single gate adds/removes the most EV when ablated on settled picks?
3. Is estimator disagreement or blended probability the better confidence predictor once n>=100 settled?
4. Measured home-court: does the pinned HCA drift by league (NBA/NFL/NCAA) enough to need per-league pinning?
5. Travel cap: is 2,500 km the right boolean, or should travel enter as a continuous points adjustment only?
6. Injury revision latency: how many cents of edge decay per hour between injury-report revision and tip?
7. Parlay rho: does copula pricing beat naive-product pricing out-of-sample at measured rho>=0.3?
8. Weather: what lag (minutes) separates an NWS forecast revision from the Kalshi weather price response?
9. Price-time: is the >=$0.10 jump detector catching news or microstructure noise? (manual review of flagged links)
10. Staking: does the 0.5-2.0 unit confidence map beat flat 1-unit on ROI per unit risked?
11. Luck band: do teams outside |z|>1.5 revert at the Pythagorean rate the gate assumes?
12. Kalshi demo vs real liquidity: do demo spreads mislead gate 10 (fee/liquidity model needed before any real-money discussion — demo only here)?

## 12. Limitations (manual-review log)

See `reports/limitations-log__sh-673245992b17c949.md` — every connector/tool limitation, workaround attempted, and residual risk is logged there and mirrored in §10 above.

## 13. Suggestions & implemented changes

See `reports/suggestions__sh-00991142a8fd2b69.md` — each suggestion carries a test plan and its accept/remove decision with evidence.

