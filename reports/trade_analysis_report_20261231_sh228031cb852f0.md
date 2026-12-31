# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-31T06:36:02.367008+00:00

**Mode:** Kalshi DEMO only. **Run id:** `9669d5f7c58d`  
**Data provenance:** LIVE ESPN public feeds (Tier-B; not league-direct official sources)  
**Trades placed (verified, demo):** 0 · **settled:** 0 · **considered & rejected/blocked:** 10

## Ranking — best performing settled trades

| rank | ticker/event | type | entry | contracts | payout/contract | ROI | disagreement |
|---:|---|---|---:|---:|---:|---:|---:|
| — | no settled trades yet | — | — | — | — | — | — |

## Ranking — by event type (mean ROI)

| event type | settled n | mean ROI |
|---|---:|---:|
| — | 0 | — |

## Every trade & consideration (entry/exit reasoning)

## Validation-gate statistics

| gate | pass | fail | na |
|---|---:|---:|---:|

## Weather lane

- `KXMVECROSSCATEGORY-S2026XLLD2AC3SYFW2UXN-NGZACIMFX` (LOS ANGELES): forecast revision {'temperature_2m_max': {'old': [63.1], 'new': [62.6], 'revision_deltas': [-0.5, 0.9, 0.3]}, 'precipitation_sum': {'old': [3.63], 'new': [1.35], 'revision_deltas': [-2.28, 2.107, 0.598]}, 'revised_at': '2026-12-31T06:36:03.997866+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVEONEMISS-S20266N5BZYB5IGTRZG77-DFIUIEPSG` (PHOENIX): forecast revision {'temperature_2m_max': {'old': [75.1], 'new': [69.6], 'revision_deltas': [-5.5, 1.7, 3.9]}, 'precipitation_sum': {'old': [0.0], 'new': [0.0], 'revision_deltas': [0.0, 0.0, 0.953]}, 'revised_at': '2026-12-31T06:36:04.069938+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S2026ZV73AKXUP6575MFX-ZZEBLS2GE` (LOS ANGELES): forecast revision {'temperature_2m_max': {'old': [62.6], 'new': [62.6], 'revision_deltas': [0.0, 0.0, 0.0]}, 'precipitation_sum': {'old': [1.35], 'new': [1.35], 'revision_deltas': [0.0, 0.0, 0.0]}, 'revised_at': '2026-12-31T06:36:04.137014+00:00'} · price-vs-time corr=None · forecast stable across revisions

## Price-as-function-of-time & >=$0.10 jump alerts

- No >=$0.10 jumps detected this cycle.

## Daily player-prop parlay (9-of-10 rule)

No player game-log file this cycle (data/player_game_logs.json absent): 9-of-10 screen not run; no parlay fabricated. Collector job populates it from official logs.

## Self-improvement suggestions & changes

- Collect more verified settlements (n=0<20) before any promotion/retirement decision.

## Questions to answer to significantly increase performance

1. Only 0 settled trades - collect >=20 settled, independent signals before trusting any ROI ranking (current rankings are directional only).
2. Is the measured home-win rate per league drifting from the pinned prior? Recompute HA from the trailing 2 seasons each month.
3. What share of >=$0.10 jumps had an identifiable news cause within 1h? Unattributed jumps may indicate stale quotes - check spread/liquidity at jump time.
4. Weather lane: does contract price react to forecast REVISIONS more than to the forecast level? That decides whether revision velocity belongs in the signal.
5. Perp/forex-style lanes: what is the half-life of the price-vs-time trend edge? Set the holding/exit rule from the measured half-life, not a fixed window.
6. Correlation check: are same-game legs (props parlays) rho-adjusted enough? Compare realized parlay hit rate vs rho-adjusted price monthly.

## Limitations (manual review)

See LIMITATIONS_AND_REVIEW_LOG in repo root. Sandbox/CI egress, credential presence, Pages/Projects enablement and prop-log availability are re-checked every cycle and logged.

## Lessons learned (auto)

- No settled lesson yet; lessons are written only from verified settlements.
