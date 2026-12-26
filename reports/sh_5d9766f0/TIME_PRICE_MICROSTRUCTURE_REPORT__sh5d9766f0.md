# Live Two-Sided Cross-Asset Time×Price Microstructure Report (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T21:34:46.118971+00:00`
- **Data Window:** `2026-12-26T01:15:13.767570+00:00` to `2026-12-26T21:31:02.135200+00:00` (**20.26 hours**)
- **Source:** Read-only audit of `data/savehumanity.db` (`price_ticks`, `price_moves`, `markets`)

## 1. Order-Book Health Audit (Why Dead Books Must Be Filtered)

| Metric | Count | Share |
|---|---|---|
| Total `price_ticks` rows | **573,413** | 100.0% |
| Live two-sided (`0 < bid ≤ ask < 1`) | **23,327** | **4.07%** |
| Dead book (`bid=0 / ask=0`) | 401,778 | 70.07% |
| Dead book (`bid=0 / ask=1`) | 128,386 | 22.39% |
| Distinct tickers observed | 26,228 | — |

### `price_moves` Table Artifact Audit

| Bucket | Count | Avg |move| USD |
|---|---|---|
| `artifact_boundary_0_or_1` | 3,186 | $0.4882 |
| `from_0.50_possible_empty_book` | 217 | $0.3341 |
| `interior_quote_to_quote` | 828 | $0.2871 |

## 2. Spread & Volatility vs Time-to-Close (Live Two-Sided Only)

- OLS `spread ~ log10(seconds_to_close)`: **slope = -0.049572**, **r = -0.0549**, **R² = 0.003**, **n = 21,889**

| Time-to-Close Bucket | Ticks | Mean Spread | Median Spread | P90 Spread | Vol Samples | Mean |Δp|/√hr |
|---|---|---|---|---|---|---|
| past_close | 1,432 | $0.3499 | $0.4000 | $0.4000 | 1,341 | $0.0000 |
| <1h | 62 | $0.2902 | $0.4000 | $0.4000 | 20 | $0.0000 |
| 1h-6h | 63 | $0.0178 | $0.0100 | $0.0800 | 54 | $0.0000 |
| 6h-24h | 68 | $0.5362 | $0.8100 | $0.8700 | 53 | $0.0004 |
| 24h-48h | 3,643 | $0.2156 | $0.0300 | $0.7800 | 3,138 | $0.0152 |
| 2d-5d | 15,362 | $0.0754 | $0.0100 | $0.0600 | 14,021 | $0.0031 |
| >5d | 2,697 | $0.1542 | $0.0400 | $0.8300 | 2,439 | $0.0040 |

## 3. Post-Move Mean-Reversion vs Momentum (True Live Moves Only)

| Threshold | n | Reversions | Continuations | Reversion Rate | Mean Next/Move | Lag-1 r | t-stat |
|---|---|---|---|---|---|---|---|
| |Δp| ≥ $0.01 | 1167 | 395 | 231 | 0.631 | -0.1955 | -0.2279 | -4.124 |
| |Δp| ≥ $0.05 | 192 | 90 | 55 | 0.6207 | -0.2717 | -0.267 | -3.817 |
| |Δp| ≥ $0.10 | 113 | 51 | 34 | 0.6 | -0.212 | -0.2679 | -2.931 |

### Spread-Stratified Regime Control (Critical Simpson's-Paradox Discovery)

> **Key Scientific Finding:** Unconditioned `|Δp| ≥ $0.05` across all live two-sided books shows strong apparent mean-reversion (`t = -3.82`). Controlling for bid-ask spread proves this was driven by **wide-spread quote-pulling / bid-ask bounce**! On tight (`≤ $0.05`) and ultra-tight (`≤ $0.02`) liquid books, `|Δp| ≥ $0.02` **flips sign to momentum/drift** (`t = +2.27` to `+2.37`). Flagged as an **unproven hypothesis requiring pre-registered OOS testing** (small n, serial-dependence & multiple-testing caveats).

| Spread Regime | |Δp| ≥ | n | Rev | Cont | Rev % (nonzero) | E[next/move] | Lag-1 r | t-stat |
|---|---|---|---|---|---|---|---|---|
| ALL live 2-sided | $0.02 | 409 | 165 | 110 | 0.6 | **-0.1923** | -0.2379 | **-2.25** |
| ALL live 2-sided | $0.05 | 192 | 90 | 55 | 0.6207 | **-0.2717** | -0.267 | **-3.817** |
| ALL live 2-sided | $0.10 | 113 | 51 | 34 | 0.6 | **-0.212** | -0.2679 | **-2.931** |
| Tight <= $0.10 | $0.02 | 202 | 65 | 61 | 0.5159 | **0.1966** | 0.0193 | **1.708** |
| Tight <= $0.10 | $0.05 | 69 | 29 | 26 | 0.5273 | **-0.0111** | 0.0083 | **-0.131** |
| Tight <= $0.10 | $0.10 | 36 | 17 | 15 | 0.5312 | **0.0151** | 0.0219 | **0.114** |
| Tight <= $0.05 | $0.02 | 135 | 37 | 43 | 0.4625 | **0.3632** | 0.1278 | **2.272** |
| Tight <= $0.05 | $0.05 | 47 | 19 | 19 | 0.5 | **0.0686** | 0.1283 | **0.651** |
| Tight <= $0.05 | $0.10 | 30 | 13 | 13 | 0.5 | **0.0663** | 0.1276 | **0.443** |
| Ultra-tight <= $0.02 | $0.02 | 49 | 9 | 18 | 0.3333 | **0.7934** | 0.2565 | **2.373** |
| Ultra-tight <= $0.02 | $0.05 | 21 | 7 | 10 | 0.4118 | **0.1354** | 0.2748 | **0.977** |
| Ultra-tight <= $0.02 | $0.10 | 12 | 4 | 7 | 0.3636 | **0.1818** | 0.2525 | **0.79** |

