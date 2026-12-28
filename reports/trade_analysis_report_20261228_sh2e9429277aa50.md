# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-28T01:51:36.344543+00:00

**Mode:** Kalshi DEMO only. **Run id:** `150274239e74`  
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

- `KXMVECROSSCATEGORY-S2026ISCSPYEZ76UZ3XTT-J7D7XB5KP` (BOSTON): forecast revision {'temperature_2m_max': {'old': [48.8], 'new': [49.6], 'revision_deltas': [0.8, 1.6, -10.1]}, 'precipitation_sum': {'old': [0.0], 'new': [2.24], 'revision_deltas': [2.24, -1.848, -0.544]}, 'revised_at': '2026-12-28T01:51:38.788935+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S2026LEYZTSVU4JX6USX3-ZTRPAMDQB` (NEW YORK): forecast revision {'temperature_2m_max': {'old': [51.2], 'new': [51.2], 'revision_deltas': [0.0, 0.0, 0.0]}, 'precipitation_sum': {'old': [1.957], 'new': [1.421], 'revision_deltas': [-0.536, 0.0, 0.0]}, 'revised_at': '2026-12-28T01:51:38.899036+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVEONEMISS-S2026DTW2BLPV3M32QQTG-F4ZZ6P2CR` (CHICAGO): forecast revision {'temperature_2m_max': {'old': [42.8], 'new': [40.3], 'revision_deltas': [-2.5, -1.0, 1.8]}, 'precipitation_sum': {'old': [0.043], 'new': [0.0], 'revision_deltas': [-0.043, 0.0, 0.0]}, 'revised_at': '2026-12-28T01:51:38.987148+00:00'} · price-vs-time corr=None · forecast stable across revisions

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
