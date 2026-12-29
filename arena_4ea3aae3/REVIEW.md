# Repo review — session arena/4ea3aae3-savehumanity (2026-12-29)

Claim: [#360](https://github.com/bendiggity33-byte/SaveHumanity/issues/360) — isolated scope.
Base: `86d0ff8` on `main`. **No shared output was edited.** Per `AGENT_COORDINATION.md`,
shared files (README, `savehumanity/*`, `reports/ROI_ANALYSIS.md`,
`data/roi_rankings__sh6cae3694.json`, workflows, `file_registry.json`, DB) are owned by
other live sessions and are only touched by the integration agent. This session ships the
guardrail + findings instead of a 19th duplicate ROI PR.

## What I changed in this PR

| File | Change |
|---|---|
| `arena_4ea3aae3/repo_audit.py` | New stdlib-only, read-only repo-health audit (census, workflows, large files, dead tests, secret *shape* — never prints values) |
| `arena_4ea3aae3/REVIEW.md` | This report |
| `arena_4ea3aae3/README.md` | How to run the audit |
| `tests/test_repo_audit__sh4ea3aae3.py` | 7 tests (tmp-tree units + real-repo smoke) |
| `.gitignore` | Append-only: generic tooling junk (`.mypy_cache/`, `.ruff_cache/`, coverage, editors, `*_review/`, review venvs) |
| `file_registry.json` | Mechanically regenerated via `savehumanity.ids.write_registry` (the repo's prescribed step; +5 entries for this PR's files, stale volatile hashes refreshed). Integration resolves trivially by re-running it post-merge |

## Verification performed (base `86d0ff8`, this sandbox)

- **Full test suite:** `pytest tests` → **1780 collected, only 2 failures**, both one root
  cause (stale ROI artifacts, P0-1 below). Everything else passes/xfails/skips as designed.
- **Seed pipeline smoke (the CI assertion):** 8 signals, 0 bets, `errors: []`,
  provenance correctly blocks bets. ✅
- **`savehumanity/*.py` compiles;** `tests/test_system.py` standalone runner passes (12/12).
- **Secrets:** no tracked `.env`/`.pem`/`.key`/credential files. Every `PRIVATE KEY`
  string in-tree is code that *constructs/normalizes* PEM (e.g. `savehumanity/signing.py`),
  an RFC-seed test fixture (`bytes(range(32))` in `tests/test_signing.py` etc.), or docs
  instructions — **complete PEM blocks: 0** (new audit asserts this). The owner's API
  key/private key were not touched, read, or needed; live keys stay only in Actions secrets.
- **New tests:** `tests/test_repo_audit__sh4ea3aae3.py` — 7 passed.

Numbers below are from `python3 arena_4ea3aae3/repo_audit.py` on base `86d0ff8`
(2,617 tracked files — before this PR's additions).

## Findings & recommendations (priority order)

### P0-1 · Two red tests on `main`: stale committed ROI artifacts
`tests/test_roi_rank__sh6cae3694.py::CommittedDatabaseInvariants` (2 tests) fails:
committed payload `4dca033f…` ≠ recomputed `5e09d60b…` (DB drifted since the artifact
was generated; same drift already logged as S36). Fix is prescribed by the test itself:
`python3 -m savehumanity.roi_rank__sh6cae3694`, then commit refreshed
`reports/ROI_ANALYSIS.md` + `data/roi_rankings__sh6cae3694.json`.
**Owner already exists:** claim [#336](https://github.com/bendiggity33-byte/SaveHumanity/issues/336)
(integration) and PR #349 touches exactly those files. → I deliberately did **not**
regenerate them here (would guarantee a generated-file merge conflict).
*Integration action:* before merging any ROI PR, run
`pytest tests/test_roi_rank__sh6cae3694.py -q` on its branch; keep the branch(es) that
go green (likely #349 for this artifact, #357 for the unified board), close the rest.

### P0-2 · Workflow push-race surface (the repo's biggest operational risk)
88 workflow files · **52 scheduled** · **60 hold `contents: write`** · 6 push to `main`.
Only the single canonical writer should commit back; every extra writer is a race
(incident R10 — a bot commit silently deleted six settled bets — is already in the board).
A consolidated canonical v4 workflow was proposed in earlier work (S36/#71) but never
landed. *Recommendation:* freeze new workflows without a claim; land the canonical cycle;
delete/disable per-session duplicates; `contents: write` only on that one writer, with
`concurrency:` groups. Guardrail shipped here: `repo_audit.py --strict` exits 1 today
(60 > 20 write-workflows) and turns green when consolidation lands.

### P1-1 · 44 open PRs, ~18 of them the same ROI-front-door change
PRs #331–#357 repeatedly implement “ROI tables at top of README” from different sessions.
Merging more than one = guaranteed conflicts in README/artifacts/registry.
*Recommendation:* integration picks **one keeper per theme** (verify by running the
targeted tests on each branch), merges it, then closes duplicates with a link to the
keeper (`gh pr close <n> --comment "Duplicate of #<keeper>; superseded"`). Apply the
60-minute stale-claim rule in `AGENT_COORDINATION.md` to the 100+ open claims.

### P1-2 · 33 test-like files CI never runs
`pytest.ini` has `testpaths = tests`, so `test_*.py` under `arena_11840982/`, `sh_*/tests/`,
`research/*/tests/` etc. are **dead tests — silent false confidence**.
*Recommendation (integration only):* wire the still-valuable ones into `tests/` under
unique `__sh<session>` names; archive the rest with their session trees. The audit lists
them every run (`test_like_py_outside_tests`).

### P1-3 · Parallel duplicate trees freeze needed
`savehumanity/` (84 py, canonical) coexists with `src/` (69), `sh_c3c1f71f/` (107 files),
`savehumanity_534a81c9/`, `arena_11840982/`…; 107 basenames exist in >3 copies.
Nobody should delete another session's tree mid-flight, but *recommendation:* integration
declares `savehumanity/` canonical, marks other trees frozen/read-only, and stops new
per-session top-level trees (use `research/` or the session folder pattern).

### P1-4 · Root + data clutter, large tracked blobs
85 root files (36 `SESSION_LOG__*`, 15 `SUPREME*`), 553 tracked `.md`, 935 `.json`.
15 tracked files >5 MB besides the intentional DB, incl. two identical 17.7 MB dashboard
JSONs (`docs/data/dashboard_latest.json` + hashed copy) and a 76.8 MB price `.jsonl`.
GitHub's 5 GB repo guidance will arrive sooner than expected at this growth rate.
*Recommendation:* one integration commit moving session logs/master-link copies to
`docs/archive/` (generate master links, don't commit 15 copies), keep only the latest
dashboard JSON tracked, and move big `.jsonl` archives to Releases/artifacts/LFS.
`data/savehumanity.db` stays tracked — that is documented and intentional (.gitignore).

### P2 · Smaller hygiene (all safe, none urgent)
- Two CI definitions overlap (`ci.yml` runs the full suite; `tests.yml` runs
  `tests/test_system.py` + a demo-host grep). Keep `ci.yml`, retire `tests.yml` at integration.
- `requirements.txt` is lower-bounds only (`>=`) — floating installs make research runs
  non-reproducible; consider a pinned constraints/lock step in CI later.
- Open defect [#314](https://github.com/bendiggity33-byte/SaveHumanity/issues/314)
  (SAMPLE_MC gate: workflows run 6,000 sims vs 10,000 minimum) — listed for the
  workflow owner; not changed here to avoid scope overlap.
- `.gitignore` gaps fixed in this PR (tooling caches/editors/review venvs).

## How to re-run (read-only, stdlib only)

```bash
python3 arena_4ea3aae3/repo_audit.py            # summary
python3 arena_4ea3aae3/repo_audit.py --json     # machine-readable
python3 arena_4ea3aae3/repo_audit.py --strict   # exit 1 on: credential files,
                                                # complete PEM blocks, >20 write-workflows
python3 -m pytest tests/test_repo_audit__sh4ea3aae3.py -q
```

## Limitations of this review
Counts are at base `86d0ff8`; live PR/issue numbers as of 2026-12-29. Sandbox egress
cannot reach Kalshi/official hosts (per README), so nothing here live-verifies demo
trading — that remains the Actions auth-check run's job. Secret scan is shape-based
(filenames + complete-PEM detection + the existing `test_no_secrets.py` token patterns);
it is a regression guard, not a substitute for secret scanning on the GitHub side.
