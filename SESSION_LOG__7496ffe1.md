# Session log — arena/7496ffe1-savehumanity (2026-12-28, UTC)

Base: `a81b7dbc6db26db0dafca109af13e7f3435879be` (main). Working branch only.

## What was done (verified)
1. **Test suite repaired.** Full run before: 5 failing tests. After: `1175 passed, 1 skipped, 3 xfailed, 4 xpassed`.
   - `tests/sh_5d218550__test_staking_standardization.py`: asserted 27 gate-evaluation
     records. The committed input `data/h34ffd845025__gate_evaluations.json` has 17 rows
     (git history: one commit, 17 rows). The frozen 27 was never true for committed data.
     Replaced with an invariant: records == input length.
   - `tests/sh_e7bad6cb__test_deep_analysis.py`: asserted exactly 1 settled live trade.
     The ledger now has 12 settled trades; the -2.39 settlement still joins to its trade
     via `pick_hash`. Assertion now checks that join rather than an exact count.
   - `file_registry.json`: regenerated with `savehumanity.ids.build_registry` (0 collisions).
     This fixed `test_file_registry_parses_is_relative_and_current` and
     `test_registry_current_except_volatile_run_outputs`.
2. **Kalshi DEMO read-only auth check (GitHub Actions, repo secrets).**
   Run 52195314294 on this branch (`kalshi-demo-auth-check.yml`, workflow_dispatch):
   `authenticated: true`, `exchange_status_ok: true`, `secrets_present: true`,
   timestamp 2026-12-28T00:30:40Z. No orders placed by this check.
3. Committed to this branch only; no other branch touched.

## Not done this session (honest scope statement)
- No new demo orders were placed by this session. Order placement is left to the
  existing canonical cycle, which applies the gates; this session did not add gates.
- Sandbox egress is limited to github.com, npm, and PyPI. Kalshi, ESPN, and NBA hosts are
  unreachable from the agent sandbox. All live data and trade checks run in Actions.
- The 10-gate-per-event, 75%-threshold, parlay, and 24/7 WebSocket requirements are
  already implemented in earlier sessions (see `reports/`). This session did not re-verify
  each of them end to end.
- Renaming every file to a hash-style name was not done. Content-addressed names already
  exist (`<12–16 hex>__name`); a blanket rename would break every link in the
  SUPREME_MASTER_RESEARCH_LINKS documents.

## Irregularities for manual review
- About 73 workflow files and about 40 `SUPREME_MASTER_RESEARCH_LINKS*` documents exist from
  parallel sessions. Several are duplicates. Consolidation needs the integration owner.
  See `LIMITATIONS_AND_FLAGGED_REVIEW.md`.
- The staking and deep-analysis tests had stale frozen counts. Their assertions were rewritten
  as invariants. The old counts were not copied from any committed data.
