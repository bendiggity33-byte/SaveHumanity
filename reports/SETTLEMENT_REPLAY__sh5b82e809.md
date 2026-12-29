# Settlement Replay — realized ROI vs Kalshi resolutions (sh5b82e809)

- Frozen spec: `SH-5B82E809-SETTLEMENT-REPLAY-v2` sha256 `822066b544b26e190e7e2293f75bee6a963b14f82a0ef011e233a07f96ad5d33` (written before any outcome join; see `strategies_prereg/`)
- DB sha256 at run: `dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c` — DEVIATION: main DB sha256 at run dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c != frozen 50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa; finals DB sha256 at run 4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33 != frozen 8d4e4f2736f74d89fd0f25123f94e592abad2b389fab0268fcfd69acedd32c89
- Fee assumption: 0.07 * price*(1-price) per contract (project frozen assumption, labeled ASSUMED; gross shown alongside net)
- Settlement sources: resolutions, finals (S1 Kalshi resolution > S3 main-DB final > S2 ESPN finals DB; first match wins). Staking: real 1-unit ladder replay (`confidence_tier_units` + `order_plan`).

- v1 record (single-source S1 only): **0/243 signals settled** — the generic settled sweep captured zero KXNBAGAME moneyline resolutions (crowded out by FX 15M/hourly series). v2 adds S3/S2 finals under frozen linkage rules; v1 output remains in git history (`SETTLEMENT_REPLAY__sh5b82e809.md` at the v1 commit) and its zero-coverage result is the reason v2 exists.

## Coverage (frozen join rules)

| class | n |
|---|---:|
| signals_total | 297 |
| settled | 51 |
| seed_excluded | 120 |
| unresolved_no_evidence | 126 |

### Per-source breakdown (settled pool)

| source | n | win_rate | net $ (1 contract each) |
|---|---:|---:|---:|
| S1_kalshi_resolution | 51 | 0.490 | -1.33 |

## Per-contract baseline (ALL settled signals, 1 contract each)

- n=51 win_rate=0.490 gross/contract=$-0.0108 net/contract=$-0.0260 (1-contract totals: gross $-0.55, net $-1.33)

## STORED-BET baseline (signals actually emitted as BET, ladder stakes replayed)

- n_bets=10 (skipped_no_contracts=0) win_rate=0.4 total_net=$+2.13 total_gross=$+3.30 fees=$1.17 cost=$23.70 ROI_on_cost=9.01% max_drawdown=$7.45 t=0.2261 p=0.826175
- Per-ticker dedup sensitivity (first signal per ticker): n=10 net=$+2.13 ROI=9.01%

## Gate-configuration grid — REALIZED settlement (144 frozen configs)

Ranked: STABLE (n>=3 and net>0 in both walk-forward halves) first, then total net PnL. Full grid is in the JSON payload; top 20 shown. Bonferroni alpha over 144 configs = 0.000347.

| # | config | n | win% | net $ | ROI% | maxDD $ | t | p | stable | sig* |
|---:|---|---:|---:|---:|---:|---:|---:|---:|:--:|:--:|
| 1 | k5|prov+risk|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 2 | k5|prov+risk|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 3 | k6|prov+risk|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 4 | k6|prov+risk|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 5 | k7|prov+risk|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 6 | k7|prov+risk|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 7 | k8|prov+risk|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 8 | k8|prov+risk|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 9 | k5|market-hard|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 10 | k5|market-hard|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 11 | k6|market-hard|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 12 | k6|market-hard|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 13 | k7|market-hard|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 14 | k7|market-hard|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 15 | k8|market-hard|ev0.0|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 16 | k8|market-hard|ev0.03|disNone|px0.1 | 9 | 44.4 | +4.81 | 22.67% | 7.45 | 0.4643 | 0.654806 | no | no |
| 17 | k9|prov+risk|ev0.0|disNone|px0.1 | 6 | 50.0 | +4.05 | 28.36% | 5.19 | 0.507 | 0.633717 | no | no |
| 18 | k9|prov+risk|ev0.03|disNone|px0.1 | 6 | 50.0 | +4.05 | 28.36% | 5.19 | 0.507 | 0.633717 | no | no |
| 19 | k9|market-hard|ev0.0|disNone|px0.1 | 6 | 50.0 | +4.05 | 28.36% | 5.19 | 0.507 | 0.633717 | no | no |
| 20 | k9|market-hard|ev0.03|disNone|px0.1 | 6 | 50.0 | +4.05 | 28.36% | 5.19 | 0.507 | 0.633717 | no | no |

