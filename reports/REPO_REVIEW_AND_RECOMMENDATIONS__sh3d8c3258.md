# Repository review — 2026-12-29 (session arena/3d8c3258)

Scope: the whole tracked tree of `bendiggity33-byte/SaveHumanity` at
`86d0ff8`, reviewed read-only, plus the fixes listed under **"What changed in
this branch"**. Every number below is produced by a command in this repo, so you
can disagree with the conclusions but not with the measurements.

Reproduce everything in this document:

```bash
python3 scripts/repo_health__sh3d8c3258.py                     # the numbers
python3 scripts/repo_health__sh3d8c3258.py --md /tmp/health.md # the same, as a table
python3 scripts/add_workflow_concurrency__sh3d8c3258.py --check # workflow race gate
python3 -m pytest tests/ -q                                    # 1,826 tests, 124 files
python3 scripts/registry_sync__sh3d8c3258.py --check            # registry gate
bash scripts/prepush_gate__sh3d8c3258.sh                        # all gates, pre-push
```

## Verdict

The *research* is in better shape than the *repository*. The analysis code is
tested, the ROI numbers reproduce, no credentials are committed, and the
scientific-method docs are unusually honest about sample size. What has decayed
is the container around it: 2,617 tracked files, 377 MiB of which 266 MiB sits in
15 files, 88 workflow files firing ~2,000 scheduled runs/day, 553 markdown files
(71 of them loose in the repo root), 23 groups of byte-identical payloads, and
45 open pull requests where 19 are the same ROI front-page task.

None of that is a code defect. All of it is the predictable result of many
sessions appending to a shared tree with no ratchet, no single writer, and no
merge discipline. The recommendations below are ordered by *cost of leaving it
alone*, not by effort.

## Findings, measured

| Area | Measurement | Status |
|---|---|---|
| Credentials | 0 PEM blocks, 0 vendor tokens in tracked files | **clean** |
| Tests | 1,826 tests / 124 files; 2 failures on `86d0ff8` (stale ROI artifacts) | **fixed here** |
| Workflows | 88 files, 57 with `contents: write`, **21 with no `concurrency:`** | **fixed here** |
| Schedule load | 56 cron entries / 39 distinct crons ≈ **2,007 runs/day** | at risk |
| Merge safety | `.gitattributes merge=ours` is **inert** without local git config | doc corrected |
| Registry | `file_registry.json` could only be fixed by a full 2,600-entry rewrite | **scoped tool added** |
| Duplication | 23 identical-content groups, **18.9 MiB** redundant | open |
| Git bloat | 15 files ≥ 5 MiB = **266.4 MiB** (largest: 76.8 MB JSONL) | open |
| Doc sprawl | 553 `.md`, **71 in repo root** | open |
| Tree sprawl | 43 top-level dirs, **24 off the allowlist** (`sh_*`, `savehumanity_*`, `arena_*`) | open |
| PR queue | **45 open PRs**, 19 on the same ROI topic, oldest #155 | open |
| Front door | `README.md` is 55 KB; the "start here" section is ~40 screens down after merges | open |

## P0 — a real, reproducible bug: `.gitattributes` protects nothing

`.gitattributes` claims a merge driver keeps the current branch's copy of `data/*.json`,
`docs/*.html`, `reports/*.md`. Git refuses to read merge-driver definitions from
the repository (by design — a repo must not be able to run arbitrary commands on
your machine during a merge). So unless every clone runs
`git config merge.ours.driver true`, the attribute does nothing, and in CI /
GitHub-side merges it can never be set.

Reproduced today on two branches that both edit `reports/LIMITATIONS.md`:

```
Auto-merging reports/LIMITATIONS.md
CONFLICT (content): Merge conflict in reports/LIMITATIONS.md
```

That is the mechanism behind the recurring "artifact merge conflict" churn in
nine open PRs. **Done here:** the file now says so instead of implying
protection, and points at the durable fix (one writer per artifact + workflow
concurrency). Do not spend more time on merge drivers; spend it on ownership.

## P1 — 21 workflows could push at the same time (fixed here)

