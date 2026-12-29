# Suggestions, tests & change log

Rule: a suggestion is *tested*, then implemented or removed — with the evidence
recorded here. Nothing enters the gate policy on vibes.

| # | Suggestion | Test | Verdict |
|---|---|---|---|
| S1 | Publish disagreement |A−B| as headline, blend underneath | Offline seed run: disagreement correctly ranks confidence tiers (0.07→B/C vs 0.15→C) and halves/quarters units via sizing penalty. | **Implemented** (simulation, estimators, dashboard). |
| S2 | Pin HCA to measured home-win rate | Unit: HCA>0 at 58.5% NBA rate (≈2.7pts), 4.6pts at 66% WBB rate; never fit. | **Implemented**. |
| S3 | Refuse |luck z|>2 leans | Gate G6 + tests. | **Implemented**. |
| S4 | 1-unit confidence sizing (½-Kelly, disagreement-penalized, 0.25u steps, ≤3u) | Unit tests incl. negative-EV → 0u. | **Implemented**. |
| S5 | Parlay: print ρ-adjusted price AND naive product | Seed parlay: naive 76.38¢ vs adjusted 76.44¢ with explicit `assumed-zero` flag. | **Implemented**; measured-ρ path activates with real co-hit logs. |
| S6 | Market-anchored prior weighted by OOS log-loss | Unit test: 25-history case weights model >0.5. | **Implemented** (uncalibrated flag until n≥20 settled). |
| S7 | Pure-Python signing fallback (no cryptography dependency) | RFC 8032 vector + OpenSSL PSS verification of generated RSA key. | **Implemented & verified**. |
| S8 | Tamper-evident ledger (publish pre-tip, verify post-settlement) | Unit test: hash edit detected; live seed run chain verified (6 entries). | **Implemented**. |
| S9 | Tighten gates to 9/10 when disagreement >0.15 | Needs ≥100 settled live trades to measure corr(disagreement, win). | **Queued** — standing question #3 in every report. |
| S10 | Closing-line-value entry timing (wait for better price if CLV model predicts drift) | Needs price-time ticks from live-tracking workflow first. | **Queued** — tick collection is live in code/workflows. |
| S11 | Weather: enter only on revision-stable forecasts (<1.5°F/h) | Needs NWS+Kalshi live overlap (Actions). Code + strategy frozen. | **Queued for first live slate**. |
| S12 | Always-on WS host (24/7) replacing 5-min polls | Platform limit L6; dispatch-mode WS implemented. | **Removed from Actions design**; revisit if a host is provided. |

