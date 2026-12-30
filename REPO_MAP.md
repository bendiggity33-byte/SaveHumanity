# Repo map — where things live and what is canonical

SaveHumanity grew through many parallel agent sessions merged into `main`.
That history is kept for audit, which makes the tree hard to read. This file
is the map; `docs/REVIEW_2026-12-29_arena99fbdecd.md` records the 2026-12-29
review that produced it.

## Canonical (edit here)

| Path | What it is |
|---|---|
| `savehumanity/` | **The** package: config/gates/sizing, Kalshi demo client + signing, Monte Carlo simulation, pipeline, reports, ROI ranking. CI runs this. |
| `tests/` | Pytest suite for the canonical package (plus guards for frozen packs). |
| `data/savehumanity.db`, `data/savehumanity.sqlite3` | Committed databases — **tracked on purpose**: scheduled GitHub Actions cycles read/write them and commit back, so state survives between runs. See `.gitignore` note. |
| `reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json`, … | Reproducible report artefacts. Regenerate + `--check` in the same change as any code/DB drift (see `CONTRIBUTING.md`). |
| `docs/` | Published GitHub Pages site + research docs. |
| `.github/workflows/ci.yml` | The merge gate: full pytest suite + offline seed-pipeline smoke run. |
| `.github/workflows/tests.yml` | Lightweight stdlib-only check + demo-host guard (kept; runs on `arena/**` too). |

## Frozen session packs (read-only archaeology — do not extend)

Each past session merged its own self-contained implementation. They are
referenced by historical tests/reports and must not be deleted casually,
but new work belongs in `savehumanity/`:

- `src/` (incl. `src/savehumanity_ea3c7a92/`, duplicated `core_*` modules)
- `savehumanity_534a81c9/`, `savehumanity_7c39e1c3/`, `savehumanity_a257281c/`
- `savehumanity/arena_d6aa/` (sub-package with its own CLI)
- `sh_*/`, `arena_*/`, `sh8c4f2a9e1b7d6c/`, `system/`, `strategies*/`,
  `research/`, `sessions/`, `registry/`, `tools/`, `scripts/`

## Workflows (88 files)

Most workflows are per-session scheduled cycles (collect prices, settle,
refresh slate, deploy dashboard). About 60 have `contents: write` because
they commit refreshed data/DB state back — that is the design, not an
accident. The merge gates are `ci.yml` and `tests.yml` above. Consolidating
the per-session cycles into a few canonical workflows is the top follow-up
(see the review doc) but must be done cycle-by-cycle with the DB-commit
behaviour preserved, not in one sweep.

2026-12-30 hardening (arena/5a241b77): every workflow's binary-DB push
retry is now rebase-or-fail-loud — the former `git pull -X ours` shortcut
silently discarded the remote side's commits (lost ledger/research
updates) and is gone from all 88 files; conflicting cycles fail visibly
and the next scheduled run redoes the work from the latest DB.
Per-workflow concurrency groups (cancel-in-progress: false) now cover all
`contents: write` workflows, so a workflow never overlaps itself
(cross-workflow serialization intentionally not imposed: one shared group
under */15 crons can silently drop pending runs). `ci.yml` gates PRs via
head-SHA checkout (push-only merge-ref failures solved) — see
`docs/CHECKPOINT_2026-12-30_arena5a241b77.md`.

## Size honesty

The repo is large (~426 MB, 2,600+ tracked files) because generated data
(price-time series, ledgers, payloads) is committed by the scheduled cycles.
GitHub's 100 MB/file limit is a hard ceiling to watch: the largest tracked
artefact (`data/sh8b3f2a9c_8753329b_time_price.jsonl`, ~77 MB) is close.
Migrating cold artefacts to Actions artifacts / GitHub Releases (keeping
only the live DB + latest reports in git) is the recommended long-term fix;
it is deliberately **not** done in the 2026-12-29 review change.
