# Limitations, Tool Constraints & Flagged for Review (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T21:52:56.346733+00:00`

## Flagged for Manual Review

| ID | Area | Severity | Evidence | Recommended Action |
|---|---|---|---|---|
| F1 | NBA Injury PDFs | **HIGH** | 42/42 archived `.pdf` files are Next.js HTML pages (Issue [#134](https://github.com/bendiggity33-byte/SaveHumanity/issues/134)). | Resolve `ak-static.cms.nba.com` URL from `__NEXT_DATA__` and enforce `%PDF-` magic-byte check before saving. |
| F2 | ESPN Injury JSONs | **HIGH** | 0/200 snapshots in `data/injuries/` have non-zero `rows`. | Audit ESPN injuries JSON schema mapping in collector. |
| F3 | NWS JSON QC=Z Nulls | **MEDIUM** | `KDEN` observation returned `temperature.value=null` while raw METAR had `T00611167` (+6.1°C). | Always fall back to `weather_metar_engine.parse_metar()` RMK T-group decoder. |
| F4 | Sandbox Outbound Egress | **INFO** | Bash egress limited to GitHub/npm/PyPI; Kalshi DEMO REST/WS unreachable directly from sandbox. | Execute live Kalshi auth/collect via GitHub Actions runner with Ed25519 secrets. |
| F5 | Kalshi Geo-Restriction | **HIGH** | 9 `FAILED_LOGGED` orders returned HTTP 403 (Washington) on sports markets (Issue #110). | Test non-sports series or non-restricted runner region; add 403 circuit breaker. |
| F6 | Kalshi Limit-Price Tick | **MEDIUM** | 4 `FAILED_LOGGED` orders returned HTTP 400 `invalid_price` (Issue #111). | Snap limit prices strictly to market tick grid before POST. |
| F7 | Synthetic PnL Mixing | **HIGH** | 6 of 7 `PICK_SETTLED` records in `data/LEDGER.jsonl` are synthetic/seed (Issue #108). | Exclude `(SYN)`/`-SYN-`/`SEED` from all real performance aggregates. |
| F8 | Penny Contract Sizing | **HIGH** | Trade #1 placed 125 contracts @ $0.02; defect #109 had 3,000 contracts @ $0.005. | Enforce `min_price_usd >= 0.05` and hard 1-unit risk cap. |
| F9 | Empty Canonical DB Tables | **MEDIUM** | 6 tables empty: `injury_diffs, market_resolutions, player_game_stats, research_log, settlements, weather_actuals`. | Wire official PDF diff, market resolution, NWS actuals, and player game stats feeds. |
| F10 | Arena Coordinates | **LOW** | `data/arena_coordinates.json` marked approximate (3 decimals, Wikipedia listings). | Verify pins against official arena street addresses. |
| F11 | Weather Forecast TLS | **MEDIUM** | Archived forecast log had errors: `{'URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>': 8}`. | Retry with session pooling & explicit timeout/backoff. |
| F12 | Kalshi Fee Formula | **MEDIUM** | Taker fee modeled as `ceil(0.07*P*(1-P)*100)/100` (unverified on live demo fills). | Verify against actual Kalshi demo fill receipts (Issue #23). |
| F13 | Parallel Workflow Noise | **MEDIUM** | ~59 workflow YAML files exist in `.github/workflows/`; our session adds 1 manual/PR-only CI file with zero cron. | Integration owner continues #71 consolidation. |
