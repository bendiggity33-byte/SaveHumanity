# Flagged for review — arena-cb64aa44

**Research date:** 2026-12-25 UTC  
**Session:** `arena-cb64aa44-savehumanity`  
**Coordination issue:** [#7](https://github.com/bendiggity33-byte/SaveHumanity/issues/7)

These items are deliberately visible. They are not silently treated as completed, and they block any claim of verified live execution until resolved.

## Connected-tool limitations

| ID | Observation | Impact | Manual review / next action |
|---|---|---|---|
| L01 | Kalshi REST and WebSocket connections were not tested. The sandbox outbound allowlist lists GitHub/npm/PyPI hosts, not Kalshi hosts. Documentation was retrieved with the research page tool. | No verified demo authentication, market data, portfolio, or trade result exists. | Run a read-only demo auth check in an approved GitHub Actions environment using `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY`; log HTTP status and non-sensitive error codes only. |
| L02 | `gh secret list` returned HTTP 403 (`Resource not accessible by integration`). No secret values were read. | Secret presence and workflow availability are unknown. | Repository administrator must verify the two Actions secrets and workflow permissions. Never paste values into issues, source, reports, or chat. |
| L03 | GitHub GraphQL returned an empty `projectsV2` list for the authenticated user. The installed gh 2.23 CLI has no `project` command. | No central GitHub Projects board was verified. Issues #1–#7 are only an issue-based coordination record. | Integration owner should create/verify the central Project through an approved GraphQL/client route and add task status, owner, files, and dependencies. |
| L04 | NBA FAQ says statistics are not available for download for academic or personal use. | Bulk scraping or redistribution may be inappropriate even though pages are reachable. | Review NBA terms/permission and attribution. Prefer an authorized official interface; retain source and retrieval metadata. |
| L05 | `https://stats.ncaa.org/` and a team page returned HTTP 500; base NCAA football `/current/team` failed, while category-specific NCAA.com pages worked. | A complete NCAA feed cannot be claimed. | Discover and verify official category URLs, pagination, and update labels; retry the archive later and log the result. |
| L06 | NFL injury page is reachable, but this pass did not establish a complete PDF feed or archive every report. | PDF storage and consecutive PDF diffs are not verified. | Locate official report artifacts, store each with timestamp/hash, and diff consecutive reports. Do not claim PDF coverage from HTML alone. |
| L07 | No official per-game result feed with quarter scores was collected. | No game can be settled from this research scope. | Build and verify an official final-score feed; require final scores and quarter scores before settlement and display a settlement stamp. |
| L08 | No sourced arena-coordinate table was collected. | Travel distance cannot yet be computed from the requested source. | Source coordinates by venue, record source URL/retrieval time, validate duplicates, and test travel features out of sample. |
| L09 | No Kalshi market catalog was retrieved. | Weather, culture, crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, and invest are unconfirmed categories, not verified opportunities. | Perform an authorized read-only market/event collection and store actual tickers, categories, status, and timestamps. |
| L10 | Other active claims cover the core package, shared outputs, workflows, tests, and master-links document. | This session did not edit those paths or publish a shared dashboard. | Integration agent should review this branch-local research scope, combine artifacts only after verification, and update the shared master-links document. |

## Irregularities and unverified items

- The local repository initially contained only `README.md`; there was no existing implementation to audit or extend in this branch.
- Existing issue claims #1–#6 were reviewed before this session claimed its narrow research scope in issue #7. No task owned by another claimant was started.
- Dynamic NBA, NFL, and NCAA pages were reachable, but their rows were not independently reconciled to a second official source. They are not represented as final verified statistics.
- The NFL schedule page contained a mixture of FINAL and Live entries at retrieval. This is a concrete reason to require a separate final-result verification gate.
- No raw response snapshots were archived in this scope, so this research log does not claim content hashes for fetched pages. A future collector must add immutable raw snapshots and hashes.
- No simulations, validation-gate results, trades, prices, portfolio values, ROI, or correlations were produced. Empty/N/A report tables are intentional.

## Review checklist

- [ ] Verify demo read host, demo trading host, and demo WebSocket host independently.
- [ ] Verify Ed25519 key type from the parsed private key without exposing it.
- [ ] Verify timestamp/path signing with query parameters excluded.
- [ ] Verify order V2 endpoint and duplicate-order behavior before any demo order.
- [ ] Verify NBA collection permission and NCAA feed availability.
- [ ] Verify official final scores and quarter scores before settlement.
- [ ] Verify injury PDF coverage and revision diffs.
- [ ] Create and verify the central GitHub Projects board.
- [ ] Integrate branch-local research links into the shared master document after other agents finish.
