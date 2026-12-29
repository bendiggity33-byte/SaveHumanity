# Contributing

## Quickstart (offline, no keys needed)

```bash
python3 -m venv .arena-venv
.arena-venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.arena-venv/bin/python -m pytest tests/ -q
```

The suite must leave tracked files untouched (`tests/conftest.py` enforces
this for published artefacts). If a test needs to write, redirect it to
`tmp_path` — never to `reports/`, `docs/`, or `data/roi/`.

## Rules of the road

- **`savehumanity/` is the canonical package.** `src/`, `sh_*/`, `arena_*/`,
  `savehumanity_*/` are frozen session packs (parallel implementations kept
  for audit). Fix bugs in `savehumanity/`; do not add new features to the
  frozen packs. See `REPO_MAP.md`.
- **Demo only.** Never add a production Kalshi host or a real-money path
  (see `SECURITY.md`). Secrets come from the environment / GitHub Actions
  secrets only — never commit `.env`, `*.pem`, or `*.key`.
- **Generated artefacts are committed on purpose** (`data/savehumanity.db`
  carries state between Actions runs; ROI reports are reproducible inputs,
  not build outputs). If you change reproducible-report code or the DB,
  regenerate the artefacts in the same change and let `--check` prove it:

  ```bash
  .arena-venv/bin/python -m savehumanity.roi_rank__sh6cae3694          # regenerate
  .arena-venv/bin/python -m savehumanity.roi_rank__sh6cae3694 --check  # verify
  ```

- **Lint:** `ruff check savehumanity/` must stay clean under the rules in
  `pyproject.toml` (incremental: `F841` unused-variable debt is ignored for
  now — don't add new instances).
- Prefer small, single-purpose changes with a test that fails before and
  passes after. Name new canonical modules plainly (`savehumanity/<thing>.py`);
  the hashed `__sh…` suffix convention is only for frozen session packs.
