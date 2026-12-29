# ROI RANKING — Kalshi 4.0 (1191d303)

> **Reproduce:** `python -m savehumanity.roi_ranking__1191d303`
> **Verify committed outputs:** `python -m savehumanity.roi_ranking__1191d303 --verify`
> Settled-outcome replay ROI is shown only for deduplicated signals with finalized Kalshi outcomes. Model EV, unresolved signals, and recorded demo exits are separate views; none is silently blended.

## Headline

- Deduplicated settled signals: **27** from **51** raw rows and **14** distinct games.
- Overall one-contract net ROI: **-5.47%** on **$+13.32** staked; gross ROI **-2.40%**.
- Evidence tier: **PROVISIONAL**; no strategy is promoted by this report.
- Recorded demo exits (separate book): **2**, recorded PnL **$-0.59**, ROI **-12.19%**.
- Payload SHA-256: `e66eff4a4235f029f0685b035ae6c8b5805d3f9bfaec863e137c80e16942bdf3`.

## Method and reading rules

- **Dedup:** earliest timestamp, then lowest id, per `(ticker, side, strategy_id)`; re-emissions are listed in JSON.
- **Economics:** one contract at the stored held-side price. Gross PnL is payoff minus cost; net PnL subtracts the estimated taker fee `ceil_to_0.0001(0.07 × price × (1 - price))`. There is no settlement fee. ROI is PnL divided by money staked.
- **Outcomes:** finalized Kalshi JSONL/DB resolutions. Official ESPN finals only cross-check; conflicts are excluded. Seed/synthetic rows are excluded.
- **Separation:** model-implied EV and mark-to-market/paper research rows are not settled replay ROI. Recorded demo exits are shown separately below.
- **Evidence tiers:** RANKED requires at least 30 deduplicated signals across 15 distinct games; PROVISIONAL/MICRO groups sort below RANKED groups. Small-sample ROI is not an edge.
- **Statistics:** Wilson 95% win-rate intervals, normal-approximation t/p, and a Poisson-binomial breakeven diagnostic are included in JSON. Drawdown is peak-to-trough cumulative net PnL.
- **Gate sweep:** descriptive thresholds only. No frozen strategy, validation gate, settlement rule, or order path is changed.

## Strategy leaderboard — settled-outcome one-contract replay

| Strategy | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | PROVISIONAL | 51/27 | 14 | 48.1% [30.7, 66.0] | $-0.73 | -5.47% | 1.19 | 0.6433 |

### Per-signal audit ranking (exploratory; not independent evidence of edge)

The complete ranking is in the CSV. Individual binary-contract ROI is mostly win/loss luck; use the group tiers above for decisions.

