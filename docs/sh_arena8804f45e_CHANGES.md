# CHANGES — implemented improvements (audit trail)

Every entry states **what changed**, **why**, and **how it was verified**. This
is the append-only record the self-improvement loop writes to; dashboard
suggestions that are implemented get a line here.

## 2026-12-25 — initial build (session arena-8804f45e)

| # | Change | Why | Verification | Class |
|---|---|---|---|---|
| C-01 | Pure-Python RFC 8032 Ed25519 signer with `cryptography` fast path | sandbox has no `cryptography`; demo auth must still work | reproduces RFC 8032 §7.1 test vector exactly (`tests/test_signing.py`) | verified |
| C-02 | Demo-only URL guard in `config.assert_demo_url` | hard requirement: never touch real money | `tests/test_demo_guard.py` asserts non-demo URLs raise | verified |
| C-03 | Read-only auth check before any order | "first run a read-only authentication check" | `pipeline.execute` returns paper status when check fails; covered by `tests/test_pipeline.py` | verified |
| C-04 | Deterministic client order IDs + seen-set | prevent duplicate orders | `tests/test_duplicates.py` | verified |
| C-05 | Ten gates per event with per-gate reason/evidence | gate reasoning must be auditable | `tests/test_gates.py` (count, 75 % rule, side pricing) | verified |
| C-06 | 75 % gate threshold (8 of 10) as the trade permission | explicit requirement | `tests/test_gates.py` | verified |
| C-07 | Two independent estimators; disagreement promoted to headline | avoids single blended rating | `tests/test_simulation.py` (B ignores A inputs) | verified |
| C-08 | HCA pinned to measured home-win rate | removes a free parameter | `tests/test_simulation.py::test_hca_pinned` | verified |
| C-09 | 1-unit confidence sizing standardised to a 6 % reference edge | comparable ROI across strategies | `tests/test_simulation.py::test_units_reference` | verified |
| C-10 | Parlay prints naive product beside ρ-priced value | correlation risk must be visible | `tests/test_simulation.py::test_parlay_prints_both` | verified |
| C-11 | Pre-registration frozen before first bet; refuses overwrite | pre-registration requirement | `tests/test_ledger.py::test_prereg_idempotent` | verified |
| C-12 | Hash-chained ledger with head anchor + tamper detection | tamper-evident picks | `tests/test_ledger.py::test_tamper_detected` | verified |
| C-13 | Hash-named, Windows-safe artefact filenames | collision-proof, downloadable on Windows | `tests/test_naming.py` | verified |
| C-14 | Projection and bet surfaces split in dashboard | explicit requirement | `tests/test_dashboard.py` (section ids, no shared table) | verified |
| C-15 | Evidence-class separation (`demo_verified` / `paper_unverified` / `backtest_synthetic`) | prevents synthetic results being read as edge | `tests/test_analysis.py` | verified |
| C-16 | Jump detection ≥ $0.10 with news search links, marked unverified | no fabricated causation | `tests/test_tracking.py` | verified |
| C-17 | Injury archive with timestamp + sha256 and consecutive diffs | revision tracking requirement | `tests/test_injuries.py` | verified |
| C-18 | Provenance + freshness gates wired into G01/G02 | "rebuild only after freshness gates pass" | `tests/test_gates.py` | verified |
| C-19 | Stale reports pruned (one current artefact per report slug) | avoids contradictory duplicates | observed: `reports/` holds one of each | verified |
| C-20 | demo-only workflow with secrets never echoed | no credential leakage | `tests/test_no_secrets.py` scans the tree | verified |

## 2026-12-25 — live-demo integration (after CI egress was available)

