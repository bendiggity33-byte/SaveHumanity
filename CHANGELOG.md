# Changelog

## 2026-12-30 — Accounting, lifecycle, reporting, workflow safety (branch `arena/954bcae8-savehumanity`)

Demo-only. No real-money path was enabled or changed.

### Accounting and order lifecycle (directive priority 1)
- **New `savehumanity/order_lifecycle.py`**: explicit states (submitted, resting, partially_filled, filled, cancelled, rejected, submit_unknown, exit_submitted, closed, settled). Transitions validated by `TRANSITIONS`; every real change writes an `order_events` audit row. Classification uses confirmed fill quantity, never the status word alone. Unknown exchange status words are never trusted to mean filled.
- **`db.py`**: `order_events` table and 12 migrated `trades` columns. Migration is additive and was tested on a legacy-schema DB.
- **`pipeline.py`**: order result is classified. Only a definitive 4xx refusal is `rejected`; a timeout or 5xx is `submit_unknown` under the same client_order_id (blocks re-sends).
- **`cycle__sh9531e0ea.py`**: same rule as the pipeline. Success rows get a lifecycle state and audit event. Failed POSTs previously wrote no row (duplicate-order risk); they now write `submit_unknown`/`rejected`. A missing `order_id` is treated as unknown.
- **`exits.py`**: an exit SELL moves the trade to `exit_submitted`; P&L is booked only when the exit fills (`confirm_exit_orders`). Zero-fill terminal exits revert to held. Exchange-backed trades are never closed on paper (`EXIT_BLOCKED`). Only `mock_kalshi_demo` rows may be paper-closed, labelled `basis=simulated_mock`. `refresh_open_order_statuses` classifies working orders per row; an illegal transition is logged as a limitation and skipped.
- **`settlement.py`**: settles only confirmed contracts (`confirmed_quantity`); net of fee (exchange fee if recorded, else published taker estimate); idempotent per trade; records the `settled` lifecycle transition; skips inconsistent lifecycle rows rather than guessing. Weather branch uses the same rules.
- **Bug fixed**: `exits.py` passed an invalid `exit_order_id_pending` argument; unused imports and a missing `record_transition` import fixed (ruff F401/F821 clean).

### Authoritative reporting (directive priority 2)
- **New `savehumanity/accounting_report.py`**: one deterministic, read-only report. Sections: A exchange-confirmed (actual); B paper/mock (labelled SYNTHETIC); C unexecuted (exposure only, never P&L); D counterfactual signals (gate-accepted vs refused, published fee, Wilson and bootstrap intervals); E calibration (model vs market Brier with CI); F coverage; G discrepancy ledger. `--check` mode detects stale committed output.
- Outputs: `reports/ACCOUNTING_RECONCILIATION.md`, `data/accounting/accounting_report.json`.
- Synthetic-fixture rule aligned to the canonical one (ticker `-SEED-` OR game source `SEED_SYNTHETIC`). Reproduces the published 128 synthetic / 63 resolved / 160 pending exactly.
- Discrepancy resolved: `ROI_RANKING` (−5.2%) and `SIGNAL_ROI_RANKING` (−5.1%) share the same net P&L (−$1.65) on the same 63 signals; they differ only in the denominator (price-only cost vs price+fee). The two fee models differ by $0.003 on this set.

### Workflow safety (directive priority 3)
- 24 writing workflows had no concurrency group. All 60 writers now have one; 37 are in `savehumanity-write`. Five DB-staging writers moved into the shared group. `market-price-collector` no longer cancels mid-write.
- **New `tests/test_workflow_write_safety.py`** (blocking): group required on every writer; DB stagers serialized; no cancel on the shared group; no force push; frozen lists stop new `-X ours`/`reset --hard` hazards.
- Remaining hazards documented in `reports/WORKFLOW_SAFETY_AUDIT.md` (16 `-X ours` workflows, 3 `reset --hard`, 6 `|| true` pushes). Not changed: fixing them alters automation behavior and needs an owner decision.

### Tests
- New: `tests/test_order_lifecycle.py` (25), `tests/test_accounting_report.py` (10), `tests/test_cycle_submit_safety.py` (5), `tests/test_workflow_write_safety.py` (6).
- Updated 7 tests whose expectations encoded the old gross/legacy behavior (fee-adjusted P&L, canonical lifecycle names, confirmed-fill fixtures). No assertion was weakened to pass; each change is commented with the reason.
- `file_registry.json` regenerated with `savehumanity.ids.write_registry`.
- `requirements-dev.txt`: added `pyyaml>=6` for the workflow guard.

### Not changed (deliberately)
- `Config.settle_from_kalshi_resolutions=False` (explicit owner policy).
- Frozen packs (`src/`, `savehumanity_*/`, `sh_*/`, `arena_*/`, etc.).
- `roi_rank.py` and `signal_roi.py` results were not rewritten; the discrepancy is documented instead.
