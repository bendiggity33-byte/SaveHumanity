# ROI — the simple version

_One page. One method. One command to reproduce it._

- Spec: `roi-v1.4` · dataset SHA-256 `d83fe903406a6862…` · fee model 7% of `price × (1 − price)` per contract
- Evidence base: **57** settled model signals · **243** resolved markets with a usable price · **24** demo trades
- Settlement provenance: 4160 tickers from the canonical DB · **651** from timestamped captures that were never ingested (the DB always wins; **0 conflict(s)**).
- Settlement evidence: `S1_kalshi_resolution` 57 (resolver shared with the frozen pre-registered settlement replay)
- Regenerate everything with: `python -m savehumanity.roi all`

## The headline, in four lines

1. **What we actually settled:** 57 model signals and 243 resolved markets have both a verified outcome and a usable entry price. That is the entire evidence base.
2. **The model's own bets:** 11 settled `BET` signals returned **+19.0%** on $3.36 of stake (4/11 won). Range: -57.0% … +92.1%.
3. **Verdict:** 0 of 20 groups with n ≥ 30 is both profitable and survives multiple-testing correction. Nothing here is yet safe to size up.
4. **Out-of-sample:** `BET` earns +36.3% over the early half (10 bets) but has only 1 bet in the late half (-100.0%) — not yet evidence of a repeatable edge. Earns in both halves: `EV_GE_0.05`, `GATES_GE_8`. A backtest that only holds in the first half is a fitted number, not an edge.

Top ranked group by the honest metric (pessimistic end of the ROI range): **market / FAVOURITE_NO** — +2.0% on n=44 (RANKED).

## How every bet is scored (the only definition used)

Every row in every table below is built from the same unit of work:

| Step | Rule |
|---|---|
| Size | 1 contract, always. No compounding, no position sizing, no leverage. |
| Entry | The **ask** you would actually pay to buy YES; **1 − bid** to buy NO. Mid-price is only a flagged fallback when no firm quote exists. |
| Fee | `0.07 × entry × (1 − entry)` per contract — the repo standard. |
| Exit | Hold to settlement. No early exits, no stop-losses, no discretion. |
| Payout | $1.00 if the side you bought is the settled winner, $0.00 otherwise. |
| PnL | `payout − entry − fee`. |
| ROI | `PnL ÷ (entry + fee)` — profit per dollar actually risked. |

Worked example, straight from the data: buy YES at **$0.39** and it settles YES → fee `0.07 × 0.39 × 0.61 = $0.0167`, PnL `1.00 − 0.39 − 0.0167 = +$0.593`, ROI `+146%`. The same ticket settling NO → PnL `−$0.4067`, ROI `−100%`. At these prices one win must pay for about 1.7 losses, so **win rate alone tells you nothing** — only ROI does.

## Scoreboard: best signals by ROI

Ranked by the **5th-percentile ROI lower bound**, not raw ROI. That is the deliberate anti-fluke rule: a 2-bet +300% group has a wide interval and a deeply negative lower bound, so it can never outrank a well-sampled result. `RANKED` needs n ≥ 30; 10–29 is `PROVISIONAL`; below 10 is `TOO FEW`.

Groups marked **_(+N same)_** contain exactly the same bets as N other groups and are counted once, so the multiple-testing correction stays honest.

### A. Model-driven signals (the project's actual hypothesis)

_Only signals with a verified settlement. Bounds are a 90% bootstrap interval._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `ALL_SIGNALS` _(+6 same)_ | 57 | 49% | **-4.9%** | -23.6% … +14.2% | -1.45 | RANKED | Losing |
| 2 | `STRATEGY_SH-STRAT-005-market-slate-neutral-fullgame-v1` _(+1 same)_ | 55 | 49% | **-5.0%** | -24.8% … +13.6% | -1.41 | RANKED | Losing |
| 3 | `EDGE_GE_0.00` | 31 | 42% | **+8.8%** | -25.0% … +41.7% | +1.06 | RANKED | Positive but indistinguishable from luck |
| 4 | `DECISION_REJECT` _(+1 same)_ | 46 | 52% | **-8.0%** | -27.2% … +11.3% | -2.09 | RANKED | Losing |
| 5 | `GATE_PASS_LIQUIDITY` | 37 | 49% | **-4.9%** | -28.2% … +17.2% | -0.93 | RANKED | Losing |
| 6 | `GATE_FAIL_EDGE_EV` | 37 | 57% | **-9.8%** | -28.7% … +8.6% | -2.28 | RANKED | Losing |
| 7 | `GATE_PASS_EDGE_VS_MARKET` | 47 | 47% | **-8.5%** | -29.6% … +13.3% | -2.05 | RANKED | Losing |
| 8 | `GATES_GE_7of10 @g7` | 47 | 45% | **-8.3%** | -29.9% … +13.2% | -1.90 | RANKED | Losing |
| 9 | `GATE_FAIL_AGREEMENT` | 35 | 49% | **-4.8%** | -30.5% … +20.7% | -0.85 | RANKED | Losing |
| 10 | `EV_NEGATIVE` | 34 | 56% | **-12.1%** | -31.9% … +7.5% | -2.62 | RANKED | Losing |

