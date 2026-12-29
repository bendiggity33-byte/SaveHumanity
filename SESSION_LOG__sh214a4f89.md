# SESSION LOG — arena/214a4f89-savehumanity ("Kalshi github 4.0")

**Date:** 2026-12-29 · **Branch:** `arena/214a4f89-savehumanity` · **Base:** `c2d5826`
**Directive:** *"turn our ROI analysis and make it simple to understand and a way to reproduce
the results and rank best signals by ROI."*

---

## 1. What the state was before this session

| Artefact | Problem for the stated goal |
|---|---|
| `reports/STRATEGY_LEADERBOARD.md` + `savehumanity/leaderboard.py` | Correct, but ranks **trades** (24 stored, 2 closed → "PROVISIONAL" only, ROI −12.2% on n=2). Nothing about signals. |
| `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (841-line module) | The right resolver, but the output is a research grid (144 configs, Bonferroni), not a ranked answer. |
| `savehumanity/gate_tournament.py` (448 lines) | 432 gate configs; ROI is model-implied/mark-to-market because `settled_n=0` at the time, explicitly labelled "hypotheses, not realized profit". |
| `analysis.py`, `deep_analysis.py`, `settled_analysis__sh04453c81.py` | Three more ROI calculations with three different conventions. |
| Root of the problem | **297 stored signals, 24 trades, 2 with PnL.** Every "ROI" in the repo was either a 2-trade number or a model-implied projection, and no page said which. |

So the gap was not a missing calculation — it was **one comparable rule, applied to the
signal universe, with a reproducibility contract and a plain-English label on every row.**

## 2. What was built

1. **`savehumanity/signal_roi.py`** (`roi-rank-v1`)
   - Universe = every stored signal, bucketed `RESOLVED` / `PENDING` / `EXCLUDED_SYNTHETIC` /
     `EXCLUDED_LOOKAHEAD` / `EXCLUDED_BAD_DATA`. Nothing is silently dropped and nothing
     unresolved is scored as zero.
   - One metric for every row: **1 contract at the recorded price, held to verified
     settlement, net of the published taker fee.**
   - Outcomes reuse the frozen resolver (`settlement_replay__sh5b82e809`: S1 exchange
     resolution > S3 verified final > S2 ESPN finals, lookahead-guarded) so the ROI page and
     the replay can never disagree about what settled.
   - Rankings: strategy, gate count, BET vs REJECT, category, price band, side, resolver
     source, strategy × gate count, individual signals. Plus **per-gate discrimination**
     (ROI when passed vs failed) and a **calibration block** (model vs market Brier /
     log-loss / realized rate / edge vs market).
   - Verdicts are plain English and sample-size aware: `NO DATA`, `NO EVIDENCE`,
     `DIRECTIONAL`, `RANKED`, `STRONG`; groups under 30 resolved signals always sort below
     ranked ones.
   - Reproducibility: `input_fingerprint` (rows consumed) + `result_fingerprint` (numbers
     produced) + DB SHA-256, `--verify` CLI, `mode=ro` access, no network, no randomness,
     no clock inside either fingerprint.
2. **`reports/SIGNAL_ROI_RANKING.md`** — the human page: bottom line first, a glossary, then
   the ranked tables, the pending queue, the exclusions and the exact reproduction commands.
3. **`data/roi/signal_roi_latest.json`** + **`data/roi/signal_roi_history.jsonl`**
   (append-only, deduped on result fingerprint, with a trend section).
4. **`scripts/h8c1d4f7a92b__roi_rank.py`** — one command, three modes.
5. **`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`** — asks the **demo** API about
   the exact signalled tickers (`GET /markets/{ticker}`, read-only, no order path) because a
   crowded settled-market sweep is what leaves finished events unscored. Skips `-SEED-`
   tickers and tickers whose only signals sit on synthetic games.
6. **`.github/workflows/h2f9a7c3d15__roi_ranking.yml`** — every 6h: backfill → regenerate →
   `--verify`; the build fails if the published numbers stop reproducing.
7. **`docs/roi.html`** + dashboard nav — the same payload, so the dashboard and the markdown
   cannot tell different stories.
8. **`docs/ROI_IN_60_SECONDS.md`** — method, worked fee arithmetic, labels, limits.
9. **`tests/test_roi_rank__sh214a4f89.py`** — 16 tests.

## 3. First measured answers (canonical DB, 2026-12-29)

```
297 stored signals → 51 resolved · 126 pending · 120 synthetic excluded
net −$1.33 on $26.33 staked · ROI −5.1% · win rate 49.0% · p = 0.69
```

Read honestly: **indistinguishable from zero, on a sample that cannot yet rank a strategy.**
The page says that in its first sentence rather than reporting a number without its `n`.

What the tables add:

| Finding | Value | Interpretation |
|---|---|---|
| BET vs REJECT | +27.4% (n=10) vs −9.4% (n=41) | Filter looks directionally right; both provisional |
| `edge_ev` gate | +28.8% passed vs −13.9% failed → **+42.7 pts** | The EV floor is doing real work |
| `risk_limits` gate | +27.4% vs −9.4% → **+36.8 pts** | Consistent with the filter result |
| `edge_vs_market` gate | −9.2% passed vs +11.2% failed → **−20.4 pts** | Counter-productive at this n — flagged, not acted on |
| `liquidity`, `agreement` | ±0.5 pts | No measurable discrimination yet |
| `freshness`, `provenance`, `sample_mc`, `concentration`, `event_integrity` | never failed | Untested by this sample (no failures to compare) |
| Calibration | Brier 0.2050 (model) vs 0.2140 (market); log-loss 0.6000 vs 0.6150; realized 49.0% vs market 48.0% | Model *did* beat the price slightly — fees and paying above the edge still made the book negative |
| Price bands | $0.50–0.70 = +17.3% (n=16); $0.10–0.30 = −50.2% (n=7) | Consistent with the −20.4 pt `edge_vs_market` anomaly: cheap longshots lose |
| Pending | 126 signals, next close 2026-12-31T01:00Z | The ranking grows automatically as these resolve |

## 3b. Self-improvement section (§16) and two defects caught while building it

`roi_rank.recommendations()` turns the measured table into evidence-carrying proposals
(`sample_is_the_constraint`, `edge_eaten_by_cost`, `effective_gate`, `counterproductive_gate`,
`untested_gate`, `filter_adds_value`/`filter_inverted`, `price_floor_candidate`). Every row
cites the numbers that fired it, carries an evidence strength, and is labelled
`PROPOSED (nothing changed)` — the module writes no threshold and no DB row. Rendered as §16
of the report and as a list on `docs/roi.html`.

Two defects found by the session's own tests, both fixed:

1. **History pollution.** `write_outputs` defaulted the snapshot log to the repo path, so a
   test that wrote a temp payload appended a fixture result (resolved=1, ROI +93.2%) to the
   real `data/roi/signal_roi_history.jsonl`. History now defaults *next to the payload*, and a
   regression test pins it. The polluted line was identified by fingerprint and removed.
2. **`--verify` false negatives.** Gating pass/fail on the DB file SHA-256 meant any unrelated
   write (a price tick, the dashboard's own `meta` upsert) flipped verification to MISMATCH —
   a check that would have failed constantly and been ignored. Pass/fail is now the two
   fingerprints, with the DB hash reported as informational and explained in the output.

## 3c. Multiple-comparison control added after the first read

The first version printed a raw p-value per row across ~10 tables of the same 51 signals.
That invites the classic error ("p=0.085 in the 7/10 row!"). Added:

- `bh_adjust()` — Benjamini–Hochberg q-values, order preserving, `None`-safe;
- `_apply_fdr()` — attaches `q_value` / `significant_fdr` to every ranking family and
  re-derives the verdict on q;
- a `q (FDR)` column in every group table and a glossary row explaining why verdicts use q.

Effect on the current data: every q > 0.05, i.e. **nothing on the page is statistically
significant yet**. That strengthens the headline's honesty rather than weakening it, and it
prevents a future reader from promoting a row on an unadjusted p. Four tests pin the
arithmetic (hand-worked m=4 example), `q ≥ p`, `None` handling and verdict precedence.

## 3d. Why 126 signals are still pending — investigated, not assumed

Before concluding "just wait", the pending set was audited:

- All 126 sit on `kalshi_demo_event_ticker` games dated 2026-12-28/29 with `status='scheduled'`
  and **zero** rows in `market_resolutions` — genuinely no evidence in the DB.
- 0 of them match the ESPN finals index on (date, teams). A relaxed join that ignores the date
  finds 10 "matches" — and every one of those is a `SYNTHETIC (not official)` row in the
  legacy finals DB. Settling from them would have manufactured 126 fake outcomes and inflated
  the ranking's `n`. The resolver's official-URL requirement is what stopped it, and a new
  test pins that requirement through the ROI path so a future "fix" cannot quietly reintroduce
  it (also flagged in `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Conclusion: pending is correct. The honest next step is the read-only resolution backfill in
  Actions, or re-ingesting official finals for 2026-12-27..29 — not a looser join.

