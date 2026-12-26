# Session arena/cfe21722-savehumanity — log

Base: `e9af9f1` (main). Claim: GitHub issue #90 (status:in-progress).

## Actions
1. Ran full pytest suite in a local venv (`.venv`, gitignored): initially failed 1 test
   (`test_file_registry_parses_is_relative_and_current`) because `file_registry.json`
   was stale versus the tree.
2. Regenerated the registry with `savehumanity.ids.write_registry`. Test suite now passes:
   447 passed, 3 xpassed.
3. Ran `run-demo` as a smoke test. It appended synthetic `seed-nba-*` / `seed-wbb-*` rows to
   `data/evaluations.jsonl` and touched `data/savehumanity.sqlite3`. Those are seed-fixture
   rows, not real market data, so they were reverted and not committed.
4. `auth-check`: `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` are not set in the sandbox.
   No Kalshi demo request was made. Read-only auth must run in GitHub Actions
   (`kalshi-auth-check` workflow) once the repository secrets are confirmed present.

## Not done in this session (open items for review)
- No live demo trades were placed. Requires the KALSHI secrets in the sandbox or in Actions.
- The GitHub Projects v2 board could not be created with the current token (see LIMITATIONS
  L4 and PROJECT_BOARD.md); coordination is on Issues with status labels.
- Full task list in the request (per-event 10-gate reports, live 24/7 tracking, injury PDF
  diffing, etc.) is only partly covered by existing modules; this session did not change them.

## Verification
- `pytest tests/` → 447 passed, 3 xpassed (Python 3.11, cryptography + pytest installed).
- No secrets were written to the repository.
