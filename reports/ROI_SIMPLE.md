# ROI — the simple version

_One page. One method. One command to reproduce it._

- Spec: `roi-v1` · dataset SHA-256 `054390b6e5148ebb…` · fee model 7% of `price × (1 − price)` per contract
- Evidence base: **51** settled model signals · **155** resolved markets with a usable price · **24** demo trades
- Regenerate everything with: `python -m savehumanity.roi all`

## The headline, in three lines

1. **What we actually settled:** 51 model signals and 155 resolved markets have both a verified outcome and a usable entry price. That is the entire evidence base.
2. **The model's own bets:** 10 settled `BET` signals returned **+27.4%** on $3.14 of stake (4/10 won). Range: -54.2% … +103.3%.
3. **Verdict:** 0 of 17 groups with n ≥ 30 is both profitable and survives multiple-testing correction. Nothing here is yet safe to size up.

Top ranked group by the honest metric (pessimistic end of the ROI range): **market / FAVOURITE_NO** — +0.7% on n=40 (RANKED).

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

### A. Model-driven signals (the project's actual hypothesis)

_Only signals with a verified settlement. Bounds are a 90% bootstrap interval._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `ALL_SIGNALS` | 51 | 49% | **-5.0%** | -25.4% … +15.0% | -1.33 | RANKED | Losing _(same bets as 8 other group(s))_ |
| 2 | `DECISION_REJECT` | 41 | 51% | **-9.4%** | -31.9% … +10.8% | -2.19 | RANKED | Losing _(same bets as 1 other group(s))_ |
| 3 | `GATE_PASS_EDGE_VS_MARKET` | 41 | 46% | **-9.2%** | -32.7% … +14.5% | -1.93 | RANKED | Losing |
| 4 | `GATE_PASS_LIQUIDITY` | 31 | 48% | **-5.1%** | -33.3% … +21.0% | -0.80 | RANKED | Losing |
| 5 | `GATE_FAIL_AGREEMENT` | 31 | 48% | **-4.8%** | -33.6% … +24.4% | -0.76 | RANKED | Losing |
| 6 | `GATE_FAIL_EDGE_EV` | 34 | 53% | **-13.8%** | -34.4% … +7.1% | -2.89 | RANKED | Losing |
| 7 | `GATES_GE_7of10 @g7` | 41 | 44% | **-9.0%** | -34.5% … +15.6% | -1.78 | RANKED | Losing |
| 8 | `EV_NEGATIVE` | 31 | 52% | **-16.8%** | -39.6% … +4.7% | -3.23 | RANKED | Losing |
| 9 | `EV_GE_0.05` | 14 | 50% | **+63.7%** | -6.0% … +126.0% | +2.73 | PROVISIONAL | Promising but unproven (14 bets, n<30) |
| 10 | `PRICE_0.50_0.80` | 25 | 72% | **+5.6%** | -18.1% … +28.1% | +0.95 | PROVISIONAL | Promising but unproven (25 bets, n<30) |

Worst in this tier: `PRICE_0.20_0.50` -24.4% (n=25); `EV_NEGATIVE` -16.8% (n=31); `GATE_FAIL_EDGE_EV` -13.8% (n=34).

### B. Market-only rules (no model; pure price behaviour)

_Same settlement rules, but the bet is chosen from the price series alone — this tier is how we test whether an edge is real rather than a modelling artefact._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `FAVOURITE_NO @g0` | 40 | 85% | **+0.7%** | -10.1% … +10.0% | +0.25 | RANKED | Positive but indistinguishable from luck _(same bets as 1 other group(s))_ |
| 2 | `BUY_BOTH_SIDES @g0` | 221 | 49% | **-3.3%** | -12.2% … +4.9% | -3.68 | RANKED | Losing _(same bets as 1 other group(s))_ |
| 3 | `FAVOURITE_YES @g0` | 36 | 81% | **-0.8%** | -13.6% … +10.9% | -0.23 | RANKED | Losing _(same bets as 1 other group(s))_ |
| 4 | `BUY_BOTH_SIDES @g2` | 169 | 49% | **-4.0%** | -14.1% … +6.5% | -3.39 | RANKED | Losing |
| 5 | `BUY_NO_ALL @g0` | 114 | 50% | **-2.8%** | -14.5% … +9.0% | -1.61 | RANKED | Losing _(same bets as 1 other group(s))_ |
| 6 | `BUY_YES_ALL @g0` | 107 | 48% | **-3.9%** | -16.1% … +8.7% | -2.07 | RANKED | Losing _(same bets as 1 other group(s))_ |
| 7 | `BUY_NO_ALL @g2` | 88 | 48% | **-2.4%** | -16.6% … +12.3% | -1.05 | RANKED | Losing |
| 8 | `BUY_YES_ALL @g2` | 81 | 49% | **-5.5%** | -20.4% … +9.6% | -2.34 | RANKED | Losing |
| 9 | `BUY_BOTH_SIDES @g3` | 36 | 44% | **-1.8%** | -21.5% … +18.4% | -0.29 | RANKED | Losing |
| 10 | `FADE_LONGSHOT_NO @g4` | 3 | 100% | **+12.3%** | +6.0% … +19.5% | +0.33 | TOO FEW | Too few bets to judge (3) _(same bets as 1 other group(s))_ |

