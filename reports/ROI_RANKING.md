# ROI Ranking — which signals made money?

_Generated 2026-12-29T06:18:37Z by `python -m savehumanity.roi_ranking` (module `savehumanity/roi_ranking.py`, spec `ROI-RANKING-v1` sha256 `ca4e2ee32c36708a…`)._

- Inputs: canonical DB sha256 `dd56cf124df0bd12…`, finals DB sha256 `4627bd75b8dfa680…`
- Result sha256 `973611eb2bfd8d404d64f7ebff1b821e8c3b2c0d47dfc5e919a533432897ad33` — verify with `python -m savehumanity.roi_ranking --check`
- Code: git `8d8f4d2` · Python 3.11.2

> **Analysis only — nothing here places, changes or closes an order.** ROI is return per dollar risked, net of an **assumed** fee (7% × p × (1−p) per contract). Demo-money data; verified outcomes only.

## Bottom line

- **177 real (non-seed) signals**, of which **51 settled** on verified outcomes across **14 games**. 120 synthetic seed fixtures are excluded.
- **Pooled ROI of every settled signal: -5.2%** (95% game-cluster bootstrap CI [-5.7%, -4.7%], p = 0.595). Verdict: **PROVISIONAL**.
- **Gate check:** BET signals ROI +28.7% (n=10 settled, CI [-68.8%, +117.6%]) vs REJECT -9.7% (n=41, CI [-23.4%, +2.1%]). The gates separate winners from losers only if BET ROI clearly exceeds REJECT ROI. The BET sample is too small to show that yet.
- **Structure:** signals come in matched pairs. In 13 of 13 fully settled two-leg games exactly one leg won. Buying both legs cost $1.023 on average against a $1.00 payout. In 0 of those games the leg prices plus fees fell below $1, the only way the pair could lock a profit. Per-game P&L is therefore set almost entirely by entry prices, not by which side won (see §2).
- Sensitivity: keeping one signal per ticker (27 signals) gives ROI -5.5%, CI [-6.3%, -4.9%].
- Groups that meet the ranking minimum (≥30 settled signals and ≥30 games): **0** — none, so nothing can be promoted or retired on this evidence.
- Best provisional group, for orientation only: `ev_band` → **EV>=0.10** ROI +75.1% on 5 settled signals (3 games), verdict PROVISIONAL.

## How ROI is measured (plain English)

1. Each signal is treated as **one contract bought at its recorded price** on the signal's side. Stake is $price per contract, so every signal is scored the same way regardless of the 1-unit ladder.
2. A winning contract pays $1; a losing one pays $0. Fee assumed: `0.07 × p × (1−p)`.
3. **ROI = total net profit ÷ total dollars risked** for a group of signals. +10% means $10 back on every $100 risked.
4. A signal's outcome comes only from Kalshi's own resolution or a verified final score, never a guess. Signals whose evidence arrives before the signal itself are excluded (look-ahead guard).
5. The **95% CI** resamples **games**, not signals, because signals on one game move together.
6. A group is **RANKED** only with ≥30 settled signals and ≥30 games; otherwise **PROVISIONAL** and listed below every RANKED group.
7. Because many groups are tested, each p-value is also Bonferroni-corrected across all groups.

> ROI on a 2¢ contract that wins is enormous (about +4893.1%). Always read ROI together with the settled count, the game count and the CI, not on its own.

## 1. Leaderboard — every group with settled signals, best ROI first

