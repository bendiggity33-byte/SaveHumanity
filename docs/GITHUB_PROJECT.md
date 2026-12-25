# GitHub Coordination — Projects, Claims & Handoffs

Central coordination (maintain a GitHub Project board titled **SaveHumanity Research** at repo level when project permissions allow; see LIMITATIONS L10 — until then this file + Issues are the board).

Columns: `unclaimed | in progress | needs review | done | flagged`. Every task row: task, status, owning agent/session ID, files touched, dependencies, verification source link.

## Parallel-agent protocol
1. Before starting: read this file + open issues; never take a claimed task.
2. Claim by editing your task row (session ID + file scope + timestamp). Scopes must not overlap.
3. Work on your session branch only; frequent commits; PRs for shared outputs.
4. Shared outputs (master DB, dashboard, SUPREME MASTER RESEARCH LINKS) are updated only by the integration agent after verifying links/data.
5. Stale claim (>60 min, no commits) may be taken over with a handoff note.
6. Never mark verified without an official-source link.

## Current board
| Task | Status | Owner (session) | Files | Depends on | Verification |
|---|---|---|---|---|---|
| Core system: sim, gates, ledger, Kalshi demo client, pipeline, reports, dashboard | done (this session) | arena/e9ea5b8e-savehumanity | `src/`, `scripts/`, `tests/`, `docs/` | — | Tests + offline end-to-end run (see report) |
| Live verify in GitHub Actions (auth check, market ingest, ESPN refresh) | in progress | unclaimed | `.github/workflows/` | Repo secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY (demo) | Actions run log link (add when run) |
| Verify Kalshi order endpoint/payload vs current OpenAPI | unclaimed | — | `src/savehumanity/kalshi_client.py`, `config.py` | L3 | docs.kalshi.com OpenAPI |
| Venue-verified arena coordinate table | unclaimed | — | `src/savehumanity/arenas.py` | — | Source links per arena |
| WebSocket tick tracker host | unclaimed (owner issue #39) | — | other pack: tracking.py/live-tracker.yml; this branch: cron tick collector workflow (polling) | L9/#39 | — |
| OOS ablation of rest/travel + weather sd calibration | unclaimed | — | `src/savehumanity/analysis.py` | Accumulated live data | Backtest output |

## Irregularities
- 2026-12-25 sandbox egress blocks Kalshi/ESPN/NBA/NWS (L1); documented, not hidden. Flagged items do not block publication.

| V2 order endpoint migration (legacy 410) | done this session | arena/e9ea5b8e-savehumanity | kalshi_client.py, config.py | — | Official V2 docs (see LIMITATIONS L3) |
| Injury PDF parse+diff, NBA stat pages x3 wiring, multi-league slate, self-review suggestions | done this session | arena/e9ea5b8e-savehumanity | data_feeds.py, pipeline.py, analysis.py, reports.py | pypdf in Actions | Unit tests (12 pass) |
