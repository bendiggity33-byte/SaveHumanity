# SUPREME MASTER RESEARCH LINKS — SaveHumanity

> Integration-owned document. Every link below was checked for local file
> existence on 2026-12-25 (see verification note at the end). Absolute GitHub
> links target `main`; they resolve once this branch merges (F10 in docs/13).
> Repository: https://github.com/bendiggity33-byte/SaveHumanity

## Dashboard & reports (the deliverables)
- Dashboard (projection vs bet surfaces): [dashboard/index.html](dashboard/index.html) · data: [dashboard/dashboard_data.json](dashboard/dashboard_data.json)
- GitHub Pages (after first `pages.yml` run on main): https://bendiggity33-byte.github.io/SaveHumanity/
- **Trade Analysis & Strategy Research report:** [reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md)
- Pipeline artifacts (generated): `out/dashboard_data.json`, `out/trades_ledger.csv`, `out/sharp_moves.csv`, `out/suggestions.json`

## Documentation
- [01 Hypothesis & scientific method](docs/01_hypothesis_scientific_method.md)
- [02 Validation gates (10)](docs/02_validation_gates.md)
- [03 Trade analysis & strategy development loop](docs/03_trade_analysis_strategy_development.md)
- [04 Weather markets](docs/04_weather_markets.md)
- [05 Limitations — manual review](docs/05_limitations_manual_review.md)
- [06 Suggestions & change log](docs/06_suggestions_and_changes.md)
- [07 GitHub coordination / agent protocol](docs/07_github_project_coordination.md)
- [08 Kalshi demo API](docs/08_kalshi_demo_api.md)
- [09 Official data sources](docs/09_official_data_sources.md)
- [10 Parlays (9-of-10) & time↔price](docs/10_parlays_time_price.md)
- [11 Risk & 1-unit sizing](docs/11_risk_1unit.md)
- [13 🚩 Flagged for review](docs/13_flagged_for_review.md)

## Source code (src/savehumanity/)
- [config.py](src/savehumanity/config.py) · [simulation.py](src/savehumanity/simulation.py) · [gates.py](src/savehumanity/gates.py)
- [sizing.py](src/savehumanity/sizing.py) · [ledger.py](src/savehumanity/ledger.py) · [provenance.py](src/savehumanity/provenance.py)
- [kalshi_client.py](src/savehumanity/kalshi_client.py) · [kalshi_ws.py](src/savehumanity/kalshi_ws.py)
- [official_data.py](src/savehumanity/official_data.py) · [price_time.py](src/savehumanity/price_time.py) · [weather.py](src/savehumanity/weather.py)
- [reports.py](src/savehumanity/reports.py) · [self_improve.py](src/savehumanity/self_improve.py) · [hashname.py](src/savehumanity/hashname.py)
- [pipeline.py](src/savehumanity/pipeline.py) · [sample_data.py](src/savehumanity/sample_data.py)

## Strategies (frozen pre-registrations — hashes published before any bet)
- [STRAT-A basketball](strategies/prereg/STRAT-A_full_game_simulation_basketball__PREREG_v1.json)
- [STRAT-B football](strategies/prereg/STRAT-B_full_game_simulation_football__PREREG_v1.json)
- [STRAT-C player props / 9-of-10 parlay](strategies/prereg/STRAT-C_player_prop_9of10_parlay__PREREG_v1.json)
- [PREREG_INDEX.csv](strategies/prereg/PREREG_INDEX.csv) · freezer: [tools/freeze_prereg.py](tools/freeze_prereg.py)

## Data
- Official games feed (header/schema): [data/official/games.csv](data/official/games.csv)
- Injury index: [data/official/injury_reports_index.csv](data/official/injury_reports_index.csv)
- Arenas: [data/arena_coordinates.csv](data/arena_coordinates.csv)
- Tests: [tests/test_all.py](tests/test_all.py)

## Workflows (GitHub Actions)
- [kalshi-demo-auth-check.yml](.github/workflows/kalshi-demo-auth-check.yml) — read-only first run, secrets `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`
- [refresh-official-data.yml](.github/workflows/refresh-official-data.yml) — schedule/stats×3/injury PDFs, freshness-gated rebuild
- [collect-prices.yml](.github/workflows/collect-prices.yml) — 5-min price ticks + sharp-move scan
- [pipeline-and-settle.yml](.github/workflows/pipeline-and-settle.yml) — pipeline, tests, prereg freeze, settlement stamps
- [pages.yml](.github/workflows/pages.yml) — dashboard deployment

## External sources (official / primary)
- Kalshi API docs: https://docs.kalshi.com · Demo: https://external-api.demo.kalshi.co/trade-api/v2 · WS: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
- NBA stats: https://stats.nba.com/stats/ · NBA schedule CDN: https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json
- NBA injury reports: https://official.nba.com/nba-injury-report-2026-27-season/ (season path per docs/09)
- NBA.com client library (reference): https://github.com/swar/nba_api

## Coordination
- GitHub Issues: https://github.com/bendiggity33-byte/SaveHumanity/issues (agent claims logged there + in docs/07)
- GitHub Issues (coordination): #10 Kalshi demo auth verification https://github.com/bendiggity33-byte/SaveHumanity/issues/10 · #11 NFL/NCAA feeds + arena verification https://github.com/bendiggity33-byte/SaveHumanity/issues/11
- GitHub Project board: createProjectV2 attempted 2026-12-25 -> FORBIDDEN (integration token lacks project scope, Limitation L4); create in web UI and link here.

## Verification
Local link check (all relative targets exist) + 17 unit tests + sample pipeline run:
see session log / `tests/test_all.py`. Absolute `main` links become live after merge (F10).
Never put credentials in this document or any link.
