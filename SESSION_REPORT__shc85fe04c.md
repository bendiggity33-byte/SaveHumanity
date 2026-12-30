# SaveHumanity — End-of-Session Engineering Report (session shc85fe04c, 2026-12-30)

Branch: `arena/c85fe04c-savehumanity`, branched from main `70fdbff26937a7cfa62c2c2ab6dcdf8decce097a`.
Coordination claim: GitHub issue #423 (`[CLAIM] arena/c85fe04c-savehumanity …`).
Demo-only throughout. No credentials were read, rotated, or exposed; no real-money
path was touched; no exchange order was placed, cancelled, offset, or hedged.

## 1. Current main & branches inspected

- Session base `70fdbff` ("chore(cycle): autonomous run 2026-12-30T15:46:37Z").
  By session end `origin/main` had advanced two bot commits (`cc8d4841`) touching
  only generated artifacts (dashboard, ROI fingerprints, eval log) — no code.
- Open PRs inspected in full (`gh pr view/diff`, heads fetched by SHA):
  **#420** (fill-confirmed accounting / authoritative ROI / writer serialization,
  80 files, `mergeable=false, dirty`), **#421** (probability independence /
  fee-net / clustered stats, 96 files, `mergeable=false, dirty`),
  **#416** (read-only exchange reconciliation, 4 additive files,
  `mergeable=true`), plus #419/#418 headers for overlap mapping.
- Latest Actions runs inspected (`gh run list/view`): repeated failures in
  *Live tracker* (poll step), *canonical cycle* (unit-tests step),
  *SH2 cycle* (Tests step), *Refresh Official Data* (Unit tests step).
  Raw logs were not retrievable from this sandbox (log receiver host not in the
  outbound allowlist — `gh run view` confirms the failing steps).
  Root causes were reproduced locally instead (see §3/§4).

## 2. PR integration decisions

| PR | Decision | Why |
|---|---|---|
| **#416** | **Integrated** (3 code/test files verbatim: `savehumanity/exchange_reconciliation__sh831347c0.py`, `scripts/reconcile_exchange_positions__sh831347c0.py`, `tests/test_exchange_reconciliation__sh831347c0.py`). 49 tests pass on this base. | Additive, read-only, fail-closed; zero overlap with main. |
| **#421** | **Partially integrated**: `savehumanity/research_stats.py` (stdlib-only, event-clustered stats: `event_seed`, `score_probabilities`, `cluster_bootstrap_ci`, `paired_diff_cluster_ci`, `walk_forward_folds`, `find_lookahead`, …) + its test file, cherry-picked cleanly. Its schema-v2 probability columns, `db.py`/`pipeline.py` rewrites and dashboard regeneration **deferred** (dirty vs main; conflicts with #420). | Pure functions integrate safely; schema migration needs a dedicated integration pass. |
| **#420** | **Not merged wholesale; canonical subset re-implemented coherently on current main**: fill-confirmed settlement/exits (via new `order_lifecycle.py` + additive `order_fills` table instead of PR #420's `trades` column additions, which would break dozens of positional-insert suites), authoritative ROI (`actual_roi.py`), writer serialization for the four canonical workflows (not all ~90). | PR branch is dirty; its schema changes conflict with the last two days of main. The subset lands without a destructive merge. |
| #419 | Deferred (overlaps #420/#421; 26k additions). Its per-event seeding idea is already partially in main via `research_stats.event_seed`. | — |

**Still required from #420/#421 (exact next tasks, §10):** schema-v2 independent
probability columns + emitter decomposition; fee-captured settlement columns if
the project wants booked (not estimated) fees; the remaining ~51 workflow
retirements/serializations; `PRIORITY_PROGRAM_FINDINGS` reconciliation.

## 3. Priority 1 — live workflow failures (fixed)

Reproduced locally on the base commit; canonical + SH2 + refresh-official
failures all traced to the §4 ROI test brittleness (their "Unit tests" steps).

1. **Live-tracker crash (null pnl).** `savehumanity_534a81c9/pipeline.py` used
   `record.get("pnl", {})` at the settle-count site and in `live_opportunities`.
   Ledger evaluation records carry `"pnl": None` explicitly before settlement,
   so the default never applied → `AttributeError: 'NoneType' object has no
   attribute 'get'`. Fixed with `pnl_dict()`/`pnl_is_settled()` helpers and
   both call sites; the same pattern in canonical `savehumanity/analysis.py`
   (5 sites) fixed with `(r.get("pnl") or {})`.
