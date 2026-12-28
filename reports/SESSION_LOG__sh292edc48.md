# SESSION LOG — sh292edc48 (Kalshi github 4.0, Issue #275)

Branch `arena/292edc48-savehumanity` off `ad88931` (main). Canonical DB read-only throughout; no orders placed; `ALLOW_REAL_MONEY=False` asserted in code.

## Baseline
- Full suite at HEAD: PASS (after `pip install pytest cryptography requests websockets`; sandbox egress to Kalshi/ESPN/NWS is blocked — TLS EOF — so live behavior remains Actions/mock-verified, per repo limitations).
- Canonical DB: 193 signals / 1,930 gate rows, 33,472 markets, 36,181 ticks, 10 trades, **0 settlements, 0 verified games**.

## Implemented
1. `savehumanity/research_cycle__sh292edc48.py` — read-only research pack:
   gate ablation 0–10 × {canonical-hard, slate-hard-union, no-hard} + leave-one-gate-out (fraction-rescaled) + bootstrap CIs; strategy leaderboard (per-id + family, dedup-adjusted unique keys); duplicate-signal clusters; rejected-opportunity-near-miss audit; realized demo ROI + resting MTM (placeholder-aware); price×time study (placeholder-filtered); weather study; full-game MC rerun for all 24 stored NBA slate games (A analytic+MC, B-v2 independent, market legs, sigma/HCA sensitivity, luck z); synthetic 9-of-10 parlay engine demo; frozen candidate `SH-STRAT-007-gate-ablation-robust-v1` (sha256 in payload).
2. **Canonical fix** `savehumanity/pipeline.py`: idempotency guards — identical simulation rows and identical signal emissions (same ticker/strategy/side/model/price inside the market SLA) are skipped and counted (`duplicate_simulations_skipped`, `duplicate_signals_skipped`). Verified: second seed run on a temp DB adds 0 signals / 0 simulations. Root cause of 48 duplicate simulation rows + 98 redundant signal emissions in the canonical DB.
3. Tests `tests/test_research_cycle__sh292edc48.py` (11 tests incl. real-DB independent SQL recomputation of closed ROI, and the seed-rerun idempotency regression with proper `artifact_root` isolation).
4. Workflow `.github/workflows/sh292edc48_research_cycle.yml` — weekly + dispatch, tests + read-only demo auth-check (secrets `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`, `continue-on-error` since exit 2 = no-credentials is expected pre-configuration) + research rerun + artifact upload. No commit-back, no orders.
5. Outputs: `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh292edc48.md`, `reports/dashboard__sh292edc48.html`, `data/sh292edc48_*.{json,csv}`.

## Key findings (all reproducible from stored DB)
- Realized demo ROI: 2 closed trades, −$0.59 on $4.84 (−12.19%). 8 resting are stale Dec 25–27 events; MTM −$5.71 incl. 2 placeholder-quote artifacts (−$4.88 of it); ex-placeholders ≈ −$0.83.
- Signals 140 & 176 are BET with no trade row — unexplained downstream block; flag for pipeline owner.
- Gate ablation is flat 0–8 passes under canonical hard gates (12 accepted, mean model EV +9.7¢/contract): PROVENANCE+RISK_LIMITS bind, pass-count doesn't until 9. Without hard gates ≥8/10 accepts 49. Slate-hard union retro-applied to v1 market signals leaves 1/89 — quantitative case for v2's independent estimator B.
- LOGO: dropping any non-hard gate admits 0 new signals; dropping PROVENANCE admits 30 synthetic seed signals (fake-data trap — never drop); dropping RISK_LIMITS admits 56 slate signals at mean EV −5.6¢ (gate doing real work).
- Duplicates: only 95 unique signal keys of 193; seed signals re-emitted ~13× each. Simulations: 52 rows / 4 games.
- Quotes: 73.5% dead 0/0, 18.2% placeholder 0/1, 4.5% normal spread. Tickers with ≥2 usable ticks: 1,577. Jump≥10¢ rate 10.8% of consecutive usable moves; corr(seconds-to-close, |Δ|) = −0.14. News linkage: 3,804/4,242 NO_NEWS_FOUND, 414 fetch-failed (503/429) — needs retry/backoff.
- MC rerun: pA MC vs analytic within stderr (~0.003); v2 disagreement ~0.03 (vs v1's edge-inflated 0.17–0.52 on bets — hence all-Low-tier). Venue/HCA sensitivity (+0.08) dwarfs MC error: neutral-venue is the dominant error source.
- Weather: degenerate — 1 synthetic ticker, 6 duplicated event rows, 18 revisions cycling 3 values, 0 actuals. Hypothesis untestable on stored data.
- Players/injuries: 100% synthetic in canonical DB. Real prop universe empty.

## Test-suite episode (self-caught)
First full-suite run failed `test_documented_block_list_matches_repo_evidence` because my new idempotency test called `run_pipeline` without `artifact_root`, rewriting tracked reports from a temp DB (the documented S7 trap). Verified pre-existing suite passes without my files (stash test), fixed the test to pass `artifact_root=tmp_path`, restored churned files. Final: full suite green (see PR).

## Checkpoint / resume
- Reproduce: `python -m savehumanity.research_cycle__sh292edc48 --db data/savehumanity.db`
- Promotion blockers (unchanged): 0 verified settlements → no ROI/log-loss promotion claims; SH-STRAT-007 must be judged on post-freeze data only.
- Next highest-value work: (1) verified-finals ingestion join so the 8 resting + 2 unexplained BETs settle/exit with evidence; (2) real player-stats ingestion to make props testable; (3) placeholder-quote filter at collection time (stop storing 0/0 & 0/1 rows); (4) news-lookup retry/backoff; (5) venue-aware slate variant once official schedule feed verifies.

## Merge-resolution addendum (2026-12-28, PR #285 vs moved main)
Main advanced with live cycles before merge (signals 193→243, trades 10→19, market_resolutions 0→600, new v2 slate emitting: 42 signals / 7 bets, tiers now incl. 1.0u×2 and 0.5u×5). Conflicts were only `SUPREME_MASTER_RESEARCH_LINKS.md` (both appended; kept both sections) and `file_registry.json` (took main's, surgically re-merged sh292edc48 entries). Calibration block was hard-coded to the old DB — replaced with DB-measured counts (`_calibration_block`); report prose made DB-dynamic (tiers/resting counts). Research pack rerun on merged DB: canonical-hard ablation flat 0–8 (19 accepted, mean model EV +8.5¢), candidate re-frozen by the same code rule (payload sha256 in payload JSON). Settlements still 0 — promotion remains blocked; resolutions are market-level only.
