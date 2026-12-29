# Settlement Replay — realized ROI vs Kalshi resolutions (sh5b82e809)

- Frozen spec: `SH-5B82E809-SETTLEMENT-REPLAY-v2` sha256 `822066b544b26e190e7e2293f75bee6a963b14f82a0ef011e233a07f96ad5d33` (written before any outcome join; see `strategies_prereg/`)
- DB sha256 at run: `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa` (matches freeze)
- Fee assumption: 0.07 * price*(1-price) per contract (project frozen assumption, labeled ASSUMED; gross shown alongside net)
- Settlement sources: resolutions, finals (S1 Kalshi resolution > S3 main-DB final > S2 ESPN finals DB; first match wins). Staking: real 1-unit ladder replay (`confidence_tier_units` + `order_plan`).

- v1 record (single-source S1 only): **0/243 signals settled** — the generic settled sweep captured zero KXNBAGAME moneyline resolutions (crowded out by FX 15M/hourly series). v2 adds S3/S2 finals under frozen linkage rules; v1 output remains in git history (`SETTLEMENT_REPLAY__sh5b82e809.md` at the v1 commit) and its zero-coverage result is the reason v2 exists.

## Coverage (frozen join rules)

| class | n |
|---|---:|
| signals_total | 243 |
| settled | 17 |
| seed_excluded | 112 |
| unresolved_no_evidence | 114 |

### Per-source breakdown (settled pool)

| source | n | win_rate | net $ (1 contract each) |
|---|---:|---:|---:|
| S2_espn_finals_sqlite | 17 | 0.471 | -0.39 |

## Per-contract baseline (ALL settled signals, 1 contract each)

- n=17 win_rate=0.471 gross/contract=$-0.0088 net/contract=$-0.0228 (1-contract totals: gross $-0.15, net $-0.39)

## STORED-BET baseline (signals actually emitted as BET, ladder stakes replayed)

- n_bets=5 (skipped_no_contracts=0) win_rate=0.6 total_net=$+8.46 total_gross=$+9.08 fees=$0.62 cost=$11.92 ROI_on_cost=70.97% max_drawdown=$2.55 t=1.001 p=0.373472
- Per-ticker dedup sensitivity (first signal per ticker): n=5 net=$+8.46 ROI=70.97%

## Gate-configuration grid — REALIZED settlement (144 frozen configs)

Ranked: STABLE (n>=3 and net>0 in both walk-forward halves) first, then total net PnL. Full grid is in the JSON payload; top 20 shown. Bonferroni alpha over 144 configs = 0.000347.

| # | config | n | win% | net $ | ROI% | maxDD $ | t | p | stable | sig* |
|---:|---|---:|---:|---:|---:|---:|---:|---:|:--:|:--:|
| 1 | k5|prov+risk|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 2 | k5|prov+risk|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 3 | k6|prov+risk|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 4 | k6|prov+risk|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 5 | k7|prov+risk|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 6 | k7|prov+risk|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 7 | k8|prov+risk|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 8 | k8|prov+risk|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 9 | k5|market-hard|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 10 | k5|market-hard|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 11 | k6|market-hard|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 12 | k6|market-hard|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 13 | k7|market-hard|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 14 | k7|market-hard|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 15 | k8|market-hard|ev0.0|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 16 | k8|market-hard|ev0.03|disNone|px0.1 | 4 | 75.0 | +11.13 | 118.16% | 2.55 | 1.5671 | 0.215081 | no | no |
| 17 | k5|prov+risk|ev0.0|disNone|px0.0 | 5 | 60.0 | +8.46 | 70.97% | 2.55 | 1.001 | 0.373472 | no | no |
| 18 | k5|prov+risk|ev0.03|disNone|px0.0 | 5 | 60.0 | +8.46 | 70.97% | 2.55 | 1.001 | 0.373472 | no | no |
| 19 | k6|prov+risk|ev0.0|disNone|px0.0 | 5 | 60.0 | +8.46 | 70.97% | 2.55 | 1.001 | 0.373472 | no | no |
| 20 | k6|prov+risk|ev0.03|disNone|px0.0 | 5 | 60.0 | +8.46 | 70.97% | 2.55 | 1.001 | 0.373472 | no | no |

*sig = Bonferroni-significant across the 144-config grid. Configs admitting zero settled bets: 104/144 (names in JSON).
- STABLE configs: 0; net-positive configs: 40/40 with bets; Bonferroni-significant: 0.

## Calibration (settled signals)

- Brier model=0.2597 (n=17) vs market=0.3428 (n=17) — lower is better.
- Effective sample: settled signals span 5 distinct games / 9 distinct tickers (signals repeat across cycles and both legs of an event are emitted). Calibration buckets at this scale are game-level noise — a 0/6 bucket and a 6/6 bucket are the same few games seen from both legs. Do not read calibration into n=17.

| bucket | n | mean model_prob | realized win freq |
|---|---:|---:|---:|
| [0.2,0.3) | 1 | 0.261 | 0.000 |
| [0.3,0.4) | 2 | 0.333 | 0.000 |
| [0.4,0.5) | 6 | 0.427 | 1.000 |
| [0.5,0.6) | 6 | 0.565 | 0.000 |
| [0.6,0.7) | 2 | 0.654 | 1.000 |

| strategy | n | win_rate | Brier model | Brier market |
|---|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 17 | 0.471 | 0.2597 | 0.3428 |

## Actual demo trades vs resolutions (hold-to-settlement counterfactual)

Recorded exit PnL is shown as stored; hold-to-settlement is a counterfactual at the recorded entry price/contracts (fee ASSUMED). Neither overwrites the other.

| trade | ticker | side | contracts | price | status | recorded $ | hold net $ |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | closed | -1.25 | -2.67 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | closed | +0.66 | unresolved |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | 0.36 | executed |  | unresolved |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | 0.25 | executed |  | unresolved |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | 0.37 | executed |  | +3.68 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | 0.29 | executed |  | unresolved |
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

## Deviations

- none

## Reading this honestly

- n is small and configs were searched over a grid: treat any single config's ROI as a hypothesis, not a discovered edge. The STABLE and Bonferroni flags are the minimum guardrails; out-of-sample demo performance after this freeze is the real test.
- Model-implied EV (gate_tournament leaderboard) vs realized PnL here = the calibration gap of the simulators against the market. A persistent negative gap means the models, not the gates, need work.