*sig = Bonferroni-significant across the 144-config grid. Configs admitting zero settled bets: 0/144 (names in JSON).
- STABLE configs: 0; net-positive configs: 40/144 with bets; Bonferroni-significant: 0.

## Calibration (settled signals)

- Brier model=0.2048 (n=51) vs market=0.2138 (n=51) — lower is better.
- Effective sample: settled signals span 14 distinct games / 27 distinct tickers (signals repeat across cycles and both legs of an event are emitted). Calibration buckets at this scale are game-level noise — a 0/6 bucket and a 6/6 bucket are the same few games seen from both legs. Do not read calibration into n=51 signals from a handful of games.

| bucket | n | mean model_prob | realized win freq |
|---|---:|---:|---:|
| [0.2,0.3) | 1 | 0.261 | 0.000 |
| [0.3,0.4) | 10 | 0.365 | 0.000 |
| [0.4,0.5) | 16 | 0.441 | 0.500 |
| [0.5,0.6) | 18 | 0.565 | 0.611 |
| [0.6,0.7) | 6 | 0.639 | 1.000 |

| strategy | n | win_rate | Brier model | Brier market |
|---|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 51 | 0.490 | 0.2048 | 0.2138 |

## Actual demo trades vs resolutions (hold-to-settlement counterfactual)

Recorded exit PnL is shown as stored; hold-to-settlement is a counterfactual at the recorded entry price/contracts (fee ASSUMED). Neither overwrites the other.

| trade | ticker | side | contracts | price | status | recorded $ | hold net $ |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | closed | -1.25 | -2.67 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | closed | +0.66 | +3.56 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | 0.36 | executed |  | -2.26 |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | 0.25 | executed |  | -2.63 |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | 0.37 | executed |  | +3.68 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | 0.29 | executed |  | -2.44 |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | 0.35 | executed |  | +4.44 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | 0.27 | executed |  | -2.55 |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | 0.29 | executed |  | +5.56 |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | 0.21 | executed |  | unresolved |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | yes | 14 | 0.35 | executed |  | unresolved |
| 12 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 10 | 0.47 | executed |  | unresolved |
| 13 | KXNBAGAME-26DEC29PHISAC-SAC | yes | 20 | 0.24 | executed |  | unresolved |
| 14 | KXNBAGAME-26DEC29LACIND-LAC | yes | 40 | 0.25 | executed |  | unresolved |
| 15 | KXNBAGAME-26DEC31MILATL-MIL | yes | 17 | 0.28 | executed |  | unresolved |
| 16 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 10 | 0.5 | executed |  | unresolved |
| 17 | KXNBAGAME-26DEC31LACCLE-LAC | yes | 40 | 0.25 | executed |  | unresolved |
| 18 | KXNBAGAME-26DEC29MIADAL-DAL | no | 5 | 0.45 | resting |  | unresolved |
| 19 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 5 | 0.47 | resting |  | unresolved |
| 20 | KXNBAGAME-27JAN03MEMORL-MEM | no | 4 | 0.55 | resting |  | unresolved |
| 21 | KXNBAGAME-26DEC31ORLIND-IND | no | 5 | 0.5 | resting |  | unresolved |
| 22 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 5 | 0.5 | resting |  | unresolved |
| 23 | KXNBAGAME-26DEC31MIAOKC-MIA | no | 4 | 0.52 | resting |  | unresolved |
| 24 | KXNBAGAME-26DEC28MINDEN-DEN | yes | 13 | 0.19 | resting |  | unresolved |

## Deviations

- main DB sha256 at run dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c != frozen 50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa; finals DB sha256 at run 4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33 != frozen 8d4e4f2736f74d89fd0f25123f94e592abad2b389fab0268fcfd69acedd32c89
- DEVIATION: v1 classify_settlement settlement_ts float() would have crashed on ISO-string settlement_ts at first real S1 match; v2 uses _to_epoch ISO parsing.

## Reading this honestly

- n is small and configs were searched over a grid: treat any single config's ROI as a hypothesis, not a discovered edge. The STABLE and Bonferroni flags are the minimum guardrails; out-of-sample demo performance after this freeze is the real test.
- Model-implied EV (gate_tournament leaderboard) vs realized PnL here = the calibration gap of the simulators against the market. A persistent negative gap means the models, not the gates, need work.
