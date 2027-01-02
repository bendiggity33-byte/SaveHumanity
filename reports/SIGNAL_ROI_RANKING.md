# SIGNAL ROI RANKING — the simple version

**Bottom line.** Across 189 signals with a verified outcome, one contract each held to settlement lost **$5.43** on **$99.43** staked — ROI **-5.5%** (win rate 49.7%, p=0.344164). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 34 more signal(s) are pending settlement and will enter this ranking automatically.

_Generated 2027-01-02T07:58:30Z by `savehumanity/signal_roi.py` (signal-roi-v1). Inputs: `/home/runner/work/SaveHumanity/SaveHumanity/data/savehumanity.db` SHA-256 `8aa5c12997e40a77…`, opened **read-only (mode=ro)**. Result fingerprint `bef45d778314bb9f…`._

## 1. How to read this in 60 seconds

| Term | What it means on this page |
|---|---|
| **Signal** | One stored model recommendation: a ticker, a side, a price, a model probability, and the 10 validation-gate results. |
| **ROI** | Net P&L ÷ money staked, for **one contract at the recorded price, held to verified settlement, net of the published taker fee**. Same rule for every row, so rows are comparable. |
| **n** | Resolved signals in the row. `n` is never hidden and never guessed. |
| **p** | Two-sided p-value. p<0.05 means the result is unlikely to be pure luck *if* the sample is the only evidence. |
| **q (FDR)** | The same p-value after Benjamini-Hochberg correction within its own table. This is the one that survives the number of tables on the page, so it is what the verdict uses. |
| **Verdict** | Plain-English label. `NO EVIDENCE` = too few resolved signals to say anything. `DIRECTIONAL` = hint only. `RANKED` = ≥30 resolved signals. |
| **PENDING** | The event has not settled yet. These are a queue, not a zero. |

One-line intuition: **a win pays `1 − price`, a loss costs `price`, and the fee is `0.07 × price × (1 − price)` per contract.** Everything below is that arithmetic, grouped different ways.

## 2. The book, in one row

| Resolved signals | W / L | Win rate | Net P&L | Staked | ROI | p | Max drawdown | Verdict |
|---|---|---|---|---|---|---|---|---|
| 189 | 94/95 | 49.7% | $-5.43 | $99.43 | -5.5% | 0.344 | $6.14 | RANKED (losing, significant) |

Universe: **351 stored signals** → **189 resolved** (scored), **34 pending** (waiting on events), **128 excluded as synthetic fixtures**, **0 excluded for lookahead**, **0 excluded for bad data**.

### 2.1 Did the model beat the price?

_The model's probability and the market's probability, both scored against what actually happened. `Edge vs market` = realized win rate minus mean market-implied probability; positive means the disagreement with the price was right._

| Resolved n | Mean model prob | Mean market prob | Realized win rate | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Model beat market? |
|---|---|---|---|---|---|---|---|---|---|
| 189 | 49.2% | 48.4% | 49.7% | +1.3 pts | 0.1849 | 0.1732 | 0.5575 | 0.5273 | NO |

> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.

## 3. Strategies ranked by ROI

_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 100 | 50/50 | 50.0% | [40–60%] | $-2.65 | $52.65 | -5.0% | 0.505 | 0.505 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 44/45 | 49.4% | [39–60%] | $-2.78 | $46.78 | -5.9% | 0.504 | 0.505 | RANKED (not significant) |

## 4. Do the validation gates help? (ROI by gates passed)

_If gates work, ROI should rise with the number passed. This table is the test._

| Rank | Gates passed | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `7/10` | 76 | 44/32 | 57.9% | [47–68%] | $-1.01 | $45.01 | -2.2% | 0.784 | 0.859 | RANKED (not significant) |
| 2 | `8/10` | 42 | 18/24 | 42.9% | [29–58%] | $-1.33 | $19.33 | -6.9% | 0.602 | 0.859 | RANKED (not significant) |
| 3 | `6/10` | 48 | 24/24 | 50.0% | [36–64%] | $-2.79 | $26.79 | -10.4% | 0.363 | 0.824 | RANKED (not significant) |
| 4 | `9/10` | 9 | 4/5 | 44.4% | [19–73%] | $+1.18 | $2.82 | +41.7% | 0.412 | 0.824 | NO EVIDENCE |
| 5 | `5/10` | 9 | 4/5 | 44.4% | [19–73%] | $-0.23 | $4.23 | -5.5% | 0.859 | 0.859 | NO EVIDENCE |
| 6 | `10/10` | 5 | 0/5 | 0.0% | [0–43%] | $-1.24 | $1.24 | -100.0% | 0 | 0 | NO EVIDENCE |

