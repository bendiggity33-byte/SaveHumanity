# SaveHumanity integrity audit — arena/e877d7ec-savehumanity

**Date:** 2026-12-26 UTC  
**GitHub issue:** #122  
**Branch:** `arena/e877d7ec-savehumanity` (base `9be0c00850207f7b30ea1a4808463ef12cb3d26d`)  
**Evidence JSON:** `research/arena-e877d7ec/ledger_audit_e877d7ec.json`

## Scope and safety boundary

This patch is limited to the issue #122 owned scope: `savehumanity_534a81c9/**`, the new regression test `tests/test_integrity_e877d7ec__sh-e877d7ec.py`, and this session-local evidence directory. Canonical `savehumanity/**`, legacy trees, shared `data/`, existing reports/docs/workflows, and the root master-links index were not edited. Only the demo-only package's order/settlement safety paths were changed; no production/real-money endpoint or credential was used.

No credentials were present in the environment, `KALSHI_DEMO_LIVE` was not enabled, and no order was placed. Tests use temporary ledgers and offline/fake clients. The shared `data/LEDGER.jsonl` was read only; `git diff -- data/LEDGER.jsonl` is empty.

## Immutable ledger findings

The read-only audit verified the existing hash chain (`verify_ok=true`, no problems) and found:

| Measurement | Count |
|---|---:|
| Ledger entries | 7,120 |
| Evaluations / published picks | 970 / 970 |
| Order attempts | 344 |
| Historical `PICK_SETTLED` entries | 7 |
| Realized-eligible settlements after the new audit | 0 |
| Historical settlements excluded from realized performance | 7 |
| Synthetic/fixture evaluations | 10 |

Ledger SHA-256: `6f430f35e8f37b6359ce307711f24e607ab172aa686c48b8905d05d34aec7851`  
Ledger tip hash: `1556ecd155a0d77ee1f02278cdb81058af44127b5dca0fd98aaee72e2e852b28`

The seven historical settlements remain immutable audit evidence. Six are `(SYN)` fixture records. The non-synthetic record `97abc402d258cd79c3c0a06f` does have an `ORDER_ATTEMPT`, but it is `DRY_RUN`, not `SENT`; its evaluation was 3,000 contracts at `$0.005`, side `no`, 1.5 units, and its dry-run body requested 3,000 at `$0.9950`. Its historical PnL of `-$16.0448` is therefore not realized performance and is not eligible for settlement under the new rules. The other historical `SENT` samples inspected have `fill_count: "0.00"` and full remaining counts, so a `SENT` label alone is not evidence of execution.

## Implemented safeguards

### 1. Hard one-unit cap

- `RiskConfig.max_units_per_event` is now `1.0`.
- Confidence tiers are `{0.25, 0.5, 1.0}`; the high-agreement tier no longer creates a 1.5-unit stake.
- `confidence_units` and `contracts_for_units` independently enforce a hard 1.0-unit ceiling even if a caller constructs `RiskConfig(max_units_per_event=2.0)`.
- The evaluation/order boundary rejects invalid or oversized sizer output before publishing an executable pick or calling `place_order`.
- The settlement boundary rejects records above the cap rather than calculating PnL for them.

### 2. Order-price grid validation without POST retries

- `KalshiDemoClient.validate_price` checks the original numeric quote against market `price_ranges` using `start + n × step`; without ranges it uses the conservative whole-cent grid.
- Precision that the four-decimal order body would silently round is rejected before submission. Thus an off-grid `0.00504` cannot become an apparently valid `0.005` merely through rounding.
- Snapping now rounds relative to the range start, fixing the previous zero-relative bug for asymmetric grids.
- The final YES-book price is validated after YES/NO conversion. A NO-side order can therefore be blocked when its complementary ask/bid is off-grid even if the original NO price was valid.
- `place_order` repeats final-body validation at the transport boundary and accepts the market ranges explicitly. A direct caller therefore cannot bypass grid checks; invalid bodies raise before any HTTP request.
- Invalid quotes produce `INVALID_PRICE_PREVALIDATED` audit entries. `place_order` is not called and there is no retry loop. Exact repeated intents remain deduplicated by `client_order_id`.
- A successful non-dry-run response without an order ID is logged as `SENT_UNVERIFIED_LOGGED`, not treated as verified execution.

### 3. Verified-final and order/fill settlement

Realized settlement now requires all of the following:

1. a positive, capped `TRADE` evaluation;
2. a matching non-dry-run `SENT` `ORDER_ATTEMPT` in the immutable ledger;
3. a verified order ID from the API response/readback;
4. full fill quantity evidence (`fill_count`, `remaining_count`, or documented `_fp` fields/fill legs);
5. a verified final outcome with provenance (or an explicitly resolved Kalshi demo market);
6. a matching stored `EVALUATION`, with the ledger-level `settle_pick` boundary re-auditing the evidence rather than trusting a caller-supplied eligibility result.

