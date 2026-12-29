# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-28T06:54:20.182708+00:00

**Mode:** Kalshi DEMO only. **Run id:** `e350aae56392`  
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

- `KXMVECROSSCATEGORY-S2026B74XK3GZKKLJW3LG-NZOXHS6RE` (BOSTON): forecast revision {'temperature_2m_max': {'old': [49.6], 'new': [49.3], 'revision_deltas': [-0.3, -1.0, 0.8]}, 'precipitation_sum': {'old': [2.24], 'new': [2.354], 'revision_deltas': [0.114, -0.38, 0.047]}, 'revised_at': '2026-12-28T06:54:21.784823+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVEONEMISS-S2026RR3TYTQQHKFLXZKF-XLN273YHG` (MIAMI): forecast revision {'temperature_2m_max': {'old': [78.1], 'new': [69.5], 'revision_deltas': [-8.6, -3.7, 1.6]}, 'precipitation_sum': {'old': [0.016], 'new': [0.0], 'revision_deltas': [-0.016, 0.0, 0.0]}, 'revised_at': '2026-12-28T06:54:21.814502+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVEONEMISS-S2026AXVPUUROQ2AAXRIA-LIHOWVJOI` (NEW YORK): forecast revision {'temperature_2m_max': {'old': [50.3], 'new': [47.8], 'revision_deltas': [-2.5, 0.0, -0.5]}, 'precipitation_sum': {'old': [1.941], 'new': [1.85], 'revision_deltas': [-0.091, 0.0, -0.075]}, 'revised_at': '2026-12-28T06:54:21.842839+00:00'} · price-vs-time corr=None · forecast stable across revisions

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
