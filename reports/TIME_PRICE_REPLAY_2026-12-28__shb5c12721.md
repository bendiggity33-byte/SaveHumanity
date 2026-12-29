# TIME-PRICE JUMP REPLAY & DUAL-ESTIMATOR DIAGNOSTICS — 2026-12-28T06:57:46.174153+00:00

**Session:** `sh_b5c12721` · **Mode:** Read-only Kalshi DEMO replay · **DB:** `data/savehumanity.db`

## Jump Replay Summary (`price_moves` × `price_ticks`)

- **Tickers w/ valid ticks:** 7,879 (15,479 ticks)
- **Price moves evaluated:** 4,242 (matched w/ subsequent tick: 3,024, unmatched: 1,218)

### Fade (Mean-Reversion) vs Follow (Momentum) — 1-Unit Mark-to-Market

| Horizon | Strategy | n | Win Rate | 95% Wilson CI | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |
|---|---|---:|---:|---|---:|---:|---:|
| Next Tick | Fade Jump | 3024 | 63.6% | [0.619, 0.653] | 0.0373 | 112.915 | 2.970 |
| Next Tick | Follow Jump | 3024 | 24.5% | [0.230, 0.260] | -0.0373 | -112.915 | 113.075 |
| Final Tick | Fade Jump | 3024 | 60.9% | [0.591, 0.626] | 0.0389 | 117.700 | 2.375 |
| Final Tick | Follow Jump | 3024 | 21.3% | [0.199, 0.228] | -0.0389 | -117.700 | 117.860 |

### Fade Jump (Final Tick) by Move Size Bucket

| Bucket | n | Win Rate | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |
|---|---:|---:|---:|---:|---:|
| `0.10-0.24` | 539 | 54.2% | 0.0221 | 11.885 | 3.660 |
| `0.25-0.39` | 411 | 54.3% | 0.0803 | 33.010 | 1.590 |
| `>=0.40` | 2074 | 63.9% | 0.0351 | 72.805 | 2.400 |

### Fade Jump (Final Tick) by Direction

| Direction | n | Win Rate | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |
|---|---:|---:|---:|---:|---:|
| DOWN | 396 | 65.9% | 0.1610 | 63.775 | 1.710 |
| UP | 2628 | 60.1% | 0.0205 | 53.925 | 2.395 |

## Dual-Estimator Simulation Diagnostics

- **Simulations analyzed:** 52
- **Mean Estimator A:** 0.6426 · **Mean Estimator B:** 0.5405
- **Corr(Estimator A, Estimator B):** -0.3275
- **Corr(Blended, Market):** 0.1952
- **Mean disagreement:** 0.1838 (std: 0.1217, max: 0.3857)
- **Mean |injury swing|:** 0.0203 (max: 0.0812)

## Notes & Limitations

- Replay PnL is **mark-to-market on observed ticks** (no slippage/fees deducted); treat as hypothesis screening before live demo execution.
- Unmatched moves have no subsequent valid tick in `price_ticks` yet — expand tick-collection frequency in GitHub Actions to raise match rate.
