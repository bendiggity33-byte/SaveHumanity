# SIGNAL ROI RANKING — verified settlements, one command to reproduce

_Generated 2026-12-29T06:16:35Z by `savehumanity/signal_roi.py` · DB SHA-256 `dd56cf124df0bd12…` · results SHA-256 `4c23e911c7802674…`_

> **Demo money and research only. Not a trading recommendation.** Every number here is a hypothetical or demo-account result scored against Kalshi's verified settlement.

## Read this first (plain English)

- **What is scored:** one contract bought on a signal's recorded side at its recorded price, held to Kalshi's verified result (`market_resolutions`). Demo-trade exits keep their recorded PnL.
- **ROI** = total net profit ÷ total money put in. Net = after the Kalshi taker fee on entry. +10% means $10 profit per $100 staked. ROI is scale-free, so it does not depend on the unit size.
- **Win rate** = share of bets that settled in the bettor's favour. A high win rate with a low price can still lose money, so read ROI first.
- **ROI 95% CI** = the range the true ROI is likely to lie in, from resampling independent events. A verdict of PROFITABLE or UNPROFITABLE needs the CI to exclude 0 **and** the Holm-adjusted p to be below 0.05. If either test disagrees, the verdict is INCONCLUSIVE.
- **RANKED** needs ≥30 independent *events* (games or markets). Below that a signal is **PROVISIONAL** and sorts after every RANKED signal, so a lucky handful of bets cannot top the board.
- **Duplicates are removed.** The same (strategy, ticker, side) logged by repeated cycles counts once.

### Current state in one table

| What | Value |
|---|---|
| Signal cells tested (multiple-comparison family) | 23 |
| Verified resolved markets in DB | 4160 |
| Scored rows across all families | 862 (not additive: DEMO_TRADE orders are copies of MODEL_SIGNAL BET rows) |
| Signals RANKED (≥30 independent events) | 8 of 23 |
| Best signal by ROI (top row) | `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE` — ROI 17.4% on 31 events / 62 bets (INCONCLUSIVE (CI spans 0)) |
| Raw model rows → independent model bets | 51 → 27 |
| Demo trades: open with no verified result yet | 15 |

### Key findings (computed from the data, not written by hand)

- **Signals that clear every bar** (RANKED, ROI CI above 0, Holm p < 0.05): 0 → none.
- **Signals proven unprofitable** (RANKED, CI below 0 and Holm p < 0.05): 4 → `MARKET_BASELINE · MKT_BUY_NO@6h · BASELINE`, `MARKET_BASELINE · MKT_BUY_YES@6h · BASELINE`, `MARKET_BASELINE · MKT_BUY_YES@1d · BASELINE`, `MARKET_BASELINE · MKT_BUY_NO@1d · BASELINE`.
- **Best RANKED signal by ROI:** `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE` at 17.4% (95% CI [-4.2%, +39.8%], 31 events) — INCONCLUSIVE (CI spans 0).
- **Do the gates add value?** Model BET 47.4% on 9 events; counterfactual REJECT -18.3% on 13 events. Too few events to separate the two — see section 2.

## 1. Signals ranked by ROI

