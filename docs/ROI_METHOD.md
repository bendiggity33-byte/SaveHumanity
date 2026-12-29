# ROI METHOD — frozen specification `roi-v1.2`

**UID:** sh-d59ba290-roi-v1 · **Engine:** `savehumanity/roi.py` · **Renderer:** `savehumanity/roi_report.py`
**Frozen:** 2026-12-29. Any change to a rule below requires a new spec version and a new frozen
dataset. Numbers produced under a spec version must always be reproducible under that version.

* `roi-v1` — initial spec (canonical-DB settlements only).
* `roi-v1.1` — adds supplementary timestamped settlement captures (see §2.1) and a
  `markets.close_time` fallback for markets whose settlement came from a capture. Raised the
  evidence base from 51 to 57 settled signals and from 155 to 243 resolved markets without
  changing a single measurement rule.
* `roi-v1.2` — **current.** Settlement is delegated to the frozen pre-registered resolver
  (`settlement_replay__sh5b82e809.resolve_signal`), which adds the S1/S2/S3 evidence hierarchy,
  SEED-exclusion and a **lookahead guard**. Numbers are unchanged on today's data (all 57 are S1,
  0 lookahead-tainted) — this is a consistency and safety change, not a re-measurement.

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

**2.2 One settlement definition (`roi-v1.2`).**
The engine does not implement its own "did this settle?" logic. It calls
`settlement_replay__sh5b82e809.resolve_signal`, the frozen pre-registered resolver, so the ROI
board and the settlement replay can never disagree about what settled. That resolver provides:

* priority **S1** Kalshi resolution → **S3** verified final on the signal's own game row →
  **S2** verified ESPN final matched by date and team pair;
* **SEED exclusion** — a signal from a `SEED_SYNTHETIC` fixture is never scored, whatever else
  matches;
* a **lookahead guard** — if the settlement evidence timestamp is at or before the signal
  timestamp, the signal is excluded (`lookahead`) rather than scored, because the outcome was
  already knowable when the "signal" was emitted;
* a leg-identity guard — a signal is only settled from a game result when the market's
  `side_team` identifies which side it holds.

Every skipped signal is counted by the resolver's own status name in `dataset.skipped.signals`
(`seed_excluded`, `unresolved_no_evidence`, `lookahead`, …), so the excluded mass is always
visible.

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
| `signal` | `signals` ⋈ frozen resolver (S1/S2/S3) | Did the model's own signals make money? | 57 settled (11 BET), all S1 |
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

### 5.1 Walk-forward holdout (the overfitting tripwire)

Ranking by LCB answers "could this be luck?" It does not answer "did this only work once?"
A chronological holdout does, and on a sample this small it is the cheapest defence available.

| Item | Rule |
|---|---|
| Split | settled signals sorted by `ts`, cut at the median index (`len // 2`). **Never** random — random splits leak the future into the past |
| Candidates | 11 fixed predicates, all in `WALK_FORWARD_CANDIDATES`: `ALL`, `DECISION_BET`, `DECISION_REJECT`, `GATES_GE_8`, `GATES_GE_9`, `GATES_EQ_10`, `EV_GE_0.03`, `EV_GE_0.05`, `EDGE_GE_0.05`, `GATE_PASS_EDGE_EV`, `GATE_FAIL_EDGE_EV` |
| Minimum | `MIN_WALK_FORWARD_N = 5` settled bets **in each half** before any verdict |
| `CONSISTENT` | both halves ≥ 5 bets and both ROI > 0 |
| `EARLY_ONLY` | early > 0, late ≤ 0, both halves large enough |
| `INCONSISTENT` | early ≤ 0 and late ≤ 0 |
| `INCONCLUSIVE` | either half below the minimum — the honest answer for almost everything here |

The candidate list is frozen with the spec so the holdout cannot be re-searched until something
passes. A walk-forward verdict **never changes a rank**, a tier or a q-value; it is a separate,
non-ranking diagnostic. Reporting it is mandatory precisely because it is unflattering.

**Current result (dataset `d83fe903…`, 57 settled signals):**

| Candidate | Early | Late | Verdict |
|---|---|---|---|
| `EV_GE_0.05` | 9 / +51.0% | 8 / +27.0% | CONSISTENT |
| `GATES_GE_8` | 12 / +24.5% | 10 / +3.1% | CONSISTENT |
| `DECISION_BET` | 10 / +36.3% | 1 / −100.0% | INCONCLUSIVE — effectively absent from the late half |
| `EV_GE_0.03`, `EDGE_GE_0.05`, `GATE_PASS_EDGE_EV` | +36.3% / +18.3% / +36.3% | −7.3% each | EARLY_ONLY |
| `ALL` | 28 / −6.8% | 29 / −3.2% | INCONSISTENT |

Read together: the headline `BET` edge lives almost entirely in the early half of the sample, so it
is a statement about one period, not a repeatable edge. `EV_GE_0.05` and `GATES_GE_8` are the only
two candidates that earned in both halves, and both are still far below `n ≥ 30`. This is the
finding a leaderboard alone would have hidden.

### 5.2 Power: how much evidence an edge needs

A null result is only informative next to the sample size that produced it. The spec therefore
publishes the sample a given edge size would need, using the textbook one-sample test on
per-bet PnL with the volatility this data actually shows:

```
required_n(roi) = ceil( ((z_0.95 + z_0.80) · sd ÷ (roi · mean_cost))² )
mde_roi         = (z_0.95 + z_0.80) · sd ÷ √n ÷ mean_cost
```

