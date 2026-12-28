# Research log (GitHub-first, verified via GitHub API 2026-12-25)

All links below were resolved through the GitHub REST/search API during the build
and are recorded with what was taken from each. Nothing is cited as "verified"
unless the repo/file was actually fetched.

## Kalshi API & trading systems
- **Kalshi/kalshi-starter-code-python** — official starter (fetched `clients.py` in full).
  Taken: demo base `https://demo-api.kalshi.co`, WS `wss://demo-api.kalshi.co/trade-api/ws/v2`;
  auth headers `KALSHI-ACCESS-KEY/TIMESTAMP/SIGNATURE`; signed message
  `ts_ms + METHOD + path(no query)`; **RSA-PSS/SHA-256/MGF1-SHA256/salt32**;
  endpoints `/trade-api/v2/exchange/status`, `/portfolio/balance`, `/portfolio/positions`,
  `/markets`, `/markets/trades`, `/portfolio/orders` (POST/DELETE);
  WS subscribe `{cmd:"subscribe", params:{channels:["ticker"]}}`.
  → Implemented in `kalshi_client.py`, `kalshi_ws.py`, `signing.py` (plus Ed25519 per operator brief).
  https://github.com/Kalshi/kalshi-starter-code-python
- **ryanfrigo/kalshi-ai-trading-bot** (690★) — API+WS clients, risk governor, guarded orders,
  paper trading, edge measurement. Design influence: guarded execution + pre-trade risk checks
  (mapped to our 10 gates + idempotency). https://github.com/ryanfrigo/kalshi-ai-trading-bot
- **OctagonAI/kalshi-trading-bot-cli** — independent probability estimates, edge vs live books,
  Kelly sizing, multi-gate risk engine. Influence: Kelly→units standardization, gate-count design.
  https://github.com/OctagonAI/kalshi-trading-bot-cli
- **suislanchez/polymarket-kalshi-weather-bot** (889★) — Kalshi KXHIGH weather markets with
  31-member GFS ensemble, Kelly sizing, calibration. Influence: `STRAT-WX-KXHIGH-001` +
  forecast-revision tracking in `weather.py`. https://github.com/suislanchez/polymarket-kalshi-weather-bot
- **rodlaf/KalshiMarketMaker** (477★) — market-making on Kalshi; confirms order-book/WS patterns.
  https://github.com/rodlaf/KalshiMarketMaker
- **Jon-Becker/prediction-market-analysis** (4017★) — largest public Kalshi/Polymarket dataset;
  reference for price-time analysis methodology. https://github.com/Jon-Becker/prediction-market-analysis
- **pmxt-dev/pmxt** (2250★) — CCXT-style unified prediction-market API (future venue expansion path).
  https://github.com/pmxt-dev/pmxt

## Sports simulation methodology (implemented from first principles, stdlib)
- Pythagorean expected wins (per-sport exponents: NBA 14, NFL/NCAAF 2.37, MBB/WBB 11.5) → luck z-scores.
- Home-court pinned via `hca = margin_sd · Φ⁻¹(measured_home_win_rate)` — measured, never freely fit.
- Monte Carlo game sims with sport profiles (mean/sd/possessions/OT), seeded by matchup hash
  for reproducibility; player-prop distributions blend current-season (games-weighted) with career.
- Gaussian-copula parlay pricing using measured hit-indicator correlation ρ vs naive product.
- Market-anchored prior: inverse-out-of-sample-log-loss weighting of model vs market.

## Official data sources wired (feed adapters, provenance-hashed)
- ESPN public site API scoreboard/standings (NBA, NFL, NCAAF, MBB, WBB league paths).
- Basketball-Reference team pages (traditional `per_game`, `opponent`, `advanced` tables re-cut).
- NBA-style official injury-report PDFs (timestamped storage, hash, cross-report diff).
- NWS API (`api.weather.gov`) forecasts + station observations for weather markets.
- Arena coordinate table for travel distance (flagged approximate — see LIMITATIONS).

