# STRATEGY LEADERBOARD — Kalshi DEMO book

_Generated 2026-12-29T06:11:29Z by `savehumanity/leaderboard.py` · trade-set SHA-256 `ff6493ec597d0de3…` · source: canonical DB `trades` (`source='kalshi_demo'`), opened read-only._

> **Demo money only.** ROI uses settled/closed trades only. Resting trades are exposure, not results.
> A strategy is **RANKED** only with ≥30 settled trades; otherwise it is **PROVISIONAL** and sorted below every ranked strategy. t-stat is a one-sample test on per-trade PnL.

## 1. Strategy ranking

| Rank | Strategy | Status | Trades | Settled | Resting | Win rate | PnL $ | ROI | EV/trade $ | t-stat | Max DD $ | Risk:Reward |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 10 | 2 | 8 | 50.0% | $-0.59 | -12.2% | $-0.29 | -0.309 | $+1.25 | 0.528 |
| 2 | `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 7 | 0 | 7 | — | — | — | — | — | — | — |
| 3 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 7 | 0 | 7 | — | — | — | — | — | — | — |

## 2. Performance by validation-gate count

| Gates passed | Trades | Settled | Win rate | PnL $ | ROI | Status |
|---|---|---|---|---|---|---|
| 7/10 | 5 | 0 | — | — | — | PROVISIONAL |
| 8/10 | 9 | 0 | — | — | — | PROVISIONAL |
| 9/10 | 10 | 2 | 50.0% | $-0.59 | -12.2% | PROVISIONAL |

## 3. Performance by category

| Category | Trades | Settled | Win rate | PnL $ | ROI | Status |
|---|---|---|---|---|---|---|
| NBA | 24 | 2 | 50.0% | $-0.59 | -12.2% | PROVISIONAL |

## 4. Strategy × gate-count cells

| Strategy | Gates | Trades | Settled | Resting exposure $ | Status |
|---|---|---|---|---|---|
| `SH-9531E0EA-integrated-cycle-v1` | 7/10 | 5 | 0 | $+11.50 | PROVISIONAL |
| `SH-9531E0EA-integrated-cycle-v1` | 8/10 | 1 | 0 | $+2.50 | PROVISIONAL |
| `SH-9531E0EA-integrated-cycle-v1` | 9/10 | 1 | 0 | $+2.35 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | 3 | 0 | $+6.91 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | 7 | 2 | $+11.80 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8/10 | 5 | 0 | $+34.56 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 9/10 | 2 | 0 | $+9.60 | PROVISIONAL |

## 5. Reading this board

- With the current demo book every strategy is PROVISIONAL. Ranks are ordering only and must not be used to promote or retire a strategy.
- Settled-trade counts come from `trades.status` ∈ {closed, settled} with a recorded `pnl_usd`. Overdue resting trades are listed as exposure until a verified settlement or an exit path closes them (see reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md).
- Gate counts come from `validation_gates` rows per signal. A trade with no gate rows is shown as `0/10` and is a data-quality flag, not a 0-gate pass.
- **Simple ROI rankings live in `reports/ROI_RANKINGS.md`** (`python -m savehumanity.roi`, reproducible + `--verify-only`): it reconciles this recorded book (Book A) against hold-to-settlement replay of BET signals (Book B) and every settled signal at 1 contract (Book C), and ranks groups/signals by ROI. See also `reports/SETTLEMENT_REPLAY__sh5b82e809.md`.
