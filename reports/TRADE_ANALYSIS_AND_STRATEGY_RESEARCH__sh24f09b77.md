# TRADE ANALYSIS & STRATEGY RESEARCH — arena/24f09b77

Session: `arena/24f09b77-savehumanity`
Base: `013891099f5f35b22238417342eac4e5cc3d3cc1`
Claim: [#312](https://github.com/bendiggity33-byte/SaveHumanity/issues/312)
Validation status: **LOCAL_VALIDATION_GREEN; INTEGRATION AND LIVE READ-ONLY CHECK PENDING**

## Scope and execution safety

This session audited and changed only the executable legacy `src/core_*` path and new session-scoped helpers/tests/artifacts. `.github/workflows/cycle.yml` and `daily-settle-and-pages.yml` invoke `src/run_pipeline_sh2e0bb46dd28ff7bf0.py`, which imports the audited engine. Canonical `savehumanity/` collectors, settlement, pipeline, market-linking modules, canonical DB, shared ledgers, workflows, gates, thresholds, strategy specifications, and staking were not session-edited. The integration merge incorporates existing `origin/main` commits; the session-authored diff against merged `main` remains limited to the legacy files, session artifacts, and required registry metadata described here.

No network data collection, Kalshi authentication, workflow dispatch, real-money action, demo order, or fake order outside the offline fake-client unit test was performed. No ROI is claimed from this work.

## Verified findings

| ID | Finding | Evidence | Consequence / status |
|---|---|---|---|
| F1 | Every stored final result was labeled NBA regardless of its source event. | Original audited state, preserved at `data/league_identity_source_snapshot__sh24f09b77.json`, SHA-256 `475b3d7b54822d7f5388f3a4deb40854553796423935f7db5bcaab7243261ded`: 48/48 mismatches; actual leagues 29 NCAAF, 15 NFL, 4 NCAAWB. Old engine called `fetch_results_feed("NBA", events)`. | Fixed in the legacy forward path; read-only corrected derivations saved separately. During integration, the newer shared main snapshot was separately preserved and audited: 56/56 labeled NBA, 55 mismatches (30 NCAAF, 15 NFL, 4 NCAAMB, 6 NCAAWB; one actual NBA). See `data/league_identity_main_audit__sh24f09b77.json`. |
| F2 | Team diffs, rest, history, and measured home-win rate could pool different leagues by abbreviation. | 19 abbreviations occur in multiple leagues in the snapshot. Old diff `setdefault` was abbreviation-only; rest/history lookups lacked league. | Forward path now keys diffs by league and requires explicit league for rest/history/rate. |
| F3 | Settlement used `(away, home)` display-string joins and appended again on every run. | Old `settle()` had no event ID, league, market leg, final validation, or settled-key check. | New path requires exact event/league/teams/side/ticker identity, consistent numeric finals/linescores, unique client order ID, and sequential rerun idempotency. Legacy/ambiguous/tied records fail closed and are logged once per reason. No incorrect live settlement was demonstrated; the tracked legacy ledger had zero `trade` entries at census. |
| F4 | Market matching and execution pricing could use unverified identity or a one-sided quote. | Old matcher used substring presence; old pricer read cent fields only and used `yes_ask or yes_bid`, allowing bid fallback and missing spread. Stored raw payloads use dollar-string fields. | New matcher verifies series/event/date/teams/title/side and rejects ambiguity. Book validator requires active/open status, future close, two finite consistent sides, and uses ask. Exact code taxonomies only; uncertain aliases remain unmatched. |
| F5 | Canonical simulation history contains duplicates **and conflicting versions**. | Read-only `data/simulation_duplicate_audit__sh24f09b77.json`: 56 rows/4 games; each game has pipeline-key groups `[13,1]`. Full payload excluding `id`/`ts`: 16 distinct, 12 duplicate groups, 40 excess. Numeric payload excluding `id`/`ts`/`notes`: 8 distinct, 4 duplicate groups, 48 excess. Every singleton uses `n_sims=6000` versus 20,000 in the 13-row group; three games also differ in estimator B/disagreement/blend/final probability. | Handoff to #277/#293 only. No rows deleted or collapsed. Latest-per-game replacement is unsafe without conflict review and complete archive. |
| F6 | Raw market-screen counts conflate dead books, placeholder books, expiry, and identity. | Read-only `data/market_book_audit__sh24f09b77.json`: 37,472 rows; 1,805 valid numeric two-sided shapes, 7,399 ask≥1, 28,268 no positive ask; no NULL/one-sided pairs. At audit, 938 valid-shape rows also had future close and 867 had passed close. Latest retrieval was 19.89h old. Four ticker/event prefix mismatches were all explicit synthetic seeds. | Screening evidence only. The table has no exchange-status column, so `close_time_passed` is not called a verified closed status. |
| F7 | Full-game leg presence is not verified game linkage. | 924 full-game rows formed 462 two-leg candidate groups; 70 rows had `game_id`/`side_team`/`market_kind`, all NBA; 854 lacked `game_id`. | No home/away or complementary-economics inference without sourced club codes and exact event identity. Canonical linking owners retain scope. |
| F8 | Current Actions failure root cause remains unknown. | Jobs `162203298787`, `162202239116`, and PR-job `162213388471` failed their test steps. API/log download reached a blob host and failed with EOF; annotations contained only exit-code failure plus Node deprecation warnings. | Do not use old `data/ci-tests.txt` as the current cause. No workflow was manually dispatched. Local behavioral baseline and new focused tests are reported separately below. |

## Implementation

- `src/core_identity_sh24f09b77.py`: pure fail-closed result construction, numeric/linescore validation, exact trade-market identity, final matching, open/unexpired two-sided book validation, league-scoped measured home-win rate, and home-leg market selection.
- `src/core_sports_data_sh2affa59498d889357.py`: row-level source URL/retrieval timestamp and team IDs/names; results preserve each event's league; rest requires an explicit league.
- `src/core_engine_sh2869bdc8f33819f97.py`: league-scoped diffs/features/history; verified market/book path; ask-based pricing; complete event/strategy/gate/market metadata on trade and rejection records; exact-event settlement; schema-versioned settlement keys; verified-only OOS history.
- Existing gate thresholds, gate decision logic, strategy ID, estimators, simulation counts/seeds, and sizing functions were not changed. Recording gate evidence is not a gate change.
- Three reproducible read-only audits and offline tests were added under `scripts/`, `tests/`, and `data/` with the `sh24f09b77` session suffix.

## Validation evidence

- Original regression reproduction: **11 failed** on the unmodified legacy code, including wrong league labels, cross-league lookups, duplicate settlement, and legacy pair settlement.
- Second hardening reproduction: **4 failed** before the additional fixes (partial price representation, wrong market leg, missing linescores, fractional score).
- Current session-focused suites: **41 passed** (`test_league_identity__sh24f09b77.py` and `test_research_audits__sh24f09b77.py`). Merged-tree focused run including inherited main research tests: **51 passed**.
- Fake-client integration: 0.40 bid / 0.42 ask produced a fake order at **42 cents**, complete ledger identity, exactly one exact-event settlement after two calls, and a verified hash chain. No network or real order capability was used.
- Independent audit assertions passed for both preserved snapshots: every corrected row's league/teams/scores matches its source event; market count partitions sum to 37,472; simulation duplicate arithmetic and tolerance pair count (312) reconcile; source snapshot and DB hashes are unchanged.
- An initial full local run completed with only two registry-currency failures caused by the intentional code edits; regenerating `file_registry.json` resolved both.
- Pre-merge full pytest: **1,567 passed, 1 skipped, 4 xfailed, 5 xpassed** in **117.73s**, exit 0.
- Final merged-tree full pytest: **1,577 passed, 1 skipped, 4 xfailed, 5 xpassed** in **119.07s**, exit 0; rebuilt registry count 2,436 with zero collisions.
- Pre-merge exact legacy-workflow command `python -m unittest discover -s tests`: **136 tests passed** in **1.351s**, exit 0.
- Merged-tree exact unittest discovery: **136 tests passed** in **1.273s**, exit 0. Other files emitted `ResourceWarning`s; there were no failures and no source-hash or status changes.
- Final pre-merge targeted registry/secret/focused run: **57 passed, 2 xfailed** in **4.17s**. Final session diff against merged main contains only the two intended existing legacy code files, required registry metadata, and session-scoped files.

## Residual limitations — not claimed fixed

1. The corrected snapshot is a derivation from stored data, not a fresh ESPN/Kalshi fetch. Sandbox egress was not used to claim live verification.
2. ESPN remains labeled **Tier-B public feed**, not league-direct official. Exact identity and linescore consistency do not upgrade source tier.
3. Different ESPN/Kalshi club-code taxonomies are deliberately not guessed; valid markets can remain unmatched. Ties and legacy trades without complete identity remain unsettled pending explicit rules/migration.
4. Settlement idempotency is verified for sequential reruns only. Concurrent writer locking and workflow push races remain with #309/#297.
5. Pre-existing legacy risks remain flagged: abbreviation-based arena travel coordinates, `p_win_expected=0.5` history placeholder, hard-coded live `data_age_hours=0.05`, legacy tick collection pricing, stale order-endpoint documentation, and `_open_exposure_units()` returning zero. These require their owners; this session did not silently alter frozen strategy logic.
6. Canonical market status is absent; numeric shape + future close is not a tradability verdict. Stored quotes can be stale.
7. No new realized ROI, leaderboard promotion, calibration conclusion, or strategy threshold recommendation is supported by this audit.

## Reproduce

```bash
.venv/bin/python -m pytest -o addopts='' -q \
  tests/test_league_identity__sh24f09b77.py \
  tests/test_research_audits__sh24f09b77.py
.venv/bin/python scripts/league_identity_audit__sh24f09b77.py
.venv/bin/python scripts/market_book_audit__sh24f09b77.py
.venv/bin/python scripts/simulation_duplicate_audit__sh24f09b77.py
```

The audit scripts use read-only source access and write only their session-scoped JSON outputs. They perform no network calls or orders.