## 4. Verification performed

| Check | Result |
|---|---|
| `python3 -m savehumanity.signal_roi --verify` on the canonical DB | **REPRODUCTION MATCH** (db, input, result fingerprints all equal) |
| `pytest tests/test_roi_rank__sh214a4f89.py` | 30 passed |
| `pytest` (whole repo) | **1587 passed, 1 skipped, 4 xfailed, 5 xpassed** |
| `pytest tests/test_pipeline.py tests/test_artifact_integrity_ordering__sh685652bf.py` | passed (pipeline step 8 writes artefacts before the registry is hashed) |
| Seed-mode pipeline smoke run into a temp root | `roi_ranking` summary key present, `SIGNAL_ROI_RANKING.md` written, registry consistent (32 files, 0 collisions) |
| DB read-only proof | test hashes the DB before/after `build()` — unchanged |
| Dashboard | `docs/roi.html` renders the same headline/rankings; nav entry added |
| Determinism | two consecutive builds → identical fingerprints; `generated_at` the only moving field |
| Negative control | mutating one resolution flips `--verify` to MISMATCH |
| Recommendation rules | 3 tests: every rule is `PROPOSED`, cites numbers, never alters scored totals; empty universe yields the single `no_data` rule |
| History isolation | test proves a temp payload writes its history next to itself, not into the repo log |