## Change log
- 2026-12-29 — arena/2d33ae93: ROI ranking made reproducible and simple (S30, S31). Snapshot + manifests committed; report `reports/ROI_RANKING.md`; CI check added.
- 2026-12-25 — Initial end-to-end build (session claim: issue #1). Stdlib-only core:
  dual Ed25519/RSA-PSS signing, Kalshi demo REST+WS clients, ESPN/BRef/injury/NWS feed
  adapters with provenance, two-estimator simulation, 10-gate policy at 75% (8/10),
  1-unit sizing, pre-registration, tamper-evident ledger, settlement from verified
  finals, analytics/report/dashboard/master-links, 5 GitHub Actions workflows.
  Verified locally: 12 unit tests pass; seed pipeline settles 3 paper trades
  (2W/1L synthetic) with ledger chain OK. No real-money path exists in code.
| S13 | Migrate order placement to CreateOrder V2 (`/portfolio/events/orders`) | Official-docs verification 2026-12-25 + unit tests pinning bid/ask mapping, dollar-string price, idempotency | **Implemented** (canonical client/exits/mock; legacy-body assertion test updated) |
| S14 | Live ingest must continue past Kalshi auth failure | Regression test: failing balance client still runs official sports ingest | **Implemented** (removed early return in `_live_ingest`) |
| S15 | Market upsert must preserve game linkage | Regression test: `game_id/market_kind` survive re-ingest | **Implemented** (ON CONFLICT DO UPDATE; duplicate ingest deleted) |
| S16 | Market-slate estimator B must be independent of the market (v1 used opposite-leg quote; disagreement≡edge, AGREEMENT failed 11/12 BETs) | Audit of committed DB + counterfactual recompute: new \|pA−pB\| 0.004–0.052 on the 10 traded matchups; mock E2E: AGREEMENT 44/44 under v2 | **Implemented as SH-STRAT-005 v2** (session sh20e0bddf): win-rate-logistic B, margin sigma=sd fix; v1 frozen as history |
| S17 | Exit hard-stop needs an absolute adverse-move floor (penny guard) | Trade 1 replay: $0.02→$0.01 exited −$1.25 with EV_now +$0.250; unit tests pin $0.02→$0.01 HOLD vs $0.40→$0.20 EXIT | **Implemented (exits v3)**; no effect on current open positions (entries ≥$0.21) |
| S18 | Never blind-SELL resting/unfilled orders | Trade 2 SELL 403 in limitations_log; unit test: resting trade → EXIT_DEFERRED_UNFILLED, status unchanged | **Implemented (exits v3)** + order-status refresh helper |
| S19 | Report realized PnL must include closed exits; provenance banner per-source | Regenerated report: realized −$1.25 now in headline (was $0.00); MIXED banner replaces false SYNTHETIC label on demo trades | **Implemented** (reports.py, dashboard.py) |
| S20 | Collector transient-failure retry for ESPN/NWS | Unit test: timeout,timeout,200 → success attempts=3; HTTP 403 → attempts=1 | **Implemented** (collectors._fetch) |
| S16 | LIQUIDITY gate: 1e-9 epsilon on spread<=limit (cent spreads computed as ask-bid floats stored 0.06000000000000005 and failed a $0.06 limit) | Evidence: 44 rows in DB validation_gates (2026-12-26 snapshot via deep_analysis); unit tests pin artifact passes / 0.061 still fails in both validation evaluators | **Implemented & tested** (savehumanity/validation.py; tests/test_deep_analysis__sh3907b619.py). Twin float comparison in gates.py G09 flagged for #95 owner, not changed here. |
| S17 | RISK_LIMITS semantics: a 0-unit plan (EV below first priced tier) currently fails the hard gate, double-counting EDGE_EV's root cause (135/177 failures, 105 near-miss rejects affected in attribution) | Quantified by deep_analysis gate ablation; decision replay NOT yet run | **Queued — needs pre-registered -v3 semantics + owner sign-off.** Replay stored signals under both semantics; BET/REJECT outcomes must be identical, only pass fractions/reasons may change. Never edit frozen specs in place. |
| S18 | Kalshi series->category coverage: extend prefix map from ingested demo titles (Other was 40.76% of 26,219 markets) | deep_analysis category_coverage: remapped Other = 1.15%; regression tests pin NBA/NFL/NCAA mappings unchanged | **Implemented & tested** (savehumanity/config.py; stored rows self-heal on next ingest via upsert category refresh). Remaining ~1.15% = KXQUICKSETTLE novelty + city-suffix snow long tail. |
| S19 | Read-only deep_analysis as a standing cycle step (gate ablation + Wilson-CI rankings + calibration + time-price buckets) | Runs in ~2s over 640,941 ticks; DB opened mode=ro (hash-unchanged test) | **Implemented & tested** (savehumanity/deep_analysis.py). Recommend wiring into the canonical daily workflow by the #71 consolidation owner; not added here to avoid workflow-scope overlap. |

## Session arena/b43229d2 (2026-12-28, claim #195)
- IMPLEMENTED: Dashboard shows latest-per-game / latest-per-signal only (defect #188) with all-history totals printed alongside — repeated pipeline cycles no longer repeat headline rows.
- IMPLEMENTED: Canonical cycle persistence rewritten (#182): never rebase the binary DB; fresh whole-file commit on latest origin + TEXT-ONLY fallback + DB workflow-artifact upload + `data/ledger_export.jsonl` text mirror + read-only demo-order reconcile step.
- TESTED: Seed E2E (8 signals, 0 bets by PROVENANCE design, ledger verified); dashboard dedup regression tests; YAML + embedded bash syntax validated.
- OPEN (needs owner/Actions): reconcile run 52013461482 demo orders vs DB before next live dispatch (#182); RISK_LIMITS 0-unit-plan pass semantics (deep_analysis Q1, pre-register -v3 if adopted); persist live NWS revisions (canonical weather table is seed-only to date).

## Session arena/2b67ba44-savehumanity (2026-12-28) — suggestions implemented / queued
| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| S21 | Replace frozen-count tests with artifact invariants (records == gate-evaluations artifact rows; settled set grows with finals; registry volatile = run-output paths) | 3 previously-failing tests now assert invariants and pass as data grows (17 records, 12 settlements on 2026-12-28) | **Implemented & tested** |
| S22 | Standing read-only session report: two-book separation, stale-resting detector, gate repair counterfactual, seconds-to-close deciles, decided-market guard (ticker game-date, not Kalshi expiration deadline) | `savehumanity/session_analysis__sh2b67ba44.py` + `reports/SESSION_2026-12-28__sh2b67ba44__TRADE_ANALYSIS.md`; generator unit tests pin DB read-only | **Implemented & tested** |
| S23 | Reconcile DB/demo book vs ledger book and settle/exit the 7 past-date resting trades from verified finals (P0) | Report Q1; resting statuses persist in DB snapshot while games Dec 26–27 are decided | **Queued — needs demo order-status read + ESPN/NBA finals join (Actions egress)** |
| S24 | Decide AGREEMENT-as-hard-gate vs Low-tier mitigation in a pre-registered v3 (all 10 current DB trades failed AGREEMENT) | Entry disagreement 0.167–0.522 on every BET | **Queued — pre-registration required, do not edit frozen specs** |
| S25 | Exclude series-initialization ticks (from_price=$0.00) from ≥$0.10 jump detection/news attribution | Top jumps in price_moves are 0.00→0.995 artifacts with NO_NEWS_FOUND | **Queued — price_tracker owner** |
## Session arena/f7b3867f-savehumanity (2026-12-28) — gate-config sweep + settlement audit
| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| SWEEP-v1 | Replay ALL stored signals (deduped latest-per-key, 63 of 193) under competing gate configurations on identical stored gate evaluations: thresholds 5-10 × 5 hard sets, EV floors, leave-one-gate-out; outcome layer via Kalshi demo poll resolutions; time×price with series-init exclusion | Frozen spec `strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json` (sha256 e192f232… verified at runtime); `reports/GATE_SWEEP_AND_SETTLEMENT_AUDIT__shf7b3867f.md`; frozen 8/10 selects 4/63 (RISK_LIMITS binds: ≥8-pass=16 → both-hard=4; thresholds 5–8 identical); resolved subset 19 signals, model Brier 0.2293 vs market 0.2601 (small-n, no promotion) | **Implemented & tested** (`savehumanity/gate_sweep__shf7b3867f.py`, 15 tests; DB read-only, hash-unchanged test) |
| S26 | Review THESIS_INVALIDATED exit: exit when model EV<0 at a *higher* current price can dump positions the market is moving toward (trade 2: exited $0.39→$0.50, +$0.66 booked; ticker later resolved YES — hold-to-settle gross would have been +$3.66) | Trade 2 exit_reason + Kalshi resolution OKC=yes; sweep report §4/§6 | **Queued — pre-registered exit-rule v-next required; booked PnL stands, no retroactive rewrite** |
| S27 | Sweep v2 universe: first-signal-per-key (not latest) + current $0.10 entry floor / $0.20 gap cap as explicit config dimensions | Latest-per-key rows carry RISK_LIMITS dup/used_today state (funnel above); stored gates predate a0e84508 floors (selected LAL $0.02 = penny-EV inflation) | **Queued — new frozen preregistration before running** |
| S25-update | Series-init exclusion implemented in sweep time×price studies (DB: 1,848 init moves excluded; WS addendum: identical-price rows excluded, 9,880) | Report §5/§5b; unit tests pin 0.00→0.50 not counted as a move/jump | **Implemented for sweep studies** (canonical price_tracker owner still to adopt in live jump alerts) |
## Kalshi 4.0 session arena/726d6842 (claim #282) — implemented & tested this session
| ID | Suggestion | Evidence | Status |
|---|---|---|---|
| S26 | Dual-source settlement bridge (Kalshi finalized poll + ESPN verified finals, agreement-required) for resting demo trades, as reusable canonical logic | `savehumanity/kalshi4_726d6842.py:settle_resting_trades`; 7/8 resting trades settle (3W/4L, net +$3.77, PB p=0.28 — not significant); CLEBOS correctly unsettled (game not played at collection time) | **Implemented (isolated); canonical integration proposed, not merged into frozen code** |
| S27 | Gate-count counterfactual ablation k=0..10 on identical frozen signals before any threshold change | CF n=35 settled of 89 live signals; k≥8 ROI net +32.0% (n=14, PB p=0.10), k≤7 ≈0–2%, k=10 n=1 −104%. Preregistered promotion rule (n≥30 + Wilson>breakeven) NOT met → canonical ≥8/10+hard unchanged | **Implemented & tested; no live threshold changed** |
| S28 | Poisson-binomial breakeven test (per-trade p_i=(cost+fee)/contracts) instead of comparing trade-count Win% to contract-weighted breakeven | `summarise_pnl` PB test in payload; penny trade (125@2¢) no longer distorts significance | **Implemented & tested** |
| S29 | Exclude placeholder books (bid=0/ask=1, spread≥0.5) from tick spread/activity/jump statistics | Tick-derived jumps: 11/14 aligned (p=0.029, small n); spread buckets recomputed on valid quotes only | **Implemented & tested** |
| S30 | Freeze the ROI inputs as a checksummed snapshot CSV (not a 23 MB DB) so any reviewer can reproduce the ranking. Replay spec's DB hash had already drifted. | Export of the live DB reproduces 297/51/120/126 status counts; `rank --check` passes; tamper test rejects a changed row. | **Implemented** (`savehumanity/roi_rank.py`, `tests/test_roi_rank.py`). |
| S31 | Rank signal groups by counterfactual flat-stake ROI with Bonferroni family correction, Wilson CI and a chronological walk-forward check; collapse identical signal sets into one test. | Hand-computed unit test; NBA-level net matches replay per-contract total (−$1.33). Result: 0 significant groups at n=51. | **Implemented**; re-run when v2 signals settle. |
| S30 | Estimator A vs market restricted to home-side moneylines (prop yes_mid is not a game prob) | n=24 linked, mean \|A−market\|=0.174 — estimator A (single-hash ESPN Tier-B batch) disagrees with demo market materially; no ROI claimed | **Implemented; input provenance flagged (L26)** |
## Session arena/292edc48 (2026-12-28, claim #275) — Kalshi 4.0
| S26 | Pipeline re-emission idempotency: skip identical simulations/signals inside the market SLA window instead of inserting duplicates every cycle | Canonical DB audit: 48 redundant sim rows/4 games, 98 redundant signals/10 keys (95 unique of 193); second seed run now adds 0 rows | **Implemented & tested** (`pipeline.py` guards + regression test) |
| S27 | Filter dead (0/0) and placeholder (0/1) quotes at collection time; 91.7% of stored market rows are one or the other and they poison MTM/time-price studies | 24,593 dead + 6,091 placeholder of 33,472 rows; 2 resting trades MTM at 0-bid artifacts | **Queued — collectors owner** |
| S28 | Gate-count threshold is not the binding constraint (flat 0–8 under canonical hard gates); do not tune min-passes on model EV — tune only on post-freeze verified settlements | Ablation: 12 accepted at every k≤8; SH-STRAT-007 frozen for future OOS | **Implemented as frozen candidate; promotion blocked until verified finals exist** |
| S29 | News lookup for ≥$0.10 jumps needs retry/backoff (414 fetch failures 503/429; 89.6% NO_NEWS_FOUND) | price_moves news_status distribution | **Queued — price_tracker owner** |
| S30 | Venue-aware slate variant is the largest open error source (HCA sensitivity +0.08 prob vs MC stderr 0.003); prioritize official schedule join over more MC sims | MC rerun sensitivity table | **Queued — needs verified official schedule feed** |
| S31 | Single dead-book price rule (`usable_yes_price`) for markets ingest, exits, pipeline pricing, weather study, dashboard; repair stored mids | 30,684 poisoned market mids (91.7%) from empty books fed exit decisions (#7/#8 held at fake $0.50); repaired 32,001+31,053; tests incl. #7 TAKE_PROFIT/#8 HARD_STOP reproduction | **Implemented & tested** |
| S32 | Permanent gate-configuration tournament + strategy leaderboard (432 configs, walk-forward STABLE, eligible n>=10, ablation) | `gate_tournament.py`; emitting counterfactual = 1 bet; drop-one ablation unlocks 0 (joint constraint); `reports/STRATEGY_LEADERBOARD__sh4b843912.md` | **Implemented & tested** |
| S33 | Third independent estimator (winpct-logit) logged per sim + calibration harness; emitting A/B unchanged | `estimator_c_winpct_logit`, `calibration_report`, simulations.estimator_c_home_win (migration) | **Implemented & tested** (slope VERIFY) |
| S34 | Wire multi-league Tier-B ESPN (standings+scoreboards, 5 leagues) + slate-final linker; fix CODE_FEED_SPORT NCAA keys | NFL/NCAA team_stats were seed-only; `NCAAB`/`NCAAW` matched no SPORT_MAP key | **Implemented & tested** (live landing awaits Actions cycle) |
| S35 | Exchange-resolution settlement planner (dry-run) + owner flag; live weather via Open-Meteo for international universe | market_resolutions had no consumer; weather_events seed-only; NWS cannot cover Tokyo..Sao Paulo titles | **Implemented & tested**; flag decision -> owner |
| S36 | Canonical v4 workflow consolidating auth/collect/live/tournament/tests/commit-back | 79 workflow files flagged since #71; v4 proposed replacement, nothing deleted | **Implemented** (owner consolidation pending) |

| S37 | sh73ffd36c: enforce universal price-integrity precondition [0.05,0.95] in live slate path too (currently Config.min_entry_price_usd=0.10 is gate-level; backtest showed thr=0 configs bet artifact prices) | backtest_tournament universal precondition; audit market_slate signal path for the same hole | **Proposed** (backtest-side implemented) |
| S38 | sh73ffd36c: ridge-stabilized blend logistic (ridge≈1.0 on standardized features) as amendment v2 — NBA blend elo-coefficient flips negative (−0.074); tennis blend logloss 0.69-0.70 vs diff 0.655 | coefficients diagnostic in session report §3 | **Proposed, test in-sample first** |
| S39 | sh73ffd36c: NCAA prob-quality ingestion (KenPom-style ratings history) — no odds, calibration only; and SBR quarter-score 1H/2H market study (home_2H_spread exists in source) | data/external has NBA/NFL/MLB/NHL/tennis/soccer only | **Proposed** |
| S40 | sh73ffd36c: live collector — also tick short-dated series near settlement (only 2/600 resolved tickers have ticks) | kalshi_db_analysis__sh73ffd36c.json | **Proposed** (Actions collect change) |
| S41 | sh73ffd36c: tiered/Kelly sizing evaluation on tournament winners is meaningless while all fee-adj ROIs ≤0 on sharp prices — revisit only if a config clears Bonferroni | BACKTEST_TOURNAMENT__sh73ffd36c.md | **Deferred by evidence** |
| S42 | sh73ffd36c: src/ parallel client (h265218fff19) received the same 410 read-host routing + exact-hostname guard as canonical savehumanity client; canonical remains authoritative, src kept consistent to avoid a silently-broken second live path | src/h265218fff19__kalshi_client.py; tests/test_src_read_routing__sh73ffd36c.py | **Implemented & tested** |
## Session arena/5b82e809-savehumanity (2026-12-29) — implemented this session
| ID | Suggestion | Evidence | Status |
|---|---|---|---|
| S-5b1 | Route Kalshi demo GETs to the read host and writes to the trading host (410 read_endpoint_moved killed every cycle) | Base `pipeline_summary.json`/`auth_check_summary.json` 410s; `kalshi_client._base_for_method` + config host families; 12 tests in `tests/test_kalshi_read_trade_routing__sh5b82e809.py` | **Implemented & tested**; live confirmation via Actions live run (see session log addendum) |
| S-5b2 | Per-series settled-market pulls in resolution ingest (generic sweep crowded out by FX series; 0 traded moneylines captured) | 600 resolutions / 0 KXNBAGAME at freeze; `ingest_resolutions` series loop; `tests/test_resolution_ingest__sh5b82e809.py` | **Implemented & tested** |
| S-5b3 | Frozen-spec realized settlement replay (v1 S1-only → v2 multi-source) joining all stored signals to verified outcomes with ladder staking, 144-config grid, Bonferroni + walk-forward flags | Specs sha256 b0d26f05…/822066b5…; `reports/SETTLEMENT_REPLAY__sh5b82e809.md`; 17 settled = 5 games, stored-BET +$8.46 (p=0.37), 0 STABLE / 0 significant | **Implemented & tested** (20 tests); re-run as settlements accumulate (target ≥30 distinct games) |
| S-5b4 | ISO-timestamp-safe settlement evidence handling (`_to_epoch`) for all resolution consumers | `market_resolutions.settlement_ts` is ISO text; v1 float() latent crash | **Implemented in replay module**; audit `resolution_settlement.py` queued |
| S-5b5 | Effective-sample disclosure in replay report (distinct games/tickers alongside signal n) | 17 signals = 5 games; calibration buckets are paired-leg noise | **Implemented** in report rendering |

## Session arena/2f20767d-savehumanity (2026-12-29) — category expansion
| ID | Suggestion | Evidence | Status |
|---|---|---|---|
| S-C1 | Discover elections/politics/mentions/culture series from the live `/events` category listing instead of hard-coding tickers | 19,959 Elections + 12,325 Entertainment markets live (category_probe 2026-12-28) vs 0 stored; `discover_category_series()` + tests | **Implemented & tested**; live landing on first workflow dispatch (sandbox egress blocked) |
| S-C2 | Wire `ingest_research_markets` into the hourly live leg (it had no production caller) + extend default resolution sweeps beyond sports | Pipeline called global+sports only in `_collect`/`_live_ingest`; 0 tick-joined non-sports resolutions | **Implemented & tested** (fail-soft wrapper) |
| S-C3 | Category-specific probabilistic models (weather Normal σ-by-lead, GBM thresholds, Poisson/NB counts, shrunk-poll elections, shrunk-trend culture) frozen in prereg `SH-CATEGORY-EXPANSION-v1` before evaluation | `category_models.py`; 21 new tests | **Implemented & tested**; REAL ROI still INSUFFICIENT_DATA (inputs not yet persisted live) |
| S-C4 | Per-category 10-gate rosters + k=1..10 × 4 hard-set tournament (40 configs/cat) with geo-block research-only semantics | `category_gates.py`, `category_sweep.py`; synthetic corr(k,ROI)=+0.01, max best |t|=2.51/400 cells (winner's curse) | **Implemented & tested**; no config promoted (spec rule) |
| S-C5 | Fix `refresh_live_weather` closed-contract ordering (ASC close_time selected only already-closed markets → zero live events) | DB held only 6 SEED_SYNTHETIC weather_events; regression test (300 closed + 1 open) | **Implemented & tested**; verify `events_created≥1` next Actions live run |
| S-C6 | Emit research-only category signals (model prob + gate eval logged) for Weather/Crypto/Economics, then accumulate ≥30 settled/category before any promotion discussion | REAL tier: 0 tick-joined non-sports resolutions; inputs never persisted | **Queued — next session** (needs S-C1 live landing first) |
| S-C7 | Validate weather lead-time σ table against realised forecast errors from stored revisions; amend only via -v2 prereg | Synthetic tier: weather best ≈ breakeven (t=0.01) under 1.3×σ_true DGP | **Queued** |
## Session arena/6cae3694-savehumanity (2026-12-29) — Kalshi 4.0: ROI analysis, simple + reproducible + ranked

| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| S31 | ROI analysis needs a human front door: one page separating recorded vs counterfactual vs ladder-replay vs model-implied ROI (R1–R6), plus the ranked best-signals table by realized ROI | `reports/ROI_ANALYSIS.md` (all numbers recomputed, none hand-copied) | **Implemented** |
| S32 | Reproduce the ROI results with one command and gate it in CI (content-addressed payload; `--check` fails on drift) | `python3 -m savehumanity.roi_rank__sh6cae3694`; `scripts/reproduce_roi.sh`; `.github/workflows/roi-reproduce__sh6cae3694.yml`; 17 tests | **Implemented & tested** (firewall: committed DB is the fixture) |
| S33 | Rank best signals by realized ROI (not model-implied EV) and publish CSV for downstream joins | `data/signal_roi_rankings__sh6cae3694.csv` (51 settled rows, total order, unstaked last) | **Implemented** |
| S34 | Regenerate `file_registry.json` — committed registry was stale (8 tracked files unregistered incl. injuries 20261229T053110Z + trade_analysis_report_20261229_sh23c06cc66c8c1.md) | test `test_registry_current_except_volatile_run_outputs` failed pre-session; clean after regen (2416 files, 0 collisions) | **Implemented & tested** |
| S35 | Adopt `roi_rank --check` into the canonical daily workflow (path-scoped standalone workflow added this session) | `.github/workflows/roi-reproduce__sh6cae3694.yml` | **Queued — canonical workflow owner (avoid scope overlap)** |
| S36 | DB drift vs frozen replay hash (`dd56cf…` at session start, `23fed693…` after merging main) vs frozen `58b8d3c2…`: frozen artifacts must not be rewritten; new report pins current hashes instead (regenerated post-merge) | `reports/ROI_ANALYSIS.md §9`; this session's flagged-limitations entry L-6c1 | **Documented; frozen spec untouched** |

## Session arena/6b5aadc9-savehumanity (2026-12-29) — DEFECT #314: SAMPLE_MC can never pass

Context: the owner has now configured `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`, so the
scheduled canonical cycle will really run and place demo orders. That makes the
long-documented, never-fixed gate-floor defect live-impacting rather than cosmetic.

| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| S-6b1 | Every scheduled cycle must run a simulation count that can actually pass gate SAMPLE_MC | Reproduced independently from the canonical DB: `SAMPLE_MC` passes **301/301 (100%)** at `n_sims=20000` but **0/50 (0%)** at `n_sims=6000` | **Implemented & tested** |
| S-6b2 | Make the gate floor fail-closed in config, not just correct in YAML | `Config.from_env()` now calls `assert_sims_meet_gate_floor()`; `SH_N_SIMULATIONS=6000` raises `ValueError` naming the gate, the floor and the remedy instead of silently producing 9-gate evaluations | **Implemented & tested** |
| S-6b3 | A static CI invariant so a new workflow cannot reintroduce a sub-floor count | `tests/test_sim_count_gate_floor__sh6b5aadc9.py` parses all 88 workflows for `SH_N_SIMULATIONS` / `--n-sims` / `--sims` / `SIMS:-N` and asserts each `>= Config.min_simulations`; a separate test asserts the patterns still match (guards against pattern drift) | **Implemented & tested** |
| S-6b4 | Record that 6,000 fails on **both** SAMPLE_MC terms, not only the count | `sqrt(0.5·0.5/6000)=0.00645 > 0.005`; measured `mc_stderr=0.00644` at n=6000 vs `0.00353` at n=20000. So option B (lower the floor) would have papered over a genuine precision shortfall | **Documented** — option A (20,000) taken |
| S-6b5 | Confirm the fix is free before taking it | `simulate_game` timed at **0.02s (6,000)** vs **0.07s (20,000)** per game; the 25-minute workflow timeout is network-bound, so the raise costs nothing | **Implemented** |
| S-6b6 | Confirm the fix is a sample-size change only, not a strategy change | Same seed, `estimator_b_home_win` moves by less than 2 MC stderr between 6,000 and 20,000 (pinned by test) — live and backtest signals stay comparable | **Implemented & tested** |

**Why this mattered:** with secrets live, every signal the canonical cycle produced
would have been scored against **9 gates instead of 10**. The live policy was
silently "≥8 of 9" while the frozen spec and every backtest ran "≥8 of 10", and all
gate-count ablations mixed incompatible sample sizes. Nothing in the run summary
reported it.

**Files touched:** `savehumanity/config.py` (guard), `.github/workflows/{4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5,hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634,h4f5a488e23a__daily_pipeline,sh-c1e62bc3_cycle__shc1e62bc3}.yml`, `scripts/h7d6de3ea1a5__run_pipeline.py` (default `--sims` 4000→20000), `tests/test_sim_count_gate_floor__sh6b5aadc9.py` (new, 24 tests), regenerated `file_registry.json`.

**Deliberately not changed:** `Config.min_simulations` / `max_mc_stderr` (frozen gate
specs — option B rejected on the evidence above); `src/` python code (parallel tree,
another session's scope); the 6000-sim rows already stored in the DB (historical
artifacts, left intact and still labelled by their own `n_sims`).

**Still open (not this session's scope):** 2 pre-existing `tests/test_roi_rank__sh6cae3694.py`
ROI-artifact drift failures — already owned by an open PR. `RISK_LIMITS` passes only
64/351 (18.2%) and is a hard gate; `CONCENTRATION`, `EVENT_INTEGRITY`, `INJURY_RISK`
and `LUCK_BAND` pass 351/351, 223/223, 128/128, 128/128 — four non-discriminating
gates worth the pre-registered ablation already queued as Q10.

## Session arena/d83c46fd-savehumanity (2026-12-29) — repo review: red CI, under-tested order gate, latent crashes
| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| S-D1 | Treat "committed derived artifacts must match the committed DB" as part of the **write** transaction, not a later repair: any cycle that commits `data/savehumanity.db` must regenerate `reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json`, `data/roi_dataset/`, `data/roi/` in the same commit | 3 scheduled jobs were red on main at their *test* step ("Refresh Official Data & Rebuild" ×6 consecutive, "SH2 24-7", "canonical cycle"); artifacts pinned at 51 settled vs DB at 63. Proven by stashing the fix → `FAILED (failures=2)` | **Implemented & tested** — `scripts/regenerate_derived_artifacts.sh` wired into the 2 scheduled DB-committers; regeneration placed inside the `with-db` branch so the #182 text-only fallback cannot re-create drift |
| S-D2 | Replace `unittest discover` with `pytest` wherever the **main** suite is the gate | `unittest` collects **171** of **1787** tests; a step literally named "Tests (must pass before any trading path)" was running 9.6% of the suite. 4 of those jobs also had **no dependency install**, so `cryptography` was absent and the auth-check could not sign | **Implemented** — 6 workflows converted + installs added. Left alone (correct by design): `pipeline-and-settle.yml`, `sh00c4a6f4__price_archive.yml`, `sh8b3f2a9c_03609cb6_ci-tests.yml` are stdlib-only `unittest.TestCase` suites |
| S-D3 | The `ALLOW_REAL_MONEY` order guard had **zero coverage for the `ALLOW_REAL_MONEY=False` half** of its two-key design, leaving one quadrant open: a per-client `allow_live_trading=True` could outrun a project policy that forbids real money | `if ALLOW_REAL_MONEY and not self.allow_live_trading` is constant `False` under today's policy; `grep "disabled by project policy" tests/` → no hits. **Review correction:** this session first called it dead code and inverted it, which broke PR #367's `test_place_order_two_key_gate_blocks_before_transport` — proving the condition was a deliberate interlock, not dead code. Reconciled, not reverted | **Implemented & tested** — gate is now `bool(ALLOW_REAL_MONEY) != bool(allow_live_trading)` → refuse, preserving all four quadrants (both PR #367 pins intact) and closing `False/True`. 8 tests in `tests/test_demo_only_guard__shd83c46fd.py` |
| S-D4 | Fix 3 latent `NameError`s: `Optional[...]` used while only `Any` was imported | `pyflakes` undefined-name hits in `src/h7f5d7f159df__live_tracker.py`, `src/hd671d2fff09__simulator.py`, `src/hd95c4a3833a__validation_gates.py`; masked by `from __future__ import annotations`, fatal to `typing.get_type_hints()` | **Fixed** — `pyflakes` now clean of undefined names in `src/`; `get_type_hints` resolves |
| S-D5 | `README.md` links twice to `reports/ROI_RANKING.md` ("Start here for ROI") but the generated file was never committed → 404 on GitHub | `git ls-files reports/ROI_RANKING.md` empty; `DEFAULT_REPORT` in `savehumanity/roi_rank.py` writes it | **Fixed** — file tracked |
| S-D6 | **Owner decision, not done here:** bot commits carry `[skip ci]`, so `ci.yml` (the only job running all 1787 tests) never runs on exactly the pushes that mutate the DB. Removing that tag from DB-committing cycles closes the detection loop; regeneration (S-D1) closes the prevention loop | `grep -n "skip ci" .github/workflows/*.yml` | **Proposed** |
| S-D7 | Consolidate the 88 workflow files (52 scheduled; 7 commit the canonical DB) — the redundancy flagged in #71/S36 is now the main reason the same drift can be re-introduced by any one of them | `yaml` trigger census: 48 schedule+dispatch, 16 dispatch-only, 9 push | **Proposed — needs owner sign-off; nothing deleted this session** |
| S-D8 | Credential hygiene was **re-verified, not assumed**: 0 tracked `.pem/.key/.env`; a DER-decode scan of every `BEGIN…END PRIVATE KEY` block across all 2617 tracked files found **0** real key bodies (all hits are framing code, doc placeholders, test fixtures) | scan output: `files containing REAL private key bytes: 0` | **Confirmed clean** |
| S-D9 | With ~8 concurrent agent sessions each merging to a main that bot-commits every few minutes, a branch that is green at push time can be red at merge time for reasons that are nobody's bug but everybody's. Two mitigations worth adopting: (a) re-sync + re-run gates immediately **before** merging rather than trusting an older green check, and (b) never hand-merge generated files — take either side and re-derive with `scripts/regenerate_derived_artifacts.sh` + the registry rebuild, since `.gitattributes`' `merge=ours` driver is opt-in per clone and is NOT set here, so GitHub merges generated files as if it were absent | Observed live: main drifted again at `f5dd31b` (cycle committed a new DB) minutes after this branch fixed the first drift; a naive merge of PR #375 would have landed main already-red on `roi_rank__sh6cae3694 --check` (verified: main's DB `c1e63ab2` vs branch pin `2355d89d`); PR #369's merge made main's `ci.yml` fail outright | **Proposed — process change, no code owner yet** |

## Session arena/65d45e94-savehumanity (2026-12-29) — repo review & hardening pass

Full-suite review (`python -m pytest tests`) plus a security read of the
credential and demo-boundary code. Baseline was **1770 passed, 1 skipped,
4 xfailed, 5 xpassed** once the stale ROI artifact (below) was refreshed.

| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| R-65d1 | ROI reproducibility firewall was RED on the branch tip: `data/roi_rankings__sh6cae3694.json` + `reports/ROI_ANALYSIS.md` were stale vs `data/savehumanity.db` (payload `4dca03…` committed vs `5e09d6…` recomputed; a recorded resting trade #27 had landed without regenerating artifacts) | `tests/test_roi_rank__sh6cae3694.py` (2 failures) → both pass after `python3 -m savehumanity.roi_rank__sh6cae3694` | **Fixed & tested** |
| R-65d2 | The lookalike-demo-host guard test was still a non-strict `xfail` documenting a defect that is now FIXED — misleading ("substring check lets `demo…evil` through") and unenforced | `kalshi_client._assert_demo_base_url` is now exact-match (scheme + exact hostname + `/trade-api/v2` + port + no userinfo/query/fragment), re-validated at construction/request/retry/order. Test converted to a real parametrized regression guard (8 lookalike vectors refused) + positive test for the 3 real demo hosts | **Implemented & tested** |
| R-65d3 | No root `SECURITY.md`; the demo-only guarantee and the "keys are env-only, never logged/committed" policy were spread across code and session logs | `SECURITY.md` consolidates: demo hard guard, exact-host allowlist, POST-never-retried, secret handling (`signing.pem_header`/`auth_check` framing-only diagnostics), rotation steps, disclosure | **Implemented** |
| R-65d4 | `file_registry.json` staleness after code edits | regenerated via `write_registry(Path('.'))` (2617 files); both registry tests green | **Implemented & tested** |

Credential audit (no code change needed): `git ls-files` tracks no key/`.env`/
`.pem` files; secrets are read only from `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`
env vars; no code path prints key material (only presence booleans + PEM framing);
`ALLOW_REAL_MONEY=False` and the demo-URL allowlist re-validate at four boundaries.
Confirmed the operator's note that the API key and key are secure.

Repo-size note (not changed here, would need history rewrite): ~350 MB of generated
data is tracked (e.g. `data/sh8b3f2a9c_8753329b_time_price.jsonl` 74 MB,
`state/price-series-…jsonl` 40 MB, duplicate 17 MB dashboard payloads). Forward-only
mitigation belongs with the #71 workflow-consolidation owner; deleting tracked
artifacts is out of scope for a review pass.
