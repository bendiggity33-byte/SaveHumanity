# SESSION LOG — sh_1191d303 (Kalshi GitHub 4.0 capture pack)

- **Branch:** `arena/1191d303-savehumanity` (base `013891099f5f35b22238417342eac4e5cc3d3cc1`)
- **Claim:** issue #313 — https://github.com/bendiggity33-byte/SaveHumanity/issues/313
- **Date:** 2026-12-29 UTC
- **Mode:** public GET only; no credentials and no orders

## Scope and non-overlap

Implemented an isolated capture/analysis pack rather than changing the canonical
order client, frozen strategies, gate thresholds, canonical SQLite database,
settlement writer, or another agent's workflow. The claim explicitly excludes
the concurrent work in issues #294–#299.

## Implemented

- `savehumanity/kalshi40_1191d303.py`
  - exact HTTPS source allowlists for the Kalshi **DEMO read** host, ESPN, and
    NWS; redirect refusal; bounded transient retries; response-size limit;
  - cursor-paginated open and settled demo-market capture, with the page
    ceiling clamped to **1–1,000 pages per status filter**;
  - normalized category/event/quote rows, including explicit dead-book and
    one-sided-book handling (no fictitious mid);
  - ESPN pre/in-progress/post parsing with Tier-B and `verified_final=false`
    labels, including scoring averages for exploratory research;
  - best-effort NWS point/forecast collection with per-source errors;
  - deterministic compressed raw and normalized JSONL artifacts, SHA-256
    manifests, latest/index files, and atomic writes;
  - explicit `kalshi_complete=false` and report warning when pagination is
    truncated, so a bounded snapshot is never presented as the full universe;
  - exact-match-only exploratory game-margin Monte Carlo. It is non-emitting,
    not a registered strategy, and never produces an ROI claim.
- `tests/test_kalshi40_1191d303.py` — **16** offline tests covering safety,
  pagination/truncation, provenance, parsers, durable artifacts, deterministic
  simulation, CLI reporting, and the absence of production/order paths.
- `scripts/kalshi40_capture_overlay__1191d303.py` — stdlib-only, non-destructive
  run overlay. It copies individual artifacts/manifest, merges run indexes,
  retains destination history, selects the newest manifest, and removes no
  destination files.
- `tests/test_kalshi40_capture_overlay__1191d303.py` — stale-source and
  newer-destination regressions for non-destructive persistence.
- `.github/workflows/kalshi40-1191d303-capture.yml` — manual default **100**
  pages, maximum **1,000**, routine push fallback **100**; retry overlays the
  saved run after resetting to origin and regenerates the registry.

## Verification completed

- Focused capture + overlay selection: **18 passed**.
- Earlier related canonical Kalshi/pipeline/leaderboard checks: **29 passed**;
  focused capture/integrity/naming checks: **34 passed**; registry/capture
  focused selection: **20 passed**.
- Final local full suite: **1,544 passed, 1 skipped, 4 xfailed, 5 xpassed**
  (1,554 collected). The xfail/xpass markers are pre-existing documented audit
  expectations, not new failures.
- Final Actions capture **52440816372** succeeded. Run
  `20261229T032618Z-5c09bfe089` contains **20,000 markets**, **10,000 settled**,
  **668 usable**, **67 ESPN events** (14 final), **70 weather periods**, **220
  source pages**, **0 errors**, and **0 duplicates**. `kalshi_complete=false`;
  this is a bounded snapshot, not a complete market-universe claim.
- Expanded Actions capture **52437189559** verified the 1,000-page ceiling:
  run `20261229T030119Z-d2e1384d12` reached **199,997 markets**, **100,000
  settled**, **2,020 source pages**, **3,113 usable**, and **0 source errors**,
  and also remained incomplete. Routine captures use the 100-page cap.
- Six runs are indexed in `data/kalshi40_1191d303/index.json`; every
  manifest-referenced artifact existed and its decompressed SHA-256 matched.
- `data/savehumanity.db` remains unchanged: SHA-256
  `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa`.

## Generic CI diagnosis (separate pre-existing failure)

Generic `ci.yml` runs **52440816354** and **52442305913** failed at the test
step. The base commit's archived `data/ci-tests.txt` identifies
`tests/test_official_ingest__sh0672a977.py::test_pipeline_seed_fallback_skipped_when_real_rows_exist`:
the test mocks the official NBA fetch but allows the real multi-league ESPN
Tier-B ingest to insert rows, while asserting that only `Real Team` exists.
Actions egress makes those live rows appear; the local offline run passes.
The same assertion tail was visible in a temporary verbose diagnostic. This is
pre-existing canonical pipeline/test behavior, outside #313's capture-breadth
and provenance scope, so it was not changed here. Focused `tests.yml` run
**52440816297** passed; generic `ci.yml` remains red and is not represented as
resolved.

## Safety invariant

This pack reads public data only. It does not read `KALSHI_KEY_ID` or
`KALSHI_PRIVATE_KEY`, does not call an order endpoint, and does not write the
canonical `data/savehumanity.db`.
