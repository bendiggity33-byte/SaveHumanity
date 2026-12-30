# SaveHumanity — Current-State Engineering & Research Improvement: Session Report

Branch: `arena/c01b0b04-savehumanity` (from `main` @ `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a`, 2026-12-30T15:46:37Z)
Date: 2026-12-30. Demo-only throughout; no real-money trading enabled; no credentials touched.

## 1. Branches / PRs inspected

Open PRs inspected via GitHub API + fetched branches (shallow clone; tree-to-tree diffs used):

| PR | Branch | State found | Disposition |
|---|---|---|---|
| #420 | `arena/3cc2740c-savehumanity` | CONFLICTING/DIRTY, 80 files (+4404/−518) | **Integrated coherently** (see §3) |
| #421 | `arena/0b42067a-savehumanity` | CONFLICTING/DIRTY, 96 files (+7071/−709) | **Integrated coherently** (see §3) |
| #416 | `arena/831347c0-savehumanity` | MERGEABLE, 4 new files (+1863) | **Integrated as-is** (clean) |
| #419 | `arena/f0b5f8d9-savehumanity` | CONFLICTING, 52 files | Inspected; **not integrated** — its authoritative-report/trade-accounting work is superseded by the merged #420+#421 implementations; its `gate_tournament_controlled` is deferred (the #421 tournament in the authoritative dashboard already replays required-passes 1..10 on identical opportunities) |

## 2. Workflow failures investigated (GitHub Actions, 2026-12-30)

Recent failed runs sampled: `52781712007`, `52772505490` (Live tracker), `52780897056`,
`52776930158` (Refresh Official Data — Unit tests), `52775509073`, `52766477346`
(canonical cycle — Unit tests), `52770196872` (daily-cycle). Raw logs were
unfetchable (`EOF` from the log receiver), but failed steps were identified via the
runs API and reproduced locally:

1. **Live tracker crash (P1)** — `savehumanity_534a81c9/pipeline.py` dereferenced
   `.get("pnl", {}).get("settled")` at two sites; a merged ledger row with
   `"pnl": null` raises `AttributeError`. Same latent pattern existed in canonical
   `savehumanity/analysis.py` (5 sites + 2 direct `r["pnl"]["roi"]` accesses).
2. **Empty `TRACKED_TICKERS`** — `live-tracker.yml` interpolated
   `${{ vars.TRACKED_TICKERS }}` unquoted into the shell line; empty → invalid CLI
   invocation / silent auto-discovery API sweep, reported as a normal run.
3. **Unit-test failures in canonical/refresh cycles** — the 6
   `CommittedDatabaseInvariants` ROI tests hard-coded live-DB counts (settled=63…)
   while bot cycles had grown the DB (settled=141). Reproduced locally: exactly
   those 6 failures out of ~1,700 tests pre-fix.
4. Also found: `roi_rank.compute()` crashed with `ValueError` for any DB path
   outside the repo root (e.g. CI `/tmp` smoke DBs).

## 3. Critical defects fixed (files)

**P1 — live tracker**
- `savehumanity/analysis.py`: new `pnl_or_empty()` / `pnl_settled()` guards; every
  pnl access routed through them.
- `savehumanity_534a81c9/pipeline.py`: both null-pnl dereferences replaced with
  `isinstance(...)` guards.
- `.github/workflows/live-tracker.yml`: rewritten — canonical
  `savehumanity.arena_d6aa.cli track`, tickers via env, explicit
  `NO_TICKERS_CONFIGURED` skip (no API request, reported as skipped in the step
  summary), shared writer-serialization group, scoped `git add`, rebase-retry
  push that fails loudly (no `-X ours`).

