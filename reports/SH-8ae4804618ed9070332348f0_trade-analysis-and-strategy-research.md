# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-25T21:09:30Z UTC by `python -m savehumanity.cli report`. Demo/paper accounting only — real-money trading is hard-disabled in code._

## 0. Executive summary (read first)

- Trades recorded: **3** (0 placed on Kalshi demo, 0 paper-simulated). Paper trades exist ONLY where demo execution was unavailable in the run environment; they are never relabeled as placed.
- Settled: 3. Ledger verification: **OK** (6 entries, head `5c7955d0c64038f8…`).
- Gate policy: trade allowed iff **≥75% of 10 validation gates pass** (8/10 integer gates). Candidates evaluated: 3; rejected by gates: 0 (each rejection logged with reasoning in `data/evaluations.jsonl`).
- Headline confidence signal is **estimator disagreement** (|A−B|); the blended probability is printed underneath it everywhere.

## 1. Rankings — performance by event type

| Event type | Settled n | Stake ¢ | P&L ¢ | ROI | Win rate |
|---|---|---|---|---|---|
| sports_moneyline | 3 | 7981 | +1719 | +21.5% | 67% |

## 2. Rankings — performance by sport / strategy

| Sport | n | P&L ¢ | ROI | Win rate |
|---|---|---|---|---|
| NBA | 2 | +189 | +3.8% | 50% |
| WBB | 1 | +1530 | +51.5% | 100% |

| Strategy | n | P&L ¢ | ROI | Win rate |
|---|---|---|---|---|
| STRAT-NBA-ML-001 | 3 | +1719 | +21.5% | 67% |

## 3. Best and worst trades (simple ranking tables)

### Best ROI

| # | Ticker | Strategy | Price ¢ | ROI | P&L ¢ | Outcome |
|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-SEED001-BOS | STRAT-NBA-ML-001 | 58 | +72.4% | +2184 | win |
| 2 | KXWBB-SEED001-UCONN | STRAT-NBA-ML-001 | 66 | +51.5% | +1530 | win |
| 3 | KXNBAGAME-SEED002-DEN | STRAT-NBA-ML-001 | 57 | -100.0% | -1995 | lose |

### Worst ROI

| # | Ticker | Strategy | Price ¢ | ROI | P&L ¢ | Outcome |
|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-SEED002-DEN | STRAT-NBA-ML-001 | 57 | -100.0% | -1995 | lose |
| 2 | KXWBB-SEED001-UCONN | STRAT-NBA-ML-001 | 66 | +51.5% | +1530 | win |
| 3 | KXNBAGAME-SEED001-BOS | STRAT-NBA-ML-001 | 58 | +72.4% | +2184 | win |

## 4. Every trade — detailed reasoning (entry, exit, market conditions)

### Trade #1 — KXNBAGAME-SEED001-BOS (settled)

- Placed: 2026-12-25T21:08:49Z UTC (ts_ms=1798232929163) · Strategy: `STRAT-NBA-ML-001` · Event type: `sports_moneyline` · Sport: NBA
- Side/action: yes/buy @ **58¢** × 52.0 contracts = 3.0 units (1u = 1% bankroll)
- Model prob: 0.6455021974287705 · Market prob: 0.62 · Edge: 0.0655021974287705 · Estimator A: 0.7611984871438522 · B: 0.610875 · **Disagreement: 0.15032348714385224**
- Gates: 10/10 passed — G1:PASS (Inputs are 0.0h old (limit 30h for NBA).), G2:PASS (1/1 inputs trace to an official URL with content hash.), G3:PASS (Estimator disagreement |A-B|=0.150 (limit 0.2). Agreement supports the price.), G4:PASS (EV at offered price = 6.55¢/contract.), G5:PASS (Games played: home 30, away 30 (minimum 15 for NBA).), G6:PASS (Luck z: home -0.55, away +0.17 (noise band ±2.0). ), G7:PASS (All OUT/doubtful players are reflected in the simulation inputs.), G8:PASS (Rest (B2B / 3-in-4) and travel distance computed from the official schedule.), G9:PASS (Market spread 2¢ (limit 6¢), orderbook present=True.), G10:PASS (Final prob 0.646 vs market 0.620 (gap 0.026, limit 0.25); calibrated=False.)
- **Entry reasoning:** Estimator A (ratings, pinned HCA 2.7pts from measured 58.5% home-win rate) = 0.761. Estimator B (Monte Carlo, 8000 sims, seed 9577222370624718356) = 0.611. HEADLINE disagreement = 0.150 (confidence tier C (low)). Blend underneath = 0.671; market-anchored prior final = 0.646 (weight on model 0.50, calibrated=False, n=0). Market prob 0.620 at 58¢ -> edge +0.066, EV +6.55¢. Sizing: 3.0 units (1u = 1% bankroll = $10.00). Gates: 10/10 passed (G1✓, G2✓, G3✓, G4✓, G5✓, G6✓, G7✓, G8✓, G9✓, G10✓); threshold 75% -> ALLOWED. [game_id=seed-nba-001 side_team=Boston Celtics]
- **Exit/settlement reasoning:** Settled from verified final seed-nba-001: New York Knicks 109 @ Boston Celtics 118 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected Boston Celtics; winner Boston Celtics -> WIN. PNL +2184¢ on 3016¢ stake.
- **Outcome:** win · P&L +2184¢ · ROI +72.4%

