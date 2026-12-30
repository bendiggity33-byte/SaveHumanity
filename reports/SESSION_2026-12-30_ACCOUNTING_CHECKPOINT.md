# Session checkpoint and completion report — 2026-12-30

Branch `arena/954bcae8-savehumanity` (from `main` at `cae6d84`). Demo-only. No real-money path changed. Credential files were not read, moved, or changed.

## 1. Verified findings (with the evidence)

**Accounting (demo DB, read-only, 32 trades)** — from `reports/ACCOUNTING_RECONCILIATION.md`:
- Exchange-confirmed realized P&L: **0 trades**. No trade has fill-quantity evidence.
- Open exchange-side positions: **17**, all with exchange status `executed` but **no fill quantity**; their 261 contracts are the requested size and are unverified.
- Unexecuted orders: **10** submitted/unfilled, 52 requested contracts, $21.96 limit notional. Valued at $0 P&L.
- Integrity flag: **5** trades are marked closed with stored P&L (sum **+$5.95**) but have no fill evidence. The "+40.5% actual demo ROI" in `reports/ROI_ANALYSIS.md` is built on these five rows. It is not exchange-confirmed.
- Pending settlement: **0** verified final games (21 final games exist but none is `verified=1`). Settlement cannot run on the current data.

**Counterfactual signals (63 resolved, one contract, published taker fee; not actual):**
- Gate-accepted (BET): n=12, win 41.7% [Wilson 19.3–68.0], ROI **+34.1%**, bootstrap 95% CI [−56.7%, +94.7%].
- Gate-refused (REJECT): n=51, ROI **−10.1%**, CI [−38.2%, +13.1%].
- Neither is distinguishable from zero. No strategy is supported at this sample size.

**Calibration (n=63):** Brier(model) 0.2069 vs Brier(market at signal time) 0.2121. Difference −0.0052, bootstrap CI [−0.0276, +0.0148]. The interval spans zero, so no superiority is claimed.

**ROI discrepancy (resolved):** `ROI_RANKING` (−5.2%) and `SIGNAL_ROI_RANKING` (−5.1%) use the same net P&L (−$1.65) on the same 63 signals. They differ only in the denominator: price-only cost $31.70 vs price+fee $32.65. The fee models differ by $0.003 on this set, so the fee model is not the cause.

**Synthetic-count discrepancy (resolved):** the ticker-only `-SEED-` rule gives 64 synthetic signals. The canonical rule (ticker OR game source `SEED_SYNTHETIC`) gives 128, which matches `SIGNAL_ROI_RANKING.md` (128 / 63 / 160). The 64 extra are game-linked fixtures.

**Client signatures (verified by reading code):** `place_order` accepts `yes_price_dollars` (exits) and `yes_price_cents` (pipeline and cycle), matching both call sites. `get_orders` is keyword-only `status=`, matching all callers. `KalshiError` stores `.status`, which `_definitive_refusal` reads. `exits.py` takes its connection from the caller and never opens the tracked DB.

**Workflows (YAML-verified):** see `reports/WORKFLOW_SAFETY_AUDIT.md`. Key numbers: 60 writers; 24 had no concurrency group (now 0); the shared group had 8 members (the prior "7" was wrong); 16 workflows resolve conflicts with `-X ours` and `|| true`.

## 2. Bugs fixed (each with a regression test)

| # | Bug | Fix | Test |
|---|---|---|---|
| 1 | Unfilled/resting orders could settle or yield P&L | Settlement uses confirmed quantity; `resting` never settles | `test_unfilled_order_never_settles_even_when_the_game_is_final` |
| 2 | Exit SELL booked P&L on submission | `exit_submitted`; P&L only on confirmed exit fill | `test_live_sell_books_no_pnl_until_the_exit_fills`, `test_confirmed_exit_fill_realizes_pnl_with_exchange_fees` |
| 3 | Exchange-backed trades could be closed on paper | `EXIT_BLOCKED` unless `mock_kalshi_demo` | `test_exchange_backed_trade_is_never_closed_on_paper` |
| 4 | Settlement gross of fees; not idempotent | Fee-netted; per-trade settlements check | `test_partial_fill_settles_only_the_confirmed_contracts_once` |
| 5 | Failed POST in cycle wrote no row (duplicate-order risk) | `submit_unknown`/`rejected` row with same client_order_id | `test_failed_post_is_recorded_not_silently_dropped` (4 cases) |
| 6 | Success rows in cycle had no lifecycle/audit | `RESTING` transition + `order_events` | `test_success_row_gets_resting_lifecycle_and_audit_event` |
| 7 | `exits.py` invalid argument, unused imports, missing import | Fixed | ruff clean; exit tests pass |
| 8 | Settlement lifecycle not advanced (`lifecycle_state` left behind) | `record_transition(SETTLED)`; skip inconsistent rows | `test_settlement_status_is_settled_and_lifecycle_is_not_left_behind` |
| 9 | 24 writers unprotected from overlapping runs | Concurrency groups; DB writers serialized | `test_workflow_write_safety.py` (6 guards) |
| 10 | `market-price-collector` could cancel a run mid-write | Queue instead | `test_shared_group_never_cancels_in_progress` |
| 11 | Accounting report did not exist; ROI claims unverifiable | `accounting_report.py` with `--check` | `test_accounting_report.py` (10) |

