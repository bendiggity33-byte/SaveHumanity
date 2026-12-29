# Incident #182, Order Status & Settlement Reconciliation Audit (`arena/05e83428`, #266)

- **Generated at (UTC):** `2026-12-28T06:55:27.605070+00:00`

## 1. DB Trade Status & Realized vs Counterfactual PnL

- **Total DB Trades (`savehumanity.db`):** `10` (`{'closed': 2, 'resting': 8}`)
- **Realized PnL (2 Closed/Exited Trades):** `-$0.59`
- **8 Still-Resting DB Trades Counterfactual (Matched to Kalshi Finalized Outcomes):** `+$4.60`

| ID | Ticker | DB Status | Side | Contracts | Entry | DB PnL | Kalshi Result | Counterfactual PnL |
|---:|---|---|---|---:|---:|---:|---|---:|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | `closed` | YES | 125 | $0.02 | -$1.25 | `no` | -$2.50 |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `closed` | YES | 6 | $0.39 | +$0.66 | `yes` | +$3.66 |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `resting` | YES | 6 | $0.36 | — | `no` | -$2.16 |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `resting` | YES | 10 | $0.25 | — | `no` | -$2.50 |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | `resting` | YES | 6 | $0.37 | — | `yes` | +$3.78 |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | `resting` | YES | 8 | $0.29 | — | `no` | -$2.32 |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `resting` | YES | 7 | $0.35 | — | `yes` | +$4.55 |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | `resting` | YES | 9 | $0.27 | — | `no` | -$2.43 |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `resting` | YES | 8 | $0.29 | — | `yes` | +$5.68 |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `resting` | YES | 11 | $0.21 | — | `—` | — |

## 2. Live Kalshi DEMO Exchange Reconciliation (`reconcile_demo_orders`)

- **DEMO Account Balance:** `+$31907.68` · **Portfolio Value:** `+$2040.23` · **Open Positions:** `102`
- **Exchange Orders:** `resting=5`, `executed=100`, `canceled=25`, `fills=200`
- **Unrecorded `sh-*` Orders on Exchange:** `9` (`data/reconcile_demo__sh6e70c39b.json` + live Dec 28)
- **DB-vs-Exchange Status Mismatches Found:** `8` (all 8/8 DB `resting` orders are `executed` on Kalshi DEMO!)

| DB Trade ID | Ticker | DB Status | Kalshi Exchange Status | Order ID |
|---:|---|---|---|---|
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `resting` | `executed` | `01a2afcf-30e8-7550-a24e-027982ff1c8e` |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `resting` | `executed` | `01a2afcf-30e8-76ab-90c1-b37d380d7f03` |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | `resting` | `executed` | `01a2afcf-30e8-7bfc-8b08-1c29b31fa0c2` |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | `resting` | `executed` | `01a2afcf-30e8-7cef-b25c-723c5dc9e442` |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `resting` | `executed` | `01a2afcf-30e8-7e94-8007-39a9caa6a790` |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | `resting` | `executed` | `01a2afcf-30e8-791f-957d-695e76ff02b6` |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `resting` | `executed` | `01a2afcf-30e8-73d9-bade-be3ef2181605` |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `resting` | `executed` | `01a2afcf-30e8-73b0-8d33-0147394c8039` |

## 3. Resolved Signal Audit (`BET` vs `REJECT`)

| Decision | Resolved n | Wins | Win Rate | Total 1u PnL | Model Brier | Market Brier |
|---|---:|---:|---:|---:|---:|---:|
| `BET` | 10 | 4 | 0.400 | +$1.00 | 0.2147 | 0.2212 |
| `REJECT` | 41 | 21 | 0.512 | -$1.55 | 0.2024 | 0.2120 |

## 4. Legacy `data/LEDGER.jsonl` Divergence

- `data/LEDGER.jsonl` holds `14251` lines (`17612447` bytes) from legacy `src/` runs and is structurally separate from SQLite `ledger` (`672` rows) written by `savehumanity/`.
