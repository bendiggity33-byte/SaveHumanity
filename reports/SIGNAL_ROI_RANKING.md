# SIGNAL ROI RANKING — the simple version

**Bottom line.** Across 51 signals with a verified outcome, one contract each held to settlement lost **$1.33** on **$26.33** staked — ROI **-5.1%** (win rate 49.0%, p=0.690335). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 126 more signal(s) are pending settlement and will enter this ranking automatically.

_Generated 2026-12-29T06:40:53Z by `savehumanity/signal_roi.py` (signal-roi-v1). Inputs: `/home/runner/work/SaveHumanity/SaveHumanity/data/savehumanity.db` SHA-256 `6c7b0436e99681fe…`, opened **read-only (mode=ro)**. Result fingerprint `4e11426accbd6b23…`._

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
| 51 | 25/26 | 49.0% | $-1.33 | $26.33 | -5.1% | 0.69 | $2.12 | RANKED (not significant) |

Universe: **297 stored signals** → **51 resolved** (scored), **126 pending** (waiting on events), **120 excluded as synthetic fixtures**, **0 excluded for lookahead**, **0 excluded for bad data**.

### 2.1 Did the model beat the price?

_The model's probability and the market's probability, both scored against what actually happened. `Edge vs market` = realized win rate minus mean market-implied probability; positive means the disagreement with the price was right._

| Resolved n | Mean model prob | Mean market prob | Realized win rate | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Model beat market? |
|---|---|---|---|---|---|---|---|---|---|
| 51 | 49.0% | 48.0% | 49.0% | +1.0 pts | 0.2048 | 0.2138 | 0.6001 | 0.6146 | YES |

> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.

## 3. Strategies ranked by ROI

_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 51 | 25/26 | 49.0% | [36–62%] | $-1.33 | $26.33 | -5.1% | 0.69 | 0.69 | RANKED (not significant) |

## 4. Do the validation gates help? (ROI by gates passed)

_If gates work, ROI should rise with the number passed. This table is the test._

| Rank | Gates passed | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `8/10` | 12 | 6/6 | 50.0% | [25–75%] | $+1.01 | $4.99 | +20.3% | 0.535 | 0.713 | DIRECTIONAL (small n) |
| 2 | `6/10` | 10 | 7/3 | 70.0% | [40–89%] | $+0.45 | $6.55 | +6.9% | 0.767 | 0.767 | DIRECTIONAL (small n) |
| 3 | `7/10` | 22 | 9/13 | 40.9% | [23–61%] | $-3.62 | $12.62 | -28.7% | 0.0846 | 0.338 | DIRECTIONAL (small n) |
| 4 | `9/10` | 6 | 3/3 | 50.0% | [19–81%] | $+1.25 | $1.75 | +71.6% | 0.261 | 0.521 | NO EVIDENCE |
| 5 | `10/10` | 1 | 0/1 | 0.0% | [0–79%] | $-0.43 | $0.43 | -100.0% | — | — | NO EVIDENCE |

## 5. Did the trade/no-trade filter make the right calls?

_`BET` rows are signals the system acted on; `REJECT` rows are the ones it declined. Comparing their hypothetical ROI shows whether the filter added value._

| Rank | Decision | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 41 | 21/20 | 51.2% | [36–66%] | $-2.19 | $23.19 | -9.4% | 0.462 | 0.574 | RANKED (not significant) |
| 2 | `BET` | 10 | 4/6 | 40.0% | [17–69%] | $+0.86 | $3.14 | +27.4% | 0.574 | 0.574 | DIRECTIONAL (small n) |

## 6. By category

| Rank | Category | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 51 | 25/26 | 49.0% | [36–62%] | $-1.33 | $26.33 | -5.1% | 0.69 | 0.69 | RANKED (not significant) |

## 7. Where the edge lives: ROI by entry price

_Cheap contracts are lottery tickets: a winner returns many multiples, a loser costs the whole stake. This splits ROI by what was paid._

| Entry price band | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | — | NO EVIDENCE |
| `b. $0.10-0.30` | 7 | 1/6 | 14.3% | [3–51%] | $-1.01 | $2.01 | -50.2% | 0.304 | 0.57 | NO EVIDENCE |
| `c. $0.30-0.50` | 18 | 6/12 | 33.3% | [16–56%] | $-1.25 | $7.25 | -17.2% | 0.57 | 0.57 | DIRECTIONAL (small n) |
| `d. $0.50-0.70` | 16 | 12/4 | 75.0% | [50–90%] | $+1.77 | $10.23 | +17.3% | 0.339 | 0.57 | DIRECTIONAL (small n) |
| `e. $0.70-0.90` | 9 | 6/3 | 66.7% | [35–88%] | $-0.82 | $6.82 | -12.0% | 0.569 | 0.57 | NO EVIDENCE |

## 8. Side and resolution source

