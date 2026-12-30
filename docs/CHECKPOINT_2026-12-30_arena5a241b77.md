# Checkpoint — 2026-12-30, arena/5a241b77 (critical engineering improvements)

Scope: Priorities 1–3, 5–8 implemented in code + tests + regenerated
artefacts. Priority 4 (fresh historical collection) is limited by sandbox
egress (only github/pypi/npm hosts reachable; Kalshi demo API unreachable)
— coverage is therefore reported honestly from the committed DB snapshot
instead of fabricating new observations. Demo-only safeguards untouched;
no credentials read, moved, or rotated.

## Headline verified results (canonical DB, read-only recompute)

Authoritative source: `reports/AUTHORITATIVE_RESEARCH.md`
(`python3 -m savehumanity.authoritative_report --db data/savehumanity.db`).

| book | n | unique events | stake | net PnL | ROI |
|---|---:|---:|---:|---:|---:|
| ACTUAL demo account (settled+sent) | 5 trades | 4 | $14.71 | +$5.20 | +35.4% |
| COUNTERFACTUAL signals (1 ctr, net fee) | 63 signals | 16 | $32.65 | −$1.65 | −5.1% |
| BACKTEST emitting config (k≥8) | 2 bets | 2 | $0.79 | +$0.21 | +26.1% |

- The demo book's +35% is **n=5 trades / 4 events** — no statistical
  meaning. The counterfactual book (−5.1%, cluster CI [−5.5%, −4.6%],
  16 events) is the only book with a defensible interval, and it is
  negative. Hypothetical profitability is never actual profitability.
- Model vs market (`reports/PROBABILITY_AUDIT.md`): blended-final Brier
  0.2069 vs market 0.2121 on the same 63 resolved signals, paired ΔBrier
  −0.0052 with event-cluster 95% CI [−0.050, +0.034] — **includes zero;
  no demonstrated edge**. Estimators A/B/C and the independent model
  score **n=0** on the legacy resolved set: all 63 resolved signals are
  market-slate (SH-STRAT-005), which never persisted structured
  simulation rows, and pre-v2 signals have no independent-probability
  column. That history is irrecoverable in structured form (values exist
  only in `decision_reason` free text) and is reported as missing, not
  reconstructed by text-scraping.

## Bugs found and corrected

### P1 — probability independence
1. `signals.model_prob` on moneyline + market-slate rows stored the
   **market-anchored blend** (`pipeline._process_game` →
   `blend_with_market` → `_emit_signal(p_final=…)`; same in
   `market_slate.emit_signal`), while props stored the raw simulation
   probability — one column, two semantics. Every calibration consumer
   (analysis, signal_roi, gate sweeps) scored the blend as if independent.
   **Fix (schema v2):** `signals.independent_prob` (pre-blend, side-adjusted),
   `signals.blended_prob`, `signals.prob_kind`
   (`moneyline_market_anchored` / `slate_market_anchored` /
   `prop_simulation_no_market_blend` / `legacy_p_final_only`); migration in
   `db._migrate`, legacy rows stay NULL and are labelled contaminated by
   consumers. `model_prob` keeps legacy values for compatibility and is
   documented as blended on those paths. Ledger pick hashes now include
   both probabilities + kind. Dashboard/reports label the column `Model p*`
   with a footnote and prefer `independent_prob` when present.
2. `pipeline._oos_evaluation` was already correct (uses
   `simulations.blended_home_win`, fixed in an earlier session) — retained.
3. Market-slate signals left **no `simulations` row** (63/63 resolved
   signals unjoinable). **Fix:** `emit_signal` now persists a structured,
   deduped simulation row (home-scale converted, notes carry ticker/kind).
4. New `probability_audit.py`: scores A/B/C/independent/blended/market on
   identical resolved outcomes at identical signal timestamps, as-of sim
   join (future sims excluded), lookahead exclusion counted, paired ΔBrier
   vs market with event-cluster bootstrap CI.