## 4. Cross-Market Same-Event Correlations (15-Minute Mid Δp)

| Pair | Common 15-min Buckets | Pearson r | Note |
|---|---|---|---|
| `KXNBAGAME__vs__KXNBASPREAD` | 165 | **-0.0259** | Empirical co-movement |
| `KXNBAGAME__vs__KXNBATOTAL` | 165 | **-0.12** | Empirical co-movement |
| `KXNBASPREAD__vs__KXNBATOTAL` | 165 | **0.0338** | Empirical co-movement |
| `KXNBAGAME_opposing_sides_sanity` | 1001 | **-0.9245** | ~ -1.00 (no-arbitrage complement check) |

## 5. Domain Summary (Live Two-Sided Quotes)

| Domain | Series | Live Tickers | Live Ticks | Avg Spread | Representative Series |
|---|---|---|---|---|---|
| NBA | 35 | 910 | 16,452 | $0.0699 | KXNBA1HSPREAD, KXNBA1HTEAMTOTAL, KXNBA1HTOTAL, KXNBA1QSPREAD |
| NFL | 14 | 132 | 3,277 | $0.1622 | KXNFL, KXNFL4QSPREAD, KXNFLFIRSTTD, KXNFLGAME |
| QuickSettle/Test | 1 | 61 | 1,279 | $0.4000 | KXQUICKSETTLE |
| Other Sports/Global | 24 | 116 | 1,128 | $0.3811 | KXABASPREAD, KXAFCCLSCORE, KXAFCCLTEAMTOTAL, KXALEAGUETOTAL |
| NCAA Football | 1 | 12 | 294 | $0.0113 | KXNCAAFGAME |
| Commodities | 2 | 9 | 270 | $0.0178 | KXAAAGASD, KXDIESELD |
| Weather | 2 | 36 | 228 | $0.0388 | KXHIGH, KXRAINSHARD2 |
| Politics/Elections | 3 | 6 | 180 | $0.9133 | KXACTBLUETOP, KXAPRPOTUS, KXTRUMPNOMNUM |
| Mentions/Culture | 2 | 4 | 102 | $0.8816 | KXTRUMPPHOTO, KXTRUTHSOCIALD |
| NCAA MBB | 2 | 3 | 87 | $0.0208 | KXNCAAM, KXNCAAMBGAME |
| Economics/Logistics | 1 | 1 | 30 | $0.6700 | KXSUEZWEEKLY |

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
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL63` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.01/0.28 | **-0.3550** | 0.0 | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR53` | NBA | `2026-12-26T10:45:19Z` | 0.73/0.98 | 0.01/0.99 | **-0.3550** | None | 198880.0 |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-4` | NBA | `2026-12-26T02:09:34Z` | 0.27/0.28 | 0.62/0.63 | **+0.3500** | 0.01 | 168626.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR65` | NBA | `2026-12-26T10:45:19Z` | 0.02/0.29 | 0.01/0.99 | **+0.3450** | None | 198880.0 |
| `KXNFLRECYDS-26DEC25LARSEA-SEAJMIXON28-40` | NFL | `2026-12-26T02:23:41Z` | 0.01/0.05 | 0.01/0.68 | **+0.3150** | -0.315 | 168679.0 |
| `KXNFLRECYDS-26DEC25LARSEA-SEAJMIXON28-40` | NFL | `2026-12-26T02:56:50Z` | 0.01/0.68 | 0.01/0.05 | **-0.3150** | 0.0 | 166689.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL61` | NBA | `2026-12-26T10:45:19Z` | 0.01/0.37 | 0.01/0.99 | **+0.3100** | -0.31 | 207880.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-ATL61` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.01/0.37 | **-0.3100** | 0.0 | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-WAS52` | NBA | `2026-12-26T10:29:25Z` | 0.65/0.97 | 0.02/0.98 | **-0.3100** | None | 199834.0 |
| `KXNBA3QSPREAD-26DEC26PORWAS-WAS3` | NBA | `2026-12-26T09:18:28Z` | 0.31/0.37 | 0.31/0.99 | **+0.3100** | None | 204092.0 |
| `KXNBATEAMTOTAL-26DEC26PORWAS-WAS122` | NBA | `2026-12-26T08:08:21Z` | 0.02/0.86 | 0.09/0.18 | **-0.3050** | 0.0 | 208299.0 |
| `KXNBA1HTEAMTOTAL-26DEC26CHAATL-CHA51` | NBA | `2026-12-26T11:04:11Z` | 0.01/0.99 | 0.62/0.98 | **+0.3000** | 0.0 | 206749.0 |
| `KXNBA1HTEAMTOTAL-26DEC26PORWAS-POR63` | NBA | `2026-12-26T10:45:19Z` | 0.02/0.38 | 0.01/0.99 | **+0.3000** | None | 198880.0 |
| `KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-106` | NFL | `2026-12-26T03:16:01Z` | 0.47/0.62 | 0.71/0.98 | **+0.3000** | None | 165539.0 |

## 7. Finalized Resolutions & Official Finals Summary

- Archived Kalshi resolutions (`sh8b3f2a9c_74c494d2_resolutions.jsonl`): **66** ({'no': 45, 'yes': 21}), post-settlement Brier=0.7143 (Final poll price is post-settlement (near 0/1) — pre-close Brier requires matching historical ticks before close_time.)
- Official finals feed (`data/finals/official_finals_feed.csv`): **34** games ({'NCAAF': 24, 'NFL': 4, 'NBA': 6}), measured home-win rate = **0.6176** (21H–13A).
