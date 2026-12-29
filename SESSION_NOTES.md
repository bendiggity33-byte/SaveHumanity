# SESSION NOTES (manual, append-only)

_Newest session first. `scripts/build_master_links.py` injects this file verbatim into SUPREME_MASTER_RESEARCH_LINKS.md, so session write-ups survive regeneration._

## Session arena/d59ba290 — ROI made simple, reproducible and rankable (2026-12-29)

- Branch `arena/d59ba290-savehumanity`. No demo order placed and no credential used: this session
  is an analysis engine over settlements already stored, not a trading session.
- **Problem:** ROI figures across the repo were not comparable. The same settlements produced
  +30.8% or −3.9% depending on whether the author allowed a `$0.00` entry, used a mid or an ask,
  counted both team tickers of one game, or included resting orders.
- **Engine:** [`savehumanity/roi.py`](./savehumanity/roi.py) + [`savehumanity/roi_report.py`](./savehumanity/roi_report.py)
  implement frozen spec **`roi-v1`** ([`docs/ROI_METHOD.md`](./docs/ROI_METHOD.md)). One bet
  definition, one fee model (`7% × p × (1−p)`), one settlement rule, three never-blended tiers
  (signals / market-control / demo). CLI: `build` · `rank` · `verify` · `all`.
- **Reproducibility:** `data/roi/roi_dataset_v1.json` is frozen with
  `dataset_sha256 = d83fe903406a686229070e28619bf13e32628d246e40920ed7b8450e9357fb1c`.
  `verify` re-derives it from the live DB and exits non-zero on drift. Two consecutive `rank`
  passes are byte-identical across all six artifacts (asserted in CI).
  One command: `python -m savehumanity.roi all` (or `scripts/run_roi__sh_d59ba290.py`).
- **Plain-English output:** [`reports/ROI_SIMPLE.md`](./reports/ROI_SIMPLE.md) and
  [`reports/roi_dashboard.html`](./reports/roi_dashboard.html); machine-readable
  [`reports/roi/`](./reports/roi/).
- **Autopsy result (the headline finding):** buy-YES on every resolved market returns **+28.7%**
  if `$0.00` entries are allowed, **−3.1%** at mid with a positive price, **−3.9%** at the
  executable ask. 121 of 243 markets had a last observed price of exactly $0.00 — a fake free
  contract. The engine now refuses any entry outside `(0, 1)` and prices market tests off the
  executable side of the book.
- **Ranking discipline:** sorted by the 5th-percentile bootstrap ROI lower bound (not raw ROI),
  `RANKED` at n ≥ 30, identical bet sets collapsed before Benjamini–Hochberg. Ranking by raw ROI
  is what let 2–3 bet groups top earlier boards.
- **Current honest numbers:** 57 settled model signals → whole-signal ROI −4.9%; `BET` +19.0%
  (n=11) vs `REJECT` −8.0% (n=46), spread +27.0%; Brier 0.2048 (better than a coin flip); 0 of 20
  groups with n ≥ 30 both profitable and q<0.10. Demo tier: 2 realised trades.
- **Overfitting tripwire (`roi-v1.3`):** the board is ranked by LCB, which answers "could this be
  luck?" but not "did this only work once". A chronological holdout (median timestamp split, 11
  frozen candidates, ≥5 bets per half) answers the second. Result: `EV_GE_0.05` (+51.0% → +27.0%)
  and `GATES_GE_8` (+24.5% → +3.1%) earn in both halves; `DECISION_BET` earns +36.3% on 10 early
  bets and has exactly 1 late bet, which lost. The headline BET edge is a first-half phenomenon.
  Reported, not hidden — the verdict never affects a rank.
- **Data-coverage fix (`roi-v1.1`):** the canonical DB was missing finalized resolutions that exist
  in `data/sh8b3f2a9c_74c494d2_resolutions.jsonl` — including a full NBA game with 460 archived
  price ticks and no stored settlement. The engine now merges such timestamped captures *under*
  the DB (DB always wins, conflicts reported, `resolution_source` recorded on every row). Evidence
  base: 51→57 settled signals, 155→243 resolved markets, 0 conflicts.
- **Tests:** 43 new tests in [`tests/test_roi__sh_d59ba290.py`](./tests/test_roi__sh_d59ba290.py)
  pin the arithmetic, the no-impossible-fills rule, the no-lookahead rule, the de-duplication, the
  anti-fluke ranking guardrail and hash stability. Full suite green.
- **Automation:** [`.github/workflows/roi-board__sh_d59ba290.yml`](./.github/workflows/roi-board__sh_d59ba290.yml)
  — every 6 h: unit tests → build → verify → rank → determinism re-run → commit artifacts.
- **Next session, in priority order:** (1) raise settled-signal count, which is the only real
  constraint — 246 of 297 signals are unresolved; (2) run the same engine per category once
  non-sports categories have settled model signals; (3) feed the `BET`-vs-`REJECT` spread into the
  staking ladder only after n ≥ 30.

## Session arena/41d75d7f — Kalshi category universe probe + reachability analysis (2026-12-28)

