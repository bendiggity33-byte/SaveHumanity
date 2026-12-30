# Authoritative ROI — actual vs counterfactual (never blended)

_Generated 2026-12-30T06:53:21Z UTC by `python -m savehumanity.authoritative_roi` from DB sha256 `a831d04885894e46a8997da6d400a35683bbedbdf9dbcc4332b1bb5a6da47d29`. Spec `AUTHORITATIVE_ROI_v1`, fingerprint `551fe3a664c81d6ab3672d9ed7a9d5f1709438f30b6b1c435bce50ce6f19f6c4`._

> **Read this first.** Sections 1–3 are three different questions and are NEVER summed. (1) is money actually booked on confirmed fills. (2)/(3) are hypothetical replays of signals that did/did not pass the gates — useful for judging the gates, worthless as a bank statement. Synthetic/seed rows are excluded everywhere.

## 1. Actual exchange-confirmed trading ROI

- Headline (confirmed fills + legacy exchange-submitted exits): n=4 trades, net **$+5.29** on $12.37 filled cost, ROI **+42.8%** (p=0.89523). Fees deducted in stored PnL: exchange-reported only ($0.0000 known across all trades; assumed taker scenario on filled qty $4.1836 — scenario, not booked).
- Evidence tiers (`legacy_assumed_no_evidence` — closed with P&L but no exchange order id on the exit, i.e. locally simulated bookings — are EXCLUDED from the headline; `legacy_exchange_exit` proves a sell was submitted/accepted but not its fill size or fees):

| tier | trades | settled | settled win% | net $ | ROI |
|---|---|---|---|---|---|
| confirmed_fills | 0 | 0 | — | $+0.00 | — |
| legacy_exchange_exit | 4 | 0 | — | $+5.29 | +42.8% |
| legacy_assumed_no_evidence | 1 | 0 | — | $+0.66 | +28.2% |

- Order lifecycle over all 32 trade rows: closed=5, fully_filled=17, unfilled=10. Fill rate 89.1% of ordered contracts; unfilled notional $21.96 books zero P&L.

## 2. Counterfactual — accepted signals (BET)

_Hypothetical: 1 contract at stored price held to verified settlement, net of published taker fee. NOT traded P&L._

| section | n | win% | cost $ | net $ | ROI net | p |
|---|---|---|---|---|---|---|
| all | 12 | 41.7% | $3.73 | $+1.27 | +34.1% | 0.725 |
| dedup first/ticker | 12 | 41.7% | $3.73 | $+1.27 | +34.1% | 0.725 |

### by_strategy

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 11 | 36.4% | +19.0% | 1.000 |  |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 1 | 100.0% | +173.2% | — |  |

### by_category

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| NBA | 12 | 41.7% | +34.1% | 1.000 |  |

### by_league

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| NBA | 12 | 41.7% | +34.1% | 1.000 |  |

### by_market_kind

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| moneyline | 12 | 41.7% | +34.1% | 1.000 |  |

### by_price_band

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| a) <0.25 | 2 | 0.0% | -100.0% | 1.000 |  |
| b) 0.25-0.40 | 9 | 55.6% | +63.5% | 1.000 |  |
| c) 0.40-0.60 | 1 | 0.0% | -100.0% | — |  |

### by_gates_exact

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| 10/10 | 1 | 0.0% | -100.0% | — |  |
| 8/10 | 3 | 33.3% | +3.7% | 1.000 |  |
| 9/10 | 8 | 50.0% | +71.2% | 1.000 |  |

### by_gates_threshold (descriptive, nested)

| rule | n | win% | ROI net |
|---|---|---|---|
| gates_passed>=1 | 12 | 41.7% | +34.1% |
| gates_passed>=2 | 12 | 41.7% | +34.1% |
| gates_passed>=3 | 12 | 41.7% | +34.1% |
| gates_passed>=4 | 12 | 41.7% | +34.1% |
| gates_passed>=5 | 12 | 41.7% | +34.1% |
| gates_passed>=6 | 12 | 41.7% | +34.1% |
| gates_passed>=7 | 12 | 41.7% | +34.1% |
| gates_passed>=8 | 12 | 41.7% | +34.1% |
| gates_passed>=9 | 9 | 44.4% | +44.8% |
| gates_passed>=10 | 1 | 0.0% | -100.0% |

### by_event (top/bottom by n)

