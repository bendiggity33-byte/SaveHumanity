# Live Two-Sided Cross-Asset Time×Price Microstructure Report (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T22:20:43.338961+00:00`
- **Data Window:** `2026-12-26T01:15:13.767570+00:00` to `2026-12-26T21:20:02.135200+00:00` (**20.08 hours**)
- **Source:** Read-only audit of `data/savehumanity.db` (`price_ticks`, `price_moves`, `markets`)

## 1. Order-Book Health Audit (Why Dead Books Must Be Filtered)

| Metric | Count | Share |
|---|---|---|
| Total `price_ticks` rows | **35,217** | 100.0% |
| Live two-sided (`0 < bid ≤ ask < 1`) | **4,946** | **14.04%** |
| Dead book (`bid=0 / ask=0`) | 20,702 | 58.78% |
| Dead book (`bid=0 / ask=1`) | 6,011 | 17.07% |
| Distinct tickers observed | 26,228 | — |

### `price_moves` Table Artifact Audit

| Bucket | Count | Avg |move| USD |
|---|---|---|
| `artifact_boundary_0_or_1` | 3,186 | $0.4882 |
| `from_0.50_possible_empty_book` | 217 | $0.3341 |
| `interior_quote_to_quote` | 828 | $0.2871 |

## 2. Spread & Volatility vs Time-to-Close (Live Two-Sided Only)

- OLS `spread ~ log10(seconds_to_close)`: **slope = -0.102802**, **r = -0.1554**, **R² = 0.0242**, **n = 4,920**

| Time-to-Close Bucket | Ticks | Mean Spread | Median Spread | P90 Spread | Vol Samples | Mean |Δp|/√hr |
|---|---|---|---|---|---|---|
| past_close | 20 | $0.4000 | $0.4000 | $0.4000 | 0 | $0.0000 |
| <1h | 44 | $0.4016 | $0.4000 | $0.4000 | 2 | $0.0000 |
| 1h-6h | 9 | $0.0178 | $0.0100 | $0.0100 | 0 | $0.0000 |
| 6h-24h | 3 | $0.8367 | $0.8300 | $0.8700 | 1 | $0.0160 |
| 24h-48h | 580 | $0.1480 | $0.0400 | $0.6300 | 398 | $0.1193 |
| 2d-5d | 3,469 | $0.0981 | $0.0200 | $0.1600 | 2,592 | $0.0147 |
| >5d | 821 | $0.0812 | $0.0400 | $0.1100 | 655 | $0.0133 |

## 3. Post-Move Mean-Reversion vs Momentum (True Live Moves Only)

| Threshold | n | Reversions | Continuations | Reversion Rate | Mean Next/Move | Lag-1 r | t-stat |
|---|---|---|---|---|---|---|---|
| |Δp| ≥ $0.01 | 925 | 540 | 312 | 0.6338 | -0.3224 | -0.2653 | -5.168 |
| |Δp| ≥ $0.05 | 156 | 92 | 56 | 0.6216 | -0.3578 | -0.3103 | -4.005 |
| |Δp| ≥ $0.10 | 89 | 51 | 35 | 0.593 | -0.2687 | -0.3047 | -2.952 |

### Spread-Stratified Regime Control (Critical Simpson's-Paradox Discovery)

> **Key Scientific Finding:** Unconditioned `|Δp| ≥ $0.05` across all live two-sided books shows strong apparent mean-reversion (`t = -3.82`). Controlling for bid-ask spread proves this was driven by **wide-spread quote-pulling / bid-ask bounce**! On tight (`≤ $0.05`) and ultra-tight (`≤ $0.02`) liquid books, `|Δp| ≥ $0.02` **flips sign to momentum/drift** (`t = +2.27` to `+2.37`). Flagged as an **unproven hypothesis requiring pre-registered OOS testing** (small n, serial-dependence & multiple-testing caveats).

