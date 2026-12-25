# SUGGESTIONS & CHANGES LOG (self-improvement)

_Removal of low performers and promotion of high performers are PROPOSED here with evidence; applied only via new pre-registration versions._

## SUG-disagreement: Investigate estimator disagreement drivers (rest/injury/market prior weight)
- Evidence: mean disagreement 0.124 across candidates
- Status: proposed
## SUG-collect-settlements: Collect more settled trades before tuning thresholds (avoid overfitting thin samples)
- Evidence: settled n=0
- Status: active
## SUG-oos-logloss-weight: Re-estimate market-prior weight w from out-of-sample log-loss weekly; publish w and both log-losses
- Evidence: G09/market-prior design
- Status: active

## Change log
- 2026-12-25: initial system (two estimators, disagreement headline, 10 gates @75%, 1-unit sizing, hash-chained ledger, copula parlay pricing, projection/bet dashboard split).
- 2026-12-25 phase-2: Kalshi WS client (signed handshake, ticker/trade/orderbook/lifecycle); lightweight live poll with once-only resolution tracking until yes/no; results backfill/history file; official 3-page NBA stats re-cut parser feeding estimator B; sourced OSM arena coordinates; demo portfolio snapshots; daily slate report (price USD + epoch seconds); time-price analytics (autocorrelation, realized vol, drawdown). Evidence: unit tests + local pipeline run; live WS/stats verification pending first Actions run with secrets (see LIMITATIONS).
