# LIMITATIONS & CONNECTED-TOOL REVIEW LOG

_Generated 2026-12-25 21:41:38Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Manual-review section: every connector/tool limit encountered, its impact, the workaround in place, and status. Items here do NOT block research — work continues around them.
| ID | Area | Issue | Impact | Workaround | Status |
|---|---|---|---|---|---|
| 1 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 2 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 3 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 4 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 5 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 6 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 7 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 8 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |

## Standing known limits (documented at build time)
- Sandbox egress allowlist blocks kalshi.com + official sports hosts (TLS reset observed 2026-12-25): live calls run in GitHub Actions; pipeline degrades gracefully offline.
- `gh` CLI in this environment has no `project` subcommand and Projects-classic GraphQL is deprecated: GitHub Issues + labels are the coordination board (see AGENT_COORDINATION.md).
- GitHub secrets cannot be listed with the sandbox token (403 Resource not accessible by integration): KALSHI_KEY_ID/KALSHI_PRIVATE_KEY presence is verified by the auth-check workflow result, not from here.
- GitHub Pages/Actions cron cannot poll per-second 24/7: price-time series is per-run ticks in Actions + optional long-running WS recorder job (see workflows).
- Pythagorean exponents, margin SDs, fatigue coefficients, fee_rate=7% are documented calibration inputs flagged VERIFY — re-estimate from official fills/finals before trusting live edges.
- Arena coordinates are city-center PROVISIONAL (verify) values pending a sourced arena table.
- Kalshi fee schedule and prop-market availability change over time; verify against current Kalshi docs before live placement.