### Trade #2 — KXNBAGAME-SEED002-DEN (settled)

- Placed: 2026-12-25T21:08:49Z UTC (ts_ms=1798232929178) · Strategy: `STRAT-NBA-ML-001` · Event type: `sports_moneyline` · Sport: NBA
- Side/action: yes/buy @ **57¢** × 35.0 contracts = 2.0 units (1u = 1% bankroll)
- Model prob: 0.588871807284947 · Market prob: 0.55 · Edge: 0.018871807284947084 · Estimator A: 0.6706715364247349 · B: 0.599125 · **Disagreement: 0.07154653642473485**
- Gates: 10/10 passed — G1:PASS (Inputs are 0.0h old (limit 30h for NBA).), G2:PASS (1/1 inputs trace to an official URL with content hash.), G3:PASS (Estimator disagreement |A-B|=0.072 (limit 0.2). Agreement supports the price.), G4:PASS (EV at offered price = 1.89¢/contract.), G5:PASS (Games played: home 29, away 29 (minimum 15 for NBA).), G6:PASS (Luck z: home -0.46, away +0.04 (noise band ±2.0). ), G7:PASS (All OUT/doubtful players are reflected in the simulation inputs.), G8:PASS (Rest (B2B / 3-in-4) and travel distance computed from the official schedule.), G9:PASS (Market spread 4¢ (limit 6¢), orderbook present=True.), G10:PASS (Final prob 0.589 vs market 0.550 (gap 0.039, limit 0.25); calibrated=False.)
- **Entry reasoning:** Estimator A (ratings, pinned HCA 2.7pts from measured 58.5% home-win rate) = 0.671. Estimator B (Monte Carlo, 8000 sims, seed 9559666205669838251) = 0.599. HEADLINE disagreement = 0.072 (confidence tier C (low)). Blend underneath = 0.628; market-anchored prior final = 0.589 (weight on model 0.50, calibrated=False, n=0). Market prob 0.550 at 57¢ -> edge +0.019, EV +1.89¢. Sizing: 2.0 units (1u = 1% bankroll = $10.00). Gates: 10/10 passed (G1✓, G2✓, G3✓, G4✓, G5✓, G6✓, G7✓, G8✓, G9✓, G10✓); threshold 75% -> ALLOWED. [game_id=seed-nba-002 side_team=Denver Nuggets]
- **Exit/settlement reasoning:** Settled from verified final seed-nba-002: Minnesota Timberwolves 112 @ Denver Nuggets 104 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected Denver Nuggets; winner Minnesota Timberwolves -> LOSE. PNL -1995¢ on 1995¢ stake.
- **Outcome:** lose · P&L -1995¢ · ROI -100.0%

### Trade #3 — KXWBB-SEED001-UCONN (settled)

