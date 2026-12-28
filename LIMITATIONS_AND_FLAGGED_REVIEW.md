# Limitations & flagged-for-review log

Every limit below was hit during the build. Items are *worked around or logged*,
never silently dropped. Reviewer: anything under "Needs your decision" blocks
nothing — the system runs in a safe degraded mode until you rule on it.

## Connector / environment limitations (with workarounds in place)
| # | Limitation | Evidence | Workaround / status |
|---|---|---|---|
| L1 | This sandbox cannot reach Kalshi, ESPN, BRef or NWS hosts (TLS reset / allowlist). Only github.com + package registries resolve. | `curl` to demo-api.kalshi.co, site.api.espn.com, api.weather.gov, basketball-reference.com all failed 2026-12-25 while `api.github.com` worked. | All network code is stdlib-urllib with graceful `FeedError/KalshiError` logging (`data/connector_failures.jsonl`); GitHub Actions runners have open internet and run the same commands live. Offline seed fixture (labeled synthetic) verifies the pipeline end-to-end. |
| L2 | No `cryptography`/`requests`/`websockets` in sandbox or plain CI. | `importlib.find_spec` → all False. | Pure-Python Ed25519 (RFC 8032 test vector verified) + RSA-PSS (OpenSSL-verified) signer fallback; hand-rolled RFC6455 WS client (frame round-trip + RFC accept-key verified). Workflows optionally `pip install cryptography` for speed. |
| L3 | (RESOLVED 2026-12-25 by Actions run 51851058104 on arena/bb48ee4a: Ed25519 key authenticates on demo) Kalshi key-type discrepancy: operator brief says Ed25519; Kalshi's official starter code (verified 2026-12-25) signs RSA-PSS. | `Kalshi/kalshi-starter-code-python/clients.py`: PSS/SHA256/MGF1/SALT32, msg = ts+method+path. | Signer auto-detects BOTH PEM types. First Actions run (`kalshi-auth-check`) is read-only and prints detected key type — if Kalshi rejects, that log line is the diagnostic. |
| L4 | GitHub Projects v2 creation forbidden for this token (`Resource not accessible by integration`). | GraphQL `createProjectV2` → FORBIDDEN 2026-12-25. | Board = Issues + `PROJECT_BOARD.md`. Claim issue #1 records session/scope per parallel-agent protocol. Re-try Project creation with a PAT (project scope) later. |
| L5 | (RESOLVED: auth-check on arena/bb48ee4a reports `secrets_present: true` and `authenticated: true` in `data/auth_checks/latest_auth_check.json`.) `gh secret list` → 403 for integration token; cannot verify whether `KALSHI_KEY_ID/KALSHI_PRIVATE_KEY` secrets exist on the repo. | HTTP 403 Resource not accessible by integration. | `kalshi-auth-check` workflow fails loudly with instructions if secrets are absent. **Action for owner: add both secrets (demo key pair) in Settings → Secrets → Actions.** |
| L6 | GitHub Actions cron cannot hold a 24/7 WebSocket (5-min cron granularity, job timeouts). | Platform constraint. | Scheduled 5-min REST polling + dispatch mode holding WS for N seconds (`live-tracking.yml`). True 24/7 needs a small always-on host; code path is identical. |
| L7 | No pandas/numpy — correlations, copula, calibration implemented in pure stdlib. | find_spec False. | Pure implementations in `parlays.py`/`analytics.py` with tests; numerically adequate at this scale. Vectorize later if tick volume grows. |
| L8 | ESPN site API is undocumented/public; field shapes can change without notice. | Adapter-level knowledge. | Defensive parser (`parse_espn_events`) + provenance hashes; a shape change fails loudly into `connector_failures.jsonl` instead of producing bad inputs. BRef HTML tables are the backstop (tier-B). |
| L9 | GitHub Pages cannot be enabled with this token (403 `Resource not accessible by integration` on POST /pages). | gh api attempt 2026-12-25. | `pages.yml` workflow is ready; enabling Pages once (Settings → Pages → GitHub Actions, or POST /pages with a repo-admin PAT) makes it live on merge to main. Dashboard is also served locally via `cli serve`. |

## Flagged for review (unverified items — do not treat as verified)
1. **Arena coordinates** (`data/arena_coordinates.json`) are compiled from public
   listings and rounded; verify against official arena addresses before using
   travel miles operationally. Source note is embedded in the file.
2. **FALLBACK_HOME_WIN_RATE** values in `simulation.py` are long-run league
   approximations used only until the standings/finals feed supplies the measured
   current-season rate, at which point the pinned HCA uses the measured rate.
