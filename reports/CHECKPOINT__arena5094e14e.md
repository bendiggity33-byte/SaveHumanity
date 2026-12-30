# Session checkpoint — branch `arena/5094e14e-savehumanity` (base `4c511b2`)

Status: PARTIAL. Items 1–3 and 7 are partly done. Items 4–6, 8 (settlement/blend investigation,
signal-join verification) and 9 (a full report regeneration pipeline) are NOT done.

## Verified by execution in this session
- Full `pytest`: exit 0, 1 skipped, 1 xfailed (baseline: exit 0, 1 skip, 1 xfail). Run after the last
  code edit, before a one-line ruff fix (unused import). Registry tests re-run afterwards: pass.
- `ruff check` on changed modules and new tests: clean.
- `tests/test_db_migration__arena5094e14e.py` (5): legacy DB migration, idempotent re-run, schema_version=2,
  `order_events` append-only triggers, settlements unique index, tolerance of pre-existing duplicates.
  Run on a tmp copy, not the live DB.
- Migration run on a copy of `data/savehumanity.db`: columns added, triggers and unique index created,
  row counts unchanged (trades 32, signals 351). The live DB was not modified.
- `reports/PROBABILITY_INDEPENDENCE_AUDIT.md` and `data/prob_audit/prob_audit_latest.json` regenerated (read-only).
- `reports/ACCOUNTING_AND_ROI_SEPARATION.md` and `data/order_lifecycle/account_summary_latest.json` generated (read-only).
- Workflow safety tests (7) pass; 88 workflows parse; `-X ours` count 0.

## Findings
- Probability audit verdict: INSUFFICIENT. 4 usable independent-probability signals across 2 events. No edge claim.
  Simulations: 99 rows, 0 with verified final outcomes.
- Actual demo account: 32 trades; 13 excluded for linkage defects. No trade has a fill snapshot, so
  **fill-confirmed ROI is UNAVAILABLE**. The 3 settled trades' P&L (net ~$7.88) is UNCONFIRMED and must
  not be reported as actual ROI.
- Counterfactual signal ROI (hypothetical, 12 signals / 12 events): 0.3575, 95% event-clustered CI
  [-0.600, 0.966]. Not profitability.
- `settlements` table is empty; 5 trades are `closed` with pnl and no settlement row. Unexplained.
- Signal `model_prob` is the market-anchored blend, not an independent prediction. The `estA`/`estB`
  reconstruction from `decision_reason` does NOT match `w·model+(1−w)·market` at w≈0.5. Only 4 signals
  are usable, and they are usable only because of that recovery, which is unverified.
- Data coverage by category: no category reaches SUFFICIENT (30 unique events). NBA has 4 usable rows.
  Verified sports final outcomes are absent (games with verified final = 0 in the audit).
  Player-level box scores: 0 rows.

## Files changed this session (uncommitted until the commit below)
- New: `savehumanity/inference.py`, `savehumanity/order_lifecycle.py`, `savehumanity/prob_audit.py`,
  `scripts/safe_sync.sh`, `scripts/reconcile_demo_orders__sh6e70c39b.py`,
  `tests/test_inference__arena5094e14e.py`, `tests/test_prob_audit__arena5094e14e.py`,
  `tests/test_order_lifecycle__arena5094e14e.py`, `tests/test_workflow_safety__arena5094e14e.py`,
  `tests/test_db_migration__arena5094e14e.py`.
- Modified: `savehumanity/db.py` (schema v2), `pipeline.py`, `market_slate.py`, `kalshi_client.py`
  (read-only `get_order`), 16 workflows (`safe_sync.sh`), 24 workflows (concurrency group),
  `h4f5a488e23a__daily_pipeline.yml` (unmasked unit tests), `canonical-cycle__sh98297a21.yml` and
  `sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml` (pipefail), `tests/test_market_slate_signals__sh685652bf.py`
  (one test appended), `file_registry.json` (regenerated with `savehumanity.ids.write_registry`).
- Reverted: `arena-25d88863-read-only__sh-507ea24ad7bba85d.yml` (original kept; its masked step is deliberate).

## Bugs fixed
- `-X ours` merge shortcut in 16 workflows → fail-loud `safe_sync.sh`.
- Unit-test step masked in the daily pipeline → unmasked.
- Missing pipefail in two workflows → added.
- Concurrent git writes: no shared group → `savehumanity-git-writes-*` group on 24 push workflows.
- Headline ROI risk: `actual_demo` now reports fill-confirmed ROI separately from unconfirmed settled P&L.
- Duplicate settlement risk: unique index on `settlements(trade_id)`.

## Blockers and limitations
- Kalshi demo is unreachable from this sandbox. Reconciliation (`reconcile_demo_orders`, `reconcile_trades`)
  has not run against the live API. Fill-confirmed ROI cannot be computed until it does.
- GitHub Actions workflows have not run; only YAML parsing and tests verify them.
- `order_lifecycle` reports 13 of 32 trades as linkage defects; the cause is not yet verified.
- Not done: settlement-path investigation (item 6); blend formula identification (item 7); signal-join
  verification for trades 18–32 (item 5); deps pinning and large-data-out-of-git (item 7 remainder);
  publish-gate on tests (item 7 remainder); README figure reconciliation (item 8); validation-gate
  tournament (item 6 of the brief); historical verified dataset collection (item 4).
- README figures (ROI −5.1%, p=0.65, n=63; stored-BET +$8.57) are NOT yet verified against the new audits.

## Next tasks (priority order)
1. Trace the `settled` path for trades 1–2 and why `settlements` is empty (`exits.py` L163, L233; `settlement.py`).
2. Find the actual blend formula; re-test the estA/estB reconstruction before using it.
3. Verify signal-trade join for trades 18–32; explain the 13 linkage defects.
4. Run `reconcile_demo_orders` / `reconcile_trades` from a credentialed Actions job to get fill snapshots.
5. Gate publish workflows on the test step; pin deps; move large generated data out of Git.
6. Update README figures from the regenerated reports; label older figures as snapshots.
