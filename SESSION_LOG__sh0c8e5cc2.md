# Session sh0c8e5cc2 — Kalshi 4.0 max-execution (2026-12-29)

Branch `arena/0c8e5cc2-savehumanity` (base `0138910`), GitHub claim **#298**.
Sandbox egress: github.com + PyPI only (Kalshi demo / ESPN / NBA CDN / Open-Meteo all
HTTP 000, re-probed this session). No Kalshi secrets in sandbox (auth-check exits 0
with structured "not set" — verified, no order attempted). All results below are
offline from committed artefacts; canonical DB untouched (read-only module).

## What was built

`savehumanity/kalshi40_0c8e5cc2.py` (~1,700 lines) + 14 tests + dispatch/6h workflow
`.github/workflows/kalshi40-cycle__sh0c8e5cc2.yml` (auth-check first, read-only DB,
commits refreshed artefacts only).

### 1. Resolutions union → first realized settlement (breaks the settled_n=0 block)
DB `market_resolutions` (600) ∩ archive `sh8b3f2a9c_74c494d2_resolutions.jsonl` (686)
= **0 overlap → 1,286 verified outcomes**, 0 result conflicts. Trades #3–#9
(executed, never settled by the pipeline) settle against Kalshi's own results;
#1/#2 keep stored exit PnL minus estimated taker fees (primary-source schedule,
#274). **Realized: n=9, net +$2.75 on $21.24 stake, ROI +13.0%** (fee-adjusted).
Resting #18/#19 excluded as unfilled. Hold-counterfactuals for #1/#2 shown
separately (−$2.67 / +$3.56) — the hard-stop exit on #1 (−$1.25 stored) beat
holding (−$2.67), the thesis-invalidation exit on #2 (+$0.66) forfeited upside.

### 2. ESPN finals linkage (50 finals were sitting unlinked)
`data/feeds/schedule_*.json` (hashed, source_url on file): 50 STATUS_FINAL.
Exact-date linking found only 5 games because demo slate date codes shift +1 day
vs ESPN for most fixtures. Added tier-2 **unique team-pair within ±2 days**
(labelled `pair_pm2d_demo_shift`): linked **14 games, agreement with Kalshi's
resolved winners 14/14** — the shift tier is empirically verified, not assumed.
Estimator replay (25 NBA finals, **lookahead-flagged**: Tier-B full-season
snapshot post-dates the games): A Brier 0.222, B 0.219, C 0.220, blendAB 0.219,
market_last 0.203 (n=14); margin MAE (A) 10.9 pts. Stored-prob calibration
(honest, n=51 signals): model Brier 0.205/logloss 0.600 vs market 0.214/0.615.

### 3. Gate tournament on REAL outcomes (864 configs)
Outcome-known signals: 51/243 (all SH-STRAT-005-v1; v2/seed tickers unresolved).
- **Current-guards replica** (k≥8, hard prov+risk+agree, EV≥0.03, dis≤0.15, px≥0.10):
  n=1, ROI −104%. The v1 BETs themselves had disagreement 0.17–0.52 (v1 estimator-B
  was market-derived) — today's guards correctly refuse that era.
- **Loose sweep** (hard prov+risk, disagreement off): k=3..8 → n=9, win 44%,
  ROI **+22.7%**; k=9 n=6 +28%; k=10 n=1 −104%. Stored v1 BETs realized ROI +9% (cf stakes).
- **Walk-forward stable: 0 / 864** (n≥5 both halves, ROI>0 both). No config is
  certified; loose-gate row is a prospective-holdout hypothesis. Test-half-positive
  configs (n≥5): 0 — halves too small to certify anything, which is itself the finding.

### 4. Price-time backtest — five measurement versions, honestly burned down
v1: dead-book `last=1.0` placeholders (both legs at 1.0) poisoned horizons.
v2: archive detection anchors lag close by hours → short horizons post-settlement.
v3: last-genuine-tick anchors fixed coverage (T-1h n=15→145).
v4: **NO-side PnL sign bug** in my `net_per_contract` (caught by unit tests vs
`net_binary_pnl`) — v1–v3 NO-side figures sign-flipped, superseded.
v5: strict-mid loader actually applied (v2–v4 parallel-edit loss reverted it).
Frozen preregistrations v1–v5 with sha256 sidecars; superseded payloads preserved.
**v5 verdict: every baseline and every train-selected level band loses after
spread+fees in the test half** (T-15m: YES −23%, NO −12%, FAV −0.6%, DOG −68% ROI).
Only ≥10¢ momentum continuation shows life: 9/9 jumps continued, follow = 8/8 wins
across halves at n=8 total — hypothesis, not strategy. Market T-1h calibration
Brier 0.180 but overconfident 0.6–0.9 buckets (freq 0.43/0.29 vs mean_p 0.63/0.85).

