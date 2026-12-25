# Central Project Coordination — SaveHumanity

This is the coordination surface for parallel agents working on this project.
The authoritative live tracker is the **central GitHub Project** for this
repository; this document is the human-readable mirror and the claim protocol.

## Task Registry

| ID | Task | Status | Owner | Files | Dependencies |
| --- | --- | --- | --- | --- | --- |
| T-01 | Kalshi demo client (Ed25519 REST/WS) | done | session arena/80986f65 | `src/kalshi_client.py` | — |
| T-02 | Data transport + provenance | done | session arena/80986f65 | `src/fetch_transport.py`, `src/sources.py` | — |
| T-03 | Verified source collectors | done | session arena/80986f65 | `src/collectors.py`, `data/raw/` | T-02 |
| T-04 | Dual independent estimators | done | session arena/80986f65 | `src/estimators.py` | — |
| T-05 | Full-game simulator + parlay ρ | done | session arena/80986f65 | `src/simulator.py` | — |
| T-06 | Ten validation gates | done | session arena/80986f65 | `src/gates.py` | — |
| T-07 | Strategy engine + pre-registration | done | session arena/80986f65 | `src/strategy.py` | T-04, T-05, T-06 |
| T-08 | Tamper-evident ledger + SQLite | done | session arena/80986f65 | `src/ledger.py` | — |
| T-09 | Trade executor (seal-before-bet, dedupe) | done | session arena/80986f65 | `src/executor.py` | T-08 |
| T-10 | Trade analysis & strategy research report | done | session arena/80986f65 | `src/reporting.py` | T-08 |
| T-11 | Dashboard (projection vs bet) | done | session arena/80986f65 | `src/dashboard.py` | T-08, T-10 |
| T-12 | End-to-end pipeline | done | session arena/80986f65 | `src/pipeline.py` | T-01–T-11 |
| T-13 | Unique file identifiers | done | session arena/80986f65 | `src/unique_names.py`, `tools/rename_unique.py` | — |
| T-14 | GitHub Actions workflow + Pages | done | session arena/80986f65 | `workflows/research-pipeline.yml` | T-01, T-12 |
| T-15 | Master research links index | done | session arena/80986f65 | `README.md` | all |
| T-16 | Tests | done | session arena/80986f65 | `tests/test_system.py` | all |

## Claim Protocol

1. Before starting, review this registry and the live GitHub Project.
2. Claim a task by recording the **session ID** and **file scope** in the
   `Owner` column (or the GitHub Project) before beginning.
3. Keep scopes non-overlapping. Never start a task another agent has claimed.
4. If a task requires changing a resource owned by another agent, log the
   request here instead of modifying it.
5. If an agent crashes or its claim is >60 minutes old with no meaningful
   progress, another agent may take over and record the handoff here.
6. Shared outputs (master DB, dashboard, master index) are updated only by the
   designated integration agent after individual tasks complete; that agent
   verifies combined data and confirms all links work.

## Status Values

`unclaimed` · `in progress` · `done` · `needs review`

## Verification Rule

Never mark anything verified without checking it against an official source and
providing that source link. Provenance for every data point is recorded in
`src/sources.py`.
