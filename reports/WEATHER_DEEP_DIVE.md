# Weather Deep Dive — forecasts vs prices (Kalshi demo)

Generated 2026-12-25T22:51:44.372520+00:00 UTC. Source: NWS api.weather.gov (official) stored in `forecasts`.

No forecasts stored yet (NWS unreachable in sandbox; GitHub Actions populates). Collection is implemented in weather.record_forecasts.
## Lessons / method
- Compare forecast revisions (Δ°F per epoch) against same-window mid-price changes for weather tickers once live ticks exist; a revision that does not move price is either already priced or the bucket grid is too coarse.
- Unexpected-weather moves (≥$0.10 jumps) are flagged in the main report with news-search links; cross-check against NWS alerts/revisions at that epoch before attributing causality.