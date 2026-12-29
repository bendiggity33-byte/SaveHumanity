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

## ROI ranking limitations (session arena/214a4f89, 2026-12-29)

| # | Limitation | Evidence | Workaround / status |
|---|---|---|---|
| R1 | The ROI ranking's binding constraint is **resolved sample size**, not method: 51 resolved of 297 stored signals. | `data/roi/signal_roi_latest.json` → `totals.resolved=51`, `pending=126`, `excluded_synthetic=120`. | No thresholds tuned. Pending signals are published as a queue and scored automatically as events settle; `scripts/h9b7e2d5c481__backfill_signal_resolutions.py` asks the demo API about the exact signalled tickers (50 candidates covering 126 signals) to stop finished events sitting unscored. |
| R2 | 120 stored signals are **synthetic fixtures** (`-SEED-` tickers or `SEED_SYNTHETIC` games) and can never settle. | Resolver `seed_excluded` count; 4 tickers × 15 signals carry real-looking tickers on synthetic games. | Excluded by rule and counted on the page, never scored as zero. Provenance gate already blocks bets on them. |
| R3 | Category coverage is narrow: signals exist for NBA/NFL/NCAA only. Weather/economics/crypto/culture have settled markets in the DB but **zero** signalled markets. | `reports/SIGNAL_ROI_RANKING.md` §13.0 (`Settled markets in DB` vs `Stored signals`). | Documented as the expansion target; no fabricated signals. §13.0 is the per-category to-do list. |
| R4 | `edge_vs_market` gate shows a **−20.4 pt** ROI edge (passing predicts worse ROI) and the $0.10–0.30 price band is −50.2%. Plausible shared cause: cheap longshots. | §11 and §7 of the report, n=51. | **Flagged, not acted on.** Editing a frozen pre-registration at n=51 would be overfitting; re-check at n≥100. |
| R5 | Single-contract ROI is not bankroll ROI: it answers "is there edge", not "what would the account have done". Cheap winners dominate any per-dollar ROI column. | Method section; §9 vs §2 of the report. | The ladder-weighted view stays in `reports/STRATEGY_LEADERBOARD.md`; §9 carries an explicit bias warning and §2 (P&L) sits next to it. |
| R6 | Fees are modelled from the published schedule (effective 2026-07-07), not observed fills; multi-contract penny rounding could differ. | `kalshi_fees__sh22b68fa5.taker_fee_usd` docstring + primary source URL. | Net ROI here is a floor for resting/maker fills and an approximation for taker fills; the fee module is tested against the schedule. |
| R7 | p-values are per-row and unadjusted for the number of groups examined (~30 rows at p<0.05 implies one expected false positive). BET-vs-REJECT is an unpaired comparison. | §11 / §5 of the report. | Labels are sample-size aware and ranked groups always outrank non-ranked ones; a paired/Bonferroni variant is on the next-session list rather than silently claimed. |
| R8 | The dashboard page is generated from an in-process connection, so its published `db.sha256` is absent (the CLI writes it). | `savehumanity/signal_roi.py::build(conn=...)` → `db.opened` says "caller-supplied connection". | Fingerprints still match; the authoritative hashed payload is `data/roi/signal_roi_latest.json` written by the CLI. |

### Flagged 2026-12-29 (session arena/214a4f89): synthetic rows inside the finals DB

