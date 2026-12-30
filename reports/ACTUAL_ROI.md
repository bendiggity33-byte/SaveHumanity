# SaveHumanity authoritative ROI — actual vs counterfactual (never blended)

Generated: `2026-12-30T07:22:15.192217+00:00` · DB sha256 `a831d04885894e46a8997da6d400a35683bbedbdf9dbcc4332b1bb5a6da47d29` · fill columns present: **False**

> ⚠️ DB predates filled_contracts/fill-price/fee columns: fills for legacy executed/filled/settled/closed rows are INFERRED from status (basis flagged per trade); unfilled statuses count as zero fills.

> **Separation rule:** ACTUAL (exchange-confirmed fills) and COUNTERFACTUAL (hypothetical full-fill) figures are reported in separate sections and are never combined into one profitability number.

## 1. ACTUAL — exchange-confirmed fills only

Realized PnL over CONFIRMED FILLED quantity only, settled/closed real trades. Gross uses stored settlement economics (recomputed from outcome for settled rows); fees are published-schedule taker ESTIMATES (maker default 0).

| all fill-confirmed | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 5 | 163.0 | +40.0% | 5.95 | 1.0202 | 4.93 | 14.71 | +33.5% | 0.0302 |

| clean subset (no provenance defects) | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 2 | 139.0 | +50.0% | 7.71 | 0.4910 | 7.22 | 7.40 | +97.5% | 0.0519 |


Clean subset excludes flagged trades: {'EXIT_NO_EXCHANGE_ORDER': 1, 'LEGACY_INFERRED_FILL': 3, 'REJECT_LINKED': 2}

### Actual breakdowns (all fill-confirmed)

| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-9531E0EA-integrated-cycle-v1 | 2 | +0.0% | -2.74 | -55.2% | -0.1525 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 2 | +50.0% | -1.05 | -21.8% | -0.0080 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 1 | +100.0% | 8.73 | +178.1% | 0.6234 |


| category | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| NBA | 5 | +40.0% | 4.93 | +33.5% | 0.0302 |


| league | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| NBA | 3 | +66.7% | 7.67 | +78.8% | 0.0529 |
| unknown | 2 | +0.0% | -2.74 | -55.2% | -0.1525 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 2 | +0.0% | -4.00 | -80.4% | -0.0290 |
| 0.30-0.50 | 2 | +100.0% | 9.18 | +126.8% | 0.4591 |
| 0.50-0.70 | 1 | +0.0% | -0.26 | -10.2% | -0.0510 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 7 | 2 | +0.0% | -2.74 | -55.2% | -0.1525 |
| 9 | 3 | +66.7% | 7.67 | +78.8% | 0.0529 |


### Actual trades

| trade | ticker | decision | status | ordered | filled | fill basis | gross $ | flags |
|---:|---|---|---|---:|---:|---|---:|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | BET | closed | 125 | 125 | legacy_realized_status | -1.25 | LEGACY_INFERRED_FILL |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | BET | closed | 6 | 6 | legacy_realized_status | 0.66 | EXIT_NO_EXCHANGE_ORDER, LEGACY_INFERRED_FILL |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | BET | closed | 14 | 14 | legacy_realized_status | 8.96 | LEGACY_INFERRED_FILL |
| 21 | KXNBAGAME-26DEC31ORLIND-IND | REJECT | closed | 5 | 5 | legacy_realized_status | -0.08 | LEGACY_INFERRED_FILL, REJECT_LINKED |
| 24 | KXNBAGAME-26DEC28MINDEN-DEN | REJECT | closed | 13 | 13 | legacy_realized_status | -2.34 | LEGACY_INFERRED_FILL, REJECT_LINKED |

## 2. COUNTERFACTUAL — accepted (BET) signals

HYPOTHETICAL: BET signals held to resolution at the signal price, full fill assumed, taker fee estimated. Not executed PnL.