| Rank | Signal (family · strategy · decision) | Events | Bets | Raw rows | Win rate | Net PnL / contract | ROI | ROI 95% CI | Avg entry | p (Holm) | Status | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE` | 31 | 62 | 62 | 80.7% | $+0.12 | 17.4% | [-4.2%, +39.8%] | 0.67 | 1.000 | RANKED | INCONCLUSIVE (CI spans 0) |
| 2 | `MARKET_BASELINE · MKT_FAVORITE@6h · BASELINE` | 36 | 72 | 72 | 79.2% | $+0.11 | 16.1% | [-4.7%, +36.1%] | 0.67 | 1.000 | RANKED | INCONCLUSIVE (CI spans 0) |
| 3 | `MARKET_BASELINE · MKT_BUY_NO@6h · BASELINE` | 36 | 72 | 72 | 50.0% | $-0.02 | -4.0% | [-4.2%, -3.7%] | 0.51 | 0.000 | RANKED | UNPROFITABLE (95% CI < 0) |
| 4 | `MARKET_BASELINE · MKT_BUY_YES@6h · BASELINE` | 36 | 72 | 72 | 50.0% | $-0.02 | -4.0% | [-4.2%, -3.8%] | 0.51 | 0.000 | RANKED | UNPROFITABLE (95% CI < 0) |
| 5 | `MARKET_BASELINE · MKT_BUY_YES@1d · BASELINE` | 31 | 62 | 62 | 50.0% | $-0.02 | -4.2% | [-4.4%, -3.9%] | 0.51 | 0.000 | RANKED | UNPROFITABLE (95% CI < 0) |
| 6 | `MARKET_BASELINE · MKT_BUY_NO@1d · BASELINE` | 34 | 66 | 66 | 48.5% | $-0.03 | -6.4% | [-10.2%, -3.9%] | 0.50 | 0.001 | RANKED | UNPROFITABLE (95% CI < 0) |
| 7 | `MARKET_BASELINE · MKT_LONGSHOT@6h · BASELINE` | 36 | 72 | 72 | 20.8% | $-0.15 | -42.1% | [-76.9%, -2.2%] | 0.34 | 0.604 | RANKED | INCONCLUSIVE (CI < 0 but Holm p >= 0.05) |
| 8 | `MARKET_BASELINE · MKT_LONGSHOT@1d · BASELINE` | 34 | 66 | 66 | 19.7% | $-0.17 | -45.6% | [-78.3%, -2.8%] | 0.35 | 0.339 | RANKED | INCONCLUSIVE (CI < 0 but Holm p >= 0.05) |
| 9 | `MODEL_SIGNAL · SH-STRAT-005-market-slate-neutral-fullgame-v1 · BET` | 9 | 9 | 10 | 44.4% | $+0.14 | 47.4% | [-55.0%, +142.5%] | 0.29 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 10 | `MARKET_BASELINE · MKT_LONGSHOT@30m · BASELINE` | 9 | 17 | 17 | 29.4% | $+0.08 | 35.4% | [-73.0%, +187.6%] | 0.21 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 11 | `MARKET_BASELINE · MKT_LONGSHOT@5m · BASELINE` | 13 | 26 | 26 | 11.5% | $+0.03 | 28.3% | [-100.0%, +189.1%] | 0.09 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 12 | `MARKET_BASELINE · MKT_BUY_NO@30m · BASELINE` | 9 | 14 | 14 | 42.9% | $+0.06 | 15.6% | [-5.1%, +89.9%] | 0.36 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 13 | `DEMO_TRADE · SH-STRAT-005-market-slate-neutral-fullgame-v1 · EXECUTED` | 9 | 9 | 9 | 44.4% | $+0.33 | 13.2% | [-63.2%, +108.5%] | 0.29 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 14 | `MARKET_BASELINE · MKT_FAVORITE@1h · BASELINE` | 20 | 40 | 40 | 80.0% | $-0.02 | -2.3% | [-21.1%, +14.3%] | 0.81 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 15 | `MARKET_BASELINE · MKT_BUY_YES@1h · BASELINE` | 21 | 41 | 41 | 48.8% | $-0.01 | -2.9% | [-3.4%, -2.5%] | 0.49 | 0.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 16 | `MARKET_BASELINE · MKT_BUY_NO@1h · BASELINE` | 21 | 41 | 41 | 48.8% | $-0.02 | -3.2% | [-3.8%, -2.5%] | 0.49 | 0.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 17 | `MARKET_BASELINE · MKT_LONGSHOT@1h · BASELINE` | 21 | 42 | 42 | 19.1% | $-0.01 | -6.1% | [-75.3%, +63.1%] | 0.19 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 18 | `MARKET_BASELINE · MKT_BUY_YES@30m · BASELINE` | 8 | 13 | 13 | 38.5% | $-0.03 | -6.2% | [-10.0%, -4.1%] | 0.40 | 0.003 | PROVISIONAL | PROVISIONAL (<30 events) |
| 19 | `MARKET_BASELINE · MKT_FAVORITE@30m · BASELINE` | 5 | 10 | 10 | 60.0% | $-0.08 | -12.1% | [-71.4%, +50.5%] | 0.67 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 20 | `MARKET_BASELINE · MKT_BUY_NO@5m · BASELINE` | 13 | 16 | 16 | 18.8% | $-0.04 | -16.9% | [-100.0%, -5.1%] | 0.22 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 21 | `MARKET_BASELINE · MKT_BUY_YES@5m · BASELINE` | 13 | 16 | 16 | 18.8% | $-0.04 | -17.1% | [-100.0%, -4.4%] | 0.22 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 22 | `MODEL_SIGNAL · SH-STRAT-005-market-slate-neutral-fullgame-v1 · REJECT` | 13 | 18 | 41 | 50.0% | $-0.11 | -18.3% | [-42.9%, +3.9%] | 0.60 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |
| 23 | `MARKET_BASELINE · MKT_FAVORITE@5m · BASELINE` | 3 | 6 | 6 | 50.0% | $-0.31 | -38.6% | — | 0.81 | 1.000 | PROVISIONAL | PROVISIONAL (<30 events) |

_“Events” = independent games/markets (bets on complementary markets of one game are one event). “Net PnL / contract” is the average net profit per bet on a one-contract stake. The ROI CI resamples events, not bets._

_Multiple comparisons: 23 signal cells were tested. “p (Holm)” is a two-sided normal-approximation p-value on the per-event t-statistic, Holm-adjusted across all cells. A signal needs p (Holm) < 0.05 **and** a 95% CI that excludes 0 before it can be called a real edge._

## 2. Do the validation gates add value? (model signals only)

A BET is a signal that cleared the gates. A REJECT is the counterfactual: the same kind of signal the gates kept out, scored as if it had been bet. If BET does not beat REJECT, the gates are not adding edge.

| Decision | Events | Bets | Win rate | ROI | ROI 95% CI | Verdict (CI only) |
|---|---|---|---|---|---|---|
| BET | 9 | 9 | 44.4% | 47.4% | [-55.0%, +142.5%] | PROVISIONAL (<30 events) |
| REJECT | 13 | 18 | 50.0% | -18.3% | [-42.9%, +3.9%] | PROVISIONAL (<30 events) |

### By validation-gate count (model signals)

| Decision · gates passed | Events | Bets | Win rate | ROI | Status |
|---|---|---|---|---|---|
| BET · 8/10 | 3 | 3 | 33.3% | 3.7% | PROVISIONAL |
| BET · 9/10 | 6 | 6 | 50.0% | 71.6% | PROVISIONAL |
| REJECT · 6/10 | 5 | 6 | 66.7% | 4.6% | PROVISIONAL |
| REJECT · 7/10 | 8 | 10 | 40.0% | -34.5% | PROVISIONAL |
| REJECT · 8/10 | 1 | 2 | 50.0% | -7.7% | PROVISIONAL |

## 3. Signal families compared

| Family | Events | Bets | Win rate | ROI | ROI 95% CI | Verdict (CI only) |
|---|---|---|---|---|---|---|
| DEMO_TRADE | 9 | 9 | 44.4% | 13.2% | [-63.2%, +108.5%] | PROVISIONAL (<30 events) |
| MARKET_BASELINE | 43 | 826 | 46.5% | -4.2% | [-5.5%, -2.7%] | UNPROFITABLE (95% CI < 0) |
| MODEL_SIGNAL | 14 | 27 | 48.1% | -5.3% | [-6.0%, -4.7%] | PROVISIONAL (<30 events) |

## 4. Market baseline by entry horizon (no model)

Naive rules entered at the last Kalshi tick at least *H* before the verified close. Entry ticks are never after the close, and a tick may be at most max(30 min, H/2) old (horizons: 5m, 30m, 1h, 6h, 1d). `MKT_BUY_YES` and `MKT_BUY_NO` are complements, so their gap is the fee and spread drag. `MKT_FAVORITE` vs `MKT_LONGSHOT` tests the favourite–longshot bias.

| Horizon | Rule | Events | Win rate | ROI | ROI 95% CI | p (Holm) | Verdict |
|---|---|---|---|---|---|---|---|
| 1d | MKT_BUY_NO | 34 | 48.5% | -6.4% | [-10.2%, -3.9%] | 0.001 | UNPROFITABLE (95% CI < 0) |
| 1d | MKT_BUY_YES | 31 | 50.0% | -4.2% | [-4.4%, -3.9%] | 0.000 | UNPROFITABLE (95% CI < 0) |
| 1d | MKT_FAVORITE | 31 | 80.7% | 17.4% | [-4.2%, +39.8%] | 1.000 | INCONCLUSIVE (CI spans 0) |
| 1d | MKT_LONGSHOT | 34 | 19.7% | -45.6% | [-78.3%, -2.8%] | 0.339 | INCONCLUSIVE (CI < 0 but Holm p >= 0.05) |
| 1h | MKT_BUY_NO | 21 | 48.8% | -3.2% | [-3.8%, -2.5%] | 0.000 | PROVISIONAL (<30 events) |
| 1h | MKT_BUY_YES | 21 | 48.8% | -2.9% | [-3.4%, -2.5%] | 0.000 | PROVISIONAL (<30 events) |
| 1h | MKT_FAVORITE | 20 | 80.0% | -2.3% | [-21.1%, +14.3%] | 1.000 | PROVISIONAL (<30 events) |
| 1h | MKT_LONGSHOT | 21 | 19.1% | -6.1% | [-75.3%, +63.1%] | 1.000 | PROVISIONAL (<30 events) |
| 30m | MKT_BUY_NO | 9 | 42.9% | 15.6% | [-5.1%, +89.9%] | 1.000 | PROVISIONAL (<30 events) |
| 30m | MKT_BUY_YES | 8 | 38.5% | -6.2% | [-10.0%, -4.1%] | 0.003 | PROVISIONAL (<30 events) |
| 30m | MKT_FAVORITE | 5 | 60.0% | -12.1% | [-71.4%, +50.5%] | 1.000 | PROVISIONAL (<30 events) |
| 30m | MKT_LONGSHOT | 9 | 29.4% | 35.4% | [-73.0%, +187.6%] | 1.000 | PROVISIONAL (<30 events) |
| 5m | MKT_BUY_NO | 13 | 18.8% | -16.9% | [-100.0%, -5.1%] | 1.000 | PROVISIONAL (<30 events) |
| 5m | MKT_BUY_YES | 13 | 18.8% | -17.1% | [-100.0%, -4.4%] | 1.000 | PROVISIONAL (<30 events) |
| 5m | MKT_FAVORITE | 3 | 50.0% | -38.6% | — | 1.000 | PROVISIONAL (<30 events) |
| 5m | MKT_LONGSHOT | 13 | 11.5% | 28.3% | [-100.0%, +189.1%] | 1.000 | PROVISIONAL (<30 events) |
| 6h | MKT_BUY_NO | 36 | 50.0% | -4.0% | [-4.2%, -3.7%] | 0.000 | UNPROFITABLE (95% CI < 0) |
| 6h | MKT_BUY_YES | 36 | 50.0% | -4.0% | [-4.2%, -3.8%] | 0.000 | UNPROFITABLE (95% CI < 0) |
| 6h | MKT_FAVORITE | 36 | 79.2% | 16.1% | [-4.7%, +36.1%] | 1.000 | INCONCLUSIVE (CI spans 0) |
| 6h | MKT_LONGSHOT | 36 | 20.8% | -42.1% | [-76.9%, -2.2%] | 0.604 | INCONCLUSIVE (CI < 0 but Holm p >= 0.05) |

_Small n: most horizons have fewer than 30 resolved markets with a usable pre-close tick. Coverage is the binding constraint, see section 7._

## 5. Performance by category

| Signal · category | Events | Bets | Win rate | ROI | Status |
|---|---|---|---|---|---|
| `DEMO_TRADE · SH-STRAT-005-market-slate-neutral-fullgame-v1 · EXECUTED · NBA` | 9 | 9 | 44.4% | 13.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1d · BASELINE · NBA` | 19 | 38 | 50.0% | -3.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1d · BASELINE · NCAA Football` | 4 | 6 | 33.3% | -32.1% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1d · BASELINE · NFL` | 11 | 22 | 50.0% | -4.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1h · BASELINE · NBA` | 15 | 29 | 48.3% | -3.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1h · BASELINE · NCAA Football` | 1 | 2 | 50.0% | -4.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@1h · BASELINE · NFL` | 5 | 10 | 50.0% | -2.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@30m · BASELINE · NBA` | 5 | 9 | 55.6% | 21.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@30m · BASELINE · NCAA Football` | 2 | 2 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@30m · BASELINE · NFL` | 2 | 3 | 33.3% | -6.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@5m · BASELINE · NBA` | 6 | 6 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@5m · BASELINE · NCAA Football` | 1 | 1 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@5m · BASELINE · NFL` | 5 | 7 | 28.6% | -4.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@5m · BASELINE · Other` | 1 | 2 | 50.0% | -30.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@6h · BASELINE · NBA` | 21 | 42 | 50.0% | -3.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@6h · BASELINE · NCAA Football` | 3 | 6 | 50.0% | -3.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_NO@6h · BASELINE · NFL` | 12 | 24 | 50.0% | -4.3% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1d · BASELINE · NBA` | 19 | 38 | 50.0% | -4.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1d · BASELINE · NCAA Football` | 1 | 2 | 50.0% | -3.5% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1d · BASELINE · NFL` | 11 | 22 | 50.0% | -4.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1h · BASELINE · NBA` | 15 | 29 | 48.3% | -3.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1h · BASELINE · NCAA Football` | 1 | 2 | 50.0% | -3.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@1h · BASELINE · NFL` | 5 | 10 | 50.0% | -2.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@30m · BASELINE · NBA` | 4 | 8 | 50.0% | -5.3% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@30m · BASELINE · NCAA Football` | 2 | 2 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@30m · BASELINE · NFL` | 2 | 3 | 33.3% | -5.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@5m · BASELINE · NBA` | 6 | 6 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@5m · BASELINE · NCAA Football` | 1 | 1 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@5m · BASELINE · NFL` | 5 | 7 | 28.6% | -3.5% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@5m · BASELINE · Other` | 1 | 2 | 50.0% | -30.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@6h · BASELINE · NBA` | 21 | 42 | 50.0% | -4.1% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@6h · BASELINE · NCAA Football` | 3 | 6 | 50.0% | -3.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_BUY_YES@6h · BASELINE · NFL` | 12 | 24 | 50.0% | -4.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE · NBA` | 19 | 38 | 79.0% | 14.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE · NCAA Football` | 1 | 2 | 100.0% | 29.4% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1d · BASELINE · NFL` | 11 | 22 | 81.8% | 22.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1h · BASELINE · NBA` | 14 | 28 | 78.6% | -5.1% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1h · BASELINE · NCAA Football` | 1 | 2 | 100.0% | 42.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@1h · BASELINE · NFL` | 5 | 10 | 80.0% | -2.1% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@30m · BASELINE · NBA` | 4 | 8 | 75.0% | 9.3% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@30m · BASELINE · NFL` | 1 | 2 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@5m · BASELINE · NFL` | 2 | 4 | 50.0% | -42.2% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@5m · BASELINE · Other` | 1 | 2 | 50.0% | -30.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@6h · BASELINE · NBA` | 21 | 42 | 78.6% | 14.4% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@6h · BASELINE · NCAA Football` | 3 | 6 | 66.7% | -4.5% | PROVISIONAL |
| `MARKET_BASELINE · MKT_FAVORITE@6h · BASELINE · NFL` | 12 | 24 | 83.3% | 24.5% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1d · BASELINE · NBA` | 19 | 38 | 21.1% | -39.7% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1d · BASELINE · NCAA Football` | 4 | 6 | 16.7% | -59.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1d · BASELINE · NFL` | 11 | 22 | 18.2% | -51.3% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1h · BASELINE · NBA` | 15 | 30 | 20.0% | 4.9% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1h · BASELINE · NCAA Football` | 1 | 2 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@1h · BASELINE · NFL` | 5 | 10 | 20.0% | -5.5% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@30m · BASELINE · NBA` | 5 | 9 | 33.3% | 5.8% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@30m · BASELINE · NCAA Football` | 2 | 4 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@30m · BASELINE · NFL` | 2 | 4 | 50.0% | 151.7% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@5m · BASELINE · NBA` | 6 | 12 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@5m · BASELINE · NCAA Football` | 1 | 2 | 0.0% | -100.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@5m · BASELINE · NFL` | 5 | 10 | 20.0% | 179.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@5m · BASELINE · Other` | 1 | 2 | 50.0% | -30.0% | PROVISIONAL |
| `MARKET_BASELINE · MKT_LONGSHOT@6h · BASELINE · NBA` | 21 | 42 | 21.4% | -39.5% | PROVISIONAL |

