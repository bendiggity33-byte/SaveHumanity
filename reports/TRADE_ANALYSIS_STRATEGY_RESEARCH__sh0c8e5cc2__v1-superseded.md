# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 session sh0c8e5cc2

_Generated 2026-12-29T02:39:26.630835+00:00 by `savehumanity/kalshi40_0c8e5cc2.py` (read-only on DB, demo-only, no network). GitHub claim #298._

## Headline findings (all figures realized, not model-implied)

1. **Resolutions union unlocks real settlement.** DB rows 600 + archive rows 686 are disjoint → **1286 verified outcomes**, conflicts: 0. Result mix: {'yes': 339, 'no': 947}.
2. **Trades realized (fee-adjusted): 9 trades, net $2.75 on stake $21.24 (ROI 0.13).** Closed trades keep stored exit PnL minus estimated taker fees; executed+resolved trades are held-to-settlement at Kalshi/ESPN verified outcomes; resting trades excluded (unfilled).
3. **Emitting guards on real outcomes:** stored BET replica config (k>=8, hard prov+risk+agree, EV>=0.03, dis<=0.15, px>=0.10) would have taken **n=1** outcome-known signals: win rate 0.00, net $-2.56, ROI -1.04 (train n=0 ROI —; test n=1 ROI -1.04). Bootstrap ROI 95% CI [—, —], P(ROI>0)=—.
4. **Gate-count sweep at emitting thresholds (real outcomes):**
   - k>=3: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=4: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=5: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=6: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=7: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=8: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=9: n=1, win 0.00, net $-2.56, ROI -1.04
   - k>=10: n=1, win 0.00, net $-2.56, ROI -1.04
5. **Walk-forward stable configs: 0 of 864 tested** (both halves ROI>0, n>=5 each). Top test-half ROI configs are in the leaderboard; none is promoted to emitting on this evidence alone (selection across 864 configs inflates test ROI; require a fresh prospective holdout).
6. **Price-time walk-forward:** dataset n=252 resolved tickers (train 126 / test 126). Frozen selections: T-24h/level → band[0.02, 0.98] (train ROI -0.21, test ROI -0.12, test n=49); T-6h/level → band[0.02, 0.98] (train ROI -0.21, test ROI -0.07, test n=43); T-1h/level → band[0.02, 0.98] (train ROI -0.28, test ROI -0.06, test n=28); T-15m/level → band[0.02, 0.98] (train ROI -0.28, test ROI -0.22, test n=25)
7. **Market calibration at T-1h:** n=252, Brier 0.411, logloss 6.978, ECE 0.399. Jump continuation (|Δ|>=0.10 T-6h→T-1h): 0.8182 of n=11.
8. **Stored model_prob calibration:** n=51, Brier 0.205, logloss 0.600, ECE 0.154 (market_prob comparator: n=51, Brier 0.214, logloss 0.615).
9. **Duplicate-event exposure (open):** 17 open trades over 15 events; multi-trade events: ['KXNBAGAME-26DEC29MIADAL']. (Historical trades 12/18/19 same-event triple is fixed in code this session; see SUGGESTIONS.)

## Trade-by-trade realized settlement

