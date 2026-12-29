# SESSION LOG — arena/24f09b77-savehumanity

Base `013891099f5f35b22238417342eac4e5cc3d3cc1`; claim #312; PR #327. Status: **LOCAL VALIDATION GREEN; INTEGRATION AND LIVE READ-ONLY VERIFICATION PENDING**.

## Ordered work log

1. Confirmed clean branch/worktree and distinguished canonical `savehumanity/` from the active legacy `src/core_*` runner path.
2. Ran the earlier full local baseline successfully; later collect-only refreshed 1,536 tests and was not represented as another full run.
3. Opened canonical DB and stored artifacts read-only; SQLite integrity was `ok`; no session-authored DB writes occurred.
4. Traced hard-coded NBA result labeling, abbreviation-only diffs/rest/history, substring market matching, ask/bid fallback, pair-based settlement, and repeated settlement append.
5. Verified `.github/workflows/cycle.yml` and `daily-settle-and-pages.yml` invoke the legacy runner; opened isolated claim #312 without touching canonical claimed modules.
6. Reproduced the stored defect: 48/48 wrong result league labels (29 NCAAF/15 NFL/4 NCAAWB), 19 shared abbreviations, all 48 linescores consistent, original snapshot hash unchanged.
7. Added regression tests and recorded 11 expected failures on the unmodified code.
8. Implemented pure identity/result/market/book primitives and wired league-scoped collection/features and exact-event, sequential-idempotent settlement.
9. Added second-stage hardening tests; recorded 4 expected failures before fixing partial price representations, wrong-leg settlement, missing linescores, and fractional scores.
10. Added an offline fake-client integration test: 0.40/0.42 book uses 42-cent ask, records complete identity, and settles exactly once with a valid hash chain.
11. Expanded focused validation to **41 passed**, including unittest-discoverable tests for the legacy workflow and portable audit-helper tests.
12. Built and ran three read-only audit scripts. Independent assertions verified corrected row identity, count partitions, duplicate arithmetic, and unchanged source hashes.
13. Market census: 37,472 rows; 1,805 valid numeric book shapes; 938 also future-close at audit; no NULL/one-sided pairs; four prefix mismatches all synthetic; 70/924 full-game rows linked.
14. Simulation census: 56 rows/4 games; full payload 16 distinct/40 excess; numeric payload 8 distinct/48 excess; every game `[13,1]`; all four numeric versions conflict, including 20,000 vs 6,000 sims.
15. Read canonical `pipeline.py` duplicate predicate without editing it. Recomputed duplicates excluding `id`/`ts` and separately excluding notes; preserved both interpretations for #293.
16. Queried Actions job/annotation metadata. Log-download routes failed at blob EOF; root cause remains unknown and no workflow was manually dispatched.
17. Ran the full suite after the initial implementation: only two registry-currency failures from intentional code edits; no behavioral failure.
18. Wrote session-scoped trade analysis, suggestions, limitations, master links, and this log. Shared canonical narratives and other agents' modules were not session-edited.
19. Regenerated `file_registry.json` and ran pre-merge full pytest: **1,567 passed, 1 skipped, 4 xfailed, 5 xpassed** in 117.73s, exit 0.
20. Ran pre-merge exact `unittest discover -s tests`: **136 tests passed** in 1.351s, exit 0. Other files emitted `ResourceWarning`s; no failures occurred.
21. Ran final pre-merge targeted registry/secret/focused validation: **57 passed, 2 xfailed**. Committed and pushed `eeb0b23`; opened isolated PR #327 and posted read-only handoffs on #277/#293/#305.
22. `main` advanced and the sole textual merge conflict was `file_registry.json`. Merged `origin/main` at `2b4677` into the current branch. Preserved the original audited snapshot and the newer main snapshot under session-scoped names, then regenerated both audits; the newer preserved snapshot independently showed 56/56 NBA labels and 55 league mismatches.
23. Merged-tree focused run including newly inherited main research tests: **51 passed**. Full merged-tree pytest: **1,577 passed, 1 skipped, 4 xfailed, 5 xpassed** in 119.07s. Exact unittest discovery: **136 tests, OK** in 1.273s. Source hashes and status were unchanged by the runs.

## Current validation / resume

- Session-focused: **41 passed**; merged-tree focused including inherited tests: **51 passed**.
- Merged-tree full pytest: **1,577 passed, 1 skipped, 4 xfailed, 5 xpassed**, exit 0.
- Exact `unittest discover -s tests`: **136 passed**, exit 0.
- Registry rebuilt at **2,436 entries, zero collisions**. Its final serialization preserves `main`'s key order to avoid formatting-only churn.
- PR #327 is the integration handoff. A later observed main commit (`8a6f049`) changed only the canonical DB and three unrelated live reports and was not absorbed into the validated merge.
- The original remote CI test-job root cause remains unknown because Actions log blobs returned EOF. Local behavioral and registry checks are reported separately from that remote result.
- Continue to prohibit network orders, real-money actions, manual workflow dispatch, session-authored canonical DB writes, and shared ledger writes during this audit.

See `data/checkpoint__sh24f09b77.json` for machine-readable state and exact commands.