## 6. Demo trades — verified settlement vs recorded PnL

Recorded exits keep their realized PnL. Open trades whose market has a verified result are re-marked at hold-to-settlement. The last column shows what holding to settlement would have produced, so you can judge each exit rule.

| Trade | Ticker | Side | Ctr | Entry | Recorded status | Exit reason | Verified result | Recorded PnL | Hold-to-settlement PnL | Treatment |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 125 | 0.02 | closed | HARD_STOP | no | $-1.25 | $-2.50 | RECORDED_REALIZED |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 6 | 0.39 | closed | THESIS_INVALIDATED | yes | $+0.66 | $+3.66 | RECORDED_REALIZED |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 6 | 0.36 | executed | — | no | — | $-2.16 | VERIFIED_SETTLEMENT |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 10 | 0.25 | executed | — | no | — | $-2.50 | VERIFIED_SETTLEMENT |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 6 | 0.37 | executed | — | yes | — | $+3.78 | VERIFIED_SETTLEMENT |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 8 | 0.29 | executed | — | no | — | $-2.32 | VERIFIED_SETTLEMENT |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 7 | 0.35 | executed | — | yes | — | $+4.55 | VERIFIED_SETTLEMENT |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | 9 | 0.27 | executed | — | no | — | $-2.43 | VERIFIED_SETTLEMENT |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8 | 0.29 | executed | — | yes | — | $+5.68 | VERIFIED_SETTLEMENT |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 11 | 0.21 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 11 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 14 | 0.35 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 12 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 10 | 0.47 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 13 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | 20 | 0.24 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 14 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 40 | 0.25 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 15 | `KXNBAGAME-26DEC31MILATL-MIL` | yes | 17 | 0.28 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 16 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 10 | 0.50 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 17 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 40 | 0.25 | executed | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 18 | `KXNBAGAME-26DEC29MIADAL-DAL` | no | 5 | 0.45 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 19 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 5 | 0.47 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 20 | `KXNBAGAME-27JAN03MEMORL-MEM` | no | 4 | 0.55 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 21 | `KXNBAGAME-26DEC31ORLIND-IND` | no | 5 | 0.50 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 22 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 5 | 0.50 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 23 | `KXNBAGAME-26DEC31MIAOKC-MIA` | no | 4 | 0.52 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |
| 24 | `KXNBAGAME-26DEC28MINDEN-DEN` | yes | 13 | 0.19 | resting | — | pending | — | — | OPEN_EXPOSURE_UNRESOLVED |

