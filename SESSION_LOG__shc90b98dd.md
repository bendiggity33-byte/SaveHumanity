# SESSION_LOG__shc90b98dd — arena/c90b98dd-savehumanity (2026-12-28)

Claim: GitHub issue #276 (scope: simulation coverage + live-slate opportunity audit — read-only DB, isolated files).
Branch: `arena/c90b98dd-savehumanity` (from ad88931, main).

## Baseline (verified before edits)
- Full suite: **1331 passed, 1 skipped, 3 xfailed, 4 xpassed** (37.4 s, pytest 9.2.0, Python 3.11.2).
- DB census (read-only): games 30 (24 slate MK-* + 6 seed), simulations 52, signals 193 (12 BET / 181 REJECT),
  trades 10 (2 closed / 8 resting / 0 settled), ledger 704 (chain ok), markets 33,472 (3,364 linked = 10.05%),
  price_ticks 36,181, price_moves 4,242.
- Kalshi secrets: ABSENT in this sandbox; egress to Kalshi/cdn.nba.com blocked (TLS EOF). Read-only auth attempts this session were not possible from the sandbox; prior sessions record Actions-hosted auth green (owner #168).

## Changes (session-scoped files only; no canonical edits; no demo orders)
1. `savehumanity/sim_coverage__shc90b98dd.py` — read-only audit module:
   `coverage_audit` (per-game sim duplication), `market_linkage` (market→game census),
   `slate_opportunity_scan` (per-leg would-be EV/tier/sizing for the live MK- slate, report-only),
   `ledger_integrity`, `suggestions_census`. Reuses market_slate's own primitives unchanged (simulate_margin_mc,
   estimator_b_winpct, blend_with_market 0.6/0.6 fallback, confidence_tier_units) — no reimplementation.
2. `scripts/sim_coverage__shc90b98dd.py` — CLI → `data/sh_c90b98dd__sim_coverage_payload.json` + `reports/SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE.md`.
   Includes an isolated fresh seed-pipeline reproducibility probe (temp dir, fresh DB, fresh artifacts).
3. `tests/test_sim_coverage__shc90b98dd.py` — 9 unit tests on isolated tmp DBs (not the live DB): 9 passed.
4. `file_registry.json` regenerated (current-tree invariant: code-prefix paths compared fresh; registry lags volatile DB/report outputs, by repo policy).
5. GitHub issue #277 opened: simulations-table idempotency defect (DB-side companion to #188).
6. Session log + PROJECT_BOARD entry appended.

## Findings (detail in reports/SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE.md)
1. simulations table is NOT idempotent: 52 rows = 4 seed games × 13 identical inserts (do-WIP over repeated cycles). Root cause: pipeline.py INSERT per run, no dedupe.
2. Live slate games (24 MK-*): ZERO persisted simulations — sims are computed in-memory per cycle and never stored. The full-game-simulation hypothesis is currently seed-only evidence.
3. Market→game linkage is sparse: 10.05% (3,364/33,472); 0 NFL/NCAA games linked; 12,908 'Other'-tagged markets unreachable.
4. Live-slate opportunity scan (report-only): 20 legs scored, 7 with positive EV, 4 would-be bet-sized (1 High x 1.00, 3 Medium x 0.50) before any gate evaluation. All numbers NOT order-ready (provenance, freshness, gates unverified in this audit).
5. Ledger chain intact: 704 entries.
6. Suggestions table: 13/13 identical proposed items, 1 distinct, none with experiment_result — stale.
7. Fresh isolated seed run reproduces live sims bitwise (max |Δ| = 0.0).

## Verification performed
- Baseline suite green (1331+1 skipped+3 xfailed+4 xpassed). New module tests: 9 passed.
- Full suite re-run after changes: 1 failed initially (registry drift — fixed by regeneration), then 1339 passed / 0 failed.
- Fresh-seed reproducibility probe: 13 duplicate seed rows re-derived from a fresh run; identical payloads.
- Audit tool executes end-to-end; payload + report written.

## Flagged for review
- #277 (canonical fix needed): idempotent sim insert + persisting slate sims.
- #188 (dashboard-side done; DB-side still open).
- #273 weekly research review suggestion (estimator-agreement gate): not actioned here.
- #182 historical reconciliation still pending owner/Actions.
- Kalshi demo trading remains Actions-only (no secrets here; not performed).