| event | n | win% | ROI net |
|---|---|---|---|
| MK-KXNBAGAME-26DEC25OKCMIN | 1 | 100.0% | +145.9% |
| MK-KXNBAGAME-26DEC25PHILAL | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC26CHAATL | 1 | 100.0% | +158.8% |
| MK-KXNBAGAME-26DEC26MEMLAC | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC26PHXDAL | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC26TORORL | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC27CHAMIA | 1 | 100.0% | +173.2% |
| MK-KXNBAGAME-26DEC27MILORL | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC27OKCHOU | 1 | 100.0% | +228.4% |
| MK-KXNBAGAME-26DEC27PHILAC | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC28CLEBOS | 1 | 0.0% | -100.0% |
| MK-KXNBAGAME-26DEC28MINDEN | 1 | 100.0% | +173.2% |

## 3. Counterfactual — rejected signals

_Hypothetical: 1 contract at stored price held to verified settlement, net of published taker fee. NOT traded P&L._

| section | n | win% | cost $ | net $ | ROI net | p |
|---|---|---|---|---|---|---|
| all | 51 | 51.0% | $28.93 | $-2.92 | -10.1% | 0.296 |
| dedup first/ticker | 29 | 48.3% | $15.48 | $-1.48 | -9.5% | 0.572 |

### by_strategy

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 48 | 52.1% | -8.1% | 1.000 |  |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 3 | 33.3% | -41.6% | 1.000 |  |

### by_category

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| NBA | 51 | 51.0% | -10.1% | 1.000 |  |

### by_league

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| NBA | 51 | 51.0% | -10.1% | 1.000 |  |

### by_market_kind

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| moneyline | 51 | 51.0% | -10.1% | 1.000 |  |

### by_price_band

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| a) <0.25 | 1 | 0.0% | -100.0% | — |  |
| b) 0.25-0.40 | 9 | 33.3% | +5.6% | 1.000 |  |
| c) 0.40-0.60 | 15 | 40.0% | -20.1% | 1.000 |  |
| d) 0.60-0.75 | 17 | 47.1% | -29.3% | 1.000 |  |
| e) >=0.75 | 9 | 100.0% | +28.3% | 0.000 | SIG |

### by_gates_exact

| group | n | win% | ROI net | p_bonf |  |
|---|---|---|---|---|---|
| 6/10 | 10 | 70.0% | +6.9% | 1.000 |  |
| 7/10 | 28 | 50.0% | -15.8% | 1.000 |  |
| 8/10 | 13 | 38.5% | -13.1% | 1.000 |  |

### by_gates_threshold (descriptive, nested)

| rule | n | win% | ROI net |
|---|---|---|---|
| gates_passed>=1 | 51 | 51.0% | -10.1% |
| gates_passed>=2 | 51 | 51.0% | -10.1% |
| gates_passed>=3 | 51 | 51.0% | -10.1% |
| gates_passed>=4 | 51 | 51.0% | -10.1% |
| gates_passed>=5 | 51 | 51.0% | -10.1% |
| gates_passed>=6 | 51 | 51.0% | -10.1% |
| gates_passed>=7 | 41 | 46.3% | -15.1% |
| gates_passed>=8 | 13 | 38.5% | -13.1% |
| gates_passed>=9 | 0 | — | — |
| gates_passed>=10 | 0 | — | — |

### by_event (top/bottom by n)

| event | n | win% | ROI net |
|---|---|---|---|
| MK-KXNBAGAME-26DEC28CLEBOS | 5 | 60.0% | +3.4% |
| MK-KXNBAGAME-26DEC28MINDEN | 5 | 40.0% | -29.4% |
| MK-KXNBAGAME-26DEC26DETCHI | 4 | 50.0% | -4.7% |
| MK-KXNBAGAME-26DEC27INDDEN | 4 | 50.0% | -4.9% |
| MK-KXNBAGAME-26DEC27MEMLAL | 4 | 50.0% | -6.8% |
| MK-KXNBAGAME-26DEC27PORDET | 4 | 50.0% | -5.6% |
| MK-KXNBAGAME-26DEC26CHAATL | 3 | 33.3% | -41.1% |
| MK-KXNBAGAME-26DEC26MEMLAC | 3 | 66.7% | +9.4% |
| MK-KXNBAGAME-26DEC26PHXDAL | 3 | 66.7% | +15.6% |
| MK-KXNBAGAME-26DEC26TORORL | 3 | 66.7% | +19.7% |
| MK-KXNBAGAME-26DEC27CHAMIA | 3 | 33.3% | -42.0% |
| MK-KXNBAGAME-26DEC27MILORL | 3 | 66.7% | +9.9% |
| MK-KXNBAGAME-26DEC27OKCHOU | 3 | 33.3% | -43.9% |
| MK-KXNBAGAME-26DEC27PHILAC | 3 | 66.7% | +9.2% |
| MK-KXNBAGAME-26DEC25OKCMIN | 1 | 0.0% | -100.0% |