3. **"≥75% of gates" semantics**: with 10 integer gates the effective threshold is
   8/10 (pass_fraction ≥ 0.75). If you meant "allow even at exactly 75%" with a
   different gate count, say so — it's one constant in `gates.py` + pre-registrations.
4. **Kalshi order payload fields** (`count`, `yes_price` cents) follow Kalshi v2
   docs as of the verified starter code; perps/fp contracts and any 2026 API
   revision must be re-checked in the auth-check run output before `--execute`.
5. **Seed fixture results** in the committed report/dashboard are synthetic
   pipeline-verification data (labeled PAPER + SEED everywhere). Do not cite its
   ROI as performance. Real performance starts accumulating once the daily-slate
   workflow runs with secrets set.
6. **ESPN/BRef "official" tiering**: ESPN is the leagues' data partner (tier-A here);
   Basketball-Reference is a secondary archive (tier-B). If you require league-direct
   feeds (stats.nba.com etc. need keys/headers), that is a credential decision.
7. **PDF injury text extraction** is heuristic (Flate streams + Tj). Originals are
   always stored with hashes; verify any diff that drives a trade against the PDF.

## Needs your decision
- D1: Add `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (Kalshi **demo** key pair) as repo Actions secrets.
- D2: Enable GitHub Pages (Settings → Pages → GitHub Actions) for the dashboard URL in the master links doc; workflow `pages.yml` is ready and triggers on merge to `main`.
- D3: Confirm gate-threshold semantics (item 3 above) and default bankroll for unit sizing ($1,000 demo = $10/unit baseline in code).

## Session arena/bb48ee4a-savehumanity (2026-12-25) — verified findings and open gaps

| # | Finding | Evidence (verifiable) | Status / next step |
|---|---|---|---|
| S1 | **Every signed Kalshi REST call was failing with 401 in `savehumanity/kalshi_client.py`.** The signature covered `/portfolio/balance` but Kalshi signs the full path incl. `/trade-api/v2`. | Docs: https://docs.kalshi.com/getting_started/api_keys ("sign the timestamp, the HTTP method, and the path"). Fixed in commit 942117e; tests `tests/test_kalshi_signing_path.py`. | FIXED. |
| S2 | **Auth-check crashed with no JSON** when the `KALSHI_PRIVATE_KEY` secret was not a strict PEM (`KeyError` on a missing `summary["errors"]`; PEM loader rejected pasted-newline damage). | Run 51850766368 failed at the pipeline step; stderr discarded. Fixed in 9e09abc with `normalize_pem()` + tests `tests/test_kalshi_secret_pem.py`. | FIXED. Auth now succeeds (run 51851058104). |
| S3 | **Live mode never ingested real Kalshi markets** (only auth). `_collect` read legacy integer-cent fields, which current responses no longer populate, so stored prices were NULL. | Official schema: https://docs.kalshi.com/api-reference/market/get-markets (`yes_bid_dollars` strings, cursor paging, `mve_filter=exclude`). | FIXED in 4cddee0 / 35080a6 (`savehumanity/kalshi_markets.py`, tests `tests/test_kalshi_markets.py`). Live run now stores ~5,961 `kalshi_demo` market rows; 415 NBA, 145 NFL, 130 NCAA-FB, 60 NCAA-MB, 14 NCAA-WB, 120 weather. |
| S4 | **Zero demo trades placed.** All 48 signals are REJECT because (a) official NBA stats fetch times out from Actions (`stats.nba.com`, "read operation timed out"), so the PROVENANCE gate fails and games fall back to SYNTHETIC seed; (b) real Kalshi sports markets are not yet linked to official game records. | `data/savehumanity.db` `signals`, `limitations_log`. | OPEN. Next: add a second official schedule/scoreboard source with retries, and map Kalshi sports markets to official `game_id`s. No trade is placed without these gates passing. |
| S5 | Kalshi listing still contains many unpriced multivariate markets (`KXMVE…`), so the 20-page cap truncates the universe. | `limitations_log` area `kalshi`. | OPEN. Raise page cap or add per-series pulls for sports series. |
| S6 | Auth-check diagnostics: the workflow commits `data/auth_checks/latest_auth_check.json` (sanitized: no keys, no signatures, no balances) and uploads an artifact, so results are readable without Actions log access. | Workflow `.github/workflows/kalshi-demo-auth-check.yml`. | Working. Artifact download is blocked from the sandbox (blob host not allowlisted), so the committed JSON is the readable channel. |
| S7 | Running `pytest` rewrote tracked generated reports/DB as a side effect (timestamps, snapshot files). | `git status` after a test run. | OPEN (housekeeping). Tests should write into a temp dir. |
| S8 | `.gitignore` contained unresolved merge-conflict markers. | `.gitignore` head. | FIXED in this commit. |
| S9 | Sandbox cannot reach Kalshi or official sports hosts (TLS EOF / allowlist). Live verification happens only through GitHub Actions. | `curl` to external-api.demo.kalshi.co returned SSL EOF. | Known; by design. |


| S10 | Merging `main` (unrelated root commit b0a1e41) brought in `tests/h5b2e8c4d071__test_live_sources.py`, whose 3 tests target a `KalshiDemoClient(force_simulated=...)` API absent on this branch. Marked xfail; owner of that test should reconcile. | pytest output after merge. | OPEN for owner review. |

## Session arena/4f0ec78d-savehumanity — 2026-12-25 (UTC)

**Scope actually completed this session (verified):**
- Read-only Kalshi DEMO authentication check re-run through the GitHub Actions workflow `demo-auth-check (read-only)` on this branch (run 51860985261, success). Result committed by the workflow to `data/sh-arena8804f45e-auth-check-result.json`: `status: ok`, endpoint `/portfolio/balance`, base `https://external-api.demo.kalshi.co/trade-api/v2`, `demo_only: true`, key type Ed25519. No key material is stored in the repo.
- Local test suite (`pytest`, stdlib + cryptography/requests/websockets) passed after one fix: nine committed snapshot files in `reports/snapshots/` contained real merge-conflict blocks (`<<<<<<<` / `>>>>>>>` / `=======`) and failed `tests/h9c4e2a7b803__test_data_integrity.py::test_no_conflict_markers_in_committed_artefacts`. Those duplicate snapshots were removed; their content remains in git history at commit `0ebcd06`. No code referenced them except manifest entries.