### P2 — trade accounting & ROI
5. Three books were conflated in prose (“ROI” meant demo money,
   counterfactual, and model-implied EV in different places). **Fix:**
   `reconciliation.py` computes ACTUAL demo / COUNTERFACTUAL / BACKTEST
   separately, always labelled. Cross-check: its counterfactual book
   reproduces signal_roi exactly (−$1.65 on $32.65).
6. Settlement PnL was gross while counterfactual PnL was net-of-fee —
   incomparable books. **Fix:** `trades.fee_usd` recorded at settlement
   (estimated taker fee, ceil-to-cent); `pnl_usd` semantics unchanged for
   compatibility; net demo PnL = gross − fees (currently all estimated —
   snapshot predates the column; labelled as such).
7. Double-settlement race: settlement UPDATEs had no open/unsettled guard
   and `settlements` had no uniqueness — two overlapping cycles could
   double-book. **Fix:** guarded UPDATEs (`pnl_usd IS NULL` + open status,
   rowcount-checked before inserting settlement/ledger rows) in
   `settlement.py` (official + weather paths) and
   `resolution_settlement.py`; unique index on `settlements(trade_id)`
   (best-effort in migration).
8. Real-data discrepancies surfaced (13): 8 trades open after their market
   resolved, 3 events hedged both-sides open, 2 duplicate same-ticker/side
   opens. Open sent exposure $92.22 (17 filled-assumed + 10 resting) vs
   only 5 settled trades. Root cause for stale opens: market-slate events
   have no verified official finals and exchange-resolution settlement is
   owner-flag OFF (`Config.settle_from_kalshi_resolutions`) — **flag left
   OFF** (owner policy); reconciliation now enumerates exactly what it
   would settle. Buckets distinguish submitted-unsent / resting /
   filled-assumed / mock-local / rejected; fill prices remain locally
   recorded limit prices, labelled UNVERIFIED (fills API unreachable).

### P3 — statistical validation
9. 351 signals / 85 tickers / **43 events**; resolved subset 63 signals /
   **16 events** (~4× clustering). All prior per-signal tests (t/BH/Wilson
   in signal_roi) overstate effective n. **Fix:** `stats_cluster.py` —
   event-cluster bootstrap CIs, ICC/design-effect/effective-n summaries,
   CR0 cluster-robust SE. Wired into probability audit + authoritative
   tournament. signal_roi's own per-signal stats are retained but the
   authoritative page now leads with clustered intervals.
10. Gate tournament ranked configs by **model-implied** PnL
    (`contracts × model EV` — assumes the model is right; looser gates
    mechanically win). **Fix:** realized tournament in
    `authoritative_report.py` scores resolved outcomes on identical
    opportunities, k=1..10 × 3 hard sets + emitting + drop-one ablations,
    ranked by chronological **event-level holdout** ROI only when the
    holdout has ≥5 events (else INSUFFICIENT_OOS, unranked).

### P5 — simulation
11. Every game in every run shared one RNG stream (`seed=cfg.rng_seed`):
    MC error perfectly correlated across the slate. **Fix:**
    `simulation.derive_game_seed(base, game_id)` (SHA-256) used in
    pipeline sports path and market slate; reproducible per event,
    independent across events. `mc_standard_error` /
    `required_sims_for_stderr` helpers added; seed recorded in sim result.
    (Note: estimator-B stderr uses the averaged analytic+MC estimate, so
    the binomial SE is conservative.)
12. Finding (not code): resolved slate signals buy **both legs** of the
    same games, so per-event PnLs cancel and counterfactual ROI ≈
    −(fees+spread) ≈ −5% with a genuinely tight clustered CI. The slate
    emitter evaluates legs independently; cross-leg netting is a strategy
    decision for the owner, surfaced here as evidence.

### P6 — gate tournament findings (realized, this DB)
- k=1..8 with prov+risk hard gates select the **identical 12 bets**
  (resolved slate gate patterns barely vary) — gate count does not
  discriminate on this sample. ROI +34% on those 12, CI [−46%, +112%]:
  no evidence.
