# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 session sh0c8e5cc2

_Generated 2026-12-29T02:41:57.139340+00:00 by `savehumanity/kalshi40_0c8e5cc2.py` (read-only on DB, demo-only, no network). GitHub claim #298._

## Headline findings (all figures realized, not model-implied)

1. **Resolutions union unlocks real settlement.** DB rows 600 + archive rows 686 are disjoint → **1286 verified outcomes**, conflicts: 0. Result mix: {'yes': 339, 'no': 947}.
2. **Trades realized (fee-adjusted): 9 trades, net $2.75 on stake $21.24 (ROI 0.13).** Closed trades keep stored exit PnL minus estimated taker fees; executed+resolved trades are held-to-settlement at Kalshi/ESPN verified outcomes; resting trades excluded (unfilled).
3. **Emitting guards on real outcomes:** CURRENT-GUARDS replica config (v2 hard set incl. AGREEMENT, px>=0.10 -- stricter than the v1 guards the Dec25-27 BETs actually passed under) (k>=8, hard prov+risk+agree, EV>=0.03, dis<=0.15, px>=0.10) would have taken **n=1** outcome-known signals: win rate 0.00, net $-2.56, ROI -1.04 (train n=0 ROI —; test n=1 ROI -1.04). Bootstrap ROI 95% CI [—, —], P(ROI>0)=—.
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
6. **Price-time walk-forward (v5 measurement; v1-v4 superseded):** per-horizon datasets T-24h n=16, T-6h n=82, T-1h n=145 (train 72 / test 73), T-15m n=184. Frozen selections: T-6h/level → band[0.02, 0.98] (train ROI -0.06, test ROI -0.04, test n=24); T-1h/level → band[0.02, 0.98] (train ROI -0.79, test ROI -0.05, test n=58); T-15m/level → band[0.2, 0.4] (train ROI -0.40, test ROI -0.31, test n=14). v5 test scores are exploratory-confirmatory (v1-v4 aggregates were seen before the v5 freeze; v1-v3 NO-side figures were sign-flipped by a net_per_contract bug, v2-v4 used non-strict mids -- all superseded).
7. **Market calibration at T-1h:** n=145, Brier 0.180, logloss 0.515, ECE 0.141. Jump continuation (|Δ|>=0.10 T-6h→T-1h): 1.0 of n=9.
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
| T-24h | 16 | 0.179 | 0.545 | 0.268 |
| T-6h | 82 | 0.279 | 0.927 | 0.196 |
| T-1h | 145 | 0.180 | 0.515 | 0.141 |
| T-15m | 184 | 0.251 | 0.778 | 0.211 |

By category at T-1h:
- Weather: n=51, Brier 0.026, logloss 0.117
- NBA: n=36, Brier 0.238, logloss 0.682
- Crypto: n=34, Brier 0.340, logloss 0.899
- NFL: n=24, Brier 0.191, logloss 0.568

## Estimator replay on ESPN finals (LOOKAHEAD-FLAGGED)

_team_stats snapshot post-dates these finals (Tier-B full-season); replay measures estimator plumbing, NOT out-of-sample skill. n_games=25. A Brier 0.222 / logloss 0.630; B 0.218 / 0.628; C 0.220 / 0.624; blendAB 0.218 / 0.625; market_last 0.203 / 0.726 (n=14); margin MAE (A) 10.9 pts._

## Price-time study (frozen preregistration, walk-forward)

