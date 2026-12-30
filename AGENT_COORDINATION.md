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

## Session arena/e20c04a8 (2026-12-30) — statuses

- **PR #420 integration** (fill-confirmed accounting / authoritative ROI /
  writer serialization): DONE, integrated on `arena/e20c04a8-savehumanity`.
- **PR #421 integration** (probability basis / clustered stats / fee-net):
  DONE, integrated; canonical storage = net `pnl_usd` + gross/fee columns
  (see merge commit `d89eeb3b` for the composition record).
- **PR #416 integration** (read-only exchange reconciliation): DONE,
  additive; remote proof still needs an owner run with demo credentials.
- **Live-tracker null-pnl crash + empty TRACKED_TICKERS**: DONE (code +
  workflow guard + regression tests).
- **ROI fixture separation**: DONE (frozen snapshot
  `tests/fixtures/roi_snapshot__she20c04a8/` + structural production tests).
- **Position safety**: DONE (fail-closed `position_block_reason`,
  serialized ledger appends, threaded race tests).
- **Simulation persistence** (seeds + MC diagnostics, pipeline + market
  slate): DONE.
- **Workflow failure visibility** (no push||true, scoped adds, sh76c
  derived-artifact gate): DONE. Duplicate poller consolidation: OPEN
  (watchlist in `reports/WORKFLOW_AUDIT__she20c04a8.md`).
- **Legacy module migration** (`savehumanity_534a81c9`, `src/savehumanity_ea3c7a92`
  official-data lane): OPEN — retained deliberately, migration path in
  the workflow audit; do not swap unverified.
- **Gate-threshold controlled study**: DONE, negative result published
  (`reports/GATE_THRESHOLD_STUDY__she20c04a8.md`); no threshold promoted.
- **Verified-data coverage**: OPEN (see
  `reports/DATA_COVERAGE_AUDIT__she20c04a8.md`); sandbox egress blocked,
  collection continues via scheduled workflows only.
