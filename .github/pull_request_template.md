## What & why

<!-- One paragraph. Link issues/evidence. Which tree did you touch —
     canonical (savehumanity/, tests/) or a frozen pack? Frozen packs and
     hash-pinned artifacts must stay byte-identical (see docs/REPO_MAP.md). -->

## Checklist

- [ ] Demo-only: no production hosts/keys; `ALLOW_REAL_MONEY` still `False`
- [ ] No secrets or credential material in any file (incl. logs/artifacts);
      `python3 scripts/check_no_secrets.py` passes
- [ ] No new tracked file over 10 MB (`scripts/check_large_files.py`)
- [ ] Tests: `make check` (or at least the affected tests) run locally;
      `git status` clean of test-written artifacts afterwards
- [ ] If the DB or inputs changed, dependent artifacts regenerated in this
      PR (e.g. ROI payloads) — stale fingerprints fail CI by design
- [ ] Workflows: no secret-bearing job runs on `pull_request`; token
      permissions are least-privilege (see SECURITY.md)
- [ ] No new hash-suffixed module copies / top-level session packs;
      new code in `savehumanity/` + `tests/` with meaningful names
