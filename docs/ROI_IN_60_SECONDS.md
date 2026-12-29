# ROI in 60 seconds — what the numbers mean and how to reproduce them

_Session `arena/214a4f89-savehumanity` ("Kalshi github 4.0"). This page exists because the
ROI analysis was spread across a dozen long reports and nobody could answer three simple
questions in under a minute: **did we make money, which signal was best, and can I check it
myself?**_

---

## 1. The three answers

| Question | Where the answer lives |
|---|---|
| Did we make money? | The **Bottom line** sentence at the top of `reports/SIGNAL_ROI_RANKING.md` |
| Which signal/strategy was best? | §3 (strategies by ROI), §9 (best individual signals), §11 (which gates discriminate) in that report |
| What should we test next? | §16 — auto-generated proposals, each citing the numbers that triggered it, all marked `PROPOSED` |
| Can I check it? | `python3 -m savehumanity.signal_roi --verify` → prints `REPRODUCTION MATCH` or the exact field that drifted |

Nothing else is required to use this analysis. Everything below is the reasoning.

---

## 2. The one rule that makes every row comparable

> **One contract, bought at the price the signal recorded, held to verified settlement,
> net of the published Kalshi taker fee.**

```
win  → PnL = (1 − price) − fee
loss → PnL = (0 − price) − fee
fee  = ceil(0.07 × price × (1 − price))        # Kalshi taker schedule, 1 contract
ROI  = total PnL ÷ total staked,  staked = price + fee
```

Worked examples (hand-checkable):

| Price paid | Fee | Win pays | Loss costs |
|---|---|---|---|
| $0.50 | $0.0175 | +$0.4825 | −$0.5175 |
| $0.20 | $0.0112 | +$0.7888 | −$0.2112 |
| $0.40 | $0.0168 | +$0.5832 | −$0.4168 |

**Why one contract and not the live staking ladder?** The ladder sizes each trade from the
bankroll and a confidence tier, so a ranking built on it measures *how much we staked*, not
*how good the signal was*. One contract per signal removes that confound. The
ladder-weighted answer still exists in `reports/STRATEGY_LEADERBOARD.md`; the two are
deliberately separate.

**Is the fee netting conservative?** Yes. The taker schedule is the expensive path; a
resting order that fills as maker pays less or nothing. So net ROI here is a floor for
resting fills.

---

## 3. Where outcomes come from

Outcomes are **not** re-derived. `savehumanity/signal_roi.py` reuses the frozen resolver from
`savehumanity/settlement_replay__sh5b82e809.py`:

1. **S1 — Kalshi's own exchange resolution** for that ticker (the authority that pays demo
   contracts).
2. **S3 — a verified final in the main DB** for the signal's own game.
3. **S2 — an ESPN finals row** linked by date + both team names.

First match wins. Three guards apply before anything is scored:

- **Lookahead guard** — if the resolution evidence predates the signal, the signal is
  excluded. You cannot settle a bet with information from before you placed it.
- **Synthetic guard** — `-SEED-` tickers and `SEED_SYNTHETIC` games are fictional fixtures.
  They are counted and published, never scored. (Today: 120 signals.)
- **Price guard** — a signal with no usable entry price in (0, 1) is excluded as bad data.

If the ROI page and the settlement replay ever disagreed about whether a signal settled,
one of them would be a bug. Sharing the resolver makes that impossible by construction.

---

## 4. What the labels mean

| Label | Rule | How to treat it |
|---|---|---|
| `NO DATA` | n = 0 | nothing to see |
| `NO EVIDENCE` | n < 10 | a number, not a finding |
| `DIRECTIONAL` | 10 ≤ n < 30 | a hint worth writing down, never worth scaling |
| `RANKED` | n ≥ 30 | eligible to be ranked; read the q-value too |
| `STRONG` | n ≥ 100 and p < 0.05 and ROI > 0 | the only label that justifies more capital |

Ranked groups are always sorted **above** non-ranked ones, no matter how extreme their ROI,
so a single lucky longshot can never top the board.

`p` is a two-sided normal p-value on the per-signal net PnL. It answers *"could this be
luck?"* — but on its own it does **not** account for how many tables and rows the page shows
(30 rows at p<0.05 implies roughly one false positive).

So every table also carries **`q (FDR)`**, a Benjamini–Hochberg adjustment within that table,
and the verdict uses `q`. On the current sample every q exceeds 0.05 — which is the honest
summary: *nothing on this page is statistically significant yet*. That is the finding, not a
failure of the page.

---

## 5. How to reproduce (three commands)

```bash
python3 -m savehumanity.signal_roi --verify          # recompute & compare with the published JSON
python3 -m savehumanity.signal_roi                   # rewrite report + JSON + CSV + snapshot
python3 -m savehumanity.signal_roi --explain 82      # trace one signal end to end
python3 -m savehumanity.signal_roi --print           # markdown to stdout, write nothing
```

