# STRATEGY LEADERBOARD — Kalshi DEMO book

_Generated 2026-12-29T02:51:59Z by `savehumanity/leaderboard.py` · trade-set SHA-256 `839771922d4f681d…` · source: canonical DB `trades` (`source='kalshi_demo'`), opened read-only._

> **Demo money only.** ROI uses settled/closed trades only. Resting trades are exposure, not results.
> A strategy is **RANKED** only with ≥30 settled trades; otherwise it is **PROVISIONAL** and sorted below every ranked strategy. t-stat is a one-sample test on per-trade PnL.

## 1. Strategy ranking

| Rank | Strategy | Status | Trades | Settled | Resting | Win rate | PnL $ | ROI | EV/trade $ | t-stat | Max DD $ | Risk:Reward |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 10 | 2 | 8 | 50.0% | $-0.59 | -12.2% | $-0.29 | -0.309 | $+1.25 | 0.528 |
| 2 | `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 2 | 0 | 2 | — | — | — | — | — | — | — |
| 3 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 7 | 0 | 7 | — | — | — | — | — | — | — |

## 2. Performance by validation-gate count

| Gates passed | Trades | Settled | Win rate | PnL $ | ROI | Status |
|---|---|---|---|---|---|---|
| 7/10 | 1 | 0 | — | — | — | PROVISIONAL |
| 8/10 | 8 | 0 | — | — | — | PROVISIONAL |
| 9/10 | 10 | 2 | 50.0% | $-0.59 | -12.2% | PROVISIONAL |

## 3. Performance by category

| Category | Trades | Settled | Win rate | PnL $ | ROI | Status |
|---|---|---|---|---|---|---|
| NBA | 19 | 2 | 50.0% | $-0.59 | -12.2% | PROVISIONAL |

## 4. Strategy × gate-count cells

| Strategy | Gates | Trades | Settled | Resting exposure $ | Status |
|---|---|---|---|---|---|
| `SH-9531E0EA-integrated-cycle-v1` | 7/10 | 1 | 0 | $+2.25 | PROVISIONAL |
| `SH-9531E0EA-integrated-cycle-v1` | 9/10 | 1 | 0 | $+2.35 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | 3 | 0 | $+6.91 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | 7 | 2 | $+11.80 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8/10 | 5 | 0 | $+34.56 | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 9/10 | 2 | 0 | $+9.60 | PROVISIONAL |

## 5. Reading this board

- With the current demo book every strategy is PROVISIONAL. Ranks are ordering only and must not be used to promote or retire a strategy.
- Settled-trade counts come from `trades.status` ∈ {closed, settled} with a recorded `pnl_usd`. Overdue resting trades are listed as exposure until a verified settlement or an exit path closes them (see reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md).
- Gate counts come from `validation_gates` rows per signal. A trade with no gate rows is shown as `0/10` and is a data-quality flag, not a 0-gate pass.

## Realized settlement replay pointer (session sh5b82e809, 2026-12-29)

The board above is model-implied / recorded-exit based. Realized hold-to-settlement
replay on the canonical DB now exists: `reports/SETTLEMENT_REPLAY__sh5b82e809.md`
(frozen specs v1/v2 in `strategies_prereg/`).

- v1 (Kalshi resolutions only): 0/243 settled — resolutions ingest captured zero
  traded moneyline markets (FX crowding; fixed this session with per-series pulls).
- v2 (+ ESPN finals): 17 settled signals = **5 distinct games**. Stored-BET ladder
  replay: +$8.46 net on $11.92 cost, p=0.37. Grid (144 configs): 0 STABLE,
  0 Bonferroni-significant. **No config is promotable at this n**; treat every
  ROI figure here as provisional until ≥30 distinct settled games accumulate.

**Update (post-live re-run, same session):** after the live cycle ingested 600
KXNBAGAME resolutions, the frozen v2 replay settles 51 signals / 14 games (all S1):
stored-BET net +$2.13 on $23.70 (p=0.83), grid 0 STABLE / 0 significant. The
17-signal figures above are superseded; see `reports/SETTLEMENT_REPLAY__sh5b82e809.md`.
