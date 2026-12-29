# ROI RANKING — Kalshi DEMO book (the simple, reproducible one)

_Generated 2026-12-29T06:07:05Z by `savehumanity/roi_ranking.py` from `savehumanity.db` (file SHA-256 `dd56cf124df0bd12…`) · input-set SHA-256 `b93fcf736470a472…` · payload SHA-256 `b86d85a5e9f703e6…`. Demo money only; the DB is opened read-only._

## TL;DR

- **Best realized signal:** trade #9 `KXNBAGAME-26DEC27OKCHOU-OKC` — **+239.9% ROI** ($+5.56 on $2.32 risked, held to settlement).
- **Whole demo book so far:** 4W/5L on 9 realized trades, $+3.22 on $21.24 staked = **+15.2% ROI** (PROVISIONAL: fewer than 30 realized trades — ordering only, not proof of edge).
- **Still open:** $46.47 in 8 filled trades awaiting settlement, plus $16.35 contingent resting orders that are **not** counted in any ROI below.

## 1. ROI in 30 seconds

**ROI = money made ÷ money risked.** Risked ("stake") = contracts × price paid. If you buy 8 contracts at $0.29 you risk $2.32; if YES wins each contract pays $1, so you receive $8 and profit $5.68 before fees. ROI = 5.68 ÷ 2.32 = **+245%**. Lose, and you lose exactly the stake: ROI −100% (fees can push it slightly past).