| Rank | Signal | Ticker | Side / decision | Price | Result | Net ROI | Gates |
|---:|---:|---|---|---:|---|---:|---:|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes / BET | 0.29 | yes | +239.83% | 8/10 |
| 2 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes / BET | 0.35 | yes | +181.14% | 9/10 |
| 3 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes / BET | 0.37 | yes | +165.84% | 9/10 |
| 4 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes / BET | 0.39 | yes | +152.13% | 9/10 |
| 5 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes / REJECT | 0.58 | yes | +69.47% | 6/10 |
| 6 | 97 | `KXNBAGAME-26DEC27PORDET-DET` | yes / REJECT | 0.58 | yes | +69.47% | 6/10 |
| 7 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` | yes / REJECT | 0.59 | yes | +66.61% | 7/10 |
| 8 | 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` | yes / REJECT | 0.62 | yes | +58.63% | 8/10 |
| 9 | 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` | yes / REJECT | 0.65 | yes | +51.38% | 6/10 |
| 10 | 95 | `KXNBAGAME-26DEC27INDDEN-DEN` | yes / REJECT | 0.66 | yes | +49.12% | 7/10 |

### Stored decision (counterfactual for REJECT)

| Decision | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| REJECT | PROVISIONAL | 35/18 | 13 | 50.0% [29.0, 71.0] | $-2.02 | -18.78% | 2.28 | 0.1595 |
| BET | MICRO | 16/9 | 9 | 44.4% [18.9, 73.3] | $+1.29 | +49.70% | 0.64 | 0.6478 |

## Category, league, gate count, and price bands

### Category

| Category | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| NBA | PROVISIONAL | 51/27 | 14 | 48.1% [30.7, 66.0] | $-0.73 | -5.47% | 1.19 | 0.6433 |

### League

| League | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| NBA | PROVISIONAL | 51/27 | 14 | 48.1% [30.7, 66.0] | $-0.73 | -5.47% | 1.19 | 0.6433 |

### Gates passed (natural order)

| Gates | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| 6 of 10 | MICRO | 12/6 | 5 | 66.7% [30.0, 90.3] | $+0.18 | +4.71% | 0.73 | 0.9438 |
| 7 of 10 | PROVISIONAL | 19/10 | 8 | 40.0% [16.8, 68.7] | $-2.11 | -35.42% | 2.34 | 0.0654 |
| 8 of 10 | MICRO | 10/5 | 4 | 40.0% [11.8, 76.9] | $-0.05 | -2.45% | 0.45 | 0.9647 |
| 9 of 10 | MICRO | 10/6 | 6 | 50.0% [18.8, 81.2] | $+1.25 | +74.96% | 0.30 | 0.6191 |

### Entry price

| Price | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| <$0.10 | MICRO | 1/1 | 1 | 0.0% [0.0, 79.3] | $-0.02 | -107.00% | 0.02 | — |
| $0.10-0.30 | MICRO | 8/4 | 4 | 25.0% [4.6, 69.9] | $-0.16 | -14.18% | 0.59 | 0.8266 |
| $0.30-0.50 | MICRO | 17/9 | 9 | 33.3% [12.1, 64.6] | $-0.73 | -20.41% | 1.94 | 0.7571 |
| $0.50-0.70 | MICRO | 17/9 | 9 | 66.7% [35.4, 87.9] | $+0.24 | +4.32% | 1.29 | 0.8161 |
| >$0.70 | MICRO | 8/4 | 4 | 75.0% [30.1, 95.4] | $-0.06 | -2.07% | 0.73 | 0.9161 |

### Research-only gate threshold sweep

These rows filter the same deduplicated settled evidence by stored pass count. They do not emit or promote a configuration.

| Threshold | Evidence | Raw/dedup | Games | Net $ | ROI net | Both halves positive |
|---|---|---:|---:|---:|---:|---|
| 0 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 1 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 2 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 3 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 4 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 5 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 6 | PROVISIONAL | 51/27 | 14 | $-0.73 | -5.47% | False |
| 7 | PROVISIONAL | 39/21 | 13 | $-0.90 | -9.42% | False |
| 8 | PROVISIONAL | 20/11 | 10 | $+1.20 | +33.07% | True |
| 9 | MICRO | 10/6 | 6 | $+1.25 | +74.96% | True |
| 10 | NO_EVIDENCE | 0/0 | 0 | — | — | False |

## Same-game dependence audit

- **13** multi-leg game(s); **13** have exactly two settled legs.
- **13/13** leg pairs have opposite outcomes; canonical ticker-pair win correlation: **-1.0**.
- These are dependent observations, not independent bets. The diagnostic does not change the replay or apply an independence correction.

| Game | Legs | Wins | Net $ (1c) | Opposite pairs |
|---|---:|---:|---:|---:|
| `MK-KXNBAGAME-26DEC25OKCMIN` | 2 | 1 | $-0.04 | 1/1 |
| `MK-KXNBAGAME-26DEC25PHILAL` | 1 | 0 | $-0.02 | 0/0 |
| `MK-KXNBAGAME-26DEC26CHAATL` | 2 | 1 | $-0.04 | 1/1 |
| `MK-KXNBAGAME-26DEC26DETCHI` | 2 | 1 | $-0.05 | 1/1 |
| `MK-KXNBAGAME-26DEC26MEMLAC` | 2 | 1 | $-0.06 | 1/1 |
| `MK-KXNBAGAME-26DEC26PHXDAL` | 2 | 1 | $-0.04 | 1/1 |
| `MK-KXNBAGAME-26DEC26TORORL` | 2 | 1 | $-0.05 | 1/1 |
| `MK-KXNBAGAME-26DEC27CHAMIA` | 2 | 1 | $-0.05 | 1/1 |
| `MK-KXNBAGAME-26DEC27INDDEN` | 2 | 1 | $-0.06 | 1/1 |
| `MK-KXNBAGAME-26DEC27MEMLAL` | 2 | 1 | $-0.08 | 1/1 |
| `MK-KXNBAGAME-26DEC27MILORL` | 2 | 1 | $-0.06 | 1/1 |
| `MK-KXNBAGAME-26DEC27OKCHOU` | 2 | 1 | $-0.04 | 1/1 |
| `MK-KXNBAGAME-26DEC27PHILAC` | 2 | 1 | $-0.07 | 1/1 |
| `MK-KXNBAGAME-26DEC27PORDET` | 2 | 1 | $-0.05 | 1/1 |

## Recorded demo exits — never added to replay

| Strategy | Recorded exits | Cost $ | Recorded PnL $ | Recorded ROI | Max DD $ |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 2 | 4.84 | $-0.59 | -12.19% | 1.25 |

Status counts (including open exposure): `{"closed": 2, "executed": 15, "resting": 2}`.

## Capture-pack category inventory

This is data coverage, not proof of profitability. ESPN events remain Tier B and are not used as official settlement substitutes.

Run `20261229T032618Z-5c09bfe089`; `kalshi_complete=false`; indexed runs `6`; matched signal tickers `42`.

| Category | Markets | Usable quotes | Settled | YES | NO |
|---|---:|---:|---:|---:|---:|
| Commodities | 45 | 7 | 0 | 0 | 0 |
| Cricket | 22 | 0 | 0 | 0 | 0 |
| Crypto | 773 | 0 | 773 | 0 | 773 |
| Culture | 6 | 0 | 0 | 0 | 0 |
| Economics | 5933 | 3 | 5438 | 2420 | 3018 |
| Esports | 1281 | 4 | 1052 | 382 | 670 |
| Intl Basketball | 203 | 0 | 162 | 56 | 106 |
| Intl Hockey | 22 | 0 | 0 | 0 | 0 |
| Mentions | 8 | 0 | 0 | 0 | 0 |
| Multivariate (MVE) | 2355 | 0 | 533 | 116 | 417 |
| NBA | 2375 | 525 | 7 | 7 | 0 |
| NCAA Football | 211 | 0 | 30 | 13 | 17 |
| NCAA Men's Basketball | 906 | 1 | 99 | 25 | 74 |
| NCAA Women's Basketball | 579 | 0 | 94 | 28 | 66 |
| NFL | 2578 | 120 | 0 | 0 | 0 |
| NHL | 1042 | 2 | 826 | 164 | 662 |
| Other | 760 | 6 | 292 | 153 | 139 |
| Perps/Futures | 19 | 0 | 18 | 10 | 8 |
| Politics | 50 | 0 | 0 | 0 | 0 |
| Politics/Elections | 19 | 0 | 0 | 0 | 0 |
| Soccer | 150 | 0 | 27 | 3 | 24 |
| Tennis | 8 | 0 | 0 | 0 | 0 |
| Weather | 655 | 0 | 649 | 280 | 369 |

## Reproducibility and limitations

```bash
python -m savehumanity.roi_ranking__1191d303
python -m savehumanity.roi_ranking__1191d303 --verify
```

- Research trail: [capture trade analysis](KALSHI40_1191D303_TRADE_ANALYSIS.md), [session suggestions](../SUGGESTIONS_AND_CHANGES__1191d303.md), [limitations](../LIMITATIONS_AND_FLAGGED_REVIEW__1191d303.md), and [master links](../SUPREME_MASTER_RESEARCH_LINKS__1191d303.md).
- CSV inclusion statuses distinguish kept settled legs, marked duplicates, unresolved rows, and exclusions; every input signal is retained exactly once.
- Input SHA-256 bundle: `fdec95ee7647c3d39ec6e5f4e1fb7527eb6294be7ac117ad63e0dae96fbcd3c0`.
- DB SHA-256: `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa`.
- Resolution archive SHA-256: `bbcdcf0f972d1da93cb21f1dae4d1e73f3c8ff11fa04af5fe4972aa5d5a1404c`.
- Official-finals SHA-256: `50dbe34ef33ca5d53696c458551d52e7c25b96f3a4cc9979f102ccb9fa915ac8`.
- Per-signal audit rows, including unresolved opportunities, entry/exit tick timing, valid-quote movements, and raw/dedup counts: `reports/roi_signals__1191d303.csv`.
- Machine-readable payload and input hashes: `reports/roi_ranking__1191d303.json`.
- Optional permanent history: `data/roi_ranking_history__1191d303.jsonl` (one row per distinct payload hash).

### Warnings

- ROI is for the settled subset only; unresolved signals are not assumed to be losses or wins.
- One-contract replay measures signal quality, not the canonical stake ladder or actual order fills.
- Taker fees are estimates from the published formula, not fill-receipt accounting; gross ROI is also shown.
- Both legs of a game can be correlated; distinct-game counts are shown beside every group.
- REJECT-as-bets is counterfactual research, not a claim that a rejected order was placed.
- Removed 24 duplicate settled re-emissions using roi-dedup-1191d303-v1:first-per-(ticker,side,strategy_id)-earliest-ts-lowest-id.
- Overall evidence is below the RANKED threshold; no strategy is promoted by this report.
- Same-game dependence: 13 multi-leg game(s); 13/13 leg pairs have opposite outcomes. Do not treat legs as independent samples.
- Model-implied EV, mark-to-market/paper research rows, and synthetic outcomes are not settled replay ROI.