## Calibration (settled signals, Brier: lower is better)

| set | n | Brier model | Brier market |
|---|---|---|---|
| all | 63 | 0.206877 | 0.212073 |
| BET | 12 | 0.217165 | 0.223667 |
| REJECT | 51 | 0.204457 | 0.209345 |

## 5. Execution-adjusted view

- Fill rate: +89.1% of ordered contracts (424/476); unfilled notional $21.96.
- Fees: known (exchange-reported) $0.0000; assumed-taker scenario on filled qty $4.1836.
- Signal->limit price drift over 32 linked trades: mean abs $0.046875 (mean signed $-0.030625, max $0.47). held-side signal quote vs whole-cent limit actually sent (tick rounding explains ~$0.005; larger gaps are real drift). Historical bid/ask spread at entry is not stored (instrumentation gap)

## Data coverage by category — what can actually be evaluated?

EVALUABLE = ≥30 settled counterfactual signals across ≥10 distinct events. Market rows/resolutions alone do not make a category evaluable.

| category | markets | live book | resolutions | settled signals | events | evaluable? |
|---|---|---|---|---|---|---|
| NBA | 26725 | 1638 | 649 | 63 | 16 | YES |
| NFL | 13631 | 681 | 635 | 0 | 0 | no — collect more |
| NCAA Football | 2059 | 44 | 565 | 0 | 0 | no — collect more |
| NCAA Men's Basketball | 4884 | 71 | 622 | 0 | 0 | no — collect more |
| NCAA Women's Basketball | 2440 | 20 | 634 | 0 | 0 | no — collect more |
| Weather | 1329 | 77 | 40 | 0 | 0 | no — collect more |
| Culture | 381 | 4 | 0 | 0 | 0 | no — collect more |
| Elections/Politics | 0 | 0 | 0 | 0 | 0 | no — collect more |
| Mentions | 45 | 8 | 0 | 0 | 0 | no — collect more |
| Economics | 7940 | 3711 | 868 | 0 | 0 | no — collect more |
| Commodities | 1086 | 49 | 0 | 0 | 0 | no — collect more |
| Crypto | 6916 | 78 | 137 | 0 | 0 | no — collect more |
| Finance | 6018 | 137 | 0 | 0 | 0 | no — collect more |
| Companies | 0 | 0 | 0 | 0 | 0 | no — collect more |
| Other | 5274 | 226 | 494 | 0 | 0 | no — collect more |

## Reconciliation

- Live signal settle-status counts: `{"seed_excluded": 128, "settled": 63, "unresolved_no_evidence": 160}` (settled=63).
- roi_dataset snapshot settle-status counts match live recompute exactly.
- trades table has 32 rows but ledger has 19 demo_order entries — trades inserted by non-pipeline paths (legacy session packs) lack the hash-chained demo_order entry. Flagged, not hidden: fill evidence for those rows is tiered accordingly.
- Fee-convention bridge on the same settled set: canonical ROI **-5.1%** vs legacy roi_rank convention **-5.2%**. roi_rank (ROI_RANKING.md) deducts the UNROUNDED assumed fee 0.07*p*(1-p) and divides by price-only cost; signal_roi deducts the centicent-ceiled published fee and divides by price+fee. Same signals, same wins — different denominator and fee rounding explain the historical -5.2% vs -5.1% gap. Canonical = published fee, cost incl. fee (this report).

## Method & reproducibility

- Spec `AUTHORITATIVE_ROI_v1`. Fee model: published Kalshi taker fee ceil(0.07*C*p*(1-p)) to centicent (kalshi_fees__sh22b68fa5); actual-trade fees deducted only when exchange-reported in fill records.
- Settlement evidence: frozen settlement_replay resolver (S1 Kalshi resolution > S3 main-DB final > S2 ESPN finals DB; seed and lookahead excluded).
- Bonferroni family size 10 (groups with n≥10); small-n groups are printed but must not be read as edges.
- Reproduce: `python -m savehumanity.authoritative_roi` (writes this file + JSON); `--check` recomputes and compares fingerprints without writing.
