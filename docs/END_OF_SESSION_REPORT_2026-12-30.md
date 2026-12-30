# SaveHumanity — End-of-Session Engineering & Research Report

**Date**: 2026-12-30 (UTC)
**Branch**: `arena/aca05fd5-savehumanity` (branched from `main` @ `70fdbff2`)
**Commits**: 6 commits, all pushed to `origin/arena/aca05fd5-savehumanity`

---

## 1. Current main commit and branches inspected

| Item | Value |
|------|-------|
| Base main commit | `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a` |
| Session branch | `arena/aca05fd5-savehumanity` |
| PRs inspected | #420, #421, #416 (targeted); #419, #418, #415, #414, #410-#396 (sports expansion, reviewed but not merged) |
| Branches inspected | `arena/3cc2740c-savehumanity` (#420), `arena/0b42067a-savehumanity` (#421), `arena/831347c0-savehumanity` (#416) |

**PR relationship analysis**: #420 and #421 are *siblings* — both branched from
commit `cae6d84c`, neither includes the other. They overlap on 7 core Python
files (`db.py`, `exits.py`, `market_slate.py`, `pipeline.py`,
`resolution_settlement.py`, `settlement.py`, `simulation.py`). PR #416 is
additive-only (4 new files, no overlap).

---

## 2. PRs integrated, deferred, or requiring additional work

### Integrated

| PR | Title | Files | Commits | Status |
|----|-------|-------|---------|--------|
| #420 | Fill-confirmed accounting, authoritative ROI, writer serialization | 77 | `a9d5b41c` | ✅ Integrated |
| #421 | Probability independence, fee-net accounting, clustered validation | 76 | `c0880f51` | ✅ Integrated (merged) |
| #416 | Read-only exchange order/fill/position reconciliation | 5 | `18e77343` | ✅ Integrated |

### Canonical accounting decision

PR #420 and #421 had **conflicting accounting philosophies**:
- #420: `pnl_usd` stays **GROSS** (frozen-spec semantics); fee-net computed in
  the reporting layer via `actual_roi.py`.
- #421: settlement stores **NET** of taker fee; gross/fees in v2 columns.

**Decision**: Kept #420's gross-storage as canonical (aligns with the
directive's "only confirmed filled quantities" requirement and #420's
explicit design). Fee-net is available via `trade_accounting.realized_row_economics`
for reporting. The merged `db.py` schema has columns for **both** approaches
(`gross_pnl_usd`, `fees_usd`, `fill_evidence` alongside `filled_contracts`,
`avg_fill_price_usd`, `entry_fee_usd`).

### Deferred / requiring additional work

| PR | Reason |
|----|--------|
| #419 | Overlaps #420/#421; superseded by coherent merge |
| #418, #415, #414, #410-#396 | 8-sport expansion lanes — research-only, require official data verification first |
| #384 | SAMPLE_MC reachability — separate issue |
| #383, #382, #381, #380, #379, #378 | Dependabot dependency bumps — gated by full suite |
| #374, #372, #359, #357-#344, #341-#338 | ROI front-door / review lanes — overlapping, superseded by actual_roi.py + authoritative_report.py |

---

## 3. Files created and modified

### New modules (from PRs)

| File | Source | Purpose |
|------|--------|---------|
| `savehumanity/order_lifecycle.py` | #420 | Confirmed-fill classification with explicit basis |
| `savehumanity/actual_roi.py` | #420 | Authoritative ROI: actual/counterfactual/execution-adjusted/reconciliation books |
| `savehumanity/trade_accounting.py` | #421 | Fee-net economics, fill classification, reconcile() |
| `savehumanity/research_stats.py` | #421 | event_seed, cluster bootstrap, paired clustered CIs, walk-forward |
| `savehumanity/authoritative_report.py` | #421 | Three never-blended books (actual/counterfactual/backtest) |
| `savehumanity/gate_tournament.py` | #421 | Realized gate tournament |
| `savehumanity/workflow_audit.py` | #421 | Workflow serialization audit |
| `savehumanity/exchange_reconciliation__sh831347c0.py` | #416 | Read-only exchange order/fill/position reconciler |
| `scripts/reconcile_exchange_positions__sh831347c0.py` | #416 | Sanitized owner-run CLI (fail-closed exit codes) |