- Preregistration: `strategies/prereg/PREREG_KALSHI40_sh0c8e5cc2__v5.json` sha256 `7f13404e8e156368…` (frozen before test-half scoring; already_frozen=False)
- Dataset sizes (v2, per-horizon freshness windows): {'T-24h': {'n': 16, 'n_train': 8, 'n_test': 8}, 'T-6h': {'n': 82, 'n_train': 41, 'n_test': 41}, 'T-1h': {'n': 145, 'n_train': 72, 'n_test': 73}, 'T-15m': {'n': 184, 'n_train': 92, 'n_test': 92}, 'momentum': {'T-24h->T-6h': {'n': 1}, 'T-6h->T-1h': {'n': 54}}} of 1286 resolved / 612 with any ticks (478565 gz rows scanned). T-1h mix: {'NBA': 36, 'NFL': 24, 'Weather': 51, 'Crypto': 34}
- **v1 measurement SUPERSEDED** (payload/report `__v1-superseded` preserved): dead-book last=1.0 placeholders and post-settlement rows poisoned v1 horizons (v1 T-1h Brier 0.411 / logloss 6.978 was a measurement artefact, both legs of a game simultaneously 'priced' 1.0). Do not cite v1 price-time numbers.
### Horizon T-24h
- [baseline] ALWAYS_YES: train n=7 ROI -0.13 | test n=7 ROI 0.51 net $1.65
- [baseline] ALWAYS_NO: train n=6 ROI -0.02 | test n=7 ROI -0.51 net $-1.99
- [baseline] FAVORITE: train n=6 ROI 0.49 | test n=7 ROI 0.11 net $0.47
- [baseline] UNDERDOG: train n=7 ROI -1.05 | test n=7 ROI -0.30 net $-0.82
- [level] band[0.02, 0.2]: train n=0 ROI — | test n=0 ROI — net $0.00
- [level] band[0.2, 0.4]: train n=4 ROI -1.05 | test n=3 ROI 0.88 net $0.91
- [level] band[0.4, 0.6]: train n=0 ROI — | test n=3 ROI 0.23 net $0.36
- [level] band[0.6, 0.8]: train n=3 ROI 0.46 | test n=1 ROI 0.61 net $0.37
- [level] band[0.8, 0.98]: train n=0 ROI — | test n=0 ROI — net $0.00
- [level] band[0.02, 0.98]: train n=7 ROI -0.13 | test n=7 ROI 0.51 net $1.65
### Horizon T-6h
- [baseline] ALWAYS_YES: train n=38 ROI -0.06 | test n=32 ROI -0.42 net $-8.33
- [baseline] ALWAYS_NO: train n=33 ROI -0.07 | test n=24 ROI -0.04 net $-0.53
- [baseline] FAVORITE: train n=34 ROI -0.02 | test n=32 ROI -0.19 net $-4.70
- [baseline] UNDERDOG: train n=37 ROI -0.19 | test n=24 ROI -0.53 net $-4.16
- [level] band[0.02, 0.2]: train n=4 ROI 2.94 | test n=1 ROI -1.06 net $-0.20
- [level] band[0.2, 0.4]: train n=11 ROI 0.18 | test n=7 ROI -0.52 net $-0.96
- [level] band[0.4, 0.6]: train n=9 ROI 0.05 | test n=8 ROI -0.04 net $-0.18
- [level] band[0.6, 0.8]: train n=6 ROI -0.32 | test n=7 ROI 0.13 net $0.70
- [level] band[0.8, 0.98]: train n=1 ROI -1.00 | test n=1 ROI 0.21 net $0.17
- [level] band[0.02, 0.98]: train n=31 ROI -0.06 | test n=24 ROI -0.04 net $-0.48
### Horizon T-1h
- [baseline] ALWAYS_YES: train n=53 ROI -0.77 | test n=66 ROI -0.06 net $-1.44
- [baseline] ALWAYS_NO: train n=15 ROI -0.05 | test n=50 ROI -0.06 net $-1.69
- [baseline] FAVORITE: train n=37 ROI -0.67 | test n=50 ROI 0.18 net $6.17
- [baseline] UNDERDOG: train n=31 ROI -0.39 | test n=66 ROI -0.56 net $-9.29
- [level] band[0.02, 0.2]: train n=7 ROI -1.06 | test n=12 ROI -1.06 net $-1.35
- [level] band[0.2, 0.4]: train n=7 ROI -0.13 | test n=17 ROI -0.23 net $-1.15
- [level] band[0.4, 0.6]: train n=16 ROI -0.78 | test n=13 ROI 0.01 net $0.07
- [level] band[0.6, 0.8]: train n=18 ROI -0.94 | test n=13 ROI 0.19 net $1.72
- [level] band[0.8, 0.98]: train n=3 ROI -0.63 | test n=3 ROI -0.25 net $-0.64
- [level] band[0.02, 0.98]: train n=51 ROI -0.79 | test n=58 ROI -0.05 net $-1.35
### Horizon T-15m
- [baseline] ALWAYS_YES: train n=85 ROI -0.65 | test n=80 ROI -0.23 net $-7.85
- [baseline] ALWAYS_NO: train n=38 ROI -0.08 | test n=54 ROI -0.12 net $-3.80
- [baseline] FAVORITE: train n=72 ROI -0.44 | test n=64 ROI -0.01 net $-0.31
- [baseline] UNDERDOG: train n=51 ROI -0.54 | test n=70 ROI -0.68 net $-11.35
- [level] band[0.02, 0.2]: train n=9 ROI 0.04 | test n=18 ROI -0.58 net $-1.21
- [level] band[0.2, 0.4]: train n=20 ROI -0.40 | test n=14 ROI -0.31 net $-1.24
- [level] band[0.4, 0.6]: train n=22 ROI -0.69 | test n=15 ROI 0.11 net $0.89
- [level] band[0.6, 0.8]: train n=14 ROI -0.82 | test n=12 ROI 0.15 net $1.31
- [level] band[0.8, 0.98]: train n=19 ROI -0.65 | test n=4 ROI 0.10 net $0.36
- [level] band[0.02, 0.98]: train n=84 ROI -0.65 | test n=63 ROI 0.00 net $0.12
### Momentum (pair datasets, execution at later horizon)
- T-24h->T-6h: n=1 (train 0 / test 1)
  - ['T-24h', 'T-6h'] follow@0.1: train n=0 ROI — | test n=1 ROI -1.01 net $-0.93
  - ['T-24h', 'T-6h'] fade@0.1: train n=0 ROI — | test n=1 ROI 8.03 net $0.88