| # | Family | Group | Status | Settled | Games | Win % | Avg price | ROI | 95% CI | p | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---:|---|
| 1 | `ev_band` | EV>=0.10 | PROVISIONAL | 5 | 3 | 40.0% | $0.22 | +75.1% | [-106.9%, +234.1%] | 0.735 | PROVISIONAL |
| 2 | `strategy_x_gates` | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 9/10 | PROVISIONAL | 6 | 6 | 50.0% | $0.28 | +75.0% | [-45.5%, +165.7%] | 0.640 | PROVISIONAL |
| 3 | `price_band` | price>=0.75 | PROVISIONAL | 6 | 3 | 100.0% | $0.76 | +30.2% | [+28.3%, +31.6%] | 0.000 | PROVISIONAL |
| 4 | `decision` | BET | PROVISIONAL | 10 | 10 | 40.0% | $0.30 | +28.7% | [-68.8%, +117.6%] | 0.826 | PROVISIONAL |
| 5 | `strategy_x_gates` | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 8/10 | PROVISIONAL | 12 | 10 | 50.0% | $0.40 | +21.1% | [-42.1%, +89.4%] | 0.688 | PROVISIONAL |
| 6 | `ev_band` | 0<=EV<0.03 | PROVISIONAL | 3 | 2 | 66.7% | $0.54 | +21.1% | [-104.0%, +66.6%] | 0.879 | PROVISIONAL |
| 7 | `ev_band` | 0.03<=EV<0.10 | PROVISIONAL | 12 | 7 | 41.7% | $0.34 | +18.0% | [-80.9%, +130.7%] | 0.739 | PROVISIONAL |
| 8 | `disagreement_band` | 0.08<=dis<0.15 | PROVISIONAL | 5 | 2 | 60.0% | $0.52 | +11.7% | [-4.8%, +69.5%] | 0.971 | PROVISIONAL |
| 9 | `strategy_x_gates` | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 6/10 | PROVISIONAL | 10 | 5 | 70.0% | $0.64 | +7.1% | [-55.2%, +52.3%] | 0.767 | PROVISIONAL |
| 10 | `price_band` | 0.5<=price<0.75 | PROVISIONAL | 19 | 10 | 63.2% | $0.64 | -3.5% | [-54.6%, +42.9%] | 0.982 | PROVISIONAL |
| 11 | `disagreement_band` | 0.03<=dis<0.08 | PROVISIONAL | 6 | 3 | 50.0% | $0.50 | -4.0% | [-104.2%, +68.0%] | 0.645 | PROVISIONAL |
| 12 | `disagreement_band` | dis>=0.15 | PROVISIONAL | 31 | 9 | 48.4% | $0.49 | -5.0% | [-5.7%, -4.5%] | 0.987 | PROVISIONAL |
| 13 | `market_series` | KXNBAGAME | PROVISIONAL | 51 | 14 | 49.0% | $0.50 | -5.2% | [-5.8%, -4.8%] | 0.595 | PROVISIONAL |
| 14 | `strategy` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | PROVISIONAL | 51 | 14 | 49.0% | $0.50 | -5.2% | [-5.8%, -4.7%] | 0.595 | PROVISIONAL |
| 15 | `overall` | all settled non-seed signals | PROVISIONAL | 51 | 14 | 49.0% | $0.50 | -5.2% | [-5.7%, -4.7%] | 0.595 | PROVISIONAL |
| 16 | `decision` | REJECT | PROVISIONAL | 41 | 13 | 51.2% | $0.55 | -9.7% | [-23.4%, +2.1%] | 0.411 | PROVISIONAL |
| 17 | `disagreement_band` | disagreement<0.03 | PROVISIONAL | 9 | 3 | 44.4% | $0.51 | -16.2% | [-103.9%, +16.1%] | 0.243 | PROVISIONAL |
| 18 | `ev_band` | EV<0 | PROVISIONAL | 31 | 13 | 51.6% | $0.60 | -17.2% | [-48.8%, +12.2%] | 0.083 | PROVISIONAL |
| 19 | `price_band` | 0.25<=price<0.5 | PROVISIONAL | 25 | 13 | 28.0% | $0.35 | -25.4% | [-83.6%, +53.0%] | 0.476 | PROVISIONAL |
| 20 | `strategy_x_gates` | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 7/10 | PROVISIONAL | 22 | 13 | 40.9% | $0.56 | -29.5% | [-71.1%, +4.4%] | 0.090 | PROVISIONAL |
| 21 | `strategy_x_gates` | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 10/10 | PROVISIONAL | 1 | 1 | 0.0% | $0.41 | -104.1% | — | — | PROVISIONAL |
| 22 | `price_band` | price<0.25 | PROVISIONAL | 1 | 1 | 0.0% | $0.02 | -106.9% | — | — | PROVISIONAL |

