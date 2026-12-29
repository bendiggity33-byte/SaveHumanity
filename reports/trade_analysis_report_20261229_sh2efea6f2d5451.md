# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-29T00:57:25.497725+00:00

**Mode:** Kalshi DEMO only. **Run id:** `a4b9554e927d`  
**Data provenance:** LIVE official ESPN feeds  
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

- `KXMVEONEMISS-S2026CJNVQB7KZNCBYKV7-YETMGSMRC` (HOUSTON): forecast revision {'temperature_2m_max': {'old': [59.1], 'new': [56.5], 'revision_deltas': [-2.6, 7.7, 5.8]}, 'precipitation_sum': {'old': [0.0], 'new': [0.0], 'revision_deltas': [0.0, 0.0, 0.008]}, 'revised_at': '2026-12-29T00:57:28.121917+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S2026QGKY2FOWW3EOA2OS-63YRVUPIT` (NEW YORK): forecast revision {'temperature_2m_max': {'old': [45.3], 'new': [43.9], 'revision_deltas': [-1.4, -2.7, 3.5]}, 'precipitation_sum': {'old': [1.299], 'new': [0.205], 'revision_deltas': [-1.094, -0.126, -0.031]}, 'revised_at': '2026-12-29T00:57:28.258717+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S20267GFYL7JK5LMAHE4Z-CVDHUM6CJ` (NEW YORK): forecast revision {'temperature_2m_max': {'old': [43.9], 'new': [43.9], 'revision_deltas': [0.0, 0.0, 0.0]}, 'precipitation_sum': {'old': [0.205], 'new': [0.205], 'revision_deltas': [0.0, 0.0, 0.0]}, 'revised_at': '2026-12-29T00:57:28.479754+00:00'} · price-vs-time corr=None · forecast stable across revisions

## Price-as-function-of-time & >=$0.10 jump alerts

- No >=$0.10 jumps detected this cycle.

## Daily player-prop parlay (9-of-10 rule)

No player game-log file this cycle (data/player_game_logs.json absent): 9-of-10 screen not run; no parlay fabricated. Collector job populates it from official logs.

## Self-improvement suggestions & changes

- Collect more settlements (n=0<20) before any promotion/retirement decision.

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