A zero-fill or resting order cannot settle. Explicit canceled, unknown, or other unsuccessful statuses fail closed even when quantity fields look complete. Partial fills are blocked for manual review because the existing PnL formula assumes a full position; no partial-position PnL is guessed. Conflicting duplicate `SENT` responses fail closed unless an authenticated current readback supersedes them. Optional authenticated `GET /portfolio/orders/{order_id}` and `GET /portfolio/fills` reconciliation can discover later fills, but read errors/lag leave the pick unsettled and are logged. Reconciliation never retries a POST. The exact authenticated readback payload is persisted in `ORDER_VERIFICATION`; stored readback evidence is accepted by merged reports and the final ledger boundary only when its order ID matches a `SENT` attempt and its quantity matches the full evaluated position.

The explicit sample-mode exception creates only `SYNTHETIC_FIXTURE` settlement for offline mechanism testing. It requires explicit fixture provenance, is marked `realized=false`, and is excluded from realized performance. Realized settlements must have boolean outcome and consistent realized-PnL labels; missing provenance or inconsistent labels are refused.

### 4. Synthetic and invalid-history performance isolation

`analyse_trades` now computes ROI, rankings, calibration, gate correlation, and EV/realised correlation from realized-eligible settlements only. Synthetic and invalid historical PnL remains available in `excluded_settlements` and report rows labelled **audit only**. Merged records are re-audited against order attempts so an old dry-run settlement cannot be recalculated into realized PnL. Audit annotations operate on copies and do not rewrite the hash chain.

Reports show realized settled counts separately from audit-only exclusions and synthetic fixture counts. Both direct analysis and merged historical records require boolean final-outcome provenance before a settled PnL row can enter realized aggregates; a full-fill order alone is insufficient.

## Regression and smoke-test evidence

Dependency provisioning was performed in `/tmp/savehumanity-e877d7ec-venv` (outside the repository) using `requirements.txt`.

- Focused pytest: **63 passed in 0.41s**
  `KALSHI_DEMO_LIVE=0 /tmp/savehumanity-e877d7ec-venv/bin/python -m pytest tests/test_system_534a81c9.py tests/test_integrity_e877d7ec__sh-e877d7ec.py --tb=short`
- New stdlib tests: **24 passed**
  `KALSHI_DEMO_LIVE=0 /tmp/savehumanity-e877d7ec-venv/bin/python -m unittest tests.test_integrity_e877d7ec__sh-e877d7ec -v`
- Existing stdlib module with provisioned dependencies: **39 passed**.
- Isolated sample-mode smoke test (data redirected to a temporary directory): 10 new records, 0 realized settlements, 6 audit-excluded fixture settlements, 0 ranked trades, and a valid ledger chain.

The new tests cover the hard cap at multiple boundaries, direct-client final-body validation before transport, invalid-price no-POST behavior, asymmetric-grid conversion, duplicate prevention, zero/partial/full fills, later-fill `_fp` readback, read-error fail-closed behavior, stored-evaluation and verified-final provenance at the ledger boundary, synthetic exclusion, and hash-chain verification.

## Full-suite integration limitation

The broader run collected 575 tests and had one failure; all other tests passed:

`tests/h9c4e2a7b803__test_data_integrity.py::test_file_registry_parses_is_relative_and_current`

The existing root `file_registry.json` does not yet include the newly required session test and evidence files. Regenerating that root registry is an integration-agent task and is outside issue #122's owned scope, so it was deliberately not edited here. This is the only observed full-suite failure (pytest exit code 1).

## Live-verification limitations and manual review

- No live Kalshi authentication, order, fill, or final-resolution response was independently verified in this continuation. The new readback code is tested with offline fakes, not a live demo account.
- Official API documentation was consulted for response shapes: [Get Order](https://docs.kalshi.com/api-reference/orders/get-order), [Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders), and [Get Fills](https://docs.kalshi.com/api-reference/portfolio/get-fills). These documentation checks do not constitute a live API test.
- Order reads can be asynchronous; a `404` or stale read must not be interpreted as proof that no order exists. The implementation fails closed and logs the limitation.
- Partial fills and historical invalid settlements require manual reconciliation. They are preserved for audit, not silently repaired.
- The root file registry and `SUPREME_MASTER_RESEARCH_LINKS.md` still require the designated integration agent after this scoped patch. No claim is made that the broader research-market acceptance criteria are complete.
