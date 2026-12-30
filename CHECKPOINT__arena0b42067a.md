# CHECKPOINT — session arena/0b42067a (2026-12-30), branch arena/0b42067a-savehumanity

Resume here. Demo/paper only; no real-money path touched; credentials untouched.
Read in order:
1. `reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md` — the single reporting surface (generated read-only from the canonical DB).
2. `savehumanity/research_stats.py`, `savehumanity/trade_accounting.py`, `savehumanity/authoritative_report.py`, `savehumanity/workflow_audit.py` — new canonical modules.
3. This file, then `LIMITATIONS_AND_FLAGGED_REVIEW.md` (2026-12-30 section).

## Headline findings (verified on canonical DB `data/savehumanity.db`, sha256 a831d048…)

- **The old "model beat the price" claim was circular.** Legacy `signals.model_prob`
  stored the market-anchored blend for blended strategies, so calibration compared the
  market to itself. Basis-honest re-score of the 63 resolved signals: Brier 0.2069 vs
  market 0.2121 (point estimate), but all 63 rows are basis `legacy_unknown` spanning
  only **16 unique events**; event-clustered 95% CI [−0.048, +0.035] includes zero.
  **No statistically supported model edge yet.** README corrected in place.
- **Repeated-signal inflation was material:** 63 resolved signals = 16 unique events;
  one seed game carried 80 signals. Significance/verdicts now use event-clustered stats.
- **All PnL was gross of fees.** Settlement/exit paths now store gross, fees and NET;
  legacy rows are restated net in the report layer only (DB never rewritten by reports):
  10 @ 0.50 win = gross $5.00 − fee $0.175 = **net $4.825**.
- **Actual demo book (net):** 5 realized trades, cost incl. fees $15.43, gross $5.95,
  fees $0.7221, net **+$5.23**, ROI +33.88%, max drawdown $2.65 — but **0 confirmed fills**
  (5 order-id-only). Resting orders still settle without fill confirmation (open, below).
- **Counterfactual signal ROI:** 63 resolved, −$1.65 on $32.65 staked, **−5.06%**, p=0.65.
- **Verified simulations population is EMPTY:** all 94 games have `verified=0`, so no
  out-of-sample simulation score can be claimed today (unverified exploratory: 1 event).

## Files created

- `savehumanity/research_stats.py` — event seeds, Brier/log-loss/accuracy/ECE scoring,
  per-event dedup, cluster bootstrap + paired-diff CIs, cluster-robust SE, event-whole
  walk-forward folds, lookahead detector.
- `savehumanity/trade_accounting.py` — order lifecycle vocabulary
  (submitted/accepted/resting/partially_filled/filled/rejected/cancelled/expired/settled),
  Kalshi fill parsing (`fill_count_fp` etc.), fee-net settlement/exit economics delegating
  to the canonical fee schedule, book classification with fill evidence
  (recorded_fill > exchange_filled_status > order_id_only), legacy restatement, read-only
  `reconcile()` (duplicate client_order_id/settlements, gross-stored detection,
  realized-without-fill-evidence, mock-book leakage).
- `savehumanity/authoritative_report.py` — Priority-8 pipeline: actual demo ROI,
  counterfactual signal ROI, model-implied backtest (three books, never blended),
  independent-vs-market simulation scoring on verified finals only, realized gate
  tournament, per-category coverage. Wired into `pipeline.py` step 8b (failure logged,
  never fatal). Outputs: `reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md`,
  `data/research/authoritative_latest.json`.
- `savehumanity/workflow_audit.py` — read-only GitHub Actions hygiene audit.
- Tests: `tests/test_research_stats_arena0b42067a.py` (8),
  `tests/test_trade_accounting_arena0b42067a.py` (23),
  `tests/test_authoritative_report_arena0b42067a.py` (3),
  `tests/test_schema_v2_migration_arena0b42067a.py` (3),
  `tests/test_workflow_audit_arena0b42067a.py` (2) — **39 new tests**.
- `CHECKPOINT__arena0b42067a.md` (this file).

## Files modified (canonical package)

- `db.py` — schema v2: `simulations.independent_model_home_win/market_anchored_home_win`;
  `signals.independent_model_prob/estimator_a_prob/estimator_b_prob/estimator_c_prob/
  market_anchored_prob/probability_basis`; `trades.filled_contracts/gross_pnl_usd/fees_usd/
  fill_evidence`; `settlements.gross_pnl_usd/fees_usd`; idempotent migration (simulations
  aliases backfilled honestly; **legacy signals keep NULL basis = unknown, never
  relabelled**); partial unique index `idx_settlements_trade_unique` (guarded).
- `simulation.py` — props report true simulated SD; 20-batch MC convergence diagnostics;
  `independent_model_home_win` (pre-market A+B) stored separately from market-anchored final.
- `pipeline.py`, `market_slate.py` — per-event reproducible seeds; signals store
  independent/A/B/C/market-anchored probabilities with `probability_basis`
  (`independent_simulation` vs `market_anchored_blend`); OOS eval dedupes per event.
  Slate deliberately writes no `simulations` row: slate events have no `games` row to join,
  and their independent probabilities are scored via `signal_roi` calibration instead.
- `settlement.py`, `resolution_settlement.py`, `exits.py` — fee-NET PnL with gross/fees
  stored; duplicate-settlement guards (code + DB index); fill evidence recorded on refresh.