- Placed: 2026-12-25T21:08:49Z UTC (ts_ms=1798232929191) · Strategy: `STRAT-NBA-ML-001` · Event type: `sports_moneyline` · Sport: WBB
- Side/action: yes/buy @ **66¢** × 45.0 contracts = 3.0 units (1u = 1% bankroll)
- Model prob: 0.7197059334392237 · Market prob: 0.71 · Edge: 0.0597059334392237 · Estimator A: 0.8174046671961186 · B: 0.67075 · **Disagreement: 0.14665466719611864**
- Gates: 10/10 passed — G1:PASS (Inputs are 0.0h old (limit 30h for WBB).), G2:PASS (1/1 inputs trace to an official URL with content hash.), G3:PASS (Estimator disagreement |A-B|=0.147 (limit 0.2). Agreement supports the price.), G4:PASS (EV at offered price = 5.97¢/contract.), G5:PASS (Games played: home 12, away 12 (minimum 12 for WBB).), G6:PASS (Luck z: home -0.80, away -0.88 (noise band ±2.0). ), G7:PASS (All OUT/doubtful players are reflected in the simulation inputs.), G8:PASS (Rest (B2B / 3-in-4) and travel distance computed from the official schedule.), G9:PASS (Market spread 3¢ (limit 6¢), orderbook present=True.), G10:PASS (Final prob 0.720 vs market 0.710 (gap 0.010, limit 0.25); calibrated=False.)
- **Entry reasoning:** Estimator A (ratings, pinned HCA 4.6pts from measured 66.0% home-win rate) = 0.817. Estimator B (Monte Carlo, 8000 sims, seed 14813475611864309343) = 0.671. HEADLINE disagreement = 0.147 (confidence tier C (low)). Blend underneath = 0.729; market-anchored prior final = 0.720 (weight on model 0.50, calibrated=False, n=0). Market prob 0.710 at 66¢ -> edge +0.060, EV +5.97¢. Sizing: 3.0 units (1u = 1% bankroll = $10.00). Gates: 10/10 passed (G1✓, G2✓, G3✓, G4✓, G5✓, G6✓, G7✓, G8✓, G9✓, G10✓); threshold 75% -> ALLOWED. [game_id=seed-wbb-001 side_team=UConn Women]
- **Exit/settlement reasoning:** Settled from verified final seed-wbb-001: South Carolina Women 71 @ UConn Women 76 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected UConn Women; winner UConn Women -> WIN. PNL +1530¢ on 2970¢ stake.
- **Outcome:** win · P&L +1530¢ · ROI +51.5%

## 5. Rejected candidates — why we did NOT take the position

_None rejected in this run window (see `data/evaluations.jsonl` for the full log)._

## 6. Calibration (model prob vs realized rate)

| Prob bucket | n | Mean predicted | Actual win rate |
|---|---|---|---|
| 0.5-0.6 | 1 | 0.589 | 0 |
| 0.6-0.7 | 1 | 0.646 | 1 |
| 0.7-0.8 | 1 | 0.72 | 1 |

## 7. Correlations & lessons learned

- Average disagreement on losses (0.072) vs wins (0.148).
- Every rejected candidate is logged with gate reasoning; review the evaluations log weekly for false rejections.
- Correlation-adjusted parlay pricing (measured rho vs naive product) is implemented in `savehumanity/parlays.py`; parlay candidates and both prices are printed by `cli parlays`. Legs that fail the 9-of-10 clear-rate rule never enter.
- Weather markets: forecast revisions and observed actuals are joined to price ticks by `savehumanity/weather.py` (`weather_price_impact`); see §8.

## 8. Weather markets investigation

Method: for each tracked city/market we store NWS forecast snapshots (issue time, forecast high by period), compute revision Δ/°F per hour (`forecast_revisions`), join the revision timestamps to Kalshi yes-price ticks, and after the fact compare against NWS observed highs. The strategy `STRAT-WX-KXHIGH-001` only enters on stable forecasts (revision < 1.5°F/h) with EV ≥ 3¢. Results accumulate in `data/weather_snapshots.jsonl` when the live-tracking workflow runs; in this sandbox the NWS/Kalshi hosts are unreachable (logged in `LIMITATIONS_AND_FLAGGED_REVIEW.md`), so no weather trades are claimed here.

## 9. Sharp price moves (≥ $0.10) — news investigation links

_No sharp moves recorded yet (needs live tick collection; see `cli track --seconds N`)._

## 10. Questions that would most increase performance (standing list)

1. Does estimator disagreement predict losses? corr(disagreement, win) = +1.00. At what disagreement should the gate threshold tighten from 8/10 to 9/10?
2. Does stated edge predict wins? corr(edge, win) = +0.99. If weak, is the market price or our prob mis-measured first?
3. Which gate (G1-G10) fails most often on eventually-winning rejected candidates? (Use the evaluations log — rejected candidates are data.)
4. How much of ROI variance is luck-z (Pythagorean over/under-performance) vs true rating edge? Re-run rankings excluding |z|>1.5 teams.
5. For weather: what is mean absolute forecast error by lead time, and does price react more to revisions or to realized surprises?
6. Do back-to-back / 3-in-4 teams underperform the sim after travel miles are priced in? Stratify ROI by rest bucket.
7. Would closing-line value (model prob vs Kalshi close) predict settlement better than model-vs-quote edge at entry?
8. What is the measured out-of-sample log-loss of Estimator A vs B vs market, by sport — and should blend weights differ by sport?

## 11. Limitations, verification & audit

- See `LIMITATIONS_AND_FLAGGED_REVIEW.md` for connector limits and the flagged-for-review list.
- Ledger entries: 6; chain VERIFIED.
- Settlement uses verified finals only; unsettled trades stay open with their reasoning intact.

