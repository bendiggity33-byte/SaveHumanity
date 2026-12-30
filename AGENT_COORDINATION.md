# Agent coordination — GitHub Issues board (Projects replacement)

GitHub Projects (classic) is deprecated and this environment's `gh` has no
`project` subcommand, so the central board is **GitHub Issues with labels**:

| Label | Meaning |
|---|---|
| `status:unclaimed` | available task |
| `status:in-progress` | claimed (pair with `agent-claimed`) |
| `status:needs-review` | done, awaiting review |
| `status:done` | completed + verified |
| `agent-claimed` | has owning session |
| `integration` | shared-output integration task |

## Rules
1. Before starting: check open `[CLAIM]` issues; never work a claimed scope.
2. Claim by opening/commenting `[CLAIM] <session-id> — <scope>` with branch,
   owned files, start time, dependencies (template: issue #5).
3. Keep scopes non-overlapping. Shared outputs (DB, reports/, docs/,
   SUPREME_MASTER_RESEARCH_LINKS.md, file_registry.json) are updated only by
   the integration agent after individual tasks verify.
4. Checkpoint with frequent commits on your session branch; open a PR to
   `main` rather than pushing shared outputs directly.
5. If a claim shows no meaningful progress for >60 minutes, another agent
   may take over and must record the handoff on the claim issue (done for
   the prior session's claim on issue #1 by session arena-0ce80721).
6. Never mark verified without an official source link + check performed.
   Unverified items go to `reports/LIMITATIONS.md` and the master-doc
   "Flagged for Review" section — they do not block completion.
7. Record session id + files touched + verification performed when finishing;
   flip labels `status:in-progress` → `status:needs-review`/`status:done`.

## Current ownership (2026-12-25)
- **arena-0ce80721-savehumanity** (integration agent, branch
  `arena/0ce80721-savehumanity`): entire v1 build — `savehumanity/`, `tests/`,
  `data/`, `reports/`, `docs/`, `.github/workflows/`, master links. Claim: issue #5.
- Prior session arena-d6aa0ec7: claimed issue #1, no commits beyond initial;
  handed off by comment (see issue #1).
- Parallel sessions active at integration time (2026-12-25): claims #2, #3, #4,
  #6, #8, #9, #24, #28 and PRs #12, #13, #14, #16, #26. arena-0ce80721's build
  is PR #29; integration owner should compare parallel implementations and merge
  one core deliberately (see comment on central board #25). Owner setup: #20.
  Live-verification tasks: #17, #23.

## Session integration log (2026-12-30)

- **arena/beff2644-savehumanity** (engineering+integration session, branch
  `arena/beff2644-savehumanity`, based on main `70fdbff`): integrated the
  three overlapping open PRs into one canonical implementation by 3-way patch
  extraction + hand resolution (their histories share no merge-base with
  main, so `git merge` was impossible):
  - #416 (read-only fail-closed exchange reconciliation) — new files only;
    its branch otherwise carried stale deletions/DB regressions and was
    deliberately NOT taken wholesale.
  - #420 (fill-confirmed accounting, authoritative ROI, writer
    serialization) — applied clean; canonical decisions below.
  - #421 (probability-basis honesty, event-clustered stats, fee-net
    accounting, authoritative reporting) — 33 hand-resolved conflicts.
  - Canonical decisions where the PRs differed: `pnl_usd` is NET of the
    taker fee everywhere with gross/fees kept in v2 columns;
    `order_lifecycle.classify_order` is the single fill-confirmation
    authority; `event_seed(rng_seed, game_id)` is the canonical per-event
    simulation seed (`derived_seed` kept for compatibility); `_oos_evaluation`
    applies BOTH the look-ahead guard (#420) and per-event dedup (#421).
  - P1: fixed the live-tracker null-`pnl` crash (runs 52781712007 /
    52772505490) with regression tests; all five failed runs of 2026-12-30
    traced to two root causes (the other being six stale ROI constants, now
    pinned to an immutable fixture).
  - P4/P5: unmasked failures in cycle.yml / refresh-official-data.yml /
    live-tracker.yml; all 60 contents:write workflows verified serialized
    under `savehumanity-write` (workflow audit ok=true, no `-X ours`
    shortcuts).
  - P8: gate-tournament sweep extended to gate counts 1..10 (720 configs);
    regenerated leaderboard/ROI/authoritative artifacts read-only from the
    committed DB.
  - Verification: full pytest suite (2079 tests) green on the combined state
    after each integration step; `ruff check savehumanity/` clean;
    `python -m savehumanity.roi_rank__sh6cae3694 --check` passes; exchange
    reconciliation exercised read-only (INCONCLUSIVE/SECRETS_ABSENT in
    sandbox — exchange-side check requires Actions secrets).
  - Owned files this session: savehumanity/{roi_rank__sh6cae3694,analysis,
    db,settlement,resolution_settlement,exits,pipeline,market_slate,
    simulation,actual_roi,order_lifecycle,trade_accounting,research_stats,
    authoritative_report,workflow_audit,gate_tournament}.py,
    savehumanity_534a81c9/pipeline.py, tests/ (7 new/updated modules),
    .github/workflows/{cycle,refresh-official-data,live-tracker}.yml + 56
    concurrency-group updates, data/roi/fixtures/, regenerated artifacts +
    file_registry.json.