- Emitting config (k≥8, EV≥0.03, dis≤0.15): **2 bets / 2 events** realized.
  The 75% threshold neither helps nor hurts measurably at this n; there
  is no basis to move it. `edge_vs_market` remains the gate prior
  diagnostics flagged counter-productive (README 2026-12-29) — unchanged
  pending a larger resolved sample. Losing configs retained in full in
  `data/authoritative_latest.json`.

### P7 — automation
13. 88 workflows, 60 with `contents: write`, most with **per-workflow**
    concurrency groups (no cross-workflow serialization), 24 write
    workflows had none. 16 workflows resolved binary-DB push races with
    `git pull -X ours` — silently discarding the other side's commits
    (lost ledger/research updates). **Fix:** all replaced with
    rebase-or-fail-loud (abort + `::error::` + exit 1; next scheduled
    cycle redoes work from latest DB). `pipeline.yml` now fails the job
    instead of warning when artefacts can't be pushed. The 24 missing
    groups added (`"<workflow>-write"`, no cancel). All 88 workflows
    re-validated as YAML. Remaining known issue, documented not churned:
    cross-workflow serialization would need one shared group, which under
    */15 crons can silently drop pending runs — consolidation stays
    cycle-by-cycle per REPO_MAP; `cycle.yml` still runs the frozen `src/`
    pipeline rather than canonical `savehumanity/` (pre-existing).
14. `ci.yml` was push-only → PRs had **no full-suite gate**. Now triggers
    on `pull_request` with `head.sha` checkout (solves the merge-ref ROI
    artefact problem that motivated push-only) + cancel-in-progress
    concurrency.

### P8 — authoritative reporting
15. New `authoritative_report.py` → `reports/AUTHORITATIVE_RESEARCH.md` +
    `data/authoritative_latest.json`: three books, independence scores,
    clustered CIs, realized tournament, per-category coverage
    (SUFFICIENT/DIRECTIONAL/INSUFFICIENT_DATA/NO_MODEL_SIGNALS),
    discrepancies. Companion pages: `reports/PROBABILITY_AUDIT.md`,
    `reports/RECONCILIATION.md`. README numbers updated to these.
    `signal_roi` artefacts regenerated after the calibration-payload
    change; `--verify` → REPRODUCTION MATCH. File registry regenerated
    (2,817 entries).

## Data coverage (committed snapshot; no network collection possible)

Categories by markets/resolutions/signals/resolved:
NBA 26,725 markets / 83 resolutions-in-category / 319 signals / 63
resolved / 16 events → **DIRECTIONAL** (only category with any resolved
signals). NFL + NCAA-M signals exist (16 each) but 0 resolved →
INSUFFICIENT_DATA. 22 categories have markets but **zero model signals**
(NO_MODEL_SIGNALS) incl. Weather (1,329 markets), Elections/Politics,
Crypto (6,916), Economics (7,794+ markets, 360 resolutions), Culture,
Mentions-adjacent series. 92,436 market rows, 4,777 resolutions, 71,276
price ticks stored. Note category resolution counts join through
`markets`, so resolutions whose ticker has no market row are
undercounted there. **No synthetic data was created or substituted.**

## Tests actually executed

- Baseline (pre-change): full suite green (1,961 tests collected).
  Post-change suite: **1,979 collected** (18 new), run in full after all
  edits. New file `tests/test_probability_independence__arena5a241b77.py`
  (18 tests): v2 migration, seed derivation, MC helpers, cluster stats
  (design effect, bootstrap determinism, single-cluster null CI),
  probability-audit separation + lookahead guard + as-of join, pipeline &
  slate independent/blended persistence, settlement + resolution
  idempotency with fee recording, reconciliation books/discrepancies,
  calibration independence preference (signal_roi + analysis), realized
  tournament scoring, workflow guards (PR trigger, no ours-shortcut).
