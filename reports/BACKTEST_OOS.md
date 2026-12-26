# Walk-Forward OOS Backtest — NBA

Leakage-free: every prediction uses only games before it. See docs/SCIENTIFIC_METHOD.md.

- Scored games: 19 of 60 verified finals
- Source rows: games table source mix: synthetic-seed

| Estimator | Log-loss ↓ | Brier ↓ |
|---|---|---|
| A (efficiency) | 0.5668 | 0.1940 |
| B (Elo/logit) | 0.6307 | 0.2213 |
| Blend | 0.5948 | 0.2052 |

- Paired t (blend−A log-loss): 1.4648051312527963 (negative ⇒ blend better; |t|≳2 suggestive)
- Paired t (blend−B log-loss): -1.783290405882156
- Mean estimator disagreement: 0.0843

## Calibration (blend deciles)
| Bin | n | Mean predicted | Empirical rate |
|---|---|---|---|
| 0.2-0.3 | 1 | 0.2946 | 1.0 |
| 0.3-0.4 | 1 | 0.3857 | 1.0 |
| 0.4-0.5 | 3 | 0.4468 | 0.3333 |
| 0.5-0.6 | 5 | 0.5419 | 0.6 |
| 0.6-0.7 | 5 | 0.6427 | 0.8 |
| 0.7-0.8 | 3 | 0.7429 | 1.0 |
| 0.8-0.9 | 1 | 0.8736 | 1.0 |

## Verdict vs promotion rule (docs/SCIENTIFIC_METHOD.md)
Promote only if n≥100, blend log-loss < min(A,B), and calibration bins (n≥20) within 0.08. This report states the numbers; the promotion decision is recorded via a new pre-registration version, never by editing history.

## Player-prop walk-forward — NBA

- Scored prop-games: 48 · log-loss 0.5888308258368425 · Brier 0.19562802596456885 · base over-rate 0.75
- 9-of-10 flagged: {'n': 10, 'realized_over_rate': 0.7, 'mean_pred': 0.799}  vs unflagged: {'n': 38, 'realized_over_rate': 0.7632}
Question answered by this table: does the 9-of-10 flag beat its own predicted probability out-of-sample? If realized < predicted, the flag is overfit to the proxy line.

## Staking study — NBA (synthetic (blend + seeded noise sd=0.04) — simulation only, not live prices)

Gates-passed signals simulated: 8

| Policy | n | Units staked | P&L (units) | ROI % | Win rate | Max DD (u) |
|---|---|---|---|---|---|---|
| flat_1u | 8 | 8.0 | -0.1557 | -1.95 | 0.5 | 3.1256 |
| confidence_tiers | 8 | 4.96 | -1.0815 | -21.8 | 0.5 | 2.1422 |
| quarter_kelly_capped | 8 | 8.0 | -0.1557 | -1.95 | 0.5 | 3.1256 |

Tier calibration (confidence tiers): {"0.25u": {"n": 1, "win_rate": 1.0}, "0.5u": {"n": 4, "win_rate": 0.5}, "1.0u": {"n": 3, "win_rate": 0.3333}}

## Gate-threshold sensitivity — NBA (flat 1u, fee-net, synthetic prices)

| Thresholds | n signals | P&L units | ROI % |
|---|---|---|---|
| edge>=0.02,dis<=0.08 | 5 | -0.8056 | -16.11 |
| edge>=0.02,dis<=0.12 | 8 | -0.1557 | -1.95 |
| edge>=0.02,dis<=0.2 | 8 | -0.1557 | -1.95 |
| edge>=0.03,dis<=0.08 | 5 | -0.8056 | -16.11 |
| edge>=0.03,dis<=0.12 | 8 | -0.1557 | -1.95 |
| edge>=0.03,dis<=0.2 | 8 | -0.1557 | -1.95 |
| edge>=0.05,dis<=0.08 | 4 | -1.7321 | -43.3 |
| edge>=0.05,dis<=0.12 | 6 | -1.8064 | -30.11 |
| edge>=0.05,dis<=0.2 | 6 | -1.8064 | -30.11 |
| edge>=0.08,dis<=0.08 | 3 | -0.6949 | -23.16 |
| edge>=0.08,dis<=0.12 | 4 | -1.7342 | -43.35 |
| edge>=0.08,dis<=0.2 | 4 | -1.7342 | -43.35 |

Note: sensitivity on n<100 signals is exploratory; promotion requires the OOS protocol in docs/SCIENTIFIC_METHOD.md.