A workflow with `permissions: contents: write` and no `concurrency:` group can
have two runs pushing to `main` concurrently; one loses and either fails or
clobbers the other's artifacts. This is the actual cause of the push-race
incidents (#71, #297) — arithmetic, not bad luck: ~2,000 scheduled runs/day
across 88 workflows, all writing to one branch.

**Done here:** all 21 now carry a top-level `concurrency:` group named after the
file, with `cancel-in-progress: false` (never kill a run mid-push). All 88
workflows still parse as YAML (verified). The fixer is committed so the next
offender is one command away, and a test now fails on any future writing
workflow without a group:

```bash
python3 scripts/add_workflow_concurrency__sh3d8c3258.py            # dry run
python3 scripts/add_workflow_concurrency__sh3d8c3258.py --apply    # fix
```

## P1 — stale artifacts break CI for everyone, repeatedly

`python3 -m savehumanity.roi_rank__sh6cae3694 --check` failed on `main`: the
committed `data/roi_rankings__sh6cae3694.json` and `reports/ROI_ANALYSIS.md`
disagreed with the committed database (payload `4dca033f…` vs `5e09d60b…`).
Because the DB is tracked and written by scheduled jobs, every merge that lands a
DB change without regenerating artifacts turns `main` red, and the next session
inherits a red baseline.

**Done here:** artifacts regenerated from the committed DB (63 resolved signals,
payload `5e09d60b…`), both tests green. While this branch was being written the
same drift happened *again* — a scheduled collector committed new rows to the
same DB about 40 minutes later, and `--check` went red with payload `836f05ac…`.
That is the argument for the recommendation below in one line: the artifact and
the DB must move in the same commit, or every session spends its first ten
minutes regenerating someone else's output. **Recommended:** make the *writer* regenerate
— the job that commits the DB should run the ROI module and commit its outputs in
the same commit, so drift cannot be introduced. Until then, treat
`--check` as a pre-push step in `scripts/reproduce_roi.sh`.

## P1 — the registry gate forced 800 KB rewrites (now scoped)

`tests/h9c4e2a7b803__test_data_integrity.py` and
`tests/test_integration_verification__sh4590afe6.py` compare `file_registry.json`
against a fresh rebuild for code paths. The documented fix — the one in the test's
own docstring — is `write_registry(Path('.'))`, which rewrites all ~2,600 entries.
So an agent that edited three workflow files had to author a diff touching every
runtime artifact that drifted since the last bot run, burying the real change and
conflicting with every other agent's registry commit. It is also why this
branch's first full-suite run went red on two registry tests after a
four-line-per-file YAML change.

**Done here:** `scripts/registry_sync__sh3d8c3258.py` syncs only the requested
scope (default: the code prefixes the tests enforce), preserving every
out-of-scope entry byte for byte. This branch's 21 workflow edits + 3 scripts +
3 test files became a 26-line registry diff instead of a 2,600-entry rewrite.
`--check` makes it a pre-push/CI gate; a test asserts the committed registry
describes the committed code.

```bash
python3 scripts/registry_sync__sh3d8c3258.py --check   # exit 1 if stale
python3 scripts/registry_sync__sh3d8c3258.py --apply   # fix, scoped
```

## P2 — consolidation the repo needs but that only a human should authorise

I deliberately did **not** delete or mass-move anything another session may still
be reading. These need an owner's decision:

1. **PR queue (45 open, 19 on one topic).** Merge exactly one ROI front-page PR,
   close the rest with a one-line pointer to the winner, and land the others'
   unique tests only if they test something the winner does not. The
   `[CLAIM]` board in `AGENT_COORDINATION.md` already defines the process; the
   queue shows it is not enforced. Suggest: no new claim may open a PR touching
   `README.md` while another open PR touches it.
2. **Duplicates (18.9 MiB).** `docs/data/dashboard_latest.json` and
   `docs/data/7ce5fec3d3f18b67__dashboard.json` are byte-identical at 16.9 MiB.
   Keep one canonical path, make the other a symlink or a pointer, and add the
   generated copy to `.gitignore`.
3. **Bloat (266 MiB in 15 files).** `data/sh8b3f2a9c_8753329b_time_price.jsonl`
   is 76.8 MB of append-only ticks, `state/price-series__sh-98fac96a54f6fae7.jsonl`
   41 MB, `data/savehumanity.db` 31 MB, `data/LEDGER.jsonl` 18 MB. Git never
   forgets these. Move append-only series to gzip + monthly rollups (one already
   does this: `…time_price__full_archive…jsonl.gz`), keep the DB, and publish a
   manifest so reproduction still works.
4. **Doc sprawl (71 root `.md`).** Keep `README.md` as the only root document
   plus `PROJECT_BOARD.md`/`AGENT_COORDINATION.md` while sessions are open; move
   the rest to `docs/sessions/` with one index. Root files are the repo's front
   door and currently hide the actual front door.
5. **Abandoned trees (24 dirs).** `sh_*`, `savehumanity_*`, `arena_*` trees are
   snapshots from finished sessions. Ask each owning session; anything older than
   the last session log can go, with one `reports/ARCHIVE_INDEX.md` entry per
   removal.

## P3 — process, so this review is not needed again

- **Ratchet instead of argue.** `reports/repo_health_baseline__sh3d8c3258.json` is
  committed and a test fails when a structural metric gets worse (duplicate
  payloads, unsafe workflows, workflow count, cron entries, large files, root
  markdown, off-allowlist dirs). Growth in file *count* is deliberately not gated
  — a research repo may grow; decay is gated. Update the baseline only in the PR
  that spends the budget, and say why in the PR body.
- **One writer per artifact.** Any file under `data/`, `reports/`, `docs/data/`
  should have exactly one job allowed to write it. Everything else reads.
- **Gate what a commit can change.** The first version of the ratchet gated bytes
  and went red within the hour because scheduled collectors append to a tracked
  JSONL every 15 minutes. It now gates *structure* (doc sprawl, workflow count,
  cron load, write permissions, missing concurrency groups, stray top-level
  trees) and only *reports* size. A gate that goes red while nobody is committing
  teaches people to ignore red CI.
- **Gates are advisory by default.** Whole-repo gates run inside GitHub's
  synthetic merge commit, where they can fail a PR for another session's change.
  They print the drift and skip; `REPO_HEALTH_GATE=1` enforces them for the
  integration owner (pre-push or a dedicated workflow).
- **Delete a session's workflow when its PR merges.** 88 workflow files for ~10
  live jobs is the root cause of both the schedule load and the push races.
- **Close claims on completion.** 20 `[CLAIM]` issues are still open on work whose
  PRs are merged or abandoned.

## What changed in this branch

| File | Change |
|---|---|
| `scripts/repo_health__sh3d8c3258.py` | New. Read-only, offline, stdlib audit: inventory, schedule load, duplicate payloads, bloat, credential scan, ratchet against a baseline, markdown report. Exits 2 on credentials, 1 on regression. |
| `scripts/add_workflow_concurrency__sh3d8c3258.py` | New. Dry-run-by-default fixer for writing workflows with no `concurrency:` group; `--check` for CI. |
| `.github/workflows/*.yml` (21 files) | Added a top-level `concurrency:` group to every workflow that holds `contents: write` and had none. YAML validated. |
| `data/roi_rankings__sh6cae3694.json`, `reports/ROI_ANALYSIS.md` | Regenerated from the committed DB; the reproducibility gate is green again. |
| `.gitattributes` | Corrected: states that `merge=ours` is inert without `git config merge.ours.driver true`, with the reproduction. |
| `tests/test_repo_health__sh3d8c3258.py` | New. 27 tests: cron maths, credential scanning, ratchet logic, end-to-end audit on a fixture repo, read-only proof, and the live repo gates. |
| `tests/test_add_workflow_concurrency__sh3d8c3258.py` | New. 11 tests: writer/reader detection, idempotency, YAML validity of the appended block, `--check` read-only. |
| `scripts/registry_sync__sh3d8c3258.py` | New. Scoped `file_registry.json` sync: updates only code paths, preserves runtime entries byte for byte, `--check` for CI. |
| `tests/test_registry_sync__sh3d8c3258.py` | New. 8 tests: scope isolation, idempotency, relative paths, exit codes, live-repo gate. |
| `file_registry.json` | Rescoped sync: 26 entries (21 workflows + 5 new code files), no runtime path touched. |
| `reports/repo_health_baseline__sh3d8c3258.json` | New. The ratchet's starting point. |
| `scripts/prepush_gate__sh3d8c3258.sh` | New. One command before `git push`: registry, workflow concurrency, ROI reproducibility, health ratchet, targeted tests — each failure prints its own fix. |
| `reports/REPO_HEALTH__sh3d8c3258.md` | New. Generated audit table (do not hand-edit). |

Nothing in `savehumanity/` analysis code, the DB schema, the strategy registry or
any other session's report was modified. `data/savehumanity.db` is untouched and
opened read-only by every new tool here.

## Not done, on purpose

- No PR merges or closes, no deletions of parallel-session trees, no rewrite of
  other sessions' reports. Those change shared state and are the integration
  owner's call; this branch only adds measurement, mechanical safety, and one
  drift fix.
- No new workflow file. The gates live in `tests/` (in the suite `ci.yml` already
  runs) and in `scripts/prepush_gate__sh3d8c3258.sh` — one less scheduled thing to
  clean up later.

## Suggested order of work

1. Merge this branch (it unblocks red CI and closes the push-race vector).
2. Integration owner: pick one ROI front page, close the other 18, and add the
   "one open PR per shared file" rule to `AGENT_COORDINATION.md`.
3. Delete the generated duplicate dashboard JSON; add it to `.gitignore`.
4. Move the 71 root markdown files into `docs/sessions/` with an index.
5. Move the four append-only series to gzip + rollups, then prune the history of
   those paths in a dedicated, announced maintenance window.
6. Retire workflow files whose session is merged; re-run the audit after each step
   and lower the baseline.
