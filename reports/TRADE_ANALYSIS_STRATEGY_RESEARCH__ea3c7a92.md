# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated: 2026-12-26T11:56:49.966533+00:00_  
_SAMPLE mode: deterministic SYNTHETIC universe for end-to-end verification. NOT official data. No Kalshi order sent (dry-run default)._

**Ledger verification:** `{'ok': True, 'entries': 6, 'tip_hash': '7ec75ee8b9f1178ac765d45b98ce543689185c1732bc00ed34f62bb292499e48'}`

## Headline confidence rule
Projections publish **estimator disagreement** as the headline; the blend is shown underneath only. Bet surface = gated trades only (≥75% of applicable gates + hard gates). Projection and bet surfaces are never mixed.

## Ranking — best performing trades (settled only)

| Rank | Trade ID | Event type | Entry $ | Model p | Disagreement | Stake $ | Won | PnL $ | ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | T-004 | NFL_full_game | 0.58 | 0.5743 | 0.0716 | 10.0 | True | 7.0 | 70.0% |
| 2 | T-006 | NBA_full_game | 0.59 | 0.5062 | 0.1037 | 10.0 | True | 6.0 | 60.0% |
| 3 | T-003 | NBA_full_game | 0.74 | 0.6726 | 0.0452 | 10.0 | True | 3.0 | 30.0% |
| 4 | T-001 | NBA_full_game | 0.38 | 0.5391 | 0.3252 | 10.0 | False | -10.0 | -100.0% |
| 5 | T-002 | NBA_full_game | 0.66 | 0.6629 | 0.0674 | 10.0 | False | -10.0 | -100.0% |

## Ranking — event types

| Event type | n | Wins | Win% | Stake $ | PnL $ | ROI | Brier |
|---|---|---|---|---|---|---|---|
| NFL_full_game | 1 | 1 | 100.0% | 10.00 | 7.00 | 70.0% | 0.1812 |
| NBA_full_game | 4 | 2 | 50.0% | 40.00 | -11.00 | -27.5% | 0.2703 |

## Every opportunity — reasoning (accepted AND rejected)