`--explain <signal id>` is the answer to *"why does this row say that?"*: it prints the price
paid, the fee, the stake, the P&L and the literal formula, the gate results, the resolver
source with its evidence timestamp, and the aggregate line the row feeds in each table.
`data/roi/signal_roi_latest.csv` is the same table as a spreadsheet, if you would rather
recompute the arithmetic yourself.

Reproducibility is enforced, not asserted:

- **Input fingerprint** — SHA-256 over the exact per-signal rows consumed (id, bucket,
  resolver status, price, outcome, evidence timestamp).
- **Result fingerprint** — SHA-256 over the numbers produced (totals, every ranking row,
  every gate edge, the calibration block, the individual signal PnLs).
- **DB SHA-256** — recorded in the payload and reported by `--verify`, but
  *informational*: the canonical DB gains a price tick every poll and a ledger row every run,
  so its bytes change constantly while the ranked signals do not. Pass/fail is the two
  fingerprints, which are exactly the claim "these numbers follow from this data".
- The DB is opened `mode=ro`; every query is a `SELECT`. The analysis cannot change what it
  measures (a test hashes the DB before and after to prove it).
- No network, no random component, no clock inside either fingerprint. The only
  time-dependent field is `generated_at`.

`data/roi/signal_roi_history.jsonl` is an append-only snapshot log keyed by result
fingerprint, so an unchanged result never duplicates and the trend survives restarts.

---

## 6. Known limits (read before trusting a number)

1. **Sample size is the binding constraint, not method.** 51 resolved signals over ~14
   games is enough to describe what happened and nowhere near enough to rank strategies
   confidently. The report says so in the headline rather than burying it.
2. **Resolved ≠ all signals.** 126 signals are pending on events that have not finished and
   120 are synthetic fixtures. Pending signals are a queue, never a zero.
3. **One contract ≠ bankroll.** Answers "is there edge", not "what would the account have
   done". See `reports/STRATEGY_LEADERBOARD.md` for the ladder-weighted view.
4. **Category coverage is narrow, and expanding it has a prerequisite.** Signals exist for
   NBA/NFL/NCAA only, and §13.2 shows why a category ROI study cannot simply be bolted on:
   of 4,160 settled markets, only 71 have a usable two-sided quote and at most 30 sit in a
   single category — and a quote captured *after* the result is lookahead, not a backtest.
   Weather, economics, crypto and culture currently have **zero** pre-close quotes, so any
   ROI claimed for them would be an artefact. Fix the price capture first; then the same
   engine ranks them with no new math.
5. **§16 proposals are not decisions.** They are rules over the current sample, written to
   `SUGGESTIONS_AND_CHANGES.md` for review; no frozen pre-registration, threshold or staking
   rule is edited by this module. An `untested_gate` row means the sample never made that
   gate fail, so its protection is assumed, not measured.
6. **Fees are modelled, not observed.** The schedule is primary-sourced
   (`kalshi.com/docs/kalshi-fee-schedule.pdf`, effective 2026-07-07); actual fills could
   differ by penny rounding on multi-contract orders.

---

## 7. Related artefacts

| Artefact | What it is |
|---|---|
| `reports/ROI_BOTTOM_LINE.md` | The whole answer in ~20 lines, if that is all you want |
| `reports/SIGNAL_ROI_RANKING.md` | The page this document explains |
| `data/roi/signal_roi_latest.json` | Machine-readable payload incl. both fingerprints |
| `data/roi/signal_roi_latest.csv` | Every resolved signal as a spreadsheet row |
| `data/roi/signal_roi_history.jsonl` | Append-only snapshot log |
| `docs/roi.html` | Dashboard version of the same payload |
| `savehumanity/signal_roi.py` | The engine (pure functions + CLI) |
| `scripts/h8c1d4f7a92b__roi_rank.py` | One-command entry point |
| `scripts/h9b7e2d5c481__backfill_signal_resolutions.py` | Grows the resolved sample by asking the demo API about the exact signalled tickers (read-only) |
| `.github/workflows/h2f9a7c3d15__roi_ranking.yml` | Scheduled: backfill → regenerate → `--verify` (build fails on drift) |
| `tests/test_roi_rank__sh214a4f89.py` | Arithmetic, universe rules, determinism, verify-fails-on-change |

---

## 8. Kalshi 4.0 front page (session sh24deb74c, 2026-12-29)

The single canonical entry point is now **`reports/ROI_LEADERBOARD.md`** (also the
generated block at the top of `README.md`), produced by
`savehumanity/roi_frontpage.py`. It recomputes the canonical (`signal_roi`) and
ladder (`roi_rank__sh6cae3694`) engines live from the committed DBs, cross-checks
them against each other and against the frozen `roi_rank` snapshot, and presents
every ROI view (R1–R6) in one reconciliation table with strategies, gate counts,
the k=1..10 minimum-gates sweep, gate diagnostics, price bands, category coverage
(everything except NBA is still `INSUFFICIENT_DATA`) and best/worst signals.

Verify in one command (offline, read-only): `python3 -m savehumanity.roi_frontpage --check`
→ `REPRODUCTION MATCH`. This page remains the method explanation behind it; nothing
here is superseded except the entry point.