- Claim: [#206](https://github.com/bendiggity33-byte/SaveHumanity/issues/206) · PR (merged): [#218](https://github.com/bendiggity33-byte/SaveHumanity/pull/218) · fixes on branch `arena/41d75d7f-savehumanity`
- **No demo order placed in this session, on purpose.** Eligibility for a category cannot be verified without an order. The only evidence available is the documented sports 403 (#110). Placing an untested order would trade outside the pre-registered gates while incident #182 is open. Owner decision requested (see the analysis report, D1–D3).
- Built a **read-only, public-GET-only** probe: [`savehumanity/category_probe__sh41d75d7f.py`](./savehumanity/category_probe__sh41d75d7f.py). It guards its paths (order and portfolio paths are refused before the transport is reached), sends no credentials, and never signs a request. 18 offline tests: [`tests/test_category_probe__sh41d75d7f.py`](./tests/test_category_probe__sh41d75d7f.py).
- Manual workflow: [`.github/workflows/category-probe__sh41d75d7f.yml`](./.github/workflows/category-probe__sh41d75d7f.yml). It needs no secrets, and it commits its results to the branch with `[skip ci]`.
- **Verified live (six Actions runs, all `success`).** The final snapshot is run `52198597542`: 17,503 open events and 161,836 listed markets, with no truncation. Results: [`data/category_probe/category_probe__sh41d75d7f.json`](./data/category_probe/category_probe__sh41d75d7f.json) · history [`history__sh41d75d7f.jsonl`](./data/category_probe/history__sh41d75d7f.jsonl) · auto table [`CATEGORY_REACHABILITY__sh41d75d7f.md`](./reports/CATEGORY_REACHABILITY__sh41d75d7f.md).
- **Analysis and limitations:** [`reports/CATEGORY_REACHABILITY_ANALYSIS__sh41d75d7f.md`](./reports/CATEGORY_REACHABILITY_ANALYSIS__sh41d75d7f.md). Ranking tables, rejected candidates R1–R6, ten performance questions, decisions D1–D3, flagged items L1–L12.
- Findings: sports and the other documented-block categories hold 66.1% of open markets, but only 3.6% of all open markets have a two-sided book. `KXHIGH*` weather has 119 two-sided books out of 366 (32.5%), the highest share outside sports. Crypto has a median time to close of about 17 h. Mentions has no live books.
- Defects found and fixed during the live runs: pagination truncation (events and markets were silently cut off, now flagged and then removed by 1,000-row pages), and a block-list label mismatch ("Tech and Science" vs "Science and Technology"), which had understated the block total.
- **Files for the integration agent** (new, not yet in `file_registry.json`; not regenerated here): `savehumanity/category_probe__sh41d75d7f.py`, `tests/test_category_probe__sh41d75d7f.py`, `.github/workflows/category-probe__sh41d75d7f.yml`, `data/category_probe/*`, `reports/CATEGORY_REACHABILITY*__sh41d75d7f.md`.
- Pre-existing `main` failures seen (not caused here): `file_registry` freshness test, `sh_5d218550` staking tests, `sh_e7bad6cb` deep-analysis artifact test.

## Integration — branch `arena/38396c98-savehumanity` (2026-12-26) — PR #154 landed + registered

- Task: issue [#148](https://github.com/bendiggity33-byte/SaveHumanity/issues/148) (integration handoff from session arena/a257281c, claim #125) · Claim: [#167](https://github.com/bendiggity33-byte/SaveHumanity/issues/167)
- Merged PR [#154](https://github.com/bendiggity33-byte/SaveHumanity/pull/154) (offline deterministic research-audit pack; 18/18 focused tests re-verified pre-merge in an overlay: no secrets, no network calls, purely additive).
- Registered pack (12 files, all in `file_registry.json`, 0 collisions):
  - Package: [savehumanity_a257281c/](./savehumanity_a257281c/) — [evidence](./savehumanity_a257281c/evidence__sh_a257281c_e4f3a3c0bb2e52f7.py) · [report CLI](./savehumanity_a257281c/report__sh_a257281c_ce69b5d7900ff002.py) · [statistics](./savehumanity_a257281c/statistics__sh_a257281c_b475efaa8d69d0c6.py)
  - Tests: [tests/test_research_audit_a257281c__sh_a257281c_7d133643f66ae91d.py](./tests/test_research_audit_a257281c__sh_a257281c_7d133643f66ae91d.py) (18 tests)
  - Reports: [research/arena-a257281c/](./research/arena-a257281c/) — [README](./research/arena-a257281c/README__sh_a257281c_bbcd26eaa7bbb280.md) · [TRADE_ANALYSIS_STRATEGY_RESEARCH](./research/arena-a257281c/TRADE_ANALYSIS_STRATEGY_RESEARCH_a257281c__sh-c556cf4def290906.md) · [OFFLINE_RESEARCH_AUDIT JSON](./research/arena-a257281c/OFFLINE_RESEARCH_AUDIT_a257281c__sh-75ffe9a334681f98.json)
- `file_registry.json` regenerated deterministically (`savehumanity.ids.write_registry`): 1,446 → 1,510 files after merging latest main (incl. the 12 a257281c files + packs merged by parallel sessions), 0 unique-id collisions; registry-freshness test green.
- `SUPREME_MASTER_RESEARCH_LINKS.md` regenerated via `scripts/build_master_links.py` (all 1,510 tracked files incl. the new pack, GitHub links + sha256 + unique ids); the two prior tail additions (3cd693a6, 909f6a0c) — dropped from main by a later regeneration — re-appended verbatim so no session links were lost.
- Unfiltered suite on the final merged tree: **733 passed, 3 xfailed, 4 xpassed** (was 665 passed + 1 failed on main: the registry-freshness failure #148 reported — fixed by the rebuild). Caveat: main defect [#171](https://github.com/bendiggity33-byte/SaveHumanity/issues/171) (sh_5d9766f0 build test restamps committed artifacts with wall-clock timestamps) makes the suite non-idempotent — green in a single run from a clean tree (registry test collects before the mutator), staled only by the mutator itself. a257281c focused tests 18/18.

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