_Side sanity check, plus which resolver produced each outcome (S1 exchange resolution vs S3/S2 finals). If ROI depended on the source, that would be a red flag._

### 8a. Held side

| Rank | Side | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `yes` | 51 | 25/26 | 49.0% | [36–62%] | $-1.33 | $26.33 | -5.1% | 0.69 | 0.69 | RANKED (not significant) |

### 8b. Resolution source

| Rank | Source | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_kalshi_resolution` | 51 | 25/26 | 49.0% | [36–62%] | $-1.33 | $26.33 | -5.1% | 0.69 | 0.69 | RANKED (not significant) |

## 9. Best individual signals by ROI

_Highest return per dollar staked. Note the bias: cheap winning longshots always top this table, so read §2 (P&L) alongside it._

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.35 | WIN | $+0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.37 | WIN | $+0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.39 | WIN | $+0.59 | +145.9% |
| #92 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.58 | WIN | $+0.40 | +67.5% |
| #97 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.58 | WIN | $+0.40 | +67.5% |
| #91 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.59 | WIN | $+0.39 | +64.7% |
| #147 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.59 | WIN | $+0.39 | +64.7% |
| #135 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.60 | WIN | $+0.38 | +62.1% |
| #141 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.60 | WIN | $+0.38 | +62.1% |
| #142 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.60 | WIN | $+0.38 | +62.1% |
| #99 | `KXNBAGAME-26DEC27MEMLAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.62 | WIN | $+0.36 | +57.1% |

## 10. Worst individual signals by ROI

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.72 | LOSS | $-0.73 | -100.0% |
| #155 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.27 | LOSS | $-0.28 | -100.0% |
| #152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.71 | LOSS | $-0.72 | -100.0% |
| #151 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.29 | LOSS | $-0.30 | -100.0% |
| #148 | `KXNBAGAME-26DEC27MEMLAL-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.40 | LOSS | $-0.42 | -100.0% |
| #146 | `KXNBAGAME-26DEC27PORDET-POR` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.44 | LOSS | $-0.46 | -100.0% |
| #144 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.33 | LOSS | $-0.35 | -100.0% |
| #143 | `KXNBAGAME-26DEC26DETCHI-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.41 | LOSS | $-0.43 | -100.0% |
| #140 | `KXNBAGAME-26DEC26TORORL-TOR` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 10 | $0.41 | LOSS | $-0.43 | -100.0% |
| #139 | `KXNBAGAME-26DEC26CHAATL-ATL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.66 | LOSS | $-0.68 | -100.0% |
| #137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.25 | LOSS | $-0.26 | -100.0% |
| #134 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.43 | LOSS | $-0.45 | -100.0% |
| #107 | `KXNBAGAME-26DEC27OKCHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.72 | LOSS | $-0.73 | -100.0% |
| #105 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.27 | LOSS | $-0.28 | -100.0% |
| #102 | `KXNBAGAME-26DEC27CHAMIA-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.67 | LOSS | $-0.69 | -100.0% |

## 11. Which single gates discriminate?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near zero is not adding information and is a candidate for redesign._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
|---|---|---|---|---|---|---|
| `edge_ev` | 17 | +28.8% | 34 | -13.9% | +42.7% | helpful: passing it predicts better ROI |
| `risk_limits` | 10 | +27.4% | 41 | -9.4% | +36.8% | helpful: passing it predicts better ROI |
| `liquidity` | 31 | -5.1% | 20 | -5.0% | -0.1% | indistinguishable: adds no measurable information |
| `agreement` | 20 | -5.3% | 31 | -4.9% | -0.5% | indistinguishable: adds no measurable information |
| `edge_vs_market` | 41 | -9.2% | 10 | +11.2% | -20.4% | counter-productive: passing it predicts worse ROI |
| `concentration` | 51 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 51 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 51 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 51 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `sample_mc` | 51 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |

## 12. Waiting in the queue (pending settlement)

_These will enter the ranking automatically once their events resolve. Nothing here is scored as zero._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| `NBA` | 126 | 2026-12-31T01:00:00Z |

Pending reasons: `unresolved_no_evidence` × 126

## 13. What is excluded, and why

| Exclusion reason | Signals |
|---|---|
| `synthetic fixture ticker (-SEED-); never settles` | 120 |

### 13.0 Where signalled markets exist vs where settled markets exist

_`Settled markets in DB` counts exchange resolutions the system has ingested, whatever the category. A category with many settled markets but zero signals is where research could expand next; a category with signals but zero resolved ones is simply waiting on events._