| counterfactual | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 12 | 12.0 | +41.7% | 1.44 | 0.1674 | 1.27 | 3.73 | +34.1% | 0.1060 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 11 | +36.4% | 0.64 | +19.0% | 0.0581 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 1 | +100.0% | 0.63 | +173.2% | 0.6340 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 6 | +16.7% | -0.40 | -28.5% | -0.0665 |
| 0.30-0.50 | 6 | +66.7% | 1.67 | +71.8% | 0.2786 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 10 | 1 | +0.0% | -0.43 | -100.0% | -0.4270 |
| 8 | 3 | +33.3% | 0.04 | +3.7% | 0.0118 |
| 9 | 8 | +50.0% | 1.66 | +71.2% | 0.2080 |


## 3. COUNTERFACTUAL — rejected signals

HYPOTHETICAL: signals the gates REJECTED, held to resolution at the signal price. Gate opportunity cost, not executed PnL.

| counterfactual | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 51 | 51.0 | +51.0% | -2.14 | 0.7850 | -2.92 | 28.92 | -10.1% | -0.0574 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 48 | +52.1% | -2.21 | -8.1% | -0.0461 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 3 | +33.3% | -0.71 | -41.5% | -0.2370 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 5 | +0.0% | -1.37 | -100.0% | -0.2735 |
| 0.30-0.50 | 15 | +33.3% | -1.23 | -19.7% | -0.0820 |
| 0.50-0.70 | 19 | +63.2% | -0.12 | -1.0% | -0.0064 |
| 0.70-0.90 | 12 | +75.0% | -0.21 | -2.2% | -0.0172 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 6 | 10 | +70.0% | 0.45 | +6.9% | 0.0454 |
| 7 | 28 | +50.0% | -2.63 | -15.8% | -0.0938 |
| 8 | 13 | +38.5% | -0.75 | -13.1% | -0.0579 |


## 4. EXECUTION-ADJUSTED bridge (accepted → actual)

Bridge between the accepted-signal counterfactual and actuals on the trades that were attempted. The fill-rate-adjusted EV is a MODEL adjustment, clearly labelled; the sized-vs-actual gap is MEASURED on those trades.

- BET-linked real trades: **20**, ordered **406** ctr, confirmed filled **401** ctr → fill rate **+98.8%**
- Partial-fill trades: **0** · unfilled open orders: **10**
- Counterfactual EV/contract (net of est. taker fee): **0.1060** → fill-rate-adjusted (modelled): **0.1047**
- As-sized counterfactual on attempted signals: gross **12.55** vs actual gross on those trades **8.37** → measured execution gap **4.18**
- Estimated fee drag: **17.15%** of actual gross

## 5. RECONCILIATION — how the old headline differed, and what is owed

- Trades: 32 total, 0 synthetic excluded. Lifecycle (real): {'EXITED_CLOSED': 5, 'FILLED_OPEN': 17, 'SUBMITTED_UNFILLED': 10}.
- Fill-confirmed realized gross: **5.95**; clean subset: **7.71**.
- Trades linked to REJECTED signals (old-path contamination): **12** [18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32] (stored PnL -2.42).
- Exits booked with NO exchange sell order: **[2]**.
- Settled rows lacking a settlements-table row: **[]** · duplicate settlements: **none** (0 settlements rows total).
- Settleable backlog (filled, exchange-resolved, not yet settled): **8** trades worth **2.29** at filled quantity — a settlement run will book these; they are NOT in section 1 yet.
- Signals: 351 total; resolution counts {'resolved_BET': 12, 'resolved_REJECT': 51, 'synthetic': 64, 'unresolved_or_unsupported:unresolved': 224}.
- Flag counts (real trades): {'EXIT_NO_EXCHANGE_ORDER': 1, 'LEGACY_INFERRED_FILL': 22, 'REJECT_LINKED': 12}.

## Method notes

- Actual = confirmed filled quantity only (order_lifecycle). Accepted/submitted orders book zero PnL.
- Fees are published-schedule taker ESTIMATES (maker default 0), labelled est everywhere.
- Counterfactuals assume full fill at the signal price; they are hypothetical by construction.
- Synthetic fixtures excluded by reports.is_synthetic_trade + '-SEED-' ticker rule; counted in reconciliation.
- Look-ahead resolution evidence (settlement_ts before signal ts) excluded from counterfactuals and counted.
- roi_rank.py and signal_roi.py remain research ranking tools over counterfactual signal value; this report is the profitability authority.
