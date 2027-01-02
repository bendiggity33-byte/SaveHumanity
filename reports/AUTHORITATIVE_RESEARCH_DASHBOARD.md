# AUTHORITATIVE RESEARCH DASHBOARD — SaveHumanity

_Generated 2027-01-02T15:23:33Z UTC from `/home/runner/work/SaveHumanity/SaveHumanity/data/savehumanity.db` (sha256 `7b9efa797448b067…`, opened read-only)._

> **Three books, never blended.** (1) Actual demo-account ROI: confirmed Kalshi-demo trades only, net of the published taker fee. (2) Counterfactual signal ROI: hypothetical 1-contract signals held to settlement — NOT actual trading profit. (3) Model-implied backtest ROI: expected value at frozen model probabilities — NOT realized profit. Probability bases are likewise never blended: the **independent** (pre-market) probability is calibrated against the market; the **market-anchored** blend is reported under its own name.

## Independent model vs market — VERIFIED finals only (headline population)

Simulations scored: 0 raw → 0 unique events (latest pre-game per event). Excluded as lookahead (on/after game day): 0.

**No games in this population — no score is claimed.**

## Independent model vs market — UNVERIFIED finals (exploratory only; never headline evidence)

Simulations scored: 1 raw → 1 unique events (latest pre-game per event). Excluded as lookahead (on/after game day): 0.

> ⚠️ These finals carry verified=0 (e.g. Tier-B scoreboard). Scores here are diagnostics, not out-of-sample evidence.

| Probability | n | unique events | Brier | Log-loss | Acc | ECE |
|---|---:|---:|---:|---:|---:|---:|
| estimator_a | 1 | 1 | 0.3831 | 0.9648 | 0.000 | 0.6190 |
| estimator_b | 1 | 1 | 0.0903 | 0.3574 | 1.000 | 0.3005 |
| estimator_c | 1 | 1 | 0.3888 | 0.9769 | 0.000 | 0.6235 |
| independent_model | 1 | 1 | 0.2114 | 0.6157 | 1.000 | 0.4597 |
| market | 0 | 0 | n/a | n/a | n/a | n/a |
| market_anchored | 1 | 1 | 0.2114 | 0.6157 | 1.000 | 0.4597 |


- Walk-forward half 0: n=1 signals / 1 events; independent Brier 0.2114 vs market n/a.

## Actual demo-account ROI (the only realized book)

- Realized demo trades (kalshi_demo, settled/closed): **5** on 5 tickers; confirmed-fill evidence: 0; order-id-only: 5.
- Cost incl. fees $15.43; gross $5.95; fees $0.72; **net $5.23 → ROI +33.9%** (win rate 0.000, max drawdown $2.65).
- Mock book (NOT actual): 0 realized mock trades. Open positions: 27 (17 confirmed fills, 10 working orders with no fill evidence).
- Reconciliation discrepancies: 5 (summary: {"settled_trades_without_settlement_row": 0, "pnl_mismatches": 0, "realized_actual_without_fill_evidence": 5, "duplicate_client_order_ids": 0, "duplicate_settlement_trades": 0, "mock_realized_rows": 0}).

| Strategy | n | Net $ | ROI | Win rate |
|---|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 1 | $8.74 | +170.5% | 0.000 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 2 | $-0.86 | -16.9% | 0.000 |
| SH-9531E0EA-integrated-cycle-v1 | 2 | $-2.65 | -50.9% | 0.000 |

## Counterfactual signal ROI (hypothetical — not actual profit)

- Resolved signals: 207 / 351 stored (36 unique events); 1-contract net $-6.26 on $109.26 staked → ROI -5.7% (p=0.302607, clustered p=0.0).
- Calibration basis: **legacy_unknown** (independent n=0, legacy-unknown n=207, market-anchored excluded n=0); model Brier 0.1899 vs market 0.1773 (paired); model_beat_market=False.

> Earlier pages described the blended (market-anchored) probability as the model prediction. That comparison was circular. This dashboard reports the independent probability only; see the checkpoint for the retraction detail.

## Realized gate tournament (counterfactual, identical opportunities)

