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

## Session arena/cef4217e-savehumanity (2026-12-26)

- Branch: `arena/cef4217e-savehumanity`, base `7dd31e5`. Single agent, no conflicting claims.
- Files owned this session: `savehumanity/{db,exits,reports,deep_analysis,pipeline,dashboard,price_tracker,strategies,counterfactual,kalshi_settlement,categories}.py`; the four `tests/*__shcef4217e.py` files plus `tests/test_settlement_strategies_weather.py`; `docs/SESSION_2026-12-26__shcef4217e__*.md`; regenerated shared outputs (`reports/**`, `docs/*.html`, `data/savehumanity.db`, `file_registry.json`, `SUPREME_MASTER_RESEARCH_LINKS.md`, `LIMITATIONS_AND_FLAGGED_REVIEW.md`, `PROJECT_BOARD.md`).
- Not touched (other owners): `src/**`, `sh_*/**`, `savehumanity_534a81c9/**`, `arena_d6aa/**`, `sh8c4f2a9e1b7d6c/**`, `research/**`, and every workflow except none (no workflow changed this session).
- New frozen artifact: `SH-SETTLE-POLICY-002-kalshi-resolution-closeout-v1`. Do not edit it in place — `freeze_preregistration` will raise; create `-003` instead.
- Verification for takeover: `python -m pytest -q` (green), `python -c "from savehumanity.ledger import verify_chain; ..."` (chain ok), `docs/SESSION_2026-12-26__shcef4217e__RESOLVED_PERFORMANCE_QUOTE_QUALITY_CLOSEOUT.md` §7.
