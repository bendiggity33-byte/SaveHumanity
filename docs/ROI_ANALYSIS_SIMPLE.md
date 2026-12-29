# ROI analysis, explained (e005aa3b)

> **Parallel deliverable.** A parallel session (`arena/2d33ae93-savehumanity`, merged as
> PR #333) shipped `savehumanity/roi_rank.py` — a complementary one-contract,
> snapshot-committed ranker: `data/roi_dataset/signals_snapshot.csv` is hashed and frozen,
> ranking covers strategy/league/gate-count/price/EV/confidence groups with Bonferroni
> correction and a `rank --check` drift mode, report at `reports/ROI_RANKING.md`. Use it
> when you need multiple-testing control over the group family and no-DB reproduction;
> use this document's tooling when you need the 1-unit ladder-stake view, the
> BET-book like-for-like cut, per-signal ranks and the plain-English formulas.
> They cross-check numerically (flat-stake net −$1.33 both; stored-BET +$2.13 both).

The one-paragraph version: we have a database of every trade *signal* the system has
emitted. Some of those games are over. We match each signal to its **verified**
outcome (Kalshi's own resolution first, our finals database second, the ESPN finals
mirror third), replay what the 1-unit staking ladder *would have* risked, and compute
what was made or lost. Then we rank everything by ROI. One command reproduces the
whole thing from data committed in this repo.

Everything here is **Kalshi DEMO** data and a **read-only** analysis. No orders are
placed, no real money is involved, no strategy is promoted by this document.

---

## 1. The five numbers that matter

| Number | Plain-English meaning | Where it comes from |
|---|---|---|
| **Net PnL** | Total dollars won/lost after fees | Per-signal replay, summed |
| **Cost** | Total dollars staked (contracts × sent price) | Whole-cent limit price actually sendable to Kalshi |
| **ROI on cost** | Net PnL ÷ Cost × 100 | The headline ranking metric |
| **Win rate** | Share of settled signals that won (with a Wilson 95% interval) | Settled signals only |
| **maxDD** | Worst peak-to-trough drop of cumulative PnL, in dollars | Signals ordered by outcome time |

Fees are **assumed**: `fee = 0.07 × price × (1 − price)` per contract — the project's
frozen assumption, mirroring `config.fee_rate`. Gross PnL is reported alongside net in
`data/roi_rankings__e005aa3b.json`. If Kalshi's real fee schedule differs, both move
together and rankings are mostly unchanged (fees are symmetric in price).

## 2. Where the outcome data comes from (and why you can trust the match)

Priority order, first match wins:

1. **S1 — Kalshi's own resolution** (`market_resolutions.result`, `yes`/`no`).
2. **S3 — our main-DB final** (`games` row with status `final`, non-seed, both scores).
3. **S2 — ESPN finals mirror** (`data/savehumanity.sqlite3`, matched on date + both
   team names, sha256-verified, must cite `site.api.espn.com`).

Hard exclusions, always:

- **SEED synthetic signals** (`-SEED-` tickers / `SEED_SYNTHETIC` games) — excluded,
  they are fixtures, not markets.
- **Lookahead-tainted rows** — if the outcome evidence timestamp precedes the signal,
  the row is thrown out of *every* source. No peeking.
- Ties, missing scores, unknown legs → not settled, counted as unresolved.

The join implementation is **imported** from
`savehumanity/settlement_replay__sh5b82e809.py` (the frozen v2 replay), not
re-implemented — one code path, one truth.

## 3. How a signal becomes an ROI number

1. Signal stored: ticker, side, price, model probability, gates passed (0–10).
2. Outcome match (above) → `win` / `loss` / excluded.
3. **Ladder replay** (primary view): the standardized 1-unit confidence ladder sizes
   the bet — High 1.00 / Medium 0.50 / Low 0.25 / None 0 units, capped at 1 unit.
   Contracts = floor(stake cap ÷ whole-cent sent price). Zero-contract signals are
   counted as **unbet** (reported, never silently dropped).
   `ROI = 100 × net_pnl ÷ cost`.
4. **1-contract view** (uniform cross-signal view): every settled signal, one
   contract at the stored price. `net = (win?1:0 − price) − fee`; `ROI = 100 × net ÷ price`.
5. **Model-implied companion** (§4 of the report): ALL stored signals ranked by
   `contracts × EV/contract` under frozen model probabilities. This ranks
   *hypotheses*. It is not realized money and is labeled as such everywhere.

Group tables (strategy / category / gates / side / price bucket / decision) carry
`EXPLORATORY` (<10 settled), `PROVISIONAL` (10–29), or `RANKED` (≥30) labels.
Exploratory cells never head a ranking.

## 4. Ranking best signals by ROI

The report's §2 table is the answer to "which signals were best." Ordering is
deterministic: **ROI% desc → net PnL desc → signal id asc**. Because the pipeline
emits both legs of an event in repeated cycles, the same event appears multiple
times; a **per-ticker dedup** sensitivity view (lowest signal id per ticker) is
printed next to the raw ranking. If the story flips between the two, the raw
ranking was echoing duplicates.

As of the frozen run: the top-15 realized ladder ranking is dominated by longshot
YES moneyline legs (0.29–0.39) that won — 14 distinct games, 27 tickers, so read
"best signals" as *evidence tiers*, not as a license to bet longshots.

## 5. Reproduce it byte-for-byte

```bash
git checkout arena/e005aa3b-savehumanity
tools/reproduce_roi__e005aa3b.sh
```

or manually:

```bash
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python -m savehumanity.roi_ranking
```

What gets verified, in order:

1. **Frozen spec sidecar hash** — `strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.2.json`
   vs `.sha256` (v1.2 freezes methodology + `invariant_table_counts`: the canonical
   DB is rewritten by demo-only live collects, so routine byte churn with identical
   outcome-relevant row counts is a logged DEVIATION, not a failure; any count
   change is a hard failure). v1/v1.1 remain valid via `--spec`.
2. **DB hashes** — both committed DBs are hashed at run time and embedded in the
   report. Any change vs the freeze is a hard failure unless you pass
   `--allow-different-db`, which records a DEVIATION in the output. (v1 did exactly
   this: main moved under us with a demo-only live collect that rewrote the DB
   bytes; row counts were verified identical and v1 re-run produced identical
   results — hence v1.1, a byte-re-pin, not a methodology change.)
3. **Determinism** — the only wall-clock field is `generated_at`; pin it with
   `SOURCE_DATE_EPOCH` and the outputs are byte-identical across machines
   (verified on consecutive runs; CSV sha256 `78d6b614…` is stable across v1,
   v1.1 and v1.2 runs).
4. **CI replay** — `.github/workflows/roi-analysis__e005aa3b.yml` re-runs the frozen
   spec tests and the replay on every relevant push and uploads the three outputs
   as artifacts.

Outputs: `reports/ROI_RANKINGS__e005aa3b.md` · `data/roi_rankings__e005aa3b.csv`
(one row per settled ladder-bet signal, full audit trail) · `data/roi_rankings__e005aa3b.json`
(full payload).

## 6. Honest limitations — read before quoting

- **Small n.** 51 settled signals, 14 distinct games. Every group below 10 is
  EXPLORATORY. Nothing here promotes or retires a strategy.
- **Both legs emitted** ⇒ settled counts overstate independent trials.
- **Ladder ≠ sent orders.** This replays sizing; it does not claim fills.
- **Fee assumption** (0.07·p·(1−p)), not necessarily Kalshi's current schedule.
- **Model-implied ≠ realized.** §4/4b ranks hypotheses only.
- **Calibration gap.** Realized − model is negative at this n; simulators, not gates,
  are the binding constraint (see `reports/SETTLEMENT_REPLAY__sh5b82e809.md`).
- Frozen vs additive: sections marked ADDITIONAL (e.g. §4b seed-excluded watchlist)
  are not part of the frozen spec and were not pre-registered.

## 7. FAQ

**Why are REJECT signals ranked?** Because outcome evidence doesn't care what the
pipeline decided. The `by_decision` group splits them out: the stored-BET book
(+$2.13, +9.01% on $23.70 — matches the v2 stored-BET baseline exactly) is the book
that was actually taken; the REJECT column shows what *would* have happened, which
is calibration evidence, not a recommendation to defy the gates.

**Why not just use the strategy leaderboard?** `reports/STRATEGY_LEADERBOARD.md`
ranks *strategies* on recorded trade PnL and model-implied EV. This document ranks
*signals* on hold-to-settlement replay. Different questions; same data honesty rules.

**Can I quote +18.19% as "our ROI"?** No. Quote: "51 settled signals over 14 games
replayed to +$8.59 on $47.22 ladder cost (+18.19%), p=0.59 — not significant."
Until ≥30 distinct settled games accumulate, every ROI number is a hypothesis.

**Where does the staking ladder come from?** `savehumanity/staking.py`
(`confidence_tier_units` + `order_plan`), unit = 1% bankroll, 1-unit hard cap,
whole-cent sent price, cost ≤ stake invariant enforced.

**Spec / change control.** Methodology is frozen in
`strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.json` (+ sidecar hash `fc421db5…`, written
**before** any outcome join in this session). v1.1 re-pins the DB after main's
demo-only live collect; methodology text is byte-identical between v1 and v1.1
(unit-tested). Any methodology change = a new spec version, never an edit.
