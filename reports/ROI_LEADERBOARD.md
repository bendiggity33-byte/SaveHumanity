# ROI leaderboard — simple version

_Generated 2026-12-29T06:08:21Z · formula `roi-simple-v1` · ledger SHA-256 `c82970da6784353a…` · demo trade-set SHA-256 `ff6493ec597d0de3…`_

## ROI in one line

**ROI = total profit/loss ÷ total money staked**, over settled trades only. Win rate is *not* ROI: winning half your trades still loses money if the losses are bigger than the wins.

Worked example (Kalshi demo book, 2 settled trades): PnL $-0.59 ÷ staked $+4.84 = **-12.2% ROI**. Every number below is computed exactly this way — add up one book at a time, never blend books.

## Bottom line

- **No strategy is RANKED yet** in either book. Ranking needs ≥30 counted settled trades on ≥30 distinct markets; today the demo book has 2 settled trade(s) and the ledger book has 10 counted settled pick(s) on 2 strategy group(s). Everything below is PROVISIONAL — ordering only, not proof.
- Ledger book: 80 real settled picks, 10 counted after integrity quarantine (see “Not counted” below).

## Book A — Kalshi demo trades (demo account record)

_Closed trades include early exits recorded by the exit engine. Resting trades are exposure, not results._

| Rank | Strategy (signal group) | Status | Settled | Markets | Win rate | PnL | Staked | ROI |
|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 2 | 2 | 50% | $-0.59 | $+4.84 | **-12.2%** |
| 2 | `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 0 | 0 | — | — | — | **—** |
| 3 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 0 | 0 | — | — | — | **—** |

## Book B — Hash-chained ledger picks (recomputed from raw fields)

_PnL recomputed here, never trusted from storage. Strategies with no settled picks are listed at the bottom with ROI = —._

| Rank | Strategy (signal group) | Status | Settled | Markets | Win rate | PnL | Staked | ROI |
|---|---|---|---|---|---|---|---|---|
| 1 | `SH-FULLGAME-FADE-BLEND-V1` | PROVISIONAL | 10 | 2 | 0% | $-92.71 | $+89.50 | **-103.6%** |
| 2 | `SH-PROP-9OF10-V1` | PROVISIONAL | 0 | 0 | — | — | — | **—** |

As recorded *before* integrity quarantine (the old headline — do not use it without the flags):

- `SH-FULLGAME-FADE-BLEND-V1`: +397.8% ROI on 80 settled rows / 5 markets (PnL $+3,534.87 on $+888.68 staked)

## Best and worst individual settled trades (counted only)

| Book | Ticker | Strategy | Side | Price | Contracts | PnL | ROI | Gates |
|---|---|---|---|---|---|---|---|---|
| demo_db | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | yes | $0.390 | 6 | $+0.66 | +28.2% | 9/10 |
| demo_db | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | yes | $0.020 | 125 | $-1.25 | -50.0% | 9/10 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNCAAFGAME-26DEC26ILLUNC-UNC` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.500 | 20 | $-10.35 | -103.5% | 6/7 |
| ledger | `KXNFLGAME-26DEC27CARPIT-PIT` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.385 | 12 | $-4.82 | -104.3% | 6/7 |
| ledger | `KXNFLGAME-26DEC27CARPIT-PIT` | `SH-FULLGAME-FADE-BLEND-V1` | yes | $0.375 | 13 | $-5.09 | -104.4% | 6/7 |

_Identical-looking rows are duplicate ledger publishes of the same market. They are counted_
_separately in ROI (that is what was recorded) — which is why the distinct-market count matters._

## By gate count (counted trades)

**demo DB**
| Gates | Settled | Win rate | PnL | ROI |
|---|---|---|---|---|
| 9/10 | 2 | 50% | $-0.59 | -12.2% |

**ledger**
| Gates | Settled | Win rate | PnL | ROI |
|---|---|---|---|---|
| 6/7 | 10 | 0% | $-92.71 | -103.6% |

## Not counted (every excluded settled row is in the CSV with its flag)

- **demo DB**: nothing excluded.
- **ledger**: 76 settled row(s) excluded (a row can carry two flags) — 71 × `no_priced_at_yes_price` (NO-side trade recorded at the YES price (a NO buyer pays 1 - yes_price)); 50 × `settlement_conflict` (ledger outcome contradicts the exchange resolution for this ticker); 6 × `synthetic` (synthetic fixture (excluded by project rule, counted separately)).

## How to reproduce this page

```bash
python3 -m savehumanity.roi_report          # regenerate ROI_LEADERBOARD.md/.json + roi_trades.csv
python3 -m savehumanity.roi_report --check   # exit 0 iff committed JSON matches a fresh recompute
```

- Inputs: `data/savehumanity.db` (`trades`, `source='kalshi_demo'`, opened read-only) and
  `data/LEDGER.jsonl` (`PICK_PUBLISHED` + `EVALUATION` + `PICK_SETTLED` by `pick_id`).
- Fees are the Kalshi estimate `0.07 × C × P × (1−P)`, unrounded (see `analysis.trade_pnl`).
  Fees sit on top of stake, so a losing trade's ROI can be slightly below −100% (max loss = stake + fees).
- Full metrics per group (EV/trade, t-stat, max drawdown, risk:reward, resting exposure)
  are in `roi_leaderboard.json`; per-trade audit rows are in `roi_trades.csv`.
- Guide with definitions and worked examples: `docs/ROI_SIMPLE_GUIDE.md`.

