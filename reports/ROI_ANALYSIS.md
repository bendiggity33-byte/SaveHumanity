# ROI ANALYSIS — Kalshi DEMO (reproducible)

_Generated 2026-12-29T06:16:56Z · method `SH-ROI-ANALYSIS-v1` sha256 `8115af9ef3e0bf9c…` · results sha256 `41725dc088bfa0c3…`_

> **DEMO / RESEARCH ONLY.** This command reads a SQLite snapshot and never places orders. Recorded closed-trade ROI, counterfactual signal replay, and model-implied EV are different quantities and are not added together.

## Bottom line

- **Recorded demo trades:** 2 closed/settled rows, net/recorded PnL $-0.59, ROI -12.19% on $4.84 cost. 22 other positions are open/resting/executed and are not counted as results.
- **Emitted BET signal replay:** 10 settled BET signals using the canonical 1-unit ladder; net PnL $+2.13, ROI 9.01%. This is counterfactual research, not a second account balance.
- **All settled signals, normalized:** 51 signals across 14 distinct games; net ROI -5.19% using one contract per signal. Use the ranking below as a diagnostic, not proof of edge.
- **Coverage:** 297 signals; 51 settled with a usable resolution; 120 synthetic/seed signals excluded.

## ROI in one minute

For one contract, `cost = entry price`, `payout = $1` if the selected side wins and `$0` otherwise. The report shows both gross and net results; net subtracts the assumed fee `fee_rate × price × (1 − price)` per contract. **ROI = (payout − cost − fees) / cost.** A losing trade therefore has ROI below −100% after fees.

The signal table ranks **one-contract net ROI** so a large position cannot look like a better signal. The emitted-BET summary separately uses the repository's canonical 1-unit ladder. `RANKED` requires at least 30 settled rows **and** 30 distinct linked games when game links exist; smaller or repeated-game groups remain `PROVISIONAL` even when their ROI is high.

## Reproduce this exact snapshot

```bash
python -m savehumanity.roi_analysis --db data/savehumanity.db --generated-at 2026-12-29T06:16:56Z --expect-db-sha256 dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c --history data/roi_analysis_history.jsonl
```

- Database: `data/savehumanity.db` · SHA-256 `dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c`
- Input row hashes: `{"demo_trades": "faf92cc75e8ab793de1c96d8df9a8755c5dd30d9139c95c762388f4f6a526b6a", "market_resolutions": "c6821c504d0b69f00dbf26b0da6c20c454c68f3622032d5f53bf5dc08aa1d3a1", "markets": "fb9cae762e6a75420d0d99539a7465e99f47d56274fad3e67cb22d30133f425b", "signals": "bcc1a188bb56937f5412269f994a11caf1f6ae227b890662132c8c81f8b79f8c", "validation_gates": "93d2dcef356c84ed10db6d51e74f7e8662d36052d6cb021712ab6884a7bbc8b7"}`
- Fee assumption: `0.07` · sources: `resolutions` · population: `all` · dedup: `ticker_side`
- The results hash excludes wall-clock time and output paths. To reproduce byte-for-byte, also pin `--generated-at` and the same DB/spec files.

## Best settled signals by ROI

Population: **all**; ranking basis: **one-contract net ROI after assumed fees**. A single winning signal is not a strategy. The complete audit list, including unresolved and duplicate-excluded rows, is in the CSV/JSON.