2. **Empty `TRACKED_TICKERS`.** Workflow passed `--tickers ${{ vars... }}`
   inline (empty ⇒ argparse consumed the next flag / empty-string polls).
   Now: env-passed variable, explicit empty check + notice in the workflow;
   pipeline `normalize_tickers()` (None/str/list, blanks dropped, deduped);
   auto-discovery fallback retained; if discovery finds nothing the run logs
   an explicit "**NO market polling was performed**" limitation and prints
   `tickers_polled=0` — never a misleading success. `poll_market_once` now
   refuses an empty ticker **before** any API call.

## 4. Priority 4 — reproducibility (fixed; this was the canonical-cycle blocker)

Baseline full suite on `70fdbff`: **6 failures**, all in
`CommittedDatabaseInvariants` (hard-coded settled=63 etc.; live DB had grown
to 141 settled / 24 games / 18 staked as bot cycles kept settling signals).
Fix, per directive (no weakening):

- `FrozenFixtureInvariants`: exact hand-verified numbers on a deterministic
  synthetic DB built in-test (5 signals ⇒ settled 3, seed-excluded 1,
  stored-BET staked 2 / $5.00 / −$0.17, all-ladder staked 3 / $7.50 / +$2.24,
  grid 144 configs / 0 stable / 0 Bonferroni-significant). Immune to live DB growth.
- `CommittedDatabaseInvariants`: structural/self-consistency assertions
  (counts add up to the DB's live signal count; headline slices equal row
  sums; frozen grid shape + α=0.05/144) **plus the unchanged exact
  fingerprint gate** (`--check` recomputes `payload_sha256` — that one still
  passed and still must pass at commit time).

## 5. Priorities 2–3 — accounting & position safety (implemented)

- **New `savehumanity/order_lifecycle.py`**: single confirmed-fill classifier
  (exchange fills → explicit evidence → `order_fills` table →
  filled/executed status inference → mock-legacy inference → **0**).
  Resting/accepted/pending/open/matched/placed/rejected/cancelled ⇒ 0.
- **`order_fills` table** (additive; `trades` keeps its 20-column shape) +
  fill evidence captured at both placement sites (`pipeline.py`,
  `market_slate.py`) and during resting→executed promotion / partial-fill
  cancellation in `exits.refresh_open_order_statuses`.
- **Settlement** (`settlement.py`, sports + weather paths): books only the
  confirmed quantity (partial fills settle partially at captured avg price,
  net of captured fee when present); unfilled trades are skipped and
  audit-logged **once**; unreadable evidence **blocks** settlement;
  atomic `UPDATE … WHERE id=? AND status IN open` claim + unique index
  `idx_settlements_trade_id_unique` (skipped only on legacy DBs that already
  contain duplicates) make duplicate settlements structurally impossible.
- **Exits** (`exits.py`): unfilled **and** partial-fill entries defer in
  *all* modes (previously only resting+live+client); a live sell whose
  exchange response reports `fill_count_fp=0`/partial no longer locally
  closes the trade; a sell response with no order id no longer closes either.
