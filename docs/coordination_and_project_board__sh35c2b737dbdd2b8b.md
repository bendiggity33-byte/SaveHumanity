# Central Project Board (GitHub Project mirror)

> `gh project` is unavailable in the agent sandbox (see Limitations #3), so this
> board is the coordination source of truth until a GitHub Project can be
> provisioned with proper scopes. GitHub Issues #20–#23 track the same work.

**Session/agent ID:** `arena/814a7b9c-savehumanity` · **Branch:** `arena/814a7b9c-savehumanity`

## Claim protocol (parallel agents)
1. Read this board + open Issues before starting. Claim a task by appending
   `CLAIMED by <session-id> <date> scope:<paths>` — never work an actively
   claimed task.
2. Keep scopes non-overlapping; shared outputs (dashboard data, audit log,
   finals feed, master links) are written **only by the running pipeline** or
   the integration agent.
3. Claim older than 60 min without a progress commit ⇒ handoff allowed; record it.
4. Finish = commit + board row update with sources/verification + irregularities.

## Board
| Task | Status | Owner | Files touched | Depends on |
|------|--------|-------|---------------|------------|
| Core engine (stats/gates/sims/staking/parlays/ledger) | done | arena/814a7b9c | src/core_stats*, gates*, simulators*, staking*, parlays*, ledger* | — |
| Kalshi demo client + auth check | done (dry-run verified) | arena/814a7b9c | src/kalshi_client*, auth_check* | Issue #210 secrets for live auth |
| Sports data layer (finals/standings/stats/injuries) | done | arena/814a7b9c | src/sports_data* | Issue #21 endpoint pinning |
| Pipeline + reports + dashboard | done | arena/814a7b9c | src/pipeline*, reports* | — |
| Tests (19) + synthetic backtest harness | done | arena/814a7b9c | tests/* | — |
| GitHub Actions (6 workflows) | done, untested remotely | arena/814a7b9c | .github/workflows/* | Issue #210 secrets+Pages |
| Set Kalshi demo secrets; enable Pages | **unclaimed (owner)** | — | repo settings | — |
| Verify ESPN 3-view stats schema in Actions logs | unclaimed | — | src/sports_data* | first refresh run |
| Verify arena-coordinate pins | unclaimed | — | src/core_stats* | — |
| Prune/confirm Kalshi series tickers per category | unclaimed | — | src/pipeline* SERIES | first collect run |
| Live demo execution test ($0.01, small) | blocked by secrets | — | src/kalshi_client* | Issue #20 + auth check pass |
| Weather latency study (needs live series) | unclaimed | — | src/weather* | collect runs accumulating |

## Handoffs / irregularities log
- 2026-12-25 arena/814a7b9c: sandbox egress blocks Kalshi/ESPN in bash; used
  browser-fetch verified seed snapshot; live collection delegated to Actions.
- 2026-12-25 arena/814a7b9c: CLAIM filed as Issue #24; integration note posted
  on central Issue #15. Owner/verification issues #20-#23. Branch PR is the
  handoff artifact for the integration agent (Issue #5) — do not self-merge.
