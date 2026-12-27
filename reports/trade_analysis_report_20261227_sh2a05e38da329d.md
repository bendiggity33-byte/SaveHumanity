# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-27T05:13:54.955711+00:00

**Mode:** Kalshi DEMO only. **Run id:** `a7f820ba2eab`  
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

- `KXMVECROSSCATEGORY-S2026W3VNFWQYMAA3DUFS-GZA3LWAKI` (NEW YORK): forecast revision {'temperature_2m_max': {'old': [46.2], 'new': [46.7], 'revision_deltas': [0.5, 0.0, 0.0]}, 'precipitation_sum': {'old': [0.0], 'new': [0.0], 'revision_deltas': [0.0, 0.0, 0.0]}, 'revised_at': '2026-12-27T05:13:56.205098+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S2026DYZ2OA5SGQF5SLAX-VB45MEEEC` (CHICAGO): forecast revision {'temperature_2m_max': {'old': [41.3], 'new': [40.9], 'revision_deltas': [-0.4, 0.0, 0.0]}, 'precipitation_sum': {'old': [0.079], 'new': [0.047], 'revision_deltas': [-0.032, 0.0, 0.0]}, 'revised_at': '2026-12-27T05:13:56.273974+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY-S20263EMPPQ6IHVBFW6EL-7BNFRHIXE` (HOUSTON): forecast revision {'temperature_2m_max': {'old': [65.9], 'new': [65.9], 'revision_deltas': [0.0, 0.0, 0.0]}, 'precipitation_sum': {'old': [0.071], 'new': [0.071], 'revision_deltas': [0.0, 0.0, 0.0]}, 'revised_at': '2026-12-27T05:13:56.351591+00:00'} · price-vs-time corr=None · forecast stable across revisions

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
