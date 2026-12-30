# Limitations and connected-tool review — session 60be4fd6

Generated during the 2026-12-28 UTC session. This file is session-scoped and does not replace the canonical limitations report.

## Read-only Kalshi connectivity probe

- **Probe:** unsigned `GET https://external-api.demo.kalshi.co/trade-api/v2/exchange/status`
- **Result:** `SSLError` / TLS EOF; the sandbox could not establish a connection to the demo host.
- **Credentials:** `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` were both absent from the local environment. Their values were not read or printed.
- **Direct sandbox actions not taken:** no authenticated balance request, no WebSocket connection, no order, no real-money operation, and no attempt to retrieve GitHub Actions secrets. The separate Actions read-only run below was dispatched through the repository workflow, not by reading local credentials.
- **Impact:** exchange order/position state, current prices, account authentication, fills, fees, and live portfolio performance remain unverified here.
- **Evidence:** [connection_probe__sh-60be4fd6.json](reports/connection_probe__sh-60be4fd6.json)
- **Actions read-only run:** [run 52196579422](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52196579422) completed successfully on this branch. Its step used `savehumanity.arena_d6aa.cli auth-check`, which performs signed GETs only for exchange status and balance. The workflow required both repository secrets to proceed.
- **Evidence limitation:** GitHub's run-log archive request failed with EOF. Job API shows the step succeeded, but the response body was not retrievable here, so the exact balance/authentication response remains unverified. This is **not** treated as proof of authenticated access.
- **Next safe step:** retrieve the run log or rerun only that existing read-only workflow through an owner, then perform a separate read-only orders/positions reconciliation. Do not rerun a trading cycle until the lost-order incident is reconciled.

## Offline audit limits

- The source database is a historical snapshot, not a live market feed. The audit verifies internal consistency only.
- `resting` is not proof of either a fill or no fill. The audit reports unconfirmed evidence and does not auto-close, settle, or reprice anything.
- Past event dates and close times are flagged for official schedule/exchange review; the audit does not infer a final score or outcome.
- Repeated signal rows may be legitimate evaluations. Missing `run_id` is the finding; rows are not deleted as “duplicates.”
- Historical v1 strategy rules are not retrospectively rewritten with v2 rules.
- Realized rankings exclude identifiable synthetic fixtures, but fee treatment and exchange-fill verification remain incomplete. Small samples are not evidence of profitability.
- No cross-category correlation is claimed from the current small, non-independent sample.

## Shared ownership / integration requests

- **Registry:** the full suite has one failure because the shared `file_registry.json` does not yet include the six new isolated code/test files. Registry claim [#207](https://github.com/bendiggity33-byte/SaveHumanity/issues/207) is now closed; the current handoff is draft [PR #230](https://github.com/bendiggity33-byte/SaveHumanity/pull/230) and the central board. Exact current entries are provided as a **proposed, not applied** [registry integration artifact](reports/REGISTRY_INTEGRATION_PROPOSAL__sh-60be4fd6__7fed137c80689de5.json). This session did not edit the shared registry.
- **Coordination hazard:** draft PR #230 automatically triggered the unrelated `arena-11840982` pull-request workflow, which has no path filter and uses read-only demo credentials. Run [52232810610](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52232810610) was cancelled; subsequent run [52232879058](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52232879058) completed successfully, including its read-only auth step (which is `continue-on-error`; the response body was not retrievable). The workflow has `contents: read`, uploads CI artifacts, and contains no commit/push step. PR automation dispatched it; this session did not directly dispatch it. Its owner should add an appropriate path filter before further PRs; no other agent's workflow was edited here.
- **Canonical execution:** suggestions for fill reconciliation, simulation/run persistence, first-freeze timestamps, report segmentation, freshness, and fee-aware PnL are in the generated audit report. They require the designated canonical owners; no shared output was changed here.
- **Live verification:** Issue #209 records the checkpoint and the exact read-only next step. No live claim is marked verified without an official source and a successful check.

## Verification performed

- 16 isolated regression tests pass, including disposable-copy preservation, dead-book/time-field coverage, blank-run attribution, side-aware duplicate grouping, and settlement evidence checks.
- The real snapshot audit completed with the source SHA-256 unchanged before and after the run.
- A byte-for-byte temporary copy under `arena_60be4fd6/` was audited read-only. Its complete result matched the reference report except for the temporary input path; the source and copy hashes were unchanged, and the copy was removed afterward. Evidence: [disposable-copy acceptance](reports/DISPOSABLE_COPY_ACCEPTANCE__sh-60be4fd6__c17d190b5fda4a4b.json).
- A separate read-only SQL/Python verifier did not invoke the analyzer and independently matched 28 report checks covering counts, duplicate groups, staking, simulation gaps, settlement safeguards, tick coverage, rankings, freshness, and source-hash preservation: [independent verification](reports/INDEPENDENT_VERIFICATION__sh-60be4fd6__78a3171bce863f0c.json).
- The 37 REJECT signals with at least eight passing gates were reviewed separately. All 37 have complete ten-gate profiles and a failed hard gate; no gate-decision defect was confirmed. The 25 synthetic rows fail PROVENANCE by design, while the 12 demo market-slate rows fail RISK_LIMITS. The latter's generic detail does not identify the failing risk subcondition, which remains an explicit open question: [REJECT review](reports/REJECT_REVIEW__sh-60be4fd6__2af54e8789c3017d.md).
- Final full-repository suite on `57aa364`: **1 failed, 1,224 passed, 1 skipped, 3 xfailed, 4 xpassed**. The sole failure was the shared registry drift described above; the registry comparison lists exactly the six new code/test paths with their current hashes. With that one registry test deselected: **1,224 passed, 1 skipped, 1 deselected, 3 xfailed, 4 xpassed**. The final tree was also compile-checked and `git diff --check` passed.
