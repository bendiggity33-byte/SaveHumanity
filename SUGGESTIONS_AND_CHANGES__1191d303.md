# SUGGESTIONS & IMPROVEMENTS — sh_1191d303

## Implemented in this session

- Added durable public-GET capture for open and settled Kalshi DEMO markets,
  ESPN event states, and NWS forecasts with exact provenance and compressed
  raw/normalized artifacts.
- Added cursor pagination with a **1–1,000 page ceiling per status filter**,
  routine **100-page** captures, explicit incomplete/truncation reporting, and
  regression coverage for both pagination and warning behavior.
- Added dead-book/one-sided quote handling, pagination loop protection,
  redirect/host refusal, and fail-soft per-source errors.
- Added an exact-match-only exploratory Monte Carlo baseline and a report that
  separates it from registered strategies and realized ROI.
- Added dispatch/push Actions automation restricted to this session branch,
  with artifact backup and loud persistence failure.
- Added a non-destructive run-overlay persistence path: retries preserve
  existing capture files, merge indexes, and retain the newest manifest/report.
- Added an isolated, read-only ROI replay with earliest-leg deduplication,
  finalized Kalshi settlements, explicit fee estimates, separate recorded demo
  exits, group/gate/price breakdowns, uncertainty/risk metrics, a lossless CSV
  audit, deterministic verification, and full-payload permanent history.

## Current ROI decision (not a strategy promotion)

- Overall: **27 deduplicated settled legs / 14 NBA games**, net ROI **-5.47%**,
  gross ROI **-2.40%**, **PROVISIONAL**. The result does not support promotion.
- Stored BET replay: **+49.70% (n=9, MICRO)**; REJECT-as-bets: **-18.78%
  (n=18, PROVISIONAL)**. These are small, correlated, counterfactual subsets,
  not independent validation. The positive 8–9 gate sweep rows are likewise
  descriptive and were not adopted as new thresholds. The dependence audit finds
  **13/13 two-leg game pairs with opposite outcomes** (ticker-pair win
  correlation **-1.0**), so the legs are not independent evidence.
- Recorded demo exits remain separate: **2 exits, $-0.59 PnL, -12.19% ROI**.

## Proposed next experiments (not implemented or promoted here)

1. Compare the bounded 100-page snapshots with the expanded 1,000-page snapshot
   for category coverage, quote freshness, exact-match yield, and source-error
   rates; compare them with the existing canonical ingest rather than assuming
   improvement.
2. Extend the completed settled-outcome replay to additional leagues/categories
   and run walk-forward, identical-event, out-of-sample comparisons with frozen
   signals and settlement rules. Require the existing minimum sample and
   Wilson/breakeven promotion criteria before changing any emitting strategy.
3. Replace the exploratory margin-SD assumption with an out-of-sample estimate
   from verified finals, or keep the baseline explicitly non-emitting.
4. Add independent news/event verification for culture, elections, politics,
   and mentions; until then, retain the limitation rather than treating market
   titles as news evidence.
5. Evaluate lossless raw-archive retention against GitHub's file-size limit and
   move older raw archives to durable release storage if needed.
6. Separately isolate the canonical live-ingest test from real ESPN network
   calls so generic `ci.yml` can run offline deterministically. That change is
   outside #313 and was not made in this pack.

Each future change must have a frozen preregistration, identical-event
comparison, out-of-sample evaluation, and an auditable accept/reject decision.
