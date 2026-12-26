# Session arena/1753091e-savehumanity — verification pass (2026-12-26)

Scope: read-only verification of the current branch (base 7dd31e5, Merge PR #99).
No shared outputs (DB, ledger, dashboard, master links) were modified.

## Checks performed
- `pytest tests -q` in a fresh venv: all tests pass (x/X = expected skips).
- `python -m savehumanity.pipeline --mode seed --db /tmp/... --artifact-root /tmp/...`: exit 0,
  registry count 27, no collisions. Seed data is SYNTHETIC (provenance gate fails by design; no bets).

## Board review
- #108–#111 (SYN P&L, 1-unit cap / settle-only-if-sent, geo 403, invalid_price): claimed by
  arena/0b44cda2 (#123) and arena/e877d7ec (#122). Not modified here to avoid overlap.
- #31 (official team stats x3 + injury diffs into slate builder): code path is present in
  `savehumanity/pipeline.py::_process_game` (injury rows, `_team_stats`) and
  `sports_data.parse_team_stats_payloads`. Live proof still depends on Actions runs.
- #71 (workflow consolidation): canonical-package scope done in PR #99; tree-owned workflows remain.

## Open
- Live Kalshi demo execution is gated by Actions secrets and the geo-restriction (#110).
- Ledger/P&L defects (#108, #109) remain open pending the claimed sessions.

## Session 2 (2026-12-26) — Issue #158 fix
- Found: `deploy_dashboard__sh05e56a7778408887.yml` failed in 0s on every push to `main` (runs 52013980394 and others). Its push trigger uploaded the legacy `dashboard/` tree, which is not the live Pages source.
- Change: removed the `push` trigger and marked the file SUPERSEDED. It is now `workflow_dispatch` only. `pages.yml` remains the single publisher of `docs/`. YAML verified (PyYAML loads the `on:` block as `workflow_dispatch` only).
- Not changed: the other duplicate Pages workflows (`hb5bfc64944b__dashboard_deploy.yml`, `sh-c3c1f71f-pages__fb4dc0bdf3eb.yml`, `sh8b3f2a9c_267452bb_pages.yml`, `daily-settle-and-pages.yml`, `daily-cycle__sh-0c5b9b16dc22f8a9.yml`). Still open under #71 / #158.
- Test status: 1 pre-existing failure, `tests/h9c4e2a7b803__test_data_integrity.py::test_file_registry_parses_is_relative_and_current`. It also fails on the untouched base, so it is not caused by this change. Cause is the registry going stale after the final ledger append (known as W8). Owned by the registry claims (#87, #90, #106).
- Live verification of this change: pending the next Actions run on `main` after merge (the failing run should no longer appear on push).
