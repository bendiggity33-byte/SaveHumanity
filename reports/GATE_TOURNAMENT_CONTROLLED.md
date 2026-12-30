# Controlled validation-gate tournament (2026-12-30)

> **Counterfactual, not trading results.** Every row below is a hypothetical one-contract position at the recorded price on a settled signal, net of the published taker fee. Actual demo-account economics live in `trade_accounting` / the authoritative dashboard. Uncertainty is an **event-cluster** bootstrap: repeated signals on one game are one independent observation.

Universe: **63 resolved signals** on **16 unique events** (of 351 stored signals; 288 excluded as pending/seed/lookahead).

## Gate-count sweep, recorded gates (hard gates always required)

| passes ≥k | n signals | unique events | win rate | net ROI (1 ctr) | event-cluster 95% CI | verdict |
|---|---|---|---|---|---|---|
| 1/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 2/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 3/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 4/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 5/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 6/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 7/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 8/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 9/10 | 9 | 9 | +44.4% | +44.8% | [-53.6%, +128.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 10/10 | 1 | 1 | +0.0% | -100.0% | — | NO EVIDENCE (fewer than 20 independent events) |

## Gate-count sweep, EDGE_EV recomputed on the INDEPENDENT probability

| passes ≥k | n signals | unique events | win rate | net ROI (1 ctr) | event-cluster 95% CI | verdict |
|---|---|---|---|---|---|---|
| 1/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 2/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 3/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 4/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 5/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 6/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 7/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 8/10 | 12 | 12 | +41.7% | +34.1% | [-46.4%, +112.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 9/10 | 9 | 9 | +44.4% | +44.8% | [-53.6%, +128.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 10/10 | 1 | 1 | +0.0% | -100.0% | — | NO EVIDENCE (fewer than 20 independent events) |

## Gate-count sweep WITHOUT hard gates (research only — isolates the count effect; the hard-gate filter otherwise dominates)

| passes ≥k | n signals | unique events | win rate | net ROI (1 ctr) | event-cluster 95% CI | verdict |
|---|---|---|---|---|---|---|
| 1/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 2/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 3/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 4/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 5/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 6/10 | 63 | 16 | +49.2% | -5.1% | [-5.5%, -4.6%] | NO EVIDENCE (fewer than 20 independent events) |
| 7/10 | 53 | 16 | +45.3% | -8.1% | [-22.0%, +8.2%] | NO EVIDENCE (fewer than 20 independent events) |
| 8/10 | 25 | 14 | +40.0% | +5.5% | [-46.0%, +66.0%] | NO EVIDENCE (fewer than 20 independent events) |
| 9/10 | 9 | 9 | +44.4% | +44.8% | [-53.6%, +128.7%] | NO EVIDENCE (fewer than 20 independent events) |
| 10/10 | 1 | 1 | +0.0% | -100.0% | — | NO EVIDENCE (fewer than 20 independent events) |

Independent-EV variant covers 63 of 63 resolved rows (others have no reconstructable market-free probability; see probability_independence).

## Production rule in context (k=8, the current 75% rule)

- Current rule: n=12 signals / 12 events, net ROI +34.1%, cluster CI [-46.4%, +112.7%] → **NO EVIDENCE (fewer than 20 independent events)**.
- The 75% threshold is k=8 of 10. Compare every row of the sweep before moving it; do not tune k on this same sample.

## Gate ablation at k=8 (descriptive — same small sample)

| gate | hard? | requiring it: n/events/ROI | dropping it*: n/events/ROI |
|---|---|---|---|
| agreement | no | 2/2/+26.1% | 12/12/+34.1% |
| concentration | no | 12/12/+34.1% | 12/12/+34.1% |
| edge_ev | no | 12/12/+34.1% | 12/12/+34.1% |
| edge_vs_market | no | 12/12/+34.1% | 12/12/+34.1% |
| event_integrity | no | 12/12/+34.1% | 12/12/+34.1% |
| freshness | no | 12/12/+34.1% | 12/12/+34.1% |
| liquidity | no | 9/9/+44.8% | 12/12/+34.1% |
| provenance | yes | 12/12/+34.1% | 12/12/+34.1% |
| risk_limits | yes | 12/12/+34.1% | 53/16/-8.1% |
| sample_mc | no | 11/11/+19.0% | 12/12/+34.1% |

*Dropping keeps the 75% fraction of the reduced roster. Dropping a hard gate is quantified for research only and is never an emitting configuration. Ablation on one small settled sample cannot prove a gate harmful — the honest read is which gates are untested.

## Single-gate discrimination (pass vs fail, descriptive)

| gate | pass n/events | pass ROI | fail n/events | fail ROI | edge (pp) |
|---|---|---|---|---|---|
| agreement | 28/7 | -5.4% | 35/10 | -4.8% | -0.6 |
| concentration | 63/16 | -5.1% | 0/0 | — | — |
| edge_ev | 21/12 | +22.4% | 42/15 | -11.9% | 34.3 |
| edge_vs_market | 51/15 | -12.6% | 12/5 | +26.2% | -38.8 |
| event_integrity | 63/16 | -5.1% | 0/0 | — | — |
| freshness | 63/16 | -5.1% | 0/0 | — | — |
| liquidity | 43/12 | -5.1% | 20/6 | -5.0% | -0.1 |
| provenance | 63/16 | -5.1% | 0/0 | — | — |
| risk_limits | 12/12 | +34.1% | 51/15 | -10.1% | 44.2 |
| sample_mc | 59/16 | -5.1% | 4/2 | -3.7% | -1.4 |

## By category at k=8

| group | n | unique events | win rate | net ROI |
|---|---|---|---|---|
| NBA | 12 | 12 | +41.7% | +34.1% |

## By entry-price band at k=8

| group | n | unique events | win rate | net ROI |
|---|---|---|---|---|
| $0.10-0.30 | 5 | 5 | +20.0% | -27.4% |
| $0.30-0.50 | 6 | 6 | +66.7% | +71.8% |
| <$0.10 | 1 | 1 | +0.0% | -100.0% |

## By strategy at k=8

| group | n | unique events | win rate | net ROI |
|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 11 | 11 | +36.4% | +19.0% |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 1 | 1 | +100.0% | +173.2% |

## Caveats (binding)

- Recorded EDGE_EV/EDGE_VS_MARKET outcomes for legacy SH-STRAT-001/005 rows were computed from the market-blended probability; the independent-EV variant recomputes EDGE_EV from the reconstructed independent probability where one exists.
- Gate pass/fail was recorded at signal time under the rules then in force; the tournament measures those recorded gates, it does not re-simulate signals that were never emitted.
- Selecting the best k on this same settled sample would overfit; k is reported, not tuned. Any adopted change needs a fresh out-of-sample window.
- Counterfactual PnL assumes a fill at the recorded price on every qualifying signal (no spread/slippage beyond the recorded ask, no unfilled orders). Actual demo-account results are reported separately by trade_accounting.
- RISK_LIMITS passing is partly a selection effect (an authenticated execution-ready client existed that cycle), so its pass-vs-fail ROI gap must not be read as the causal value of the gate.
- On the canonical DB the hard gates alone restrict the k sweep to a handful of rows; the no-hard sweep exists to measure the count effect, not as a candidate emitting configuration.

Payload sha256 `a7dccbb5a5054d077ac9e228754daebd239e417e93db90230e54e6e626cad921` · Reproduce: `python3 -m savehumanity.gate_tournament_controlled --db data/savehumanity.db`