| Rank | Signal | Ticker | Side | Decision | Strategy | Gates | Entry | Result | Net PnL $ | Net ROI | Evidence |
|---:|---:|---|:---:|:---:|---|:---:|---:|:---:|---:|---:|---|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | $0.29 | WIN | $+0.70 | 239.86% | S1_kalshi_resolution |
| 2 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | $0.35 | WIN | $+0.63 | 181.16% | S1_kalshi_resolution |
| 3 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | $0.37 | WIN | $+0.61 | 165.86% | S1_kalshi_resolution |
| 4 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | $0.39 | WIN | $+0.59 | 152.14% | S1_kalshi_resolution |
| 5 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.58 | WIN | $+0.40 | 69.47% | S1_kalshi_resolution |
| 6 | 97 | `KXNBAGAME-26DEC27PORDET-DET` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.58 | WIN | $+0.40 | 69.47% | S1_kalshi_resolution |
| 7 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.59 | WIN | $+0.39 | 66.62% | S1_kalshi_resolution |
| 8 | 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | $0.62 | WIN | $+0.36 | 58.63% | S1_kalshi_resolution |
| 9 | 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.65 | WIN | $+0.33 | 51.40% | S1_kalshi_resolution |
| 10 | 95 | `KXNBAGAME-26DEC27INDDEN-DEN` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.66 | WIN | $+0.32 | 49.14% | S1_kalshi_resolution |
| 11 | 100 | `KXNBAGAME-26DEC27PHILAC-PHI` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.75 | WIN | $+0.24 | 31.58% | S1_kalshi_resolution |
| 12 | 104 | `KXNBAGAME-26DEC27MILORL-ORL` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.76 | WIN | $+0.23 | 29.90% | S1_kalshi_resolution |
| 13 | 86 | `KXNBAGAME-26DEC26MEMLAC-MEM` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.78 | WIN | $+0.21 | 26.67% | S1_kalshi_resolution |
| 14 | 107 | `KXNBAGAME-26DEC27OKCHOU-HOU` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.72 | LOSS | $-0.73 | -101.96% | S1_kalshi_resolution |
| 15 | 102 | `KXNBAGAME-26DEC27CHAMIA-MIA` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.67 | LOSS | $-0.69 | -102.31% | S1_kalshi_resolution |
| 16 | 89 | `KXNBAGAME-26DEC26CHAATL-ATL` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.64 | LOSS | $-0.66 | -102.52% | S1_kalshi_resolution |
| 17 | 83 | `KXNBAGAME-26DEC25OKCMIN-MIN` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.62 | LOSS | $-0.64 | -102.66% | S1_kalshi_resolution |
| 18 | 93 | `KXNBAGAME-26DEC26DETCHI-CHI` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.44 | LOSS | $-0.46 | -103.92% | S1_kalshi_resolution |
| 19 | 96 | `KXNBAGAME-26DEC27PORDET-POR` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | $0.44 | LOSS | $-0.46 | -103.92% | S1_kalshi_resolution |
| 20 | 90 | `KXNBAGAME-26DEC26TORORL-TOR` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.43 | LOSS | $-0.45 | -103.99% | S1_kalshi_resolution |
| 21 | 98 | `KXNBAGAME-26DEC27MEMLAL-MEM` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | $0.43 | LOSS | $-0.45 | -103.99% | S1_kalshi_resolution |
| 22 | 94 | `KXNBAGAME-26DEC27INDDEN-IND` | yes | REJECT | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | $0.37 | LOSS | $-0.39 | -104.41% | S1_kalshi_resolution |
| 23 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | $0.36 | LOSS | $-0.38 | -104.48% | S1_kalshi_resolution |
| 24 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | $0.29 | LOSS | $-0.30 | -104.97% | S1_kalshi_resolution |
| 25 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | BET | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | $0.27 | LOSS | $-0.28 | -105.11% | S1_kalshi_resolution |

## Strategy ranking — normalized signal replay

| Rank | strategy_id | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 51 | 14 | 49.0% | $-1.33 | -5.19% | $+2.12 | 0.11357907 |

## Emitted BET ladder by strategy

| Rank | strategy_id | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 10 | 10 | 40.0% | $+2.13 | 9.01% | $+7.45 | 0.82616836 |

## Performance by sport, market, execution timing, and gates

### League / sport (normalized signal replay)

| Rank | league | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `NBA` | PROVISIONAL | 51 | 14 | 49.0% | $-1.33 | -5.19% | $+2.12 | 0.11357907 |

### Category (normalized signal replay)

| Rank | category | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `NBA` | PROVISIONAL | 51 | 14 | 49.0% | $-1.33 | -5.19% | $+2.12 | 0.11357907 |

### Market / ticker (normalized signal replay)

