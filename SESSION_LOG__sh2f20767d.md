# Session log — arena/2f20767d-savehumanity (2026-12-29)

Checkpoint checkpoint — resume-from-here. Base `c2d5826b7ce033f9fac4a2c017987672bdce0669` (main).

## Directive
"Kalshi github 4.0" — maximum-budget autonomous session: expand beyond sports
to weather/culture/elections/politics/mentions (+crypto/econ/finance/
commodities/companies/tech), category models, gate-count strategy testing
(1..10), per-category ROI, demo-only, freeze-before-test, never ask/stall.

## Audit (done first, evidence-based)
- DB: 42,845 markets; Elections **0**, Politics 47, Mentions 37, Culture 342,
  Weather 727 (40 res, 0 w/ ticks), Crypto 137 res / 0 w/ ticks, Econ 373 res.
- `ingest_research_markets` had **no production caller** (pipeline used
  global+sports only) → discovery-worthy universes crowded out live.
- Category probe history (in-repo) proves 19,959 Elections + 12,325
  Entertainment markets open live vs 0 stored.
- Weather-only SEED rows in `weather_events`; root cause = ASC close_time
  ordering selecting only closed contracts (LIMIT window).

## Frozen before evaluation
- `strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json` +
  `.sha256` = `11ebbfd3e1ed0ab7eb6513aa0a6ba1a41cabc97e16a48be1ec2642e7cae6f763`.
  Sweep aborts on hash mismatch (tested via verify_prereg).

## Built
- `savehumanity/category_models.py` — weather Normal (lead-time σ),
  GBM threshold/range, Poisson/NB counts, shrunk-poll elections/approval,
  shrunk-trend culture, Brier/logloss/reliability/Platt(guard n≥30).
- `savehumanity/category_gates.py` — per-category 10-gate rosters, frozen
  hard sets, k=1..10 (40 configs/cat), trade-mode DEMO_ALLOWED+NO_DUPLICATE
  hard (test caught TRADE-at-k5 geo bug pre-landing), research-only flags.
- `savehumanity/category_sweep.py` — REAL coverage/calibration (ro DB) +
  seeded SYNTHETIC_STUDY tournament (400 cells), winner's-curse analysis,
  JSON+MD outputs, append-only history.
- `savehumanity/kalshi_markets.py` — `discover_category_series()` (public
  GET /events by Kalshi category; no guessed tickers), title-verified
  POLITICS/MENTIONS/CULTURE series, extended NON_SPORTS list,
  `RESEARCH_RESOLUTION_SERIES` default sweep, `include_global` flag,
  `ingest_research_markets(discover=...)`.
- `savehumanity/pipeline.py` — hourly live leg now ingests research universe
  (fail-soft wrapper); */15 collect unchanged.
- `savehumanity/weather.py` — open-market-first refresh fix + skipped_closed.
- `savehumanity/config.py` — 5th title-verified mapping wave (6 series).
- `.github/workflows/category-expansion__sh2f20767d.yml` — daily + dispatch,
  auth-first, hash-verify abort, text/JSON-only commits, savehumanity-write.
- Tests: `tests/test_category_expansion__sh2f20767d.py` (21 tests);
  updated `tests/test_resolution_ingest__sh5b82e809.py` default-sweep assert
  (superset; sports unchanged). `file_registry.json` regenerated.

## Results (deterministic, seed 20261229, n=400/cat)
- REAL: NBA market Brier 0.1866 (n=46, RANKED); all non-sports model ROI =
  INSUFFICIENT_DATA (0 tick-joined resolutions; inputs never persisted).
- SYNTHETIC: best-of-40 ROIs range −5.4% (Elections, t=−2.51 despite 90.7%
  win rate) to +34.1% (Tech/Science, t=1.66); max |t| among bests 2.51;
  36/400 cells |t|≥2 ≈ null expectation; corr(k,ROI)=+0.01 (flat k=1..6).
  **Nothing promoted** (spec rule). Full tables in
  `reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md`.
- Full test suite: green after registry regen (see PR checks).

## Not done / next (in order)
1. Dispatch category workflow; verify discovery counts + Elections ingest.
2. Verify weather events_created ≥1 on next canonical live run.
3. Research-only category signal emission (Weather/Crypto/Econ first).
4. ≥30 settled/category with stored inputs → REAL-tier tournament rerun.
5. Weather σ-table validation vs realised errors (v2 prereg if amended).
6. Owner decision: DEMO account region for geo-blocked categories (L18).

## Constraints honoured
- DEMO only; no credentials read/printed; no orders placed (sandbox egress).
- Canonical sports pipeline/gates/thresholds untouched.
- No invented tickers/statistics: series lists title-verified in DB or
  discovered live; synthetic numbers labelled SYNTHETIC_STUDY everywhere.
