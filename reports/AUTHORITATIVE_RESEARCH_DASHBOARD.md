# SaveHumanity — authoritative research dashboard

> Generated 2026-12-30 by `savehumanity.authoritative_report` from the canonical DB (read-only). One report, three unblended books: **actual demo**, **counterfactual signals**, **independent-vs-market**. If any other report disagrees with this page, this page wins — and the disagreement is a bug to file, not a choice to make.

## Bottom line

1. **Actual demo account:** 5 realised trades on 4 events — gross PnL $+5.95 on $+14.71 staked (ROI +40.5% gross, +35.5% net of estimated taker fees). 17 further orders are filled-but-unrealised and 10 are resting intentions; neither is PnL. Five realised trades cannot establish profitability — labelled NO EVIDENCE wherever this report cites the figure.

2. **Independent model vs market (settled signals):** estimator A Brier 0.22029 vs market 0.21207 on n=63 signals / 16 events; paired Brier difference +0.0082 with event-cluster 95% CI [-8.2%, +9.0%]. Positive = independent leg worse than market. The CI includes 0: no defensible edge is established either way at this sample size — and the point estimate favours the market.

3. **Counterfactual signals:** all settled signals at recorded prices net of taker fees: ROI -5.1% (n=63 signals, 16 events). Unconditional signal ROI is mechanically ≈ −(ask overround + fees) because the slate emits on both legs of an event; only gate/decision-conditional subsets carry information, and the tournament shows every such subset's cluster CI includes 0 at <20 events.

4. **No strategy is promotable.** Every strategy/category/band below is labelled by its independent-event count; under 20 events is NO EVIDENCE regardless of the point estimate. Losing configurations are retained and printed, not hidden.

> **Retraction:** earlier "model beats market" Brier/log-loss claims scored the market-anchored blend stored in `signals.model_prob`. Withdrawn; §3 is the corrected comparison.

## 1. Actual demo-account economics (filled/realised only)

- Demo trades stored: 32 (0 mock/other excluded).
- By lifecycle category: filled_unverified_qty=17, realised=5, submitted_not_filled=10.
- Realised: 5 trades / 4 events, stake $+14.71, gross PnL $+5.95 (ROI +40.5%), estimated taker fees $+0.72, net-estimated $+5.23 (ROI +35.5%). Max drawdown on realised series $-2.42.
- Open filled positions (exposure, not PnL): 17 totalling $+70.26 at recorded limit prices. Unfilled intentions (resting etc.): 10 totalling $+21.96 — never counted as positions.
- Fee basis: taker schedule estimate from recorded limit price; no fill records exist, so maker/taker at fill is unknown (order_fills schema v2 removes this going forward).
- Reconciliation: 0 settlement rows, 0 fill rows, 10 anomalies (realised_missing_outcome, realised_without_settlement_row).
  - `realised_without_settlement_row`: trade 1 status='closed' pnl=-1.25 but no settlements row (PnL is exit-engine booked, not settlement booked)
  - `realised_missing_outcome`: trade 1 booked PnL -1.25 with outcome=None: gross PnL cannot be recomputed
  - `realised_without_settlement_row`: trade 2 status='closed' pnl=0.66 but no settlements row (PnL is exit-engine booked, not settlement booked)
  - `realised_missing_outcome`: trade 2 booked PnL 0.66 with outcome=None: gross PnL cannot be recomputed
  - `realised_without_settlement_row`: trade 11 status='closed' pnl=8.96 but no settlements row (PnL is exit-engine booked, not settlement booked)
  - `realised_missing_outcome`: trade 11 booked PnL 8.96 with outcome=None: gross PnL cannot be recomputed
  - `realised_without_settlement_row`: trade 21 status='closed' pnl=-0.08 but no settlements row (PnL is exit-engine booked, not settlement booked)
  - `realised_missing_outcome`: trade 21 booked PnL -0.08 with outcome=None: gross PnL cannot be recomputed
  - `realised_without_settlement_row`: trade 24 status='closed' pnl=-2.34 but no settlements row (PnL is exit-engine booked, not settlement booked)
  - `realised_missing_outcome`: trade 24 booked PnL -2.34 with outcome=None: gross PnL cannot be recomputed

## 2. Counterfactual signal ROI (hypothetical — not trading profit)

- BET signals only: n=12 (12 events), wins 5 (+41.7%), stake $+3.73, net PnL $+1.27, ROI +34.1%.
- All settled signals: n=63 (16 events), wins 31 (+49.2%), stake $+32.65, net PnL $-1.65, ROI -5.1%.
- Canonical signal_roi totals agree: resolved 63 / pending 160 / synthetic-excluded 128 / lookahead-excluded 0; ROI -5.1%, verdict `RANKED (not significant)`.

### Strategies (counterfactual, ranked by ROI — events shown, small-n sorted last in source)

| strategy | n | win rate | ROI net | verdict |
|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 59 | +49.1% | -5.1% | RANKED (not significant) |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 4 | +50.0% | -3.7% | NO EVIDENCE |

## 3. Independent model vs market (identical rows & timestamps)

- Reconstruction of 63 settled signals: native_independent_column=4, v1_algebraic_from_disagreement=59; unreconstructable=0. v1 rows contribute estimator A only (their "model" contained the market).

