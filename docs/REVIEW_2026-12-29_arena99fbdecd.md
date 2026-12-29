# Repo review — 2026-12-29 (session arena/99fbdecd-savehumanity)

Scope: whole-tree audit (2,617 tracked files, ~426 MB, 88 workflows),
full test-suite baseline, secret-handling trace from env to signing headers.
The API keypair was confirmed secure *in design*: it exists only as GitHub
Actions secrets (`KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`), is read from the
environment, and is never logged (`savehumanity/signing.py` repairs PEM
framing and reports only structural info). No credential material was found
in the tree. Changes below were made in the same session; each is either
covered by the test suite or purely additive.

## Baseline

- Full suite (`pytest tests/ -q`): **2 failures**, both ROI-drift invariants
  in `tests/test_roi_rank__sh6cae3694.py`. Root cause: the committed DB changed
  (new resting trade #27, `data/savehumanity.db` sha `4b7af8…` → `91829b…`)
  without regenerating `reports/ROI_ANALYSIS.md` /
  `data/roi_rankings__sh6cae3694.json`. **Fixed** by regenerating in this
  change (the test's own prescribed remedy).

## Findings and actions

| # | Severity | Finding | Action in this change |
|---|---|---|---|
| 1 | High (correctness) | ROI artefacts drifted from committed DB → suite red on `main`-equivalent base | Regenerated artefacts; `--check` passes |
| 2 | Medium (security) | `.env.*` in `.gitignore` also ignores a future `.env.example` template, inviting ad-hoc secret files | Added `!.env.example` + placeholder template; added `build/`, `dist/`, coverage, sqlite sidecars |
| 3 | Medium (security) | No durable, fast guard that key files / hard-coded `KALSHI_PRIVATE_KEY` values stay out of canonical code + workflows (existing scan is session-scoped) | New `tests/test_repo_security_hygiene.py` + `SECURITY.md` |
| 4 | Medium (security) | openssl fallback in frozen packs wrote the PEM via `NamedTemporaryFile` relying on platform defaults | Explicit `os.chmod(…, 0o600)` in both copies (`src/savehumanity_ea3c7a92/kalshi_client.py`, `src/kalshi_client__…py`) |
| 5 | Medium (supply chain) | Actions referenced only by mutable major tags (`@v4`/`@v5`) across 88 workflows; pip deps unbounded (`>=` only) | `.github/dependabot.yml` (pip + actions, weekly); upper bounds in `requirements.txt` tested against cryptography 51.0.1 / requests 2.34.2 / websockets 17.4 / pytest 9.2.0 |
| 6 | Low (CI) | `tests.yml` was the only workflow without a `permissions:` block; `ci.yml` ran a single Python version and duplicated `tests.yml`'s matrix | `contents: read` + timeouts on `tests.yml`; `ci.yml` now matrices 3.11/3.12, caches pip, lints, installs `requirements-dev.txt` |
| 7 | Low (quality) | 88 pyflakes findings in canonical `savehumanity/` (56 safe fixes: unused imports, placeholder-less f-strings); 33 `F841` unused-variable legacies | Fixed F401/F541 in `savehumanity/` only; `pyproject.toml` enforces `E9+F` minus documented `F841` debt; ruff step added to CI (canonical scope only) |
| 8 | Low (DX) | No `pyproject.toml` (no package metadata, lint config, or version source of truth), no `.env.example`, no `Makefile`, no map for new readers amid ~26 root session dirs | Added all four (`REPO_MAP.md`, `SECURITY.md`, `CONTRIBUTING.md`, `Makefile`, `pyproject.toml`); README gains a "new here?" pointer. Packaging verified: `pip install .` ships only `savehumanity` |
| 9 | Info (verified good) | Demo-only enforcement is real, not aspirational: exact-URL allowlist in `kalshi_client._assert_demo_base_url`, host split read/trade, `ALLOW_REAL_MONEY = False`, 87/88 workflows already declare `permissions:`, no `verify=False`, no `shell=True`/`eval` in canonical code, SQL string interpolation uses fixed allowlisted table/column fragments with bound parameters for values | No change; locked in by tests (`test_canonical_safety_*`, `test_repo_security_hygiene.py`, existing `test_no_secrets.py`) |

## Deliberately NOT done here (follow-ups, in priority order)

1. **Consolidate 88 workflows → a few canonical cycles.** ~60 workflows have
   `contents: write` to commit data back; they must be migrated one cycle at
   a time with the DB-commit behaviour preserved and the per-session names
   kept as aliases during transition. Until then, pytest stays in
   `requirements.txt` (32 workflows install only that file before running
   pytest — removing it would break them).
2. **Shrink the git payload.** Committed generated data is the long-term
   scaling risk: largest tracked file is ~77 MB
   (`data/sh8b3f2a9c_8753329b_time_price.jsonl`) vs GitHub's 100 MB/file
   limit. Move cold series to Actions artifacts / LFS / Releases, keeping
   `data/savehumanity.db` + latest reports in git. Not attempted here
   because scheduled cycles depend on the current layout.
3. **Collapse frozen session packs** (`src/`, `sh_*/`, `arena_*/`, …) into a
   single `archive/` tree once their historical tests are marked archival.
   They are currently load-bearing for audit tests, so this needs its own
   change with test triage.
4. **Pin Actions by SHA** once workflows are consolidated (Dependabot is the
   bridge until then).
5. **Burn down `F841`** (33 unused-variable assignments in `savehumanity/`)
   and lint debt in `tests/` (73 findings), then widen the ruff scope.

## Verification

- `pytest tests/ -q` — green (see PR body for counts).
- `python -m savehumanity.roi_rank__sh6cae3694 --check` — exit 0.
- `ruff check savehumanity/` — clean under `pyproject.toml`.
- Offline seed-pipeline smoke run (the `ci.yml` step) — signals > 0, bets 0.
- `pip install .` into a scratch target — ships only `savehumanity` 1.0.0.
