# SESSION LOG — sh726d6842 (Kalshi GitHub 4.0)

- **Branch:** arena/726d6842-savehumanity (from ad88931d3cac638f42a5ac24266d3e6c93320fd7)
- **Claim:** #282 · **Date:** 2026-12-28 (UTC) · **Mode:** autonomous, demo-only, no live orders from new code
- **Preregistration (frozen before analysis):** `strategies/prereg_sh726d6842/prereg_kalshi4_726d6842__v1.json` (sha256 sidecar)

## Baseline audit (verified, not assumed)
- Full existing suite green before changes (1515 dots, exit 0; pytest installed via pypi egress).
- Canonical DB `data/savehumanity.db`: 33,472 markets (NBA 13,107 / Other 11,500 / NFL 5,529 / NCAA…), 36,181 price_ticks (26,733 tickers), 4,242 price_moves (3,186 are from_price=$0 series-init artifacts), 193 signals (89 kalshi_demo-sourced, all SH-STRAT-005 v1), 10 demo trades (2 closed/exited, 8 resting), **0 settlements, 0 market_resolutions** despite 372 finalized resolutions stored in-repo. **Updated 07:12Z:** canonical live cycle on main (run 52244239988, auth ✓) refreshed the DB: 243 signals (131 kalshi_demo), 17 trades (15 executed), 600 market_resolutions (FX settled-history collector), 37,472 markets, 36,774 ticks. This branch adopted that DB; ablation settled-n remains 35 (new signals are future games).
- Sandbox egress: only github.com/pypi.org reachable (Kalshi/ESPN/NWS TLS EOF). Live collection therefore runs in GitHub Actions (canonical cycle dispatched on main, run 52244239988; isolated v4 workflow on this branch). Secrets cannot be listed by the sandbox token (403) — auth is proven by the workflow's read-only step, per L23.

## Built (isolated; frozen canonical code untouched)
`savehumanity/kalshi4_726d6842.py` — settlement bridge (Kalshi finalized poll × ESPN verified finals, agreement-tiered), counterfactual signal settlement + gate ablation k=0..10 (plain & hard-gate variants), leaderboard (gross/net ROI after `ceil(0.07·C·P·(1−P))` fees, EV/contract, Wilson CI, Poisson-binomial breakeven test, max drawdown, Brier/logloss), per-gate pass/fail slices, price×time (stored moves + tick-derived jumps on valid quotes), weather resolutions/tick coverage, synthetic DGP gate experiment (seed 7266842), canonical `simulate_game` injury-swing scenarios, Estimator-A-vs-market (home moneylines only), live collectors (Kalshi demo read-only via canonical client, ESPN scoreboards, NWS) with sha256 provenance JSONL, deterministic demo client_order_id helper. CLI: `--analyze / --collect-live / --auth-check`.

Tests: `tests/test_kalshi4_726d6842.py` (11 tests: fees, ticker parsing, dual-source/conflict settlement, drawdown, CF ablation math, synthetic determinism/monotonic selection, injury control=0 swing, coid determinism, unconfigured auth, no-prod-host/no-order-path guards, real-DB smoke).

## Headline results (payload: data/kalshi4_726d6842__payload.json)
- **Settlement bridge:** 7 trades settle (DUAL_SOURCE ×6 + ESPN_ONLY ×1; CLEBOS-CLE + 6 newer executed trades correctly unsettled — games not yet played at collection time). Canonical DB now marks them `executed` (fills recorded), strengthening the as-if-held reading. Resting-only: 3W/4L, cost $16.40, gross +$4.60, fees $0.83, **net +$3.77, ROI net +23.0%**, MaxDD $4.90, PB test vs breakeven **p=0.28 (not significant)**. 2 canonically exited trades excluded (no double-count). As-if-held caveat: fill status unverified offline (L27).
- **Gate ablation (CF, n=35 settled of 89):** k≤6: +2.0% net (n=35); k=7: +0.8% (n=28); **k=8: +32.0% (n=14, PB p=0.10)**; k=9: +26.1% (n=6); k=10: −104% (n=1). Hard-gate variant at k=8 = the 9 actual BETs: +21.1%. Preregistered promotion rule (n≥30 + Wilson>breakeven) **not met for any k** → canonical ≥8/10 + hard-gate rule unchanged. Calibration: model Brier 0.229 vs market 0.251 (n=35, directional only).
- **Per-gate CF slices:** EDGE_EV pass +34.9% (n=15) vs fail −24.3% (n=20) — the discriminating gate. AGREEMENT pass −18.3% (n=8) vs fail +8.2% (n=27) — confounded/small; do not invert without preregistration (S24 territory). LIQUIDITY pass +4.6% vs fail −1.2%.
- **Price×time:** stored ≥$0.10 moves (from>0) alignment 28/50 = 56% (p=0.24); NBA subset 20/27 (p=0.0096, multiple-testing caveat), NFL 8/23. Tick-derived jumps (valid quotes): 11/14 aligned (p=0.029, tiny n). Last-tick Brier: NBA 0.242 / NFL 0.206.
- **Weather:** 96 resolved (KXRAIN 84, yes-rate 19.0%; KXHIGHNY 12, 16.7%); no usable last ticks under resolved ticker formats; stored forecast file 16 ok / 8 errors (sandbox TLS); canonical non-seed revisions/actuals = 0. Live NWS wired for Actions.
- **Synthetic gates (H3):** informative gates → ROI ~flat vs k while selection collapses (k=10 selects 7.8% of k=0); uninformative → flat/noisy; adversarial → ROI degrades at high k (fake-edge opportunities pass gates more). Mechanics only.
- **Injury MC (H4):** canonical simulate_game swings: home star OUT 0.134, two starters OUT 0.220, QUESTIONABLE 0.040, both-stars-OUT 0.010 (offsetting); control exactly 0. Redistribution dampens but does not erase star absence.
- **Estimator A vs market:** 24 linked home moneylines, mean |A−market| = 0.174, median 0.120, max 0.539. Large disagreement → Low-tier (0.25u) discipline in canonical staking is doing real work. Input provenance is one batch hash (L26).