## 5. Deliberate decisions (and why)

- **One contract, not the staking ladder.** The ladder weights a ranking by stake size; the
  question was "which signal is best", not "which trade was biggest". The ladder view stays
  in `reports/STRATEGY_LEADERBOARD.md`.
- **Reuse the frozen resolver instead of writing a fifth outcome path.** A second resolver
  would be a second truth.
- **Nothing unresolved is scored.** 126 pending signals are published as a queue, and the
  page's headline counts them. Reporting them as zero would have produced a tidy, wrong
  answer.
- **Fingerprints over prose.** "Reproducible" is only meaningful if drift is *detected*, so
  the workflow runs `--verify` and fails the build on mismatch.
- **Wire into the pipeline after the ledger seal, before the registry hash.** That ordering
  is what keeps `file_registry.json` consistent and the published DB hash truthful.
- **Backfill only the signalled tickers.** It is the narrow, highest-yield fix for the real
  bottleneck (resolved n) without touching any frozen threshold.

## 6. Open items / next session

1. Run `h2f9a7c3d15__roi_ranking.yml` in Actions with the demo secrets → expect several of
   the 50 candidate tickers to resolve and the ranking's `n` to rise. The workflow commits
   the new resolutions and the new snapshot.
2. Re-check `edge_vs_market` at n≥100 before any threshold is touched. Its −20.4 pt edge is
   a hypothesis, not a licence to edit a frozen pre-registration.
3. Non-sports coverage — **and its prerequisite, now measured.** §13.0 shows settled markets
   in economics (373), crypto (137), weather (40) and culture with zero signalled markets.
   §13.2 then asks the harder question: of 4,160 settled markets only 71 have a usable
   two-sided quote, and the best single category has 30. Every one of those 30 is pre-close,
   so NBA is the only category where a naive-baseline study is even possible, and every other
   category is at **zero**. A price captured after the result is lookahead, not a backtest.
   **Conclusion: category expansion is blocked on price capture, not on modelling** — the
   recommendation `price_history_prerequisite` states this in the report. An earlier idea for
   this session (a per-category "buy YES at the last quote" baseline) was dropped for exactly
   this reason rather than shipped with a lookahead defect.
4. Consider a paired-test version of the BET-vs-REJECT comparison (the current comparison is
   unpaired and therefore indicative only).

## 3e. The automation published a stale number for a day (fixed 2026-12-29)

After #338 merged, the scheduled workflow became dispatchable and I ran it twice: a dry run
(`apply=false`) and a real one (`apply=true --limit 80`). Both were green, all steps
`success`. The backfill artefact said `resolved: 4, signals_newly_scoreable: 12`.

The published ranking still said **51 resolved**. Rebuilding the same DB by hand said **63**.