with `z_0.95 = 1.6449`, `z_0.80 = 0.8416` (one-sided 5%, 80% power), `sd` the sample standard
deviation of per-bet PnL in dollars, and `cost` the stake. Inputs come from the frozen dataset, so
the table moves only when the data does.

**Current result (57 settled signals, sd `$0.447`, mean stake `$0.517`):**

| Edge to certify | Settled bets needed | Have | Short by |
|---|---|---|---|
| 5% | 1,855 | 57 | 1,798 |
| 10% | 464 | 57 | 407 |
| 20% | 116 | 57 | 59 |
| 30% | 52 | 57 | 0 |

At n = 57 the smallest detectable edge is ≈ **28.5%**. The `BET` subset (n = 11) can only detect
≈ **115%**, and certifying a +20% edge there would take ≈ 364 accepted-and-settled bets.

Consequence for the roadmap: the binding constraint is settled volume, not strategy cleverness.
Collecting ~400 more settled signals is worth more than any new rule tested on the current 57.
This table is why "0 of 20 groups significant" is reported as a statement about the dataset rather
than about the strategies.

---

## 6. Reproducibility contract

**Determinism.** The dataset file, the six CSVs, the markdown report and both HTML copies are
byte-stable across rebuilds; `scripts/run_roi__sh_d59ba290.py` asserts this over 10 artifacts and
exits 1 on drift. The dataset carries no wall-clock stamp — only `as_of_utc`, the latest observed
evidence — so a rebuild of unchanged data produces no diff.

**CI.** `.github/workflows/roi-ci__sh_d59ba290.yml` runs on every pull request that touches the
ROI files: the 49 unit tests, then `verify` (does the database still reproduce the frozen hash?)
and `rank` + `diff` (are the committed reports still reproducible byte-for-byte, i.e. not
hand-edited?).

Scope note, verified on PR #347: a workflow **first introduced on a feature branch does not run for
that branch's own pull request** — `pull_request` events only execute workflows already present on
the base branch (dispatch and schedule likewise 404 for branch-only files). So this gate activates
on the next ROI pull request after merge. The PR that introduced it was instead covered by the
repo's existing `tests`, `CI — tests` and `unit (3.11/3.12)` workflows, all green.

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

## 7.1 Reconciliation with the parallel ROI ranker

A separate session shipped `savehumanity/roi_rank.py` + `reports/ROI_RANKING.md` (spec
`ROI_RANK_v1`) on `main`, ranking the same signals from a committed CSV snapshot. The two
implementations are deliberately independent, which makes them a useful cross-check:

| Quantity | `roi_rank.py` (main, ROI_RANK_v1) | this engine, before captures | interpretation |
|---|---|---|---|
| settled signals | 51 | 51 | identical evidence set |
| whole-set ROI | −5.2% | −5.0% | agrees within the return-definition difference (they divide by price, we divide by price+fee) |
| `BET` ROI | +28.7% (n=10) | +27.4% (n=10) | same direction and magnitude |
| `REJECT` ROI | −9.7% (n=41) | −9.4% (n=41) | same |
| significant after correction | 0 | 0 | same conclusion |

Two independent implementations landing on the same sign, magnitude and null result is the
strongest evidence in this repository that the numbers are real properties of the data rather
than of one author's code. They differ in scope, not in agreement: `roi_rank.py` covers the signal
tier with a walk-forward split; this engine adds the market-control tier, the gate ladder, the
pricing autopsy, calibration, the demo tier and the `build`/`rank`/`verify` hash contract.

## 8. Change log

| Version | Date | Change |
|---|---|---|
| `roi-v1` | 2026-12-29 | Initial frozen spec: single bet definition, three tiers, six market gates, LCB ranking, seeded bootstraps, de-duplication before BH, `build`/`rank`/`verify` CLI |
| `roi-v1.5` | 2026-12-29 | The frozen dataset file is now a **pure function of the database**: the wall-clock `built_utc` stamp is gone, replaced by `as_of_utc` derived from the latest *observed* evidence (never a scheduled close). Two rebuilds are byte-identical, so a scheduled run produces no no-op commit and a diff answers "did the data change?". `dataset_sha256` and every published number are unchanged (`d83fe903…`). |
| `roi-v1.4` | 2026-12-29 | Adds the **power analysis** (§5.2): required sample size per edge size and the minimum detectable edge at the current n. Planning diagnostic only; cannot change a rank. New `reports/roi/roi_power.csv`. |
| `roi-v1.3` | 2026-12-29 | Adds the **walk-forward holdout** (§5.1): median-timestamp split, 11 frozen candidates, `MIN_WALK_FORWARD_N = 5` per half, four verdicts. Diagnostic only — it cannot change a rank, tier or q-value. New `reports/roi/roi_walk_forward.csv`; `roi_gate_ablation.csv` also written. Dataset hash unchanged. |
| `roi-v1.2` | 2026-12-29 | Settlement delegated to the frozen pre-registered resolver (S1>S3>S2 hierarchy, SEED exclusion, lookahead guard, leg-identity guard). Excluded signals counted by resolver status. No number changed on current data. |
| `roi-v1.1` | 2026-12-29 | Supplementary timestamped settlement captures merged under the canonical DB (DB wins, conflicts reported); `markets.close_time` fallback; category backfill from the markets table then `config.categorize_series`. Evidence base 51→57 signals and 155→243 markets. No measurement rule changed. |