| # | Ticker | Side | Px | C | Status | Outcome | Won | Hold net $ | Stored PnL $ | Class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 0.020 | 125 | closed | no | False | -2.671 | -1.250 | closed_exit (stored pnl) |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 0.390 | 6 | closed | yes | True | 3.560 | 0.660 | closed_exit (stored pnl) |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 0.360 | 6 | executed | no | False | -2.257 | — | executed_held_to_settlement (verified outcome) |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 0.250 | 10 | executed | no | False | -2.631 | — | executed_held_to_settlement (verified outcome) |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 0.370 | 6 | executed | yes | True | 3.682 | — | executed_held_to_settlement (verified outcome) |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 0.290 | 8 | executed | no | False | -2.435 | — | executed_held_to_settlement (verified outcome) |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 0.350 | 7 | executed | yes | True | 4.439 | — | executed_held_to_settlement (verified outcome) |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 0.270 | 9 | executed | no | False | -2.554 | — | executed_held_to_settlement (verified outcome) |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 0.290 | 8 | executed | yes | True | 5.565 | — | executed_held_to_settlement (verified outcome) |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 0.210 | 11 | executed | — | None | — | — | unresolved |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | yes | 0.350 | 14 | executed | — | None | — | — | unresolved |
| 12 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 0.470 | 10 | executed | — | None | — | — | unresolved |
| 13 | KXNBAGAME-26DEC29PHISAC-SAC | yes | 0.240 | 20 | executed | — | None | — | — | unresolved |
| 14 | KXNBAGAME-26DEC29LACIND-LAC | yes | 0.250 | 40 | executed | — | None | — | — | unresolved |
| 15 | KXNBAGAME-26DEC31MILATL-MIL | yes | 0.280 | 17 | executed | — | None | — | — | unresolved |
| 16 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 0.500 | 10 | executed | — | None | — | — | unresolved |
| 17 | KXNBAGAME-26DEC31LACCLE-LAC | yes | 0.250 | 40 | executed | — | None | — | — | unresolved |
| 18 | KXNBAGAME-26DEC29MIADAL-DAL | no | 0.450 | 5 | resting | — | None | — | — | unresolved |
| 19 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 0.470 | 5 | resting | — | None | — | — | unresolved |

## Strategy realized performance (stored BETs, outcome-known signals)

| Strategy | n outcomes | stored bets | win rate | net $ | ROI | model mean | realized YES rate |
|---|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 51 | 10 | 0.40 | 2.13 | 0.09 | 0.490 | 0.49 |

## Gate tournament (top walk-forward-eligible, by test-half ROI)

_No configuration satisfied the walk-forward stability rule (both halves ROI>0 with n>=5). That is a result, not an error: with outcome-known n=51 the data cannot yet certify any gate configuration as profitable out-of-sample._

## Market calibration by horizon (usable mid vs verified outcome)

| Horizon | n | Brier | Logloss | ECE |
|---|---|---|---|---|
| T-24h | 252 | 0.442 | 7.348 | 0.416 |
| T-6h | 252 | 0.411 | 6.764 | 0.387 |
| T-1h | 252 | 0.411 | 6.978 | 0.399 |
| T-15m | 252 | 0.419 | 7.285 | 0.411 |

By category at T-1h:
- Crypto: n=79, Brier 0.737, logloss 15.007
- Weather: n=70, Brier 0.139, logloss 1.995
- NBA: n=40, Brier 0.203, logloss 1.495
- Commodities: n=25, Brier 0.338, logloss 1.288
- NFL: n=22, Brier 0.182, logloss 1.375
- Finance: n=16, Brier 0.938, logloss 19.428

## Estimator replay on ESPN finals (LOOKAHEAD-FLAGGED)

_team_stats snapshot post-dates these finals (Tier-B full-season); replay measures estimator plumbing, NOT out-of-sample skill. n_games=5. A Brier 0.265 / logloss 0.722; B 0.234 / 0.661; C 0.257 / 0.703; blendAB 0.248 / 0.689; market_last 0.213 / 0.555 (n=5); margin MAE (A) 14.1 pts._

## Price-time study (frozen preregistration, walk-forward)