## Known gaps (honest)
- No paid/logged-in stats feeds are used; stats.nba.com-style endpoints that need API keys are out of scope until credentials exist.
- Live 24/7 WS needs an always-on host; Actions provides scheduled polls + dispatch holds (L6).

## 2026-12-25 — session arena/bb48ee4a-savehumanity (Kalshi DEMO connectivity + ingest)
- **Read-only auth check on Kalshi DEMO (Ed25519 key)**: `authenticated: true`, exchange status OK.
  Evidence: `data/auth_checks/latest_auth_check.json` (commit 9e56ba6 and later), workflow run 51851058104.
- Sources used for the fix (official docs, fetched 2026-12-25):
  API keys & signing https://docs.kalshi.com/getting_started/api_keys ;
  Get Markets https://docs.kalshi.com/api-reference/market/get-markets .
- Bugs found and fixed: signed-path mismatch (S1), PEM-secret crash (S2), legacy-cent price parsing (S3). See LIMITATIONS "Session arena/bb48ee4a".
- Live ingest: 5,961 `kalshi_demo` market rows across the sports and weather universes (see S3).
- Trades placed this session: **0**. Reason: official NBA stats timed out, so provenance failed and all 48 signals were REJECT (S4). No order was placed without gates passing.

## Session arena/3b07645c (2026-12-25) — integrity + linker
- Full report: `reports/SESSION_2026-12-25__sh3b07645c__REGISTRY_LINKER_INTEGRITY.md`; claim #65.
- `file_registry.json` was committed invalid (281 conflict hunks, absolute paths from sandbox+Actions) — root cause of repeated merge corruption. Registry now repo-relative + deterministic; integrity test rebuilds and compares.
- 9 conflicted `reports/snapshots/*.md` deleted (clean hash-matching twins kept).
- Test isolation: `run_pipeline(artifact_root=...)` + `tests/conftest.py` (SH_CONNECTION_LOG=tmp). Full pytest no longer dirties the tree (S7).
- Market linker v2: Kalshi tickers encode date+club codes (`KXNBAGAME-26DEC29MILOKC-OKC`); v1 required both full names in title ("Oklahoma City wins") so 0/5,961 live markets linked. V2 parses event tickers against a sourced TEAM_ABBREVIATION map (new `team_abbreviations` table), refuses ambiguous splits/dates, sets moneyline `side_team`. Verified on a DB copy: 42 real markets linked.
- Per-series sports fetch (KXNBAGAME etc.) after global listing; Kalshi auth failure no longer aborts sports ingest; away-YES moneyline can no longer be priced as P(home).
- No demo trade placed this session (sandbox egress blocked; secrets list 403). Last live auth evidence: data/auth_checks/latest_auth_check.json 2026-12-25T21:32:34Z authenticated=true.
- **sh04453c81 (#280), settled gate sweep (2026-12-28):** prereg v1 `d4adb80` frozen before data; v1 run `52245687336` archived; v2 addendum `4822726` frozen before v2 pull; v2 run `52248914346` (`d33b017`): primary n=1,307 (TRAIN 784, TEST 523), Brier(entry mid) 0.1373 vs naive 0.25; favorites 0.6–1.0 YES rate below Wilson CI; always-YES control mean −0.297 (CI excludes 0). S1 longshot fade: positive in both TEST halves, TEST n 105–181 < 200, NOT SUPPORTED. Supported configs 0 of 20. Report: `reports/SETTLED_GATE_SWEEP__sh04453c81.md`. Descriptive, not a strategy recommendation.
- **sh04453c81 (#280), final v2 run `52254528742` (`ce9901a`):** compaction verified (93,370 traded rows, 0 zero-volume). Primary n=3,212 (TRAIN 1,927; TEST 1,285 over 2 days). Frozen rule: 2 of 20 SUPPORTED, both S1 longshot fade at k=1,2 (n_test 391; Bonferroni lower +0.0071). Post-hoc robustness: TRAIN mean net −0.039, TEST two calendar days, 99.7% Sports. Label kept as frozen, flagged FRAGILE, not promoted. Earlier 0-of-20 result (n=1,307) is superseded by this larger universe.

