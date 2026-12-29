# ROI METHOD — frozen specification `roi-v1.1`

**UID:** sh-d59ba290-roi-v1 · **Engine:** `savehumanity/roi.py` · **Renderer:** `savehumanity/roi_report.py`
**Frozen:** 2026-12-29. Any change to a rule below requires a new spec version and a new frozen
dataset. Numbers produced under a spec version must always be reproducible under that version.

* `roi-v1` — initial spec (canonical-DB settlements only).
* `roi-v1.1` — **current.** Adds supplementary timestamped settlement captures (see §2.1) and a
  `markets.close_time` fallback for markets whose settlement came from a capture. Raised the
  evidence base from 51 to 57 settled signals and from 155 to 243 resolved markets without
  changing a single measurement rule.

---

## 1. Why this document exists

Before this spec, ROI numbers in this repository were produced ad hoc. The same underlying
settlements yielded figures that differed by tens of percentage points depending on whether the
author used a mid price or an ask, counted both team tickers of one game, allowed a `$0.00` entry,
or included resting orders. That makes a leaderboard meaningless: you cannot rank strategies whose
scores were not measured the same way.

`roi-v1` fixes **one** definition of a bet, **one** fee model, **one** settlement rule, **one**
ranking key, and **one** reproducibility contract. Everything else is a view over that.

---

## 2. The unit of work: one bet

| Element | Rule | Rationale |
|---|---|---|
| Size | 1 contract, no compounding, no sizing ladder | ROI must measure the *signal*, not the staking policy |
| Side | Whatever the rule under test says (`yes` or `no`) | — |
| Entry (YES buy) | `yes_ask` at the last observation at or before `close_time` | Ask is the price a buyer actually pays |
| Entry (NO buy) | `1 − yes_bid` at the same observation | Buying NO is selling YES; you receive the bid |
| Entry fallback | midpoint, flagged `price_basis='mid_fallback'` | Only when the book has no firm quote — always disclosed |
| Valid entry | strictly `0 < entry < 1` | `$0.00` is a stale/dead quote, not a free lottery ticket |
| Fee | `0.07 × entry × (1 − entry)` | Repo standard (`savehumanity/staking.py`), charged on entry |
| Exit | Hold to settlement. No stops, no early exits, no discretion | Removes an unmodelled degree of freedom |
| Payout | `$1.00` if the bought side is the settled winner, else `$0.00` | Kalshi binary contract |
| PnL | `payout − entry − fee` | — |
| ROI | `PnL ÷ (entry + fee)` | Capital actually at risk, fee included |

**Settlement source.** Only a recorded `result ∈ {yes, no}` counts. Derived or inferred
settlements are never used. A signal without a matching verified resolution is dropped and counted
in `dataset.skipped`.

**2.1 Supplementary settlement captures (`roi-v1.1`).**
Some finalized resolutions exist in the repository's own timestamped capture files but were never
ingested into `market_resolutions` — for example a full NBA game with 460 archived price ticks and
no stored settlement. `SUPPLEMENTARY_RESOLUTION_CAPTURES` reads those files and merges them **under**
the canonical DB:

* a record is used only when `status == 'finalized'` and `result ∈ {yes, no}`;
* the canonical DB **always wins** — a capture may only fill a gap, never overwrite;
* any disagreement is written to `dataset.resolution_provenance.conflicts` and reported, never
  silently resolved;
* when a capture carries no `close_time`, the `markets.close_time` for that ticker is used instead
  (a lookup, not an inference);
* every signal and market row records `resolution_source`, so a reader can always tell where its
  outcome came from.

**No lookahead.** The entry observation must satisfy `ts ≤ close_time`. A test
(`test_observations_after_close_never_enter_the_panel`) pins this.

---

## 3. The three tiers (never blended)

| Tier | Source | What it answers | Current n |
|---|---|---|---|
| `signal` | `signals` ⋈ verified resolutions | Did the model's own signals make money? | 57 settled (11 BET) |
| `market` | resolved markets with a pre-close observation | Does an edge survive without the model? | 243 markets |
| `demo` | `trades` with `source='kalshi_demo'`, status closed/settled | What did the money we committed actually do? | 2 realised |

Tier `market` exists specifically to be a **control**: if a "model edge" also shows up in a rule
that never looks at the model, the edge is in the data, not in the model.

---

## 4. The six market validation gates (cumulative)

| Level | Gate | Rule |
|---|---|---|
| 1 | `RESOLVED` | the market has a verified `yes`/`no` settlement |
| 2 | `FIRM_QUOTE` | `0 < bid < ask ≤ 1` at the entry observation |
| 3 | `FRESH_120M` | the entry observation is within 120 minutes of `close_time` |
| 4 | `DENSE_10` | at least 10 pre-close observations were captured |
| 5 | `MID_BAND` | `0.05 ≤ midpoint ≤ 0.95` (the market is not already decided) |
| 6 | `ONE_PER_EVENT` | one market per event, lowest ticker wins deterministically |

Gate 6 is not cosmetic: Kalshi lists one market per team, so a two-team game is **two** tickers
that are perfectly anti-correlated. Counting both doubles the sample and halves the true variance.