Worst in this tier: `PRICE_0.20_0.50` -29.9% (n=28); `EV_NEGATIVE` -12.1% (n=34); `GATE_FAIL_EDGE_EV` -9.8% (n=37).

### B. Market-only rules (no model; pure price behaviour)

_Same settlement rules, but the bet is chosen from the price series alone — this tier is how we test whether an edge is real rather than a modelling artefact._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `FAVOURITE_NO @g0` _(+1 same)_ | 44 | 86% | **+2.0%** | -7.0% … +10.9% | +0.74 | RANKED | Positive but indistinguishable from luck |
| 2 | `FAVOURITE_YES @g0` _(+1 same)_ | 39 | 82% | **+0.8%** | -11.5% … +12.0% | +0.24 | RANKED | Positive but indistinguishable from luck |
| 3 | `BUY_BOTH_SIDES @g0` _(+1 same)_ | 236 | 49% | **-3.2%** | -11.7% … +4.7% | -3.86 | RANKED | Losing |
| 4 | `BUY_NO_ALL @g0` _(+1 same)_ | 122 | 50% | **-2.7%** | -13.7% … +8.8% | -1.68 | RANKED | Losing |
| 5 | `FAVOURITE_NO @g2` | 30 | 80% | **+1.1%** | -14.1% … +14.8% | +0.27 | RANKED | Positive but indistinguishable from luck |
| 6 | `BUY_BOTH_SIDES @g2` | 180 | 48% | **-3.9%** | -14.7% … +5.9% | -3.53 | RANKED | Losing |
| 7 | `BUY_YES_ALL @g0` _(+1 same)_ | 114 | 47% | **-3.9%** | -16.3% … +7.7% | -2.17 | RANKED | Losing |
| 8 | `BUY_NO_ALL @g2` | 94 | 48% | **-1.6%** | -16.6% … +12.5% | -0.74 | RANKED | Losing |
| 9 | `BUY_YES_ALL @g2` | 86 | 49% | **-6.2%** | -20.6% … +7.8% | -2.78 | RANKED | Losing |
| 10 | `BUY_BOTH_SIDES @g3` | 36 | 44% | **-1.8%** | -21.5% … +18.4% | -0.29 | RANKED | Losing |

Worst in this tier: `LONGSHOT_YES` -100.0% (n=23); `FADE_MOVE_YES` -100.0% (n=4); `FADE_MOVE_NO` -39.8% (n=8).

### C. Demo book (money actually committed)

_Only closed/settled demo trades count. Resting orders are exposure, never results._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `DEMO_ALL_REALISED` _(+1 same)_ | 2 | 50% | **+133.6%** | — | +0.57 | TOO FEW | Too few bets to judge (2) |

### The one cut that matters: what the gates let through vs what they blocked

| Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status |
|---|---|---|---|---|---|---|
| Signals the gates **accepted** (`BET`) | 11 | 36% | **+19.0%** | -62.2% … +88.6% | +0.64 | PROVISIONAL |
| Signals the gates **blocked** (`REJECT`) | 46 | 52% | **-8.0%** | -27.2% … +11.3% | -2.09 | RANKED |

**Spread: +27.0%.** The gate stack is separating winners from losers in the right direction. With 11 accepted bets that spread is encouraging, not conclusive — 30 settled accepted bets is the threshold we set before anyone is allowed to act on it.

## How much more data do we need?