Cause: `actions/checkout@v4` pins the SHA that *triggered* the run. `needs: resolutions`
orders the jobs but does not move the checkout, so the rank job built its report from a DB
snapshot taken before the previous job's `chore(roi): resolution backfill` commit landed.
Every step was green, `--verify` passed (the numbers *did* reproduce — from the stale DB), and
the page was simply out of date. This is the worst class of defect in this project: not a
crash, a confidently wrong artifact.

Fix: the rank job now runs `git fetch origin $GITHUB_REF_NAME && git reset --hard origin/...`
before building anything, and `test_workflow_rank_job_refreshes_before_ranking` pins the
ordering so the reset step cannot be deleted without failing CI. The backfill also now writes
its counts into the job summary, so "0 resolved because everything is still `active`" is
visible in the UI instead of being inferred from a JSON artefact.

What the correct sample says (63 resolved, 114 pending, 120 synthetic excluded):
net **−$1.65** on **$32.65** staked, **ROI −5.1%**, win rate 49.2%, p=0.654, max DD $2.24 —
still indistinguishable from zero, still no FDR-significant row anywhere. The extra 12 signals
moved the *shape* of the hints: `BET` n=12 +34.1%, `REJECT` n=51 −10.1%, `6/10` gates n=10
+6.9%, and the `$0.50–0.70` band that used to read +17.3% (n=16) now reads **−1.0% (n=19)**.
A 12-signal increase flipped a "promising" band to zero. That is the entire argument for the
30-signal ranking bar in one table.

## 3f. A later bot commit silently deleted six settled bets (2026-12-29)

While resolving the `main` merge I noticed my rebuild said 57 resolved where an hour
earlier it said 63. The DB had *more* rows than before (4,164 → 4,775 resolutions), so the
"data only grows" instinct said nothing was wrong. It was wrong twice: `price_ticks`
41,107 → 44,099 while still missing 797 rows the older copy had, and the four official
`kalshi_demo` settlements my own backfill job had fetched for `MINDEN-{MIN,DEN}` were gone.

Signals 108/109/158/159/202/203 (six bets, all `KXNBAGAME-26DEC28MINDEN-*`) had quietly
moved from "resolved" to "no resolution row", i.e. back into the pending queue. No alarm
anywhere: their absence looks exactly like "not settled yet".

`scripts/h1d5c3e8a96__db_continuity.py` now does two things: `check` fails when an
append-only table shrinks (wired into the workflow after the checkout reset), and `union`
re-inserts missing rows from a donor snapshot, insert-only, keyed by natural key. Running
it restored 2 settlements + 797 ticks, and the ranking came back to **63 resolved with the
byte-identical result fingerprint** `21c2dc8ea498d416…` — proof that the repair was exact
and not a re-derivation of something similar.

The rank job also refuses to publish a ranking whose resolved count fell below the last
published one. That is a tripwire, not a cure: the underlying cause is one mutable binary
DB committed by concurrent writers (LIMITATIONS R10), and the durable fix — single writer,
or append-only JSONL unioned on read — belongs in its own session.

Post-repair sample: 63 resolved / 160 pending / 128 synthetic excluded of 351 signals →
**−$1.65 on $32.65 staked, ROI −5.1%**, win 49.2%, p=0.654, no FDR-significant row.

## 3g. The page was correct in the report and wrong on `main`

After #346 merged I checked `origin/main:reports/ROI_BOTTOM_LINE.md` and read
"No stored signal has a verified outcome yet — 8 signal(s) are synthetic fixtures". The
published page had been overwritten with **fixture data from the test suite**.

Cause: `write_outputs` had gained `brief_path=OUT_BRIEF` (a repo path) as its default. Tests
call it with tmp json/md paths and assume every other default is inert; one of them wasn't.
This is the second time this exact bug has appeared (it was fixed for `history_path` in the
first batch), which is the signal that the guard, not the discipline, was missing.

Fixed three ways: the default is now `None` (the CLI derives the brief from `--md`, so
redirecting the report moves the brief too), a regression test asserts a json/md-only call
touches nothing in the repo, and `tests/conftest.py` now hashes every file under `reports/`,
`data/roi/` and `docs/` at session start and fails the suite if any digest changes. The
first version of that guard compared `git status` and silently missed the case, because the
artefact was already dirty from my own regeneration — content digests don't have that hole,
and I verified the guard fires by deliberately polluting a page in a throwaway test.

`git status` after a full run is clean by construction now, instead of by instruction.