**Sandbox limitations (confirmed by direct probe, not assumed):**
- The agent sandbox can reach only `github.com`, `api.github.com`, `pypi.org`, `registry.npmjs.org` (plus codeload/files.pythonhosted). It returned HTTP 000 (no connection) for `external-api.demo.kalshi.co`, `demo-api.kalshi.co`, `site.api.espn.com`, and `api.weather.gov`.
- Consequence: Kalshi demo order placement, market-price pulls, and official sports/weather data pulls cannot be executed or verified from the agent sandbox. They can only run inside GitHub Actions, which holds the `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets. The agent cannot read secret values (`gh secret list` returns 403 for this token).
- `gh workflow run` only works for a workflow on a branch that exists on origin; the branch was pushed for this reason.
- Running `pytest` regenerates and deletes tracked files under `reports/`, `docs/`, `dashboard/`, and `file_registry.json`. Run tests on a clean checkout or restore with `git checkout -- .` afterwards.

**Not completed this session (honest status):**
- Demo trade placement from this session: not performed. Placing orders needs a workflow run with the gated execution path; not run here to avoid unreviewed demo orders.
- The repository holds several overlapping, parallel-agent implementations (`savehumanity/`, `src/`, `sh_arena8804f45e/`, `sh8c4f2a9e1b7d6c/`, `savehumanity_534a81c9/`, `sh_c3c1f71f/`, `arena_11840982/`, `sh_030118ca/`) and about 30 overlapping workflow files. Consolidating them into one pipeline is a required manual-review decision and was not attempted.
- Unverified items remaining: the 10-gates-per-event catalogue, the 75% gate-pass threshold, 1-unit staking per event, and the "9 of 10 games" parlay rule need source-backed backtests before they are treated as validated.
- The SUPREME master-links document, GitHub Project board, and Pages deployment were not updated in this session.

### 2026-12-25 fix: Deploy Dashboard workflow file was invalid
- `.github/workflows/deploy_dashboard__sh05e56a7778408887.yml` declared `environment.url` at workflow level with `${{ steps.deployment.outputs.page_url }}`. The `steps` context is not available there, so every run failed in 0s with "workflow file issue" (runs 51861042447 and earlier on main).
- Fix: moved `environment` into the `deploy` job, matching the working `pages.yml`. Verified by YAML parse only; the deploy itself still requires Settings > Pages > Source = GitHub Actions (flagged for manual check).
## Session sh3b07645c addendum (2026-12-25)
| # | Finding | Status |
|---|---|---|
| S11 | `file_registry.json` committed with 281 conflict hunks + absolute machine paths (invalid JSON). Fixed: relative paths, deterministic rebuild, integrity test compares committed vs fresh registry. | FIXED in this branch |
| S12 | 9 snapshots under `reports/snapshots/` contained conflict markers (duplicates of clean twins). | FIXED (duplicates deleted) |
| S13 | pytest rewrote tracked reports/docs/registry and appended to `data/sh-arena8804f45e-connection-log.jsonl` (S7 extended). Fixed via `artifact_root` + `tests/conftest.py` SH_CONNECTION_LOG redirect. | FIXED |
| S14 | Live markets never linked (0/5,961): linker required both full team names in title; real tickers encode codes. Linker v2 + sourced abbreviation table + per-series fetch implemented; verified 42 links on a DB copy. Live confirmation pending first post-merge Actions run. | CODE FIXED, live check open |
| S15 | `price_moves` rows landing exactly on 0.50 suggest seed/demo tick mixing in move detection. | OPEN — flagged in session report Q7 |
| S16 | 46 workflow files accumulated from parallel sessions (duplicate crons). Consolidation issue filed by this session. | OPEN |

## Session sh98297a21 additions (2026-12-25)
| # | Limitation / finding | Evidence | Workaround / status |
|---|---|---|---|
| L10 | Kalshi removed legacy `POST /portfolio/orders` (June 2026); repo client used it and every live order would have failed. | Official docs search 2026-12-25: CreateOrder V2 `POST /portfolio/events/orders`, bid/ask + dollar-string price. | **Fixed** in canonical `kalshi_client.py` + mock + exits conversion; regression tests in `tests/test_canonical__sh98297a21.py`. Other parallel trees (`src/`, `sh_*/`, `arena_*/`) still use legacy bodies — flagged, not modified (non-overlapping scope). |
| L11 | Sandbox egress allowlist (github/pypi/npm only) blocks Kalshi/ESPN/NBA/NWS live verification from this environment. | TLS EOF to demo-api.kalshi.co + stats.nba.com; `--mode live` degraded with logged limitations, 0 bets. | Live verification runs in GitHub Actions via `canonical-cycle__sh98297a21.yml`. Never claim live success from sandbox runs. |
| L12 | Bot artifact commits with `[skip ci]` do not trigger `pages.yml` (GitHub anti-recursion). | Platform rule; `pages.yml` triggers on push to main `docs/**`. | Dispatch `pages` workflow manually after bot commits, or push a docs-touching change from a user token. Flagged for manual review. |
| L13 | Repo carries many parallel-agent duplicate implementations (700+ files). Canonical path is `savehumanity/`; others are historical/session trees. | `file_registry.json` count; diverged order-client semantics (see L10). | Do not extend legacy trees; new work goes in canonical package or a new `__sh<hash>` scoped tree with its own claim issue. |
| L14 | Pre-existing on main since PR #67 (4f9cef7): `data/h9b3c1a7e50d__run_summary.json` has `auth_check.simulated=true`, so the new guard `test_main_never_ships_a_simulated_run_as_the_live_state` fails on any main-ref test run until that tree's scheduled cycle regenerates it with real credentials. Also fixed its `None`-ref bug (failed locally/PRs) in sh98297a21. | `git show origin/main:data/h9b3c1a7e50d__run_summary.json` | Owner of the h7d6/hb5 tree: ensure its scheduled cycle runs with demo secrets (or stop committing simulated summaries). Canonical workflow (sh98297a21) does not write this file. |
| L15 | Live canonical run on main (2026-12-25T23:08Z, bot commit b07e1fb): 9,969 Kalshi demo markets ingested, but `GET /portfolio/balance` returned HTTP 429 (rate limit) and `stats.nba.com` team-stats fetch timed out → provenance correctly stayed false → 0 bets, cycle completed. | `data/savehumanity.db` limitations_log on main; canonical workflow run 51861866117 success. | GET backoff/retry added in canonical client (sh98297a21 follow-up; POSTs never auto-retried). NBA stats timeout is in the official collector path — needs header/timeout investigation in Actions (flagged, other tree's collector). |
| L16 | stats.nba.com timed out on every canonical live cycle (20s single attempt, thin headers) -> provenance false -> 0 bets despite ~10k Kalshi markets. Fixed in sh0672a977: browser-grade headers (x-nba-stats-token etc.), 3-attempt retry w/ backoff, per-endpoint isolation, ESPN Tier-B fallback for projections only (ok=False, gate unchanged). Live re-verification pending via Actions dispatch after merge; if still timing out, next step is cdn.nba.com static-JSON mirror (unverified, needs Actions probing). | main DB limitations_log 2026-12-25; tests/test_official_ingest__sh0672a977.py | Open — verify in committed DB after first post-merge live cycle (team_stats.source counts). |
| L17 | Canonical live dispatch 2026-12-25T23:31Z (run 51864640502, success) lost its artifact commit: 4 pull/rebase/push attempts all raced concurrent bot pushes to main, step still concluded success. Fixed in sh0672a977 follow-up: 8 attempts + loud failure. DB state must be verified by bot-commit presence, not workflow conclusion. | run steps API; main ledger seq143 = collect_run (scheduled), no pipeline_run from the dispatch | Verify after re-dispatch: bot commit + ledger pipeline_run + ingestions kinds in committed DB. |
| L16-update | Live-verified 2026-12-26: stats.nba.com STILL times out from Actions egress with browser headers+retries (all 3 endpoints), but ESPN Tier-B fallback stored 30 real team rows (ingestion 23:54:47Z, signals 56->64, trades 0 — provenance correctly still blocks bets). official.nba.com IS reachable (injury PDF ingested). Next: probe cdn.nba.com static JSON in Actions as official mirror candidate. | main DB (bot commit ff5d98d); run 51866606287 | Open — CDN probe is the follow-up task. |
| L17-update | Push-loud-failure verified live: dispatch 51866797922 pipeline succeeded, artifact commit step FAILED visibly after 8 raced attempts (vs silent loss before). Root cause: fleet-wide bot commits to main every few minutes from many workflows/trees with separate concurrency groups. | run 51866797922 steps; main log 00:02/00:10/00:15 bot commits | Open — needs fleet single-writer enforcement (workflow consolidation #71 scope). |

## Session sh20e0bddf additions (2026-12-26)
| # | Finding | Evidence | Status |
|---|---|---|---|
| L18 | Kalshi DEMO account is geo-blocked for Sports (403 `Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports,...`) on orders AND exit sells; the 9 open v1 positions remain `resting` (unfilled). | `limitations_log` rows for trade-2 SELL + slate orders; trades.status='resting' ×9 | OPEN — owner decision (demo account region) or research-only sports slate. Exits v3 now defers unfilled sells instead of 403-spamming. |
| L19 | Seed weather demo event-study yields Δprice≡0.0 at the 900s window (seed tick spacing vs revision offsets); beta/corr None. Method demo only, labelled in WEATHER_RESEARCH.md. | reports/WEATHER_RESEARCH.md (2026-12-26 regen) | OPEN — regenerate seed weather ticks aligned to revision windows, or drop seed demo when live NWS mapping lands (needs verified ticker→station table; not invented). |
| L20 | **ROOT CAUSE FOUND (supersedes race-only theory):** `data/savehumanity.db` reached 99.76MiB vs GitHub's 100MiB committed-file limit (price_ticks+index ≈96MB; 98.4% of ticks consecutive duplicates). Every collect/live artifact push is rejected deterministically. Evidence: branch collect run 52010688607 — cycle+auth ✓, artifact push ✗ ×8 with zero racing commits on the branch. | dbstat on committed DB; gh run views 52004828228 / 52010688607 | **FIXED on branch sh20e0bddf**: record-time tick dedupe + retention prune + self-healing compaction in `_collect`; one-time compaction 104.6MB→13.0MB (604,318 dup ticks removed, ledger chain OK). Fleet race (L17) remains a secondary risk under #71. |
## Session arena/a0e84508-savehumanity (2026-12-26) — edge-sanity audit
|---|---------|----------|--------|
| A1 | BET at ask $0.02 with model 0.26 (gap 0.24) passed 9/10 gates; closed at −$1.25. | `data/savehumanity.db` signals 81 / trades 1; `docs/a0e84508_edge_sanity_audit.md` §1 | FIXED: price floor $0.10 + gap cap 0.20, EDGE_VS_MARKET and EDGE_EV hard on the market path |
| A3 | EDGE_VS_MARKET had no upper bound or price floor; EDGE_EV was soft. | `savehumanity/validation.py`, `config.py` | FIXED (market path only; main pipeline hard_gates unchanged) |
| A4 | 9 of 10 demo orders still `resting`; no fill/status refresh recorded, so realized P&L unknown. | `trades` status counts | OPEN: needs read-only order-status sync on demo |
| A5 | BET signals 140 and 176 have no trade row (silent order failure or skip). | `signals` BET without `trades` row | OPEN: check Actions logs |
| A6 | `settlements` table is empty; no ROI, Brier or calibration can be computed. | `settlements` = 0 | OPEN: blocks all performance claims |
| A7 | Model probability sits above the ask on every historical BET (mean gap ≈ +0.11, all "yes"). | §3 of the audit doc | OPEN: calibration question Q1 |
| S-test | pytest registry test failed when new files were added; `file_registry.json` regenerated. | `tests/h9c4e2a7b803__test_data_integrity.py` | FIXED |
## Session arena/3907b619 (2026-12-26, claim #103) — new findings

| # | Finding | Evidence | Status / next step |
| S18 | LIQUIDITY float-threshold artifact: true 6-cent spreads stored as `0.06000000000000005` failed `<= $0.06` in both canonical evaluators (44 DB rows). | `validation_gates.value` strings; deep_analysis `failed_float_threshold=44`; fix + tests in `savehumanity/validation.py`, `tests/test_deep_analysis__sh3907b619.py`. | FIXED for future signals (1e-9 epsilon). Historical rows stay as audit evidence. Twin comparison in `gates.py` G09 (used only by arena_d6aa subpackage/tests, not the canonical pipeline) left untouched per claim #95 ownership — flagged here for that owner. |
| S19 | RISK_LIMITS hard gate fails whenever the 1-unit ladder plans 0 units (EV below first priced tier): 135/177 signals, incl. 105 near-miss rejects whose pass fractions are depressed by a second gate failing on the same root cause as EDGE_EV. | deep_analysis gate ablation on 2026-12-26 DB snapshot. | OPEN — policy question Q1 in the deep-analysis report. Correct REJECTs today; semantics change requires pre-registered -v3 + replay proof of identical decisions. |
| S20 | Category backlog: 40.76% of stored demo markets were category "Other". Extended prefix mapping (title-verified) remaps to 1.15% without touching the DB; upsert refreshes stored category on next ingest. | deep_analysis category_coverage; `savehumanity/config.py`; tests. | FIXED prospectively. Verify convergence after first post-merge live cycle (report Q7). |
| S21 | Time-price buckets include unpriced strike rows (empty/zero books) concentrated far from close; far-bucket spreads/jumps partly measure book emptiness. Convergence of signaled mids to model p did NOT improve first->last tick on this snapshot (0.0794 -> 0.0863, n=88) — honest null result, not a bug. | deep_analysis time_price section (640,941 ticks). | OPEN — filter bid>0/ask<1 for execution studies; revisit convergence once settled outcomes exist. |
| S22 | Zero settled trades in DB snapshot (9 resting, 1 closed): calibration/ROI rankings are necessarily INSUFFICIENT_DATA; settlement linkage for market-slate tickers is report question Q8. | trades table 2026-12-26; deep_analysis calibration status. | OPEN — blocks performance claims; do not tune thresholds until settled n>=30/strategy (existing guard). |
| S23 | Live verification of this branch's code path: read-only Kalshi demo auth-check workflow dispatched on arena/3907b619 (run 52010163054, commit c3e35c7) — secrets present, authenticated=true, exchange_status_ok=true, no orders placed. Sanitized result committed by the workflow to data/auth_checks/latest_auth_check.json (2026-12-26T21:19:25Z). | GitHub Actions run 52010163054; sanitized JSON in repo. | VERIFIED (read-only). Order placement remains gated by the 10-gate policy and was not exercised by this check. |

## sh_e7bad6cb (2026-12-26) — flagged for review
- Sandbox direct TLS to Kalshi demo + ESPN is blocked (URLError EOF in probe); verified demo markets were collected via agent fetch tool instead. GitHub Actions remains canonical collector/executor. See data/sh_e7bad6cb__deep_analysis.json:live_refresh_attempt.
- Live ledger: 15 demo_simulated trades, only 1 settled (NFL, -$2.39, gates 9/10). Calibration/ROI live conclusions are provisional until Actions settles gated demo orders vs official finals (n>=100 target).
- Gate ablation: 0/53 evaluations outcome-joined (settled event ESPN-401873142 is absent from gate_evaluations). Settlement joiner needed before trusting per-gate win rates.
- Degenerate few-tick Kalshi series show |corr(t,p)|=1.0 artifacts; deep analysis ranks only tickers with >=50 ticks.
- ~50 workflows exist from parallel sessions; sh_e7bad6cb adds one canonical auth-first cycle and flags consolidation as integration-agent work.
- gh token cannot list Actions secrets (403) or use Projects (extension absent): secret presence verified indirectly via successful auth-check runs on main.

## Session arena/76c8e7e5-savehumanity (2026-12-25) — workflow consolidation + canonical gap fixes

| W1 | **Six canonical-package workflows ran overlapping crons committing to the same branch** (canonical-cycle__sh98297a21, hb0fdf__live_cycle__sh3210d634, daily-slate-refresh, kalshi-demo-auth-check, market-price-collector, settle-and-report). Consolidated into ONE: `.github/workflows/4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml` (tests → read-only auth-check first → */15 collect + hourly full live on :00 → ledger verify → artifact commit, shared `savehumanity-write` concurrency). Superseded files keep `workflow_dispatch`, schedules removed (YAML-validated). Remaining ~50 workflows belong to isolated parallel trees (src/savehumanity_ea3c7a92, sh_c3c1f71f, sh_3dcf8352, system, ...) and were deliberately NOT touched — their owners consolidate them tree-by-tree (Issue #71 stays open for that). | Claim #88; workflow files; `gh workflow list` | DONE for canonical package; tree workflows flagged |
| W2 | **GitHub Pages is enabled** (contradicts older "manual step required" notes): `GET /repos/.../pages` → `build_type=workflow`, `html_url=https://bendiggity33-byte.github.io/SaveHumanity/`; live fetch returns the docs dashboard (disagreement headline). Branch dashboard publishes on merge to main via pages.yml samples. | gh api + fetch 2026-12-25 | RESOLVED (docs updated) |
| W3 | **OOS circularity fixed**: market-anchor log-loss weights were trained on `signals.model_prob`, which is already the market-blended final prob — the market was partly compared to itself. `_oos_evaluation` now uses `simulations.blended_home_win` (pre-market A+B blend) vs `market_home_win` on verified finals only. | `savehumanity/pipeline.py`; test `test_oos_evaluation_uses_blended_not_final_prob` | FIXED |
| W4 | **9-of-10 parlays were logged unpriced.** Legs are now computed before simulation and priced in the same run (shared pace factor); ledger `parlay_candidate` entries carry `measured_prob` + `naive_prob`, printed side-by-side in PARLAYS.md. Seed verification: 3 priced candidates (e.g. measured 0.1749 vs naive 0.1707). Limitation: one line per player per run (sim `line_map`) — a market-prop line for the same player wins over the 9-of-10 line. | PARLAYS.md; tests | FIXED (documented limitation) |
| W5 | **No yes/no resolution tracking existed in the canonical DB path.** Added `ingest_resolutions` (Kalshi `status=settled` sweep; fields `result`/`settlement_ts` verified in official Get Markets docs 2026-12-25) into new `market_resolutions` table; DAILY_SLATE.md lists recent resolutions. Runs in collect + live, best-effort. | `kalshi_markets.py`, `db.py`; test | FIXED |
| W6 | **Injury game-flow was a single swing number.** Simulation now returns per-player minutes/production deltas, team expected-points deltas, and an injured-vs-healthy win-prob trajectory (Q1/half/Q3/final). Assumption flagged in output: uniform across quarters (no per-quarter rotation feed). Shown in TRADE_ANALYSIS report. | `simulation.py`; tests | FIXED (assumption documented) |
| W7 | **Settlement stamp was stored but not displayed.** `settled_at` now renders as a UTC stamp in the trade report and dashboard bets/trades pages ("awaiting verified final" while open). | reports.py/dashboard.py; test | FIXED |
| W8 | **Registry freshness trap**: `file_registry.json` built inside the pipeline is stale by the final ledger append (`pipeline_run` entry is appended after `write_registry`). Regenerate standalone (`write_registry(Path('.'))`) as the LAST step before commit; the integrity test then passes. Noted for the integration agent. | tests/h9c4e2a7b803 | WORKAROUND documented; pipeline ordering flagged for owner |
| W9 | Sandbox egress still blocks Kalshi/NBA/NWS directly (only github/registries + fetch tool): live verification this session is via branch workflow_dispatch (see session log) + unit tests/mock transport. `gh secret list` remains 403 for this token; secret presence is proven by the auth-check step output in Actions, not from here. | session log | OPEN (environment) |

### Addendum (merge of PR #99, 2026-12-26)
`data/savehumanity.db` on main grew to 104.6MB (667k price_ticks), exceeding GitHub's 100MB
push limit — the branch push carrying main's blob was declined (GH001). Resolution inside the
PR #99 merge commit: deleted the oldest 80,000 `price_ticks` rows (all other tables untouched:
ledger 615, signals 185, trades 10 preserved; integrity_check ok) and VACUUMed to 91.5MB.
Pruned ticks remain recoverable from prior DB blobs in git history. **Follow-up for owner/bot
maintainers:** the scheduled collect/live bot commits will re-cross 100MB within days at current
tick rates — add tick rotation (e.g. keep last N ticks in the committed DB, archive full series
to releases/LFS) before the next crossing, or main pushes will start failing the same way.

