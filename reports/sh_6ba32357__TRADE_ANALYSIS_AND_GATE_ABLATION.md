# Trade Analysis, 10-Gate Ablation & 9-of-10 Parlay Study (`sh_6ba32357`)

- **Generated (UTC):** `2026-12-28T05:31:20.902879+00:00`
- **Branch / Claim:** `arena/6ba32357-savehumanity` / [#208](https://github.com/bendiggity33-byte/SaveHumanity/issues/208)
- **Data source:** Read-only `data/savehumanity.db`.

## 1. Signal Funnel & 75% Validation Gate Threshold

- **Total signals evaluated:** 193
- **Eligible at ≥75% gate pass rate:** 49
- **Eligible at strict 100% gate pass rate:** 1
- **Recorded decisions:** `{"REJECT": 181, "BET": 12}`
- **Mean EV per contract:** -0.0538
- **Gates-passed histogram:** `{"5": 8, "6": 62, "7": 74, "8": 41, "9": 7, "10": 1}`
- **1-unit sizing distribution:** `{"0.0": 134, "0.25": 41, "2.0": 6, "4.0": 6, "5.0": 6}`

## 2. Single-Gate Ablation (Bottleneck Ranking)

| Dropped Gate | Times Failed | Eligible ≥75% Without Gate | Delta vs Baseline |
|---|---:|---:|---:|
| `RISK_LIMITS` | 151 | 118 | +69 |
| `EDGE_EV` | 134 | 109 | +60 |
| `LIQUIDITY` | 102 | 82 | +33 |
| `PROVENANCE` | 104 | 79 | +30 |
| `AGREEMENT` | 63 | 66 | +17 |
| `EDGE_VS_MARKET` | 22 | 57 | +8 |
| `FRESHNESS` | 23 | 54 | +5 |
| `CONCENTRATION` | 0 | 49 | +0 |
| `EVENT_INTEGRITY` | 0 | 49 | +0 |
| `INJURY_RISK` | 0 | 49 | +0 |
| `LUCK_BAND` | 0 | 49 | +0 |
| `SAMPLE_MC` | 0 | 49 | +0 |

## 3. Every Demo Trade Reasoning Table

| ID | Ticker | Side | Category | Strategy | Status | Contracts | Price (USD) | Units | EV | Gates | Failed Gates |
|---:|---|---|---|---|---|---:|---:|---:|---:|---|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | closed | 125 | 0.02 | 0.25 | 0.2394 | 9/10 | AGREEMENT |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | closed | 6 | 0.39 | 0.25 | 0.0784 | 9/10 | AGREEMENT |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 6 | 0.36 | 0.25 | 0.0893 | 8/10 | AGREEMENT, LIQUIDITY |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 10 | 0.25 | 0.25 | 0.1382 | 9/10 | AGREEMENT |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 6 | 0.37 | 0.25 | 0.0572 | 9/10 | AGREEMENT |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 8 | 0.29 | 0.25 | 0.0776 | 9/10 | AGREEMENT |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 7 | 0.35 | 0.25 | 0.0631 | 9/10 | AGREEMENT |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 9 | 0.27 | 0.25 | 0.0465 | 8/10 | AGREEMENT, LIQUIDITY |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 8 | 0.29 | 0.25 | 0.1197 | 8/10 | AGREEMENT, LIQUIDITY |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | NBA | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | resting | 11 | 0.21 | 0.25 | 0.1020 | 9/10 | AGREEMENT |

## 4. Daily 9-of-10 Player Props Parlay Screen (Naive vs Correlation-Adjusted)

- **Players clearing ≥9/10 last games in DB snapshot:** 0

_No ≥2 players with `last10_over_counts >= 9` found in this DB snapshot._

## 5. Flagged for Review / Limitations

- Correlation multiplier (`rho=0.12`) is a deterministic placeholder prior until `player_game_stats` is populated with game-by-game box scores for empirical covariance estimation.
- Demo trades in `data/savehumanity.db` have not yet been settled (`settlements` table has 0 rows), so realized ROI cannot yet be computed from this snapshot.
- Zero new live or demo POST orders were placed by this script.