Rules used everywhere below (fixed before looking at outcomes):
- Only **realized** trades count: `closed` trades at their recorded exit PnL, and `executed` (filled) trades whose ticker has a verified Kalshi resolution in `market_resolutions`, settled by holding to the outcome.
- `resting` orders never count — they may not have filled. Unresolved `executed` trades are exposure, not results.
- Fees: assumed `0.07*C*P*(1-P), unrounded (gross always shown)` (the project's frozen estimate; Kalshi actually rounds up to whole cents — under 1¢/order). Gross is always shown beside net in the JSON/CSV; the markdown rounds to cents and shows net.
- A strategy/book needs ≥30 realized trades before its ROI is called **RANKED here**; below that it is **PROVISIONAL** = "ordering only".

## 2. Best signals by realized ROI (every realized trade, ranked)

| Rank | Trade | Signal | Ticker (side) | Gates | Risked $ | Made/lost $ | ROI | Basis | Result |
|---:|---:|---:|---|---|---:|---:|---:|---|---|
| 1 | #9 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` (yes) | 8/10 | $2.32 | $+5.56 | +239.9% | held to settlement | yes |
| 2 | #7 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` (yes) | 9/10 | $2.45 | $+4.44 | +181.2% | held to settlement | yes |
| 3 | #5 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` (yes) | 9/10 | $2.22 | $+3.68 | +165.9% | held to settlement | yes |
| 4 | #2 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` (yes) | 9/10 | $2.34 | $+0.66 | +28.2% | recorded exit | yes |
| 5 | #1 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` (yes) | 9/10 | $2.50 | $-1.25 | -50.0% | recorded exit | no |
| 6 | #3 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` (yes) | 8/10 | $2.16 | $-2.26 | -104.5% | held to settlement | no |
| 7 | #6 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` (yes) | 9/10 | $2.32 | $-2.44 | -105.0% | held to settlement | no |
| 8 | #8 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` (yes) | 8/10 | $2.43 | $-2.55 | -105.1% | held to settlement | no |
| 9 | #4 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` (yes) | 9/10 | $2.50 | $-2.63 | -105.2% | held to settlement | no |

Reading: rank 1 is the best *banked* result, not the best prediction — with this few trades, one lucky $0.02 ticket would top the list. That is why the book stays PROVISIONAL until n≥30 realized.

## 3. Strategy ROI (realized basis)

| Rank | Strategy | Status | Realized W/L | Win rate | Risked $ | PnL $ | ROI | EV/trade $ | Max DD $ | t-stat |
|---:|---|---|:---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 4/5 | 44.4% | $21.24 | $+3.22 | +15.2% | $+0.36 | $4.89 | 0.321 |
| — | `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL (0 realized) | 0/0 | — | — | — | — | — | — | — |
| — | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL (0 realized) | 0/0 | — | — | — | — | — | — | — |

## 4. Exits vs holding (the 2 closed trades)

These trades were exited early, so their recorded PnL is what was banked. "Hold" shows what holding to settlement would have paid instead.

| Trade | Ticker | Banked (recorded exit) $ | Banked ROI | Hold-to-settlement net $ | Hold ROI | Exit − Hold $ |
|---:|---|---:|---:|---:|---:|---:|
| #1 | `KXNBAGAME-26DEC25PHILAL-LAL` | $-1.25 | -50.0% | $-2.67 | -106.9% | $+1.42 |
| #2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | $+0.66 | +28.2% | $+3.56 | +152.1% | $-2.90 |

## 5. Still open — not in any ROI above

- **Filled, awaiting settlement:** 8 trade(s), $46.47 at risk. Worst case ≈ $-48.72 (stake + assumed fees); best case ≈ $+115.53 gross profit.
- **Resting (may be unfilled):** 7 order(s), $16.35 if every one filled. Excluded from ROI.

| Trade | Ticker | Side | Contracts × price | Stake $ |
|---:|---|---|---|---:|
| #10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 11 × $0.21 | $2.31 |
| #11 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 14 × $0.35 | $4.90 |
| #12 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 10 × $0.47 | $4.70 |
| #13 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | 20 × $0.24 | $4.80 |
| #14 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 40 × $0.25 | $10.00 |
| #15 | `KXNBAGAME-26DEC31MILATL-MIL` | yes | 17 × $0.28 | $4.76 |
| #16 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 10 × $0.50 | $5.00 |
| #17 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 40 × $0.25 | $10.00 |

## 6. What the model claimed (BET signals by claimed ROI — not profit)

Deduplicated BET signals: 21 shown of 21 BET signals (0 synthetic seed signals excluded; duplicates of the same ticker+side+strategy collapsed to the earliest). Claimed ROI = model EV ÷ price, and the stored EV is already fee-adjusted. "Realized 1-ctr" standardizes every signal to one contract so claim and outcome compare like-for-like where a resolution exists.

| Claim rank | Signal | Ticker (side) | Model p | Price $ | Claimed ROI | Realized 1-ctr ROI | Flags |
|---:|---:|---|---:|---:|---:|---:|---|
| 1 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` (yes) | 0.261 | $0.02 | +1196.9% | -107.0% | market_prob=0 |
| 2 | 220 | `KXNBAGAME-26DEC29LACIND-LAC` (yes) | 0.435 | $0.25 | +68.9% | — |  |
| 3 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` (yes) | 0.401 | $0.25 | +55.3% | -105.2% |  |
| 4 | 110 | `KXNBAGAME-26DEC28CLEBOS-CLE` (yes) | 0.324 | $0.21 | +48.5% | — |  |
| 5 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` (yes) | 0.424 | $0.29 | +41.3% | +239.9% |  |
| 6 | 176 | `KXNBAGAME-26DEC29LACIND-LAC` (yes) | 0.448 | $0.32 | +35.1% | — |  |
| 7 | 236 | `KXNBAGAME-26DEC31LACCLE-LAC` (yes) | 0.343 | $0.25 | +31.9% | — |  |
| 8 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` (yes) | 0.382 | $0.29 | +26.8% | -105.0% |  |
| 9 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` (yes) | 0.465 | $0.36 | +24.8% | -104.5% |  |
| 10 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` (yes) | 0.485 | $0.39 | +20.1% | +152.1% |  |
| 11 | 253 | `KXNBAGAME-26DEC29MILOKC-MIL` (yes) | 0.223 | $0.18 | +18.1% | — |  |
| 12 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` (yes) | 0.429 | $0.35 | +18.0% | +181.2% |  |
| 13 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` (yes) | 0.33 | $0.27 | +17.2% | -105.1% |  |
| 14 | 218 | `KXNBAGAME-26DEC29PHISAC-SAC` (yes) | 0.292 | $0.24 | +16.3% | — |  |
| 15 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` (yes) | 0.444 | $0.37 | +15.5% | +165.9% |  |
| 16 | 270 | `KXNBAGAME-26DEC30BOSCHI-CHI` (yes) | 0.262 | $0.22 | +13.8% | — |  |
| 17 | 230 | `KXNBAGAME-26DEC31MILATL-MIL` (yes) | 0.33 | $0.28 | +12.7% | — |  |
| 18 | 202 | `KXNBAGAME-26DEC28MINDEN-MIN` (yes) | 0.405 | $0.35 | +11.1% | — |  |
| 19 | 232 | `KXNBAGAME-26DEC31ORLIND-ORL` (yes) | 0.563 | $0.50 | +9.1% | — |  |
| 20 | 140 | `KXNBAGAME-26DEC26TORORL-TOR` (yes) | 0.462 | $0.41 | +8.6% | -104.1% |  |
| 21 | 212 | `KXNBAGAME-26DEC29MIADAL-MIA` (yes) | 0.526 | $0.47 | +8.3% | — |  |

## 7. How to reproduce these exact numbers

```bash
python3 -m savehumanity.roi_ranking           # regenerate report + JSON + CSV
python3 -m savehumanity.roi_ranking --check   # replay and compare hashes (exit 1 on drift)
python3 -m pytest tests/test_roi_ranking.py -q
```

- Inputs: `savehumanity.db` opened read-only (`mode=ro`); file SHA-256 `dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c`; input-set SHA-256 `b93fcf736470a4726f790915e87110ef6151c57f89e72bea11c066ac05e0a9fc`; payload SHA-256 `b86d85a5e9f703e62979a59734766b2d124cd4aed7a49978891ff4f2d56e4ac1` (timestamps excluded, so a re-run on the same DB always matches).
- Outputs: `reports/ROI_RANKING.md` (this file), `data/roi_ranking.json` (full numbers), `data/roi_ranking_trades.csv` (one row per trade, spreadsheet-ready).
- Every money column in the JSON/CSV carries 4-decimal values; the markdown rounds to cents.
- Cross-checks: the recorded-exit subset above reconciles to `reports/STRATEGY_LEADERBOARD.md` (same closed trades, same −12.2% on n=2); the held-to-settlement method matches `reports/SETTLEMENT_REPLAY__sh5b82e809.md` but at actual traded contract counts.

## Appendix — data-quality flags (fix ingestion, never loosened gates)

- Trades #18, #20, #21, #22, #23, #24 were placed on signals whose stored decision is **not BET** (['REJECT']); several are on the opposite side of their signal. They are resting/unfilled, so they affect no ROI — but the integrated-cycle order path should be audited before they can fill.
- Older `reports/RANKINGS.md` sections 1–3 are superseded by this report: they counted only exited trades, showed trade IDs as ranks, reported a 0% settled win-rate for a 1W/1L book, and ranked duplicate REJECT signals (mostly repeated synthetic seed rows) by EV. Gate-funnel/repair sections of that report are unaffected.
- Any executed trade whose game date has passed but which has no `market_resolutions` row (see Section 5) is an ingestion gap to close in the resolution sweep, not a result.