### 5. Defect fixes (minimal, tested)
- `cycle__sh9531e0ea.py`: `duplicate_open_order=False` hardcoded → new
  `has_open_event_position(conn, ticker)` (same-ticker + sibling-leg via
  `market_slate._open_position_in_event`). Historical triple exposure
  #12+#18+#19 (same MIA–DAL event) cannot recur via this path. Audit confirms
  that event still multi-held open today (17 open / 15 events).
- `exits.py`: exits now ledger-record `fees_est_usd` + `realized_net_fee_adj_usd`
  (stored gross `pnl_usd` unchanged for frozen-history compatibility).

## SUGGESTIONS & IMPROVEMENTS (this session, implemented unless marked)

1. **Union poll archives at ingest** — IMPLEMENTED in analysis; live ingest fix
   PROPOSED: `kalshi_markets.ingest_resolutions` should union any
   `*_resolutions.jsonl` archives dropped by pollers (600 of 1,286 sat in a file).
2. **Persist slate simulations** (#277/#296 territory) — PROPOSED: `emit_signal`
   should INSERT the MC row (estimators A/B/C + market) like the seed path does;
   calibration currently forced onto stored `model_prob` alone.
3. **Ingest ESPN finals into `games` with verified=1** where sha256+source_url
   exist and Kalshi winner agrees — PROPOSED for canonical workflow (this session
   linked read-only; agreement gate 14/14 is the safety evidence).
4. **Prospective holdout** for (a) loose-gate config (k≤8, dis off) and
   (b) ≥10¢ momentum-follow — PROPOSED: freeze now, score only on settlements
   after 2026-12-29; prereg v5 grids are the template.
5. **Loader regression tests in CI** — IMPLEMENTED: strict-mid/truncation/sign
   tests pin the three measurement bugs; workflow runs them every 6h.

## Limitations flagged (companion to LIMITATIONS_AND_FLAGGED_REVIEW.md)
- L35: `usable_yes_price` dead-book fallback accepts `last=1.0` inclusive —
  correct for decided-event exits, poisonous for price statistics. Consumers
  doing studies must use strict live-book/trade-last rules (v5 `_strict_mid`).
- L36: Parallel edit_file batches on one file can silently lose edits
  (observed twice this session: strict-mid loader, live_book_mid import,
  replay signature). Verify with grep + tests after any batched edit.
- L37: Demo slate date codes shift +1d vs ESPN for most fixtures; exact-date
  linkers undercount finals (5 vs 14). Pair±2d tier + Kalshi-winner agreement
  check is the safe pattern; date-only joins elsewhere may be similarly wrong.
- L38: Outcome-known signal n=51 (one strategy, 3 days) cannot certify any
  gate configuration; every ROI ranking this session is hypothesis ordering.
  Live Actions cycles must accumulate outcomes prospectively.
- Sandbox: no Kalshi/ESPN/weather egress; live refresh + demo reconciliation
  (#182 family) remain Actions/owner tasks. Resting trades #18/#19 fill state
  still unverified demo-side.

## Verification
- `tests/test_kalshi40_sh0c8e5cc2.py`: 14/14 pass (sign combos vs primary-source
  fees, strict-mid, truncation, union/conflict, settlement classes, dup-event
  guard, ESPN ±2d tier, calibration math, gate qualification, prereg freeze).
- Full suite: see PR body (run before commit).
- Artefacts: `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh0c8e5cc2.md`,
  `reports/STRATEGY_LEADERBOARD__sh0c8e5cc2.md`,
  `data/kalshi40_sh0c8e5cc2__payload.json`, `docs/sh0c8e5cc2__dashboard.html`,
  `strategies/prereg/PREREG_KALSHI40_sh0c8e5cc2__v1..v5.json(+sha256)`.