### T-001 — NBA_full_game — SYN-BOS vs SYN-NYK
- Status: **PAPER_TRADE_ACCEPTED_1UNIT** Settlement: `SETTLED`
- Model: A p=0.6235  B p=0.2983  **disagreement=0.3252**  blend(underneath)=0.4609  market_p=0.62 prior_adj=0.5404
- Gates: 7/9 applicable gates passed (78% vs required 75%); hard gates pass -> TRADE ALLOWED (subject to demo execution check)
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **pass** (Positive EV after fees/spread): model_p=0.539 market_p=0.380 exp_fee≈0.0165 EV/contract=+0.1426. [value=0.1426]
  - `G03` **fail** (Two-estimator agreement): Disagreement=0.325 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.3252]
  - `G04` **pass** (Simulation uncertainty & sample size): MC SE=0.0072 (<=0.03 required), effective n=58 (min 30). [value={'se': 0.0072, 'n': 58}]
  - `G05` **fail** (Luck z-score inside noise band): luck_z=+3.80; OUTSIDE |z|>=2 band — refuse to lean on this team. [value=3.797]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **pass** (Liquidity: spread & volume): spread=0.03 (max 0.06), vol24h=4200 (min 10). [value={'spread': 0.03, 'volume_24h': 4200}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.159. Provisional only. [value=0.1591]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=1d away=2d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

### T-002 — NBA_full_game — SYN-DEN vs SYN-LAL
- Status: **PAPER_TRADE_ACCEPTED_1UNIT** Settlement: `SETTLED`
- Model: A p=0.6966  B p=0.6292  **disagreement=0.0674**  blend(underneath)=0.6629  market_p=0.66 prior_adj=0.6615
- Gates: 7/9 applicable gates passed (78% vs required 75%); hard gates pass -> TRADE ALLOWED (subject to demo execution check)
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **fail** (Positive EV after fees/spread): model_p=0.663 market_p=0.660 exp_fee≈0.0157 EV/contract=-0.0128. [value=-0.0128]
  - `G03` **pass** (Two-estimator agreement): Disagreement=0.067 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.0674]
  - `G04` **pass** (Simulation uncertainty & sample size): MC SE=0.0076 (<=0.03 required), effective n=58 (min 30). [value={'se': 0.0076, 'n': 58}]
  - `G05` **pass** (Luck z-score inside noise band): luck_z=+0.46; inside |z|<2 noise band. [value=0.457]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **fail** (Liquidity: spread & volume): spread=0.09 (max 0.06), vol24h=3100 (min 10). [value={'spread': 0.09, 'volume_24h': 3100}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.003. Provisional only. [value=0.0029]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=2d away=2d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

### T-003 — NBA_full_game — SYN-OKC vs SYN-DAL
- Status: **PAPER_TRADE_ACCEPTED_1UNIT** Settlement: `SETTLED`
- Model: A p=0.6952  B p=0.65  **disagreement=0.0452**  blend(underneath)=0.6726  market_p=0.74 prior_adj=0.7063
- Gates: 8/9 applicable gates passed (89% vs required 75%); hard gates pass -> TRADE ALLOWED (subject to demo execution check)
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **fail** (Positive EV after fees/spread): model_p=0.673 market_p=0.740 exp_fee≈0.0135 EV/contract=-0.0809. [value=-0.0809]
  - `G03` **pass** (Two-estimator agreement): Disagreement=0.045 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.0452]
  - `G04` **pass** (Simulation uncertainty & sample size): MC SE=0.0075 (<=0.03 required), effective n=58 (min 30). [value={'se': 0.0075, 'n': 58}]
  - `G05` **pass** (Luck z-score inside noise band): luck_z=+1.71; inside |z|<2 noise band. [value=1.706]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **pass** (Liquidity: spread & volume): spread=0.02 (max 0.06), vol24h=5200 (min 10). [value={'spread': 0.02, 'volume_24h': 5200}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.067. Provisional only. [value=0.0674]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=3d away=3d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

### T-004 — NFL_full_game — SYN-KC vs SYN-PHI
- Status: **PAPER_TRADE_ACCEPTED_1UNIT** Settlement: `SETTLED`
- Model: A p=0.6101  B p=0.5385  **disagreement=0.0716**  blend(underneath)=0.5743  market_p=0.58 prior_adj=0.5772
- Gates: 7/9 applicable gates passed (78% vs required 75%); hard gates pass -> TRADE ALLOWED (subject to demo execution check)
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **fail** (Positive EV after fees/spread): model_p=0.574 market_p=0.580 exp_fee≈0.0171 EV/contract=-0.0228. [value=-0.0228]
  - `G03` **pass** (Two-estimator agreement): Disagreement=0.072 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.0716]
  - `G04` **fail** (Simulation uncertainty & sample size): MC SE=0.0079 (<=0.03 required), effective n=14 (min 30). [value={'se': 0.0079, 'n': 14}]
  - `G05` **pass** (Luck z-score inside noise band): luck_z=+1.64; inside |z|<2 noise band. [value=1.636]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **pass** (Liquidity: spread & volume): spread=0.03 (max 0.06), vol24h=6800 (min 10). [value={'spread': 0.03, 'volume_24h': 6800}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.006. Provisional only. [value=0.0057]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=6d away=6d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

### T-005 — NFL_full_game — SYN-BUF vs SYN-MIA
- Status: **REJECTED_BY_GATES (counterfactual tracked, no stake)** Settlement: `SETTLED`
- Model: A p=0.6243  B p=0.5667  **disagreement=0.0576**  blend(underneath)=0.5955  market_p=0.63 prior_adj=0.6128
- Gates: 6/9 applicable gates passed (67% vs required 75%); hard gates pass -> NO TRADE
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **fail** (Positive EV after fees/spread): model_p=0.596 market_p=0.630 exp_fee≈0.0163 EV/contract=-0.0508. [value=-0.0508]
  - `G03` **pass** (Two-estimator agreement): Disagreement=0.058 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.0576]
  - `G04` **fail** (Simulation uncertainty & sample size): MC SE=0.0078 (<=0.03 required), effective n=14 (min 30). [value={'se': 0.0078, 'n': 14}]
  - `G05` **pass** (Luck z-score inside noise band): luck_z=+0.94; inside |z|<2 noise band. [value=0.94]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **fail** (Liquidity: spread & volume): spread=0.12 (max 0.06), vol24h=2400 (min 10). [value={'spread': 0.12, 'volume_24h': 2400}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.034. Provisional only. [value=0.0345]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=6d away=6d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

### T-006 — NBA_full_game — SYN-NYK vs SYN-BOS
- Status: **PAPER_TRADE_ACCEPTED_1UNIT** Settlement: `SETTLED`
- Model: A p=0.5457  B p=0.442  **disagreement=0.1037**  blend(underneath)=0.4938  market_p=0.41 prior_adj=0.4519
- Gates: 7/9 applicable gates passed (78% vs required 75%); hard gates pass -> TRADE ALLOWED (subject to demo execution check)
  - `G01` **pass** (Data freshness & provenance): Official data age=0.0h within limit; provenance manifest present. [value=0.0]
  - `G02` **fail** (Positive EV after fees/spread): model_p=0.506 market_p=0.590 exp_fee≈0.0169 EV/contract=-0.1007. [value=-0.1007]
  - `G03` **pass** (Two-estimator agreement): Disagreement=0.104 (threshold 0.15). Disagreement is the headline confidence signal. [value=0.1037]
  - `G04` **pass** (Simulation uncertainty & sample size): MC SE=0.0079 (<=0.03 required), effective n=58 (min 30). [value={'se': 0.0079, 'n': 58}]
  - `G05` **fail** (Luck z-score inside noise band): luck_z=+2.49; OUTSIDE |z|>=2 band — refuse to lean on this team. [value=2.491]
  - `G06` **pass** (Injury availability verified & adjusted): Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B. [value={'verified': True, 'adjusted': True}]
  - `G07` **pass** (Liquidity: spread & volume): spread=0.04 (max 0.06), vol24h=3900 (min 10). [value={'spread': 0.04, 'volume_24h': 3900}]
  - `G08` **pass** (Rest/back-to-back/3-in-4 & travel accounted): Rest computed from official schedule; travel distance from arena-coordinate table (haversine). [value={'rest': True, 'travel': True}]
  - `G09` **na** (Market-anchored prior calibrated by OOS log-loss): Uncalibrated (no OOS log-loss yet); |model-market|=0.084. Provisional only. [value=0.0838]
  - `G10` **pass** (Risk limits, duplicate & demo-only guard): No duplicate; demo host only; price sane; within 1-unit exposure limits. [value={'duplicate': False, 'demo_only': True}]
- Extra: Injury flow scenario: SYN-STAR-A out (minutes_share=0) vs healthy swing=0.253 (game 1 only). Rest/travel: travel_km_diff(away-home)=0; rest home=2d away=1d b2b_home=False b2b_away=False 3in4_home=False 3in4_away=False

## Projections (safe to publish now — NOT bets)

- SYN-BOS vs SYN-NYK: **disagreement=0.3252** | blend underneath=0.4609 | A=0.6235 B=0.2983 | luck_z_home=3.797 outside_band=True
- SYN-DEN vs SYN-LAL: **disagreement=0.0674** | blend underneath=0.6629 | A=0.6966 B=0.6292 | luck_z_home=0.457 outside_band=False
- SYN-OKC vs SYN-DAL: **disagreement=0.0452** | blend underneath=0.6726 | A=0.6952 B=0.65 | luck_z_home=1.706 outside_band=False
- SYN-KC vs SYN-PHI: **disagreement=0.0716** | blend underneath=0.5743 | A=0.6101 B=0.5385 | luck_z_home=1.636 outside_band=False
- SYN-BUF vs SYN-MIA: **disagreement=0.0576** | blend underneath=0.5955 | A=0.6243 B=0.5667 | luck_z_home=0.94 outside_band=False
- SYN-NYK vs SYN-BOS: **disagreement=0.1037** | blend underneath=0.4938 | A=0.5457 B=0.442 | luck_z_home=2.491 outside_band=True

## Time-and-price (sharp moves ≥ $0.10)

- `SYN-KXNBAGAME-BOSNYK` 0.47 → 0.58 (Δ+0.11) 2026-12-25T11:00:00Z→2026-12-25T12:00:00Z news: NEWS_LINK_REQUIRED 
- Series `SYN-KXNBAGAME-BOSNYK`: ticks=25 first=0.54 last=0.55 corr(sec-to-close,price)=-0.3579 sd=0.0403
- Series `SYN-KXHIGHNY-REALWEATHER`: ticks=25 first=0.42 last=0.31 corr(sec-to-close,price)=0.91 sd=0.0497
- Series `SYN-KXBTCD`: ticks=25 first=0.49 last=0.4 corr(sec-to-close,price)=0.6811 sd=0.0228

## Weather markets — forecast vs actual vs price

- `SYN-KXHIGHNY-2026-12-25` final_fc=43.0°F actual=45 error=2.0 corr(|rev|,|Δprice|)=0.9791 revisions=[{'from': '2026-12-24T12:00:00Z', 'to': '2026-12-24T18:00:00Z', 'forecast_revision_f': 3.0, 'price_move_usd': 0.14}, {'from': '2026-12-24T18:00:00Z', 'to': '2026-12-25T06:00:00Z', 'forecast_revision_f': 3.0, 'price_move_usd': 0.17}, {'from': '2026-12-25T06:00:00Z', 'to': '2026-12-25T12:00:00Z', 'forecast_revision_f': -1.0, 'price_move_usd': -0.03}] — Compare final forecast error to settlement band; large revisions with no price move = lagged market; price move with no revision = look for non-forecast news (flag, verify URL).
- `SYN-KXHIGHCHI-2026-12-25` final_fc=34.0°F actual=33 error=-1.0 corr(|rev|,|Δprice|)=0.0 revisions=[{'from': '2026-12-24T12:00:00Z', 'to': '2026-12-25T06:00:00Z', 'forecast_revision_f': -1.0, 'price_move_usd': 0.03}, {'from': '2026-12-25T06:00:00Z', 'to': '2026-12-25T12:00:00Z', 'forecast_revision_f': 5.0, 'price_move_usd': 0.14}] — Compare final forecast error to settlement band; large revisions with no price move = lagged market; price move with no revision = look for non-forecast news (flag, verify URL).

## Questions to answer to significantly increase performance

1. 1 opportunities were rejected by gates — what were their would-be outcomes? (counterfactual tracking is required to know if gates help or hurt; log outcome of every rejected signal.)
2. 1 trade(s) had estimator disagreement >0.15 — did disagreement predict losses? What data (pace, injuries, rest) explains each divergence?
3. 2 trade(s) exceeded 0.06 spread — what would ROI be net of realistic fills at ask (not mid)? Should min-volume rise?
4. 1 sharp moves ≥$0.10 detected — how many have VERIFIED news links vs NEWS_LINK_REQUIRED? What led price: forecast/schedule news or flow?
5. What is measured OOS log-loss of model vs market per event type (need ≥30 settled per type before trusting the market-anchor weight)?
6. Are Kalshi demo fills at the quoted ask with realistic partial fills, or is paper ROI overstating edge by assuming mid-price fills?
7. Which single gate has the largest win-rate lift (pass vs fail buckets) — and which gate is dead weight that should be removed per docs/06 rules?
8. For 9-of-last-10 player props: does the streak persist OOS, or is it selection on noise? What is the base rate of 9/10 streaks by chance?

## Lessons & limitations
See docs/05_limitations_manual_review.md and docs/13_flagged_for_review.md. Paper/synthetic rows are labelled; no real-money trade is ever placed; demo orders require secrets + ENABLE_LIVE_DEMO=1 in GitHub Actions.