Statistics has a size. At the volatility this data actually shows (sd **$0.447** per bet, mean stake **$0.517**), 57 settled signals can only detect an edge of about **28.5%** or larger at 80% power. Every group here is smaller than that, which is why the board is full of 'indistinguishable from luck'.

| Edge we want to certify | Settled bets needed | We have | Still short by |
|---|---|---|---|
| 5% | 1,855 | 57 | 1,798 |
| 10% | 464 | 57 | 407 |
| 20% | 116 | 57 | 59 |
| 30% | 52 | 57 | 0 |

The `BET` subset is worse: 11 accepted bets can only detect **115%**, and certifying a +20% edge would take about 364 accepted bets. This is the single most important number for planning: not 'is the edge real?' but 'how many settlements until that question has an answer?'

The honest reading of a null result at n=57 is therefore **not** 'the strategies are bad'. It is 'the dataset is too small to tell', and this table says exactly how small.

## Does it still work later? (chronological holdout)

Split the settled signals at the median timestamp. A good strategy earns in **both** halves. One that only earns in the first half was fitted to the first half — which is what most 'edges' in a small sample turn out to be.

| Candidate | Early: n / ROI | Late: n / ROI | Verdict |
|---|---|---|---|
| `EV_GE_0.05` | 9 / +51.0% | 8 / +27.0% | **CONSISTENT** — earns in both halves |
| `GATES_GE_8` | 12 / +24.5% | 10 / +3.1% | **CONSISTENT** — earns in both halves |
| `DECISION_REJECT` | 18 / -18.3% | 28 / -0.5% | Inconsistent — loses in both halves |
| `GATE_FAIL_EDGE_EV` | 18 / -18.3% | 19 / -2.1% | Inconsistent — loses in both halves |
| `ALL` | 28 / -6.8% | 29 / -3.2% | Inconsistent — loses in both halves |
| `EV_GE_0.03` | 10 / +36.3% | 10 / -7.3% | EARLY ONLY — the edge did not survive |
| `EDGE_GE_0.05` | 11 / +18.3% | 10 / -7.3% | EARLY ONLY — the edge did not survive |
| `GATE_PASS_EDGE_EV` | 10 / +36.3% | 10 / -7.3% | EARLY ONLY — the edge did not survive |
| `DECISION_BET` | 10 / +36.3% | 1 / -100.0% | Inconclusive — one half too small |
| `GATES_GE_9` | 7 / +52.3% | 1 / -100.0% | Inconclusive — one half too small |
| `GATES_EQ_10` | 0 / — | 1 / -100.0% | Inconclusive — one half too small |

**The uncomfortable finding:** `DECISION_BET` earned +36.3% on 10 bets in the early half and -100.0% on 1 in the late half. Nearly every accepted bet in this dataset is in the first half, so the headline `BET` ROI is a statement about one period, not a repeatable edge. It is reported because it is true, and it is quarantined for the same reason.

Survives the holdout: `EV_GE_0.05`, `GATES_GE_8`. These are the only candidates worth spending the next batch of settlements on. 

Did **not** survive the holdout: `EV_GE_0.03`, `EDGE_GE_0.05`, `GATE_PASS_EDGE_EV` — positive early, non-positive late. Do not size up on these.

### Were the model's probabilities any good?

| Predicted probability | Signals | Model said | Actually won | Gap |
|---|---|---|---|---|
| 0.00–0.40 | 14 | 35% | 0% | -35.2% |
| 0.40–0.55 | 20 | 46% | 55% | +9.3% |
| 0.55–0.70 | 23 | 60% | 74% | +13.6% |
| **Brier score** | 57 | — | — | **0.1955** (better than a coin flip; 0.00 perfect, 0.25 coin flip) |

## The gate ladder — the most important table on this page

Each row adds one validation gate to the row above it. This is how we find out whether an apparent edge survives contact with data quality, and it is the single clearest result in the whole project:

