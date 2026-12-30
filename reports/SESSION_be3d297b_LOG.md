# Session be3d297b — changelog, findings, unresolved issues

Branch `arena/be3d297b-savehumanity`, base `cae6d84`. All work in the canonical `savehumanity/` package
(frozen packs untouched). No real-money trading enabled; demo-only restrictions unchanged; no
credential files touched; the committed `data/savehumanity.db` was **not** modified (all DB writes
were to copies in `/tmp`).

## 1. Changelog

### Priority 1 — trade accounting and settlement
- `savehumanity/order_lifecycle.py` (new): lifecycle states, fill aggregation (Decimal throughout),
  confirmed-quantity rules, fee-aware settlement economics, fill-count inference. Unpriced fills are
  excluded, never guessed.
- `savehumanity/fill_reconciliation.py` (new): GET-only reconcile, dry-run default, fingerprinting,
  `closed_without_evidence` flagging; shared `sell_fill_tickers()` exit-evidence rule.
- `savehumanity/reconcile_fills_cli.py` (new; moved here from `scripts/`, a frozen pack):
  `--apply` needs an explicit `--db`; dry run is the default.
- `savehumanity/db.py`: lifecycle/accounting column migrations, `exit_submitted`, `exit_attempts`,
  `canceled` closed status, unique settlement index.
- `savehumanity/settlement.py`, `resolution_settlement.py`: shared `already_settled` /
  `book_settlement` path (duplicate-settlement guard).
- `savehumanity/exits.py`: live SELL submits `exit_submitted`; P&L booked only on confirmed fill;
  cancelled unfilled exit returns to `executed`.
- `savehumanity/pipeline.py`: placement lifecycle classification; live-only reconcile step before exits.
- Bugs fixed: a resting or accepted-only order could settle as if filled; `reconcile_trade` wrote
  `confirmed_qty=0` when evidence was missing (now `has_evidence` flag); float/Decimal mix in a test.

### Priority 2 — one authoritative results report
- `savehumanity/accounting_report.py` (new): sections A (actual, exchange-confirmed), B (accepted
  counterfactual), C (rejected counterfactual), D (blended, labelled not-a-decision-metric), E
  (synthetic, counted never measured). Read-only. Deterministic payload hash.
- Outputs: `reports/ACCOUNTING_ROI__be3d297b.{json,md}` (`--check` verified).

### Priority 3 — data protection and automation
- All 59 workflows that push data now use the shared `savehumanity-write` group with
  `cancel-in-progress: false` (verified by test). 52 files were edited (28 regrouped, 24 given a
  block). Before: 24 had no group, the rest used separate group names, and 2 cancelled running data
  writers (`market-price-collector`, `sh-dcdc714b-ws-tracker`).
- Silent-failure fix: `canonical-cycle__sh98297a21.yml` and
  `sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml` piped pytest through `tail` with no `pipefail`,
  so a failing suite passed the step. Verified locally: default shell reports exit 0, `pipefail` exits 1.
- `tests/test_workflow_guards_be3d297b.py`: blocking regression guard for both rules.

### Priority 6 — gate research (partial)
- `savehumanity/gate_threshold.py` (new): cutoffs 1–10, configured 75% rule (= 8/10), 50%, 100%,
  chronological pseudo-holdout. Outputs: `reports/GATE_THRESHOLD__be3d297b.{json,md}`.

### Tests added
- `tests/test_order_lifecycle_be3d297b.py`, `tests/test_accounting_report_be3d297b.py`,
  `tests/test_gate_threshold_be3d297b.py`, `tests/test_workflow_guards_be3d297b.py`.
- Fixture updates for the new lifecycle rules (resting → executed with confirmed fill; fee-adjusted
  P&L) in 8 pre-existing suites. No assertions weakened; the old behaviour (resting rows settling)
  was the defect.

## 2. Findings (actual numbers)

**Actual demo trading (section A, `reports/ACCOUNTING_ROI__be3d297b.md`):**
- 32 pipeline orders in the DB: 17 executed (exchange-confirmed), 10 resting (no fill evidence),
  5 closed.
- Verified net P&L: **−$2.34 on $2.47 cost, n=1** (trade 24). Zero settled positions have verified P&L.
  Verified ROI is therefore **not** meaningful yet.