## 7. Data quality and coverage — read before trusting any ROI

| Check | Result | Consequence |
|---|---|---|
| Committed price-snapshot CSV files used (scheduled collector) | 88 | denser pre-close ticks than the DB ingested; hashes in the JSON manifest |
| Model signal rows resolved to a verified market | 51 | the scoring universe |
| Duplicate (strategy, ticker, side) rows collapsed | 24 | counted once; raw n is shown beside n |
| Resolved signals with no validation-gate rows | 0 | gate-count breakdown is incomplete |
| Demo trades whose verified result exists but status was never updated | 7 | re-marked from the verified result; the trades table should be reconciled |
| Demo trades still open with no verified result | 15 | exposure, excluded from ROI |
| Resolved markets with any Kalshi tick (DB + CSV) | 154 of 4160 | market baseline is limited to these |
| Resolved markets with a tick at least 60 s before close | 154 of 4160 | only these can be entered pre-close |
| DB price ticks dated after the verified close | 10 of 857 | ignored; entry uses only ticks before close-H |
| `price_ticks.seconds_to_close` | inconsistent with `market_resolutions.close_time` | not used; time-to-close is recomputed from the verified close |

**Single biggest gap:** pre-close price history. Only 154 of 4160 verified resolutions have any Kalshi tick before close. Every horizon result above is limited by that count. Keeping the scheduled collector running is the highest-value data task for this report.

## 8. Reproduce this report

```bash
pip install -r requirements.txt
python -m savehumanity.signal_roi            # rebuild reports/ and history
python -m savehumanity.signal_roi --verify   # exit 1 if the committed JSON no longer matches the inputs
python -m pytest tests/test_signal_roi__bb4be05b.py -q
```

Same DB file → same `results SHA-256`. The full method, every rule, and the exact definitions are in `docs/SIGNAL_ROI_REPRODUCE.md`.
