# file-uid: 571fd4d40a6f4e69 (over content excluding this line; see FILE_IDENTIFIERS.json)
# GitHub coordination — claims, board, handoff

GitHub is the central repository. Coordination uses **Issues as the board**
(the `gh` CLI in this environment has no Project command and the classic
Projects API is deprecated — see Limitations L13). A GitHub Project board
can mirror these issues 1:1 when the owner enables Projects v2.

## Claim register

| Session | Branch | Claim | Started (UTC) | Status |
|---|---|---|---|---|
| `arena-d6aa0ec7-savehumanity` | `arena/d6aa0ec7-savehumanity` | Issue #1 — entire repo initial build | 2026-12-25T21:06:23Z | Claimed first (timestamps equal within the minute) |
| `arena-681a0b3d-savehumanity` | `arena/681a0b3d-savehumanity` | Issue #3 — core system build (parallel branch) | 2026-12-25 | In progress; this branch only |

## Rules in force
- Review claims before starting; never work a task another session claimed **on the same branch/files**.
- This session touches only `arena/681a0b3d-savehumanity`. The other session's branch is untouched.
- **Integration agent required:** diff the two branches, pick/merge the canonical implementation per subsystem, verify combined data + all links, then update `SUPREME_MASTER_RESEARCH_LINKS.md`. Neither branch is canonical until that happens.
- Handoff: if a claim shows no meaningful progress for >60 minutes, another agent may take over and must record the handoff on the claim issue.
- Shared outputs (master links doc, dashboard, ledger) are updated only on this branch by this session, and by the integration agent after reconciliation.

## Task board (mirrors Issues)

| Task | Status | Owner session | Files | Depends on |
|---|---|---|---|---|
| Core system build (estimators, sim, gates, sizing, ledger, journal, Kalshi demo client, tracker, reports, dashboard) | Done (this branch, tests green) | arena-681a0b3d | `savehumanity/`, `tests/`, `data/`, `site/`, `reports/` | — |
| Add Kalshi demo secrets `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` | **Needs owner** | repo owner | GitHub Settings → Secrets (no file changes) | Kalshi demo account |
| Live slate enrichment (official team stats ×3 + injury diffs → ratings) | Unclaimed | — | `savehumanity/pipeline.py`, `sports_data.py`, workflows | Secrets not required; Actions egress |
| Reconcile parallel branches #1/#3 | Unclaimed | integration agent | all | Both branches pushed |
| Enable GitHub Pages (source: GitHub Actions) | Needs owner | repo owner | `site/` (built) | `pages.yml` |
| WS long-lived consumer for 24/7 ticks | Unclaimed | — | `tracker.py`, host config | Dedicated host |

Session IDs are the `arena-XXXXXXXX-savehumanity` slugs recorded on each claim issue.