Worst in this tier: `LONGSHOT_YES` -100.0% (n=20); `FADE_MOVE_YES` -100.0% (n=4); `FADE_MOVE_NO` -39.8% (n=8).

### C. Demo book (money actually committed)

_Only closed/settled demo trades count. Resting orders are exposure, never results._

| # | Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status | Read |
|---|---|---|---|---|---|---|---|---|
| 1 | `DEMO_ALL_REALISED` | 2 | 50% | **+133.6%** | — | +0.57 | TOO FEW | Too few bets to judge (2) _(same bets as 1 other group(s))_ |

### The one cut that matters: what the gates let through vs what they blocked

| Group | Bets | Win rate | ROI | 90% ROI range | PnL | Status |
|---|---|---|---|---|---|---|
| Signals the gates **accepted** (`BET`) | 10 | 40% | **+27.4%** | -42.6% … +105.2% | +0.86 | PROVISIONAL |
| Signals the gates **blocked** (`REJECT`) | 41 | 51% | **-9.4%** | -31.9% … +10.8% | -2.19 | RANKED |

**Spread: +36.9%.** The gate stack is separating winners from losers in the right direction. With 10 accepted bets that spread is encouraging, not conclusive — 30 settled accepted bets is the threshold we set before anyone is allowed to act on it.

### Were the model's probabilities any good?

| Predicted probability | Signals | Model said | Actually won | Gap |
|---|---|---|---|---|
| 0.00–0.40 | 11 | 36% | 0% | -35.6% |
| 0.40–0.55 | 20 | 46% | 55% | +9.3% |
| 0.55–0.70 | 20 | 60% | 70% | +10.4% |
| **Brier score** | 51 | — | — | **0.2048** (better than a coin flip; 0.00 perfect, 0.25 coin flip) |

## The gate ladder — the most important table on this page

Each row adds one validation gate to the row above it. This is how we find out whether an apparent edge survives contact with data quality, and it is the single clearest result in the whole project:

| Gates applied | Markets left | BUY-YES at ask (real) | BUY-YES at mid | BUY-NO at 1−bid | BUY-BOTH |
|---|---|---|---|---|---|
| **0 — no gates** | 155 | -3.9% (n=107) | -3.2% | -2.8% (n=114) | -3.3% (n=221) |
| 1 — RESOLVED | 155 | -3.9% (n=107) | -3.2% | -2.8% (n=114) | -3.3% (n=221) |
| 2 — RESOLVED+FIRM_QUOTE | 88 | -5.5% (n=81) | -4.4% | -2.4% (n=88) | -4.0% (n=169) |
| 3 — RESOLVED+FIRM_QUOTE+FRESH_120M | 21 | -11.1% (n=15) | -10.0% | +6.9% (n=21) | -1.8% (n=36) |
| 4 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10 | 11 | +10.7% (n=6) | +4.5% | -14.6% (n=11) | -3.6% (n=17) |
| 5 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10+MID_BAND | 4 | +18.5% (n=4) | +19.9% | -18.3% (n=4) | -3.3% (n=8) |
| 6 — RESOLVED+FIRM_QUOTE+FRESH_120M+DENSE_10+MID_BAND+ONE_PER_EVENT | 3 | +32.6% (n=3) | +34.0% | -37.4% (n=3) | -3.4% (n=6) |

**The baseline every strategy must beat:** buying both sides of every resolved market at executable prices — zero skill, maximum diversification — loses **-3.3%** across 221 bets. That loss is not bad luck; it is the fee plus the half-spread, paid twice. **Any strategy whose ROI does not beat -3.3% is worse than doing nothing clever.**

### The autopsy: why this project's earlier ROI numbers were wrong

One rule — buy YES on every resolved market — priced three ways. Nothing else changes: same markets, same settlements, same fee model.

| How the price was assumed | Bets | $0.00-priced bets | ROI | 90% range | What it teaches |
|---|---|---|---|---|---|
| Mid price, $0.00 allowed | 155 | 41 | **+30.8%** | +13.2% … +50.2% | how an un-gated backtest measures it |
| Mid price, price must be above $0.00 | 114 | 0 | **-3.2%** | -14.3% … +8.3% | removes impossible fills, still ignores the spread |
| Executable ask (YES) / 1-bid (NO) | 107 | 0 | **-3.9%** | -16.6% … +8.8% | what you would actually have paid |

