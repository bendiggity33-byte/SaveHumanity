# Kalshi GitHub 4.0 checkpoint — sh5424acfa

**Owner:** `arena/5424acfa-savehumanity` · **Base:** `0138910` · **Date:** 2026-12-29 UTC · **Coordination:** [#295](https://github.com/bendiggity33-byte/SaveHumanity/issues/295).

## Implemented

- Canonical REST sampling now writes only genuinely two-sided, unexpired quotes received on the successful current poll, stamped at completion of the poll. A failed poll or a partially returned universe cannot refresh stale rows, and duplicate attempts are reported separately from actual inserts. The live path records the quote before strategy emission; the database remains a change-point archive. Legacy rows are preserved, not rewritten. The canonical live exit evaluator now also holds if authentication failed or the target ticker lacks a fresh open two-sided book. A live exit cannot fall through to a local-only simulated close.
- Frozen [prospective protocol](strategies_prereg/PREREG_prospective_replay__sh5424acfa.json) compares 22 combinations (0–10 recorded passes × 2 after-fee EV floors), with one fixed primary comparison. It archives at most one prediction per exchange event, rejects books without a matching canonical poll receipt, and withholds prospective holdout scoring until February 16. It buys no contracts. Fees and fills are modeled; P/L, ROI, calibration and settled drawdown remain separate from demo account results.
- [Public demo probe](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52434684140) yielded **11 verified binary finals**, including both legs for several events. Source URL, exact ticker, retrieval/settlement times and raw-response digest are retained in [the checkpoint](data/prospective_replay__sh5424acfa.json) and used by [Trade Analysis](reports/TRADE_ANALYSIS_PROSPECTIVE__sh5424acfa.md). These are retrospective diagnostics, not 11 independent trades or 11 prospective events. No account or order endpoint was called.
- The base already contained 600 demo market finals but zero direct joins to signals. Targeted probes reached six historical events from the canonical signal universe despite the output cap on broad settled listings. The listed close and final close differed for all 11 returned tickers (about 45 hours). The evaluator requires capture and signal to precede **both** clocks rather than treating these routine revisions as errors. This does not verify the time of tip-off.

## SUGGESTIONS & IMPROVEMENTS

| Change | Status / evidence |
|---|---|
| Fix fresh-versus-cached tick accounting | Implemented and regression-tested with failed, partial, unchanged and expired polls. |
| Separate outcome evidence from trade settlement | Implemented as a public GET-only research sidecar; no canonical order or settlement state writes. |
| Compare against prices observed before a signal | Implemented with time-bound, receipt-matched books. Historical coverage audit explains why a resolved ticker alone cannot establish ROI. |
| Compare model estimators independently and analyze entry/exit variants | Next: archive independent estimator values and verified kickoff time per leg at signal creation; preregister a separate study rather than changing the current holdout. |
| Measure actual demo ROI | Pending confirmed account fills, quantities, fees and exits; a public market final is insufficient. No trade should be counted from a resting order. |

## FLAGGED FOR REVIEW

- [#294](https://github.com/bendiggity33-byte/SaveHumanity/issues/294) owns canonical HTTP 410 routing, historical collector compatibility, and read-only authentication. The isolated public probe reached the new demo read origin without keys; it is not an authentication test. No change to account authentication or WebSockets on this branch. An accepted exit order still needs separate fill reconciliation before its P/L is trustworthy.
- The scheduled research workflow will only run after it reaches the default branch; the session branch ran via an explicit push trigger. This branch's SQLite source is a snapshot, not an independently refreshed production feed. Research has no prospectively scored events yet. Legacy sports and non-sports coverage, official final and player-data gaps, trade reconciliation, and durable long-run data retention remain separate work.
- GitHub Projects GraphQL listed no existing repository/user project. Creating Projects v2 returned `FORBIDDEN` / `Resource not accessible by integration`. [Issue #295](https://github.com/bendiggity33-byte/SaveHumanity/issues/295) is the coordination fallback (owner, dependencies, files and run links). No additional connector credentials requested.
- The hosted run log download endpoint was not reachable from this sandbox. CI now reports failed test IDs in check annotations; this exposed a pre-existing seed-fallback test that contacted real ESPN from Actions. The test now stubs the independent ESPN, injury and weather calls explicitly.

## Resume

1. Check [#294](https://github.com/bendiggity33-byte/SaveHumanity/issues/294) for routing and auth status before running canonical collectors. Do not enable demo trading or inferred settlement to populate research metrics.
2. `python -m savehumanity.prospective_replay__sh5424acfa` is offline by default. `--public-probe-limit 60` enables only exact-ticker public GETs from the demo read host; use Actions egress. Review the report before drawing ROI conclusions.
3. Verify that future main snapshots actually show new archived prediction IDs and fresh poll receipts. If no new rows appear, inspect provenance, source availability, capture age and event clocks before modifying gates. Never rerun an edited protocol under the same experiment ID.
