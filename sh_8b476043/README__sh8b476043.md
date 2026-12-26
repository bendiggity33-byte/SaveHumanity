# sh8b476043 — daily slate × gates × staking × time-price audit pack

Session branch `arena/8b476043-savehumanity`, claim [#135](https://github.com/bendiggity33-byte/SaveHumanity/issues/135).
Isolated and read-only: opens `data/savehumanity.db` with SQLite `mode=ro`,
never mutates it, never places orders, never reads key values.

## Run

```bash
python -m sh_8b476043 --db data/savehumanity.db --as-of-ts 1798320240 --slate-date 2026-12-26
python -m pytest tests/test_sh8b476043_gates_slate_timeprice.py -q
```

Outputs in `artifacts__sh8b476043/`: `TRADE_ANALYSIS__sh8b476043.md`,
`DAILY_SLATE__sh8b476043.md`, `dashboard__sh8b476043.html`, `payload__sh8b476043.json`.

## What it adds vs the canonical pack

- **Per-event gate recomputation**: every stored BET/REJECT re-derived from its
  10 stored gate rows under "≥75% incl. hard PROVENANCE+RISK_LIMITS" (0 mismatches
  in 193 signals), plus threshold sweep and drop-one-gate ablation with the
  `units=0` RISK_LIMITS semantics trap called out (all 151 RISK_LIMITS failures
  are zero-unit plans).
- **1-unit standardization audit**: EV recomputed from model p × price (0 mismatches),
  18 legacy v1 signals over the 1-unit cap (2/4/5u), all 10 real trades at 0.25u.
- **Daily slate for 2026-12-26** across NBA/NFL/NCAAF/MBB/WBB: ESPN Tier-B schedule
  (MBB/WBB verified-negative) merged with Kalshi demo full-game (30) and prop
  (3,621) markets, price USD × seconds-to-close, valid-book flags. Kalshi
  `close_time` lags tip 1–3 days — seconds-to-close ≠ seconds-to-tip.
- **Valid-book-only time×price**: only 4.07% of 573k ticks (3.33% tight) carry a
  quotable book; 143 genuine ≥$0.10 jumps vs 4,231 stored price_moves of which
  75.9% touch 0/1 book extremes (appearance artifacts, only 21 with news links).
- **Weather**: 108 brackets close today, 0 with a valid book in the snapshot;
  revisions exist only for the synthetic seed ticker.

## Non-overlap

Gate taxonomy (#95), defects #108–#111 (#123/#122), Tier-B policy (#116),
workflow consolidation (#71) and the walk-forward harness (#89) are owned by
other sessions; this pack documents their surfaces without editing them.