- **Fail-closed guards**: `sports_coverage.position_block_reason` returned
  `None` (\"not blocked\") on DB errors — now returns a FAILED-CLOSED block
  string for unreadable markets/trades. BET-only placement and REJECT-linked
  order prevention were already enforced at both emit sites (verified, and
  REJECT-linked realised trades are now surfaced as anomalies by `actual_roi`).
  Idempotent placement hardened: `trades.client_order_id` UNIQUE violations
  under concurrent writers are caught and logged instead of crashing/duplicating.
- **`db.checkpoint_db()`**: verified online backup (SQLite backup API +
  `integrity_check` + SHA-256) for safe recovery under concurrent writers.
- **Authoritative ROI** (`savehumanity/actual_roi.py`, artifacts
  `reports/ACTUAL_ROI.md` + `data/roi/actual_roi_latest.json`, regenerated
  read-only from the committed DB):

  | Bucket | n | Recorded PnL | Status |
  |---|---|---|---|
  | Actual confirmed (fill evidence + BET-linked) | **0** | $0.00 | NO EVIDENCE |
  | Uncertain legacy (realised, no fill proof) | 3 | +$8.37 **excluded** | audit vs exchange fills |
  | REJECT-linked realised (anomaly) | 2 | (excluded) | investigate manually |
  | Open orders, zero confirmed fill | 10 | $0 (not positions) | — |
  | Counterfactual BET replay (1 ct/ticker, hypothetical) | 11 tickers | net-est +$0.73 | NOT demo results |
  | Counterfactual REJECT replay (hypothetical) | 36 tickers | net-est −$2.30 | NOT demo results |

  Duplicate settlements on the committed DB: **0**.

## 6. Priority 5 — workflow consolidation (targeted, verified transfers only)

No workflow was disabled. Hardened the four that failed or raced:

- `live-tracker.yml`: `savehumanity-write` concurrency, env-passed
  `TRACKED_TICKERS` with explicit empty handling (above), scoped commit,
  push failure now fails the job.
- `cycle.yml` (legacy `src/` SH2): own `sh2-cycle` group → shared
  `savehumanity-write`; **`-X ours` force-resolve removed** (it silently
  overwrote newer canonical artifacts); scoped `git add`; push failure exits 1.
- Canonical cycle (`4304657a…__savehumanity_canonical_cycle__sh76c8e7e5.yml`):
  pipeline failure was masked with `|| echo …continuing`. Now the exit code
  is captured, artifacts are still ledger-verified/committed for audit, and a
  final completion step **fails the job** on pipeline failure or on total
  publication failure (previously a `::warning::` only).
- `refresh-official-data.yml`: serialized (`savehumanity-write`);
  rebuild `|| true` removed; commit scoped to existing paths; push failure
  fails the job instead of echoing "skipped".
- `ci.yml` was already a genuine gate (pipefail + ruff + seed smoke) — unchanged.
  All four edited workflows parse as YAML (verified).

Not done (documented, §10): the remaining ~85 workflows (many session-duplicated
schedules still writing shared artifacts under assorted/no concurrency groups,
several legacy `src/`/`savehumanity_…` trees). Retiring each needs its
responsibilities transferred first — deliberately not bulk-deleted here.

## 7. Priority 6 — verified historical data: measured coverage (read-only audit)

Committed DB (`data/savehumanity.db`, base commit), no data invented:

- `market_resolutions`: 4,813 rows — Economics 868, NBA 665, NFL 635,
  NCAA W bball 634, NCAA M bball 622, NCAA football 565, Other 494, Crypto 137,
  Esports 89, Weather 40, NHL 35, Perps/Futures 9.
- `price_ticks`: 85,073 ticks / 29,055 tickers, **all two-sided** (bid+ask present).
- `markets`: 104,789 ticker rows, all with two-sided quotes present.
- **Gaps that matter:** signals exist only for NBA (319) / NCAA-M (16) / NFL (16)
  — **zero** signals for NCAA-W (634 resolutions!), NHL, soccer, weather,
  economics, or crypto despite resolved markets existing. Resolved-market
  existence ≠ usable prediction data (per directive, stated plainly).
  `weather_actuals` has **0 rows** (6 events) ⇒ Tier-A weather settlement can
  never fire today. `games` with `status='final' AND verified=1`: **0 rows**
  ⇒ final-based settlement is inert; `simulations`: 99 rows / 35 games only.
- No live collection was run (no credentials/network path to Kalshi/Official
  sources in this sandbox — outbound allowlist is GitHub/PyPI/npm only).
  Collection code paths were not changed beyond the empty-ticker guard.

## 8. Priority 7 — model/simulation validation: measured, honest

Using integrated `research_stats.score_probabilities` on the 141 settled
signals (47 unique tickers — repeated emissions collapse correctly):

| Prob basis | Brier | Log-loss | Accuracy | ECE | n (unique events) |
|---|---|---|---|---|---|
| `model_prob` (**blended**, pre-schema-v2) | 0.1914 | 0.5705 | 0.716 | 0.184 | 141 (47) |
| Market-implied | 0.1772 | 0.5358 | 0.738 | 0.083 | 141 (47) |

The stored `model_prob` is still the market-anchored blend on main, so this
comparison is **not** an independence test — and even the blend scores worse
than the market. **No edge is claimed.** Independent-probability schema v2
(#421/#419) remains the top integration task (§10); until it lands, every
"model vs market" number on main must be read with that caveat, and clustered
CIs (`paired_diff_cluster_ci`) must accompany any future claim.

## 9. Tests executed (actual results)

Environment: fresh venv, `pip install -r requirements.txt -r requirements-dev.txt`.

- Baseline (base commit, before fixes): full suite **6 failed** (ROI invariants, §4), rest green.
- Targeted after fixes: settlement/exits/order-safety suites 500+ tests green
  after openly updating 5 legacy suites whose fixtures encoded the old
  resting-settles/closes contract (`test_open_position_statuses__sh685652bf`,
  `test_exits_tiers_official_ingest__sh3210d634`,
  `test_canonical__sh98297a21`, `test_defects_108_111__sh0b44cda2`,
  `test_sh05e83428_canonical_and_research` — each change commented in-file;
  assertions were redirected to the corrected contract, never deleted).
- New `tests/test_priority_fixes__shc85fe04c.py`: **32 tests** (null-pnl,
  empty tickers, lifecycle table, resting-never-settles, partial-fill,
  duplicate-settlement impossibility, fail-closed on corrupted evidence
  schema, exit deferrals, fail-closed guard, checkpoint, ROI separation).
- Integrated PR tests: `test_exchange_reconciliation__sh831347c0` +
  `test_research_stats_arena0b42067a`: **49 passed**.
- `ruff check savehumanity/`: **clean**. `py_compile` on touched modules: clean.
- Full suite re-run after all fixes (registry regenerated first):
  **exit 0 — 2,045 passed, 1 skipped, 1 xfailed** (progress-dot count from
  the captured log; this repo's pytest config suppresses the summary line).
  Baseline on the base commit was 6 failures (the ROI invariants above).

## 10. Remaining blockers & exact next engineering tasks

1. **Integrate probability independence (schema v2)** from #421/#419:
   `independent_model_prob`/`blended_prob`/`estimator_*` on signals,
   emitter decomposition in `pipeline.py`+`market_slate.py`, OOS scoring on
   the independent column only. Re-run §8 honestly afterwards.
2. **Run the #416 reconciler in the credentialed Actions environment**
   (`scripts/reconcile_exchange_positions__sh831347c0.py`, exit 0/1/2 =
   COMPLETE/CRITICAL/INCONCLUSIVE); manually disposition the 2 REJECT-linked
   and 3 uncertain-legacy trades from exchange evidence. Read-only only.
3. **Capture fills continuously**: wire `get_fills` ingestion into the
   canonical cycle's reconcile step so `order_fills` becomes proof, not
   inference; then actual-confirmed n can grow beyond 0.
4. **Emit signals for NCAA-W / NHL / soccer / weather / economics** (models or
   research-only adapters exist in-tree; none are wired to signal emission),
   and populate `weather_actuals` + verified finals, or keep reporting them
   as insufficient-data categories.
5. **Workflow consolidation sweep**: serialize-or-retire the remaining
   session workflows (≈85 files), one responsibility transfer at a time;
   remove remaining `|| true`/`continue-on-error` test masking outside the
   documented auth-check exceptions.
6. **Gate tournament (Priority 8)** only after (1)–(3): compare
   1–10-gate configs and the 75% threshold on identical, fill-confirmed,
   clustered opportunities with `research_stats` CIs. Current live grid
   already shows 24 Bonferroni-significant configs on tiny clustered
   samples — treat as a warning about search multiplicity, not a promotion signal.
7. **Reconcile #420/#421 branches** against this PR and close them as
   superseded-in-part once (1) lands, preserving their test suites.

## 11. Files changed (this session)

New: `savehumanity/order_lifecycle.py`, `savehumanity/actual_roi.py`,
`savehumanity/research_stats.py` (#421), `savehumanity/exchange_reconciliation__sh831347c0.py`
(#416), `scripts/reconcile_exchange_positions__sh831347c0.py` (#416),
`tests/test_priority_fixes__shc85fe04c.py`,
`tests/test_exchange_reconciliation__sh831347c0.py` (#416),
`tests/test_research_stats_arena0b42067a.py` (#421),
`reports/ACTUAL_ROI.md`, `data/roi/actual_roi_latest.json`, this report.

Modified: `savehumanity/db.py`, `settlement.py`, `exits.py`, `pipeline.py`,
`market_slate.py`, `sports_coverage.py`, `analysis.py`;
`savehumanity_534a81c9/pipeline.py`, `tracking.py`;
`.github/workflows/{live-tracker,cycle,refresh-official-data}.yml` +
canonical-cycle workflow; `tests/test_roi_rank__sh6cae3694.py` + the five
corrected-contract suites in §9; `file_registry.json` (regenerated).