- Preregistration: `strategies/prereg/PREREG_KALSHI40_sh0c8e5cc2__v1.json` sha256 `fe80a831ffa6917c…` (frozen before test-half scoring; already_frozen=False)
- Dataset: 252 tickers with full T-24h…T-15m coverage of 1286 ∪ 612 with ticks (478565 gz rows scanned). Mix: {'Crypto': 79, 'Weather': 70, 'NBA': 40, 'NFL': 22, 'Finance': 16, 'Commodities': 25}
### Horizon T-24h
- [baseline] ALWAYS_YES: train n=60 ROI -0.22 | test n=69 ROI -0.30 net $-8.66
- [baseline] ALWAYS_NO: train n=50 ROI -0.49 | test n=46 ROI -0.12 net $-2.89
- [baseline] FAVORITE: train n=50 ROI -0.60 | test n=51 ROI -0.48 net $-18.14
- [baseline] UNDERDOG: train n=60 ROI 0.23 | test n=64 ROI 0.42 net $6.60
- [level] band[0.02, 0.2]: train n=24 ROI -1.06 | test n=8 ROI 0.27 net $0.20
- [level] band[0.2, 0.4]: train n=10 ROI -0.11 | test n=15 ROI -0.40 net $-1.84
- [level] band[0.4, 0.6]: train n=9 ROI 0.04 | test n=14 ROI -0.26 net $-2.00
- [level] band[0.6, 0.8]: train n=10 ROI -0.01 | test n=11 ROI 0.12 net $0.98
- [level] band[0.8, 0.98]: train n=2 ROI -0.47 | test n=1 ROI 0.04 net $0.04
- [level] band[0.02, 0.98]: train n=55 ROI -0.21 | test n=49 ROI -0.12 net $-2.63
- [momentum] ['T-6h', 'T-1h'] follow@0.1: train n=0 ROI — | test n=10 ROI -0.20 net $-0.98
- [momentum] ['T-6h', 'T-1h'] fade@0.1: train n=0 ROI — | test n=10 ROI -0.28 net $-1.48
- [momentum] ['T-24h', 'T-6h'] follow@0.1: train n=0 ROI — | test n=17 ROI -0.26 net $-2.42
- [momentum] ['T-24h', 'T-6h'] fade@0.1: train n=0 ROI — | test n=15 ROI 0.07 net $0.42
### Horizon T-6h
- [baseline] ALWAYS_YES: train n=59 ROI -0.21 | test n=71 ROI -0.29 net $-7.44
- [baseline] ALWAYS_NO: train n=48 ROI -0.46 | test n=50 ROI 0.10 net $2.47
- [baseline] FAVORITE: train n=48 ROI -0.58 | test n=49 ROI -0.54 net $-20.78
- [baseline] UNDERDOG: train n=59 ROI 0.24 | test n=72 ROI 1.36 net $15.81
- [level] band[0.02, 0.2]: train n=20 ROI -1.06 | test n=11 ROI -0.21 net $-0.24
- [level] band[0.2, 0.4]: train n=12 ROI -0.23 | test n=8 ROI -0.59 net $-1.26
- [level] band[0.4, 0.6]: train n=9 ROI 0.05 | test n=14 ROI 0.09 net $0.64
- [level] band[0.6, 0.8]: train n=10 ROI -0.01 | test n=4 ROI -0.04 net $-0.12
- [level] band[0.8, 0.98]: train n=2 ROI -0.47 | test n=6 ROI -0.06 net $-0.31
- [level] band[0.02, 0.98]: train n=53 ROI -0.21 | test n=43 ROI -0.07 net $-1.29
- [momentum] ['T-6h', 'T-1h'] follow@0.1: train n=0 ROI — | test n=11 ROI -0.05 net $-0.27
- [momentum] ['T-6h', 'T-1h'] fade@0.1: train n=0 ROI — | test n=10 ROI -0.03 net $-0.17
- [momentum] ['T-24h', 'T-6h'] follow@0.1: train n=0 ROI — | test n=14 ROI -0.59 net $-7.18
- [momentum] ['T-24h', 'T-6h'] fade@0.1: train n=0 ROI — | test n=22 ROI 2.27 net $4.78
### Horizon T-1h
- [baseline] ALWAYS_YES: train n=58 ROI -0.29 | test n=56 ROI -0.37 net $-6.85
- [baseline] ALWAYS_NO: train n=47 ROI -0.52 | test n=36 ROI 0.27 net $4.40
- [baseline] FAVORITE: train n=47 ROI -0.63 | test n=34 ROI -0.62 net $-17.36
- [baseline] UNDERDOG: train n=58 ROI 0.14 | test n=58 ROI 2.21 net $14.92
- [level] band[0.02, 0.2]: train n=20 ROI -1.06 | test n=9 ROI -0.03 net $-0.03
- [level] band[0.2, 0.4]: train n=13 ROI -0.29 | test n=7 ROI -1.05 net $-2.05
- [level] band[0.4, 0.6]: train n=7 ROI -0.17 | test n=4 ROI 0.43 net $0.88
- [level] band[0.6, 0.8]: train n=10 ROI -0.02 | test n=4 ROI 0.36 net $1.04
- [level] band[0.8, 0.98]: train n=2 ROI -0.47 | test n=4 ROI -0.16 net $-0.55
- [level] band[0.02, 0.98]: train n=52 ROI -0.28 | test n=28 ROI -0.06 net $-0.71
- [momentum] ['T-6h', 'T-1h'] follow@0.1: train n=0 ROI — | test n=4 ROI -0.42 net $-1.41
- [momentum] ['T-6h', 'T-1h'] fade@0.1: train n=0 ROI — | test n=4 ROI 1.84 net $1.27
- [momentum] ['T-24h', 'T-6h'] follow@0.1: train n=0 ROI — | test n=9 ROI -0.74 net $-5.49
- [momentum] ['T-24h', 'T-6h'] fade@0.1: train n=0 ROI — | test n=18 ROI 1.79 net $3.15
### Horizon T-15m
- [baseline] ALWAYS_YES: train n=58 ROI -0.29 | test n=53 ROI -0.49 net $-8.34
- [baseline] ALWAYS_NO: train n=47 ROI -0.52 | test n=32 ROI 0.26 net $3.66
- [baseline] FAVORITE: train n=47 ROI -0.63 | test n=30 ROI -0.69 net $-17.19
- [baseline] UNDERDOG: train n=58 ROI 0.14 | test n=55 ROI 2.02 net $12.51
- [level] band[0.02, 0.2]: train n=20 ROI -1.06 | test n=8 ROI -1.06 net $-1.01
- [level] band[0.2, 0.4]: train n=13 ROI -0.29 | test n=7 ROI -1.05 net $-2.05
- [level] band[0.4, 0.6]: train n=7 ROI -0.17 | test n=4 ROI 0.43 net $0.88
- [level] band[0.6, 0.8]: train n=10 ROI -0.02 | test n=3 ROI 0.31 net $0.70
- [level] band[0.8, 0.98]: train n=2 ROI -0.47 | test n=3 ROI -0.27 net $-0.72
- [level] band[0.02, 0.98]: train n=52 ROI -0.28 | test n=25 ROI -0.22 net $-2.20
- [momentum] ['T-6h', 'T-1h'] follow@0.1: train n=0 ROI — | test n=4 ROI -0.42 net $-1.41
- [momentum] ['T-6h', 'T-1h'] fade@0.1: train n=0 ROI — | test n=4 ROI 1.84 net $1.27
- [momentum] ['T-24h', 'T-6h'] follow@0.1: train n=0 ROI — | test n=9 ROI -0.74 net $-5.49
- [momentum] ['T-24h', 'T-6h'] fade@0.1: train n=0 ROI — | test n=18 ROI 1.79 net $3.15