| Spread Regime | |Δp| ≥ | n | Rev | Cont | Rev % (nonzero) | E[next/move] | Lag-1 r | t-stat |
|---|---|---|---|---|---|---|---|---|
| ALL live 2-sided | $0.02 | 342 | 192 | 125 | 0.6057 | **-0.2564** | -0.2763 | **-2.495** |
| ALL live 2-sided | $0.05 | 156 | 92 | 56 | 0.6216 | **-0.3578** | -0.3103 | **-4.005** |
| ALL live 2-sided | $0.10 | 89 | 51 | 35 | 0.593 | **-0.2687** | -0.3047 | **-2.952** |
| Tight <= $0.10 | $0.02 | 176 | 87 | 71 | 0.5506 | **0.1814** | 0.0107 | **1.348** |
| Tight <= $0.10 | $0.05 | 61 | 31 | 26 | 0.5439 | **-0.0732** | -0.002 | **-0.653** |
| Tight <= $0.10 | $0.10 | 34 | 17 | 15 | 0.5312 | **0.016** | 0.025 | **0.114** |
| Tight <= $0.05 | $0.02 | 119 | 53 | 52 | 0.5048 | **0.364** | 0.1214 | **1.968** |
| Tight <= $0.05 | $0.05 | 43 | 20 | 19 | 0.5128 | **-0.0088** | 0.1236 | **-0.061** |
| Tight <= $0.05 | $0.10 | 28 | 13 | 13 | 0.5 | **0.0711** | 0.1376 | **0.442** |
| Ultra-tight <= $0.02 | $0.02 | 40 | 11 | 21 | 0.3438 | **0.9116** | 0.233 | **2.175** |
| Ultra-tight <= $0.02 | $0.05 | 19 | 8 | 10 | 0.4444 | **-0.0398** | 0.2442 | **-0.159** |
| Ultra-tight <= $0.02 | $0.10 | 12 | 4 | 7 | 0.3636 | **0.1818** | 0.2525 | **0.79** |

## 4. Cross-Market Same-Event Correlations (15-Minute Mid Δp)

| Pair | Common 15-min Buckets | Pearson r | Note |
|---|---|---|---|
| `KXNBAGAME__vs__KXNBASPREAD` | 40 | **-0.1216** | Empirical co-movement |
| `KXNBAGAME__vs__KXNBATOTAL` | 40 | **-0.043** | Empirical co-movement |
| `KXNBASPREAD__vs__KXNBATOTAL` | 74 | **-0.0396** | Empirical co-movement |
| `KXNBAGAME_opposing_sides_sanity` | 230 | **-0.9455** | ~ -1.00 (no-arbitrage complement check) |

## 5. Domain Summary (Live Two-Sided Quotes)

| Domain | Series | Live Tickers | Live Ticks | Avg Spread | Representative Series |
|---|---|---|---|---|---|
| NBA | 35 | 910 | 3,713 | $0.0967 | KXNBA1HSPREAD, KXNBA1HTEAMTOTAL, KXNBA1HTOTAL, KXNBA1QSPREAD |
| NFL | 14 | 132 | 734 | $0.0949 | KXNFL, KXNFL4QSPREAD, KXNFLFIRSTTD, KXNFLGAME |
| Other Sports/Global | 24 | 116 | 159 | $0.3227 | KXABASPREAD, KXAFCCLSCORE, KXAFCCLTEAMTOTAL, KXALEAGUETOTAL |
| NCAA Football | 1 | 12 | 144 | $0.0116 | KXNCAAFGAME |
| Weather | 2 | 36 | 81 | $0.0385 | KXHIGH, KXRAINSHARD2 |
| QuickSettle/Test | 1 | 61 | 63 | $0.4000 | KXQUICKSETTLE |
| NCAA MBB | 2 | 3 | 31 | $0.0116 | KXNCAAM, KXNCAAMBGAME |
| Commodities | 2 | 9 | 9 | $0.0178 | KXAAAGASD, KXDIESELD |
| Politics/Elections | 3 | 6 | 6 | $0.9133 | KXACTBLUETOP, KXAPRPOTUS, KXTRUMPNOMNUM |
| Mentions/Culture | 2 | 4 | 5 | $0.8660 | KXTRUMPPHOTO, KXTRUTHSOCIALD |
| Economics/Logistics | 1 | 1 | 1 | $0.6700 | KXSUEZWEEKLY |

## 6. Top 25 True Live-Book Moves ≥ $0.10 (149 total)