## 5. Did the trade/no-trade filter make the right calls?

_`BET` rows are signals the system acted on; `REJECT` rows are the ones it declined. Comparing their hypothetical ROI shows whether the filter added value._

| Rank | Decision | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 166 | 88/78 | 53.0% | [45–60%] | $-4.47 | $92.47 | -4.8% | 0.409 | 0.624 | RANKED (not significant) |
| 2 | `BET` | 23 | 6/17 | 26.1% | [13–46%] | $-0.95 | $6.95 | -13.7% | 0.624 | 0.624 | DIRECTIONAL (small n) |

## 6. By category

| Rank | Category | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 189 | 94/95 | 49.7% | [43–57%] | $-5.43 | $99.43 | -5.5% | 0.344 | 0.344 | RANKED (not significant) |

## 7. Where the edge lives: ROI by entry price

_Cheap contracts are lottery tickets: a winner returns many multiples, a loser costs the whole stake. This splits ROI by what was paid._

| Entry price band | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | — | NO EVIDENCE |
| `b. $0.10-0.30` | 30 | 1/29 | 3.3% | [1–17%] | $-6.89 | $7.89 | -87.3% | 0 | 0 | RANKED (losing, significant) |
| `c. $0.30-0.50` | 50 | 15/35 | 30.0% | [19–44%] | $-5.81 | $20.81 | -27.9% | 0.0745 | 0.0993 | RANKED (not significant) |
| `d. $0.50-0.70` | 69 | 42/27 | 60.9% | [49–72%] | $+1.26 | $40.74 | +3.1% | 0.752 | 0.752 | RANKED (not significant) |
| `e. $0.70-0.90` | 39 | 36/3 | 92.3% | [80–97%] | $+6.04 | $29.96 | +20.2% | 0.000215 | 0.00043 | RANKED (profitable, significant) |

## 8. Side and resolution source

_Side sanity check, plus which resolver produced each outcome (S1 exchange resolution vs S3/S2 finals). If ROI depended on the source, that would be a red flag._

### 8a. Held side

| Rank | Side | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `yes` | 189 | 94/95 | 49.7% | [43–57%] | $-5.43 | $99.43 | -5.5% | 0.344 | 0.344 | RANKED (not significant) |

### 8b. Resolution source

| Rank | Source | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_kalshi_resolution` | 189 | 94/95 | 49.7% | [43–57%] | $-5.43 | $99.43 | -5.5% | 0.344 | 0.344 | RANKED (not significant) |

## 9. Best individual signals by ROI

_Highest return per dollar staked. Note the bias: cheap winning longshots always top this table, so read §2 (P&L) alongside it._

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.35 | WIN | $+0.63 | +173.2% |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 9 | $0.35 | WIN | $+0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.37 | WIN | $+0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.39 | WIN | $+0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.44 | WIN | $+0.54 | +118.7% |
| #308 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.44 | WIN | $+0.54 | +118.7% |
| #164 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.46 | WIN | $+0.52 | +109.5% |
| #222 | `KXNBAGAME-26DEC30PHIPHX-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 5 | $0.46 | WIN | $+0.52 | +109.5% |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.47 | WIN | $+0.51 | +105.1% |
| #254 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.48 | WIN | $+0.50 | +101.0% |
| #313 | `KXNBAGAME-26DEC29MIADAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.48 | WIN | $+0.50 | +101.0% |