| source | n | Brier ↓ | log-loss ↓ | accuracy | ECE |
|---|---|---|---|---|---|
| independent model (v2 native/reconstructed) | 4 | 0.24587 | 0.68484 | 0.5 | 0.03487 |
| estimator A (market-free leg) | 63 | 0.22029 | 0.63252 | 0.63492 | 0.06767 |
| estimator B | 4 | 0.25368 | 0.70054 | 0.5 | 0.026 |
| market probability | 63 | 0.21207 | 0.60891 | 0.68254 | 0.12508 |
| market-anchored blend (decision prob — NOT the model) | 63 | 0.20688 | 0.60409 | 0.66667 | 0.18426 |

- Paired independent−market Brier difference: +0.00372, event-cluster 95% CI [-14.9%, +15.6%] over 16 events (4 settled rows carry a reconstructable independent probability — the v2-era rows only). Negative would favour the independent model.
- Paired estimator-A−market Brier difference: +0.00822, event-cluster 95% CI [-8.2%, +9.0%] over 16 events.
- Walk-forward blend (weights fitted on earlier events only, 5 folds; independent coverage is the v2-era rows only, so most folds cannot fit a weight and the pooled blended row is empty — reported, not imputed): pooled out-of-sample independent Brier 0.24587 (n=4); market Brier 0.21441 (n=56); blended_train_weighted Brier None (n=0).
- Leakage audit on settled rows: {'n_rows': 63, 'prediction_at_or_after_outcome': 0, 'missing_prediction_ts': 0}.

## 4. Validation gates (controlled tournament — detail in GATE_TOURNAMENT_CONTROLLED.md)

- Production rule (≥8/10 + hard gates): n=12 / 12 events, ROI +34.1%, cluster CI [-46.4%, +112.7%] → NO EVIDENCE (fewer than 20 independent events).

| k | n (hard gates req.) | events | ROI | cluster CI |
|---|---|---|---|---|
| 1/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 2/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 3/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 4/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 5/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 6/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 7/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 8/10 | 12 | 12 | +34.1% | [-46.4%, +112.7%] |
| 9/10 | 9 | 9 | +44.8% | [-53.6%, +128.7%] |
| 10/10 | 1 | 1 | -100.0% | — |

Gate discrimination highlights (pass−fail ROI edge, descriptive): agreement -0.6pp, concentration untested, edge_ev +34.3pp, edge_vs_market -38.8pp, event_integrity untested, freshness untested, liquidity -0.1pp, provenance untested, risk_limits +44.2pp, sample_mc -1.4pp.

## 5. Data coverage by category (sufficiency is about tick-joined resolved history)

| category | markets stored | resolutions (yes/no) | tick-joined ≈ | signals | settled signals | sufficiency |
|---|---|---|---|---|---|---|
| NBA | 26725 | 649 | 59 | 319 | 63 | MARGINAL (30–99 tick-joined resolutions) |
| NFL | 13631 | 635 | 30 | 16 | 0 | MARGINAL (30–99 tick-joined resolutions) |
| NCAA Football | 2059 | 565 | 14 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| NCAA Men's Basketball | 4884 | 622 | 48 | 16 | 0 | MARGINAL (30–99 tick-joined resolutions) |
| NCAA Women's Basketball | 2440 | 634 | 48 | 0 | 0 | MARGINAL (30–99 tick-joined resolutions) |
| Weather | 1329 | 40 | 0 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| Culture | 381 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Elections & Politics | 57 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Mentions | 45 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Economics | 7940 | 868 | 1 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| Crypto | 6916 | 137 | 0 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| Finance | 6018 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Commodities | 1086 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Companies | 0 | 0 | 0 | 0 | 0 | NO DATA (category absent from demo DB) |
| NHL | 3643 | 35 | 0 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| Soccer | 2379 | 0 | 0 | 0 | 0 | NO RESOLVED HISTORY (open markets only) |
| Esports | 3507 | 89 | 0 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |
| Other / unmapped | 7233 | 494 | 6 | 0 | 0 | INSUFFICIENT (resolutions without usable price history) |

No historical observations are fabricated: categories labelled NO DATA / NO RESOLVED HISTORY have open-market snapshots at most and cannot support backtested profitability claims.

## 6. Simulation & store audit

- Simulations stored: 99 rows over 35 games (repeated sims per game are one event statistically). Verified finals in `games`: 0 — the walk-forward OOS scorer therefore has no verified-final sample on this DB and blend weights run on their documented fallback until verified finals accumulate.
- Fixed 2026-12-30: per-event Monte Carlo seeds (was one shared global seed), real simulated prop SDs (was the input SD echoed back), split-half convergence diagnostics, and probability columns that keep independent / market / blended separate at emission time.
- Price ticks: 71276 rows / 28259 tickers. DB sha256 `ddaf573887c84622…`.

## Reproduce

```bash
python3 -m savehumanity.authoritative_report --db data/savehumanity.db --check
python3 -m savehumanity.gate_tournament_controlled --db data/savehumanity.db
python3 -m savehumanity.signal_roi --verify   # legacy ROI fingerprints (unchanged)
```

Payload sha256 `c42b4b0ce2c801faa52a19cfbbf5df52a8ba17204e77a9a65b4108de1c15d51c` (hash of the JSON payload; regenerate to verify). Demo-only system: no real-money path exists in code.