| # | Change | Why | Verification | Class |
|---|---|---|---|---|
| C-21 | Signed path now includes `/trade-api/v2` | every request returned 401 `INCORRECT_API_KEY_SIGNATURE` | read-only balance check → **200** in Actions | verified live |
| C-22 | Orders moved to V2 `POST /portfolio/events/orders` | legacy write → **410 `deprecated_v1_order_endpoint`** | accepted order → 201 + `order_id` | verified live |
| C-23 | V2 YES-scale mapping (buy YES = bid p, buy NO = ask 1−p) | V2 has one book; a wrong mapping is a money bug | unit tests pin all conversions incl. 1c/99c | verified |
| C-24 | Exchange-shard funding before ordering | `insufficient_shard_balance` (cash split by shard) | transfer 2→0 accepted; order then placed | verified live |
| C-25 | Balance parsing for dollar strings | `balance_breakdown` uses `"73.6864"`, not cents | unit test + live reads | verified |
| C-26 | Per-attempt UUID `client_order_id` (+ one retry on 409) | duplicate IDs answered `409 order_already_exists` even after cancel | two consecutive runs both accepted | verified live |
| C-27 | GET retries on 429/5xx + throttle, writes never retried | `429 too_many_requests` degraded a run | retry policy pinned by test | verified |
| C-28 | Official NBA injury PDF ingested | freshness gate needed a real feed | PDF fetched, statuses parsed per team row, diff + archive | verified live |
| C-29 | Discovery: pagination + `/events` + series probes | demo books are thin | 4.8k–7.6k markets enumerated; per-series quote counts recorded | verified live |
| C-30 | CI: shared write lock + rebase-retry, auth log separated | artefact pushes silently lost to concurrent writers | artefacts now land every run | verified |
| C-31 | Venue & execution evidence block in report + dashboard | results must be readable without logs | rendered in every report | verified |
| C-32 | Merge `origin/main` (`b0a1e41`) into `arena/8804f45e-savehumanity` | 2026-12-25 | Branch was `CONFLICTING` on 12 paths against `main`'s parallel sessions. This session's system was renamed to `sh_arena8804f45e` with namespaced artefacts (`data/sh-arena8804f45e-*`, `docs/sh_arena8804f45e_*.md`, `MASTER_LINKS_sh_arena8804f45e.md`, `README_sh_arena8804f45e.md`, `FILE_MANIFEST_sh_arena8804f45e.md`), our `pages.yml` deleted, cron moved to 6-hourly, and the 4 remaining add/add conflicts resolved in favour of `main`. Result: zero modifications/deletions of files `main` owns and both sessions' suites green (192 tests). Details in LIMITATIONS §12. |
| C-33 | Add `sh_arena8804f45e/scope.py`; scope manifest, link verifier and secret guards to it | 2026-12-25 | Repo-wide guards would otherwise fail on other sessions' prose/fixtures and on their non-hash report names. `build_manifest` now lists this session's 58 files (the repo-wide manifest is `main`'s `FILE_MANIFEST.md`); `tools/verify_links.py` checks paths/hash-names/manifest/secrets in that scope; the PEM guard is prose-aware and still fails on any complete key block anywhere. New `tests/test_scope.py`. |
| C-34 | Scope the read-only auth check's artefacts and tighten the guard split | 2026-12-25 | `tools/auth_check.py` + `demo-auth-check.yml` still wrote `data/auth-check-{log,result}.json*` — the one place the namespacing pass missed; they now write `data/sh-arena8804f45e-auth-check-*` and the two stray files were moved. The pipeline log moved to `$RUNNER_TEMP` so this branch no longer edits `main`'s `.gitignore` at all (it is now byte-identical to `main`, so main's frequent rewrites cannot conflict here). Secret guard split: vendor token formats are repo-wide, the `KALSHI_PRIVATE_KEY = "…"` line heuristic applies to this session's files only (other sessions print it in their docs). |

## Open proposals (not implemented — tracked, not claimed)

| ID | Proposal | Blocking reason |
|---|---|---|
| S-01 | Retire strategies with negative ROI | needs n ≥ 30 settled live trades |
| S-02 | Re-specify the most-failed gate | needs an out-of-sample slate |
| S-04 | Closing-line weight sweep (0.3 / 0.5 / 0.7) | needs settled demo trades |
| S-05 | Per-player minutes redistribution after injuries | needs player-level box scores |
| S-06 | WebSocket ticker_v2 streaming | needs a runner with egress |
| S-07 | Order-book depth / slippage model | needs live demo depth snapshots |
| S-08 | Maker-at-fair-value strategy for empty books (own pre-registration) | demo venue quotes nothing; changing the price gates needs a pre-registered rule |
| S-09 | Parse official team stats/schedule/standings into the model | pages are reachable from CI but not yet scraped; fixture slate still labelled synthetic |