_COUNTERFACTUAL signal ROI (1 contract, net fee) — NOT actual demo PnL. Identical resolved opportunities replayed at required-passes 1..10 of 10 (75% threshold = passes>=8 for 10-gate signals). Ranking key: second-half (out-of-sample) realized ROI when both halves have n>=10; otherwise INSUFFICIENT_OOS_SAMPLE and no config is promoted. Event-clustered bootstrap CI on mean per-signal PnL._

| Required passes | Signals | Unique events | Stake $ | Net $ | ROI | Half-1 ROI | Half-2 (OOS) ROI |
|---|---:|---:|---:|---:|---:|---:|---:|
| passes>=1/10 | 207 | 36 | $109.26 | $-6.26 | -5.7% | -5.1% | -6.1% |
| passes>=2/10 | 207 | 36 | $109.26 | $-6.26 | -5.7% | -5.1% | -6.1% |
| passes>=3/10 | 207 | 36 | $109.26 | $-6.26 | -5.7% | -5.1% | -6.1% |
| passes>=4/10 | 207 | 36 | $109.26 | $-6.26 | -5.7% | -5.1% | -6.1% |
| passes>=5/10 | 207 | 36 | $109.26 | $-6.26 | -5.7% | -5.1% | -6.1% |
| passes>=6/10 | 198 | 36 | $105.03 | $-6.03 | -5.7% | -4.6% | -6.5% |
| passes>=7/10 | 143 | 36 | $75.27 | $-1.27 | -1.7% | -4.3% | +0.5% |
| passes>=8/10 | 56 | 23 | $23.40 | $-1.40 | -6.0% | +12.4% | -15.5% |
| passes>=9/10 | 14 | 12 | $4.06 | $-0.06 | -1.6% | +71.6% | -56.8% |
| passes>=10/10 | 5 | 3 | $1.24 | $-1.24 | -100.0% | -100.0% | -100.0% |
| EMITTING decision=BET | 23 | 20 | $6.95 | $-0.95 | -13.7% | +36.3% | -50.2% |

_MODEL-IMPLIED expected ROI at frozen probabilities — NOT realized profit — see `gate_tournament` leaderboard for the full model-implied sweep; it ranks hypotheses and is never realized ROI._

## Historical-data coverage by category (exact DB state)

| Category | Settled markets | With pre-close tick | Class |
|---|---:|---:|:---:|
| NBA | 689 | 99 | MARGINAL |
| NFL | 635 | 30 | MARGINAL |
| NCAA Football | 565 | 14 | INSUFFICIENT |
| NCAA Men's Basketball | 622 | 48 | MARGINAL |
| NCAA Women's Basketball | 634 | 48 | MARGINAL |
| Weather | 40 | 0 | INSUFFICIENT |
| Culture | 0 | 0 | NO_USABLE_INPUTS |
| Politics | 0 | 0 | NO_USABLE_INPUTS |
| Mentions | 0 | 0 | NO_USABLE_INPUTS |
| Economics | 868 | 1 | INSUFFICIENT |
| Crypto | 137 | 0 | INSUFFICIENT |
| Finance | 0 | 0 | NO_USABLE_INPUTS |
| Commodities | 0 | 0 | NO_USABLE_INPUTS |
| Companies | 0 | 0 | NO_USABLE_INPUTS |
| Esports | 89 | 0 | INSUFFICIENT |
| NHL | 35 | 0 | INSUFFICIENT |
| Soccer | 0 | 0 | NO_USABLE_INPUTS |
| Other | 494 | 6 | INSUFFICIENT |

_This environment cannot reach the Kalshi demo API; no new historical observations were collected in this session and none are fabricated. Coverage above is the exact state of the committed DB._

## Known gaps

- Margin distributions (sim margin_mean/margin_sd) are not persisted in the simulations table, so score-distribution calibration cannot be audited from the DB; only win probabilities are stored.
- n_sims and disagreement are stored; batch-convergence diagnostics are computed at simulation time (simulation.mc_stderr_batch) but not persisted historically.
- source='kalshi_demo' only; pnl NET of published taker fee (legacy gross rows restated by recomputation, flagged in reconciliation); cost basis includes fees; mock rows are a separate book and never enter actual ROI.