**P2/P3 — fill-confirmed accounting, fail-closed protection (integrated #420 + #421)**
- New: `savehumanity/order_lifecycle.py`, `savehumanity/actual_roi.py` (#420);
  `savehumanity/trade_accounting.py`, `savehumanity/research_stats.py`,
  `savehumanity/authoritative_report.py`, `savehumanity/workflow_audit.py` (#421);
  `savehumanity/exchange_reconciliation__sh831347c0.py` + CLI script (#416, read-only).
- Updated from #420: `settlement.py`, `exits.py`, `resolution_settlement.py`,
  `market_slate.py`, `pipeline.py`, `cycle__sh9531e0ea.py`, `kalshi_client.py`
  (mock transport now honestly rests unless `immediate_fill=True`), `models.py`,
  `simulator.py`, plus its updated contract tests.
- `savehumanity/db.py`: **merged** #420+#421 schema work — fill columns
  (`filled_contracts`, `avg_fill_price_usd`, `entry_fee_usd`), v2 probability-basis
  columns (`independent_model_prob`, `probability_basis`, …), gross/fee columns,
  `SCHEMA_VERSION=2`, guarded one-settlement-per-trade unique index,
  `checkpoint_db()` verified-backup primitive, `canceled` terminal status.
- `savehumanity/settlement.py`: added #421's `_already_settled()` idempotency guard
  alongside #420's atomic status-claim (defense in depth).
- `savehumanity/simulation.py`: **merged** #420 (`derived_seed`, n_sims≥1 guard) +
  #421 (independent vs market-anchored bases, MC batch diagnostics, simulated prop SDs).
- `savehumanity/gate_tournament.py`, `savehumanity/signal_roi.py`: #421 fee-net,
  basis-aware versions.
- `savehumanity/sports_coverage.py`: `position_block_reason()` now **fails closed**
  (returns a block reason on any DB error instead of `None`).
- `savehumanity/roi_rank__sh6cae3694.py`: `_rel_or_str()` — no crash for DBs
  outside the repo root.

**P4 — reproducibility**
- `tests/test_roi_rank__sh6cae3694.py`: exact-value assertions moved to a new
  `FrozenFixtureInvariants` class (deterministic in-test fixture DB); live-DB checks
  are now structural plus the strong fingerprint gate (committed
  `payload_sha256` must equal fresh recompute). No assertion was deleted — exact
  counts (signals_total=3, settled=2, wins=1, spread, ranks) are asserted on the
  fixture where they cannot drift.

**P5 — workflow consolidation (serialization layer)**
- All 60 `contents: write` workflows now share
  `concurrency: {group: savehumanity-write, cancel-in-progress: false}` (54 files changed).
- All 16 `git pull -X ours` shortcuts replaced with rebase-or-abort.
- pytest pipes to `tail` now run under `set -o pipefail` (2 files);
  `h4f5a488e23a__daily_pipeline.yml` unit-test step unmasked from
  `continue-on-error`; `pipeline.yml` push failure now emits `::error::` + `exit 1`
  instead of a warning.
- `savehumanity/workflow_audit.py` audit on the repo: **ok=true** (88 workflows,
  49 scheduled, 60 writers, 0 without canonical group, 0 ours-shortcuts).

**Regression tests added**
- `tests/test_priority1_3_regressions__arena_c01b0b04.py` (6 tests: null-pnl,
  fail-closed guard, workflow guards).
- Integrated PR tests: exchange reconciliation (41), fill accounting/actual ROI (21),
  workflow guards (5), trade accounting + schema v2 + research stats +
  authoritative report (all passing).

## 4. Tests actually executed

- Pre-fix baseline: `pytest tests -q` → **6 failed** (all
  `CommittedDatabaseInvariants` live-count assertions), rest passed.
- Post-integration targeted suites: exchange reconciliation, fill accounting,
  workflow guards/audit, trade accounting, schema migration, authoritative
  report, research stats, ROI rank — all pass.
- `ruff check savehumanity/` — all checks passed.
- Full suite re-run after report + registry regeneration (result recorded in PR).

## 5. Reconciliation status (read-only, from generated reports)

Generated fresh from the committed DB (read-only):
`reports/ACTUAL_ROI.md` (`data/roi/actual_roi_latest.json`) and
`reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md` (`data/research/authoritative_latest.json`,
sha256 in file).

- Trades by status: closed 5, executed 17, resting 10. `settlements` table: **0 rows**
  (legacy rows predate settlement-row writes) — flagged, not rewritten.
- Actual (fill-confirmed) book: n=5, gross $5.95, net ≈ $4.93–$5.23 depending on
  fee-estimate basis → ROI ≈ +33–34%. **Small-n; all 5 are `order-id-only` legacy
  rows with inferred fills (0 confirmed-fill evidence)** — treat as legacy-uncertain,
  not as verified edge.
- Counterfactual signal book: 141 resolved / 351 signals, 24 unique events,
  1-contract net −$3.93 on $73.93 → **ROI −5.3%** (hypothetical; model Brier 0.1914
  vs market 0.1772, model did **not** beat market). Calibration basis today is
  `legacy_unknown` (n=141) because pre-v2 rows carry no probability basis.
- No positions were cancelled/offset/hedged; reconciliation code is read-only.

## 6. Historical data coverage (honest inventory)

`market_resolutions` rows by category: Economics 868, NBA 665, NFL 635,
NCAA WBB 634, NCAA MBB 622, NCAAF 565, Other 494, Crypto 137, Esports 89,
Weather 40, NHL 35, Perps/Futures 9. `price_ticks`: 85,073 ticks / 29,055 tickers.
Markets table: 104,789 markets, all with bid+ask present.

**Insufficient / unusable despite resolved-market counts:** games with
`status='final' AND verified=1` in the main DB: **0** → verified-outcome
model scoring population is empty (authoritative dashboard claims no score);
`settlements`: 0 rows; pre-v2 signals have no probability basis; legacy trades
have no fill evidence. Resolved markets ≠ usable historical prediction data —
exactly the trap the directive warns about. No quotes/resolutions were invented.

## 7. Remaining blockers / deferred (exact next tasks)

1. **Production DB migration**: committed `data/savehumanity.db` predates v2/fill
   columns. Code migrates idempotently on writer `connect()`; do not hand-migrate
   the binary in a PR — let the canonical-cycle writer do it, then commit the
   migrated DB via the serialized writer workflow.
2. **Legacy scheduled writers**: 49 scheduled workflows remain (incl. `cycle.yml`
   running legacy `src/run_pipeline_…`). Serialization makes them safe to run in
   parallel; retiring each requires verifying its responsibilities transferred to
   the canonical cycle — do it cycle-by-cycle using `workflow_audit` inventory.
3. **#419 follow-up**: evaluate `gate_tournament_controlled` against the merged
   #421 tournament; promote only with event-clustered OOS evidence.
4. **Fill-evidence backfill**: legacy executed/settled trades (n=5 realized book)
   need exchange-fill evidence before their PnL can be called verified; the
   read-only reconciler in #416 is the tool.
5. **Verified finals**: populate `games.verified=1` finals so the independent-vs-
   market calibration has a real headline population (currently n=0).
6. **Gate research (P8)** once 1–5 land: 1–10 required-passes tournament already
   shows −5.3% at every threshold on identical opportunities (24 events,
   insufficient OOS sample) — no configuration is promotable; preserve this
   negative result.

## 8. Files created / modified (summary)

Created: `savehumanity/{actual_roi,order_lifecycle,trade_accounting,research_stats,authoritative_report,workflow_audit,exchange_reconciliation__sh831347c0}.py`,
`scripts/reconcile_exchange_positions__sh831347c0.py`, 8 test files,
`reports/ACTUAL_ROI.md`, `reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md`,
`data/roi/actual_roi_latest.json`, `data/research/authoritative_latest.json`,
this report. Modified: 54 workflow files (serialization/ours/pipefail),
`savehumanity/{analysis,db,settlement,exits,resolution_settlement,market_slate,pipeline,cycle__sh9531e0ea,kalshi_client,models,simulator,simulation,gate_tournament,signal_roi,sports_coverage,roi_rank__sh6cae3694}.py`,
`savehumanity_534a81c9/pipeline.py`, 8 existing test files (contract updates from
#420), `file_registry.json` (regenerated, 0 collisions).