`data/savehumanity.sqlite3` → `finals` contains rows whose `source` is
`SYNTHETIC (not official)`. Their team pairs match live Kalshi game rows on a *different*
date, so a relaxed date join ("same teams, ±1 day") would appear to settle **126 pending
signals** — using fiction. The shared resolver already refuses anything whose source does not
start with `https://site.api.espn.com`, and `tests/test_roi_rank__sh214a4f89.py` now pins that
requirement through `roi_rank`'s own path. **Do not "fix" the date matching to include these
rows**; the correct fix is to re-ingest official finals for 2026-12-27..29, which will resolve
those signals properly. Reported here so no future session mistakes the missing evidence for
a join bug.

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
| L21 | INCIDENT #182 reconciled (sh6e70c39b, claim #196): read-only Actions-egress listing (run 52195745299, full pagination 1,143 executed/12 pages, 0 errors) CONFIRMS 4 canonical sh- orders executed 2026-12-26T21:57:43-46Z by lost run 52013461482 (TORORL-26DEC26, INDDEN-26DEC27, CHAATL-26DEC26, CHAMIA-26DEC27) — none recorded in main DB. Two of the tickers also have earlier recorded resting trades (different sh- ids): duplicate demo exposure existed. Root cause (binary DB in git + multi-writer main → artifact pushes unresolvable) is #88's persistence fix; ledger append of the 4 orders is the integration owner's (main DB deliberately not edited by this session). Until fixed, live cycles can still lose artifacts while orders persist demo-side; cron-pause + pre-trade reconciliation pre-flight recommended on #182/#88. Evidence: reports/INCIDENT_182_RECONCILIATION__sh6e70c39b.md, data/reconcile_demo__sh6e70c39b.json. Also observed: pre-existing time-bomb failure in tests/test_market_slate_signals__sh685652bf.py (hardcoded 2026-12-27 future assertion) — other tree's file, flagged not fixed. | SESSION_LOG__sh6e70c39b.md | Reconciled (evidence complete); remediation owned by #88/integration. |
| L22 | #108-#111 takeover completion (shaff3a749, claim #227; #123 stale 32h): core fixes by sh0b44cda2 verified landed. Residuals fixed: SYN detector token regex (prefix tickers like SYN-T escaped reports+analysis detectors), dashboard realized-PnL aggregates and pipeline bankroll snapshot now exclude synthetic fixtures. Documented non-changes: legacy contracts_for_units semantics kept (sh0b44cda2 pinned design; #136 <=250 pin conflicts by design, live paths use order_plan); #136 xfail pins untouched — #108 pin additionally broken by its own fixture (games.away_team NOT NULL), equivalent strict tests in tests/test_defects108_111__shaff3a749.py; exits dollar-price snap-nearest accepted residual (≤half-tick). | SESSION_LOG__shaff3a749.md; tests/test_defects108_111__shaff3a749.py | Residuals fixed; pin disagreements flagged to #136/#123. |
| L23 | sh9531e0ea cycle: sandbox egress blocks Kalshi demo hosts (curl HTTP 000) and no KALSHI_* env in sandbox; live collection/orders run only in GitHub Actions with secrets. Local run correctly produced NO_CREDENTIALS verdict + DB-state reports with 0 orders; seed candidates all REJECT (stale + synthetic provenance + execution-not-ready hard gates fail). Secret presence cannot be listed with sandbox token (403) — verified by the workflow's read-only auth step instead. | reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh9531e0ea.md; .github/workflows/cycle__sh9531e0ea.yml | Open — verify AUTHENTICATED verdict + ticks on first Actions run of cycle__sh9531e0ea. |
| L24 | sh9531e0ea: player props DB rows are 100% synthetic seed (60/60 sample provenance, player_game_stats empty) — 9-of-10 parlays are reported but never bet (PROVENANCE hard gate). Verified official player-log ingestion is the blocker, owned by sports-data collectors. | reports/DAILY_PARLAYS__sh9531e0ea.md | Open — flagged for review. |
| L23 | #134 fix LIVE-VERIFIED at resolver level (sh48710919, claim #253): dispatch-only probe run 52240000240 from Actions egress resolved the real NBA landing page (207,060B HTML) → 6 ak-static URLs → latest PDF 2026-12-28_01_15AM (85,708B, %PDF magic, pypdf 3 pages, revision 2026-12-28T06:15:00Z). Closes L20's external-dependency gap. Still pending: DB-side ingestion confirmation on next landed consolidated live cycle (unit-tested; cycle owned by #88 — old canonical-cycle superseded by 4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml, recent schedule runs mostly failure at probe time). No canonical code changed this session. | data/probe_injury_resolver__sh48710919.json; SESSION_LOG__sh48710919.md | Resolver live-verified; DB-ingestion confirmation awaits landed cycle. |

