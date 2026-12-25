# Project Board & Parallel-Agent Coordination (SH2)

Central board of record (GitHub Issues mirror this file; a GitHub Project
could not be created from this sandbox — see Limitations L5).

## Parallel-agent protocol
1. Before starting, read this board; claim a task by appending your session
   id + file scope + timestamp below. Never take a claimed task.
2. Keep scopes non-overlapping. Shared outputs (`data/latest_state*`,
   `docs/index.html`, `SUPREME_MASTER_RESEARCH_LINKS.md`, ledger) are written
   ONLY by the integration owner after tasks complete and links verify.
3. Frequent commits on your branch; PRs into `main`. Record sources +
   verification for anything marked done — no unverified "verified" claims.
4. A claim with no commit/progress for >60 min may be taken over; record the
   handoff here with both session ids.
5. Unique SH2 file names (`<slug>_sh2<sha256-16>`) prevent collisions between
   parallel projects; platform-mandated names (workflows, docs/index.html,
   README.md) are the only shared-name exceptions.

## Task register
| ID | Task | Status | Owner (session) | Files touched | Depends on |
|---|---|---|---|---|---|
| T1 | Core engine: gates/sizing/estimators/simulation/ledger | done | arena/37e08203-savehumanity | src/core_* | — |
| T2 | Kalshi demo client + Ed25519 auth check workflow | done (CI verification pending secrets, L2) | arena/37e08203-savehumanity | src/core_kalshi_client*, workflows/kalshi-auth-check.yml | owner adds secrets |
| T3 | 24/7 cycle + daily settle + Pages workflows | done (activates on merge to main, L3) | arena/37e08203-savehumanity | .github/workflows/* | T2 |
| T4 | Prop-log collector (official game logs → daily 9-of-10 parlay) | unclaimed | — | data/player_game_logs.json producer, src/core_props* | live egress |
| T5 | GitHub Project creation + link into master links | needs-review | — | this file, SUPREME_MASTER_RESEARCH_LINKS.md | current gh / web UI (L5) |
| T6 | First live demo trade + settlement verification in CI | unclaimed | — | data/*, reports/* | T2, T3 |
| T7 | Weather ticker→city metadata expansion | unclaimed | — | src/core_engine* (CITY_COORDS) | Kalshi series metadata |
| T8 | WS reconnect/backoff hardening | unclaimed | — | src/core_kalshi_client* | T6 |

## Claims log
- 2026-12-25 · session `arena/37e08203-savehumanity` · claimed T1–T3 (full build) · branch `arena/37e08203-savehumanity`.
