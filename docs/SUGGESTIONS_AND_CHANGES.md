# file-uid: 06cbd03d2e9e3fbb (over content excluding this line; see FILE_IDENTIFIERS.json)
# Suggestions & changes log

Append-only. One section per self-improvement cycle (the pipeline appends
automatically, hashed). Human/agent-entered design changes are recorded here
with the test that judged them. Low-performing ideas are removed by retiring
their pre-registration version; high-performing replacements ship only as new
pre-registration versions after out-of-sample tests.

## Initial build (2026-12-25, session arena-681a0b3d)
- **Implemented: two-estimator disagreement as headline** (no blended headline anywhere). Test: `test_estimators_disagreement_headline`.
- **Implemented: measured-rho parlay pricing with naive product printed alongside** (never withheld). A copula-tail bug was found by test and fixed; regression test retained.
- **Implemented: idempotent pre-registration freeze** (duplicate files per run removed; content changes refused). Test: `test_preregistration_idempotent_and_immutable`.
- **Implemented: demo-only host guard + deterministic client_order_id + UNIQUE journal rows** (duplicate orders structurally impossible). Tests: `test_kalshi_demo_only_guard`, `test_journal_duplicate_order_impossible`.
- **Removed idea: placing trades on bundled-sample data as if live.** Sample-mode placements are PAPER-labelled; demo execution requires OFFICIAL provenance in code.


## Cycle 2026-12-25T21:11:39Z
- `SUG-2026-12-25-OOS` [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.
- Cycle content hash (sha256-16): `aded3fcd1e48bf16`


## Cycle 2026-12-25T21:26:23Z
- `SUG-2026-12-25-OOS` [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.
- Cycle content hash (sha256-16): `2097e41d8b65a714`


## Cycle 2026-12-25T21:30:13Z
- `SUG-2026-12-25-OOS` [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.
- Cycle content hash (sha256-16): `6035bdc0cb3e9bd4`


## Cycle 2026-12-25T21:46:36Z
- `SUG-2026-12-25-OOS` [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.
- Cycle content hash (sha256-16): `fcd8d60f532e6edd`


## Cycle 2026-12-25T22:53:01Z
- `SUG-2026-12-25-OOS` [MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW] ALL: Walk-forward model log-loss 0.701 vs market 0.6598. Expected: Increase market-anchor weight (blend_with_market) until model beats market OOS. Test: Re-run walk-forward; ship only if blended log-loss < both components.
- Cycle content hash (sha256-16): `7a437e16118f84ab`


## Cycle 2026-12-25T22:55:15Z
- `SUG-2026-12-25-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `5807fe9ab053c4fe`


## Cycle 2026-12-25T23:01:12Z
- `SUG-2026-12-25-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `a55f2068de8d172f`


## Cycle 2026-12-25T23:04:01Z
- `SUG-2026-12-25-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `1737c65cb5a0b7d5`


## Cycle 2026-12-25T23:06:51Z
- `SUG-2026-12-25-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `4ba0ec73638ea0cd`


## Cycle 2026-12-25T23:33:04Z
- `SUG-2026-12-25-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `751431ea538a5ef1`


## Cycle 2026-12-26T21:20:13Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `c8575009ff2b188f`


## Cycle 2026-12-26T21:23:45Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `1ff72f56350b4d0c`


## Cycle 2026-12-26T21:27:39Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `5feb316739d60606`


## Cycle 2026-12-26T21:31:01Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `3d9034b3d8feee54`


## Cycle 2026-12-26T21:34:16Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `55b275612555dd19`


## Cycle 2026-12-26T21:37:09Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `950ac62d46a354d7`


## Cycle 2026-12-26T21:40:26Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `1c128a7c001e1066`


## Cycle 2026-12-26T21:45:30Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `fcce5503b151e198`


## Cycle 2026-12-26T21:58:10Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `4f7fa9aee04af542`


## Cycle 2026-12-26T22:01:22Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `ee38a72be4b997d6`


## Cycle 2026-12-26T22:05:55Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `fbe7d105e00fb547`


## Cycle 2026-12-26T22:11:28Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `e160f0e54f702306`


## Cycle 2026-12-26T22:19:59Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `337028e74b43cf36`


## Cycle 2026-12-26T22:25:00Z
- `SUG-2026-12-26-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `b2b5252481b433b9`


## Cycle 2026-12-28T00:30:47Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `a686f8bcf90bd4d7`


## Cycle 2026-12-28T00:38:39Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `41fe044d5e02d700`


## Cycle 2026-12-28T00:47:00Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `6658807324201113`


## Cycle 2026-12-28T00:54:59Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `3c7a470c00561c7e`


## Cycle 2026-12-28T05:31:59Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `e3fc5dd9d4621630`


## Cycle 2026-12-28T06:30:11Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `79f69109c35c68fa`


## Cycle 2026-12-28T06:37:19Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `f53025d0838e1e0f`


## Cycle 2026-12-28T06:51:19Z
- `SUG-2026-12-28-NONE` [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.
- Cycle content hash (sha256-16): `5f17b65ebbd897f6`