- 3 closed rows (2, 11, 21) carry stored P&L of $9.54 with no exit evidence. Excluded from verified.
- Trade 1 is excluded from verified P&L: stored entry $0.02 vs exchange fill $0.01 (the DB stores the limit).
- Same-event guard violations exist: 4 events have more than one open trade (for example
  `KXNBAGAME-26DEC29LACIND`: trades 14, 29, 30). The cross-agent guard did not prevent them.
  Some may be intentional two-sided positions; this has not been verified per case.

**Counterfactual (sections B–D):**
- Accepted (BET) signals: n=12, ROI +34.1%, p=0.44, DIRECTIONAL (small n).
- Rejected (REJECT) signals: n=51, ROI −10.1%, p=0.37.
- Blended (old headline): n=63, ROI −5.1%. This blend hid the split above; it must not be quoted as strategy ROI.

**Signal count discrepancy:** README (2026-12-29) reports 297 stored / 63 resolved / 114 pending / 120
synthetic. The current DB gives 351 total / 63 resolved / 160 pending / 128 synthetic. Resolved matches
at 63. **The cause of the other differences is not traced.** The buckets sum correctly (351 = 63 + 160 + 128).

**Gate research (`reports/GATE_THRESHOLD__be3d297b.md`, in-sample, n=63):**
- Configured 75% rule (≥8/10 gates): n=25, ROI +5.5%, **p=0.82, DIRECTIONAL**. Early half +8.3% (n=13),
  late half +2.8% (n=12).
- Cutoffs 1–6 are identical (no signal passes fewer than 6 gates). The 9/10 cutoff shows +44.8% on
  n=9, NO EVIDENCE.
- Four of ten gates (`concentration`, `event_integrity`, `freshness`, `provenance`) **never fail** on
  the resolved sample, so they cannot change the selection. They are non-binding here.
- **Conclusion: the 75% threshold is not distinguishable from alternatives on this data.** Any
  ranking of 1–10 gate combinations would be overfit at this sample size.

**Simulation determinism (partial):** no unseeded `random` calls in the canonical package. Several
modules use explicit seeds. A test that identical inputs produce identical outputs across the
simulators has **not** been written.

## 3. Checkpoints (verification runs)
- Full suite `pytest tests/`: **2167 passed, 1 xfailed, exit 0** (about 147 s). Before these changes it had 5 failures.
- `ruff check savehumanity/`: passes.
- Fill reconciliation dry run from the moved CLI: identical JSON to the earlier run; fingerprint
  `61920a646992811d…`; committed DB unchanged (0 changed).
- Apply to a copy (earlier): `verify_chain` ok, 3954 entries.
- `file_registry.json` regenerated after the final code edit; both registry drift tests pass.

## 4. Unresolved issues (honest list)
1. Trades 18–32 (resting, no fill evidence) need reconciliation with live order state. Run from
   `reconcile-demo__sh6e70c39b.yml`; the sandbox cannot reach the Kalshi demo API (TLS EOF).
2. The `reconcile_fills` apply step has not been run on the committed DB. It belongs in the supervised workflow.
3. Exit evidence is ticker-level (a sell fill on the ticker). The exit fill price is not checked
   against stored exit P&L. Verified ROI should be treated as an upper bound.
4. Same-event guard violations (4 events) are unexplained. Needs per-event review.
5. The signal-count discrepancy cause (297 vs 351 stored, 120 vs 128 synthetic) is not traced.
6. The `savehumanity-write` group serializes all 59 committing workflows. Tradeoff: GitHub keeps only
   one pending run per group, so queued runs can be superseded (a silent skip). Needs monitoring.
   No completion-report step was added yet.
7. Priority 4 is incomplete: no cross-simulator determinism test; calibration CIs and Monte Carlo
   convergence not yet tested; leakage audit not done.
8. Priority 5 not started: no historical data expansion this session. No category has enough
   resolved real observations for a profitability claim (NBA 63 resolved; all others 0).
9. Priority 6 is partial: only a single configured rule and gate-count cutoffs were evaluated. Full
   1–10 combination search and true out-of-sample ranking are not done.
10. `order_lifecycle.py` cannot yet read the `fill_*` columns in the committed DB (the migration runs
    on write). Read-only reports fall back to status-based confirmation.

## 5. Next steps
1. Apply the migrations in a supervised run, then re-run reconciliation on the real DB.
2. Review the 4 same-event guard violations.
3. Priority 4: cross-simulator determinism test; calibration and CI coverage tests; leakage audit.
4. Priority 5: expand verified data by category, starting with categories that have signals.
5. Priority 6: out-of-sample ranking once enough resolved signals exist.
6. Add a completion-report step to the scheduled workflows.
