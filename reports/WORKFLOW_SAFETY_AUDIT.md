# GitHub Actions write-safety audit (2026-12-30)

Scope: all 88 files in `.github/workflows/`. Facts below were measured with a YAML parser and text scans in this session. Guard: `tests/test_workflow_write_safety.py` (blocking in CI via `pytest tests/`).

## Measured before the fix

| Measure | Value |
|---|---|
| Workflows | 88 (all parse) |
| Workflows with `contents: write` (writers) | 60 |
| Writers with **no** `concurrency` group | **24** (overlapping writes possible) |
| Workflows in `savehumanity-write` | 8 (the prior "7" count was not verified) |
| DB-staging writers outside `savehumanity-write` | 5 (`daily-slate-refresh`, `roi_ranking`, `live_cycle sh3210d634`, `market-price-collector`, `settle-and-report`) |
| `savehumanity-write` with `cancel-in-progress: true` | 0 |
| `market-price-collector` | `cancel-in-progress: true` (kills a run mid-write) |
| Force pushes | 0 |

## Fixed in this session

1. Added `concurrency: {group: savehumanity-write, cancel-in-progress: false}` to the 24 ungrouped writers.
2. Moved the 5 DB-staging writers into `savehumanity-write`. `market-price-collector` changed from cancel-in-progress to queue.
3. Added the blocking guard test. It enforces: every writer declares a group; every DB stager is in the shared group; the shared group never cancels; no force push; the hazard lists below cannot grow.

After: 60/60 writers grouped; 37 workflows in `savehumanity-write`, all of them writers; 0 writers ungrouped.

## Lost-update mechanism (why serialization matters)

`4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml` fetches `origin/<branch>`, runs `git reset --hard origin/<branch>`, copies in its own binary `data/savehumanity.db`, and pushes. If another run commits the DB between fetch and push, that other run's DB rows are overwritten. The text-only fallback leaves the DB on origin's version, so this run's DB changes are discarded (with a `::warning::`, not silently). Serialization removes the overlap between writers. It does not remove the whole-file DB overwrite. That needs a row-level merge or a per-run artifact (see Unresolved).

## Open hazards (frozen by the guard, owner decision required)

* **16 workflows** resolve conflicts with `git pull --no-rebase -X ours ... || true` (or `checkout --ours/--theirs`). `-X ours` keeps the local side of each conflicting hunk. For a binary DB that means the whole local file wins, and the other run's changes are dropped. `|| true` hides the failure. Recommended change: fail loudly on conflict and let the next scheduled run retry, or merge the DB by rows. This changes automation behavior, so it is not done unilaterally.
* **3 workflows** use `git reset --hard origin/<branch>` (canonical cycle, `category-expansion`, `roi_ranking`). This discards any uncommitted local output on that run. Acceptable only while each run regenerates all outputs.
* **6 workflows** end the push step with `|| true`. A failed push is then silent unless a later step checks it.

The guard test fails if a new workflow adds `-X ours/theirs` or `reset --hard`. The lists in the test are frozen; shrink them deliberately when a hazard is fixed.

## Not verified

* Whether GitHub's queue behavior for `savehumanity-write` (one pending run kept, older pending runs replaced) drops any scheduled run that was needed. It is by design for cron refreshes, but the owner should confirm it is acceptable for settlement runs.
* Live GitHub behavior was not exercised. These are static findings from the YAML and text of the workflows.
