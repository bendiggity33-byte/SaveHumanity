# Workflow audit (2026-12-30, session arena/e20c04a8)

Generated from the committed tree by parsing every `.github/workflows/*.yml`.
`savehumanity.workflow_audit.audit_workflows` verdict at audit time: **ok=true** —
all 60 `contents: write` workflows share the `savehumanity-write` concurrency
group (cancel-in-progress: false) and no workflow uses `git pull -X ours`.

## Canonical scheduled pipeline (owner-verified)

- **Scheduled canonical cycle:** `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml`
  (cron */15 collect; hourly live; auth-first; unit-test gate; ledger verify;
  derived-artifact regeneration via `scripts/regenerate_derived_artifacts.sh`
  before any DB commit; rebase-retry push with text-only fallback; artifacts
  uploaded even on failure).
- **Dispatch-only canonical cycle:** `canonical-cycle__sh98297a21.yml` (no cron by
  design; manual/dispatch use; blocking tests + fail-closed auth + full
  derived-artifact regeneration).
- **CI gate:** `ci.yml` (push-triggered; ruff + full pytest with pipefail).

## Known legacy entrypoints (retained deliberately, migration tracked here)

- `live-tracker.yml` polls via frozen package `savehumanity_534a81c9` (price×time
  ticks + legacy-ledger settlement). Canonical `--mode live` is a full
  trading cycle and is NOT a verified drop-in for this lightweight poller;
  the null-`pnl` crash class is fixed in both packages (2026-12-30) and empty
  `TRACKED_TICKERS` now visibly skips. Migration = port the poller onto
  canonical collectors with a verified dry-run against the demo API.
- `collect-prices.yml`, `pipeline-and-settle.yml`, `refresh-official-data.yml` use
  frozen `src/savehumanity_ea3c7a92` (official NBA data/provenance + price
  collection). No canonical module exposes the same functions today; porting
  `official_data`/`provenance` into `savehumanity/` is the tracked follow-up.
- `src/` one-off scripts in 8 workflows are session research lanes, not the
  canonical pipeline; they remain dispatch/collect lanes with scoped commits.

## Duplicate-schedule watchlist (consolidate next; none disabled unverified)

Several pollers overlap in responsibility (price snapshots every 5–15 min):
`live-tracker.yml`, `collect_price_time__shf9888800952450f9.yml`,
`sh-c3c1f71f-live-tracker__58b2ce96a21c.yml`, `sh8b3f2a9c_957e8d43_live-tracker.yml`,
`h7a644a53057__live_tracker_workflow.yml`, `collect-prices.yml`, `live-tracking.yml`.
They are serialized by the shared write group (no concurrent commits), but they
duplicate API polling. Consolidation requires verifying one poller's tick
archive covers the others' series, then retiring schedules — tracked, not done
blindly in this session.

## Failure-visibility fixes applied 2026-12-30

- No `git push || true` remains in any workflow (publication failures fail loudly).
- No bare `git add -A` remains; adds are pathspec-scoped (`git add -A <paths>` → `git add <paths>`,
  v4 bare add scoped to `data reports docs file_registry.json`).
- Canonical-cycle (sh76c): derived-artifact regeneration failure now aborts the
  commit (was warning + commit-anyway = the drift that red-lit main); total push
  failure now exits 1 (artifacts still uploaded via `if: always()`).
- `scripts/regenerate_derived_artifacts.sh` now also regenerates `actual_roi` and the
  authoritative dashboard, and lists their outputs as touched paths.

## Full classification

