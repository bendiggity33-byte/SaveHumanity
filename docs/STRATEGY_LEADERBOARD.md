# Strategy leaderboard (permanent, Kalshi DEMO book)

> **Simple ROI view first:** for "which signals made money, ranked by ROI" use
> [`reports/ROI_RANKING.md`](../reports/ROI_RANKING.md) (regenerate/verify with
> `python -m savehumanity.roi_ranking [--check]`, session sh591b5e34). This page
> documents the detailed `savehumanity/leaderboard.py` module below; the frozen
> settlement replay (`reports/SETTLEMENT_REPLAY__sh5b82e809.md`) remains the
> realized grid-of-configurations reference.

Module: `savehumanity/leaderboard.py` · Tests: `tests/test_leaderboard__sh_e2ac4cdc.py`
Session: `arena/e2ac4cdc-savehumanity` ("Kalshi github 4.0")

## What it does
Ranks every strategy in the canonical DB `trades` table (`source='kalshi_demo'`) by:
ROI, PnL, win rate, expected value per trade, one-sample t-statistic, max drawdown,
risk:reward, and breakdowns by validation-gate count (from `validation_gates`),
by category, and by strategy × gate-count cell.

## Rules
- Only closed/settled trades with `pnl_usd` count toward results. Resting trades are exposure.
- `RANKED` requires >= 30 settled trades; below that a strategy is `PROVISIONAL` and sorts last.
- The DB is opened read-only (`mode=ro`); the module never writes to it.
- Demo book only. The hash-chained ledger book is not blended in.

## Run
```bash
python -m savehumanity.leaderboard                     # defaults: data/savehumanity.db -> reports/
python -m savehumanity.leaderboard --db path/to.db --out-dir /tmp/lb --history /tmp/h.jsonl
```

## Outputs
- `reports/STRATEGY_LEADERBOARD.md` — human-readable board (regenerated each run)
- `reports/strategy_leaderboard.json` — machine-readable board with trade-set SHA-256
- `data/strategy_leaderboard_history.jsonl` — append-only snapshots; an unchanged trade set
  (same SHA-256) is never appended twice, so the history records only real changes.

## Current state (2026-12-28)
Demo book: 1 strategy, 10 trades, 2 settled, 8 resting. Every strategy is PROVISIONAL, so
the board is an audit view, not a promotion decision. See the report for details.