| Gates applied | Markets left | BUY-YES at ask (real) | BUY-YES at mid | BUY-NO at 1−bid | BUY-BOTH |
|---|---|---|---|---|---|
| **0 — no gates** | 243 | -3.9% (n=114) | -3.1% | -2.7% (n=122) | -3.2% (n=236) |
| 1 — RESOLVED | 243 | -3.9% (n=114) | -3.1% | -2.7% (n=122) | -3.2% (n=236) |
| 2 — RESOLVED+FIRM_QUOTE | 94 | -6.2% (n=86) | -4.9% | -1.6% (n=94) | -3.9% (n=180) |
| 3 — RESOLVED+FIRM_QUOTE+FRESH_120M | 21 | -11.1% (n=15) | -10.0% | +6.9% (n=21) | -1.8% (n=36) |
| 4 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10 | 11 | +10.7% (n=6) | +4.5% | -14.6% (n=11) | -3.6% (n=17) |
| 5 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10+MID_BAND | 4 | +18.5% (n=4) | +19.9% | -18.3% (n=4) | -3.3% (n=8) |
| 6 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10+MID_BAND+ONE_PER_EVENT | 3 | +32.6% (n=3) | +34.0% | -37.4% (n=3) | -3.4% (n=6) |

**The baseline every strategy must beat:** buying both sides of every resolved market at executable prices — zero skill, maximum diversification — loses **-3.2%** across 236 bets. That loss is not bad luck; it is the fee plus the half-spread, paid twice. **Any strategy whose ROI does not beat -3.2% is worse than doing nothing clever.**

### The autopsy: why this project's earlier ROI numbers were wrong

One rule — buy YES on every resolved market — priced three ways. Nothing else changes: same markets, same settlements, same fee model.

| How the price was assumed | Bets | $0.00-priced bets | ROI | 90% range | What it teaches |
|---|---|---|---|---|---|
| Mid price, $0.00 allowed | 243 | 121 | **+28.7%** | +13.1% … +45.4% | how an un-gated backtest measures it |
| Mid price, price must be above $0.00 | 122 | 0 | **-3.1%** | -14.0% … +8.0% | removes impossible fills, still ignores the spread |
| Executable ask (YES) / 1-bid (NO) | 114 | 0 | **-3.9%** | -15.4% … +7.5% | what you would actually have paid |

The gap between the top and bottom row is **33 percentage points of pure accounting**. 121 of 243 markets had a last observed price of exactly $0.00 — they cost nothing in the arithmetic and paid $1.00 when they won, manufacturing a spectacular fake return. **No human could have bought those contracts.** This is why the engine refuses to record a bet unless the entry price is strictly between $0.00 and $1.00 and, for market tests, taken off the executable side of the book.

## Which of the ten model gates actually carry information

For each gate: the ROI of the signals that passed it versus the signals that failed it. A gate earns its keep only if passing it predicts better outcomes.

| Gate | Passed: n / ROI | Failed: n / ROI | Spread | Verdict |
|---|---|---|---|---|
| `RISK_LIMITS` | 11 / +19.0% | 46 / -8.0% | +27.0% | Earns its place |
| `EDGE_EV` | 20 / +13.4% | 37 / -9.8% | +23.2% | Earns its place |
| `LIQUIDITY` | 37 / -4.9% | 20 / -5.0% | +0.1% | Neutral — no measurable effect |
| `AGREEMENT` | 22 / -5.2% | 35 / -4.8% | -0.4% | Neutral — no measurable effect |
| `SAMPLE_MC` | 55 / -5.0% | 2 / -3.4% | -1.6% | Neutral — no measurable effect |
| `EDGE_VS_MARKET` | 47 / -8.5% | 10 / +11.2% | -19.8% | Working against us |
| `CONCENTRATION` | 57 / -4.9% | 0 / — | — | No contrast yet — every signal scored the same way |
| `EVENT_INTEGRITY` | 57 / -4.9% | 0 / — | — | No contrast yet — every signal scored the same way |
| `FRESHNESS` | 57 / -4.9% | 0 / — | — | No contrast yet — every signal scored the same way |
| `PROVENANCE` | 57 / -4.9% | 0 / — | — | No contrast yet — every signal scored the same way |

**2 gate(s) earn their place** (RISK_LIMITS, EDGE_EV), **1 work against us** (EDGE_VS_MARKET), and **4 could not be tested** at this data volume. With only 57 settled signals, a single flip moves a gate's ROI by tens of points — treat every 'earns its place' above as a hint to re-test, never as proof.

## ROI by category

Two different things, deliberately kept apart:

**1. What each category costs to trade with no model at all** (buy both sides at executable prices, gate level 2 so dead books are excluded). This is the yardstick a category model has to beat.