Groups overlap across families (one signal can sit in several groups), so the table is for comparison, not an additive total.

## 2. Signal structure — matched legs (read before the ranking)

Each game has one row per distinct ticker (its earliest signal). 100 signals are repeats of a ticker already emitted in an earlier cycle; they inflate the raw signal count but not the number of legs.

| Game | Legs | Signals | Settled legs | Winning legs | Σ leg prices | Fees | Net if one contract per leg |
|---|---:|---:|---:|---:|---:|---:|---:|
| `MK-KXNBAGAME-26DEC25OKCMIN` | 2 | 2 | 2 | 1 | $1.01 | $0.033 | -$0.04 |
| `MK-KXNBAGAME-26DEC25PHILAL` | 1 | 1 | 1 | 0 | $0.02 | $0.001 | -$0.02 |
| `MK-KXNBAGAME-26DEC26CHAATL` | 2 | 4 | 2 | 1 | $1.01 | $0.032 | -$0.04 |
| `MK-KXNBAGAME-26DEC26DETCHI` | 2 | 4 | 2 | 1 | $1.02 | $0.034 | -$0.05 |
| `MK-KXNBAGAME-26DEC26MEMLAC` | 2 | 4 | 2 | 1 | $1.03 | $0.025 | -$0.06 |
| `MK-KXNBAGAME-26DEC26PHXDAL` | 2 | 4 | 2 | 1 | $1.01 | $0.032 | -$0.04 |
| `MK-KXNBAGAME-26DEC26TORORL` | 2 | 4 | 2 | 1 | $1.02 | $0.034 | -$0.05 |
| `MK-KXNBAGAME-26DEC27CHAMIA` | 2 | 4 | 2 | 1 | $1.02 | $0.031 | -$0.05 |
| `MK-KXNBAGAME-26DEC27INDDEN` | 2 | 4 | 2 | 1 | $1.03 | $0.032 | -$0.06 |
| `MK-KXNBAGAME-26DEC27MEMLAL` | 2 | 4 | 2 | 1 | $1.05 | $0.034 | -$0.08 |
| `MK-KXNBAGAME-26DEC27MILORL` | 2 | 4 | 2 | 1 | $1.03 | $0.027 | -$0.06 |
| `MK-KXNBAGAME-26DEC27OKCHOU` | 2 | 4 | 2 | 1 | $1.01 | $0.029 | -$0.04 |
| `MK-KXNBAGAME-26DEC27PHILAC` | 2 | 4 | 2 | 1 | $1.04 | $0.028 | -$0.07 |
| `MK-KXNBAGAME-26DEC27PORDET` | 2 | 4 | 2 | 1 | $1.02 | $0.034 | -$0.05 |

25 further games have signals but no settled leg yet and are left out of this table.

A two-leg game with one winner pays $1 for the whole pair. If the leg prices plus fees add up to more than $1, the pair loses money whichever side wins. That is the overround, not a model edge.

## 3. Family tables

### `strategy` — one group per strategy id (v1 and v2 kept separate)

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | PROVISIONAL | 51 / 89 | 14 | -5.2% | [-5.8%, -4.7%] | 0.595 | PROVISIONAL |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 | NO_SETTLED | 0 / 88 | 0 | — | — | — | NO_SETTLED |

### `decision` — BET (gates passed) vs REJECT (gate failed)

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | BET | PROVISIONAL | 10 / 21 | 10 | +28.7% | [-68.8%, +117.6%] | 0.826 | PROVISIONAL |
| 2 | REJECT | PROVISIONAL | 41 / 156 | 13 | -9.7% | [-23.4%, +2.1%] | 0.411 | PROVISIONAL |

