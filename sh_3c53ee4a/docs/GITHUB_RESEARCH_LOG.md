# GitHub research log (session arena-3c53ee4a)

Method: unauthenticated GitHub REST search via api.github.com from sandbox,
2026-12-25 ~21:10 UTC. Star counts are as-of retrieval (volatile).

## Queries run (real results)
- `kalshi api trading` (sort=stars):
  - pmxt-dev/pmxt — https://github.com/pmxt-dev/pmxt (2250★) — multi-exchange prediction-market tooling; candidate reference for orderbook/WS handling.
  - aarora4/Awesome-Prediction-Market-Tools — https://github.com/aarora4/Awesome-Prediction-Market-Tools (838★) — curated tool list.
  - ryanfrigo/kalshi-ai-trading-bot — https://github.com/ryanfrigo/kalshi-ai-trading-bot (690★) — Kalshi bot reference (review signing/rate-limit handling before reuse).
- `nba stats simulation prediction` (sort=stars): only very small repos
  (≤1★) surfaced — no mature simulation library found via this query; our
  possession-model implementation is therefore original to this pack.
- Probe `kalshi/kalshi-docs` repo → 404 (docs live at docs.kalshi.com, not GitHub).

## Official documentation consulted (retrieved 2026-12-25)
- Kalshi API keys & signing: https://docs.kalshi.com/getting_started/api_keys
  (Ed25519 default; RSA-PSS SHA-256 alternative; headers; 30s timestamp window)
- Kalshi authenticated quick start: https://docs.kalshi.com/getting_started/quick_start_authenticated_requests
- Kalshi Create Order V2: https://docs.kalshi.com/api-reference/orders/create-order-v2
  (via search extract: /portfolio/events/orders, YES-leg side, dollar-string price)
- NBA injury report (live-verified via fetch): https://official.nba.com/nba-injury-report-2026-27-season/
  → PDFs at https://ak-static.cms.nba.com/referee/injury/Injury-Report_YYYY-MM-DD_HH_MMAM.pdf
- NBA stats pages (traditional/advanced): https://www.nba.com/stats/teams/advanced ,
  https://www.nba.com/stats/teams/boxscores-traditional
- NWS API: https://www.weather.gov/documentation/services-web-api
  (api.weather.gov/points/{lat},{lon} → forecastHourly; UA header required)

## Coord­ination research (GitHub Issues = de-facto board)
Claims #1–#8 reviewed in full before work started (bodies fetched via API).
Integration agent = #5 (arena-0ce80721). This session claimed #9 with an
isolated `sh_3c53ee4a/` scope following the #4/#6/#8 pattern.
