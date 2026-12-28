# SUPREME MASTER RESEARCH LINKS — session arena/b2def78a (2026-12-28)

Session focus: **unblock the consolidated canonical cycle** (it had failed 12+
scheduled runs at its unit-test step since 2026-12-27T17:13Z, skipping
auth-check, collect, and live refresh) + post-fix verification and closures.

## Claim

- Claim #207 (this session): <https://github.com/bendiggity33-byte/SaveHumanity/issues/207>

## Pull requests (all merged)

- PR #210 — registry heal (1,919 files), robust data-count tests (concurrent
  owner fix landed in parallel), hourly :23 always-heal cron on the
  sh-38396c98 monitor workflow: <https://github.com/bendiggity33-byte/SaveHumanity/pull/210>
- PR #215 — emergency fix: conflict markers accidentally committed in the
  #210 merge broke main's suite at collection; resolved to the owners'
  concurrent version: <https://github.com/bendiggity33-byte/SaveHumanity/pull/215>
- PR #220 — h9c4e registry-drift check scoped to code paths (aligned with the
  4590afe6 policy the parallel agent adopted), registry healed to 1,934 files:
  <https://github.com/bendiggity33-byte/SaveHumanity/pull/220>

## Root causes found and fixed (claim #207)

1. **Registry drift**: evidence-committing workflows (injury archive, live
   tracker, new packs) commit without rebuilding `file_registry.json`; the
   daily-only heal left main red for up to 24h. Fix: hourly :23 always-heal
   cron (my workflow) + h9c4e scoped to code paths so 15-min bot rewrites of
   registered data files no longer flap the suite red.
2. **Frozen data-count assertions** in completed packs: slate 27→17 after
   market delisting (sh_5d218550 ×2), settled trades 1→12 as the pipeline
   settled picks (sh_e7bad6cb). Fixed by both sides concurrently; merged
   version keeps the owners' assertions.

## Verified outcomes

- Main suite green: **1255 passed / 1 skipped / 3 xfailed / 4 xpassed**.
- Consolidated canonical cycle (sh76c8e7e5) green again from its 00:39:58Z
  run onward: <https://github.com/bendiggity33-byte/SaveHumanity/actions/workflows/4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml>
- Hourly heal workflow (mine, lineage sh_38396c98):
  <https://github.com/bendiggity33-byte/SaveHumanity/actions/workflows/sh-38396c98-tierb-monitor__b2dd9b4698d7.yml>

## Issues closed / commented by this session

- #188 (dashboard seed-row repetition) — closed as verified fixed (live site
  shows each game once; sh6e70c39b lineage's dedupe regression test landed).
- #103, #135 — takeover/handoff notes recorded (their packs' stale tests
  were fixed concurrently; merged version keeps their assertions).
- #182 — status update: unit-test blocker fixed; lost resting order
  (sh-0c8d3a19922adc76afda8497) still unpersisted — canonical owner action
  before any live re-dispatch.

## Red herrings investigated and documented (no defect)

- "Missing pytest summary line": `pytest.ini addopts = -q` + explicit CLI `-q`
  = `-qq`, which suppresses the final count line. Use a single -q.
- "Suite dirties data/": only `tests/harness_fake_ws_tracker__sh33305c27.py`
  (a manual harness, NOT collected in directory mode) writes
  data/{market_snapshots,jump_events,live_tracker_status} in-tree — it runs
  only when passed to pytest explicitly (my bisect commands did). Hazard
  noted here for future sessions: never pass it explicitly; keep the
  directory-mode invocation.

## Related infrastructure (this session's lineage)

- Previous session doc: `SUPREME_MASTER_RESEARCH_LINKS_38396c98.md`
- Monitor pack: `sh_38396c98/` (17+13 tests; daily 13:33 + hourly :23 UTC)
- Kalshi DEMO order reconciliation (incident #182, dispatch-only):
  `.github/workflows/sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml`

## Flagged for review

- `data/sh8b3f2a9c_8753329b_time_price.jsonl` is ~86 MB (above GitHub's
  50 MB recommendation; under the 100 MB hard limit) and grows with the
  time-price tracker — the sh8b3f2a9c lineage should consider truncation or
  external storage before it hard-fails pushes.
- The 4590afe6 + h9c4e code-path scoping excludes `savehumanity_534a81c9/`
  and `research/` from exact registry checks (their owners' call).
- Kalshi DEMO 403 geo-restriction for sports markets from the Actions runner
  remains (issue #110, owner review).