| Workflow file | Name | Schedule (cron) | Write | Code base |
|---|---|---|---|---|
| `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml` | SaveHumanity canonical cycle (consolidated, auth-first) | */15 * * * * | write | legacy-pkg:savehumanity_ea3c7a92 |
| `arena-25d88863-read-only__sh-507ea24ad7bba85d.yml` | arena-25d88863 isolated read-only audit | — | — | other/config |
| `arena_11840982_read_only_auth__09eadf35c719.yml` | arena-11840982 read-only demo auth and research regression | 23 4 * * * | — | other/config |
| `arena_4650fc18_read_only_auth__ad3cdac59a81a834c85e0d98.yml` | Arena 4650fc18 read-only Kalshi DEMO auth | — | write | other/config |
| `arena_4650fc18_read_only_snapshot__75edffe41bb118d6a6e6495c.yml` | Arena 4650fc18 read-only DEMO snapshot | — | write | other/config |
| `canonical-cycle__sh98297a21.yml` | Canonical cycle (sh98297a21) — auth, collect, gated demo tra | — | write | canonical |
| `category-expansion__sh2f20767d.yml` | Category expansion research cycle (weather/politics/mentions | 30 5 * * * | write | canonical |
| `category-probe__sh41d75d7f.yml` | Kalshi DEMO category probe (read-only, no secrets) | — | write | canonical |
| `category-strategy__shf10f1aa9.yml` | Non-sports category strategy pack (offline, no secrets) | — | write | canonical |
| `ci.yml` | CI — tests (no Kalshi/secrets needed) | — | — | canonical |
| `collect-prices.yml` | Collect Kalshi demo prices (time-price) | */5 * * * * | write | legacy-pkg:savehumanity_ea3c7a92;src-script |
| `collect_price_time__shf9888800952450f9.yml` | Collect Price-Time (24/7 tracking) | */15 * * * * | write | src-script |
| `cycle.yml` | SH2 24-7 Tracking & Demo Trading Cycle | */15 * * * * | write | src-script |
| `cycle__sh9531e0ea.yml` | cycle__sh9531e0ea (integrated 10-gate demo cycle) | */15 * * * * | write | canonical |
| `daily-cycle__sh-0c5b9b16dc22f8a9.yml` | daily-cycle | 41 13 * * * | write | other/config |
| `daily-settle-and-pages.yml` | SH2 Daily Settlement, Verification & Pages | 17 7 * * * | write | src-script |
| `daily-slate-refresh.yml` | Daily slate refresh (official stats + Kalshi DEMO live pipel | — | write | canonical |
| `daily-slate.yml` | daily-slate | 23 12 * * * | write | canonical |
| `demo-auth-check.yml` | demo-auth-check (read-only) | — | write | other/config |
| `deploy_dashboard__sh05e56a7778408887.yml` | Deploy Dashboard (GitHub Pages) | — | write | other/config |
| `h2f9a7c3d15__roi_ranking.yml` | Signal ROI ranking (reproducible) | 20 */6 * * * | write | other/config |
| `h4f5a488e23a__daily_pipeline.yml` | Daily research, simulation & demo trading cycle | */30 * * * * | write | other/config |
| `h7a644a53057__live_tracker_workflow.yml` | 24/7 live price tracking (demo WebSocket) | */15 * * * * | write | other/config |
| `h9d1a4e7c260__source_probe.yml` | Probe official source reachability | 0 5 * * * | write | other/config |
| `had1d9d674f3__weekly_research.yml` | Weekly deep research & strategy review | 0 6 * * 1 | write | other/config |
| `hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml` | SaveHumanity canonical live cycle (savehumanity package) | — | write | canonical |
| `hb5bfc64944b__dashboard_deploy.yml` | Publish dashboard to GitHub Pages | — | write | other/config |
| `hb7e2c9f4d18__execution_canary.yml` | Demo execution canary (1 contract, cancelled) | — | write | other/config |
| `kalshi-auth-check.yml` | kalshi-auth-check (READ-ONLY) | 17 6 * * 1 | — | canonical |
| `kalshi-auth-check__sh-cb187fa33d1eea4b.yml` | kalshi-auth-check | 17 6 * * * | — | other/config |
| `kalshi-demo-auth-check.yml` | Kalshi DEMO read-only auth check | — | write | canonical |
| `kalshi4-live-cycle__sh726d6842.yml` | Kalshi 4.0 live research cycle (sh726d6842, demo-only, read- | — | write | canonical |
| `kalshi_demo_auth_check__she802f936cbd607fd.yml` | Kalshi Demo Auth Check (READ-ONLY) | 17 6 * * * | write | src-script |
| `live-tracker.yml` | Live tracker — price × time polling (24/7-capable, best-effo | */10 * * * * | write | legacy-pkg:savehumanity_534a81c9 |
| `live-tracking.yml` | live-tracking | */5 * * * * | write | canonical |
| `market-price-collector.yml` | Market price collector (15-min ticks, >=$0.10 move alerts) | — | write | canonical |
| `pages.yml` | pages | — | write | other/config |
| `pipeline-and-settle.yml` | Pipeline, gates ledger & settlement | 31 6 * * *, 31 11 * * * | write | legacy-pkg:savehumanity_ea3c7a92;src-script |
| `pipeline.yml` | pipeline (scheduled) | 17 */6 * * * | write | other/config |
| `price-integrity-probe__sh385f96db.yml` | price-integrity-probe (read-only) | — | write | canonical |
| `price-tracker__sh-60165116c233c250.yml` | price-tracker | */5 * * * * | write | other/config |
| `probe-cdn-nba__sh3cd693a6.yml` | Probe cdn.nba.com official mirror (sh3cd693a6) | — | write | other/config |
| `probe-injury__sh48710919.yml` | Probe injury resolver #134 (sh48710919, read-only) | — | write | other/config |
| `probe-live__sh2622c46a.yml` | sh2622c46a live probe (read-only ESPN/Kalshi-demo/NWS) | — | write | other/config |
| `reconcile-demo__sh6e70c39b.yml` | Reconcile demo orders #182 (sh6e70c39b, read-only) | — | write | other/config |
| `refresh-official-data.yml` | Refresh official schedule/standings/stats/injuries | 23 */6 * * * | write | legacy-pkg:savehumanity_ea3c7a92;src-script |
| `refresh-slate__sh-edce1acb176c7ab6.yml` | refresh-slate | 23 * * * * | write | other/config |
| `refresh_and_rebuild__sh73a88f6795f10d73.yml` | Refresh Official Data & Rebuild (freshness-gated) | 23 */2 * * * | write | src-script |
| `roi-ranking-check.yml` | ROI ranking — reproducibility check (no Kalshi/secrets neede | — | — | canonical |
| `roi-reproduce__sh6cae3694.yml` | ROI analysis — reproduce check (sh6cae3694) | — | — | canonical |
| `savehumanity-v4-cycle__sh4b843912.yml` | SaveHumanity v4 cycle (sh_4b843912) | */15 * * * *, 0 12 * * * | write | canonical |
| `self_improve_weekly__shac34367ccdffc2cb.yml` | Self-Improvement (weekly) | 41 8 * * 1 | write | src-script |
| `settle-and-report.yml` | Settle sealed ledger from verified finals + regenerate repor | — | write | canonical |
| `settle-ledger__sh-607184c3c507bccb.yml` | settle-ledger | 7 * * * * | write | other/config |
| `settle_finals__sh903b00adbe80e00c.yml` | Settle From Official Finals | 11 7 * * * | write | src-script |
| `settled-history__sh04453c81.yml` | Kalshi DEMO settled-market history (read-only, no secrets) | — | write | canonical |
| `sh-14e309be-reverify__840e4c428cb8.yml` | sh-14e309be arena + endpoint re-verification | 23 7 * * 1 | write | other/config |
| `sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml` | SH 38396c98 Kalshi demo order reconciliation (read-only) | — | write | canonical |
| `sh-38396c98-tierb-monitor__b2dd9b4698d7.yml` | SH 38396c98 Tier-B rolling monitor | 33 13 * * *, 23 * * * * | write | canonical |
| `sh-9ff923da-agreement__a352bbc68658.yml` | SH 9ff923da ESPN date probe + agreement refresh | 0 13 * * * | write | canonical |
| `sh-c1e62bc3_cycle__shc1e62bc3.yml` | sh-c1e62bc3 injury-flow + gate-ablation cycle | 23 */6 * * * | — | canonical |
| `sh-c3c1f71f-auth-check__4a88356e2cd0.yml` | sh-c3c1f71f auth-check (read-only Kalshi demo) | 17 12 * * * | — | other/config |
| `sh-c3c1f71f-backtest-selfimprove__7abf74e26a00.yml` | sh-c3c1f71f backtest + self-improvement | 33 5 * * 0 | write | other/config |
| `sh-c3c1f71f-ci__105df75a096f.yml` | sh-c3c1f71f CI (tests + integrity) | — | — | other/config |
| `sh-c3c1f71f-data-refresh__23e30eed5ed2.yml` | sh-c3c1f71f data refresh (official schedule/stats/injuries/w | 23 */6 * * * | write | other/config |
| `sh-c3c1f71f-live-tracker__58b2ce96a21c.yml` | sh-c3c1f71f live tracker (price x time, jumps, settlement) | */15 * * * * | write | other/config |
| `sh-c3c1f71f-pages__fb4dc0bdf3eb.yml` | sh-c3c1f71f dashboard (GitHub Pages) | — | write | other/config |
| `sh-c3c1f71f-research-cycle__fb27b0c3240b.yml` | sh-c3c1f71f research cycle (Kalshi demo, gated) | 10 0,6,12,18 * * * | write | other/config |
| `sh-dcdc714b-ws-tracker__1f618829c736.yml` | sh-dcdc714b ws-tracker (persistent segments) | 8 */6 * * * | write | other/config |
| `sh00c4a6f4__price_archive.yml` | sh00c4a6f4 price archive (lossless, copy-only) | 17 2 * * * | write | other/config |
| `sh05e83428_live_research.yml` | SH-05E83428 Read-Only Live Research Capture (#266) | — | write | canonical |
| `sh292edc48_research_cycle.yml` | sh292edc48-research-cycle | 30 6 * * 1 | — | canonical |
| `sh8b3f2a9c_03609cb6_ci-tests.yml` | sh8b3f2a9c CI — unit tests (no secrets needed) | — | — | other/config |
| `sh8b3f2a9c_267452bb_pages.yml` | sh8b3f2a9c Publish dashboard (GitHub Pages) | — | write | other/config |
| `sh8b3f2a9c_3caa907f_settle-and-report.yml` | sh8b3f2a9c Settle from verified finals + rebuild reports | 0 6 * * * | write | other/config |
| `sh8b3f2a9c_71f5ce97_kalshi-auth-check.yml` | sh8b3f2a9c Kalshi demo auth check (read-only first) | 0 6 * * 1 | — | other/config |
| `sh8b3f2a9c_957e8d43_live-tracker.yml` | sh8b3f2a9c Live tracker (price as function of time, sharp mo | */15 * * * * | write | other/config |
| `sh8b3f2a9c_97594786_daily-research.yml` | sh8b3f2a9c Daily research collect-simulate-gate-trade-report | 0 12 * * * | write | other/config |
| `sh8b476043__daily_slate_gates_audit__9f2c41a7.yml` | sh8b476043 slate/gates audit (read-only) | 0 14 * * 1 | — | other/config |
| `sh_030118ca_read_only_auth_check.yml` | sh_030118ca read-only Kalshi demo auth check | — | — | other/config |
| `sh_3dcf8352_kalshi_demo_readonly_auth.yml` | sh_3dcf8352 Kalshi Demo Read-Only Auth Check (Ed25519) | 17 */6 * * * | — | other/config |
| `sh_3dcf8352_rolling_refresh_and_settle.yml` | sh_3dcf8352 Rolling Refresh, Injury PDF Archive & Rebuild | 5 */2 * * * | — | other/config |
| `sh_3dcf8352_run_tests_and_pages_stage.yml` | sh_3dcf8352 Tests, UID Audit & Dashboard Stage | — | — | other/config |
| `sh_5d9766f0_ci.yml` | sh_5d9766f0 isolated CI & optional read-only auth check | — | — | other/config |
| `sh_c57367ad_daily_cycle.yml` | SH c57367ad — Kalshi Demo Cycle (auth-first, gates, research | 23 */6 * * *, 47 6 * * * | write | canonical |
| `sh_e7bad6cb__daily_cycle.yml` | sh_e7bad6cb deep-analysis cycle (auth -> collect -> gates -> | 15 */2 * * * | write | src-script |
| `tests.yml` | tests | — | — | other/config |
| `ws-tracker__sh-411b692f6e42df65.yml` | ws-tracker | 13 */2 * * * | write | other/config |
