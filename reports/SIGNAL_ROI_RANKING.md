# SIGNAL ROI RANKING — the simple version

**Bottom line.** Across 207 signals with a verified outcome, one contract each held to settlement lost **$6.26** on **$109.26** staked — ROI **-5.7%** (win rate 49.8%, p=0.302607). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 16 more signal(s) are pending settlement and will enter this ranking automatically.

_Generated 2027-01-02T15:57:21Z by `savehumanity/signal_roi.py` (signal-roi-v1). Inputs: `/home/runner/work/SaveHumanity/SaveHumanity/data/savehumanity.db` SHA-256 `a3aa56f9229ddad1…`, opened **read-only (mode=ro)**. Result fingerprint `42942d4f1b987591…`._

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
| 207 | 103/104 | 49.8% | $-6.26 | $109.26 | -5.7% | 0.303 | $7.45 | RANKED (losing, significant) |

Universe: **351 stored signals** → **207 resolved** (scored), **16 pending** (waiting on events), **128 excluded as synthetic fixtures**, **0 excluded for lookahead**, **0 excluded for bad data**.

### 2.1 Did the model beat the price?

_The model's probability and the market's probability, both scored against what actually happened. `Edge vs market` = realized win rate minus mean market-implied probability; positive means the disagreement with the price was right._

| Resolved n | Mean model prob | Mean market prob | Realized win rate | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Model beat market? |
|---|---|---|---|---|---|---|---|---|---|
| 207 | 49.1% | 48.3% | 49.8% | +1.5 pts | 0.1899 | 0.1773 | 0.5681 | 0.5363 | NO |

> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.

## 3. Strategies ranked by ROI

_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 118 | 59/59 | 50.0% | [41–59%] | $-3.48 | $62.48 | -5.6% | 0.434 | 0.504 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 44/45 | 49.4% | [39–60%] | $-2.78 | $46.78 | -5.9% | 0.504 | 0.504 | RANKED (not significant) |

## 4. Do the validation gates help? (ROI by gates passed)

_If gates work, ROI should rise with the number passed. This table is the test._

| Rank | Gates passed | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `7/10` | 87 | 52/35 | 59.8% | [49–69%] | $+0.13 | $51.87 | +0.2% | 0.975 | 0.975 | RANKED (not significant) |
| 2 | `8/10` | 42 | 18/24 | 42.9% | [29–58%] | $-1.33 | $19.33 | -6.9% | 0.602 | 0.903 | RANKED (not significant) |
| 3 | `6/10` | 55 | 25/30 | 45.5% | [33–58%] | $-4.75 | $29.75 | -16.0% | 0.147 | 0.441 | RANKED (not significant) |
| 4 | `9/10` | 9 | 4/5 | 44.4% | [19–73%] | $+1.18 | $2.82 | +41.7% | 0.412 | 0.824 | NO EVIDENCE |
| 5 | `5/10` | 9 | 4/5 | 44.4% | [19–73%] | $-0.23 | $4.23 | -5.5% | 0.859 | 0.975 | NO EVIDENCE |
| 6 | `10/10` | 5 | 0/5 | 0.0% | [0–43%] | $-1.24 | $1.24 | -100.0% | 0 | 0 | NO EVIDENCE |

## 5. Did the trade/no-trade filter make the right calls?

_`BET` rows are signals the system acted on; `REJECT` rows are the ones it declined. Comparing their hypothetical ROI shows whether the filter added value._

| Rank | Decision | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 184 | 97/87 | 52.7% | [46–60%] | $-5.30 | $102.30 | -5.2% | 0.358 | 0.624 | RANKED (not significant) |
| 2 | `BET` | 23 | 6/17 | 26.1% | [13–46%] | $-0.95 | $6.95 | -13.7% | 0.624 | 0.624 | DIRECTIONAL (small n) |

## 6. By category

| Rank | Category | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 207 | 103/104 | 49.8% | [43–57%] | $-6.26 | $109.26 | -5.7% | 0.303 | 0.303 | RANKED (not significant) |

## 7. Where the edge lives: ROI by entry price

_Cheap contracts are lottery tickets: a winner returns many multiples, a loser costs the whole stake. This splits ROI by what was paid._

| Entry price band | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | — | NO EVIDENCE |
| `b. $0.10-0.30` | 30 | 1/29 | 3.3% | [1–17%] | $-6.89 | $7.89 | -87.3% | 0 | 0 | RANKED (losing, significant) |
| `c. $0.30-0.50` | 59 | 18/41 | 30.5% | [20–43%] | $-6.29 | $24.29 | -25.9% | 0.0769 | 0.102 | RANKED (not significant) |
| `d. $0.50-0.70` | 74 | 45/29 | 60.8% | [49–71%] | $+0.80 | $44.20 | +1.8% | 0.848 | 0.848 | RANKED (not significant) |
| `e. $0.70-0.90` | 43 | 39/4 | 90.7% | [78–96%] | $+6.15 | $32.85 | +18.7% | 0.000959 | 0.00192 | RANKED (profitable, significant) |

## 8. Side and resolution source

_Side sanity check, plus which resolver produced each outcome (S1 exchange resolution vs S3/S2 finals). If ROI depended on the source, that would be a red flag._

### 8a. Held side

| Rank | Side | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `yes` | 207 | 103/104 | 49.8% | [43–57%] | $-6.26 | $109.26 | -5.7% | 0.303 | 0.303 | RANKED (not significant) |

