# ROI, simply — guide

_The one-page answer is `reports/ROI_LEADERBOARD.md`. This guide explains it,
and gives the one command that reproduces every number on that page._

## The one formula

> **ROI = total profit/loss ÷ total money staked** — over **settled** trades only.

Per trade: you stake `contracts × price`. A binary contract pays $1 if it wins,
$0 if it loses, minus estimated Kalshi fees (`0.07 × C × P × (1−P)`).

**Worked example (the real demo book right now):**

| Trade | Stake | Result | PnL |
|---|---|---|---|
| 125 contracts @ $0.02 (closed early) | $2.50 | exited at half price | −$1.25 |
| 6 contracts @ $0.39 (closed early) | $2.34 | exited ahead | +$0.66 |
| **Total** | **$4.84** | PnL −$0.59 | **ROI = −0.59 ÷ 4.84 = −12.2%** |

Note the trap this page exists to prevent: that book has a **50% win rate and
still lost 12.2%**, because the average loss ($1.25) is bigger than the average
win ($0.66). Win rate ≠ ROI. Always read ROI with PnL and stake.

Small print that matters:

- ROI can be a little **below −100%** on a losing trade, because fees are
  charged on top of stake (max loss = stake + fees).
- Unsettled/resting trades never count as $0 results — they are exposure only.
- Two books exist and are **never blended**: (A) Kalshi demo account trades in
  `data/savehumanity.db`, (B) hash-chained ledger picks in `data/LEDGER.jsonl`.

## Ranking "best signals" by ROI

A *signal group* is one strategy's bets. Groups are ranked by ROI **inside each
book separately**, with one guardrail:

- **RANKED** — at least **30 counted settled trades on at least 30 distinct
  markets**. Only then does ROI mean much.
- **PROVISIONAL** — everything else. Provisional groups sort below every ranked
  group, then by ROI. Ordering only — a 1-trade group at +500% ROI is noise,
  not a winner.

Why "distinct markets"? The ledger book right now has 80 settled pick *rows*
but only **5 distinct tickers** (28 publishes of the same Charlotte–Atlanta
game, 28 of Illinois–UNC, 21 of OKC–Houston, …). Eighty rows on five games is
five events wearing name tags. Counting rows as independent trades is how the
old headline got to +397.8%.

## Why the ledger headline changed from +397.8% to −103.6% (on 10 rows)

Reproducing the old computation exactly gives the old number
(`SH-FULLGAME-FADE-BLEND-V1`: +$3,534.87 on $888.68 staked over 80 rows / 5
markets). Before counting a row toward ROI, the new report quarantines rows
whose recorded data cannot support an ROI claim. Of the 80 real settled ledger
rows, 70 are quarantined:

- **50 rows — `settlement_conflict`.** The ledger's recorded outcome
  contradicts the exchange resolution stored in `market_resolutions` for the
  same ticker (e.g. ledger says OKC lost the 2026-12-27 game; the resolution
  record says the OKC contract resolved YES — likewise CHA–ATL, MIA–BOS).
  One of the two records is wrong; until that is fixed upstream, the row
  cannot be counted either way.
- **20 more rows — `no_priced_at_yes_price` only** (the 50 conflict rows above
  carry this flag too: every quarantined real row is a NO-side bet recorded at
  the YES price, `price_dollars == market_prob`, e.g. buying "NO" at $0.005,
  $0.125 or $0.255). A NO buyer pays `1 − yes_price` ($0.995 / $0.875 / $0.745),
  so the recorded stake and the resulting +694%…+1004% per-trade ROIs are
  artefacts, not economics. (NO bets at exactly $0.50 would be unaffected —
  both conventions agree there — but no settled NO row is priced $0.50; all 10
  counted rows are YES-side bets.)
- 6 synthetic-fixture settlements are excluded separately, per project rule #108.

6/7-gate rows dominate what remains, all 10 counted rows lost, hence
−$92.71 on $89.50 staked = **−103.6% ROI, 2 markets, PROVISIONAL**. Treat that
as "no trustworthy positive ROI evidence in the ledger book yet", not as a
precise measurement — n=2 distinct markets cannot measure anything precisely.

Cross-checks that *did* pass: recomputed ledger PnL matches stored PnL on all
80 real rows (<1.5¢ tolerance), and the demo-book ROI (−12.19%) matches the
pre-existing `leaderboard.py` output exactly. The formula was never the
problem in those two places; the ledger book's recorded prices/outcomes are.

## Reproduce everything (30 seconds)

```bash
python3 -m savehumanity.roi_report           # regenerate the 3 outputs in reports/
python3 -m savehumanity.roi_report --check    # verify committed JSON matches a fresh recompute
python3 -m pytest tests/test_roi_report.py -q # hand-computed fixture tests
```

No network, no secrets, stdlib only. The DB is opened read-only. Outputs:

| File | What it is |
|---|---|
| `reports/ROI_LEADERBOARD.md` | The simple page (this guide's numbers) |
| `reports/roi_leaderboard.json` | Same numbers + full metrics (EV/trade, t-stat, max drawdown, risk:reward, resting exposure), input hashes |
| `reports/roi_trades.csv` | One row per settled trade/pick with `counted` and `flags` — audit any aggregate by filtering this file |

`--check` compares everything except `generated_at`, so it is CI-safe
(`.github/workflows/ci.yml` runs it). If data lands and nobody regenerates,
CI fails with instructions instead of silently serving stale ROI.

## Glossary (the other columns, in plain English)

- **Settled** — trades with a final profit/loss (held to settlement or closed
  by a recorded exit). Only these enter ROI.
- **Markets (distinct)** — how many different tickers those trades were on.
- **Win rate** — share of settled trades with PnL > $0. Read with ROI, never alone.
- **EV/trade** (JSON) — average PnL per counted trade. ROI weights by stake; EV/trade weights every trade equally.
- **t-stat** (JSON) — roughly "how many standard errors is the average PnL from
  zero". |t| ≳ 2 is the usual "probably not just luck" neighbourhood; small n
  makes it meaningless either way.
- **Max drawdown** (JSON) — worst peak-to-trough fall of cumulative PnL, in $.
- **Risk:reward** (JSON) — average win ÷ average loss (absolute). >1 means wins
  are bigger than losses on average.
- **Flags** — machine-readable reasons a settled row was not counted; see
  `FLAG_HELP` in `savehumanity/roi_report.py` and the CSV `flags` column.

## Limitations / flagged for review

1. **Ledger NO-pricing and settlement conflicts are upstream data defects**,
   not fixed here (fixing the generator/replay that wrote them is a separate
   change; silently rewriting history would destroy the audit trail). Rows are
   quarantined, never edited. See `LIMITATIONS_AND_FLAGGED_REVIEW.md` (ROI rows).
2. Demo-book "closed" trades include early exits; their `pnl_usd` is taken as
   recorded (no binary outcome exists to recompute from).
3. Fees are the unrounded estimate, matching stored ledger PnL to <1.5¢ on all
   80 real rows; verify against the live fee schedule before treating pennies as exact.
4. Nothing is RANKED yet in either book. The honest headline today is:
   **demo book −12.2% ROI on 2 trades (provisional); ledger book +397.8% as
   recorded but only −103.6% on the 10 integrity-clean rows / 2 markets
   (provisional). Collect ≥30 settled trades on ≥30 markets per strategy
   before promoting, demoting, or tuning anything.**