| Category | Settled markets in DB | Stored signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| `NCAA Women's Basketball` | 620 | 0 | 0 | 0 | 0 | no signals |
| `NFL` | 616 | 15 | 0 | 0 | 15 | excluded only |
| `NBA` | 612 | 267 | 51 | 126 | 90 | scored |
| `NCAA Men's Basketball` | 606 | 15 | 0 | 0 | 15 | excluded only |
| `NCAA Football` | 565 | 0 | 0 | 0 | 0 | no signals |
| `Other` | 474 | 0 | 0 | 0 | 0 | no signals |
| `Economics` | 373 | 0 | 0 | 0 | 0 | no signals |
| `Crypto` | 137 | 0 | 0 | 0 | 0 | no signals |
| `Esports` | 85 | 0 | 0 | 0 | 0 | no signals |
| `Weather` | 40 | 0 | 0 | 0 | 0 | no signals |
| `NHL` | 26 | 0 | 0 | 0 | 0 | no signals |
| `Perps/Futures` | 6 | 0 | 0 | 0 | 0 | no signals |

### 13.2 Can another category be researched *yet*?

_A category ROI study needs two things per settled market: the verified result **and** a usable quote captured **before** that result existed. Without the second half you are reading the answer off the price, not backtesting. `Pre-close quotes` counts markets where both halves are present — that is the real research threshold._

| Category | Settled markets | With a market row | Usable quote | Pre-close quote | Usable % | Research ready? |
|---|---|---|---|---|---|---|
| `NCAA Women's Basketball` | 620 | 34 | 0 | 0 | 0.0% | needs price history |
| `NFL` | 616 | 26 | 22 | 22 | 3.6% | needs price history |
| `NBA` | 612 | 46 | 30 | 30 | 4.9% | marginal (n<100) |
| `NCAA Men's Basketball` | 606 | 32 | 3 | 3 | 0.5% | needs price history |
| `NCAA Football` | 565 | 14 | 10 | 10 | 1.8% | needs price history |
| `Other` | 474 | 17 | 2 | 2 | 0.4% | needs price history |
| `Economics` | 373 | 0 | 0 | 0 | 0.0% | needs price history |
| `Crypto` | 137 | 0 | 0 | 0 | 0.0% | needs price history |
| `Esports` | 85 | 58 | 0 | 0 | 0.0% | needs price history |
| `Weather` | 40 | 0 | 0 | 0 | 0.0% | needs price history |
| `NHL` | 26 | 0 | 0 | 0 | 0.0% | needs price history |
| `Perps/Futures` | 6 | 1 | 0 | 0 | 0.0% | needs price history |

## 14. Reproduce these exact numbers

```bash
python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints
python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV
python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic
```

Every number below can be re-derived by hand from `data/roi/signal_roi_latest.csv` with the formula in §1 and the fee table.

- Input fingerprint: `58c04d6dfef0f6c2f1fa79d26bfb812de2bb8d82df863031fc03173dab108779`
- Result fingerprint: `4e11426accbd6b23c198c0e4adebdad826e15f552dc5b2b0feff2385f8a7ab1c`
- DB SHA-256: `6c7b0436e99681fea171aed4271c70af4e1953e6f4078447615d07d68f25328d`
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
| 1 | `sample_is_the_constraint` | 126 signals are pending versus 51 resolved; coverage is 28.81% of the scoreable universe. | Run the resolution backfill on a schedule (it is read-only) and do not tune thresholds until resolved n at least doubles — tuning at this n is overfitting. | structural |
| 2 | `edge_eaten_by_cost` | The model beats the market on Brier (0.2048 vs 0.2138) and log-loss (0.6001 vs 0.6146), yet net ROI is -5.1%. | Test an entry rule that pays no more than the model's fair value (limit below the ask) instead of crossing the spread; measure with the same 1-contract metric before changing any pre-registration. | strong |
| 3 | `effective_gate` | `edge_ev` shows a +42.7 pt ROI edge across 17 passes / 34 fails. | Keep `edge_ev` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. | directional |
| 4 | `effective_gate` | `risk_limits` shows a +36.8 pt ROI edge across 10 passes / 41 fails. | Keep `risk_limits` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. | directional |
| 5 | `counterproductive_gate` | `edge_vs_market` passed 41× at ROI -9.2% and failed 10× at ROI +11.2% (edge -20.4 pts). | Pre-register a variant that gates `edge_vs_market` differently (or drops it) as a NEW strategy id — research only, never by editing the frozen spec. | directional |
| 6 | `untested_gate` | `concentration` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 7 | `untested_gate` | `event_integrity` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 8 | `untested_gate` | `freshness` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 9 | `untested_gate` | `provenance` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 10 | `untested_gate` | `sample_mc` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 11 | `price_history_prerequisite` | No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 30 of 612 settled markets (4.9% usable). | Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. | structural |
| 12 | `filter_adds_value` | BET ROI +27.4% (n=10) versus REJECT -9.4% (n=41) — a +36.8 pt gap. | Keep the current gate floor; the filter is separating outcomes. Re-run a paired test (same events, both arms) before claiming significance. | directional |