The gap between the top and bottom row is **35 percentage points of pure accounting**. 41 of 155 markets had a last observed price of exactly $0.00 — they cost nothing in the arithmetic and paid $1.00 when they won, manufacturing a spectacular fake return. **No human could have bought those contracts.** This is why the engine refuses to record a bet unless the entry price is strictly between $0.00 and $1.00 and, for market tests, taken off the executable side of the book.

## Which of the ten model gates actually carry information

For each gate: the ROI of the signals that passed it versus the signals that failed it. A gate earns its keep only if passing it predicts better outcomes.

| Gate | Passed: n / ROI | Failed: n / ROI | Spread | Verdict |
|---|---|---|---|---|
| `EDGE_EV` | 17 / +28.8% | 34 / -13.8% | +42.7% | Earns its place |
| `RISK_LIMITS` | 10 / +27.4% | 41 / -9.4% | +36.9% | Earns its place |
| `LIQUIDITY` | 31 / -5.1% | 20 / -5.0% | -0.1% | Neutral — no measurable effect |
| `AGREEMENT` | 20 / -5.3% | 31 / -4.8% | -0.5% | Neutral — no measurable effect |
| `EDGE_VS_MARKET` | 41 / -9.2% | 10 / +11.2% | -20.4% | Working against us |
| `CONCENTRATION` | 51 / -5.0% | 0 / — | — | No contrast yet — every signal scored the same way |
| `EVENT_INTEGRITY` | 51 / -5.0% | 0 / — | — | No contrast yet — every signal scored the same way |
| `FRESHNESS` | 51 / -5.0% | 0 / — | — | No contrast yet — every signal scored the same way |
| `PROVENANCE` | 51 / -5.0% | 0 / — | — | No contrast yet — every signal scored the same way |
| `SAMPLE_MC` | 51 / -5.0% | 0 / — | — | No contrast yet — every signal scored the same way |

**2 gate(s) earn their place** (EDGE_EV, RISK_LIMITS), **1 work against us** (EDGE_VS_MARKET), and **5 could not be tested** at this data volume. With only 51 settled signals, a single flip moves a gate's ROI by tens of points — treat every 'earns its place' above as a hint to re-test, never as proof.

## ROI by category

Two different things, deliberately kept apart:

**1. What each category costs to trade with no model at all** (buy both sides at executable prices, gate level 2 so dead books are excluded). This is the yardstick a category model has to beat.

| Category | Resolved markets | Bets | ROI | 90% range | Verdict |
|---|---|---|---|---|---|
| NBA | 43 | 85 | **-1.6%** | -16.6% … +14.0% | Losing |
| NCAA Football | 10 | 18 | **-7.1%** | -42.0% … +29.0% | Promising but unproven (18 bets, n<30) |
| NCAA Men's Basketball | 2 | 2 | **-100.0%** | — | Too few bets to judge (2) |
| NCAA Women's Basketball | 8 | 14 | **-2.4%** | -29.4% … +20.5% | Promising but unproven (14 bets, n<30) |
| NFL | 22 | 44 | **-4.1%** | -25.3% … +16.1% | Losing |
| Other | 2 | 4 | **-30.0%** | -100.0% … +39.9% | Too few bets to judge (4) |
| Perps/Futures | 1 | 2 | **-10.9%** | — | Too few bets to judge (2) |

**2. What our own settled signals returned, by category**

| Category | Settled model signals | ROI | 90% range | Read |
|---|---|---|---|---|
| NBA | 51 | -5.0% | -26.4% … +16.3% | Losing |

_Settlement data exists for five team-sport categories, but only NBA has settled model signals. Weather, economics, crypto, election and mention markets are collected with prices and resolutions but carry no model signals yet, so they cannot be ranked — that is a data gap, not a result._

## What this proves, and what it does not

**Established (reproducible from the frozen dataset):**

- The un-gated market ROI of -3.9% is a data artefact. It vanishes under freshness/density/dedup gates.
- At n=51 settled model signals, the whole-signal ROI is -5.0% (90% range -25.2% … +16.2%) — statistically indistinguishable from zero.
- Splitting by decision is the informative cut: `BET` +27.4% (n=10) versus `REJECT` -9.4% (n=41). The gate stack is ordering outcomes in the right direction, but on samples far too small to certify.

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
dataset sha256  054390b6e5148ebb5e36581687972265b18f423183795dbf45c1d8c1c86b8f6c
signals 51  markets 155  trades 24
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

_Generated by `savehumanity/roi.py` + `savehumanity/roi_report.py` (spec `roi-v1`). Demo money only. No live trading is implied or performed by this analysis._
