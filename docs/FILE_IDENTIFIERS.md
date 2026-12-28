# File Identifiers — SaveHumanity (Windows-safe, collision-resistant)

ID = first 12 hex of sha256(repo-relative path). Download-safe renamed form: `name.<id>.ext`
(only `[a-z0-9._-]`; no reserved Windows device names, no trailing dots/spaces, <240 chars).
Code/layout-required filenames keep their names so imports/workflows/Pages keep working;
generated artifacts created by the pipeline embed the *content* sha256[:12] in their filenames.

| File | File-ID | Download-safe name |
|---|---|---|
| `.github/workflows/kalshi-demo-pipeline.yml` | `80fedf5111eb` | `kalshi-demo-pipeline.80fedf5111eb.yml` |
| `.github/workflows/kalshi-tick-collector.yml` | `7baa2dd636dd` | `kalshi-tick-collector.7baa2dd636dd.yml` |
| `.github/workflows/pages.yml` | `267452bb53d3` | `pages.267452bb53d3.yml` |
| `.gitignore` | `bc37d034bad5` | `.gitignore.bc37d034bad5` |
| `README.md` | `b33563055168` | `README.b33563055168.md` |
| `SUPREME MASTER RESEARCH LINKS.md` | `6399ebfdb8f8` | `SUPREME MASTER RESEARCH LINKS.6399ebfdb8f8.md` |
| `data/backtest_latest.json` | `565fd9fec8da` | `backtest_latest.565fd9fec8da.json` |
| `data/savehumanity.sqlite3` | `3bc105076fe9` | `savehumanity.3bc105076fe9.sqlite3` |
| `docs/GITHUB_PROJECT.md` | `3e4bee906ad5` | `GITHUB_PROJECT.3e4bee906ad5.md` |
| `docs/LIMITATIONS.md` | `4e136150c832` | `LIMITATIONS.4e136150c832.md` |
| `docs/SCIENTIFIC_METHOD.md` | `4be390b38b76` | `SCIENTIFIC_METHOD.4be390b38b76.md` |
| `docs/SUGGESTIONS.md` | `476d92404832` | `SUGGESTIONS.476d92404832.md` |
| `docs/index.html` | `b04b38d4e36f` | `index.b04b38d4e36f.html` |
| `reports/BACKTEST_OOS.md` | `acaa65526f15` | `BACKTEST_OOS.acaa65526f15.md` |
| `reports/DAILY_SLATE_2026-12-25.md` | `3206ca0f4938` | `DAILY_SLATE_2026-12-25.3206ca0f4938.md` |
| `reports/DAILY_SLATE_2026-12-26.md` | `f7807c58849b` | `DAILY_SLATE_2026-12-26.f7807c58849b.md` |
| `reports/DAILY_SLATE_2026-12-28.md` | `61f9780ad90b` | `DAILY_SLATE_2026-12-28.61f9780ad90b.md` |
| `reports/TIME_PRICE_STUDY.md` | `b477295a7577` | `TIME_PRICE_STUDY.b477295a7577.md` |
| `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` | `194dcdb34d3b` | `TRADE_ANALYSIS_STRATEGY_RESEARCH.194dcdb34d3b.md` |
| `reports/VERIFICATION.md` | `df5249becde1` | `VERIFICATION.df5249becde1.md` |
| `reports/WEATHER_DEEP_DIVE.md` | `17c7e3b39a3b` | `WEATHER_DEEP_DIVE.17c7e3b39a3b.md` |
| `requirements.txt` | `4d7c51b1efe9` | `requirements.4d7c51b1efe9.txt` |
| `scripts/auth_check.py` | `3c35d5045207` | `auth_check.3c35d5045207.py` |
| `scripts/backtest.py` | `9948e62036fa` | `backtest.9948e62036fa.py` |
| `scripts/collect_ticks.py` | `0db702016e89` | `collect_ticks.0db702016e89.py` |
| `scripts/file_identifiers.py` | `9a4cc2583696` | `file_identifiers.9a4cc2583696.py` |
| `scripts/run_pipeline.py` | `a9eacf96fd6d` | `run_pipeline.a9eacf96fd6d.py` |
| `scripts/settle.py` | `8dffea27adff` | `settle.8dffea27adff.py` |
| `scripts/time_price_study.py` | `e31d7ee8a910` | `time_price_study.e31d7ee8a910.py` |
| `scripts/verify_all.py` | `1eee5de28c17` | `verify_all.1eee5de28c17.py` |
| `scripts/ws_track.py` | `10409d89c166` | `ws_track.10409d89c166.py` |
| `src/savehumanity/__init__.py` | `05501b72be89` | `__init__.05501b72be89.py` |
| `src/savehumanity/analysis.py` | `1e2b7c11187b` | `analysis.1e2b7c11187b.py` |
| `src/savehumanity/arenas.py` | `abb9bb9f389a` | `arenas.abb9bb9f389a.py` |
| `src/savehumanity/config.py` | `6dc01ae392e7` | `config.6dc01ae392e7.py` |
| `src/savehumanity/data_feeds.py` | `4cb18441fc3b` | `data_feeds.4cb18441fc3b.py` |
| `src/savehumanity/db.py` | `b1826f2187b7` | `db.b1826f2187b7.py` |
| `src/savehumanity/http_util.py` | `18ca85992e87` | `http_util.18ca85992e87.py` |
| `src/savehumanity/kalshi_client.py` | `561ed1211275` | `kalshi_client.561ed1211275.py` |
| `src/savehumanity/ledger.py` | `40bdab249f90` | `ledger.40bdab249f90.py` |
| `src/savehumanity/matching.py` | `222a7ed15d7e` | `matching.222a7ed15d7e.py` |
| `src/savehumanity/pipeline.py` | `ea6237e50009` | `pipeline.ea6237e50009.py` |
| `src/savehumanity/reports.py` | `c7d1a7ef86f2` | `reports.c7d1a7ef86f2.py` |
| `src/savehumanity/simulation.py` | `6a34510d2e36` | `simulation.6a34510d2e36.py` |
| `src/savehumanity/strategy.py` | `54d00ab94e36` | `strategy.54d00ab94e36.py` |
| `src/savehumanity/weather.py` | `01a6c1b06b13` | `weather.01a6c1b06b13.py` |
| `src/savehumanity/ws_tracker.py` | `bb939db0c2d9` | `ws_tracker.bb939db0c2d9.py` |
| `strategies/SH-FULLGAME-EDGE-XLEAGUE.v1.0.0.0544ae657b24.json` | `03c119e9a53b` | `SH-FULLGAME-EDGE-XLEAGUE.v1.0.0.0544ae657b24.03c119e9a53b.json` |
| `strategies/SH-FULLGAME-EDGE.v1.0.0.5fe7492ab2e1.json` | `2cda519a2e32` | `SH-FULLGAME-EDGE.v1.0.0.5fe7492ab2e1.2cda519a2e32.json` |
| `strategies/SH-PARLAY-COPULA.v0.1.0.78656012f4b1.json` | `85e49ae55267` | `SH-PARLAY-COPULA.v0.1.0.78656012f4b1.85e49ae55267.json` |
| `strategies/SH-PROP-9OF10.v1.0.0.8f9ad5f548a1.json` | `3418edee7c81` | `SH-PROP-9OF10.v1.0.0.8f9ad5f548a1.3418edee7c81.json` |
| `strategies/SH-WEATHER-FCST.v1.0.0.33bb4abfef79.json` | `65e148b6715d` | `SH-WEATHER-FCST.v1.0.0.33bb4abfef79.65e148b6715d.json` |
| `tests/test_system.py` | `2b5417138dc4` | `test_system.2b5417138dc4.py` |
