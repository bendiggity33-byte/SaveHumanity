# SIGNAL ROI RANKING — the simple version

**Bottom line.** Across 141 signals with a verified outcome, one contract each held to settlement lost **$3.93** on **$73.93** staked — ROI **-5.3%** (win rate 49.6%, p=0.433432). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 82 more signal(s) are pending settlement and will enter this ranking automatically.

_Generated 2027-01-01T12:15:17Z by `savehumanity/signal_roi.py` (signal-roi-v1). Inputs: `/home/runner/work/SaveHumanity/SaveHumanity/data/savehumanity.db` SHA-256 `3e93d8d0d4196029…`, opened **read-only (mode=ro)**. Result fingerprint `e53a2d9daaf56f87…`._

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
| 141 | 70/71 | 49.6% | $-3.93 | $73.93 | -5.3% | 0.433 | $4.50 | DIRECTIONAL (small n, negative) |

Universe: **351 stored signals** → **141 resolved** (scored), **82 pending** (waiting on events), **128 excluded as synthetic fixtures**, **0 excluded for lookahead**, **0 excluded for bad data**.

### 2.1 Did the model beat the price?

_The model's probability and the market's probability, both scored against what actually happened. `Edge vs market` = realized win rate minus mean market-implied probability; positive means the disagreement with the price was right._

| Resolved n | Mean model prob | Mean market prob | Realized win rate | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Model beat market? |
|---|---|---|---|---|---|---|---|---|---|
| 141 | 49.2% | 48.4% | 49.6% | +1.2 pts | 0.1914 | 0.1772 | 0.5705 | 0.5358 | NO |

> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.

## 3. Strategies ranked by ROI

_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 52 | 26/26 | 50.0% | [37–63%] | $-1.15 | $27.15 | -4.2% | 0.685 | 0.685 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 44/45 | 49.4% | [39–60%] | $-2.78 | $46.78 | -5.9% | 0.504 | 0.685 | RANKED (not significant) |

## 4. Do the validation gates help? (ROI by gates passed)

_If gates work, ROI should rise with the number passed. This table is the test._

| Rank | Gates passed | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `6/10` | 32 | 17/15 | 53.1% | [36–69%] | $-0.67 | $17.67 | -3.8% | 0.791 | 0.791 | RANKED (not significant) |
| 2 | `7/10` | 59 | 33/26 | 55.9% | [43–68%] | $-1.64 | $34.64 | -4.7% | 0.612 | 0.791 | RANKED (not significant) |
| 3 | `8/10` | 31 | 13/18 | 41.9% | [26–59%] | $-1.51 | $14.51 | -10.4% | 0.513 | 0.791 | RANKED (not significant) |
| 4 | `9/10` | 9 | 4/5 | 44.4% | [19–73%] | $+1.18 | $2.82 | +41.7% | 0.412 | 0.791 | NO EVIDENCE |
| 5 | `5/10` | 7 | 3/4 | 42.9% | [16–75%] | $-0.50 | $3.50 | -14.3% | 0.661 | 0.791 | NO EVIDENCE |
| 6 | `10/10` | 3 | 0/3 | 0.0% | [0–56%] | $-0.79 | $0.79 | -100.0% | 0.00149 | 0.00894 | NO EVIDENCE |

## 5. Did the trade/no-trade filter make the right calls?

_`BET` rows are signals the system acted on; `REJECT` rows are the ones it declined. Comparing their hypothetical ROI shows whether the filter added value._

| Rank | Decision | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 123 | 65/58 | 52.8% | [44–61%] | $-3.50 | $68.50 | -5.1% | 0.455 | 0.816 | RANKED (not significant) |
| 2 | `BET` | 18 | 5/13 | 27.8% | [12–51%] | $-0.43 | $5.43 | -7.8% | 0.816 | 0.816 | DIRECTIONAL (small n) |

## 6. By category

| Rank | Category | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 141 | 70/71 | 49.6% | [42–58%] | $-3.93 | $73.93 | -5.3% | 0.433 | 0.433 | RANKED (not significant) |

## 7. Where the edge lives: ROI by entry price

_Cheap contracts are lottery tickets: a winner returns many multiples, a loser costs the whole stake. This splits ROI by what was paid._

| Entry price band | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | — | NO EVIDENCE |
| `b. $0.10-0.30` | 21 | 1/20 | 4.8% | [1–23%] | $-4.56 | $5.56 | -82.0% | 3e-06 | 1.2e-05 | DIRECTIONAL (small n, negative) |
| `c. $0.30-0.50` | 42 | 14/28 | 33.3% | [21–48%] | $-3.07 | $17.07 | -18.0% | 0.313 | 0.417 | RANKED (not significant) |
| `d. $0.50-0.70` | 47 | 28/19 | 59.6% | [45–72%] | $-0.36 | $28.36 | -1.3% | 0.914 | 0.914 | RANKED (not significant) |
| `e. $0.70-0.90` | 30 | 27/3 | 90.0% | [74–97%] | $+4.08 | $22.92 | +17.8% | 0.0119 | 0.0238 | RANKED (profitable, significant) |

## 8. Side and resolution source

_Side sanity check, plus which resolver produced each outcome (S1 exchange resolution vs S3/S2 finals). If ROI depended on the source, that would be a red flag._

### 8a. Held side

| Rank | Side | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `yes` | 141 | 70/71 | 49.6% | [42–58%] | $-3.93 | $73.93 | -5.3% | 0.433 | 0.433 | RANKED (not significant) |

### 8b. Resolution source