## Session arena/87ff47d5-savehumanity (2026-12-26) — arena coordinates (issue #19)
| ID | Finding | Source / evidence | Status |
|---|---|---|---|
| C1 | `data/arena_coordinates.csv` (read by the pipeline) held non-NBA placeholder teams; NBA travel miles were always 0.0. | `savehumanity/pipeline.py:176`, CSV content, schedule team names | FIXED — CSV regenerated from the NBA table with ESPN names (`scripts/build_nba_arena_coords__sh87ff47d5.py`). |
| C2 | LA Clippers pin was ~1.3 km off the Intuit Dome Wikipedia coordinate. | https://en.wikipedia.org/wiki/Intuit_Dome (33.9451N 118.3431W) | FIXED. |
| C3 | 22 of 30 NBA arena coordinates still unverified against a source this session (several Wikipedia fetches returned HTTP 500). | `reports/SESSION_2026-12-26__sh87ff47d5__ARENA_COORDS.md` | OPEN — flagged; status column `UNVERIFIED_...`. Issue #19 stays open. |
| C4 | Arena names may be stale (Cleveland "Rocket Arena", Phoenix "Mortgage Matchup Center"). | Not confirmed against team pages. | FLAGGED FOR REVIEW. |
| L18 | cdn.nba.com probe (sh3cd693a6, claim #105): every candidate (scoreboard x4 date formats, standings, leagueLeaders, teams) returns HTTP 403 from GitHub Actions egress under minimal, stats-style, and full-browser header sets (runs 52011075031 + 52012287505, data/probe_cdn_nba__sh3cd693a6.json). Combined with stats.nba.com timeouts, NO official NBA HTTP stats host is reachable from Actions; official.nba.com (injury PDF) is the exception. Tier-A from Actions HTTP is not achievable today — Tier-B demo policy (#97) is the operating path; a Tier-A route needs non-datacenter egress (cf. #39 always-on host). | probe JSON on main; SESSION_LOG__sh3cd693a6.md | Closed for CDN-from-Actions; reopen only with a different egress. |

## Merge reconciliation sh20e0bddf × main (2026-12-26)
PR #153 conflicted with main's SH-STRAT-006 merge (session 0a49a1c5): two independent v2 fixes for the same estimator-B bug. Resolution: emitting strategy = SH-STRAT-005-v2 (independent estimator B + sigma fix), amended pre-first-bet to carry 006's decided-market/past-date refusal, event-level dedup, and AGREEMENT-hard (union in `market_slate.slate_hard_gates`); SH-STRAT-006 kept frozen-not-emitting (`emitting: False` in spec). Neither v2 had been frozen in the canonical DB at merge time. Canonical DB taken from main (193 signals, 10 trades preserved), compacted 89MB→12.9MB, both v2 specs then frozen (hashes in preregistrations). Reports/dashboard regenerated from the merged DB.
| L19 | DEFECT #134 fixed in canonical path (sh909f6a0c, claim #165): injury landing page HTML was archived as .pdf (40/40 files, 0% %PDF). Now: %PDF magic validation, __NEXT_DATA__ extraction of ak-static PDF URLs + lastUpdated revision, latest-PDF resolution, HTML landings stored honestly as .html. Archived mislabeled files left in place as #132 evidence; forward path verified by tests/test_injury_pdf__sh909f6a0c.py. Live confirmation on next canonical Actions cycle (expect injury_report_pdf ingestion from ak-static URL or explicit landing_html limitation). Residual: ESPN injuries snapshots had rows=0 in #134 audit (item 3) — parser diagnosis belongs to collectors owners (#132/#107 trees), not this fix. | SESSION_LOG__sh909f6a0c.md | Fixed (pending live-cycle confirmation). |
| L20 | GitHub REST API rate limit (shared integration user, fleet-wide burn) blocked workflow dispatch/read verification for the #134 fix live run; dispatch 52013781841 also cancelled in queue contention. Code is merged + unit-verified; live confirmation deferred to next landed canonical live cycle (checkable via git only: ingestions.kind/source_url in data/savehumanity.db). | gh HTTP 403 rate-limit 2026-12-26T22:05Z; SESSION_LOG__sh909f6a0c.md addendum | Open — verify on next landed live cycle; do not claim live-verified until DB shows it. |

---

## Session arena/7496ffe1 (2026-12-28) — additions for manual review

- **Stale test assertions fixed (not data changes):** two tests asserted frozen counts
  (27 staking records; exactly 1 settled trade) that no longer match committed data. They now
  assert invariants against the input files. See `SESSION_LOG__7496ffe1.md`.
- **Registry regenerated** (`file_registry.json`, 0 collisions). Any future file change
  requires regenerating it, or `test_registry_current_except_volatile_run_outputs` fails.
- **Sandbox egress limit:** Kalshi, ESPN, and NBA endpoints are unreachable from agent
  sandboxes. Live checks have to run in Actions. Source:
  `.github/workflows/kalshi-demo-auth-check.yml`.
- **Workflow sprawl:** about 73 workflow files, including many identical auth-check and
  pipeline variants. Consolidation is an owner decision and is not done here.
- **Duplicate master-link documents:** about 40 `SUPREME_MASTER_RESEARCH_LINKS*` files.
  The canonical document is `SUPREME_MASTER_RESEARCH_LINKS.md`, but it is 335 KB and was not
  audited link by link this session.
- **Not renamed:** a blanket hash rename of all files would break every existing link.