| Category | Resolved markets | Bets | ROI | 90% range | Verdict |
|---|---|---|---|---|---|
| NBA | 47 | 92 | **-1.7%** | -16.3% … +11.8% | Losing |
| NCAA Football | 10 | 18 | **-7.1%** | -42.0% … +29.0% | Promising but unproven (18 bets, n<30) |
| NCAA Men's Basketball | 2 | 2 | **-100.0%** | — | Too few bets to judge (2) |
| NCAA Women's Basketball | 8 | 14 | **-2.4%** | -29.4% … +20.5% | Promising but unproven (14 bets, n<30) |
| NFL | 24 | 48 | **-4.0%** | -23.3% … +15.1% | Losing |
| Other | 2 | 4 | **-30.0%** | -100.0% … +39.9% | Too few bets to judge (4) |
| Perps/Futures | 1 | 2 | **-10.9%** | — | Too few bets to judge (2) |

**2. What our own settled signals returned, by category**

| Category | Settled model signals | ROI | 90% range | Read |
|---|---|---|---|---|
| NBA | 57 | -4.9% | -24.5% … +14.2% | Losing |

_Settlement data exists for five team-sport categories, but only NBA has settled model signals. Weather, economics, crypto, election and mention markets are collected with prices and resolutions but carry no model signals yet, so they cannot be ranked — that is a data gap, not a result._

## What this proves, and what it does not

**Established (reproducible from the frozen dataset):**

- Blindly buying YES on every resolved market returns **+28.7%** if the backtest allows a `$0.00` entry, but **-3.9%** at the executable ask. The difference is entirely accounting: 121 of 243 markets had a last price of exactly `$0.00`, so they were free contracts that paid `$1.00`. The first number is not an edge, it is an error, and it is the error most of this project's earlier ROI figures contained.
- At n=57 settled model signals, the whole-signal ROI is -4.9% (90% range -23.7% … +13.6%) — statistically indistinguishable from zero.
- Splitting by decision is the informative cut: `BET` +19.0% (n=11) versus `REJECT` -8.0% (n=46). The gate stack is ordering outcomes in the right direction, but on samples far too small to certify.

- On a chronological holdout, 2 candidate(s) earn in both halves (`EV_GE_0.05`, `GATES_GE_8`) and 3 are positive early but not late (`EV_GE_0.03`, `EDGE_GE_0.05`, `GATE_PASS_EDGE_EV`).

**Not established — do not act as if it were:**

- No group reaches n ≥ 30 settled bets except the market-tier baselines, so no model signal group is RANKED.
- Single-category coverage (NBA) and a single demo book mean category-skill claims are unsupported.
- These are historical settlements at observed prices. They ignore queue position, partial fills and market impact; live ROI will be worse than simulated ROI.

**To make any of this decision-grade:** accumulate ≥30 settled signals per group with all gates declared, then re-run `verify` + `rank`. The machinery is already built for that; only the data volume is missing.

## Reproduce this in one command

```bash
python -m savehumanity.roi all      # rebuild dataset, compute, rewrite every file
python -m savehumanity.roi verify   # prove the frozen dataset still reproduces
```

Expected output for this snapshot:

```
dataset sha256  d83fe903406a686229070e28619bf13e32628d246e40920ed7b8450e9357fb1c
signals 57  markets 243  trades 24
```

`rank` reads only the frozen JSON, so the numbers are reproducible even after the live database keeps growing. `verify` is the tripwire: if the DB and the frozen snapshot diverge, it fails loudly instead of silently changing the scoreboard.

## Glossary (six terms, that is all you need)

| Term | Plain meaning |
|---|---|
| **ROI** | Profit divided by the money you risked. +20% means you got back $1.20 for every $1.00 staked. |
| **90% ROI range** | Resample the bets 2,000 times; 90% of the resulting ROIs fall in this band. Wide band = do not trust the middle number. |
| **Lower bound** | The pessimistic end of that band. It is what we sort by, so small lucky samples sink. |
| **Gate** | A yes/no check a bet must pass before it is allowed (fresh price, enough volume, not already decided…). More gates = fewer, cleaner bets. |
| **p-value** | Probability of seeing this result if the strategy had no edge at all. Below 0.05 is the usual bar. |
| **q-value** | The p-value after correcting for how many things we tried. Test 60 groups and something will look good by luck; the q-value accounts for that. |

---

_Generated by `savehumanity/roi.py` + `savehumanity/roi_report.py` (spec `roi-v1.4`). Demo money only. No live trading is implied or performed by this analysis._