## 10. Worst individual signals by ROI

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #336 | `KXNBAGAME-26DEC31LACCLE-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.24 | LOSS | $-0.25 | -100.0% |
| #334 | `KXNBAGAME-26DEC31DENMIN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.52 | LOSS | $-0.54 | -100.0% |
| #333 | `KXNBAGAME-26DEC31ORLIND-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.53 | LOSS | $-0.55 | -100.0% |
| #330 | `KXNBAGAME-26DEC31MILATL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.26 | LOSS | $-0.27 | -100.0% |
| #328 | `KXNBAGAME-26DEC31BKNSAC-SAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.40 | LOSS | $-0.42 | -100.0% |
| #327 | `KXNBAGAME-26DEC31MIAOKC-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.49 | LOSS | $-0.51 | -100.0% |
| #324 | `KXNBAGAME-26DEC30BOSCHI-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 10 | $0.21 | LOSS | $-0.22 | -100.0% |
| #323 | `KXNBAGAME-26DEC30PHIPHX-PHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.44 | LOSS | $-0.46 | -100.0% |
| #320 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.29 | LOSS | $-0.30 | -100.0% |
| #318 | `KXNBAGAME-26DEC29PHISAC-SAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.25 | LOSS | $-0.26 | -100.0% |
| #317 | `KXNBAGAME-26DEC29BKNPOR-BKN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.30 | LOSS | $-0.31 | -100.0% |
| #314 | `KXNBAGAME-26DEC29ORLCHA-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.50 | LOSS | $-0.52 | -100.0% |
| #312 | `KXNBAGAME-26DEC29MIADAL-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.53 | LOSS | $-0.55 | -100.0% |
| #310 | `KXNBAGAME-26DEC29CHIATL-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.36 | LOSS | $-0.38 | -100.0% |
| #309 | `KXNBAGAME-26DEC29HOULAL-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.55 | LOSS | $-0.57 | -100.0% |

## 11. Which single gates discriminate?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near zero is not adding information and is a candidate for redesign._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
|---|---|---|---|---|---|---|
| `edge_vs_market` | 137 | -3.5% | 52 | -11.3% | +7.8% | indistinguishable: adds no measurable information |
| `liquidity` | 71 | -4.8% | 118 | -5.9% | +1.1% | indistinguishable: adds no measurable information |
| `sample_mc` | 153 | -5.5% | 36 | -5.4% | -0.1% | indistinguishable: adds no measurable information |
| `agreement` | 152 | -5.6% | 37 | -4.8% | -0.8% | indistinguishable: adds no measurable information |
| `edge_ev` | 40 | -11.9% | 149 | -4.5% | -7.4% | indistinguishable: adds no measurable information |
| `risk_limits` | 23 | -13.7% | 166 | -4.8% | -8.9% | indistinguishable: adds no measurable information |
| `concentration` | 189 | -5.5% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 189 | -5.5% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 189 | -5.5% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 189 | -5.5% | 0 | — | — | never failed on resolved signals — untested by this sample |

## 12. Waiting in the queue (pending settlement)

_These will enter the ranking automatically once their events resolve. Nothing here is scored as zero._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| `NBA` | 34 | 2027-01-04T00:30:00Z |

Pending reasons: `unresolved_no_evidence` × 34

## 13. What is excluded, and why

| Exclusion reason | Signals |
|---|---|
| `synthetic fixture ticker (-SEED-); never settles` | 128 |

### 13.0 Where signalled markets exist vs where settled markets exist

_`Settled markets in DB` counts exchange resolutions the system has ingested, whatever the category. A category with many settled markets but zero signals is where research could expand next; a category with signals but zero resolved ones is simply waiting on events._

| Category | Settled markets in DB | Stored signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 0 | 0 | 0 | 0 | no signals |
| `NBA` | 681 | 319 | 189 | 34 | 96 | scored |
| `NFL` | 635 | 16 | 0 | 0 | 16 | excluded only |
| `NCAA Women's Basketball` | 634 | 0 | 0 | 0 | 0 | no signals |
| `NCAA Men's Basketball` | 622 | 16 | 0 | 0 | 16 | excluded only |
| `NCAA Football` | 565 | 0 | 0 | 0 | 0 | no signals |
| `Other` | 494 | 0 | 0 | 0 | 0 | no signals |
| `Crypto` | 137 | 0 | 0 | 0 | 0 | no signals |
| `Esports` | 89 | 0 | 0 | 0 | 0 | no signals |
| `Weather` | 40 | 0 | 0 | 0 | 0 | no signals |
| `NHL` | 35 | 0 | 0 | 0 | 0 | no signals |
| `Perps/Futures` | 9 | 0 | 0 | 0 | 0 | no signals |

### 13.2 Can another category be researched *yet*?

