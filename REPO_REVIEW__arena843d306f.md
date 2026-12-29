# Repository review — 2026-12-29 (branch `arena/843d306f-savehumanity`)

Scope: full-tree review of the tracked tree at `86d0ff8` — canonical package
(`savehumanity/`), tests (~124 files), 88 GitHub workflows, config, dashboard,
dependencies, and credential hygiene. Method: baseline full test run, secret
scans over every tracked text file, workflow audit, `ruff` correctness pass,
and targeted reads of the demo-only guard, signing, and ROI reproducibility
paths. **No real-money path was touched; Kalshi demo-only posture unchanged.**

## Bottom line

The safety-critical core is in good shape: real-money trading is hard-disabled
(`ALLOW_REAL_MONEY = False`), demo hosts are allow-listed centrally in
`savehumanity/config.py`, and keys are loaded from the environment only. **No
API key or private-key material was found anywhere in the tracked tree.** The
debt is structural: 2,617 tracked files / ~426 MB, 555 Python files (most of
them frozen duplicate trees from parallel sessions), and 88 workflows. The
suite was also red on arrival for a mundane reason (stale ROI artefacts) —
now fixed. This PR makes the safe, reversible improvements; the large
consolidations are listed under "Needs an owner decision" because the
scheduled workflows commit data back to this repo and deleting them blind
would break the live cycle.

| Area | Verdict |
|---|---|
| Credential hygiene | ✅ No leaks found; env/GH-secrets only. Gaps hardened (below). |
| Demo-only guard | ✅ Central allow-list + `ALLOW_REAL_MONEY = False`; prod-host tests pass. |
| Tests | 🔴→✅ 2 failures on arrival (ROI drift) → fixed; full suite green after PR. |
| CI/workflows | ⚠️ 88 workflows, 60 with `contents: write`, all actions tag-pinned. |
| Lint/types | ⚠️ None existed. Correctness-level ruff gate added (no style rules). |
| Dependencies | ⚠️ Unbounded `>=`. Now bounded to tested majors; Dependabot added. |
| Repo size/structure | ⚠️ 426 MB tracked; duplicate frozen trees. Needs owner decision. |

## Security review

Verified good:

- **No secret material in the tree.** Scanned every tracked file for PEM
  private-key blocks, Kalshi key assignments with long literals, GitHub/AWS/
  OpenAI token formats, and generic `api_key`/`secret`/`password` literals.
  Only placeholders (`...`, `fake-…`, test-generated keys) and one false
  positive: `AKIA…` inside a market ticker in the binary DB. Keys reach code
  only via `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` env vars (GitHub secrets in
  Actions); `tests/test_no_secrets.py` + `tests/test_kalshi_secret_pem.py`
  enforce this in CI.
- **Demo-only enforcement is centralised**: host allow-lists (read/trade/WS)
  in `savehumanity/config.py`, production hosts refused in the client, and
  the `tests.yml` grep guard. Production host strings elsewhere are only in
  deny-lists/tests asserting rejection.
- `.gitignore` already covered `.env`, `*.pem`, `*.key`, `kalshi_private_key*`.

Gaps found and addressed in this PR:

- `.github/workflows/tests.yml` was the **only workflow with no
  `permissions:` block** (default token permissions). Now `contents: read`.