### `strategy_x_gates` — strategy id and the number of the 10 gates passed, shown as k/10 (gates_label = '{gates_passed}/{gates_total}')

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 9/10 | PROVISIONAL | 6 / 7 | 6 | +75.0% | [-45.5%, +165.7%] | 0.640 | PROVISIONAL |
| 2 | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 8/10 | PROVISIONAL | 12 / 16 | 10 | +21.1% | [-42.1%, +89.4%] | 0.688 | PROVISIONAL |
| 3 | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 6/10 | PROVISIONAL | 10 / 21 | 5 | +7.1% | [-55.2%, +52.3%] | 0.767 | PROVISIONAL |
| 4 | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 7/10 | PROVISIONAL | 22 / 44 | 13 | -29.5% | [-71.1%, +4.4%] | 0.090 | PROVISIONAL |
| 5 | SH-STRAT-005-market-slate-neutral-fullgame-v1 · 10/10 | PROVISIONAL | 1 / 1 | 1 | -104.1% | — | — | PROVISIONAL |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 10/10 | NO_SETTLED | 0 / 2 | 0 | — | — | — | NO_SETTLED |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 5/10 | NO_SETTLED | 0 / 10 | 0 | — | — | — | NO_SETTLED |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 6/10 | NO_SETTLED | 0 / 29 | 0 | — | — | — | NO_SETTLED |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 7/10 | NO_SETTLED | 0 / 30 | 0 | — | — | — | NO_SETTLED |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 8/10 | NO_SETTLED | 0 / 15 | 0 | — | — | — | NO_SETTLED |
| — | SH-STRAT-005-market-slate-neutral-fullgame-v2 · 9/10 | NO_SETTLED | 0 / 2 | 0 | — | — | — | NO_SETTLED |

### `market_series` — ticker prefix before the first '-' (e.g. KXNBAGAME, KXNFL, KXNCAAM)

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | KXNBAGAME | PROVISIONAL | 51 / 177 | 14 | -5.2% | [-5.8%, -4.8%] | 0.595 | PROVISIONAL |

### `ev_band` — model EV per contract after fees

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | EV>=0.10 | PROVISIONAL | 5 / 9 | 3 | +75.1% | [-106.9%, +234.1%] | 0.735 | PROVISIONAL |
| 2 | 0<=EV<0.03 | PROVISIONAL | 3 / 15 | 2 | +21.1% | [-104.0%, +66.6%] | 0.879 | PROVISIONAL |
| 3 | 0.03<=EV<0.10 | PROVISIONAL | 12 / 25 | 7 | +18.0% | [-80.9%, +130.7%] | 0.739 | PROVISIONAL |
| 4 | EV<0 | PROVISIONAL | 31 / 128 | 13 | -17.2% | [-48.8%, +12.2%] | 0.083 | PROVISIONAL |

### `price_band` — executable entry price (ask) of the signal side

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | price>=0.75 | PROVISIONAL | 6 / 21 | 3 | +30.2% | [+28.3%, +31.6%] | 0.000 | PROVISIONAL |
| 2 | 0.5<=price<0.75 | PROVISIONAL | 19 / 80 | 10 | -3.5% | [-54.6%, +42.9%] | 0.982 | PROVISIONAL |
| 3 | 0.25<=price<0.5 | PROVISIONAL | 25 / 68 | 13 | -25.4% | [-83.6%, +53.0%] | 0.476 | PROVISIONAL |
| 4 | price<0.25 | PROVISIONAL | 1 / 8 | 1 | -106.9% | — | — | PROVISIONAL |

### `disagreement_band` — absolute gap between the two model estimators (lower = more agreement)

| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |
|---:|---|---|---:|---:|---:|---|---:|---|
| 1 | 0.08<=dis<0.15 | PROVISIONAL | 5 / 15 | 2 | +11.7% | [-4.8%, +69.5%] | 0.971 | PROVISIONAL |
| 2 | 0.03<=dis<0.08 | PROVISIONAL | 6 / 54 | 3 | -4.0% | [-104.2%, +68.0%] | 0.645 | PROVISIONAL |
| 3 | dis>=0.15 | PROVISIONAL | 31 / 37 | 9 | -5.0% | [-5.7%, -4.5%] | 0.987 | PROVISIONAL |
| 4 | disagreement<0.03 | PROVISIONAL | 9 / 71 | 3 | -16.2% | [-103.9%, +16.1%] | 0.243 | PROVISIONAL |