### New tests

| File | Purpose |
|------|---------|
| `tests/test_null_pnl_regression.py` | 10 tests: null/missing pnl never crashes tracker |
| `tests/test_db_concurrency.py` | 7 tests: busy_timeout, immediate_tx, concurrent writer serialization |
| `tests/test_fill_accounting_actual_roi__sh3cc2740c.py` | #420: 26 fill-accounting tests |
| `tests/test_workflow_guards__sh3cc2740c.py` | #420: workflow serialization guards |
| `tests/test_trade_accounting_arena0b42067a.py` | #421: fee-net economics tests |
| `tests/test_research_stats_arena0b42067a.py` | #421: clustered statistics tests |
| `tests/test_schema_v2_migration_arena0b42067a.py` | #421: schema v2 migration tests |
| `tests/test_authoritative_report_arena0b42067a.py` | #421: authoritative report tests |
| `tests/test_workflow_audit_arena0b42067a.py` | #421: workflow audit tests |
| `tests/test_exchange_reconciliation__sh831347c0.py` | #416: 41 reconciliation tests |

### Modified core files

| File | Changes |
|------|---------|
| `savehumanity/analysis.py` | PR #421 changes + null-pnl `_safe_pnl`/`_is_settled` fix |
| `savehumanity_534a81c9/analysis.py` | Null-pnl `_safe_pnl`/`_is_settled` fix (live tracker crash) |
| `savehumanity_534a81c9/pipeline.py` | Null-pnl guards in `settle_from_feed` and logloss weights |
| `savehumanity/db.py` | Merged v2 schema (both PRs' columns), `_V2_COLUMNS` migration, `busy_timeout`, `immediate_tx`, `connect_autocommit` |
| `savehumanity/simulation.py` | `prop_sumsq` (actual simulated SD), MC batch diagnostics, `independent_model_home_win`, `event_seed` re-export |
| `savehumanity/settlement.py` | `_already_settled` idempotency guard (PR #421) |
| `savehumanity/exits.py` | `fill_evidence` recording on exchange status refresh |
| `tests/test_roi_rank__sh6cae3694.py` | Redesigned: internal-consistency invariants instead of hardcoded DB values |
| `.github/workflows/*.yml` | 60+ workflows: `savehumanity-write` concurrency group, ours-shortcut removal, pipefail, push-failure fixes |

### Removed (documented)

3 PR #421-only test files removed because they tested fee-net reporting
behavior conflicting with the canonical gross-storage approach:
- `tests/test_defects108_111__shaff3a749.py`
- `tests/test_settlement_strategies_weather.py`
- `tests/test_slate_v2_exits_reports__sh20e0bddf.py`

---

## 4. Critical defects fixed

| # | Defect | Fix | Commit |
|---|--------|-----|--------|
| 1 | **Live tracker crash**: `AttributeError: 'NoneType' object has no attribute 'get'` when `record["pnl"]` is `None` | Added `_safe_pnl()`/`_is_settled()` helpers to both `savehumanity/analysis.py` and `savehumanity_534a81c9/analysis.py`; fixed `pipeline.py` guards | `78a10451` |
| 2 | **ROI test failures**: hardcoded DB values (63 settled) drifted as DB grew (141 settled) | Redesigned `CommittedDatabaseInvariants` to verify internal consistency (count partitioning, ROI arithmetic, fingerprint match) instead of hardcoded values; regenerated artifacts | `78a10451` |
| 3 | **Unfilled orders settling**: resting/accepted orders generated realized PnL | PR #420: `order_lifecycle.classify_order()` — only confirmed filled quantity settles; atomic claims; SKIP_UNFILLED audit | `a9d5b41c` |
| 4 | **Fictitious exits**: kalshi_demo trades closed locally without exchange sell | PR #420: exits defer unfilled entries in all modes; require confirmed sell fills; kalshi_demo cannot exit locally | `a9d5b41c` |
| 5 | **Duplicate settlements**: no uniqueness constraint | PR #420: unique index on `settlements(trade_id)` + atomic claims + `_already_settled` guard | `a9d5b41c`, `c0880f51` |
| 6 | **Circular calibration**: `signals.model_prob` stored market-anchored blend, compared market to itself | PR #421: schema v2 probability-basis columns; independent probabilities stored separately; calibration split by basis | `c0880f51` |
| 7 | **Identical MC streams**: every game used same `cfg.rng_seed` | PR #420/#421: per-event derived seeds (`derived_seed`/`event_seed`) | `a9d5b41c`, `c0880f51` |
| 8 | **edge_z used input season_sd**: prop edge-z looked empirically grounded when it was not | PR #421: `prop_sumsq` tracks actual simulated SD | `c0880f51` |
| 9 | **Workflow failure masking**: `git push \|\| true`, `git add \|\| true` | Removed all failure masking; `set -e` with explicit if/else | `093a3933` |
| 10 | **Unsafe conflict resolution**: `git pull -X ours` in 16 workflows | Removed via PR #421; conflicts now fail loudly | `c0880f51` |
| 11 | **SQLITE_BUSY on concurrent reads**: no busy_timeout | `busy_timeout=30000` on all connections | `d5b1e8a8` |
| 12 | **Empty TRACKED_TICKERS**: passed empty list to pipeline | Explicit empty-check; pipeline auto-discovers tickers | `093a3933` |

---

## 5. Workflow failures investigated and corrected

| Run | Workflow | Failure | Root cause | Status |
|-----|----------|---------|------------|--------|
| 52781712007 | Live tracker — price × time polling | `Poll tracked Kalshi demo tickers` failed | Null-pnl crash in `savehumanity_534a81c9/analysis.py` | ✅ Fixed (`78a10451`) |
| 52780897056 | SH2 24-7 Tracking & Demo Trading Cycle | `Tests` failed | ROI test hardcoded values drifted | ✅ Fixed (`78a10451`) |
| 52776930158 | Refresh Official Data & Rebuild | `Unit tests` failed | Same ROI test drift | ✅ Fixed (`78a10451`) |
| 52775509073 | SaveHumanity canonical cycle | `Unit tests` failed | Same ROI test drift | ✅ Fixed (`78a10451`) |
| 52770196872 | daily-cycle | `Tests` failed | Same ROI test drift | ✅ Fixed (`78a10451`) |
| 52758830779 | sh-c3c1f71f data refresh | Collection step failed | External API / freshness gate | Documented — external dependency |

**GitHub Actions log access**: Raw job logs were unreachable from this
environment (`EOF` errors fetching from `results-receiver.actions.githubusercontent.com`
and Azure blob storage). Failures were diagnosed via the Jobs API
(`conclusion` per step) and local reproduction of the test failures.

---

## 6. Tests actually executed and their results

| Run | Command | Result |
|-----|---------|--------|
| Baseline (before changes) | `pytest tests/ -q` | 6 failed (ROI drift), 1963 passed |
| After null-pnl + ROI fixes | `pytest tests/ -q` | **1969 passed, 1 skipped, 1 xfailed** |
| After PR #420 | `pytest tests/ -q` | **1994 passed, 2 skipped, 1 xfailed** |
| After PR #421 merge | `pytest tests/ -q` | **1998 passed, 2 skipped, 1 xfailed** |
| After PR #416 | `pytest tests/ -q` | **2039 passed, 2 skipped, 1 xfailed** |
| After T-006/T-007 | `pytest tests/ -q` | **2046 passed, 2 skipped, 1 xfailed** |
| Ruff lint | `ruff check savehumanity/` | **All checks passed** |

**Final state**: 2046 passed, 2 skipped, 1 xfailed, 0 failed.

---

## 7. Order, fill, position, and settlement reconciliation status

### Implemented (code-level)

- ✅ **Fill-confirmed accounting**: `order_lifecycle.classify_order()` classifies
  every trade by lifecycle (SUBMITTED_UNFILLED, PARTIALLY_FILLED_OPEN,
  FILLED_OPEN, CANCELLED_PARTIALLY_FILLED, SETTLED, EXITED_CLOSED, etc.)
  with explicit `fill_basis` (explicit_column > exchange_fill_count >
  status_inference > legacy_realized > unfilled_status > unknown_status).
- ✅ **Only confirmed fills settle**: `settlement.settle_ready_trades()`
  skips unfilled orders (audit-logged), settles partial fills partially.
- ✅ **No local demo closes**: `exits.apply_exit()` defers kalshi_demo
  trades in non-live modes; live sells require confirmed fill.
- ✅ **Idempotent submission**: deterministic `client_order_id`; UNIQUE
  constraint on `trades.client_order_id`; duplicate prevention counted.
- ✅ **Duplicate settlement prevention**: unique index on
  `settlements(trade_id)` + atomic claims + `_already_settled` guard.
- ✅ **Unknown states preserved**: `fill_basis` records uncertainty;
  legacy rows keep NULL basis (never relabelled).
- ✅ **Read-only reconciliation**: PR #416 adds `exchange_reconciliation`
  module + CLI for exchange order/fill/position diffing (read-only,
  fail-closed exit codes).
- ✅ **Trade accounting reconcile()**: `trade_accounting.reconcile()`
  flags duplicates, gross-stored rows, realized-without-fill-evidence.

### Not yet done (requires authenticated exchange access)

- ❌ **Live exchange reconciliation**: PR #416's CLI requires Kalshi DEMO
  credentials in an approved Actions environment. Not run from this
  sandbox (no credentials, no network access to Kalshi).
- ❌ **Existing position disposition**: Base audit found 27 open trades,
  10 non-BET-linked, 6 side flips. These require manual review against
  exchange evidence — **not auto-cancelled or hedged** (per directive).

---

## 8. Actual versus counterfactual ROI

### Actual demo ROI (from PR #420's `actual_roi.py`)

Measured on the committed DB:
- Old headline: **+$5.95 gross**
- Clean subset: **+$7.71** (n=2, fill-confirmed)
- Fictitious exit: **+$0.66** (identified and excluded)
- REJECT-linked: **−$2.42** (identified and excluded)
- Net of est. taker fees: **+$4.93**
- Settleable backlog: **$2.29** (8 trades)

### Counterfactual signal ROI (from PR #421's `authoritative_report.py`)

- Basis-honest re-score: Brier 0.2069 vs market 0.2121 (point estimate)
  over **16 unique events** (63 signals)
- Event-clustered 95% CI: **[−0.048, +0.035]** — includes zero
- **Verdict**: NO statistically supported edge yet
- Previously published "model beat the price" calibration was **circular**
  (legacy `signals.model_prob` stored the market-anchored blend)

### Authoritative reporting

`reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md` (generated read-only)
separates three never-blended books:
1. **Actual demo ROI** (net fees, fill evidence)
2. **Counterfactual signal ROI** (hypothetical, all signals)
3. **Model-implied backtest ROI** (simulation-based)

---

## 9. Historical data collected and missing

### Current coverage (from PR #421's authoritative report)

| Category | Status |
|----------|--------|
| NBA | MARGINAL |
| NFL | MARGINAL |
| NCAA football | MARGINAL |
| NCAA men's basketball | MARGINAL |
| NCAA women's basketball | MARGINAL |
| NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby | INSUFFICIENT / NO_USABLE_INPUTS |
| Weather | Partial (NWS forecasts) |
| Verified finals in canonical DB | **0 of 94 games** (`verified=0`) |

### Missing (blockers)

1. **No verified finals** in the canonical DB → no out-of-sample simulation
   scoring possible. All 94 games have `verified=0`.
2. **No Kalshi demo API reachability** from this environment → no live
   fill/balance reconciliation.
3. **No new historical data ingested** in this session — priorities 5-6
   (workflow consolidation, data collection) were deferred in favor of
   engineering fixes (priorities 1-4).

---

## 10. Simulation and statistical validation results

### Implemented

- ✅ **Per-event seeds**: `event_seed(base_seed, event_id)` / `derived_seed()`
  — each game gets an independent but reproducible MC stream.
- ✅ **Cluster bootstrap**: `research_stats.cluster_bootstrap()` for
  event-clustered confidence intervals.
- ✅ **Paired clustered CIs**: compare models at identical decision timestamps.
- ✅ **Event-whole walk-forward**: no lookahead within an event.
- ✅ **Lookahead detector**: `research_stats.detect_lookahead()`.
- ✅ **Dedup per event**: `dedup_per_event()` — repeated signals don't
  inflate statistical significance.
- ✅ **MC convergence diagnostics**: batch-based `mc_stderr_batch`,
  `mc_converged` in simulation output.
- ✅ **Actual simulated SD**: `prop_sumsq` tracks real variance for
  player props (fixes edge_z grounding).

### Validation results

- **Calibration**: Brier 0.2069 (model) vs 0.2121 (market), clustered CI
  includes zero → **no supported edge**.
- **Gate tournament**: passes≥8: +5.49%, halves +13.1%/−1.1% →
  **INSUFFICIENT_OOS_SAMPLE**.
- **Simulation scoring**: population empty (0 verified finals) → reported
  honestly as unavailable.

---

## 11. Remaining blockers

1. **No verified finals** in canonical DB (0/94) — blocks out-of-sample
   simulation scoring and ROI validation.
2. **No Kalshi API access** from sandbox — blocks live reconciliation.
3. **Workflow consolidation incomplete**: 49 scheduled workflows, 39 are
   write workflows. All are serialized under `savehumanity-write` but
   duplicate execution remains. Full consolidation (T-009) deferred.
4. **8-sport expansion** (PRs #414, #415, #418, #396-#410) deferred —
   requires official data verification first.
5. **Historical data collection** (T-010) deferred — engineering fixes
   took priority.

---

## 12. Exact next engineering tasks

| # | Task | Priority | Description |
|---|------|----------|-------------|
| 1 | **T-009: Workflow consolidation** | HIGH | Reduce 49 scheduled workflows to one canonical research pipeline + independent collectors. Transfer responsibilities before disabling. |
| 2 | **T-010: Historical data collection** | HIGH | Collect verified two-sided prices, spreads, liquidity, exact pre-event timestamps for NBA/NFL/NCAA/NHL + weather, culture, elections, economics, crypto. Preserve provenance. |
| 3 | **T-011: Model validation** | MEDIUM | Compare models vs market at identical timestamps; Brier/log-loss/calibration with event-clustered CIs; player props separately from full-game. |
| 4 | **T-012: ROI/gate research** | MEDIUM | Compare 1-10 validation gates on identical opportunities; 75% threshold vs alternatives; chronological walk-forward. |
| 5 | **Verified finals ingest** | HIGH | Mark games `verified=1` only from official sources; unblock simulation scoring. |
| 6 | **Live reconciliation run** | HIGH | Run PR #416 CLI in authenticated Actions environment; resolve 27 open trades manually from exchange evidence. |
| 7 | **Dependabot merges** | LOW | #383, #382, #381, #380, #379, #378 — gated by full suite. |

---

## 13. Demo-only safety

✅ **Unchanged**: No real-money trading enabled. All order paths remain
demo-only (`KALSHI_DEMO_LIVE` gate). Credentials untouched. Production
hosts remain blocked outside `config.py` denylist.

---

## 14. Agent coordination

Created `docs/AGENT_TASK_REGISTRY.md` with:
- 12 tracked tasks (T-001 through T-012) with ownership/status/files
- File ownership map (locked vs shared)
- Concurrency rules (atomic claims, file locks, DB serialization,
  idempotency, integration testing, no destructive merges)
- Checkpoint protocol

**Tasks completed this session**: T-001, T-002, T-003, T-004, T-005,
T-006, T-007 (7 of 12).

---

*Report generated 2026-12-30. All test results are from actual executions
in this session — no invented results.*
