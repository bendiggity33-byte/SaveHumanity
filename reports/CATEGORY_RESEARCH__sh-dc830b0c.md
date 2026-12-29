# CATEGORY RESEARCH — weather / culture / politics / mentions / crypto / economics / finance

_Generated 2026-12-29T02:50:22Z by `savehumanity/category_research.py` (session sh_dc830b0c) · DB `data/savehumanity.db` · DEMO research only, no orders._

> **Research-only runner.** Gates evaluated with `execution_ready=False`: every emitted signal is REJECT/projection by construction. `cf_*` columns are an execution-ready *hypothetical* for gate-configuration research; EV there is model-implied at frozen probabilities, **not realized ROI**.

## 1. Coverage audit (stored demo DB)

| Category | Markets | Live book | Live frac | Tickers w/ ticks | Ticks | Resolutions | Res. YES rate | Res. w/ ticks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NBA | 13793 | 835 | 6% | 9953 | 17231 | 12 | 0.1667 | 0 |
| NFL | 5529 | 444 | 8% | 4905 | 8269 | 16 | 0.0 | 0 |
| Crypto | 3822 | 1 | 0% | 3723 | 3731 | 46 | 0.0 | 0 |
| Finance | 2792 | 99 | 4% | 99 | 693 | 0 | — | 0 |
| Multivariate (MVE) | 1959 | 0 | 0% | 1959 | 1959 | 0 | — | 0 |
| Esports | 1593 | 24 | 2% | 1260 | 2337 | 66 | 0.3636 | 0 |
| Soccer | 1339 | 18 | 1% | 1288 | 1350 | 0 | — | 0 |
| Economics | 1070 | 1 | 0% | 120 | 120 | 0 | — | 0 |
| Intl Basketball | 883 | 6 | 1% | 701 | 1088 | 0 | — | 0 |
| NHL | 775 | 0 | 0% | 353 | 353 | 3 | 0.0 | 0 |
| Weather | 687 | 36 | 5% | 608 | 655 | 0 | — | 0 |
| NCAA Men's Basketball | 664 | 6 | 1% | 335 | 386 | 0 | — | 0 |
| NCAA Football | 633 | 17 | 3% | 368 | 533 | 0 | — | 0 |
| NCAA Women's Basketball | 631 | 0 | 0% | 100 | 100 | 0 | — | 0 |
| Culture | 336 | 0 | 0% | 283 | 284 | 0 | — | 0 |
| Commodities | 330 | 9 | 3% | 315 | 342 | 0 | — | 0 |
| Other | 171 | 63 | 37% | 139 | 148 | 454 | 0.467 | 2 |
| Baseball | 133 | 0 | 0% | 70 | 70 | 0 | — | 0 |
| Intl Hockey | 96 | 0 | 0% | 46 | 52 | 0 | — | 0 |
| Tennis | 80 | 0 | 0% | 80 | 98 | 0 | — | 0 |
| Cricket | 54 | 0 | 0% | 36 | 36 | 0 | — | 0 |
| Politics | 47 | 6 | 13% | 47 | 47 | 0 | — | 0 |
| Mentions | 29 | 6 | 21% | 23 | 41 | 0 | — | 0 |
| Perps/Futures | 17 | 2 | 12% | 15 | 28 | 3 | 0.3333 | 0 |
| Tech/Science | 9 | 0 | 0% | 9 | 9 | 0 | — | 0 |

Dead-book share is the headline finding for most non-sports categories: a 0/100¢ book has no executable edge and fails LIQUIDITY by design.

## 2. Category projections (live-book markets with model inputs)

Projections emitted: **0** · skip reasons: base_rate_no_estimate=6, dead_book=8979, poll_no_poll_input=6, price_dyn_no_estimate=112, sport_or_unmapped_category=28333, weather_no_forecast_revision=36

| Category | Strategy | Family | n | CF BETs | Mean gates | Mean model EV | Top failed gates |
|---|---|---|---:|---:|---:|---:|---|

## 3. Gate-count sweep (counterfactual, model-implied EV — not realized ROI)

| Required | Qualifying (CF BET) | Mean EV/contract | Sum EV/contract | By category |
|---|---:|---:|---:|---|
| >=5/10 | 0 | None | None | — |
| >=6/10 | 0 | None | None | — |
| >=7/10 | 0 | None | None | — |
| >=8/10 | 0 | None | None | — |
| >=9/10 | 0 | None | None | — |
| >=10/10 | 0 | None | None | — |

Realized ROI by gate count lives in `reports/STRATEGY_LEADERBOARD.md` (settled demo trades only) and the tournament in `reports/STRATEGY_LEADERBOARD__sh4b843912.md`.

## 4. Walk-forward price-dynamics backtest (ticks; terminal price, not settlement)

| Category | Tickers | MAE persistence | MAE window-mean | MAE blend | MAE drift (A) | MAE mean-rev (B) |
|---|---:|---:|---:|---:|---:|---:|
| NBA | 21 | 0.0483 | 0.0472 | 0.0703 | 0.0968 | 0.0463 |
| NCAA Football | 6 | 0.0042 | 0.0033 | 0.0042 | 0.0051 | 0.0035 |
| NCAA Men's Basketball | 2 | 0.0 | 0.0006 | 0.0084 | 0.0117 | 0.005 |
| NFL | 11 | 0.0018 | 0.004 | 0.0041 | 0.0059 | 0.0035 |

Blend beats persistence only if its MAE is lower in most categories; otherwise the price-dynamics family stays research-only (see SUGGESTIONS_AND_CHANGES).

## 5. Resolutions gap (flagged)

- Stored resolutions: **600**; with any price ticks: **2**. A settlement-joined price-entry backtest is therefore not yet estimable without lookahead; the live collector must accumulate ticks *before* resolution and the weekly workflow preserves them.
- Weather actuals stored: see `WEATHER_RESEARCH.md` (seed-only until live NWS/Open-Meteo refresh runs in Actions).
- Poll family: no poll-results feed is stored yet, so politics projections remain un-emitted (counted as `poll_no_poll_input`) rather than invented.

## 6. Top projections by model-implied EV (research only)

| Ticker | Category | p_final | Ask | EV/contract | Gates (research) | CF gates/decision |
|---|---|---:|---:|---:|---:|---|