## 4. Best and worst individual settled signals

Out of 51 settled signals, ranked by their own ROI. Cheap contracts dominate the extremes.

**Best 10**

| Signal | Time (UTC) | Ticker | Strategy | Decision | Price | Model p | EV/ct | Disagree | Won | Net/ct | ROI | Settled via |
|---:|---|---|---|---|---:|---:|---:|---:|---|---:|---:|---|
| 106 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.29 | 0.424 | +$0.12 | 0.288 | yes | +$0.70 | +239.9% | S1_kalshi_resolution |
| 153 | 2026-12-26T08:07:57Z | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.30 | 0.409 | +$0.09 | 0.238 | yes | +$0.69 | +228.4% | S1_kalshi_resolution |
| 156 | 2026-12-26T08:07:57Z | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.30 | 0.424 | +$0.11 | 0.288 | yes | +$0.69 | +228.4% | S1_kalshi_resolution |
| 103 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.35 | 0.429 | +$0.06 | 0.198 | yes | +$0.63 | +181.2% | S1_kalshi_resolution |
| 138 | 2026-12-26T08:07:56Z | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.35 | 0.434 | +$0.07 | 0.187 | yes | +$0.63 | +181.2% | S1_kalshi_resolution |
| 88 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.37 | 0.444 | +$0.06 | 0.167 | yes | +$0.61 | +165.9% | S1_kalshi_resolution |
| 82 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.39 | 0.485 | +$0.08 | 0.210 | yes | +$0.59 | +152.1% | S1_kalshi_resolution |
| 92 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.58 | 0.606 | +$0.01 | 0.092 | yes | +$0.40 | +69.5% | S1_kalshi_resolution |
| 97 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.58 | 0.579 | -$0.02 | 0.038 | yes | +$0.40 | +69.5% | S1_kalshi_resolution |
| 91 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.59 | 0.522 | -$0.09 | 0.097 | yes | +$0.39 | +66.6% | S1_kalshi_resolution |

**Worst 10**

| Signal | Time (UTC) | Ticker | Strategy | Decision | Price | Model p | EV/ct | Disagree | Won | Net/ct | ROI | Settled via |
|---:|---|---|---|---|---:|---:|---:|---:|---|---:|---:|---|
| 81 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.02 | 0.261 | +$0.24 | 0.521 | no | -$0.02 | -106.9% | S1_kalshi_resolution |
| 137 | 2026-12-26T08:07:56Z | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.25 | 0.411 | +$0.15 | 0.343 | no | -$0.26 | -105.2% | S1_kalshi_resolution |
| 87 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.25 | 0.401 | +$0.14 | 0.363 | no | -$0.26 | -105.2% | S1_kalshi_resolution |
| 155 | 2026-12-26T08:07:57Z | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.27 | 0.335 | +$0.05 | 0.171 | no | -$0.28 | -105.1% | S1_kalshi_resolution |
| 105 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.27 | 0.330 | +$0.05 | 0.180 | no | -$0.28 | -105.1% | S1_kalshi_resolution |
| 151 | 2026-12-26T08:07:57Z | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.29 | 0.382 | +$0.08 | 0.264 | no | -$0.30 | -105.0% | S1_kalshi_resolution |
| 101 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.29 | 0.382 | +$0.08 | 0.264 | no | -$0.30 | -105.0% | S1_kalshi_resolution |
| 144 | 2026-12-26T08:07:56Z | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.33 | 0.335 | -$0.01 | 0.030 | no | -$0.35 | -104.7% | S1_kalshi_resolution |
| 84 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | BET | $0.36 | 0.465 | +$0.09 | 0.231 | no | -$0.38 | -104.5% | S1_kalshi_resolution |
| 94 | 2026-12-26T00:45:21Z | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | REJECT | $0.37 | 0.345 | -$0.04 | 0.010 | no | -$0.39 | -104.4% | S1_kalshi_resolution |

