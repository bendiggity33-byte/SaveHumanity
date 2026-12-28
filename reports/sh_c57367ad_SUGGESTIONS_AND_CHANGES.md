# Suggestions & Changes — sh_c57367ad
Generated 2026-12-28T07:52:34Z.

## Implemented this run (tested, not just proposed)
1. **`require_quote` backtest variant** — after run-1 ablation showed raw sharp-move PnL is dominated by $0.50 midquote-reset artifacts, entries now optionally require a two-sided quote with spread <= $0.10 (`sharp_*_quoted` strategies in the rankings).
2. **Session gate rule made explicit** — >=8/10 PASS with NA counted against, hard gates G02+G10 mandatory (canonical evaluator retained untouched for reproducibility).
3. **Prop markets separated from the game simulator** — `player_prop` seed markets no longer masquerade as moneyline sides; they are priced in the parlay builder with copula vs naive.
4. **Per-ticker replay cap (10)** — prevents a few hyperactive tickers from dominating rankings; keeps `data/sh_c57367ad_trades.jsonl` reviewable.

## Proposed (need data before implementation; pre-register before any change bends a live rule)
1. Does the momentum sharp-move replay (n=6660, mean PnL/contract $-0.1588) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
2. Does the reversion sharp-move replay (n=6660, mean PnL/contract $+0.1327) survive out-of-sample on the NEXT 30 days of demo archive data, or is it an in-sample artifact of Dec 25-26?
3. Calibration join is only n=23 resolved tickers — collect >=200 resolutions before trusting any price bucket; which series resolve fastest?
4. What is the measured rho between same-game player-prop legs on official NBA/NCAA logs, and does the assumed pace rho=0.10 over/under-price 9-of-10 parlays vs the naive product?
5. Do injury-report revisions (status changes between consecutive PDFs) precede >=$0.10 price moves in the linked Kalshi market within 60 minutes? (Needs the Actions injury-diff pipeline + joined timestamps.)
6. How much of the estimator disagreement on scheduled games is driven by rest/travel vs roster strength — ablate Estimator B inputs one at a time on official schedules.
7. What fee schedule does the demo account actually charge (ceil to cents)? Re-derive EV pennies before any High-tier (1.00u) stake is justified by a $0.05 EV threshold.
8. For weather markets: do NWS forecast revisions lead Kalshi prices, or lag them? Event-study with revision timestamps joined to KXHIGH/KXLOW price series.
9. Are sharp moves >=$0.10 mostly liquidity gaps (wide spread) or information jumps (tight spread)? Split backtest PnL by entry spread bucket.
10. Does the 1-unit ladder's disagreement thresholds (0.03/0.08) match the empirical disagreement distribution on live slates, or should tiers be re-cut by measured quantiles (pre-register v3 first)?

## Demotion candidates
- Raw sharp-momentum (`sharp_momentum_h5/h20`): negative mean PnL/contract in run 1 — demote from candidate signals unless the quoted variant reverses the sign out-of-sample.
- Any gate whose ablation win-rate lift is ~0 once n>=30 settled bets exist gets a demotion proposal here first, then a pre-registered v3 spec — never a silent edit.