- CI smoke: `pipeline --mode seed` on tmp DB → 8 signals, 0 bets, 0
  errors; moneyline independent 0.5673 vs blended 0.5737 recorded
  distinctly; props labelled `prop_simulation_no_market_blend`.
- `signal_roi --verify` → REPRODUCTION MATCH (exit 0).
- All 88 workflow YAML files parse-validated; `ruff check savehumanity/`
  clean.

## Files created
- `savehumanity/stats_cluster.py`, `savehumanity/probability_audit.py`,
  `savehumanity/reconciliation.py`, `savehumanity/authoritative_report.py`
- `tests/test_probability_independence__arena5a241b77.py`
- `reports/AUTHORITATIVE_RESEARCH.md`, `reports/PROBABILITY_AUDIT.md`,
  `reports/RECONCILIATION.md`
- `data/authoritative_latest.json`, `data/probability_audit_latest.json`,
  `data/reconciliation_latest.json`
- this checkpoint; README section; REPO_MAP workflow note.

## Files modified
- `savehumanity/db.py` (schema v2 + migration + `table_columns`),
  `simulation.py` (seeds/convergence), `pipeline.py` + `market_slate.py`
  (independent/blended persistence, per-event seeds, slate sim rows),
  `settlement.py` + `resolution_settlement.py` (idempotency guards, fees),
  `analysis.py` + `signal_roi.py` (calibration prefers independent,
  contamination labels; event_ticker in universe),
  `gate_tournament.py` (v2-column probing), `dashboard.py` + `reports.py`
  (Model p* labelling), regenerated `signal_roi` artefacts + file
  registry, 41 workflow files (16 ours-shortcut replacements incl.
  pipeline fail-loud, 24 concurrency groups, ci.yml PR gate).

## Remaining blockers
1. **Kalshi demo API unreachable from this sandbox** (egress allowlist is
   github/pypi/npm only): no fresh collection, fills cannot be verified
   against the exchange, order-state reconciliation beyond local rows is
   impossible here. All such outputs are labelled UNVERIFIED/estimated.
2. **Owner policy flag** `settle_from_kalshi_resolutions=False`: 8 trades
   sit open past resolution; flipping it is an owner decision (frozen
   specs promise official-final settlement). Reconciliation enumerates
   the exact trades affected.
3. **Legacy independent probabilities irrecoverable** for pre-v2 slate
   signals (structured n=0). Independence scoring becomes possible only
   for signals emitted after the next live cycle migrates the DB.
4. **Both-legs slate emission** guarantees fee bleed on the counterfactual
   book; whether to net legs per event is a strategy/owner decision.
5. DB-in-git (43 MB committed SQLite) remains the sync mechanism;
   long-term migration to artifacts/Releases still outstanding (REPO_MAP).

## Exact next engineering tasks
1. Next live cycle: confirm schema-v2 migration on the canonical DB;
   verify new slate `simulations` rows + `independent_prob` populate;
   re-run `authoritative_report` and confirm estimator A/B n>0.
2. Decide (owner) on `settle_from_kalshi_resolutions` and on both-legs
   slate netting; if enabled, re-run reconciliation and confirm the 8
   stale trades settle exactly once (guard + unique index in place).
3. From Actions egress, add fills-based verification to reconciliation
   (fetch orders/fills by `kalshi_order_id`; compare fill price/qty/fees
   to local rows; flip UNVERIFIED labels only on match).
4. Grow resolved sample per category before any threshold move: target
   ≥30 resolved signals AND ≥20 events in ≥1 non-NBA category; keep
   DIRECTIONAL labelling until then. Weather/Elections models exist
   (`category_models.py`) but have zero persisted predictions — wire
   their emission to store independent probs from day one.
5. Consolidate DB-writing workflows cycle-by-cycle toward one canonical
   cycle (start with `cycle.yml`'s frozen `src/` pipeline → canonical
   `savehumanity.pipeline`); keep rebase-or-fail-loud semantics.
6. Revisit gate thresholds only with the enlarged realized sample;
   publish negative results either way.
