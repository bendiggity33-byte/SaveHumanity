# HYPOTHESIS & SCIENTIFIC METHOD

## Hypothesis (H1)
Full-game simulation results (Monte Carlo distributions from two independent
estimators), combined with market prices, provide a basis for entering
positions in sports markets with positive out-of-sample expected value after
validation gating.

## Null hypothesis (H0)
Model probabilities have no out-of-sample skill beyond the market price:
model log-loss ≥ market log-loss, and gated-trade ROI ≤ 0.

## Falsification criteria (decided BEFORE results)
- If, on ≥100 settled gated trades, model OOS log-loss ≥ market log-loss,
  H1 is rejected for that event type and the strategy is quarantined
  (see SUGGESTIONS_AND_CHANGES).
- If gated ROI ≤ 0 over ≥100 settled trades, sizing is cut to flat 0 pending
  a new pre-registration version.
- Multiple comparisons: with ~10 event types tested, a single bucket is
  only promoted at Bonferroni-adjusted significance (α = 0.05/10).

## Experimental design
1. **Pre-registration freeze** per strategy (signal, thresholds, universe,
   exact settlement rule) hashed into `registry/` BEFORE first bet.
   Changing any threshold = new version, new hash. (`strategies.py`)
2. **Two independent estimators** (Elo vs points-for/against). Headline
   confidence = their disagreement. Blend printed underneath.
   Home-court PINNED to measured home-win rate (no free fit).
3. **Simulation**: 10,000 seeded Monte Carlo draws per game (seed =
   hash(game|league|margin|version), reproducible). Props: Normal sim AND
   empirical last-10 hit rate, both reported.
4. **Market-anchored prior**: blend weight w from out-of-sample log-loss
   race (model vs market), bounded [0.15, 0.85], published per candidate.
5. **Validation gates**: 10 gates/event, trade iff ≥75% pass (≥8/10).
   Every candidate — taken or rejected — logs gate evidence.
6. **Sizing**: standardized 1-unit confidence system (unit = $1 risk,
   quarter-Kelly × agreement scaler, cap 3 units). Same formula per event.
7. **Execution**: Kalshi DEMO only; deterministic `client_order_id`
   deduplication; hash-chained ledger; pick hash published before tip.
8. **Settlement**: ONLY from verified finals (completed status, both
   scores, quarter linescores). One row/game stored.
9. **Analysis**: ROI, win rate, log-loss, Brier, correlations
   (model-p vs outcome, disagreement vs outcome, price-move vs news),
   rankings by strategy/event type, luck z-scores.

## Leakage & bias controls
- Data must have `retrieved_at` before tip-off; freshness gate G03.
- Pick hashes committed pre-tip; ledger verification post-settlement.
- No threshold tuning on the same sample used for evaluation (OOS only).
- Fixture/synthetic data flagged; G03 blocks it from counting as fresh
  live data, and fixture candidates are forced paper mode.
- Injuries: only quantified impacts adjust probabilities; unquantified
  high-impact statuses widen uncertainty and fail G07 rather than guessing.

## Power note
At ~55% win rate, detecting a 3-point edge at 80% power needs roughly
n ≈ 850 settled bets — far beyond this run. Early reports therefore
emphasise log-loss and calibration (more efficient than win rate) and
explicitly label thin samples. Do not over-conclude from n < 30.

## Weather sub-hypothesis (H1-W)
Kalshi weather prices respond more to NWS forecast *revisions* (issuance
timestamps) than to forecast levels. Test: align revision ts with 1-minute
candlestick changes; compare |Δprice| in revision windows vs matched
non-revision windows.
