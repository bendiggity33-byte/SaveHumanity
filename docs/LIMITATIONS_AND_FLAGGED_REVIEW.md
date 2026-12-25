# file-uid: 71bac6a07be942a7 (over content excluding this line; see FILE_IDENTIFIERS.json)
# Limitations & Flagged for Review

Everything below is a known limitation, unverified item, or irregularity.
Nothing here is silently papered over: each item states impact and the
resolution path. Flagged items do **not** block publication of the research
dashboard; they block the specific claim they attach to.

## BLOCKING / CLAIM-BLOCKING

| # | Item | Impact | Resolution |
|---|------|--------|------------|
| L1 | No Kalshi demo keys in this sandbox (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` are not set here) | Live demo auth-check and real demo order placement cannot run locally; verified instead by mock-transport tests (signing verified against RFC 8032 vectors + Kalshi doc rules) | Repo owner adds the two Actions secrets from a Kalshi **demo** account; `kalshi-demo-auth-check.yml` then proves auth read-only. Tracked in GitHub Issue (secrets setup). |
| L2 | Sandbox egress restricted to github/npm/pypi | Live Kalshi, NBA CDN, stats.nba.com, NWS calls fail locally (curl = 000) | Live collection runs in GitHub Actions (`refresh-and-rebuild.yml`, `live-tracker.yml`) where egress works. Locally, bundled-sample fixtures validate code paths and are labelled `BUNDLED_SAMPLE_NOT_OFFICIAL` everywhere; the BET surface stays empty on sample data. |
| L3 | `stats.nba.com` unreachable from GitHub runners (datacenter-IP blackhole timeouts, verified on-runner 2026-12-25 with full header profiles; corroborated by independent reports) | Official three-cut enrichment cannot complete in Actions today, so OFFICIAL provenance (and therefore demo execution) has never been legitimately reached. Mitigation shipped: `Origin: https://www.nba.com` header + fast-fail timeouts, plus an **UNOFFICIAL_FLAGGED ESPN fallback** (`_run_live_espn`) that yields live projections/paper decisions — G04 still hard-blocks demo orders on ESPN-flagged data. Schedule CDN (cdn.nba.com) works intermittently (200 once, 403 once); Kalshi public markets work reliably (64 open KXNBAGAME) | Keep trying official cuts each cycle (cheap now: 45s×1); if a residential-IP runner/host becomes available, official enrichment should complete unchanged. Until then demo execution stays correctly blocked. Every cycle records its failure reason in `data/live_enrichment_result.json`. **Update 2026-12-25 22:55Z:** ESPN-flagged fallback verified live on the runner — 10 games built, 30 teams rated, 113 injury rows, 92 Kalshi markets seen (1 game skipped unmatched); dashboard projections now show live matchups with estimator disagreement headlines, all decisions correctly `CONSIDERED_NO_TRADE` (G04). Remaining blocker for demo orders is solely official-stats reachability. |
| L4 | Parallel-agent collision: Issue #1 (`arena-d6aa0ec7`, branch `arena/d6aa0ec7-savehumanity`) already claimed "entire repo initial build"; this session is Issue #3 on branch `arena/681a0b3d-savehumanity` | Two divergent initial builds of the same spec may exist; neither is verified against the other | An integration agent must diff/reconcile the branches before either becomes canonical. See `docs/GITHUB_COORDINATION.md`. |

## REVIEW / VERIFY BEFORE OPERATIONAL USE

| # | Item | Detail |
|---|------|--------|
| L5 | Arena coordinates approximate | Every row of `data/arena_coordinates.csv` is marked `APPROXIMATE_VERIFY_BEFORE_OPERATIONAL_USE`. Travel miles are estimates for fatigue adjustment only. |
| L6 | ESPN scoreboard endpoints unofficial | Used only as a convenience/cross-check (`UNOFFICIAL_FLAGGED`). Settlement requires official finals rows passing `validate_official_final` (status FINAL + quarter scores summing to final). |
| L7 | stats.nba.com requires browser headers and may rate-limit | Adapters fail soft to UNKNOWN gates; never fabricate ratings. All three stat cuts (traditional/opponent/advanced) must be present for freshness to pass. |
| L8 | Injury PDF text extraction is best-effort | Uses `pypdf` when installed; otherwise raw-stream scan (usually empty). Diffing degrades to hash-level. PDF naming pattern verified 2026-12-25 against NBA.com (`ak-static.cms.nba.com/referee/injury/Injury-Report_YYYY-MM-DD_HH_MMAM.pdf`). |
| L9 | Parlay execution | Kalshi single orders cannot submit a multi-leg parlay as one order in this build. Legs are individually gated/decided; the parlay is priced (measured-rho copula vs naive product, both printed) and journalled as analysis. Confirm any exchange parlay/MVE product from live market rules before claiming executability. |
| L10 | Weather station/source mapping | `weather.WEATHER_SERIES` lists verified series→station codes for major cities (e.g. KXHIGHNY/CLINYC), but settlement source (currently The Weather Company per Kalshi rules text) and station **must be re-confirmed from the live market rules** for each contract before trading. Rows marked "verify in rules" are explicitly not asserted. |
| L11 | Fees excluded from backtest ROI | Walk-forward ROI is gross. Kalshi charges ~2¢/contract at standard rates; net EV is lower. Open question #2 in every report. |
| L12 | Sample fixture "history" is synthetic | Latent-strength generated by `tools/make_sample_fixture.py` with no outcome leakage, but it is **not** real history. Backtest numbers in sample-mode reports demonstrate method only. |
| L13 | GitHub Projects via `gh` unavailable | This `gh` build has no `project` command and classic Projects API is deprecated (GraphQL error observed). Coordination therefore uses GitHub Issues as the board (claims #1/#3 + task issues). |
| L14 | GitHub Pages may need owner enablement | `pages.yml` deploys `site/` as an artifact; if Pages source is not set to "GitHub Actions" in repo Settings, deployment fails visibly in Actions (not silently). |
| L15 | SQLite journal is local-only | `data/journal/*.sqlite3` is gitignored (binary, runner-ephemeral). Durable evidence: sealed ledger JSONL (committed), price ticks JSONL (committed by tracker workflow), generated reports, and site-state JSON. A shared DB (e.g. committed snapshots) is a flagged future improvement. |
| L16 | WebSocket streaming not bundled | The client builds signed WS handshake headers + subscribe payload documentation; the 24/7 tracker polls REST on a cron. A long-lived WS consumer needs a runner/session that stays up — use a dedicated host, feed ticks into the same journal. |

## Irregularities logged during this build
- Pre-registration files initially duplicated per run (timestamp in content). Fixed: `freeze()` is idempotent per strategy version and refuses content changes.
- Parlay copula tail was inverted (joint prob < naive under positive rho). Caught by test, fixed, regression test retained.
- Parallel same-file edits raced once during development; subsequently sequenced. No data loss (verified by grep + tests).