## Live Actions evidence
- Canonical cycle dispatched on main (`full_pipeline=true`): run 52244239988 **completed success in 11m10s** — read-only auth ✓, full live pipeline ✓, ledger verify ✓, outputs committed to main (6641a5b). Sanitized auth evidence on main: `data/auth_checks/latest_auth_check.json` = authenticated:true, secrets_present:true (ff6f6d9). Branch-only v4 workflow cannot be dispatched until it lands on main (GitHub 404) — it becomes dispatchable post-merge; push-triggered CI on this branch ran the full suite.
- Isolated v4 workflow `.github/workflows/kalshi4-live-cycle__sh726d6842.yml` dispatched from this branch after push (auth-first, read-only, commits payload/live JSONL/report back to branch).
- Sandbox-local auth check correctly reports NOT_CONFIGURED (no secrets in sandbox) — never faked.

## Checkpoint / resume
1. `gh run view <v4-run-id>` — confirm auth + collect records; pull branch (bot commit) for fresh `data/kalshi4_726d6842__live.jsonl`.
2. Merge canonical bot data files from main if run 52244239988 lands (latest_state/resolutions/finals), rerun `python -m savehumanity.kalshi4_726d6842 --analyze`.
3. Next research increments: CF ablation rerun as resolutions accrue toward n≥30/k; tick-jump study on BTC 15m resolutions (200 stored) once ticks for those tickers exist; weather tick-format alignment (KXRAIN-…-BOS vs KXRAINPHILM-…); per-row team_stats provenance (L26); canonical integration of dual-source settler (proposed, needs owner review + #88 persistence).

## Addendum (post-push checks, fresh main artifacts)
- Fresh-DB tick coverage for its 600 resolutions: only 3 tick rows / 2 tickers → tick-jump study cannot yet expand to the settled-history universe (collector stores outcomes without ticks). Flagged here; canonical collector owner should persist ticks for settled tickers.
- Main's weather snapshot files (Actions-appended) are healthier than this branch's copies: forecasts 24 ok-with-periods / 32 rows, observations 25 ok / 33 rows (first real forecasts retrieved 2026-12-26T06:38Z). Canonical DB weather_revisions/actuals remain seed-only — file-to-DB ingestion is the gap, not collection.
- v4 workflow YAML validated locally (dispatch still requires landing on main).

## Addendum 2 — merge rerun on main@382f1ed0 (2026-12-28 evening)
- Branch merged current main (only file_registry.json conflicted; resolved via main registry + surgical code-entry upsert). Fresh DB adopted (markets 37,472; signals 243/131 live; trades 19; resolutions poll+DB = 1,126, 0 conflicts).
- Counterfactual settled n grew 35 → **51** as the poll-file resolutions expanded. Refreshed ablation: k≤6 −7.2% (n=51), k=7 −11.0% (n=41), **k=8 +13.7% (n=19, PB p=0.18, Wilson [0.273,0.683] vs mean breakeven 0.378 → preregistered promotion rule still NOT met on both n≥30 and Wilson criteria)**, k=9 +8.0% (n=7), k=10 n=1. By original decision: BET CF +8.8% (n=10) vs REJECT CF −11.3% (n=41) — the canonical ≥8/10+hard filter is doing real selection work, but no variant is promotable yet.
- Per-gate (refreshed): EDGE_EV pass +18.8% (n=17) vs fail −21.1% (n=34) — still the discriminator. AGREEMENT pass −21.9% (n=20) persists (confounded; S24 owns any change, needs preregistration).
- Calibration (n=51): model Brier 0.205 / logloss 0.600 vs market 0.214 / 0.615.
- Settlement bridge unchanged: 7 settled (3W/4L, net +$3.77, p=0.28); trades 10–19 correctly unsettled (games not yet played at collection).
