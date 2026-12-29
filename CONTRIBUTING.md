# Contributing

Start with `docs/REPO_MAP.md` — it defines which parts of this tree are
canonical, which are frozen evidence, and where new work belongs. The short
version: **new code goes in the `savehumanity/` package with a meaningful
name, new tests in `tests/test_<thing>.py`.** Do not add new hash-suffixed
copies of existing modules, new top-level `sh_*`/`arena_*` packs, or
per-session copies of workflows.

## Setup

```bash
python3 -m venv .arena-venv
.arena-venv/bin/pip install -r requirements.txt
cp .env.example .env   # local demo credentials only — see SECURITY.md
```

## Before opening a PR

```bash
make check      # secret scan + ruff (canonical code) + full tests + large-file guard
make seed-smoke # offline pipeline smoke run on a throwaway DB
git status      # must show only your intended changes (tests must not rewrite artifacts)
```

Rules that the suite enforces mechanically (see `tests/conftest.py`):

* Tests never write into tracked files: redirect pipeline/client outputs to
  `tmp_path` (the suite-session fixture fails the run otherwise).
* No credential material in any tracked file (`SECURITY.md`); demo hosts
  only (`ALLOW_REAL_MONEY` stays `False`).
* If `data/savehumanity.db` changed, regenerate dependent artifacts in the
  same PR (e.g. `python3 -m savehumanity.roi_rank__sh6cae3694`) — stale
  fingerprints are test failures, by design.
* New tracked files stay under 10 MB (`scripts/check_large_files.py`);
  bulk data belongs in artifacts/external storage, not git.
* Session notes go in `sessions/<branch>/` — not as new root-level
  `SESSION_LOG__sh*` files.

Historical session logs and frozen packs already in the tree are evidence:
leave them byte-identical.
