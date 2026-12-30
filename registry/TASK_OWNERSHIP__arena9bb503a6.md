# Task ownership & integration checkpoint — arena/9bb503a6-savehumanity

Branch: `arena/9bb503a6-savehumanity` (base `main` @ `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a`)
Start: 2026-12-30 UTC. Coordination model: 15+ concurrent agents; this session owns the
canonical `savehumanity/` accounting/ROI/statistics integration, `savehumanity_534a81c9/`
live-tracker crash fixes, canonical workflow serialization, and regression tests listed below.

## Ownership (scoped files — other agents should not overwrite)

| Scope | Files | Status |
|---|---|---|
| P1 live tracker | `savehumanity_534a81c9/pipeline.py`, `.github/workflows/live-tracker.yml`, `tests/test_live_tracker_null_pnl__arena9bb503a6.py` | DONE (commit 2f496dc0, re-verified in f86e2d1f) |
| P1 canonical analysis null-pnl | `savehumanity/analysis.py`, `tests/test_live_tracker_null_pnl__arena9bb503a6.py` | DONE (commit f86e2d1f) |
| P2 PR #420 + #421 integration | `savehumanity/{db,order_lifecycle,trade_accounting,settlement,exits,resolution_settlement,actual_roi,authoritative_report,research_stats,pipeline,market_slate,simulation,simulator,models,kalshi_client,analysis,reports,signal_roi,strategies,dashboard,gate_tournament,workflow_audit}.py` + corresponding `tests/` | in-progress |
| P2 PR #416 reconciliation | `sh_831347c0/exchange_reconciliation__sh831347c0.py`, `sh_831347c0/reconcile_exchange_positions__sh831347c0.py`, `sh_831347c0/REVIEW.md`, `tests/test_exchange_reconciliation__sh831347c0.py` | additive integration |
| P4 ROI fixture isolation | `tests/test_roi_rank__sh6cae3694.py`, immutable fixture under `tests/fixtures/` | DONE (commit 47fe9a81) |
| P5 workflow serialization | `.github/workflows/*.yml` (concurrency group `savehumanity-write`, no `-X ours`) | in-progress |
| Shared registry | `file_registry.json` — regenerated once at integration end by this session only | regenerated 2026-12-30 for P1/P4 changes |

## Authoritative writer rule

Only workflows in concurrency group `savehumanity-write` (`cancel-in-progress: false`) may commit
to the shared SQLite DB (`data/savehumanity.db`) or canonical reports. All other workflows are
read-only or publish independent artifacts. No `git pull -X ours` conflict-resolution shortcuts.

## Checkpoints

1. Baseline main @ `70fdbff`: full `pytest tests/ -q` -> 6 failures in
   `tests/test_roi_rank__sh6cae3694.py::CommittedDatabaseInvariants` (live DB drift vs
   frozen historical assertions); 1 skipped, 1 xfailed.
2. PR branches inspected: #416 (mergeable, additive), #420 (conflicting), #421 (conflicting),
   plus #418/#419/#414/#410/#409/#396/#394/#392/#391/#390/#384/#374/#372/#359 etc.
   Current main's `savehumanity/`, `tests/`, `.github/workflows/` are identical to the parents
   of both #420 and #421, so a 3-way semantic merge is possible without losing newer main code.
3. P1 live-tracker fix DONE (commit `2f496dc0`): `_pnl_dict()`/`parse_tickers()` null-safe
   guards + fail-closed empty-`TRACKED_TICKERS` (exit 2, zero API calls); workflow guard;
   9 regression tests (now 10 incl. canonical analysis). Full suite green (exit 0).
4. P1 canonical `analysis.py` null-pnl fix DONE (commit `f86e2d1f`): `_pnl_dict()`/
   `_settled_pnl()` helpers; all settlement accesses null-safe; 3 new regression tests.
5. P4 ROI fixture isolation DONE (commit `47fe9a81`): immutable fixture
   `tests/fixtures/roi_fixture__sh6cae3694/` (SHA-256 manifest + expected
   `payload_sha256`); historical invariants moved off the live DB; live DB retains
   artifact-consistency drift detection. `file_registry.json` regenerated.
6. Next: P2 PR #420+#421+#416 integration (conflict resolution in `/tmp/merge420421/merged/`,
   union DB columns, atomic claim + fee-net PnL, dedupe workflow `concurrency.group`), then
   P3 DB/position safety, P5 workflow consolidation, P6/P7/P8 data & validation research.
