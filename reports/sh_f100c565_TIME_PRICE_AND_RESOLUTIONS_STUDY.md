# Time-Price Microstructure & Resolutions Study

- **Session ID:** `sh_f100c565`
- **Generated (UTC):** `2026-12-28T00:31:53Z`
- **Payload JSON:** `data/sh_f100c565_time_price_study.json` (SHA-256 prefix: `7fffa5de3fe49e76`)
- **Sources:** `data/sh8b3f2a9c_8753329b_time_price.jsonl`, `data/sh8b3f2a9c_74c494d2_resolutions.jsonl`

## 1. Archive Overview

| Metric | Value |
|---|---:|
| Total ticks streamed | 428,676 |
| Corrupt/unparsed lines | 0 |
| Distinct tickers | 16,799 |
| Timestamp span (epoch s) | `1798175188` → `1798413596` |
| Mean / Median bid-ask spread (USD) | `$0.2758` / `$0.01` |

## 2. Top Series Prefixes by Tick Count

| Series Prefix | Ticks |
|---|---:|
| `KXNFLRECYDS` | 29,165 |
| `KXNFLTD` | 26,020 |
| `KXNFLSPREAD` | 21,036 |
| `KXESOCCERGAME` | 20,288 |
| `KXMAXSHARDINGTEST` | 20,195 |
| `KXRAINSHARD2` | 15,890 |
| `KXNFLTOTAL` | 13,552 |
| `KXPRESNOMD` | 13,213 |
| `KXPRESNOMR` | 11,326 |
| `KXPRESPERSON` | 11,173 |
| `KXNBA1HTEAMTOTAL` | 10,176 |
| `KXMARMAD` | 10,095 |

## 3. Intraday Price Jumps (≥ $0.10): Mean Reversion vs. Continuation

| Metric | Value |
|---|---:|
| Total ≥ $0.10 jumps | 25,238 |
| Up jumps / Down jumps | 12,275 / 12,963 |
| Next-tick reverted | 19,049 (80.8%) |
| Next-tick continued | 2,800 (11.9%) |
| Next-tick flat | 1,716 |

| Rank | Ticker | From | To | Delta (USD) |
|---:|---|---:|---:|---:|
| 1 | `KXNBAGAME-26DEC27OKCHOU-HOU` | $0.005 | $1.000 | +0.995 |
| 2 | `KXRAIN-26DEC27-STL` | $1.000 | $0.010 | -0.990 |
| 3 | `KXRAIN-26DEC27-SGF` | $1.000 | $0.010 | -0.990 |
| 4 | `KXRAIN-26DEC27-SFO` | $1.000 | $0.010 | -0.990 |
| 5 | `KXRAIN-26DEC27-PVD` | $1.000 | $0.010 | -0.990 |
| 6 | `KXRAIN-26DEC27-MCI` | $1.000 | $0.010 | -0.990 |
| 7 | `KXRAIN-26DEC27-BOS` | $1.000 | $0.010 | -0.990 |
| 8 | `KXRAIN-26DEC27-SGF` | $0.015 | $1.000 | +0.985 |
| 9 | `KXRAIN-26DEC27-DEN` | $0.015 | $1.000 | +0.985 |
| 10 | `KXBTC-26DEC2617-B47375` | $1.000 | $0.020 | -0.980 |

## 4. Resolved Markets & Calibration (Brier Score)

| Metric | Value |
|---|---:|
| Resolved tickers | 314 |
| Outcomes | `{'no': 267, 'yes': 47}` |
| Matched with tick archive | 219 |
| Brier score (first observed price) | `0.3549` |
| Brier score (last observed price) | `0.4445` |
