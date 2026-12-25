# LIMITATIONS & CONNECTED-TOOL REVIEW LOG

_Generated 2026-12-25 23:48:10Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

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
| 9 | kalshi | live auth failed: HTTP 429 GET /portfolio/balance: {"error":{"code":"too_many_requests","message":"too many requests"}} | market ingest skipped; sports ingest continues | verify secrets; demo hosts reachable only from Actions egress | open |
| 10 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 11 | sports_data | official NBA ingest failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 12 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 13 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 14 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 15 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 16 | sports_data | partial official ingest errors: ['nba_stats_traditional: The read operation timed out', 'nba_stats_opponent: The read operation timed out', 'nba_stats_advanced: The read operation timed out', 'player stats: The read operation timed out', 'team abbreviations: no TEAM_ABBREVIATION values in official payloads; Kalshi ticker linker will fall back to title matching only', 'scoreboard 2026-12-25: The read operation timed out', 'scoreboard 2026-12-24: The read operation timed out'] | affected feeds stale this cycle; parsed rows still provenance-valid | check stats.nba.com endpoint responses in Actions logs | open |

## Standing known limits (documented at build time)
- Sandbox egress allowlist blocks kalshi.com + official sports hosts (TLS reset observed 2026-12-25): live calls run in GitHub Actions; pipeline degrades gracefully offline.
- `gh` CLI in this environment has no `project` subcommand and Projects-classic GraphQL is deprecated: GitHub Issues + labels are the coordination board (see AGENT_COORDINATION.md).
- GitHub secrets cannot be listed with the sandbox token (403 Resource not accessible by integration): KALSHI_KEY_ID/KALSHI_PRIVATE_KEY presence is verified by the auth-check workflow result, not from here.
- GitHub Pages/Actions cron cannot poll per-second 24/7: price-time series is per-run ticks in Actions + optional long-running WS recorder job (see workflows).
- Pythagorean exponents, margin SDs, fatigue coefficients, fee_rate=7% are documented calibration inputs flagged VERIFY — re-estimate from official fills/finals before trusting live edges.
- Arena coordinates are city-center PROVISIONAL (verify) values pending a sourced arena table.
- Kalshi fee schedule and prop-market availability change over time; verify against current Kalshi docs before live placement.
- v2 exit thresholds ($0.10 stop, $0.30 take-profit, 50% hard stop) are pre-registered assumptions, not yet calibrated on live closes (zero live closes to date): calibrate from exit_evaluation ledger history before treating them as fitted.
- Official NBA parsers are unit-tested on faithful resultSets fixtures; the first live Actions payload may expose header drift (stats.nba.com changes shapes without notice) — parser failures degrade to seed-provenance=False, never to silent wrong data.
- Player season_sd and last-10 prop hit counts are unavailable from season aggregates: simulator falls back to sqrt(mean) SD and the 9-of-10 parlay builder needs a game-log feed that does not exist yet.
- scoreboardV2 team names resolved via TEAM_ID map built from the same run's team-stats pages; if that map misses an expansion/relocated team, the game row stores the numeric ID and simulation skips it (logged), rather than guessing a name.
- Thirty workflows accumulated from parallel sessions (many overlapping crons committing to the same branch). The canonical savehumanity cycle is .github/workflows/h<hash>__savehumanity_live_cycle.yml; owner consolidation of the rest is flagged here and in Issue #43, not performed unilaterally.
- Strategy IDs v1 (SH-STRAT-00x without -v2) remain frozen in preregistrations/ledger as history; reports may show both v1 and v2 signals across the transition. Never edit a frozen spec in place — version the ID.