The ten model gates (`EDGE_EV`, `PROVENANCE`, `RISK_LIMITS`, …) are read from `validation_gates`
and are reported per-signal; `PROVENANCE` and `RISK_LIMITS` are hard gates.

---

## 5. Statistics

| Metric | Definition | Note |
|---|---|---|
| `roi_pct` | `100 × Σ PnL ÷ Σ cost` | Dollar-weighted, not the mean of per-bet ROIs |
| `roi_lcb_pct` / `roi_ucb_pct` | 5th / 95th percentile of 2,000 seeded bootstrap resamples | **The ranking key is `roi_lcb_pct`** |
| `win_rate` | `wins ÷ n` | Reported, never used to rank |
| `ev_usd` | `Σ PnL ÷ n` | Expected value per bet |
| `t_stat` | `mean(PnL) ÷ (sd(PnL) ÷ √n)` | One-sample, no annualisation |
| `p_value` | two-sided normal approximation on `t_stat` | Exact enough at n ≥ 30; disclosed as approximate below |
| `q_value` | Benjamini–Hochberg across the tier, computed **after** de-duplication | Controls the "we tried 60 things" problem |
| `perm_p` | one-sided outcome-shuffle null, 2,000 permutations, costs held fixed | Market tier only |
| `max_dd_usd` | worst peak-to-trough of the settlement-ordered equity curve | Dollars, not percent |
| `profit_factor` | `Σ gains ÷ |Σ losses|` | Capped at 999 when there are no losses |
| `Brier` | `mean((p − outcome)²)` over settled signals | 0 perfect, 0.25 coin flip |

**Ranking key = `roi_lcb_pct`.** Ranking by raw ROI lets a 3-bet fluke top the board; ranking by
the pessimistic end of the interval makes a small sample sink itself. This is the single most
important anti-overfitting decision in the spec.

**Status thresholds:** `n ≥ 30` → `RANKED`; `10 ≤ n < 30` → `PROVISIONAL`; `n < 10` →
`INSUFFICIENT`. A `PROVISIONAL` row may never justify increasing stake.

**De-duplication.** Two groups that contain exactly the same bets (same ticker, side, entry) are
one experiment. They are collapsed into a single row with an alias list, before any
multiple-testing correction. Skipping this step both inflates the apparent number of discoveries
and inflates every q-value.

---

## 6. Reproducibility contract

```
python -m savehumanity.roi build    # data/roi/roi_dataset_v1.json + .sha256
python -m savehumanity.roi rank     # reports/ROI_SIMPLE.md, reports/roi/*.csv, dashboard
python -m savehumanity.roi verify   # exit 0 iff the DB still reproduces the frozen hash
python -m savehumanity.roi all      # build + rank
```

* `dataset_sha256` is a SHA-256 over the canonical JSON of `{signals, markets, trades}` with sorted
  keys and sorted rows. Build wall-clock time and file paths are **excluded** from the hash.
* `rank` reads only the frozen JSON. The scoreboard therefore stays stable while the live database
  keeps growing — a report and its hash always travel together.
* `verify` re-derives the dataset from the live DB. A mismatch is a **failure**, not a warning: it
  means the frozen snapshot and the database disagree and some report is stale.
* The bootstrap and permutation seeds are derived as `SHA256(SEED|tier|strategy|gates)`, so results
  are deterministic and independent of evaluation order.
* Every report prints the dataset hash it was produced from.

**Verified:** running `all` twice on the same database produces byte-identical
`ROI_SIMPLE.md`, `roi_dashboard.html` and all five CSVs.

---

## 7. Known limitations (do not paper over these)

1. **Sample size.** 57 settled signals and 243 resolved markets is not enough to certify any model
   group. The only `RANKED` groups are market-tier baselines, which exist to show what losing looks
   like.
2. **Coverage.** 240 of 297 signals have no verified settlement yet. Eight categories have resolved
   markets with prices (NBA, NFL, NCAA Football, NCAA Men's/Women's Basketball, Crypto, Other,
   Perps/Futures); only NBA has settled model signals.
3. **Execution realism.** Queue position, partial fills, market impact and order latency are not
   modelled. Simulated ROI is an upper bound on live ROI.
4. **Prices are observations, not fills.** A tick proves a quote existed, not that it was available
   in the size we would have needed.
5. **Fee model.** `0.07 × p × (1 − p)` per contract is Kalshi's published shape rounded per
   contract; the real schedule rounds up per order. Differences are sub-cent at our sizes.
6. **Tier `demo`** has 2 realised trades. It is displayed for honesty and is never ranked.

---

## 8. Change log

| Version | Date | Change |
|---|---|---|
| `roi-v1` | 2026-12-29 | Initial frozen spec: single bet definition, three tiers, six market gates, LCB ranking, seeded bootstraps, de-duplication before BH, `build`/`rank`/`verify` CLI |
| `roi-v1.1` | 2026-12-29 | Supplementary timestamped settlement captures merged under the canonical DB (DB wins, conflicts reported); `markets.close_time` fallback; category backfill from the markets table then `config.categorize_series`. Evidence base 51→57 signals and 155→243 markets. No measurement rule changed. |
