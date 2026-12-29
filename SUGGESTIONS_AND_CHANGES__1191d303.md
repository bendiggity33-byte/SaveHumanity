# SUGGESTIONS & IMPROVEMENTS — sh_1191d303

## Implemented in this session

- Added durable public-GET capture for open and settled Kalshi DEMO markets,
  ESPN event states, and NWS forecasts with exact provenance and compressed
  raw/normalized artifacts.
- Added dead-book/one-sided quote handling, pagination loop protection,
  redirect/host refusal, and fail-soft per-source errors.
- Added an exact-match-only exploratory Monte Carlo baseline and a report that
  separates it from registered strategies and realized ROI.
- Added dispatch-only Actions automation restricted to this session branch,
  with artifact backup and loud persistence failure.

## Proposed next experiments (not implemented or promoted here)

1. After the first real capture, measure category coverage, quote freshness,
   exact-match yield, and source-error rates; compare them with the existing
   canonical ingest rather than assuming improvement.
2. Join verified Kalshi settlement results to frozen normalized snapshots and
   run walk-forward, fee-adjusted gate-count comparisons. Require the existing
   minimum sample and Wilson/breakeven promotion criteria before changing any
   emitting strategy.
3. Replace the exploratory margin-SD assumption with an out-of-sample estimate
   from verified finals, or keep the baseline explicitly non-emitting.
4. Add independent news/event verification for culture, elections, politics,
   and mentions; until then, retain the limitation rather than treating market
   titles as news evidence.
5. Evaluate lossless raw-archive retention against GitHub's file-size limit and
   move older raw archives to durable release storage if needed.

Each future change must have a frozen preregistration, identical-event
comparison, out-of-sample evaluation, and an auditable accept/reject decision.
