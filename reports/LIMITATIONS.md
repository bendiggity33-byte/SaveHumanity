# LIMITATIONS & CONNECTED-TOOL REVIEW LOG

_Generated 2026-12-25 23:24:27Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Manual-review section: every connector/tool limit encountered, its impact, the workaround in place, and status. Items here do NOT block research — work continues around them.
| ID | Area | Issue | Impact | Workaround | Status |
|---|---|---|---|---|---|
| 1 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |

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

## Session arena/e2f2e383 — 2026-12-25 (verification pass)

Verified in this sandbox (UTC 2026-12-25):

- **Test suite:** `pytest tests/` run in a venv (`pip install pytest pyyaml cryptography`). One test failed before this session: `test_file_registry_parses_is_relative_and_current` because `file_registry.json` was stale versus the tree. Fixed by regenerating with `write_registry(Path('.'))` as the test docstring prescribes. Now passing.
- **GitHub API / `gh`:** authenticated and working. Recent Actions runs show `arena-11840982 read-only demo auth` = success.
- **CI failure, not reproduced locally:** the Actions run named `CI — tests (no Kalshi/secrets needed)` concluded failure, and its log could not be downloaded (`gh run view --log-failed` returned an EOF error from the results receiver). Needs manual review of that run's log in the Actions UI.
- **Kalshi demo API** (`external-api.demo.kalshi.co`, `demo-api.kalshi.co`): **unreachable from this sandbox** (TLS `SSL_ERROR_SYSCALL`). Sandbox egress is limited to github.com, api.github.com, codeload.github.com, registry.npmjs.org, pypi.org, and files.pythonhosted.org. Consequence: no live demo orders, price ticks, or auth checks can run from this session. These must run in GitHub Actions, which has the `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets.
- **NBA stats (`stats.nba.com`):** also unreachable from the sandbox. Official stats collection must run from Actions, not here.
- **Secrets:** this session cannot read Actions secret values and does not attempt to. Secret presence is confirmed only by a successful Actions auth-check run.

Open items carried forward (not resolved this session):

1. No new demo trades were placed in this session. A trade requires Kalshi reachability, which this sandbox does not have.
2. Dozens of duplicate workflow files from parallel sessions remain under `.github/workflows/`. Consolidation needs the repo owner (see the earlier entry in this file).
3. The `CI — tests` failure above needs a log review.
