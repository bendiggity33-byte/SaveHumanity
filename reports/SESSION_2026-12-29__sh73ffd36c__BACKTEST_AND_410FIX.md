# SESSION 2026-12-29 — sh73ffd36c: Kalshi 410 fix + historical backtest tournament

Branch `arena/73ffd36c-savehumanity` (base `0138910`). Demo/paper only; no real-money capability added or used.

## 1. Critical live-path fix: HTTP 410 `read_endpoint_moved`

**Evidence.** The last canonical cycle (`pipeline_summary.json` / `auth_check_summary.json`, 2026-12-29T02:29Z) failed every read:
`HTTP 410 GET /exchange/status: {"code":"read_endpoint_moved","message":"Use https://external-api-read.demo.kalshi.co with the same request path."}`
Same for `GET /markets?...`. Live probe this session: `GET external-api-read.demo.kalshi.co/trade-api/v2/exchange/status` → 200 with real demo exchange status.

**Fix** (`savehumanity/config.py`, `savehumanity/kalshi_client.py`, tests `test_kalshi_read_routing__sh73ffd36c.py`):
- New `KALSHI_DEMO_READ_BASE_URLS`; trade bases unchanged (`KALSHI_DEMO_BASE_URLS`/`KALSHI_DEMO_TRADE_BASE_URLS`).
- Public market-data GETs (`/exchange/`, `/markets`, `/events`, `/series`) route to the read host.
- Signed portfolio GETs stay on the trade host, but a 410 `read_endpoint_moved` retries **once** on the read host (signature covers method+path, not host — still valid).
- `place_order` requires a trade base (`for_trading=True`); a read-host base is refused before anything is sent. POSTs are never rerouted.
- `_assert_demo_base_url` now allowlists both host sets exactly (lookalikes/production still fail closed; 6 new tests).
- Also fixed: standalone `savehumanity/auth_check.py` imported non-existent `KalshiConfig`/`KalshiDemoClient` (crashed on import) — rewritten on the canonical client; `KalshiDemoClient` alias added for legacy session modules.

