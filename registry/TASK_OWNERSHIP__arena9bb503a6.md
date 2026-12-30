# Task ownership & integration checkpoint — arena/9bb503a6-savehumanity

Branch: `arena/9bb503a6-savehumanity` (base `main` @ `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a`)
Start: 2026-12-30 UTC. Coordination model: 15+ concurrent agents; this session owns the
canonical `savehumanity/` accounting/ROI/statistics integration, `savehumanity_534a81c9/`
live-tracker crash fixes, canonical workflow serialization, and regression tests listed below.

## Ownership (scoped files — other agents should not overwrite)

| Scope | Files | Status |
|---|---|---|
| P1 live tracker | `savehumanity_534a81c9/pipeline.py`, `.github/workflows/live-tracker.yml`, `tests/test_live_tracker_null_pnl__arena9bb503a6.py` | in-progress |
| P2 PR #420 + #421 integration | `savehumanity/{db,order_lifecycle,trade_accounting,settlement,exits,resolution_settlement,actual_roi,authoritative_report,research_stats,pipeline,market_slate,simulation,simulator,models,kalshi_client,analysis,reports,signal_roi,strategies,dashboard,gate_tournament,workflow_audit}.py` + corresponding `tests/` | in-progress |
| P2 PR #416 reconciliation | `sh_831347c0/exchange_reconciliation__sh831347c0.py`, `sh_831347c0/reconcile_exchange_positions__sh831347c0.py`, `sh_831347c0/REVIEW.md`, `tests/test_exchange_reconciliation__sh831347c0.py` | additive integration |
| P4 ROI fixture isolation | `tests/test_roi_rank__sh6cae3694.py`, immutable fixture under `tests/fixtures/` | in-progress |
| P5 workflow serialization | `.github/workflows/*.yml` (concurrency group `savehumanity-write`, no `-X ours`) | in-progress |
| Shared registry | `file_registry.json` — regenerated once at integration end by this session only | pending |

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
