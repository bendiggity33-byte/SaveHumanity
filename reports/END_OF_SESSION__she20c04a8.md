# End-of-session report — arena/e20c04a8 (2026-12-30)

## Base, branches, PRs

- Base: `main` @ `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a` (orphan-rooted;
  PR branches have unrelated history, so integration used explicit
  three-way merges with each PR's parent commit as base — no blind merge).
- Session branch: `arena/e20c04a8-savehumanity`, 9 commits (`ce495550` …
  this report). Clean tree at report time.
- **PR #420 integrated** (`e77471c4`): fill-confirmed accounting,
  authoritative ROI (`actual_roi.py`), writer serialization
  (`savehumanity-write` concurrency on all 60 contents:write workflows).
- **PR #421 integrated** (`d89eeb3b`): probability-basis separation,
  event-clustered statistics, fee-net accounting, authoritative reporting.
  Canonical decision: `pnl_usd` stored **net** with `gross_pnl_usd`/`fees_usd`
  alongside; legacy gross rows restated at read time
  (`trade_accounting.realized_row_economics`). PR420's gross pins were
  converted to assert both preserved gross and canonical net.
- **PR #416 integrated** (`a0a36325`): additive read-only exchange
  reconciliation, zero conflicts. Deferred: none of the three.
  Other open PRs (eight-sport lanes #390–#419) inspected via board listing
  only; not integrated (out of this directive's named scope).

## Critical defects fixed

1. **Live-tracker null-`pnl` crash** — `.get("pnl", {})` on records whose
   `pnl` key exists but is `None` (7 sites: `savehumanity/analysis.py`,
   `savehumanity_534a81c9/pipeline.py`).
2. **Empty `TRACKED_TICKERS`** — workflow interpolated the variable unquoted
   and auto-discovered tickers via API calls when unset. Now env-passed,
   quoted, and visibly skips (step summary + warning, zero API requests).
3. **ROI invariant tests red on every DB growth** (6 failures, the actual
   cause of the canonical-cycle/SH2/refresh "Unit tests" CI failures):
   exact counts pinned to the frozen snapshot fixture
   (`tests/fixtures/roi_snapshot__she20c04a8/` + SHA-256 manifest);
   production DB covered by structural invariants + fingerprint drift tests.
4. **Masked test failures** — `pytest | tail` in canonical-cycle (exit code
   was `tail`'s), double-masked auth check; sh76c committed DBs with stale
   derived artifacts on regeneration failure (the recurring drift
   mechanism). All fixed; no `git push || true` remains anywhere;
   all `git add -A` scoped.
5. **Position guard failed open** — `position_block_reason` returned
   "not blocked" on any DB error. Now fails closed with an explicit reason.
6. **Ledger chain fork race** — `append_entry` read-tip-then-insert without
   a write lock; concurrent writers could fork the hash chain. Now
   `BEGIN IMMEDIATE` + `busy_timeout`.
7. **Simulations not reproducible** — no seed column existed; market-slate
   simulations were never persisted. Schema/migration + pipeline +
   market-slate persistence (seed, batch MC diagnostics, margin moments).

## Workflow failures investigated (2026-12-30 runs)

- Live tracker (×3): null-`pnl` crash (fixed above).
- Canonical cycle sh76c + SH2 (`cycle.yml`) + Refresh Official: test-step
  failures = the 6 stale ROI invariant tests (fixed via fixture split) —
  not code regressions. sh76c additionally could commit drift; its
  regeneration failure now aborts the commit.
- `gh run view --log-failed` is currently broken (EOF from GitHub's log
  receiver) — failures were triaged via jobs API + local reproduction.

## Tests actually executed (final, this tree)

- `ruff check savehumanity/` — **All checks passed**
- `pytest tests/ -q` — **exit 0** (~2,091 passed, 1 skipped, 1 xfailed)
- Seed smoke (`--mode seed` tmp DB/artifacts) — **exit 0**
- `roi_rank__sh6cae3694 --check` — **REPRODUCE OK**
- `signal_roi --verify` — **REPRODUCTION MATCH**
- New regression suites: live-tracker null-pnl/workflow guards (9),
  position-safety fail-closed + threaded races (7), simulation
  persistence (4). PR420/PR421/PR416 suites all green after integration.

## Reconciliation status

- Local (DB-internal): `trade_accounting.reconcile` via authoritative
  dashboard. 32 trades: 5 closed (realized), 17 executed, 10 resting;
  **0 settlements rows** (no trade has settled via canonical settler yet);
  legacy rows flagged where fill evidence is status-inferred.
- Remote (exchange): PR416 CLI verified fail-closed without credentials
  (exit 2 `INCONCLUSIVE/SECRETS_ABSENT`, no API calls, DB read-only).
  Remote fills/positions remain **unverified** until an owner runs
  `scripts/reconcile_exchange_positions__sh831347c0.py` with demo
  credentials. No orders/cancels/hedges were placed by this session.

## Actual vs counterfactual ROI (never blended)

- **Actual demo (fill-confirmed, legacy stored rows):** n=5, gross **+$5.95**,
  net of estimated fees **+$4.93** (`reports/ACTUAL_ROI.md`). Dashboard
  restated actual: n=5 net +$5.23 on $15.43 cost incl. fees. Small-n;
  includes 1 fictitious-exit and REJECT-linked rows decomposed in ACTUAL_ROI.
- **Counterfactual accepted signals:** n=18, net **−$0.43**.
- **Counterfactual all settled signals:** n=141 across 24 events, net
  **−$3.93**, ROI **−5.3%**, p=0.43 — no significant edge.
- **Gate sweep (identical opportunities):** every 1–10 threshold negative
  except ≥9 (+10.8%, n=12, clustered CI includes zero; walk-forward halves
  disagree). **No threshold promoted.** (`GATE_THRESHOLD_STUDY__she20c04a8.md`)

## Historical data

No new external data collected: sandbox egress to Kalshi demo/ESPN fails
SSL connect (curl rc=35); collection continues via scheduled workflows.
Measured coverage and gaps: `reports/DATA_COVERAGE_AUDIT__she20c04a8.md`
(signals in only 3 leagues; 0 verified `games`; 99 usable ESPN finals in
the separate DB; empty player props/weather actuals; thin pre-close ticks
outside NBA/NFL).

## Simulation / statistical validation

Basis-separated scoring in the authoritative dashboard; legacy
`model_prob` is market-anchored and never treated as independent.
Saved-seed reproducibility now persisted forward (this session). Verified
outcome joins remain the binding constraint (dashboard:
`independent_vs_market_simulations`).

## Remaining blockers / exact next tasks

1. **Owner run** PR416 reconciliation with demo credentials (read-only);
   resolve any CRITICAL discrepancies before trusting open exposure.
2. **Port legacy lanes** to canonical modules with a verified dry-run:
   `savehumanity_534a81c9` poller → canonical collectors;
   `src/savehumanity_ea3c7a92` official-data → `savehumanity/` module.
3. **Consolidate duplicate pollers** (watchlist in
   `reports/WORKFLOW_AUDIT__she20c04a8.md`) after verifying tick-archive
   coverage equivalence; retire schedules only then.
4. **Verified-outcome joins**: join ESPN finals (99 usable) to
   simulations/signals by verified game_id+team mapping; then re-run
   basis-honest OOS scoring (Brier/log-loss/clustered CIs) on verified only.
5. **Data collection**: player props + weather actuals pipelines into the
   committed DBs; pre-close two-sided tick coverage for NHL/NCAAF/soccer.
6. **Settlements backlog**: 17 executed + 10 resting trades await verified
   finals/resolutions; canonical settler now books net, filled-qty only.
7. Re-run gate study chronologically as settled n grows; promote nothing
   without clustered CI excluding zero in both walk-forward halves.