### 8b. Resolution source

| Rank | Source | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_kalshi_resolution` | 207 | 103/104 | 49.8% | [43–57%] | $-6.26 | $109.26 | -5.7% | 0.303 | 0.303 | RANKED (not significant) |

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
| #339 | `KXNBAGAME-27JAN01DALHOU-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.36 | WIN | $+0.62 | +165.8% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.37 | WIN | $+0.61 | +158.8% |
| #239 | `KXNBAGAME-27JAN01DALHOU-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.37 | WIN | $+0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.39 | WIN | $+0.59 | +145.9% |
| #285 | `KXNBAGAME-27JAN01DALHOU-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.39 | WIN | $+0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.44 | WIN | $+0.54 | +118.7% |
| #308 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.44 | WIN | $+0.54 | +118.7% |
| #164 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.46 | WIN | $+0.52 | +109.5% |
| #222 | `KXNBAGAME-26DEC30PHIPHX-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 5 | $0.46 | WIN | $+0.52 | +109.5% |

## 10. Worst individual signals by ROI

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #344 | `KXNBAGAME-27JAN01ORLDET-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.39 | LOSS | $-0.41 | -100.0% |
| #343 | `KXNBAGAME-27JAN01LACTOR-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.37 | LOSS | $-0.39 | -100.0% |
| #341 | `KXNBAGAME-27JAN01PHIMIL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.33 | LOSS | $-0.35 | -100.0% |
| #338 | `KXNBAGAME-27JAN01DALHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.70 | LOSS | $-0.71 | -100.0% |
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

## 11. Which single gates discriminate?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near zero is not adding information and is a candidate for redesign._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
|---|---|---|---|---|---|---|
| `edge_vs_market` | 150 | -1.9% | 57 | -17.6% | +15.7% | helpful: passing it predicts better ROI |
| `liquidity` | 71 | -4.8% | 136 | -6.2% | +1.4% | indistinguishable: adds no measurable information |
| `sample_mc` | 169 | -5.8% | 38 | -5.5% | -0.2% | indistinguishable: adds no measurable information |
| `agreement` | 170 | -5.9% | 37 | -4.8% | -1.1% | indistinguishable: adds no measurable information |
| `edge_ev` | 40 | -11.9% | 167 | -4.9% | -7.0% | indistinguishable: adds no measurable information |
| `risk_limits` | 23 | -13.7% | 184 | -5.2% | -8.6% | indistinguishable: adds no measurable information |
| `concentration` | 207 | -5.7% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 207 | -5.7% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 207 | -5.7% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 207 | -5.7% | 0 | — | — | never failed on resolved signals — untested by this sample |

## 12. Waiting in the queue (pending settlement)

_These will enter the ranking automatically once their events resolve. Nothing here is scored as zero._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| `NBA` | 16 | 2027-01-05T01:00:00Z |

Pending reasons: `unresolved_no_evidence` × 16

## 13. What is excluded, and why

| Exclusion reason | Signals |
|---|---|
| `synthetic fixture ticker (-SEED-); never settles` | 128 |

### 13.0 Where signalled markets exist vs where settled markets exist

_`Settled markets in DB` counts exchange resolutions the system has ingested, whatever the category. A category with many settled markets but zero signals is where research could expand next; a category with signals but zero resolved ones is simply waiting on events._

| Category | Settled markets in DB | Stored signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 0 | 0 | 0 | 0 | no signals |
| `NBA` | 689 | 319 | 207 | 16 | 96 | scored |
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
| `NBA` | 689 | 123 | 40 | 40 | 5.8% | marginal (n<100) |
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

_Previous snapshot 2027-01-01T13:13:37Z._

| Metric | Previous | Now | Change |
|---|---|---|---|
| Resolved signals | 189 | 207 | +18 |
| Net P&L | $-5.43 | $-6.26 | $-0.83 |
| ROI | -5.5% | -5.7% | -0.3% |
| Win rate | 49.7% | 49.8% | — |

## 14. Reproduce these exact numbers

```bash
python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints
python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV
python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic
```

Every number below can be re-derived by hand from `data/roi/signal_roi_latest.csv` with the formula in §1 and the fee table.

- Input fingerprint: `eaccaf0f7090f63c5f02eddf48ef73a50c61d7bd56a0eb4805304f6551e960c3`
- Result fingerprint: `42942d4f1b9875913f4222e4ed398702422b92e47c673cdaf561d7b2dd465689`
- DB SHA-256: `a3aa56f9229ddad183a0638e4b71f7b3c266d839e23f423903b6ae96d75aa638`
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
| 1 | `effective_gate` | `edge_vs_market` shows a +15.7 pt ROI edge across 150 passes / 57 fails. | Keep `edge_vs_market` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. | strong |
| 2 | `untested_gate` | `concentration` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 3 | `untested_gate` | `event_integrity` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 4 | `untested_gate` | `freshness` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 5 | `untested_gate` | `provenance` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 6 | `price_history_prerequisite` | No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 40 of 689 settled markets (5.8% usable). | Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. | structural |
| 7 | `price_floor_candidate` | Entries in `b. $0.10-0.30` returned ROI -87.3% over n=30. | Pre-register a minimum entry price (e.g. $0.10) as a separate strategy variant and compare on the same events; do not edit the live spec. | directional |