| Rank | market | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `KXNBAGAME-26DEC27OKCHOU-OKC` | PROVISIONAL | 2 | 1 | 100.0% | $+1.38 | 234.05% | $+0.00 | — |
| 2 | `KXNBAGAME-26DEC27CHAMIA-CHA` | PROVISIONAL | 2 | 1 | 100.0% | $+1.32 | 202.98% | $+0.00 | — |
| 3 | `KXNBAGAME-26DEC26CHAATL-CHA` | PROVISIONAL | 2 | 1 | 100.0% | $+1.25 | 173.30% | $+0.00 | — |
| 4 | `KXNBAGAME-26DEC25OKCMIN-OKC` | PROVISIONAL | 1 | 1 | 100.0% | $+0.59 | 152.14% | $+0.00 | — |
| 5 | `KXNBAGAME-26DEC27PORDET-DET` | PROVISIONAL | 2 | 1 | 100.0% | $+0.80 | 68.04% | $+0.00 | — |
| 6 | `KXNBAGAME-26DEC26DETCHI-DET` | PROVISIONAL | 2 | 1 | 100.0% | $+0.79 | 66.62% | $+0.00 | — |
| 7 | `KXNBAGAME-26DEC26TORORL-ORL` | PROVISIONAL | 2 | 1 | 100.0% | $+0.78 | 65.23% | $+0.00 | — |
| 8 | `KXNBAGAME-26DEC26PHXDAL-DAL` | PROVISIONAL | 2 | 1 | 100.0% | $+0.72 | 57.38% | $+0.00 | — |
| 9 | `KXNBAGAME-26DEC27MEMLAL-LAL` | PROVISIONAL | 2 | 1 | 100.0% | $+0.72 | 57.38% | $+0.00 | — |
| 10 | `KXNBAGAME-26DEC27INDDEN-DEN` | PROVISIONAL | 2 | 1 | 100.0% | $+0.63 | 46.94% | $+0.00 | — |
| 11 | `KXNBAGAME-26DEC27PHILAC-PHI` | PROVISIONAL | 2 | 1 | 100.0% | $+0.47 | 31.58% | $+0.00 | — |
| 12 | `KXNBAGAME-26DEC27MILORL-ORL` | PROVISIONAL | 2 | 1 | 100.0% | $+0.46 | 30.74% | $+0.00 | — |
| 13 | `KXNBAGAME-26DEC26MEMLAC-MEM` | PROVISIONAL | 2 | 1 | 100.0% | $+0.44 | 28.26% | $+0.00 | — |
| 14 | `KXNBAGAME-26DEC27OKCHOU-HOU` | PROVISIONAL | 2 | 1 | 0.0% | $-1.47 | -101.96% | $+1.47 | — |
| 15 | `KXNBAGAME-26DEC27CHAMIA-MIA` | PROVISIONAL | 2 | 1 | 0.0% | $-1.41 | -102.17% | $+1.41 | — |

### UTC entry date (normalized signal replay)

| Rank | execution_date | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `2026-12-26` | PROVISIONAL | 51 | 14 | 49.0% | $-1.33 | -5.19% | $+2.12 | 0.11357907 |

### Gates passed (normalized signal replay)

| Rank | gates | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `9/10` | PROVISIONAL | 6 | 6 | 50.0% | $+1.25 | 74.98% | $+0.30 | 0.63970015 |
| 2 | `8/10` | PROVISIONAL | 12 | 10 | 50.0% | $+1.01 | 21.12% | $+1.07 | 0.67134226 |
| 3 | `6/10` | PROVISIONAL | 10 | 5 | 70.0% | $+0.45 | 7.12% | $+1.47 | 0.64259904 |
| 4 | `7/10` | PROVISIONAL | 22 | 13 | 40.9% | $-3.62 | -29.48% | $+4.09 | 0.21958971 |
| 5 | `10/10` | PROVISIONAL | 1 | 1 | 0.0% | $-0.43 | -104.13% | $+0.43 | — |

## Validation-gate threshold sweep

Each row reuses the same settled signals and one common signal-time median. `k>=n` requires at least n passed gates; the hard-gate variant additionally requires PROVENANCE and RISK_LIMITS. These are counterfactual normalized ROIs, not new trades; p-values use game-clustered ROI when game links exist.

