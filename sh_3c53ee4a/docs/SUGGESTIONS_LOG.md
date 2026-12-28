# Suggestions & changes log (self-improvement review surface)

## Standing improvement backlog (each = falsifiable experiment)
Maintained in code at `savehumanity/engine/self_improve.py::STANDING_IDEAS`:
- IMP-01 Calibrate Kalshi fee model vs realised demo fills (≥30 fills, refit if |err|>15%).
- IMP-02 ROI by gate-pass band (8/10 vs 10/10); raise threshold if 8/10 band ≤0 at n≥20.
- IMP-03 Weather revision→price lag measurement joining NWS diffs to ticks.
- IMP-04 Injury minutes redistribution validation (sim vs actual prop means).
- IMP-05 Closing-line value as promotion KPI per strategy.

## Evidence-backed auto-suggestions
Generated weekly by `sh_3c53ee4a_backtest_self_improve.yml` from settled
records (ablation + OOS log-loss). Latest sandbox fixture run:
`data/runtime/last_suggestions.json` (fixture evidence only — labelled).

## Change history (this session, 2026-12-25)
- 21:2xZ Preregistrations frozen (3 strategies) then re-frozen once (pre-first-bet)
  to add G7 to mandatory gates after fixture testing showed an Out-player prop
  could otherwise reach 8/10. Hash-verification tests cover the registry.
- 21:3xZ Parlay copula sign bug found by fixture run (correlated < naive under
  positive ρ) → fixed threshold to Φ⁻¹(1−p) + proper common-factor copula;
  regression-covered by price_parlay test asserting both prices present.
- 21:3xZ Prop disagreement redefined: gated disagreement is now between two
  independent prop estimators (last-10 form vs full-log baseline); sim-vs-market
  gap reported separately as edge info (gating on it would punish edge itself).
- Turn-5/6 Weather discovery via event-detail join + series pulls; revision
  diffs, material prob-revision events, and model-prob OOS tracking persisted
  (data/weather/*.jsonl). IMP-03 evidence machinery complete; live lag
  measurement awaits ticks spanning revision+6h windows.
- Turn-7 (2026-12-26 runs) STRAT-WEATHER-REV v2 frozen pre-first-bet: explicit
  gate-ctx mapping (G7=NWS feed current&accounted; G8=luck N/A) + G5 as
  strategy-mandatory supplement (found during testing: globally G5 is NOT
  mandatory, so an 8/10 vote could have overridden "no OOS = no trade" —
  tightened by design, builder-enforced). Weather candidates now flow through
  all 10 gates every run with full reasoning persisted to candidates.jsonl;
  revision_signal candidates reaching gate-pass are sealed pre-event and the
  idempotent demo execution path is unit-tested (FakeClient: exactly one order,
  duplicate prevented). SH_EXECUTE remains 0: no weather order can fire until
  G5's n>=20 resolved OOS sample exists.
- Turn-7 Seal policy corrected after live run: standing evaluations were
  being sealed into the ledger (they are not picks). Now only revision-signal
  gate-passers seal, deduped by pick hash.
- Turn-7 Workflow steps added: read-only portfolio snapshot + time-price
  analysis; daily-slate now includes sharp-move scan (>= $0.10/1h, news-search
  links) and a weather-candidate EV leaderboard with per-city rankings.
- Turn-8 Store DB gitignore bug fixed (ticks/findings now accumulate across
  runs — verified live 1100→2200 ticks); discovery stages isolated after a
  live HTTP 429 on GET /events killed series+settled pulls; GET 429 backoff
  retry added (POSTs never retried); findings export keeps newest 500 rows.
- Turn-8 OOS baseline measured (n=36): weather model log-loss 0.585 vs
  market 0.231 → IMP-03 lag hypothesis currently FAILING vs market efficiency;
  weather execution stays blocked by G5 (correctly). New IMP-06: per-city
  forecast-error sd calibration from NWS station observations; falsifiable
  criterion recorded in self_improve.STANDING_IDEAS.
- Turn-9 Diagnosis (n=168): model loss is concentrated, not uniform —
  'above' brackets diff −0.086 (beats market), 'below' +1.98, interval
  +0.585. Leading hypothesis: hourpoint-temp vs daily-extreme semantics.
  Daily-extreme aggregates now tracked per prob row; `diagnose_oos` variant
  scoring runs every weather-track run. Decision: do NOT change the prereg
  estimator until daymax variant evidence exists (n>=20 resolved with
  aggregates); then v3 amendment if collapse confirmed. IMP-06 station
  design verified (KNYC/KMDW/KMIA/KLAX, 7-day observations window).
- Turn-10/11 IMP-06 machinery live: station-observation joins produced
  calibration.jsonl, but live verification caught a coverage flaw — the
  first 4 rows used forecasts issued after the observed day was mostly
  over (partial-day extremes). Fixed turn-11: full-day (≥20h) forecast
  extremes are now ledgered at issue time (`forecast_extremes.jsonl`) and
  calibration joins ONLY against prior-issue full-coverage rows; legacy
  partial rows are excluded from stats. Tests 83/83.
- Turn-12 Size-aware staking guard: penny-bracket EV/$1 extremes (78.9 at
  ask 0.01; sized orders claiming 10k–20k contracts, Kelly ≈0.80–0.999)
  capped — $0.10 sizing-price floor for EV ladder/Kelly + 2,000-contract
  cap with stake recomputation; candidates record true + sizing EV;
  leaderboards rank on sizing EV. Tests 87/87.
- Turn-13 F4 runner probe + refresh commit-back root cause: probe step in
  the refresh workflow measured endpoint reachability from a GitHub runner
  (cdn 403, stats timeout, official.nba.com 200 w/ browser UA, ESPN all
  leagues 200 + linescores on completed games). Two consecutive silent
  commit-back losses traced to `git add` aborting entirely when one
  pathspec (`data/injuries`, absent in fresh checkout) doesn't exist —
  fixed with mkdir -p (collect workflow already had it). Injuries
  collector now sends browser headers; ESPN parser extracts period
  scores. Tests 94/94. Evidence: issue #9 automated probe comments.

## Reviewer actions requested
1. Run `sh_3c53ee4a_auth_check.yml` once; confirm demo keys/secrets exist.
2. Confirm F10 (75% floor interpretation) and F5 mapping approach.
3. Integration agent (#5): fold this pack's verified outputs into canonical
   dashboard/master-links after review; resolve F9 Pages publishing.