## Session arena/f7b3867f-savehumanity (2026-12-28) — flagged for review
| ID | Finding | Evidence | Status |
|---|---|---|---|
| F1 | Sandbox egress TLS-blocked to Kalshi demo, ESPN, stats.nba.com, api.weather.gov (curl exit 35 / HTTP 000, <0.2s); no KALSHI_* credentials in sandbox env. All live fill-status reads, settlement booking, and fresh collection must run in GitHub Actions. | curl probes 2026-12-28; sweep report §6 | OPEN (environment) — canonical Actions cycle owns live path |
| F2 | Resting-trade fill status still unverified (S23/A4/L18 unresolved). Counterfactual book for trades 3–9 (as-if-filled): 3W/4L, net +$3.80 after est. fees on $16.40 cost (+23.2%) — signal-quality evidence only, NOT booked ROI. Canonical `settlement.settle_ready_trades` dry-run on a DB COPY (ESPN finals injected, quarters verified) settles all 7, gross +$4.60, ledger chain verifies (711 entries). Booking awaits read-only demo order-status sync in Actions; trade 10 (CLEBOS Dec 28) correctly unresolved at snapshot time. | Report §4; session log dry-run output | OPEN — owner/Actions: order-status read first, then canonical ingested finals settle |
| F3 | Sweep methodology limit: dedupe-to-latest-per-key makes RISK_LIMITS (dup/used_today/execution_ready stored detail) the binding gate (16 signals ≥8/10 → 4 both-hard; thresholds 5–8 select identically). First-signal-per-key universe queued as sweep v2 (S27). | Report §1/§6 funnel | OPEN (methodology) |
| F4 | Stored gate evaluations predate the $0.10 entry floor / $0.20 gap cap (a0e84508): frozen-selected set includes $0.02 LAL — EV-layer ROI there is penny-price inflation. No configuration promoted from SWEEP-v1; promotion rule (≥30 OOS settled under new prereg) unchanged. | Report §6 | OPEN — sweep v2 (S27) |
| F5 | Committed DB price_ticks cannot measure near-close dynamics: 7,583/7,600 counted moves are >24h to close; [0,60) bucket empty. WS tick file addendum is likewise sparse near close (19 real moves in [300,900)). Near-close jump study needs sustained live tracking (Actions), not snapshots. | Report §5/§5b | OPEN (data coverage) |
| F6 | Float-edge in ≥$0.10 jump detection: 0.60−0.50 = 0.09999… in binary failed the threshold in sweep tests; fixed with 1e-9 epsilon in sweep module only (cf. S16 liquidity epsilon). Twin float comparisons in live price_tracker/alert paths were not audited this session. | tests/test_gate_sweep__shf7b3867f.py::test_time_price_excludes_series_init | **FIXED (sh36463c76)**: live `price_tracker.detect_moves` + `deep_analysis` jump counts now use the same `-1e-9` epsilon; regression test `test_exact_ten_cent_move_not_dropped_by_float_edge`. Research-only snapshot consumers intentionally untouched. |
| F7 | Replay spec `SH-5B82E809-SETTLEMENT-REPLAY-v2` freezes DB sha `50cfeb…`, but `data/savehumanity.db` is now `dd56cf…`. `settlement_replay` refuses to run without `--allow-different-db`. Reproduced numbers match with the override. | `python -m savehumanity.settlement_replay__sh5b82e809 --db data/savehumanity.db` (2026-12-29) | WORKAROUND: committed hashed snapshot `data/roi_dataset/` + `roi_rank --check`. Owner decision: re-freeze spec or keep snapshot as the reproducibility artifact. |
| F8 | Only one strategy has settled, non-seed outcomes (`SH-STRAT-005-…-v1`, n=51). Strategies 001/002 are seed-only (0 real outcomes). The v2 strategies have 88 signals, all unresolved. | `reports/ROI_RANKING.md` coverage table | OPEN (data coverage). Re-rank as v2 settles. |
| F9 | Sandbox egress is restricted to GitHub and package registries. Kalshi, ESPN, NBA and weather hosts cannot be reached from agent sessions, so no new market or sports data was collected in session arena/2d33ae93. Collection depends on Actions collectors and repo secrets. | Environment allowlist | OPEN (environment). Directive expansion (weather, culture, elections, mentions, player stats, live demo execution) is queued behind the collectors and needs owner-provided secrets. |
| L25 | Kalshi 4.0 session (sh726d6842, #282): sandbox egress blocks Kalshi/ESPN/NWS (TLS EOF, only github/pypi reachable) and no KALSHI_* env in sandbox — live auth/collect verified only via GitHub Actions runs (canonical dispatch 52244239988 on main + isolated v4 workflow). Offline analysis used already-stored Actions-collected artifacts (resolutions poll file, ESPN finals csv, latest_state). | SESSION_LOG__sh726d6842.md; data/kalshi4_726d6842__payload.json | Open — confirm v4 workflow run evidence on PR. |
| L26 | team_stats (42 rows) mixes 30 real NBA + seed teams under ONE payload_sha256 (single ESPN Tier-B batch); Estimator-A inputs are batch-provenance, not per-row verified. canonical games have 0 verified finals, so pinned HCA uses fallback 0.585. | reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh726d6842.md §8 | Open — per-row provenance needed before Estimator A can gate live trades on its own. |
| L27 | Settlement bridge is as-if-held: canonical `resting` status does not prove Kalshi fills (cf. incident #182/L21: demo-side orders absent from DB). PnL here must not be booked to the demo account until an Actions order-status read reconciles fills. | reports/...__sh726d6842.md §1 caveat | Open — pre-trade reconciliation pre-flight (owned #88). |
| L28 | Counterfactual ablation covers only 35/89 live signals (rest unresolved at stored-collection time) and one strategy/category (SH-STRAT-005 NBA). k=8 signal (PB p=0.10, n=14) is hypothesis-generating only; multiple-comparison risk across k×gate slices is real. | reports/...__sh726d6842.md §2–3 | Open — rerun as resolutions accrue; promotion still needs n≥30. |
| L29 | Fresh main DB (canonical run 52244239988, 2026-12-28T07:12Z) breaks `tests/test_sh5d9766f0_suite.py::test_microstructure_and_trade_audit_real_db`: forensic invariant `bet_underdogs_lt_50c == bet_signals_total` now 18 != 19 (one new live BET priced >=50c, cf. trade 16 @ $0.50). This session reverted DB adoption to keep its branch suite green on the branched DB and documented the delta instead (SESSION_LOG__sh726d6842). Owner of sh5d9766f0 suite / canonical pipeline should confirm whether >=50c BETs are intended (threshold semantics) or a pipeline bug. Same DB commit also legitimately breaks `test_injury_archived_defect_audit_real_repo` (REAL_PDF==0 → 1 real %PDF archived after #134 fix — a good breakage). Both tests marked non-strict xfail by sh726d6842 with reasons; owners should update expectations (XPASS will surface). | SESSION_LOG__sh726d6842.md | Open — flagged for review (fails on current main DB independent of sh726d6842 changes). |
| L30 | Settled-history collector (main@6641a5b) stores outcomes without prices: of 600 market_resolutions only 76 tickers have a markets row and just 2 have a usable last_price; tick coverage is 3 rows/2 tickers. Price×time/calibration studies cannot yet extend to the FX/crypto/soccer settled universe — collector should persist last-price/ticks at settlement sweep time. | SESSION_LOG__sh726d6842.md addendum | Open — collector owner (sh04453c81 lineage). |
| L31 | sh_4b843912: markets-table mids were 91.7% dead-book artifacts (bid0/ask0->$0.00 x24,593; bid0/ask100->$0.50 x6,091) and exits consumed them — trades #7/#8 evaluated at fictitious $0.50 while last prices were $0.99/$0.01. Fixed via `usable_yes_price` + `category_audit` repair (32,001 market / 31,053 tick mids recomputed; raw bid/ask preserved). Consumers must use usable_yes_price, never stored yes_mid, until ingest has been live-fixed for a full cycle. | reports/SESSION_2026-12-28__sh4b843912__MAXEXEC.md; tests/test_gate_tournament_deadbook__sh4b843912.py | Fixed (code + DB); live-cycle confirmation pending |
| L32 | sh_4b843912: tournament "top" configs (model ROI 131-157%) all readmit incident-era px<$0.10 signals and use circular model-implied ROI (settled_n=0). Ranking is hypothesis ordering only; STABLE+eligible tiers exist precisely to stop n=7 noise leading. Do not promote any config to emitting on model-implied ROI — require realized settled evidence. | reports/STRATEGY_LEADERBOARD__sh4b843912.md | Open — methodological guard, by design |
| L33 | sh_4b843912: resolution settlement NOT applied to DB (dry-run only, flag default OFF). Before enabling: complete #182 demo-book reconciliation (4 unrecorded executed orders exist demo-side; recorded resting trades' fill state uncertain) or settlements will book PnL for positions whose demo fill state is unverified. Planner skips unsent signatures but cannot detect DB/demo divergence. | resolution_settlement.py; INCIDENT_182_RECONCILIATION__sh6e70c39b.md | Open — owner decision after #182/#88 remediation |
| L34 | sh_4b843912 VERIFY items: WINPCT_LOGIT_SLOPE=3.0 (estimator C), CITY_COORDS centroids (forecast representativeness), Open-Meteo unit assignment by city, between-range weather settlement unimplemented (threshold=lo stored). Fit on verified finals/actuals only when n allows. | estimators.py, weather.py | Open — flagged, calibration harness ready |
| L25 | sh292edc48 (claim #275): canonical DB has 0 verified settlements / 0 market resolutions / 0 verified games, so ALL ROI and log-loss claims remain blocked; ablation ranks by model-implied EV only. BET signals 140 & 176 have no trade rows (unexplained downstream block). Team-stats snapshot shows games_played=82 in late December (completed-season snapshot used as in-season form — freshness semantics flagged). Weather universe is one duplicated synthetic ticker with 0 actuals. | reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh292edc48.md; data/sh292edc48_research_payload.json | Open — promotion blocked on verified finals; 140/176 block unexplained |

| L35 | sh73ffd36c: Kalshi moved public read endpoints to external-api-read.demo.kalshi.co (HTTP 410 read_endpoint_moved broke collect+auth-check 2026-12-29). Fixed in savehumanity config/client (read-host GET routing, 410 one-shot retry, orders refused on read host). Live confirmation requires the next GitHub Actions cycle — sandbox egress cannot reach Kalshi (only github/npm/pypi allowlisted); fetch_page probe of the read host returned 200. | reports/SESSION_2026-12-29__sh73ffd36c__BACKTEST_AND_410FIX.md; tests/test_kalshi_read_routing__sh73ffd36c.py | Fixed (code+tests); live-cycle confirmation pending |
| L36 | sh73ffd36c: SBR entry@open is spread-implied (literature margin SDs NBA 12.0/NFL 13.4, 2%/side vig assumption) — SBR-open ROIs are sensitivity analyses, not realizable prices; SBR favorite_open baseline −0.13% is assumption-driven. Only SBR entry@close (real closing ML) and Pinnacle open/close are hard results. Pinnacle odds are as published by the dataset author (Pinnacle closed its API 2025-07); files hash-verified in data/external/MANIFEST.json, not re-scraped. | reports/BACKTEST_TOURNAMENT__sh73ffd36c.md | Open — labelled in every output |
| L37 | sh73ffd36c: historical backtest INJURY_RISK gate is N/A-pass (no injury feed in sources) and FRESHNESS uses dataset dates only; live gates remain authoritative. No NCAA games in backtest (no odds source ingested). Demo DB tick coverage of resolved markets is 2/600 tickers (L40/S40). | data/backtest_tournament__sh73ffd36c.json | Open |
| L38 | sh73ffd36c: NCAA ingestion searched on GitHub (2026-12-29): nguyenjordan1/NCAACollegeBasketball2025ML (KenPom 2024-25 season ratings, 363 teams) and Devin6295/March-Madness-Tournament-Winner-Predictor (kenpom_stats.csv) contain only end-of-season ratings — using them for per-game probabilities would leak post-season information. NOT ingested. Game-level CBB results with dates remain an open collection task (S39). | api.github.com repo search 2026-12-29 | Open — prob-quality-only NCAA still blocked on a dated game-log source |
## Session arena/5b82e809-savehumanity (2026-12-29) — host split, settlement coverage

| # | Finding | Evidence | Status / next step |
|---|---|---|---|
| L-5b1 | **Every Kalshi GET returned HTTP 410 `read_endpoint_moved`** — Kalshi split demo REST 2026-12-24 (reads → `external-api-read.demo.kalshi.co`, writes → trading host; demo GET cutoff 2026-12-28). Both auth-check and collect cycles were fully dead at base `0138910`. | `pipeline_summary.json`/`auth_check_summary.json` at base; docs https://docs.kalshi.com/getting_started/api_environments | **FIXED & LIVE-VERIFIED**: method routing in `kalshi_client._base_for_method`, host families in `config.py`, 12 routing tests. Actions live run 52439434475: `kalshi_authenticated: true` (signed balance on read host), 4,838 markets fetched, commit-back c315a39. |
| L-5b2 | **Resolution ingest never covered traded markets**: generic `status=settled` sweep (3 pages) returned only continuously-settling FX/esports series — 600 `market_resolutions`, 0 KXNBAGAME moneylines. Settlement replay v1 joined 0/243 signals. | DB query at freeze; `reports/SETTLEMENT_REPLAY__sh5b82e809.md` v1 record | **FIXED**: per-series settled pulls for the 5 full-game sports series in `ingest_resolutions` (+2 tests). Coverage accumulates from the next live cycles. |
| L-5b3 | Realized sample is small: v2 replay settles 51 signals = 14 distinct games post-live-ingest (all S1 Kalshi resolutions; 126 real signals still unresolved awaiting later finals; 120 seed signals excluded by rule). No gate config is STABLE or significant (stored-BET +$2.13, p=0.83). | `data/settlement_replay__sh5b82e809.json` (post-live re-run, deviation logged) | OPEN. Re-run frozen v2 replay as finals/resolutions accumulate; target ≥30 distinct games before any config conclusion. Do not tune gates on 14 games. |
| L-5b4 | `market_resolutions.settlement_ts` stores ISO strings, not epoch floats — any consumer doing `float(settlement_ts)` crashes on first real match (v1 replay latent bug, caught pre-run by test design). | schema inspection; `_to_epoch` in replay module | **FIXED** in replay (ISO parser + tests). Other consumers (`resolution_settlement.py`) should be audited for the same assumption — queued. |
| L-5b5 | Actions step logs are not readable from this sandbox (`results-receiver.actions.githubusercontent.com` not allowlisted; `gh run view --log` EOF). Verification channel = commit-back files (`pipeline_summary.json`) + run conclusions via API. | run 52435601400 log fetch failure | WORKAROUND in place (diagnose from committed artifacts). Auth-check mode exits 0 regardless of `authenticated`, so never claim auth success from workflow color alone. |
| — | Sandbox egress remains GitHub/PyPI-only: no live Kalshi/ESPN from sandbox shell; live verification happens in Actions (same as prior sessions). | system allowlist | By design; unchanged. |

Unverified items carried (unchanged this session): arena coordinates rounding;
FALLBACK_HOME_WIN_RATE priors; ≥75%⇔8/10 gate semantics; Kalshi order payload
fields under the current API revision (re-verify in live run output); ESPN Tier-B
vs pre-registered Tier-A provenance policy (Issue #97 — no unilateral change made).
| L-5b6 | **ci.yml seed-smoke broke after the live cycle**: seed mode ran against the committed DB, but the live cycle had marked all 4 synthetic seed games `final` (and seed mode skips the market slate), so the smoke produced 0 signals and its `signals>0` assert failed — CI red on data state, not code. | ci.yml run 52441616529 (test suite ✓, smoke ✗); local repro `signals 0` | **FIXED**: smoke now runs `--mode seed --db /tmp/ci_seed_smoke.db --artifact-root /tmp/ci_seed_artifacts` (fresh DB → 8 signals, 0 bets, no errors — verified locally). Committed-DB seed runs are no longer a supported CI pattern. | **FIXED (this session)** |
## Session arena/05e83428-savehumanity (2026-12-28, claim #266) — live findings & flagged items
| L35 | **NWS `/points/{lat},{lon}/forecast` 404 defect in `savehumanity/weather.py`**: Actions run `52242209126`/`52242647929` proved single-hop `/points/{lat},{lon}/forecast` fails HTTP 404 across all 16 stations; fixed to two-hop `/points/{lat},{lon}` → `properties.forecast`, verified 16/16 live in Actions run `52242977079`. | `savehumanity/weather.py`, run `52242977079`, `live_snapshot_20261228.json` | FIXED & live-verified |
| L36 | **All 8/8 `resting` DB trades (`trades.id` 3–10) are confirmed `executed` on Kalshi DEMO** via `reconcile_demo_orders()` in live run `52242977079` (`portfolio=$2,040.23`, `102` positions, `9` unrecorded `sh-*` orders); 7 of 8 have resolved Kalshi outcomes (`+$4.60` net counterfactual vs `-$0.59` realized in DB). Canonical `exits.refresh_open_order_statuses()` & `settlement.reconcile_resolved_markets()` upgraded for both `executed` and `canceled`/`expired` orders, awaiting integration wiring into `pipeline.py` (untouched to avoid #235/#261 claims). | `reports/SH_05E83428_INCIDENT_182_AND_SETTLEMENT_AUDIT.md`, `savehumanity/{exits,settlement}.py` | Code landed; `pipeline.py` wiring deferred to integration |
| L37 | **Live US weather market spreads & `LIQUIDITY` gate**: Across `68` live `KXHIGH*`/`KXLOW*` contracts scored on 2026-12-28, `21` cleared `market_slate` `BET`, but `20/21` passed `9/10` failing `LIQUIDITY` (DEMO book spreads `$0.07–$0.08` > `$0.06` guard), while `KXHIGHMIA-26DEC28-B73.5` cleared all `10/10` (`EV=+$0.1164`). Flagged: widen weather `max_market_spread_usd` only via preregistered `SH-STRAT-004` amendment after settled calibration `n>=30`. | `reports/SH_05E83428_WEATHER_AND_NONSPORTS_REPORT.md` | OPEN — preregistered gate guard preserved |
| L38 | **PDF `BT...ET` literal `(ET)` trap & duplicate `"NCAWB"` key fixed**: Fixed line-bounded `BT`/`ET` regex in `savehumanity/sports_data.py` (verified `34/34` on `h9c39773c33328dad__injury-report-20261225t225327-0000.pdf` and `14/14` live on `ak-static.cms.nba.com` 2026-12-28) and removed duplicate `"NCAWB"` key in `collectors.py:SPORT_MAP` (`91` games across 5 ESPN leagues). | `savehumanity/{sports_data,collectors}.py`, `tests/test_sh05e83428_canonical_and_research.py` | FIXED & live-verified |
| L39 | **H5 `<1h` & `1-6h` near-close resolution sample sparsity**: `68` finalized markets matched live two-sided ticks (`overall Brier=0.1789`), but `42` are `>72h`, `38` `24-72h`, `0` in `1-6h`/`6-24h`, and only `2` `<1h`. `1-6h`/`6-24h` tick-decay & horizon calibration require continuous 15m tick capture across game day (e.g. `KXHIGH*`, `KXBTC*`, NBA live close). | `reports/SH_05E83428_MASTER_RESEARCH_REPORT.md` | OPEN — monitor ongoing Actions tick capture |

## Session arena/2f20767d-savehumanity (2026-12-29) — flagged for review
| # | Finding | Evidence | Status / next step |
|---|---|---|---|
| L-C1 | **`refresh_live_weather` never created a live weather event**: query ordered by `close_time ASC LIMIT 240`, returning only already-closed contracts which the loop then skipped. Committed DB `weather_events` held only 6 duplicate SEED_SYNTHETIC rows despite the live leg calling it hourly. | DB audit 2026-12-29; regression test `test_refresh_live_weather_processes_open_markets_first` (300 closed + 1 open) | **FIXED in code**; verify `weather_live.events_created ≥ 1` on next Actions live cycle summary |
| L-C2 | **REAL non-sports model ROI is INSUFFICIENT_DATA everywhere**: 0 tick-joined resolutions outside sports (Weather 40 res/0 ticks, Economics 373/0, Crypto 137/0; Politics/Mentions/Culture/Elections 0 resolutions), and model inputs were never persisted at tick time, so historical model probs cannot be reconstructed honestly. | `data/category_sweep__sh2f20767d.json` real_* tiers; `reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh2f20767d.md` §3 | OPEN — requires live category signal emission (S-C6) + ≥30 settled/category; do not quote non-sports ROI until then |
| L-C3 | **Discovery collector unverified live from this sandbox** (egress GitHub/PyPI-only; Kalshi TLS EOF). Code path is fail-soft and unit-tested with fake clients, but `/events` category-field shape on the demo read host must be confirmed on first dispatch. | `discover_category_series()`; workflow `category-expansion__sh2f20767d.yml` | OPEN — dispatch once, check `discovered_category_series_total` in run output / committed payload |
| L-C4 | **Synthetic-tournament winner's curse**: best-of-40-per-category ROIs (up to +34%) have max \|t\|=2.51 across 400 cells ≈ null false-positive expectation; corr(k,ROI)=+0.01. Any future quoting of these numbers as edge would be a category error. | `reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md` §5 | DOCUMENTED in report + sweep lessons; promotion rule in frozen spec forbids synthetic-only promotion |
| L-C5 | Geo-block unchanged: Elections/Politics/Culture/Tech/Mentions/Sports remain DEMO-trading-blocked (403) on the account region; category gates encode research-only (`actionable=False`) and fail closed in trade mode. Owner account-region decision still open (extends L18). | `category_gates.GEO_BLOCKED_CATEGORIES`; category_probe documented 403 | OPEN — owner decision |
| L-C6 | Elections synthetic model loses money despite 90.7% win rate (−5.4% ROI, t=−2.51): cheap-side payout asymmetry + fees dominate. Treat poll-shrinkage model as unproven until REAL poll inputs exist; do not widen election gates on synthetic evidence. | sweep payload `best_by_category` | OPEN — REAL poll collection prerequisite |
## Session arena/6cae3694-savehumanity (2026-12-29) — flagged for review

| # | Finding | Evidence | Status / next step |
|---|---|---|---|
| L-6c1 | **Committed DB sha256 drifted twice this session**: at session start `dd56cf…` (vs frozen replay pin `58b8d3c2…`), and after `main` advanced with live-cycle commits and was merged to unblock PR #339, the current DB is `23fed6931d32e4938c027bca290d436bcd95d5f8ba54adcc613fc59e962a3465`. The frozen v2 report/output are NOT edited; `ROI_ANALYSIS.md` always pins the current hash. The DB reproduces the frozen report's headline exactly at every checkpoint (51 signals / 14 games / +$2.13 stored-BET / p=0.83), so no numeric conclusion changes. | sha256sum at session start + after merge; `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json`; `data/roi_rankings__sh6cae3694.json` | Documented; future replay runs should record both hashes explicitly. |
| L-6c2 | R2 (hold-to-settlement counterfactual of actual trades) nets **+$4.69** over 9 resolved trades while recorded/closed PnL stands at −$0.59. These are different measurements (counterfactual vs booked) and the report shows both; neither overwrites the other. | `reports/ROI_ANALYSIS.md` §0/§2; `data/roi_rankings__sh6cae3694.json .demo_trades` | By design; booked PnL never retroactively edited (per S26/S28 precedent). |
| L-6c3 | R4 (all-settled ladder replay, +$8.59/+18.2%) exceeds R3 (system BETs, +$2.13/+9.0%) entirely because staked REJECTs outperformed staked BETs (+$6.46 vs +$2.13). n≈10 per leg across the same 14 games; the gap is calibration signal, not a validated improvement. Do not "fix" by lowering the BET bar. | `reports/ROI_ANALYSIS.md` §6a | Open — feeds estimator/discriminator calibration work; needs ≥30 settled games. |
| L-6c4 | Fees remain ASSUMED (7% of price×(1−price)); every ROI% in R2–R5 inherits that assumption. Kalshi fee schedule was not re-verified from the sandbox (no allowlisted route to fee docs this session; GitHub/PyPI only). | `savehumanity/staking.py`, `config.py` fee_rate, report §0/§8 | Open — verify against live fee schedule in Actions before sizing decisions. |
| L-6c5 | `FILE_MANIFEST.json` / `FILE_MANIFEST.md` not regenerated this session (integration-step ownership per project protocol); new files are registered in `file_registry.json` (enforced by `test_registry_current_except_volatile_run_outputs`) and listed in `SESSION_LOG__sh6cae3694.md`. | session notes; FILE_MANIFEST headers | Queued — integration/merge step. |
| L-6c6 | Sandbox egress still blocks Kalshi/ESPN; all live verification happens via Actions. This session made no live calls and placed no orders. | network allowlist; SESSION_LOG | By design. |

| L-6c8 | **Committed DB drifted a THIRD time mid-merge (resolution backfill on main): settled 51 → 63 (wins 31, games 16, tickers 31).** Rankings, headlines, the CSV and the pinned-invariant tests were regenerated/updated in the same change; frozen v2 replay artifacts remain untouched. A concurrent defect — the pytest suite rewrites `reports/ROI_BOTTOM_LINE.md` in the repo root — let a degraded no-data copy of that main-owned artifact slip into commit `9bfc69f0` (fixed in `b30817eb`; registry still hashed main's blob, so the committed tree was inconsistent). | `SESSION_LOG__sh6cae3694.md` addendum 4; `b30817eb`; `data/roi_rankings__sh6cae3694.json` | Fixed on the branch (b30817eb), but a later merge re-took main's verbatim no-data blob (origin/main regressed to the identical seed-no-data brief — both sides carry `b6574ce3`; main's own CI foot-gun). Net diff vs main on that path is now zero; the defect is upstream and stays open there. Process rule stands: suite → restore brief → regenerate registry → commit. |
| L-6c7 | **Parallel ROI pack landed on main mid-merge (PR #333, sh2d33ae93)**: `savehumanity/roi_rank.py`, `tests/test_roi_rank.py`, `reports/ROI_RANKING.md`, `data/roi_dataset/`. Repo convention applied — shared module names kept main's; this pack renamed `roi_rank__sh6cae3694` / `test_roi_rank__sh6cae3694` and stays additive. Ranking methods differ (flat-stake + walk-forward + Bonferroni vs staking-ladder + recorded trades + slices); outputs are complementary, not interchangeable; do not merge the modules without an integration decision + prereg. | `SESSION_LOG__sh6cae3694.md` addendum 2; PR #333 / #339 | Documented; integration decision deferred to integration/merge owner |

### R9 — Generated-report staleness in CI (fixed, 2026-12-29)

`actions/checkout` checks out the triggering SHA, so a downstream job that `needs:` an
upstream job still starts from the pre-upstream-commit tree. The ROI rank job therefore
regenerated from a DB without the resolutions the resolutions job had just committed
(published 51 resolved; the truth was 63). Fixed with a `git reset --hard origin/$GITHUB_REF_NAME`
before the build, pinned by a test. **Any other workflow in this repo that (a) has a job that
commits data and (b) a later job that reads that data has the same latent bug** — the 30-minute
cycle workflows have not been audited for it.

### R10 — the canonical DB is one mutable binary file written by several jobs (OPEN, half-mitigated)

`data/savehumanity.db` is committed to git and every automation job does
`git pull --rebase --autostash` + `git push` around it. When two jobs overlap, the later
push replaces the earlier job's rows wholesale — SQLite rows are not merged by git.

Measured on 2026-12-29: the ROI resolution backfill fetched four official `kalshi_demo`
settlements for `KXNBAGAME-26DEC28MINDEN-{MIN,DEN}` (retrieved_at 1798526416). A later
bot commit carried a DB **without** them, while the total resolution count *grew*
4,164 → 4,775. The published ranking fell from **63 resolved signals to 57** and nothing
raised a flag: every step was green, `--verify` passed, the page just quietly lost six
settled bets. Eight `price_ticks` rows were lost the same way (41,107 → 44,099 with 797
older ticks missing).

What exists now (mitigation, not a fix):
* `scripts/h1d5c3e8a96__db_continuity.py check --against REV:path` — exits 1 when an
  append-only table (`market_resolutions`, `price_ticks`, `signals`, `markets`, `ledger`)
  shrank. Wired into the ROI workflow after the checkout reset, non-blocking, printed to
  the run summary.
* `... union --from DONOR --into TARGET` — insert-only repair keyed by natural key
  (`market_resolutions.ticker`; `price_ticks.(ticker, ts)`, never the AUTOINCREMENT id).
  It restored the 2 settlements + 797 ticks; the ranking returned to 63 resolved with the
  identical result fingerprint `21c2dc8ea498d416…`.
* The rank job refuses to publish a ranking whose resolved count dropped below the
  previously published one.

What is still open: nothing prevents the next overlapping push from doing it again, and
the other 30-minute workflows have not been audited. The real fix is to stop committing a
mutable binary blob from concurrent writers — either a single serialized writer job that
owns the DB, or append-only per-run JSONL (resolutions, ticks) that readers union on load.
That is an architecture decision for a dedicated session; until then, any "the numbers went
down" report should be checked with the continuity script before believing it.

### R11 — fixture data reached a published page (fixed, 2026-12-29)

`write_outputs` grew a `brief_path` parameter defaulting to
`reports/ROI_BOTTOM_LINE.md`. The test suite calls `write_outputs(json, md)` with tmp paths
and relies on every other default being inert, so a test run overwrote the published page
with a one-signal fixture and `main` began telling readers "No stored signal has a verified
outcome yet" while the real answer was 63 resolved signals at −5.1%. The same trap had
already been fixed once for `history_path`; the new parameter reintroduced it.

Three fixes:
* `brief_path` now defaults to `None`, and the CLI derives it from `--md`'s directory, so
  redirecting the report also redirects the brief.
* `tests/conftest.py` now hashes every file in `reports/`, `data/roi/` and `docs/` at session
  start and fails the run if any of them changes. It uses content digests rather than
  `git status` on purpose: a file that is already dirty (normal while a session works) would
  otherwise mask a fresh overwrite — which is exactly how this one slipped through.
* A regression test asserts `write_outputs(payload, json, md)` leaves the repo untouched.

Lesson recorded because it will recur: **any new default path in this project must point at
nothing**, and artefact mutation is now enforced by the suite, not by asking people to check
`git status`.

### R12 — ROI front door: snapshot staleness + ladder hash brittleness (2026-12-29, arena/0882ef46)

Session `arena/0882ef46-savehumanity` found the three ROI engines describing *different*
samples: canonical `signal_roi` at 63 resolved, the `roi_rank` snapshot frozen at 51
(and its README-linked report `reports/ROI_RANKING.md` never committed), while the ladder
engine's `--check` was red on a whole-DB-file hash drift with **zero numbers changed**
(regeneration diff was hashes/timestamps only). Fixed this session by refreshing the
snapshot (→63/160/128 of 351, report created) and regenerating the ladder artifacts;
all checks green and the three 1-contract nets reconcile to <0.4¢ (fee rounding).
Two residual risks, deliberately **labelled, not hidden**:

* **Snapshot staleness will recur.** The 6-hour canonical workflow updates
  `signal_roi_latest.json` but nothing refreshes the `roi_rank` snapshot. The front door
  (`savehumanity/roi_dashboard__sh0882ef46.py`) now prints a ⚠️ stale banner in its
  reconciliation table and its committed test fails when snapshot n ≠ canonical resolved —
  that failure is the reminder to run `python3 -m savehumanity.roi_rank all` and regenerate
  the dashboard in the same change. Proper fix (scheduled snapshot refresh in the ranking
  workflow) is proposed, not implemented this session.
* **Ladder payload includes whole-file DB hashes.** Append-only tick commits therefore
  break `roi_rank__sh6cae3694 --check` even when no signal number moves (observed:
  payload `4dca033f…` → `373940f5…`, numbers identical). The canonical engine's
  row-consumed fingerprints do not have this flaw. Redesigning the ladder payload to
  row fingerprints changes a frozen engine's contract, so it needs a new spec version
  and its own session — until then, a red ladder check after a bot tick commit usually
  means "regenerate artifacts", not "numbers changed"; verify with the diff.
* Generated manifests embed the generating machine's absolute DB path
  (`/home/user/…` here, `/home/runner/…` in CI). Cosmetic provenance noise only;
  no check keys on the path.
