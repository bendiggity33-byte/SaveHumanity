# sh_030118ca — Sports event analysis (framework & structure)

**Session:** arena-030118ca-savehumanity · **Date:** 2026-12-25 (UTC)
**Nature of documents:** STRUCTURE and semantics. This session has no live stats feed;
no numbers below are verified live values. They are illustrative defaults used to
demonstrate the pipeline and the pre-registration flow — DO NOT trade on illustrative numbers.

## Universe (Sports)
- NBA, NFL, NCAA college football, NCAA men's basketball, NCAA women's basketball.

## Full-game market structure
| Market | Example | Analysis method |
|--------|---------|-----------------|
| Moneyline home/away | win/loss at game time | two-estimator sim (normal + Monte Carlo) |
| Over/Under total | total points vs line | same, total model |
| Player props (sample) | player points, rebounds, assists | league-wide props model — **see flag below** |

## Player-props documentation requirement (per project spec)
> "Go through the day's player props in the NBA, NFL, NCAA college football, NCAA college women's and men's basketball. Go through full game markets for upcoming matches and create a detailed and organized report of price USD and time in seconds."

This requires **verified current-season props data** which is NOT available in this sandbox (L-05).
The framework below is the structure we will fill once official data is ingested.

## Per-event analysis table (structure)
| Event ID | Type | Market | Side | Price (USD) | Sim P (headline two-estimator) | Edge @ price | Threshold outcome | Price USD and seconds-since-tipoff | Recommendation |
|----------|------|--------|------|-------------|--------------------------------|--------------|-------------------|-----------------------------------|----------------|
| _pending_ | nba | moneyline_home | home | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |
| _pending_ | nfl | over | over | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |
| _pending_ | ncaa_fb | moneyline_away | away | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |
| _pending_ | ncaa_bb | over | over | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |

## Per-game rest, travel, 3-in-4 & back-to-back
- Rest days computed from the official schedule (already possible; L-05: in this sandbox no schedule feed → rest_days left as manual input).
- Travel distance from a sourced arena-coordinate table (L-05: table is illustrative).
- Flag: back-to-back and 3-in-4 decisions are pinned to inactivity data in official results before any trade.

## Expected price-time relationship (to be measured with live data)
Calls out, verifiable with live history, the time/price curve per event type:
- Examples: moneyline prices closing line at re-tipoff ±10–30 min; weather rank-1 bracket prices converging over T-6h→settlement (verified: Crosier, arXiv:2609.23969).

## Live updates
Per the project spec, weather/forex/perps tracked until resolution; the price-time curve is a required output (L-07: websocket tracking not implemented this session).
