# sh_030118ca — Weather-related markets investigation (verified)

**Session:** arena-030118ca-savehumanity · **Sources (verified 2026-12-25):**
- [Crosier (arXiv:2609.23969)](https://arxiv.org/pdf/2609.23969) — Kalshi weather markets beat the public National Blend of Models (NBM)
- [Turbine (Apr 2026)](https://oddsreference.com/predictions/research/weather-price-convergence) — 800,000 trade-out scenarios on 1,506 NYC high-temp events
- [Turbine (Oct 2026)](https://www.turbinefi.com/blog/how-to-trade-kalshi-weather-markets-2026) — official settlement rules, fees, model bias
- [nextpredict.io (Sep 2026)](https://nextpredict.io/market-news/industry/kalshi-reins-weather-market-rules-manipulation-concerns/) — Sept 2026 rulebook amendments

## What the market prices (verified)
- Prediction markets on tomorrow's high temperature aggregate dispersed private information; the Kalshi market-implied forecast beats the best public single forecast (NBM) by ~10% RMSE — at the first hour of trading — and holds the lead to settlement (Crosier, arXiv:2609.23969) [1].
- The market does not react to forecast updates; instead the forecast slowly moves toward the market (NBM travels ~4x further toward the market than the market travels toward NBM) [1].
- T+6h to settlement: rank-1 bracket climbs from median entry ≈43.8¢ to ≈77¢; rank-2 ("insurance") bracket declining gives way to rank-1; rank-3 "middle" bracket declines between them (Turbine) [2].
- 73% of contracts move >1 cent within 1 hour of an NWS update; the primary reaction window is 10–30 minutes; a 3°F revision moves prices 2–3x more than a 0.5°F revision (Turbine) [2].
- Fee-adjusted price: 0.07 × contracts × P × (1 − P) per side (~1.5–1.75¢); the combined round-trip fee is 3–3.5¢. Fees must be in EV math.
- 500 strategies on Kalshi's NY high-temp market: only 70 finished positive; median ROI ≈ −41.61% (MAY 2026, Turbine) [2][4]. Honest transparency: prediction markets are hard — a warning about expectancy.

## Settlement & revision rules (verified)
- Kalshi daily-high temperature series settles on **The Weather Company** (Aug 2026; NY/Chicago settled "according to The Weather Company" on Oct 21, 2026). Precipitation and snowfall still settle on **NWS** [3].
- **NCEI corrections / later revisions never count.** Any revision after expiration "will not be accounted for in determining the Expiration Value" (GLOBALTEMPERATURE rulebook) [3].
- Material errors in an initial publication can delay expiration until a non-erroneous revision appears (or final expiration); if nothing arrives, some contracts resolve to the last fair price determined by Kalshi [3][5].
- A trace reading ("T") or a missing reading ("M") counts as 0.00 [3].

## Forecast revisions / unexpected events
- A 2°F revision at T-12h moves price only 1–2¢; the same revision at T-3h moves 4–6¢ — market discounts distant forecasts because more correction is coming [2].
- Forecasts react ~4x more toward the market than the market reacts toward forecasts [1].
- Surprises (sudden 3°F shifts in T-6h) move the rank-1 bracket by 5–8¢ and rank-2 by 3–5¢ [2].

## What this means for our strategy
- **Entries** should be priced against the market-implied forecast, not the NBM/GFS; the market is more efficient than the public forecast, so our edge must be structural (better private data, local observations, alt models) not from the NBM itself.
- **Forecast updates** are a reaction window — not a signal to buy/sell in the 10–30 minutes after publication; adverse selection is real (buying from a re-pricing crowd). Any entry rule should trigger BEFORE the reaction, not during it.
- **The 1-unit confidence sizing rule** must require >= 75% gates pass; weather events should run the same gate set with a tighter forecast-freshness threshold (≤4h).
- **Weather settlement is deterministic-by-instrument** (The Weather Company for temperature series) — pre-register the settlement rule before first bet.

## Risks
- Rulebook amendments change settlement rules without notice — verify each weather strike's rulebook before any trade (flagged in limitations log L-08).
- Paris 2026: suspected sensor manipulation (Météo-France) — settlement source can become a single point of failure; the "Final" tag is not a guaranteed-correct source [5].
- Sensitivity: fee asymmetry at p≈0.50 makes the trade unprofitable after execution slippage; keep block size small.
