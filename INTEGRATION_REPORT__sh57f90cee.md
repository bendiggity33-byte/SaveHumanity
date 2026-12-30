# SaveHumanity integration session report — sh57f90cee (2026-12-30)

Branch: `arena/57f90cee-savehumanity`, branched from `main`
`70fdbff26937a7cfa62c2c2ab6dcdf8decce097a`.
Commits: `84c03506` (P1 live-tracker fixes + PR #416), `ee2a222e` (PR #420),
`a0dadfcb` (PR #421 combined), `051157aa` (P5 `|| true` publication fixes).

## PRs integrated / deferred

Integrated (cherry-picked onto current main, conflicts resolved to one
combined contract — no branch was merged blindly):

* **PR #416** (`d31673fd`): read-only exchange reconciliation
  (`savehumanity/exchange_reconciliation__sh831347c0.py` + CLI + 41 tests).
  Additive; no conflicts.
* **PR #420** (`f70e788d`): fill-confirmed accounting (`order_lifecycle.py`),
  authoritative ROI (`actual_roi.py`), writer serialization, per-game seeds,
  `checkpoint_db()`. Conflicts vs main: `live-tracker.yml`,
  `file_registry.json` (resolved: session P1 fixes kept; registry rebuilt).
* **PR #421** (`e4ddabac`): probability-basis schema v2, fee-NET accounting
  (`trade_accounting.py`), event-clustered stats (`research_stats.py`),
  authoritative reporting (`authoritative_report.py`), workflow audit.
  38 conflicted files resolved as below.

Deferred (inspected, not touched): open PRs #419, #418, #415, #414, #410,
#409, #396, #394, #393, #392, #391, #390, #384 and dependabot PRs. After this
branch merges, PRs #416/#420/#421 should be closed as superseded (their
commits are ancestors of this branch's history via cherry-pick; GitHub will
show them as such once pushed).

### Combined-contract decisions (PR #420 x PR #421 overlaps)

* `pnl_usd` is stored **NET of taker fees**, with `gross_pnl_usd`/`fees_usd`
  alongside (PR #421 basis; `trade_accounting.realized_row_economics` treats
  fee-recorded rows as stored-net, so the reverse choice would misstate).
* Settlement/exit/resolution quantity is the **confirmed filled quantity
  only** (PR #420): resting/accepted/submitted/rejected never settle;
  partial fills settle partially; atomic `UPDATE ... WHERE status=<as-read>`
  claims prevent duplicate settlements; `_already_settled` checked too.
* `db.py`: union of both column sets (avg-fill/entry-fee **and**
  gross/fees/fill-evidence/basis columns), combined idempotent migration,
  duplicate-settlement unique index with limitation logging, `checkpoint_db`
  retained. `SCHEMA_VERSION = 2`.
* Pipeline `_oos_evaluation`: PR #420 look-ahead guard (exclude post-tip
  simulations) applied **before** PR #421 per-event de-duplication.
* Exits: confirmed-sell-required and `kalshi_demo` local-close deferral
  (PR #420) with net exit economics (PR #421); partially-filled cancels
  remain settleable positions.
* Canonical per-event seed: `research_stats.event_seed` (PR #421);
  `simulation.derived_seed` (PR #420) retained as an equivalent helper.
* Tests updated openly to the combined contract (net expectations in
  `test_fill_accounting_actual_roi__sh3cc2740c`,
  `test_open_position_statuses__sh685652bf`); PR #421's version of the
  latter expected accepted/resting orders to settle at full quantity,
  which the directive forbids — the PR #420 version of that file was kept
  and its three gross assertions re-pinned to net.

## Critical defects fixed

1. **Live tracker null-`pnl` crash (P1).** `_merged_records()` sets
   `pnl=None` on unsettled evaluations; `.get("pnl", {}).get("settled")`
   returned `None` and raised `AttributeError` (reproduced locally against
   the committed `data/LEDGER.jsonl`: 1,939/2,025 rows). All 7 unsafe sites
   in `savehumanity/analysis.py` + `savehumanity_534a81c9/pipeline.py` are
   now `(row.get("pnl") or {}).get("settled")`. Regression tests:
   `tests/test_live_tracker_pnl_none__sh57f90cee.py` (6 tests).
2. **Empty `TRACKED_TICKERS` (P1).** `live-tracker.yml` now fails closed with
   a named error before checkout; the pipeline gained `--require-tickers`
   and no longer falls back to speculative discovery polls or hollow
   success. **Operator action still required:** set the `TRACKED_TICKERS`
   repository variable, otherwise the live tracker stays red (by design).
3. **Masked publication failures (P5).** Removed `|| true` from `git push`,
   `git add <existing paths>`, and `pip install` steps in 25 workflows;
   added missing `pipefail` to a piped pytest in
   `sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml`.
4. **Frozen-DB test drift (P4).** `CommittedDatabaseInvariants` re-pinned
   exactly to the current committed snapshot (141 settled / 24 games /
   47 tickers / stored_bet staked 18, net −24.62, cost 62.47 / all-settled
   staked 43, net −70.63 / Bonferroni-significant 24) plus SHA-256 pins for
   both committed DBs. `python -m savehumanity.roi_rank__sh6cae3694 --check`
   passes unchanged (`REPRODUCE OK`, payload
   `2fe0efb1…5086e4`, db `fb58ff40…6b1652`).

Workflow failures investigated: run `52781712007` (live-tracker `poll` job)
confirmed as defect (1). Raw logs for six failed jobs (live-tracker, cycle,
refresh_and_rebuild, canonical-cycle, daily-cycle) were unreachable (GitHub
log blobs returned EOF), so those were reproduced/addressed from code
inspection; no results were invented.

## Tests actually executed

* Full suite on the combined state: **2,076 collected, exit 0**
  (2,075 passed, 1 xfailed). Baseline on main was 6 failures (the
  frozen-DB invariants in (4)); after PR #420 alone it was 8 (6 + 2
  registry); registry regenerated via `savehumanity.ids.write_registry`.
* Targeted suites during integration: fill accounting/actual ROI, trade
  accounting, research stats, exits, multileague resolutions, open-position
  statuses, exchange reconciliation, authoritative report, schema-v2
  migration, workflow guards/audit, settlement/weather, defects 108-111,
  order safety, resolution ingest — all passing.
* Ruff clean on all touched Python files. All 88 workflow YAMLs parse.

## Reconciliation / ROI status

* Read-only reconciliation (PR #416) integrated; it never cancels, offsets,
  or hedges. Internal reconciliation (`trade_accounting.reconcile`) flags
  duplicate settlements, gross-stored legacy rows, and realized-without-
  fill-evidence rows; legacy rows keep their stored values (history
  preserved) and are restated only in reporting views.
* Actual demo ROI (exchange-confirmed, PR #420 `actual_roi` on the committed
  DB): clean subset n=2, +$7.71 gross (headline +$5.95 decomposed: fictitious
  exit +$0.66, REJECT-linked −$2.42); fee-net estimate +$4.93. Counterfactual
  accepted/rejected-signal books are reported separately, never blended.
* Signal-level ROI (`roi_rank__sh6cae3694`, committed DB): stored-BET book
  n=18, net −$24.62 on $62.47 cost (−39.41%); all-settled ladder staked n=43,
  net −$70.63. These are signal books, not the fill-confirmed actual book.
* Model validation (PR #421): basis-honest calibration — independent Brier
  0.2069 vs market 0.2121 over 16 unique events; event-clustered 95% CI
  includes zero. **No statistically supported edge is claimed.**
  Simulation scoring on verified finals only currently has n=0 (94 games
  with `verified=0`), reported honestly rather than borrowing unverified
  finals.

## Historical data

No new data was ingested this session (no Kalshi API reachability from the
sandbox; nothing was invented). Existing coverage gaps remain: verified
finals for simulation scoring are empty; weather/politics/culture/mentions
categories remain thin in the committed DB. Two-sided quotes/spreads are
stored where collectors already capture them (`price_ticks` carries
bid/ask/mid + seconds-to-close).

## Workflow automation (P5)

All 60 `contents:write` workflows share the `savehumanity-write`
concurrency group (0 unserialized writers); no `git pull -X ours` remains in
any workflow. 86 `|| true` instances remain in cleanup/tail/log contexts
(e.g. `git rebase --abort || true`, `tail log || true`) — inventoried for a
follow-up pass; none now mask pytest, publication, or installs. The 88
workflows were **not** consolidated into one canonical pipeline this
session (responsibilities not yet transferred/verified per directive).

## Remaining blockers / next tasks

1. Set repository variable `TRACKED_TICKERS` (operator) or live-tracker
   remains fail-closed red.
2. Close PRs #416/#420/#421 as superseded after this PR merges; review the
   other 15 open PRs against the combined state.
3. P5 follow-up: audit remaining 86 `|| true`; consolidate duplicate
   scheduled writers (88 workflows) with responsibility transfer;
   scoped-commit conversions beyond `git add <paths>`.
4. Collect verified finals into `games.verified=1` so simulation scoring
   and OOS evaluation have n>0; log known Kalshi API rate limits when
   collection resumes.
5. `data/savehumanity.db` is ~51 MB committed in git (near the 77 MB
   time-price file's league) — consider Git LFS/external snapshot storage
   with SHA-256 manifests; do not move history without a migration plan.
6. Legacy trade rows with `order_id_only` fill evidence remain labelled
   uncertain until exchange reconciliation covers them; $2.29 settleable
   backlog (8 trades, per PR #420 analysis) awaits confirmed fill evidence.

Demo-only restrictions, credentials, and historical records were preserved;
no real-money trading was enabled; no credential files were touched.
