# Change Log — arena-11840982

## 2026-12-25 — isolated research foundation

### Added

- Standard-library research core with two estimators, measured home-rate prior, team luck z-scores, full-game Monte Carlo simulation, and current/career player-prop simulation.
- Exactly ten validation gates with a configurable 75% threshold and mandatory provenance, positive value, risk, out-of-sample, and freshness gates.
- Detailed accept/reject assessments with entry/exit reasoning fields, expected value, expected ROI, signal strength, concerns, and one-unit paper/demo sizing.
- Hash-chained JSONL audit ledger, pre-registration store, verified official-result store, injury PDF storage/diff support, time/price analysis, parlay rho pricing, and market-anchored priors.
- Read-only Kalshi DEMO Ed25519 client with strict demo-host validation and GET-only requests.
- Walk-forward backtesting, 9-of-10 parlay screening, schedule rest/travel features, weather-revision analysis, and audit-only duplicate guards.
- Synthetic fixture, detailed Markdown trade report, separate Projection/Bet HTML dashboard, run manifest, and frozen synthetic pre-registration.
- Unique Windows-safe filenames and a scoped ignore file for Python bytecode.
- Isolated GitHub Actions workflow for read-only demo authentication and synthetic regression/artifact generation.
- Branch-local limitations, change log, and master research links index.

### Verification

- `python3 arena_11840982/test_research_core__48ba7c959804.py`: 19 tests passed.
- `python3 arena_11840982/test_research_features__7542b90c4814.py`: 6 tests passed (25 total).
- `python3 arena_11840982/research_cli__c6d2f1480360.py demo`: completed with 2 synthetic assessments, 0 eligible candidates, 0 orders, and a valid ledger.
- Ed25519 pre-sign text and base64 encoding tested with an injected signer; no live signature was claimed.
- Ledger tamper detection, official-final settlement rules, pre-registration freezing, and PDF non-overwrite behavior tested.
- Final-head Actions run [#51849487353](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51849487353): both jobs completed at the workflow level and synthetic regression passed. Kalshi auth emitted an error annotation and remains unverified; see the limitations register.

### Flagged / not completed

- No Kalshi credentials or reachable Kalshi connection in the local sandbox; no authenticated demo response verified.
- No official sports/weather/injury data collected; synthetic data must be replaced only through provenance-gated official connectors.
- No WebSocket connection, order execution, duplicate-order prevention, live settlement, or portfolio tracking verified.
- Shared root dashboard and master links remain for the integration agent; see Issue #6 and Issue #5.

### Next review suggestions

1. Add official, timestamped schedule/result/injury/weather connectors with provenance gates.
2. Backtest both estimators and the heuristic player adjustment out of sample before enabling any candidate.
3. Add a separately reviewed demo-only order adapter if execution is desired; keep it disabled by default and verify every response.
4. Reconcile this isolated scope with the integration agent before publishing a shared dashboard or root master index.