- `.gitignore` safety net extended: `*.p12`, `*.pfx`, `*.key.pem`,
  `kalshi*.pem`, `*private*key*.pem`, `id_rsa`, `id_ed25519`,
  `credentials.json`, `.envrc`, plus SQLite sidecars (`*.db-wal` etc.) and
  `.ruff_cache/`. (Ignore rules don't untrack files; nothing tracked matched.)

Recommendations (owner/GitHub-settings level, not code):

- This clone has a **single squashed commit**, so pre-import history cannot be
  audited from here. Enable GitHub secret scanning + push protection on the
  repo settings page, and consider a one-off `gitleaks` run over full history
  upstream. Note `test_no_secrets.py`'s repo-wide patterns would **not** catch
  a Kalshi Ed25519 key pasted as bare base64 (no PEM header) outside
  session-owned files — a dedicated scanner (gitleaks/truffleHog in CI) closes
  that hole better than regexes.
- **88 workflows**: 52 scheduled, 86 `workflow_dispatch`, **60 grant
  `contents: write`**, 8 set `persist-credentials: true` (the commit-back
  pattern needs the token, but each such workflow should be justified), all
  actions pinned by mutable tag (`@v4`/`@v5`), none by SHA. Consolidate to
  the canonical v4 cycle + CI/tests/pages/ROI checks; archive the rest after
  confirming nothing depends on their commit-backs; pin actions by SHA.

## Correctness fixes in this PR

1. **Red suite on arrival (2 tests)** — `CommittedDatabaseInvariants` in
   `tests/test_roi_rank__sh6cae3694.py` failed because `data/savehumanity.db`
   gained one demo trade (26→27) after the ROI artefacts were generated.
   Regenerated `reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json`
   (payload `4dca033f…` → `5e09d60b…`), and the rankings CSV via the module's
   own command; `--check` now passes and is deterministic across runs.
2. **Crash in `roi_rank__sh6cae3694`**: absolute output/DB paths outside the
   repo root crashed with `ValueError` from `Path.relative_to(ROOT)` *after*
   files were written. Added a `_rel()` helper (same guard pattern already
   used in `provenance_archive__sh_a46ec4f9.py`) at all five sites.
3. **Loop-closure late-binding (ruff B023, 4 sites)** — helpers defined in
   loops captured the loop variable by reference. They were all consumed
   within the same iteration, so not live bugs, but fragile: bound explicitly
   via default arguments in `collectors.py` (×2), `sports_data.py`, and
   `category_strategy__shf10f1aa9.py`.
4. **Lint debt in maintained code**: 39 unused-import/placeholder-f-string
   findings in `savehumanity/*.py` and 77 in `tests/`, `scripts/`, `tools/`,
   root scripts — removed via ruff autofix (all categories are safe-fixable;
   full suite re-run below verifies).
5. **`file_registry.json` regenerated** (repo invariant enforced by
   `test_file_registry_parses_is_relative_and_current` and
   `test_registry_current_except_volatile_run_outputs`).

## Tooling / CI changes in this PR

- **`pyproject.toml`** (new): ruff config — correctness rules only (`E9`,
  `F821–F823`, `B023`, `F401`, `F541`), `py311` target, and `extend-exclude`
  for the frozen legacy trees (below). No packaging metadata (install path is
  `pip install -r requirements.txt`); no style rules, deliberately — a blanket
  reformat would invalidate hash-pinned preregistrations for zero behaviour gain.
- **`ci.yml`**: new lint step (`ruff check .` via `requirements-dev.txt`) and
  per-ref `concurrency` with cancel-in-progress. Existing seed-smoke step kept.
- **`tests.yml`**: `permissions: contents: read` + concurrency (above).
- **`.github/dependabot.yml`** (new): weekly pip + github-actions updates,
  capped at 5 open PRs each.
- **`requirements.txt`**: bounds set to the ranges the suite actually
  exercises (cryptography 51.x, requests 2.34.x, websockets 17.x, pytest 9.x).
  Notably `websockets>=14`: `savehumanity/kalshi_ws.py` uses the
  `additional_headers` argument — the old `>=12` bound admitted versions that
  would raise `TypeError` on connect (swallowed by the WS fallback).
- **`requirements-dev.txt`** (new): ruff only. (`pytest` stays in
  `requirements.txt` for now: several session workflows `pip install -r
  requirements.txt` and then run pytest; moving it needs a workflow audit first.)

## Structural findings (no changes made — needs owner decision)

1. **Duplicate frozen trees.** 555 `.py` files; the canonical package is
   `savehumanity/` (~84 files). Parallel copies live in `src/`,
   `savehumanity/arena_d6aa/`, `savehumanity_*/`, `sh_*/`, `arena_*/`,
   `research/`, `system/`, etc. They are hash-pinned provenance artefacts,
   so they can't simply be deleted without breaking registry/preregistration
   tests — but they also rot: `ruff` found **4 undefined names** in them
   (`Optional` ×3 in `src/h7f5d7f159df__live_tracker.py`,
   `src/hd671d2fff09__simulator.py`, `src/hd95c4a3833a__validation_gates.py`;
   `path` in `system/sh8b3f2a9c_b704e61f_ledger.py`). Recommendation: move
   frozen trees to a `frozen/` archive (or separate repo) with a
   "never import from here" rule, and stop accumulating new hash-suffixed
   directories at the repo root.
2. **Tracked data volume.** 2,617 files / ~426 MB in git, incl.
   `data/sh8b3f2a9c_8753329b_time_price.jsonl` (77 MB),
   `state/price-series__sh-98fac96a54f6fae7.jsonl` (41 MB),
   `data/savehumanity.db` (31 MB — tracked *on purpose* as the ledger
   between Actions runs; leave it), and duplicated 17 MB dashboard JSONs in
   `docs/data/`. Recommendation: Git LFS or external object storage for the
   big JSONL series; dedupe the dashboard copies; add a pre-commit size guard.
3. **Workflow sprawl** — see Security. `ci.yml` + `tests.yml` + several
   `sh_*_ci*.yml` overlap; 52 scheduled writers committing to one branch is
   the main source of registry/ROI drift failures like the one fixed above.
4. **Docs.** `README.md` is a 55 KB append-only session log (plus a 574 KB
   generated `SUPREME_MASTER_RESEARCH_LINKS.md` at the root). Recommendation:
   slim README to current-state architecture/how-to-run, keep per-session
   logs as-is, move generated link indexes under `reports/`.
5. **No type checking.** Nothing enforces annotations anywhere; the ruff
   `F821` gate catches the worst of it. Adding `mypy` incrementally on
   `savehumanity/` (errors-only, non-blocking first) is a reasonable next step.

## Verification

```bash
python3 -m ruff check .                                  # All checks passed
python3 -m savehumanity.roi_rank__sh6cae3694 --check     # REPRODUCE OK
python3 -m pytest tests/ -q                              # 1,780 collected, exit 0
python3 tests/test_system.py                             # ALL TESTS PASSED (tests.yml path)
```

Baseline before changes: **2 failed** (ROI drift, above), rest passed.
After changes: full suite passes (exit 0; only the previously-failing ROI
tests and the registry-currency tests were affected by this PR, and the
ruff gate was probe-tested to confirm it actually flags violations in
canonical code).