## Rejected-opportunity analysis

Outcome-known REJECT signals: 41 of 51. Their counterfactual net at ladder stakes is inside the tournament (looser k rows) — the k-sweep above is exactly the rejected-opportunity curve: k=3 admits the most rejected signals; compare its realized ROI row before loosening any emitting guard.

## Correlations & lessons

- The two resolution sources disagree with NOTHING (0 conflicts on 0 overlap): they are complementary polls, so neither alone was complete. Ingest must union poll archives, not only the live DB sweep.
- Dead-book quotes dominate raw mids (markets table: 35,899/37,472 mids NULL; bid0/ask0 28,268). Any price statistic computed on stored `yes_mid` without `usable_yes_price` is fiction; this session recomputed everywhere.
- Simulations table holds only seed games (56 rows / 4 games): slate MC was never persisted (cf. #277/#296). Stored `signals.model_prob` + gates are the auditable record; calibration uses those, not recomputation.
- ESPN feeds carried 50 hashed finals for days while `games.verified=0`: the linker, not the data, was the bottleneck. Linking by (date, team-pair) is robust to club-code variants (GS/GSW) that ticker parsing is not.

## Limitations carried (do not over-read)

- Archive resolution anchors are poll-detection times, lagging true close by minutes-to-hours; T-15m features for archive-anchored tickers may sit closer to settlement than labelled. T-24h/T-6h/T-1h are far less sensitive.
- Counterfactual REJECT stakes assume the signal-time ask was executable for the full ladder size; no queue/impact model. Directionally honest, not fills.
- Multiple-comparison inflation: 864 tournament configs + price-time grid on n=51/252 outcomes; top rows are hypotheses for a prospective holdout, never promotions.
- Sandbox egress reaches only GitHub/PyPI: no live Kalshi/ESPN refresh this session (HTTP 000 probes). Live cycle remains the Actions workflow's job.