| Rank | Source | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_kalshi_resolution` | 141 | 70/71 | 49.6% | [42–58%] | $-3.93 | $73.93 | -5.3% | 0.433 | 0.433 | RANKED (not significant) |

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
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.47 | WIN | $+0.51 | +105.1% |
| #254 | `KXNBAGAME-26DEC29HOULAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.48 | WIN | $+0.50 | +101.0% |
| #313 | `KXNBAGAME-26DEC29MIADAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.48 | WIN | $+0.50 | +101.0% |
| #259 | `KXNBAGAME-26DEC29MIADAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.49 | WIN | $+0.49 | +97.0% |

## 10. Worst individual signals by ROI

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #320 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.29 | LOSS | $-0.30 | -100.0% |
| #318 | `KXNBAGAME-26DEC29PHISAC-SAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.25 | LOSS | $-0.26 | -100.0% |
| #317 | `KXNBAGAME-26DEC29BKNPOR-BKN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.30 | LOSS | $-0.31 | -100.0% |
| #314 | `KXNBAGAME-26DEC29ORLCHA-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.50 | LOSS | $-0.52 | -100.0% |
| #312 | `KXNBAGAME-26DEC29MIADAL-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.53 | LOSS | $-0.55 | -100.0% |
| #310 | `KXNBAGAME-26DEC29CHIATL-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.36 | LOSS | $-0.38 | -100.0% |
| #309 | `KXNBAGAME-26DEC29HOULAL-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.55 | LOSS | $-0.57 | -100.0% |
| #307 | `KXNBAGAME-26DEC29MILOKC-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 10 | $0.16 | LOSS | $-0.17 | -100.0% |
| #266 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.30 | LOSS | $-0.31 | -100.0% |
| #264 | `KXNBAGAME-26DEC29PHISAC-SAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.28 | LOSS | $-0.29 | -100.0% |
| #263 | `KXNBAGAME-26DEC29BKNPOR-BKN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.34 | LOSS | $-0.36 | -100.0% |
| #260 | `KXNBAGAME-26DEC29ORLCHA-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.51 | LOSS | $-0.53 | -100.0% |
| #258 | `KXNBAGAME-26DEC29MIADAL-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.53 | LOSS | $-0.55 | -100.0% |
| #256 | `KXNBAGAME-26DEC29CHIATL-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.37 | LOSS | $-0.39 | -100.0% |
| #255 | `KXNBAGAME-26DEC29HOULAL-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 6 | $0.54 | LOSS | $-0.56 | -100.0% |

## 11. Which single gates discriminate?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near zero is not adding information and is a candidate for redesign._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
|---|---|---|---|---|---|---|
| `edge_vs_market` | 96 | -4.3% | 45 | -7.8% | +3.6% | indistinguishable: adds no measurable information |
| `liquidity` | 67 | -4.8% | 74 | -5.8% | +1.0% | indistinguishable: adds no measurable information |
| `agreement` | 104 | -5.5% | 37 | -4.8% | -0.7% | indistinguishable: adds no measurable information |
| `sample_mc` | 121 | -5.4% | 20 | -4.6% | -0.9% | indistinguishable: adds no measurable information |
| `risk_limits` | 18 | -7.8% | 123 | -5.1% | -2.7% | indistinguishable: adds no measurable information |
| `edge_ev` | 29 | -9.7% | 112 | -4.7% | -4.9% | indistinguishable: adds no measurable information |
| `concentration` | 141 | -5.3% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 141 | -5.3% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 141 | -5.3% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 141 | -5.3% | 0 | — | — | never failed on resolved signals — untested by this sample |

## 12. Waiting in the queue (pending settlement)

_These will enter the ranking automatically once their events resolve. Nothing here is scored as zero._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| `NBA` | 82 | 2027-01-02T01:00:00Z |

Pending reasons: `unresolved_no_evidence` × 82

## 13. What is excluded, and why

| Exclusion reason | Signals |
|---|---|
| `synthetic fixture ticker (-SEED-); never settles` | 128 |

### 13.0 Where signalled markets exist vs where settled markets exist

_`Settled markets in DB` counts exchange resolutions the system has ingested, whatever the category. A category with many settled markets but zero signals is where research could expand next; a category with signals but zero resolved ones is simply waiting on events._

| Category | Settled markets in DB | Stored signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 0 | 0 | 0 | 0 | no signals |
| `NBA` | 665 | 319 | 141 | 82 | 96 | scored |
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
| `NBA` | 665 | 99 | 32 | 32 | 4.8% | marginal (n<100) |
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

_Previous snapshot 2026-12-30T07:27:34Z._

| Metric | Previous | Now | Change |
|---|---|---|---|
| Resolved signals | 63 | 141 | +78 |
| Net P&L | $-1.65 | $-3.93 | $-2.28 |
| ROI | -5.1% | -5.3% | -0.3% |
| Win rate | 49.2% | 49.6% | — |

## 14. Reproduce these exact numbers

```bash
python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints
python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV
python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic
```

Every number below can be re-derived by hand from `data/roi/signal_roi_latest.csv` with the formula in §1 and the fee table.

- Input fingerprint: `12e62af4f526beafdc5214d076fc0989d6afb6af14916a76c0902f69704b2510`
- Result fingerprint: `e53a2d9daaf56f8721b2b37dfb86cd57e3d9a1fd1f815089a08a55c8dc2af34f`
- DB SHA-256: `3e93d8d0d4196029ce8d873295669d5e3276aa643779ea7750ce2ce0b2082714`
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
| 5 | `price_history_prerequisite` | No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 32 of 665 settled markets (4.8% usable). | Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. | structural |
| 6 | `price_floor_candidate` | Entries in `b. $0.10-0.30` returned ROI -82.0% over n=21. | Pre-register a minimum entry price (e.g. $0.10) as a separate strategy variant and compare on the same events; do not edit the live spec. | directional |
