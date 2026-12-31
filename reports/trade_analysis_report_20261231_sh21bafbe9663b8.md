# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — 2026-12-31T17:54:22.138230+00:00

**Mode:** Kalshi DEMO only. **Run id:** `d8f5166e7bb0`  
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

- `KXMVECROSSCATEGORY0-S20267XX3EVJLCWVTRGWT-RRCG54GOR` (SEATTLE): forecast revision {'temperature_2m_max': {'old': [44.5], 'new': [46.3], 'revision_deltas': [1.8, 0.6, -0.2]}, 'precipitation_sum': {'old': [0.055], 'new': [0.0], 'revision_deltas': [-0.055, 0.0, 0.0]}, 'revised_at': '2026-12-31T17:54:24.101669+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY0-S2026SGEMYWKHOBVH5BQL-2OX3UTS7H` (LOS ANGELES): forecast revision {'temperature_2m_max': {'old': [62.6], 'new': [61.7], 'revision_deltas': [-0.9, -0.4, 0.2]}, 'precipitation_sum': {'old': [1.35], 'new': [1.693], 'revision_deltas': [0.343, 1.055, 0.259]}, 'revised_at': '2026-12-31T17:54:24.131335+00:00'} · price-vs-time corr=None · forecast stable across revisions
- `KXMVECROSSCATEGORY0-S2026D7NGT6VATBSYENKK-5FKEWVWPA` (LOS ANGELES): forecast revision {'temperature_2m_max': {'old': [61.7], 'new': [61.7], 'revision_deltas': [0.0, 0.0, 0.0]}, 'precipitation_sum': {'old': [1.693], 'new': [1.693], 'revision_deltas': [0.0, 0.0, 0.0]}, 'revised_at': '2026-12-31T17:54:24.160050+00:00'} · price-vs-time corr=None · forecast stable across revisions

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