| Config | n | Games | Status | Win rate | Net PnL $ | Net ROI | Stable | Bonferroni sig |
|---|---:|---:|:---:|---:|---:|---:|:---:|:---:|
| k>=0/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=1/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=2/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=3/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=4/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=5/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=6/10 | 51 | 14 | PROVISIONAL | 49.0% | $-1.33 | -5.19% | no | no |
| k>=7/10 | 41 | 14 | PROVISIONAL | 43.9% | $-1.78 | -9.29% | no | no |
| k>=8/10 | 19 | 12 | PROVISIONAL | 47.4% | $+1.84 | 26.73% | YES | no |
| k>=9/10 | 7 | 7 | PROVISIONAL | 42.9% | $+0.83 | 39.68% | no | no |
| k>=10/10 | 1 | 1 | PROVISIONAL | 0.0% | $-0.43 | -104.13% | no | no |
| k>=0/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=1/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=2/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=3/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=4/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=5/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=6/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=7/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=8/10 + PROVENANCE+RISK_LIMITS | 10 | 10 | PROVISIONAL | 40.0% | $+0.86 | 28.70% | no | no |
| k>=9/10 + PROVENANCE+RISK_LIMITS | 7 | 7 | PROVISIONAL | 42.9% | $+0.83 | 39.68% | no | no |
| k>=10/10 + PROVENANCE+RISK_LIMITS | 1 | 1 | PROVISIONAL | 0.0% | $-0.43 | -104.13% | no | no |

## Frozen gate-configuration grid

The existing 144-configuration grid is replayed with realized resolutions and the canonical ladder. Rows shown: 20 of 144. STABLE requires positive net PnL in both signal-time halves with at least three rows per half; it is only a diagnostic, not out-of-sample validation or a deployment approval. All configurations use one common median within this grid; Bonferroni significance is calculated across 144 tests.