- `signal_roi.py` — `n_unique_events`, cluster-robust t/p, verdicts on unique events;
  calibration basis discipline (independent preferred; market-anchored excluded and
  counted; legacy unknown labelled) with paired same-sample clustered CIs.
- `gate_tournament.py` — `load_signals` carries v2 basis columns; `realized_by_strategy`
  fee-inclusive.
- `analysis.py` — calibration by basis. `strategies.py` — paired clustered diffs.
- `reports.py`, `dashboard.py` — labels distinguish independent vs market-anchored;
  trade stats/category ranking/dashboard aggregates now NET via shared restatement.
- `README.md` — calibration claim corrected (above).

## Workflows (Priority 7)

- All 60 `contents: write` workflows serialized under one concurrency group
  `savehumanity-write` (cancel-in-progress: false) — concurrent DB commits can no longer race.
- Removed `git pull -X ours` conflict shortcut from 16 workflows (conflicts now fail loudly).
- `ci.yml`/`tests.yml` gained ref-scoped concurrency. `requirements-dev.txt`: ruff bounded `<1`.
- Canonical cycle workflow's safe fresh-overlay commit strategy preserved untouched.
- ~88 workflows / 49 scheduled remain by design (per-session cycles); `workflow_audit`
  inventories scheduled writers so consolidation proceeds cycle-by-cycle, not by big-bang delete.

## Artefacts regenerated (with drift checks passing)

- `data/roi/signal_roi_latest.json`, `reports/SIGNAL_ROI_RANKING.md`,
  `reports/ROI_BOTTOM_LINE.md`, `data/roi/signal_roi_history.jsonl` via
  `python -m savehumanity.signal_roi`; `--verify` → ok:true.
- `file_registry.json` via `ids.write_registry` (2817 files, collisions []).
- `reports/ROI_ANALYSIS.md` / `data/roi_rankings__sh6cae3694.json`: `--check` passes unchanged.

## Tests actually executed

- Baseline (pre-change): full suite PASS (~2000 tests, 1 skipped + 1 xfailed, exit 0).
- New tests: 39/39 pass.
- Targeted suites for every touched area pass (settlement, exits, pipeline seed smoke,
  analysis, ROI rank, order safety, defects 108–111, multileague/weather, slate reports).
- **Full suite after all changes: 2000 collected, exit 0 (all pass; suite-standard
  1 skipped + 1 xfailed).** `ruff check savehumanity/` clean.
- Test expectations updated only where behaviour intentionally changed gross→net
  (9 files, each arithmetic-commented; no assertion weakened).

## Historical data (Priority 4) — collected: none new; coverage honestly labelled

No network path to the Kalshi demo API from the sandbox (only github/PyPI/npm hosts), so
nothing was ingested and nothing fabricated. Exact canonical-DB state (settled markets /
with pre-close tick): NBA 649/59 MARGINAL; NFL 635/30 MARGINAL; NCAA Football 565/14
INSUFFICIENT; NCAA M/W Basketball 622/48, 634/48 MARGINAL; Economics 868/1 INSUFFICIENT;
Weather 40/0, Crypto 137/0, Sports-other 494/6, Esports 89/0, NHL 35/0 INSUFFICIENT;
Culture/Politics/Mentions/Finance/Commodities/Companies/Soccer 0/0 NO_USABLE_INPUTS.
(Companies has no such DB category at all.)

## Simulation / gate findings (Priorities 5–6)

- Props now report simulated (not season) SDs; MC batch diagnostics exist but are not
  persisted historically; margin distributions are not in the `simulations` table, so
  score-distribution calibration is unauditable from DB (documented in dashboard gaps).
- Realized gate tournament on identical resolved signals: passes ≥8/10 at the 75% gate →
  25 signals / 14 events, ROI +5.49%; chronological halves +13.07% / −1.13% →
  verdict INSUFFICIENT_OOS_SAMPLE (both halves need n≥10). No gate is promoted or removed
  on this evidence; the 75% threshold is retained pending a verified-finals sample.
- Model-implied gate sweep still uses stored decision probabilities (labelled hypothesis
  book, never shown as profit).

## Blockers

1. **No verified finals** (`games.verified=0` ×94) → `settle_ready_trades` can never fire,
   `settlements` empty, verified simulations population empty. Needs the finals-verification
   path producing `verified=1` rows (Actions cycles), not sandbox code.
2. **No Kalshi demo API reachability from sandbox** → no live reconciliation against
   exchange balances/fills; fill evidence remains local-record based.
3. Resting orders settle without confirmed fills (evidence recorded, settlement behaviour
   preserved) — changing this alters long-standing pinned behaviour; needs an explicit
   policy decision + demo-fill confirmation wiring.

## Exact next tasks (in order)

1. Land verified-finals ingestion so `verified=1` games exist; re-run authoritative report —
   headline simulations population should become non-empty before any edge claim.
2. Persist MC batch diagnostics + margin mean/SD on `simulations` rows (schema v3 additive).
3. Confirm exchange fills on the demo API in cycles (`refresh_open_order_statuses` →
   `filled_contracts`); then decide the resting-settlement policy (blocker 3).
4. Re-run model-implied gate tournament using stored independent probabilities; compare
   gate thresholds (incl. 75%) on OOS verified sample only.
5. Consolidate scheduled legacy writer workflows cycle-by-cycle using `workflow_audit`
   inventory (keep each owner's data flow; canonical cycle already superseded six).
6. Sample-size gate: revisit RANKED verdicts only when unique events (not signals) ≥30.