- T-6h->T-1h: n=54 (train 27 / test 27)
  - ['T-6h', 'T-1h'] follow@0.1: train n=6 ROI 0.23 | test n=2 ROI 0.16 net $0.27
  - ['T-6h', 'T-1h'] fade@0.1: train n=7 ROI -1.05 | test n=2 ROI -1.06 net $-0.35

## Rejected-opportunity analysis

Outcome-known REJECT signals: 41 of 51. Their counterfactual net at ladder stakes is inside the tournament (looser k rows) — the k-sweep above is exactly the rejected-opportunity curve: k=3 admits the most rejected signals; compare its realized ROI row before loosening any emitting guard.

## Correlations & lessons

- The two resolution sources disagree with NOTHING (0 conflicts on 0 overlap): they are complementary polls, so neither alone was complete. Ingest must union poll archives, not only the live DB sweep.
- Dead-book quotes dominate raw mids (markets table: 35,899/37,472 mids NULL; bid0/ask0 28,268). Any price statistic computed on stored `yes_mid` without `usable_yes_price` is fiction; this session recomputed everywhere.
- Simulations table holds only seed games (56 rows / 4 games): slate MC was never persisted (cf. #277/#296). Stored `signals.model_prob` + gates are the auditable record; calibration uses those, not recomputation.
- ESPN feeds carried 50 hashed finals for days while `games.verified=0`: the linker, not the data, was the bottleneck. Linking by (date, team-pair) is robust to club-code variants (GS/GSW) that ticker parsing is not.

## Limitations carried (do not over-read)

- Archive resolution anchors are poll-detection times, lagging true close by minutes-to-hours; T-15m features for archive-anchored tickers may sit closer to settlement than labelled. T-24h/T-6h/T-1h are far less sensitive.
- Measurement versions: v1 (dead-book last=1.0 placeholders) and v2 (archive anchors after settlement) and v3 (NO-side PnL sign flip in net_per_contract) are SUPERSEDED; payloads preserved as __v1-superseded/__v3-superseded. Only v4 numbers in this report may be cited. The sign bug was caught by unit tests pinning net_per_contract against net_binary_pnl (all 4 side x outcome combos).
- Price-time verdict (v4): every baseline and every train-selected level band loses after spread+fees in test half; >=10c momentum continuation is 9/10 jumps but only 8 executable follow bets in-sample -- a hypothesis for prospective collection, NOT a strategy. Demo-market prices are overconfident at 0.6-0.9 (T-1h bucket freq 0.43/0.54/0.29 vs mean_p 0.63/0.76/0.85).
- Counterfactual REJECT stakes assume the signal-time ask was executable for the full ladder size; no queue/impact model. Directionally honest, not fills.
- Multiple-comparison inflation: 864 tournament configs + price-time grid on n=51/145 outcomes; top rows are hypotheses for a prospective holdout, never promotions.
- Sandbox egress reaches only GitHub/PyPI: no live Kalshi/ESPN refresh this session (HTTP 000 probes). Live cycle remains the Actions workflow's job.