## 5. Coverage — why most signals are not scored

| Settlement status | Signals |
|---|---:|
| `seed_excluded` | 120 |
| `settled` | 51 |
| `unresolved_no_evidence` | 126 |

- BET decisions: 21 total, 10 settled.
- Settled by source (first match wins): `S1_kalshi_resolution` 51.
- Settlement sources: S1 Kalshi `market_resolutions`, S3 main-DB verified final, S2 ESPN final from `data/savehumanity.sqlite3` (sha256 recorded). Rules are the frozen SH-5B82E809-SETTLEMENT-REPLAY-v2 rules.

## 6. Relationships and calibration (settled signals)

| Relationship | n | Pearson r | How to read it |
|---|---:|---:|---|
| `ev_per_contract_vs_net_per_contract` | 51 | 0.205 | Positive = signals with higher model EV earned more. |
| `model_edge_vs_net_per_contract` | 51 | 0.206 | Positive = a bigger model-vs-price gap earned more. |
| `disagreement_vs_net_per_contract` | 51 | 0.005 | Negative = more disagreement between the two estimators earned less. |
| `price_vs_win` | 51 | 0.381 | Positive = higher-priced (favourite) contracts won more often. A calibrated market has win rate ≈ price. |
| `model_prob_vs_win` | 51 | 0.548 | Positive = higher model probability was followed by more wins. |

Brier score (lower is better): model 0.2048 vs market 0.2138 on n=51. Calibration buckets at this sample size are dominated by a few games; do not read them as evidence yet.

## 7. Actual Kalshi demo fills (reported, not part of the ranking)

24 demo trades recorded. Only closed/settled trades with a recorded P&L count toward ROI, and the table below comes from `savehumanity/leaderboard.py`.

| Strategy | Status | Trades | Settled | Resting | P&L $ | ROI | Win % | Resting exposure $ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 10 | 2 | 8 | -$0.59 | -12.2% | 50.0% | $18.71 |
| `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 7 | 0 | 7 | — | — | — | $16.35 |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 7 | 0 | 7 | — | — | — | $44.16 |

## 8. Reproduce this report

```bash
pip install -r requirements.txt
python -m pytest tests/test_roi_ranking.py -q      # unit + reproducibility tests
python -m savehumanity.roi_ranking                  # regenerate report, JSON and CSV
python -m savehumanity.roi_ranking --check          # 0 = identical result, 3 = DB changed since this run
```

| Output | File |
|---|---|
| This report | `reports/ROI_RANKING.md` |
| Machine-readable result (incl. `result_sha256`) | `data/roi_ranking/roi_ranking.json` |
| One row per signal (all fields used) | `data/roi_ranking/roi_signals.csv` |
| Frozen parameters + sha256 sidecar | `strategies_prereg/ROI-RANKING-v1.json` |
| Walk-through for a new reader | `docs/ROI_RANKING.md` |

## 9. Data-quality flags and limitations

- 120 seed fixture signals excluded from every family (never pooled).
- 126 non-seed signals have no verified settlement evidence yet and carry no ROI.
- Settled games are below the ranking minimum: no group can be RANKED yet.
- The CI is narrow because each complete two-leg game's P&L is almost fixed by its entry prices (one leg always pays $1). It measures the cost structure of the pairs, not the precision of a model edge.
- 100 signals repeat a ticker already emitted; they count in the raw n but not in the leg count. The first-signal-per-ticker sensitivity removes them.
- Every signal's side is 'yes'; the side that is actually held is encoded in the ticker (home or away leg), so the leg identity comes from the ticker, not the side field.
- Fee is an ASSUMED 7% x p x (1-p) per contract (ROI-RANKING-v1 fee_rate); the Kalshi fee schedule was not re-verified in this run.
- Settled sample is small and clustered on few games. Treat every ROI here as a hypothesis, not an edge.
- Historical signals were scored with the gate state recorded at the time. Gates were not re-run on new data.
- Every number is verifiable from the DB hash above; a changed DB is reported as STALE by `--check`.
