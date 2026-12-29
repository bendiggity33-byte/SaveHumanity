# Repository review — session arena/052e7e62 (2026-12-29)

Trigger: "review repo, improve and make recommended changes. Api key and key are secure."

Method: full test-suite run first (baseline), secret/unsafe-pattern scans over
tracked files, workflow audit, and targeted reads of the credential path
(`savehumanity/config.py`, `signing.py`, `kalshi_client.py`, `auth_check.py`,
`pipeline.py`). No credential was read, printed, moved, or written anywhere
in this review: keys continue to arrive only via environment variables /
GitHub Actions secrets, exactly as before.

## Baseline finding: 2 failing tests, both one root cause

`pytest tests/ -q` → everything passes except
`tests/test_roi_rank__sh6cae3694.py::CommittedDatabaseInvariants` (2 tests).

Root cause (verified by diffing committed vs recomputed payload): the
committed DBs changed after `data/roi_rankings__sh6cae3694.json` /
`reports/ROI_ANALYSIS.md` were generated (`demo_trades` 26 → 27, both DB
SHA-256s changed). Every headline number was identical — pure artifact drift,
which is precisely what that module's `--check` gate exists to catch.

**Fixed** by running the module's documented regeneration command
(`python3 -m savehumanity.roi_rank__sh6cae3694`); `--check` now exits 0 and
the CSV was byte-identical (settled rows unchanged).

## Security posture — verified sound, unchanged

- No tracked `*.pem` / `*.key` / `.env` files; no complete PEM private-key
  blocks or vendor token patterns (`ghp_…`, `sk-…`, `AKIA…`) anywhere in the
  tracked tree. Existing guard `tests/test_no_secrets.py` passes.
- Demo-only boundary is exact-match, not substring: `_assert_demo_base_url`
  compares the full normalized URL against the allowlist and rejects
  userinfo/query/non-443 ports; redirects to another origin are refused;
  the check re-runs on every request and at the order boundary.
- Writes are never retried automatically (duplicate-order protection);
  GETs retry on 429/5xx with backoff.
- Credentials are fail-closed: missing `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`
  skips live mode and logs a limitation; key material is never logged
  (errors carry type/header framing only).
- In 71 workflows the key pair is passed via `secrets.*` env vars only.
- Dashboard/report HTML goes through `html.escape` for dynamic values.
- The SQL f-strings sometimes flagged by scanners interpolate only
  hard-coded table-name tuples or `?`-placeholder counts built from
  hard-coded lists — no user input reaches them. No change made.

## Changes made in this session

| # | Change | Files |
|---|---|---|
| 1 | Regenerated drifted ROI artifacts from the committed DBs (fixes the 2 failing tests) | `data/roi_rankings__sh6cae3694.json`, `reports/ROI_ANALYSIS.md` |
| 2 | RSA-PSS salt length `MAX_LENGTH` → `DIGEST_LENGTH`, matching Kalshi's documented scheme and the canonical client's existing behaviour (was the one divergent copy). PSS verification accepts either, so this is spec-conformance/consistency, not a behaviour break | `savehumanity/signing.py`, `savehumanity_534a81c9/signing.py` |
| 3 | `Config.from_env()` fails fast naming the bad variable, refuses non-finite/non-positive bankroll and non-positive simulation counts, and treats blank env values as unset (Actions expands empty vars to `""`, previously a bare `ValueError` from `float("")`) | `savehumanity/config.py` |
| 4 | New tests pinning #2/#3 (in-test generated keys only) | `tests/test_signing_config_hardening__arena052e7e62.py` |
| 5 | `tests.yml` was the **only** workflow of 88 with no `permissions:` block (repo-default token); now `contents: read` + job timeout. `ci.yml` job timeout added (default 6h otherwise) | `.github/workflows/tests.yml`, `.github/workflows/ci.yml` |
| 6 | Git-ignore SQLite sidecars (`*.db-wal/-shm/-journal`) so they can never be committed over the intentionally tracked `data/savehumanity.db`; added `.env.example` documenting variable **names only** | `.gitignore`, `.env.example` |
| 7 | Refreshed the touched entries in `file_registry.json` (hashes for changed files, records for new files; collision/duplicate semantics identical to `savehumanity.ids.build_registry`) — required by the registry-currency tests | `file_registry.json` |

## Recommended next steps (not done here — need owner-led sequencing)

1. **Consolidation (highest value, highest care).** 2,617 tracked files,
   555 Python files, 88 workflows. The same client/signing/config logic
   exists in `savehumanity/`, `savehumanity/arena_d6aa/`,
   `src/savehumanity_ea3c7a92/`, `savehumanity_534a81c9/`, and a dozen
   `sh_*` session trees — and 124 test files import from them, which is
   why a blind delete would break the suite. Recommended path: declare
   `savehumanity/` canonical (already the CI entry point), then migrate
   or archive session copies one tree at a time behind their tests.
2. **Workflows:** 33 of 88 jobs still lack `timeout-minutes`; 41 lack
   `concurrency` (write-back cycles currently rely on the
   `.gitattributes merge=ours` driver + fresh-commit persistence).
   Add per-workflow concurrency groups for the data-writing cycles.
3. **Pin actions by SHA** for the ~40 `contents: write` workflows
   (today `@v4`/`@v5` mutable tags everywhere). `contents: write` itself
   is required for the commit-back design; pair it with branch protection.
4. **Lint gate:** `ruff check --select F,E9 savehumanity/` reports 88
   findings (mostly unused imports/variables). Adopt a minimal ruff
   config + CI step after one cleanup pass; not bundled here because
   blind auto-fixes can break `tests` that import re-exported names.
5. **Dependencies:** `requirements.txt` mixes runtime deps and `pytest`
   with no upper bounds. Split `requirements-dev.txt` and bound versions
   when CI is next touched.
6. **Already-queued project items** (unchanged by this review, listed in
   `LIMITATIONS_AND_FLAGGED_REVIEW.md` / `SUGGESTIONS_AND_CHANGES.md`):
   frozen pre-registration decisions (RISK_LIMITS semantics, gate
   thresholds) remain owner decisions at the current sample size —
   correctly not edited here.

## Verification

- Full suite: 1,794 tests collected; `pytest tests/ -q` exits 0 with no
  failures (baseline before changes: the 2 ROI-drift failures above,
  resolved by change #1 — plus the 2 registry-currency failures that
  change #7 exists to prevent, which the first post-change run duly caught).
- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → `REPRODUCE OK`.
- `git check-ignore` confirms `.env`/DB sidecars ignored, `.env.example` not.
- Edited workflows parse as YAML with the expected permissions/timeouts.
