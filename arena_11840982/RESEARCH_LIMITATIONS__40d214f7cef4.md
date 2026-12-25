# Limitations and Flagged for Review — arena-11840982

Last reviewed: 2026-12-25 UTC
Session: `arena-11840982-savehumanity`
Coordination: [Issue #6](https://github.com/bendiggity33-byte/SaveHumanity/issues/6)

## Connected-tool limitations

| Area | Observed state | Impact | Review action |
|---|---|---|---|
| GitHub authentication | `gh auth status` succeeded as the configured repository user | Local GitHub read operations work | Reconnect GitHub in Arena if authentication later fails |
| GitHub repository | Public repository `bendiggity33-byte/SaveHumanity` was initially empty except for a one-line README | No pre-existing implementation or verified data was available | Integration agent should reconcile parallel branches |
| GitHub Projects | This `gh` installation reports `unknown command "project"`; the repository Projects API returned 404 | No central Projects board could be created through this CLI | Issues #1–#6 are the coordination board; manually review whether a Projects board is desired |
| Task ownership | Issues #1–#5 contain overlapping whole-repository claims | Unscoped edits could conflict with other agents | This session claims only `arena_11840982/` and its uniquely named workflow in Issue #6 |
| Actions secrets | `gh secret list` returned HTTP 403; local `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` are absent | No local authenticated demo request can be made | Repository owner/integration agent must verify that the two Actions secrets exist and have demo-only scope |
| Kalshi network | Outbound sandbox access is restricted to approved hosts; Kalshi endpoints were not reached | No live/demo API response, portfolio, market price, or order has been verified | Run the isolated read-only workflow in Actions; do not infer success from a skipped check |
| Kalshi WebSocket | URL validation and handshake-header construction exist, but no socket/FIX flow was tested | 24/7 WebSocket tracking is not operational | Manual review and a separate read-only demo integration test are required |
| Official sports sources | NBA/NFL/NCAA schedules, standings, stats, injuries, and official finals were not reachable or supplied | No real player props, current-season statistics, or verified game results were collected | Add provenance-gated official connectors before replacing synthetic fixtures |
| Weather/news | No verified weather forecast, revision, actual-condition, or news dataset was collected | Weather-driven price relationships remain a research question | Collect timestamped forecast revisions and actual observations with source links |
| GitHub Pages | No shared Pages site was deployed by this isolated scope | The generated dashboard is available as a file/CI artifact, not claimed as a published Pages site | Integration agent should deploy only after reconciling shared outputs |

## Research limitations

- The included fixture is synthetic and non-official. Its teams, scores, player statistics, markets, and backtest values are test data only.
- The generated report contains **zero eligible candidates and zero orders**. It demonstrates rejection reasoning, not a profitable strategy.
- The normal-margin estimator, independent score draws, tie-break, and player adjustment are simplifying assumptions. They require out-of-sample calibration.
- The current/career player inputs are combined with fixed weights; this is a declared modeling choice, not an official statistic.
- One-unit sizing is a research policy, not a claim of optimal risk sizing. Costs, slippage, fees, correlation, and portfolio-level risk still need measurement.
- Expected ROI in an assessment is model-based expected value relative to contract cost, not realized ROI. Realized ROI requires settled official outcomes.
- Parlay rho adjustment is an approximation. It must not be interpreted as a measured joint probability without out-of-sample estimation.
- Time/price correlation does not establish causation. A news URL, when supplied, still requires independent verification.
- Hash chaining is tamper-evident, not tamper-proof. Preserve and independently verify the ledger head.
- No injury PDF, official schedule, standings, team-stat page, or final-score feed has been verified in this session.
- No real-money or demo trade was placed. No entry/exit execution, duplicate-order prevention, or live portfolio tracking has been verified.

## Resolved issues and changes

- Overlapping agent claims were avoided by claiming an isolated directory and workflow through Issue #6.
- Ed25519 signing was checked against Kalshi's public documentation: millisecond timestamp, base64 signature, and path without query parameters.
- A test exposed that a synthetic backtest could fail one gate yet still pass the numerical ratio. G07 is now mandatory.
- Target-team versus market-YES-team probability mapping was corrected for away-team events.
- Simulation provenance and simulation/model disagreement are now included in G01 and G03.
- Repeat pre-registration returns the original frozen envelope; injury PDFs use content-specific names to prevent overwrites.
- All 25 standard-library tests and the synthetic end-to-end demo passed locally.
- Missing/invalid prices and empty histories now fail mandatory gates; positive expected value is mandatory.
- Injury PDF names preserve the `.pdf` extension and include content/retrieval identity to prevent overwrites.

## CI verification and authentication warning

- Final-head PR #42 Actions run [#51849487353](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51849487353) completed both jobs at the workflow level; the synthetic regression job passed.
- The Kalshi auth step emitted an error annotation stating that demo auth did not verify. A green workflow/check result means the workflow executed and handled the failure; it does **not** mean Kalshi authenticated.
- The run produced sanitized `arena-11840982-auth-status` and synthetic-research artifacts plus a job-summary JSON. This sandbox could not download the Azure-hosted log/artifact archives, so the exact remote auth error remains flagged for manual review.

## Sources for manual review

- [Kalshi API Keys documentation](https://docs.kalshi.com/getting_started/api_keys)
- [Kalshi authenticated requests quick start](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests)
- [Coordination Issue #6](https://github.com/bendiggity33-byte/SaveHumanity/issues/6)
- [Integration claim Issue #5](https://github.com/bendiggity33-byte/SaveHumanity/issues/5)

Flagged items do not block the synthetic research deliverable, but they block any claim of live verification, official data collection, or trade execution.