## 3. Tests run (actual results)

- `ruff check savehumanity/` — **passed** (`All checks passed!`).
- Full suite `python -m pytest tests/ -q -p no:cacheprovider -rfEs` — **exit 0**, 0 FAILED/ERROR lines. 2,007 tests collected; 1 skipped (existing, documented: `placed_local` never sent, issue #109) and 1 xfailed (existing). Pass count derived from collection: 2,005. The repo's `pytest.ini` suppresses the summary line, so the count is derived rather than printed.
- New tests run individually: `test_order_lifecycle.py` 25 passed; `test_accounting_report.py` 10 passed; `test_cycle_submit_safety.py` 5 passed (4 parametrized + 1); `test_workflow_write_safety.py` 6 passed.
- CI seed smoke (`python -m savehumanity.pipeline --mode seed --db /tmp/ci_seed_smoke.db ...`) — exit 0; signals 8 > 0; bets 0; errors none.
- `python -m savehumanity.roi_rank__sh6cae3694 --check` — **REPRODUCE OK**.
- `accounting_report --check` — **MATCH**.

Baseline before this session's changes: full suite exit 0 (1 skip, 1 xfail), ~127 s.

Not run: live Kalshi demo calls (no network credentials used). No live GitHub Actions run (static analysis only).

## 4. Not done this session (stated plainly)

- **Priority 4 (simulation reproducibility):** not changed. No new seed/determinism work beyond the accounting report's deterministic bootstrap (fixed seed 20261230).
- **Priority 5 (data expansion):** **no new data was collected.** Categories with enough real observations are not identified beyond the existing 63 resolved signals.
- **Priority 6 (strategy gates):** not changed. The counterfactual results above do not support any strategy.
- **Ledger ↔ Kalshi reconciliation** (`reconcile_demo_orders`): remains read-only and was not extended. The 27-open-trade vs 228-position mismatch in `data/auth_checks/reconcile_latest.json` is unresolved.
- **Trade 2 (OKCMIN, +$0.66, null order id):** still unverified. The integrity flag includes it among the five.

## 5. Remaining blockers and decisions for the owner

1. **Settlement is blocked by data:** 0 verified final games. Verifying finals needs the existing verification process to run on the 21 final games.
2. **16 `-X ours || true` workflows** can silently drop one side of a DB conflict. Changing them changes automation behavior (fail loudly + retry). Decision needed. Frozen by the guard test.
3. **Whole-file DB overwrite** in the canonical cycle (`reset --hard` + overlay). Serialization stops overlaps but not the overwrite. Options: row-level merge, or each run writes its own artifact and a single writer merges.
4. **Exit fills for exits without `order_id` history:** existing `exit_submitted` rows from before this change have no confirmed exit fill and need a one-time reconciliation against the exchange (`confirm_exit_orders` requires the exit order id).
5. **Status-only `executed` trades (17):** confirm with the exchange whether the fill quantities exist; until then they are open exposure, not confirmed.

## 6. Next steps (ordered)

1. Owner decision on the `-X ours` hazard list (16 files) and the DB overwrite (item 2–3 above).
2. Run `reconcile_demo_orders` read-only against the exchange for the 17 status-only `executed` trades and the 5 flagged closed trades; record the fill evidence (or its absence).
3. Verify the 21 final games through the existing verification path, then re-run `accounting_report` to see whether settlement changes the counterfactual section.
4. Reconcile the 27-vs-228 open-trade vs position mismatch.
5. Priority 4–6 work (reproducibility, data, gates) once the accounting base is confirmed.

## 7. Checkpoint

- Branch: `arena/954bcae8-savehumanity`. Commit and push: see the session's commit log (commit hash reported in the final message).
- Regenerate artifacts: `python -m savehumanity.accounting_report --db data/savehumanity.db --md reports/ACCOUNTING_RECONCILIATION.md --json data/accounting/accounting_report.json`
- Verify: `python -m savehumanity.accounting_report ... --check`; `python -m pytest tests/ -q`.
- Virtualenv `.arena-venv/` is git-ignored and was kept for the next session.