| Rank | Config | n | Games | Status | Net PnL $ | Net ROI | Max DD $ | Stable | p (game-clustered) | Sig |
|---:|---|---:|---:|:---:|---:|---:|---:|:---:|:---:|:---:|
| 1 | `k9\|market-hard\|ev0.03\|disNone\|px0.1` | 6 | 6 | PROVISIONAL | $+4.05 | 28.36% | $+5.19 | no | 0.6337074 | no |
| 2 | `k9\|market-hard\|ev0.0\|disNone\|px0.1` | 6 | 6 | PROVISIONAL | $+4.05 | 28.36% | $+5.19 | no | 0.6337074 | no |
| 3 | `k9\|prov+risk\|ev0.03\|disNone\|px0.1` | 6 | 6 | PROVISIONAL | $+4.05 | 28.36% | $+5.19 | no | 0.6337074 | no |
| 4 | `k9\|prov+risk\|ev0.0\|disNone\|px0.1` | 6 | 6 | PROVISIONAL | $+4.05 | 28.36% | $+5.19 | no | 0.6337074 | no |
| 5 | `k5\|market-hard\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 6 | `k5\|market-hard\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 7 | `k5\|prov+risk\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 8 | `k5\|prov+risk\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 9 | `k6\|market-hard\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 10 | `k6\|market-hard\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 11 | `k6\|prov+risk\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 12 | `k6\|prov+risk\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 13 | `k7\|market-hard\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 14 | `k7\|market-hard\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 15 | `k7\|prov+risk\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 16 | `k7\|prov+risk\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 17 | `k8\|market-hard\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 18 | `k8\|market-hard\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 19 | `k8\|prov+risk\|ev0.03\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |
| 20 | `k8\|prov+risk\|ev0.0\|disNone\|px0.1` | 9 | 9 | PROVISIONAL | $+4.81 | 22.67% | $+7.45 | no | 0.65483389 | no |

## Actual DEMO trades and hold-to-settlement replay

These are separate views. Recorded ROI uses stored closed-trade PnL; the replay below assumes every listed position was held to a verified resolution and is not an account result.

| View | n | Entry cost $ | Net PnL $ | ROI | Status | p | Basis |
|---|---:|---:|---:|---:|:---:|---:|---|
| Recorded closed/settled | 2 | $4.84 | $-0.59 | -12.19% | PROVISIONAL | 0.82697174 | stored `trades.pnl_usd` |
| Counterfactual hold-to-settlement | 9 | $21.24 | $+4.70 | 22.11% | PROVISIONAL | 0.65945795 | assumed fees; not recorded exits |

Open/resting/executed positions: 22; entry cost $79.22 (not current mark-to-market exposure). Synthetic exclusions: 0; closed rows lacking valid recorded PnL: 0.

## Recorded demo-trade detail

Recorded PnL is read from `trades.pnl_usd`; this report does not recompute or double-subtract its fees. The optional hold-to-settlement table below is counterfactual and is never substituted for a recorded exit.

| Trade | Ticker | Strategy | Status | Contracts @ entry | Recorded PnL $ | Recorded ROI | Hold-to-settlement net $ |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | closed | 125 @ $0.02 | $-1.25 | -50.00% | $-2.67 |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | closed | 6 @ $0.39 | $+0.66 | 28.21% | $+3.56 |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 6 @ $0.36 | — | — | $-2.26 |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 10 @ $0.25 | — | — | $-2.63 |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 6 @ $0.37 | — | — | $+3.68 |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 8 @ $0.29 | — | — | $-2.44 |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 7 @ $0.35 | — | — | $+4.44 |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 9 @ $0.27 | — | — | $-2.55 |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 8 @ $0.29 | — | — | $+5.56 |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | executed | 11 @ $0.21 | — | — | unresolved |
| 11 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 14 @ $0.35 | — | — | unresolved |
| 12 | `KXNBAGAME-26DEC29MIADAL-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 10 @ $0.47 | — | — | unresolved |
| 13 | `KXNBAGAME-26DEC29PHISAC-SAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 20 @ $0.24 | — | — | unresolved |
| 14 | `KXNBAGAME-26DEC29LACIND-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 40 @ $0.25 | — | — | unresolved |
| 15 | `KXNBAGAME-26DEC31MILATL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 17 @ $0.28 | — | — | unresolved |
| 16 | `KXNBAGAME-26DEC31ORLIND-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 10 @ $0.50 | — | — | unresolved |
| 17 | `KXNBAGAME-26DEC31LACCLE-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | executed | 40 @ $0.25 | — | — | unresolved |
| 18 | `KXNBAGAME-26DEC29MIADAL-DAL` | `SH-9531E0EA-integrated-cycle-v1` | resting | 5 @ $0.45 | — | — | unresolved |
| 19 | `KXNBAGAME-26DEC29MIADAL-MIA` | `SH-9531E0EA-integrated-cycle-v1` | resting | 5 @ $0.47 | — | — | unresolved |
| 20 | `KXNBAGAME-27JAN03MEMORL-MEM` | `SH-9531E0EA-integrated-cycle-v1` | resting | 4 @ $0.55 | — | — | unresolved |
| 21 | `KXNBAGAME-26DEC31ORLIND-IND` | `SH-9531E0EA-integrated-cycle-v1` | resting | 5 @ $0.50 | — | — | unresolved |
| 22 | `KXNBAGAME-26DEC31ORLIND-ORL` | `SH-9531E0EA-integrated-cycle-v1` | resting | 5 @ $0.50 | — | — | unresolved |
| 23 | `KXNBAGAME-26DEC31MIAOKC-MIA` | `SH-9531E0EA-integrated-cycle-v1` | resting | 4 @ $0.52 | — | — | unresolved |
| 24 | `KXNBAGAME-26DEC28MINDEN-DEN` | `SH-9531E0EA-integrated-cycle-v1` | resting | 13 @ $0.19 | — | — | unresolved |

## Audit notes and limitations

- Only 14 distinct settled games; grouped rankings are provisional, not evidence of a durable edge.
- 212 repeat ticker/side emissions are retained in audit and aggregate replay but excluded from the best-signal table by --dedup ticker_side.
- 22 demo trades remain open/resting/executed and are excluded from recorded ROI; open_exposure_usd is entry cost, not current mark-to-market exposure.
- Recorded closed-trade sample is below the ranked threshold; do not promote strategies from it.
- Fee rate is an assumption (0.07 * price * (1-price) per contract by default), not a verified live fee receipt.
- Signals can repeat across cycles and both legs of a game. Distinct-game counts are shown because signal-level n can overstate independent evidence.
- A t-test or Bonferroni flag does not make a small, repeatedly sampled backtest out-of-sample. New frozen signals and live DEMO settlements remain the decisive test.
- Optional finals fallback, when enabled, is identified per row by `settlement_source`; the default uses exchange resolutions only.

_Full machine-readable results: `data/roi_analysis.json`. Full signal audit/ranking: `data/roi_signal_ranking.csv`. Optional immutable run history: `data/roi_analysis_history.jsonl`._
