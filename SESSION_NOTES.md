# SESSION NOTES (manual, append-only)

_Newest session first. `scripts/build_master_links.py` injects this file verbatim into SUPREME_MASTER_RESEARCH_LINKS.md, so session write-ups survive regeneration._

## Current status — branch `arena/385f96db-savehumanity` (2026-12-25) — price-series integrity

- Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/87
- Session report: [sh_385f96db/SESSION_2026-12-25__sh385f96db__PRICE_SERIES_INTEGRITY.md](sh_385f96db/SESSION_2026-12-25__sh385f96db__PRICE_SERIES_INTEGRITY.md)
- **Finding:** 97.9% of stored price ticks (39,461 of 40,327) came from an empty book (bid 0/ask 0 or bid 0/ask 100) averaged into $0.00 / $0.50 pseudo-prices; 226 of 240 logged "≥ $0.10 moves" (94.2%) were first-quote artifacts, not news.
- **Fix:** mid stored only when `0 < bid ≤ ask < 1`; collector ticks only live-book markets (rest counted as liquidity, not prices); move feed requires an established live baseline (≥600 s) and records its class; suppressed scans counted in `price_move_scan`; retro-audit keeps history instead of deleting it.
- **New analysis surfaces:** `reports/PRICE_TIME_RESEARCH.md` (move audit, book-quality audit, time-to-close volatility, 5 hypotheses), `reports/RANKINGS.md` (event-type ranking at settled-n=0, gate funnel, single/two-gate repair counterfactual that never patches a hard gate), `docs/integrity.html` (new dashboard page).
- **New tests:** [tests/test_price_move_integrity__sh385f96.py](tests/test_price_move_integrity__sh385f96.py) — 7 tests, all passing; full suite green after the registry rebuild.
- Gate reality: 80 signals, **0 bets allowed**; PROVENANCE alone would unlock 30 (37.5%), no second gate binds; NBA mean EV −$0.0798 (negative EV is a finding, not a bug to hide).
- **Live verification (Actions, real demo API, run 51866276267):** 4,316 markets ingested, 162 with a two-sided book, 3,690 bid0/ask0, 246 bid0/ask100 → ticks written 162, **all live-book, 0 without a mid**. Confirms the 96% dead-book rate on fresh data and that the fix works end-to-end. Probe report is a self-updating comment on Issue #87 (agent sandboxes cannot read Actions logs/artifacts).
- Demo trades placed this session: **0** — PROVENANCE still fails (official ingest has never landed) and sandbox egress to `*.kalshi.co` is blocked (TLS EOF). Last verified read-only auth: 2026-12-25T21:32:34Z.
- Canonical workflow `51864640502` (main) finished **success** at 23:43:43Z after ~12 min; my dispatched auth-check run was cancelled by the shared `savehumanity-write` concurrency group (parallel agents queueing) — no green canonical run is claimed for this branch.
- **Why nothing trades (new evidence, Issue #97):** Actions source probe shows 15/21 official sources reachable (all ESPN scoreboards/standings/injuries, NWS, nflverse) while `stats.nba.com` times out and `official.nba.com` 403s. `_live_ingest` refuses Tier-B by design, so PROVENANCE stays red. The first live trade is blocked by a **policy decision**, not a data outage.
- Opened **Issue #95** (duplicate gate taxonomies: `validation.py` persisted vs `gates.py` G01–G10 vs `config/*gates.json`) and **Issue #97** (Tier-A vs pre-registered Tier-B provenance policy). PR: https://github.com/bendiggity33-byte/SaveHumanity/pull/96

## Current status — branch `arena/3b07645c-savehumanity` (2026-12-25)

- Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/65
- Session report (registry/snapshot integrity, test isolation, ticker linker v2): [reports/SESSION_2026-12-25__sh3b07645c__REGISTRY_LINKER_INTEGRITY.md](reports/SESSION_2026-12-25__sh3b07645c__REGISTRY_LINKER_INTEGRITY.md)
- New tests: [tests/test_market_linking__sh3b07645c.py](tests/test_market_linking__sh3b07645c.py) · [tests/conftest.py](tests/conftest.py)
- Linker/per-series code: [savehumanity/sports_data.py](savehumanity/sports_data.py) · [savehumanity/kalshi_markets.py](savehumanity/kalshi_markets.py) · [savehumanity/pipeline.py](savehumanity/pipeline.py)
- Workflow-consolidation issue (46 workflow files): https://github.com/bendiggity33-byte/SaveHumanity/issues/71
- Demo trades placed this session: 0 (sandbox egress blocked; last verified live auth 2026-12-25T21:32:34Z in `data/auth_checks/latest_auth_check.json`). Linker verified on a DB copy: 42 real markets linked (was 0).

## Current status — branch `arena/bb48ee4a-savehumanity` (2026-12-25)

- Branch: https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/bb48ee4a-savehumanity
- Read-only Kalshi DEMO auth check (passing): https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/bb48ee4a-savehumanity/data/auth_checks/latest_auth_check.json
- Auth workflow: https://github.com/bendiggity33-byte/SaveHumanity/actions/workflows/kalshi-demo-auth-check.yml
- Daily live pipeline: https://github.com/bendiggity33-byte/SaveHumanity/actions/workflows/daily-slate-refresh.yml
- Session findings, limitations and open gaps: [LIMITATIONS_AND_FLAGGED_REVIEW.md](LIMITATIONS_AND_FLAGGED_REVIEW.md) (section "Session arena/bb48ee4a")
- Research log for this session: [RESEARCH_LOG.md](RESEARCH_LOG.md)
- Kalshi market ingest module: [savehumanity/kalshi_markets.py](savehumanity/kalshi_markets.py)
- Demo trades placed this session: 0 (see the gap list; no order is placed unless every gate passes).

## Session arena-d6aa0ec7 addition (PR #12 merge)

Parallel implementation merged 2026-12-25 under `savehumanity/arena_d6aa/` (self-contained subpackage; shared module names keep main's versions above):

- [`savehumanity/arena_d6aa/`](https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/d6aa0ec7-savehumanity/savehumanity/arena_d6aa) — dual Ed25519/RSA-PSS signing (`signing.py`), demo REST/WS clients, 10-gate engine, SQLite store, feeds, parlays, weather, reports
- [`reports/SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md`](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/d6aa0ec7-savehumanity/reports/SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md) — its TRADE ANALYSIS & STRATEGY RESEARCH report (seed-fixture PAPER trades, labeled)
- [`FILE_MANIFEST.json`](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/d6aa0ec7-savehumanity/FILE_MANIFEST.json) — Windows-safe `SH-` unique IDs for every file
- Workflows: `tests.yml`, `kalshi-auth-check.yml`, `daily-slate.yml`, `live-tracking.yml`, `pages.yml` (commands point at `savehumanity.arena_d6aa.cli`)
- Governance docs from that session: `LIMITATIONS_AND_FLAGGED_REVIEW.md`, `PROJECT_BOARD.md`, `RESEARCH_LOG.md` (note: `SCIENTIFIC_METHOD.md` / `SUGGESTIONS_AND_CHANGES.md` at root are main's versions from the parallel build)

## Session arena/98297a21 addition (2026-12-25)
Canonical consolidation on branch `arena/98297a21-savehumanity` (claim: [#68](https://github.com/bendiggity33-byte/SaveHumanity/issues/68)):

- Session log: [`SESSION_LOG__sh98297a21.md`](./SESSION_LOG__sh98297a21.md)
- Canonical workflow (auth-check → collect/live → gated demo trades → reports): [`.github/workflows/canonical-cycle__sh98297a21.yml`](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/98297a21-savehumanity/.github/workflows/canonical-cycle__sh98297a21.yml)
- Regression tests: [`tests/test_canonical__sh98297a21.py`](./tests/test_canonical__sh98297a21.py)
- Fixed: `savehumanity/__main__.py` entrypoint, CreateOrder-V2 client (`savehumanity/kalshi_client.py`), NO-side exit pricing (`savehumanity/exits.py`), live-ingest continuation + linkage-preserving upsert (`savehumanity/pipeline.py`, `savehumanity/kalshi_markets.py`)
- Dashboard (projection/bet split): https://bendiggity33-byte.github.io/SaveHumanity/ · Trade analysis: [`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`](./reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) · Rankings: [`reports/RANKINGS.md`](./reports/RANKINGS.md)

## Session arena/0672a977 addition (2026-12-25)
Official-ingest robustness (claim: [#80](https://github.com/bendiggity33-byte/SaveHumanity/issues/80)):
- Session log: [`SESSION_LOG__sh0672a977.md`](./SESSION_LOG__sh0672a977.md)
- Fixes in `savehumanity/sports_data.py` (headers/retries/per-endpoint isolation/ESPN Tier-B fallback) + `savehumanity/pipeline.py` (seed no longer shadows real rows)
- Tests: [`tests/test_official_ingest__sh0672a977.py`](./tests/test_official_ingest__sh0672a977.py)
- Dashboard: https://bendiggity33-byte.github.io/SaveHumanity/

## Session arena/8b3f8f36-savehumanity — PR #60

Stdlib-only parallel system (hashed filenames; blob links on branch
`arena/8b3f8f36-savehumanity`). Integration agent: regenerate this file on
`main` after merge to repoint absolute links and re-verify.

- Main report: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/docs/sh8b3f2a9c_c145c342_TRADE_ANALYSIS_STRATEGY_RESEARCH.md
- Daily slate report: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/docs/sh8b3f2a9c_4850f9b7_DAILY_SLATE_REPORT.md
- Limitations log: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/docs/sh8b3f2a9c_a86a93dc_LIMITATIONS_AND_REVIEW_LOG.md
- Hypothesis & method: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/docs/sh8b3f2a9c_f3539ed3_HYPOTHESIS_AND_SCIENTIFIC_METHOD.md
- Orchestrator: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/system/sh8b3f2a9c_e08a1218_main.py
- Kalshi WS client: https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/system/sh8b3f2a9c_63e37a93_kalshi_ws.py
- Tests (36): https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/8b3f8f36-savehumanity/tests/sh8b3f2a9c_2b541713_test_system.py
- All session files (tree): https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/8b3f8f36-savehumanity/system