_A category ROI study needs two things per settled market: the verified result **and** a usable quote captured **before** that result existed. Without the second half you are reading the answer off the price, not backtesting. `Pre-close quotes` counts markets where both halves are present — that is the real research threshold._

| Category | Settled markets | With a market row | Usable quote | Pre-close quote | Usable % | Research ready? |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 345 | 1 | 1 | 0.1% | needs price history |
| `NBA` | 681 | 115 | 38 | 38 | 5.6% | marginal (n<100) |
| `NFL` | 635 | 45 | 22 | 22 | 3.5% | needs price history |
| `NCAA Women's Basketball` | 634 | 48 | 0 | 0 | 0.0% | needs price history |
| `NCAA Men's Basketball` | 622 | 48 | 3 | 3 | 0.5% | needs price history |
| `NCAA Football` | 565 | 14 | 10 | 10 | 1.8% | needs price history |
| `Other` | 494 | 21 | 6 | 6 | 1.2% | needs price history |
| `Crypto` | 137 | 0 | 0 | 0 | 0.0% | needs price history |
| `Esports` | 89 | 62 | 0 | 0 | 0.0% | needs price history |
| `Weather` | 40 | 0 | 0 | 0 | 0.0% | needs price history |
| `NHL` | 35 | 4 | 0 | 0 | 0.0% | needs price history |
| `Perps/Futures` | 9 | 3 | 0 | 0 | 0.0% | needs price history |

## 13.1 Change since the previous snapshot

_Previous snapshot 2026-12-30T16:01:51Z._

| Metric | Previous | Now | Change |
|---|---|---|---|
| Resolved signals | 141 | 189 | +48 |
| Net P&L | $-3.93 | $-5.43 | $-1.50 |
| ROI | -5.3% | -5.5% | -0.1% |
| Win rate | 49.6% | 49.7% | — |

## 14. Reproduce these exact numbers

```bash
python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints
python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV
python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic
```

Every number below can be re-derived by hand from `data/roi/signal_roi_latest.csv` with the formula in §1 and the fee table.

- Input fingerprint: `17720996253064cc895077b4f49b660944c9e30fb94b69040e91ad32b36bdeb1`
- Result fingerprint: `bef45d778314bb9fbd62ae660a16748d8ffc02b2c551c25b1c4c8e6d13450661`
- DB SHA-256: `8aa5c12997e40a77be6bef2692650dde54b7feacd07f5b1b8169dace4324b179`
- Resolution sources in force: `resolutions, finals`
- The analysis opens the DB **read-only**, uses no network, and has no random component, so the same signals always yield the same fingerprints.
- `--verify` compares the two **fingerprints** (pass/fail). The DB file hash is reported too but is informational: the canonical DB gains price ticks and ledger rows between runs, so its bytes change while the ranked signals do not.

## 15. Known limits of this page

- Outcomes come from the frozen resolver, so a signal settles here exactly when it settles there. Disagreement between the two would be a bug, not a nuance.
- 1-contract sizing answers "is there edge?", not "what would the bankroll have done?" The staking-ladder answer lives in `reports/STRATEGY_LEADERBOARD.md`.
- Fees use the published taker schedule; maker fills would be cheaper, so net ROI here is conservative for resting orders.
- ≥30 resolved signals is a low bar for significance. Treat `RANKED` as "worth another look", never as a green light to scale.
- Unpaired comparisons (BET vs REJECT) are indicative only; a paired test is on the next-session list.

## 16. What this sample implies — next experiments (auto-generated)

_Each row states the numbers it read and is **PROPOSED only**: no frozen pre-registration, threshold or staking rule is changed by this page. Unsuccessful experiments belong in `SUGGESTIONS_AND_CHANGES.md` with their result._

| # | Rule | What the data says | Proposed next step | Evidence |
|---|---|---|---|---|
| 1 | `untested_gate` | `concentration` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 2 | `untested_gate` | `event_integrity` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 3 | `untested_gate` | `freshness` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 4 | `untested_gate` | `provenance` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 5 | `price_history_prerequisite` | No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 38 of 681 settled markets (5.6% usable). | Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. | structural |
| 6 | `price_floor_candidate` | Entries in `b. $0.10-0.30` returned ROI -87.3% over n=30. | Pre-register a minimum entry price (e.g. $0.10) as a separate strategy variant and compare on the same events; do not edit the live spec. | directional |