**Not yet proven:** a live Actions cycle on the new routing (sandbox egress cannot reach Kalshi; the workflow's next collect/live run is the proof — flagged below).

## 2. Verified historical datasets collected (durable, in-repo)

Downloaded via `codeload.github.com` tarballs (sandbox egress allows GitHub only), stored under `data/external/` with `MANIFEST.json` (per-file sha256, rows, retrieval time). Ingest script: `scripts/ingest_external_datasets__sh73ffd36c.py`.

| Dataset | Content | Rows |
|---|---|---|
| `pinnacle_historical_odds` | Pinnacle opening **and** closing decimal odds + results, 38 leagues, 2024-25 | 20,401 games (10,158 binary; 10,243 soccer 3-way excluded from binary ROI) |
| `sbr_10y` | SportsbookReview archives NBA/NFL 2011–2021, closing ML + open/close spreads | 16,828 games after filtering |
| `nbaallelo_538` | FiveThirtyEight NBA 1946–2015, pre-game Elo + forecast | 63,138 games |

## 3. Walk-forward backtest tournament (`savehumanity/backtest_tournament.py`)

195 pre-registered configs (hash in `data/preregistrations/backtest_tournament__sh73ffd36c.json`, frozen before evaluation; tamper-refusal tested): estimator {elo, diff, blend, blend-shrunk-to-open, market} × entry {open, close} × min-edge {0, .03, .06, .10} × gate threshold {0, 60, 75, 80, 90, 100%} + 3 always-bet baselines. Per-league expanding walk-forward ratings (leakage test passed), train-fit logistic blending frozen for test, flat $10 units, Kalshi fee `0.07·p(1-p)` applied. Full tables: `reports/BACKTEST_TOURNAMENT__sh73ffd36c.md`; payload `data/backtest_tournament__sh73ffd36c.json`; supplement `data/backtest_supplement__sh73ffd36c.json`.

Headline results (fee-adjusted ROI; Bonferroni |t| threshold ≈ 3.25 for 195 configs):

- **Pinnacle (sharp prices, 2024-25, 6,097 test games): no config is profitable.** Best is −0.98% (t=−0.11, n=553); its gross +4.42% is entirely consumed by fees. Market close logloss 0.619 beats our best model (diff) 0.660. Always-bet baselines lose −4.6% to −6.1% (≈ vig + fees) — accounting sanity confirmed.
- **Gates help vs Pinnacle but don't create edge:** blend/open/edge.03 improves −6.75% (0% gates) → −4.70% (75%) → −6.24% (100%). Gate filtering selects better bets; it cannot beat a sharp open.
- **SBR (2011–2021 consensus lines, 10,098 test games):** best config `blend_shrunk_open|open|edge0.10|gates0.00` +5.78% fee-adj (gross +10.26%, n=780, **t=1.01**, 95% CI [−4.5%, +17.5%], H1 +11.2% → H2 +0.3%). Positive in both NBA (+5.2%) and NFL (+8.3%, n=136) but statistically indistinguishable from zero and decaying — **not promoted**. Entry-at-close configs are all negative (best −2.38%), consistent with Pinnacle.
- **Blend defect localized:** joint logistic collapses only in tennis (logloss 0.693/0.704 vs diff-only 0.655/0.660); coefficients checked — no collinearity blowup in team sports (NBA blend elo-coefficient flips slightly negative; ridge amendment filed as suggestion, not silently applied).
- **FiveThirtyEight long run:** our plain walk-forward Elo logloss 0.60–0.65 across all decades 1946–2015 (stable calibration), consistently worse than 538's forecast (0.57–0.61) — expected gap (538 uses margin/rest features). No prices → no ROI claim.
- **Monte Carlo:** analytic normal probs vs 20,000-draw MC on 300 games/dataset: mean |Δ| ≈ 0.0026–0.0028 (MC noise scale), max ≈ 0.010. SAMPLE_MC gate SE formula validated.

Bugs found & fixed during the run (documented, specs untouched): SBR spread-implied tail saturation produced a spurious +266% ROI (decimal odds >1000) → 3-SD spread cap + universal [0.05, 0.95] price-integrity precondition (mirrors the repo's edge-sanity rule); zero-bet configs ranked above real negative ROIs → fixed sort; bootstrap-all-configs took 5m23s → normal CI for all + true bootstrap for top 30 (44s for the same subset; full run ≈3.3 min).

## 4. Kalshi demo DB refresh (read-only analysis)

Tick snapshot study (`data/kalshi_db_analysis__sh73ffd36c.json`): 9,695 ticks with mids across 1,905 tickers; 164 consecutive-tick moves ≥ $0.10 (all at >1d to stored close — demo `close_time` runs to latest-expiration, so timing attribution is coarse; ticks are ~15-min cycle snapshots, not a stream). Only **2 tickers** join price_ticks × market_resolutions (600 resolutions are mostly 15-min FX series that were never ticked) — coverage gap flagged for the live collector (tick short-dated series near settlement).

## 5. Automation

`savehumanity-v4-cycle` daily live mode now also runs `python -m savehumanity.backtest_tournament` (writes the JSON/MD above; ~3–4 min inside the existing 30-min budget). New tests: `test_kalshi_read_routing__sh73ffd36c.py` (12), `test_backtest_tournament__sh73ffd36c.py` (9).

## 6. What this session did NOT do (honest scope)

- No live Kalshi orders placed (demo client fixed but not exercised live from this sandbox — impossible egress; Actions is the live path).
- No NCAA dataset ingested (no odds-bearing NCAA source found on GitHub this session; prob-quality-only CBB data is a suggestion below).
- No player-prop backtest (Pinnacle file has no props; SBR quarter scores enable a future 1H/2H market study — suggestion filed).
- INJURY_RISK gate is N/A-pass in historical data (no injury feed); live path unchanged.

## Merge addendum (2026-12-29, PR #329 merge into main)

Parallel session sh5b82e809 fixed the same 410 migration and merged first via PR #330 (all GETs → read host, writes → derived trading host, shared-host pair; live-verified). On merging PR #329 this branch ADOPTED the sh5b82e809 `config.py`/`kalshi_client.py` verbatim (plus the `KalshiDemoClient` legacy alias), superseding this session's first-cut routing semantics. Routing tests were rewritten to pin the merged contract (`tests/test_kalshi_read_routing__sh73ffd36c.py`); doc conflicts were union-resolved (both sides kept); `live_tracker_status.json` took main's bot version; `file_registry.json` regenerated.