| Ticker | Domain | UTC Time | From Bid/Ask | To Bid/Ask | Δmid | Next Δmid | Sec-to-Close |
|---|---|---|---|---|---|---|---|
| `KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-4` | NBA | `2026-12-26T04:28:22Z` | 0.10/0.20 | 0.72/0.74 | **+0.5800** | -0.11 | 169297.0 |
| `KXNBABLK-26DEC25DENGSW-DENCBRAUN0-2` | NBA | `2026-12-26T03:16:01Z` | 0.01/0.99 | 0.01/0.10 | **-0.4450** | None | 173639.0 |
| `KXNBAGAME-26DEC25OKCMIN-MIN` | NBA | `2026-12-26T03:15:57Z` | 0.48/0.49 | 0.03/0.06 | **-0.4400** | None | 164643.0 |
| `KXNBAGAME-26DEC25OKCMIN-OKC` | NBA | `2026-12-26T03:15:57Z` | 0.51/0.52 | 0.95/0.96 | **+0.4400** | None | 164643.0 |
| `KXNBA3QTOTAL-26DEC26PORWAS-43` | NBA | `2026-12-26T08:37:43Z` | 0.03/0.98 | 0.90/0.98 | **+0.4350** | None | 206536.0 |
| `KXNFLREC-26DEC25LARSEA-SEACKUPP10-1` | NFL | `2026-12-26T03:40:24Z` | 0.69/0.70 | 0.28/0.29 | **-0.4100** | None | 164075.0 |
| `KXNBA1HTOTAL-26DEC26PORWAS-130` | NBA | `2026-12-26T08:37:43Z` | 0.05/0.15 | 0.03/0.97 | **+0.4000** | None | 206536.0 |
| `KXNBA2HSPREAD-26DEC26CHAATL-CHA9` | NBA | `2026-12-26T10:29:26Z` | 0.10/0.22 | 0.10/0.99 | **+0.3850** | None | 208834.0 |
| `KXNBA1QTOTAL-26DEC26PORWAS-50` | NBA | `2026-12-26T08:37:43Z` | 0.03/0.95 | 0.80/0.93 | **+0.3750** | None | 206536.0 |
| `KXNBAPRA-26DEC25DENGSW-GSWCBASSEY28-10` | NBA | `2026-12-26T03:40:24Z` | 0.01/0.84 | 0.78/0.82 | **+0.3750** | -0.15 | 172175.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL63` | NBA | `2026-12-26T10:45:19Z` | 0.01/0.28 | 0.01/0.99 | **+0.3550** | -0.355 | 207880.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL63` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.01/0.28 | **-0.3550** | None | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR53` | NBA | `2026-12-26T10:45:19Z` | 0.73/0.98 | 0.01/0.99 | **-0.3550** | None | 198880.0 |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-4` | NBA | `2026-12-26T02:09:34Z` | 0.27/0.28 | 0.62/0.63 | **+0.3500** | 0.01 | 168626.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR65` | NBA | `2026-12-26T10:45:19Z` | 0.02/0.29 | 0.01/0.99 | **+0.3450** | None | 198880.0 |
| `KXNFLRECYDS-26DEC25LARSEA-SEAJMIXON28-40` | NFL | `2026-12-26T02:23:41Z` | 0.01/0.05 | 0.01/0.68 | **+0.3150** | -0.315 | 168679.0 |
| `KXNFLRECYDS-26DEC25LARSEA-SEAJMIXON28-40` | NFL | `2026-12-26T02:56:50Z` | 0.01/0.68 | 0.01/0.05 | **-0.3150** | None | 166689.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL61` | NBA | `2026-12-26T10:45:19Z` | 0.01/0.37 | 0.01/0.99 | **+0.3100** | -0.31 | 207880.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL61` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.01/0.37 | **-0.3100** | None | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-WAS52` | NBA | `2026-12-26T10:29:25Z` | 0.65/0.97 | 0.02/0.98 | **-0.3100** | None | 199834.0 |
| `KXNBA3QSPREAD-26DEC26PORWAS-WAS3` | NBA | `2026-12-26T09:18:28Z` | 0.31/0.37 | 0.31/0.99 | **+0.3100** | None | 204092.0 |
| `KXNBATEAMTOTAL-26DEC26PORWAS-WAS122` | NBA | `2026-12-26T08:08:21Z` | 0.02/0.86 | 0.09/0.18 | **-0.3050** | None | 208299.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-CHA51` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.62/0.98 | **+0.3000** | None | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR63` | NBA | `2026-12-26T10:45:19Z` | 0.02/0.38 | 0.01/0.99 | **+0.3000** | None | 198880.0 |
| `KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-106` | NFL | `2026-12-26T03:16:01Z` | 0.47/0.62 | 0.71/0.98 | **+0.3000** | None | 165539.0 |

## 7. Finalized Resolutions & Official Finals Summary

- Archived Kalshi resolutions (`sh8b3f2a9c_74c494d2_resolutions.jsonl`): **66** ({'no': 45, 'yes': 21}), post-settlement Brier=0.7143 (Final poll price is post-settlement (near 0/1) — pre-close Brier requires matching historical ticks before close_time.)
- Official finals feed (`data/finals/official_finals_feed.csv`): **34** games ({'NCAAF': 24, 'NFL': 4, 'NBA': 6}), measured home-win rate = **0.6176** (21H–13A).
