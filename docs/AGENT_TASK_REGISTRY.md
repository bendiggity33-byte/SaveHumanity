# SaveHumanity Agent Task Registry

**Purpose**: Shared task ownership registry for concurrent agents. Each agent MUST
claim a task ID before modifying files. Tasks are scoped to prevent overwrite conflicts.

**Concurrency model**:
- Tasks are atomic: only one agent may hold a task's `owner` field.
- File ownership is declared per task. Agents must not touch files owned by other active tasks.
- Shared DB writes require the `savehumanity-write` concurrency group (GitHub Actions).
- Integration testing is mandatory before any task is marked `completed`.

---

## Task Registry

| ID | Title | Owner | Status | Files | Dependencies | Checkpoint |
|----|-------|-------|--------|-------|--------------|------------|
| T-001 | Fix live tracker crash (`.get()` on null pnl) | arena-agent | ✅ completed | `savehumanity/analysis.py`, `savehumanity_534a81c9/analysis.py`, `savehumanity_534a81c9/pipeline.py`, `tests/test_null_pnl_regression.py` | — | 10 regression tests pass |
| T-002 | Fix ROI reproducibility tests (committed DB drift) | arena-agent | ✅ completed | `tests/test_roi_rank__sh6cae3694.py`, `data/roi_rankings__sh6cae3694.json`, `reports/ROI_ANALYSIS.md` | T-001 | 17 tests pass; full suite 1969 passed |
| T-003 | Integrate PR #420 (fill-confirmed accounting) | arena-agent | in_progress | `savehumanity/order_lifecycle.py`, `savehumanity/db.py`, `savehumanity/settlement.py`, `savehumanity/exits.py`, `savehumanity/pipeline.py`, `savehumanity/market_slate.py`, `savehumanity/simulation.py` | T-001 | — |
| T-004 | Integrate PR #421 (probability independence, fee-net, stats) | arena-agent | pending | `savehumanity/trade_accounting.py`, `savehumanity/research_stats.py`, `savehumanity/authoritative_report.py`, `savehumanity/db.py`, `savehumanity/simulation.py`, `savehumanity/market_slate.py`, `savehumanity/pipeline.py`, `savehumanity/settlement.py`, `savehumanity/exits.py`, `savehumanity/analysis.py`, `savehumanity/signal_roi.py`, `savehumanity/strategies.py` | T-003 | — |
| T-005 | Integrate PR #416 (read-only exchange reconciliation) | arena-agent | pending | `savehumanity/exchange_reconciliation__sh831347c0.py`, `scripts/reconcile_exchange_positions__sh831347c0.py`, `tests/test_exchange_reconciliation__sh831347c0.py` | T-003 | — |
| T-006 | Fix workflow failures (legacy code paths, empty tickers) | arena-agent | pending | `.github/workflows/live-tracker.yml`, `.github/workflows/refresh_and_rebuild__sh73a88f6795f10d73.yml`, `.github/workflows/sh-c3c1f71f-data-refresh__23e30eed5ed2.yml` | T-001 | — |
| T-007 | Add concurrency/transaction safety to DB operations | arena-agent | pending | `savehumanity/db.py`, `savehumanity/settlement.py` | T-003 | — |
| T-008 | Regression tests for all critical defects | arena-agent | pending | `tests/test_fill_accounting_actual_roi__sh3cc2740c.py`, `tests/test_trade_accounting_arena0b42067a.py`, `tests/test_research_stats_arena0b42067a.py` | T-003, T-004 | — |
| T-009 | Workflow consolidation (single canonical scheduled pipeline) | arena-agent | pending | `.github/workflows/*.yml` (all scheduled writers) | T-006 | — |
| T-010 | Historical data collection improvement | arena-agent | pending | `savehumanity/collectors.py`, `data/` (new collectors) | — | — |
| T-011 | Model & simulation validation improvements | arena-agent | pending | `savehumanity/research_stats.py`, `savehumanity/simulation.py` | T-004 | — |
| T-012 | ROI & validation-gate research (controlled) | arena-agent | pending | `savehumanity/signal_roi.py`, `savehumanity/gate_tournament.py` | T-004 | — |

---

## File Ownership Map

Files are owned by exactly one active task at a time. Agents must check this table
before editing any file.

| File | Owner Task | Lock Status |
|------|-----------|-------------|
| `savehumanity/analysis.py` | T-001 | locked |
| `savehumanity_534a81c9/analysis.py` | T-001 | locked |
| `savehumanity_534a81c9/pipeline.py` | T-001 | locked |
| `tests/test_roi_rank__sh6cae3694.py` | T-002 | locked |
| `data/roi_rankings__sh6cae3694.json` | T-002 | locked |
| `savehumanity/db.py` | T-003, T-004, T-007 | shared (coordinate) |
| `savehumanity/settlement.py` | T-003, T-004, T-007 | shared (coordinate) |
| `savehumanity/exits.py` | T-003, T-004 | shared (coordinate) |
| `savehumanity/pipeline.py` | T-003, T-004 | shared (coordinate) |
| `savehumanity/market_slate.py` | T-003, T-004 | shared (coordinate) |
| `savehumanity/simulation.py` | T-003, T-004, T-011 | shared (coordinate) |
| `savehumanity/trade_accounting.py` | T-004 | locked |
| `savehumanity/research_stats.py` | T-004, T-011 | shared (coordinate) |
| `savehumanity/authoritative_report.py` | T-004 | locked |
| `savehumanity/order_lifecycle.py` | T-003 | locked |
| `.github/workflows/live-tracker.yml` | T-006 | locked |
| `.github/workflows/refresh_and_rebuild__sh73a88f6795f10d73.yml` | T-006 | locked |
| `.github/workflows/sh-c3c1f71f-data-refresh__23e30eed5ed2.yml` | T-006 | locked |

---

## Concurrency Rules

1. **Atomic task claims**: An agent atomically sets `owner` and `status=in_progress`
   before editing any owned file. If the task is already owned by another agent,
   the agent MUST NOT proceed.
2. **File locks**: Files marked `locked` are exclusively owned. Files marked
   `shared` require coordination — agents must re-read the file before editing
   and merge their changes carefully.
3. **DB write serialization**: All DB-writing code paths must use transactions
   with `BEGIN IMMEDIATE` and proper locking. GitHub Actions workflows that
   modify shared DBs must use the `savehumanity-write` concurrency group.
4. **Idempotency**: All order submissions, settlements, and scheduled jobs must
   be idempotent. Duplicate prevention is mandatory.
5. **Integration testing**: Before marking any task `completed`, the agent must
   run the full test suite against the combined repository state and document
   the exact results.
6. **No destructive merges**: Agents must not perform `git pull -X ours` or
   any other conflict-resolution shortcut that discards another agent's work.

---

## Checkpoint Protocol

Each task must maintain a checkpoint file at `docs/CHECKPOINT__<task-id>.md`
with:
- Current status
- Files modified
- Test results
- Known issues / blockers
- Next steps

Checkpoints are updated after every significant change.
