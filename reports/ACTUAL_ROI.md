# SaveHumanity authoritative ROI — actual vs counterfactual (never blended)

Generated: `2026-12-30T16:00:03.320875+00:00` · DB sha256 `fb58ff409023e507ae4011bae70933f8448de2b81178aa1e387708b8d36b1652` · fill columns present: **False**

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
| total | 18 | 18.0 | +27.8% | -0.18 | 0.2461 | -0.43 | 5.43 | -7.8% | -0.0237 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 12 | +33.3% | 0.30 | +8.2% | 0.0253 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 6 | +16.7% | -0.73 | -42.2% | -0.1216 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 10 | +10.0% | -1.27 | -56.0% | -0.1275 |
| 0.30-0.50 | 8 | +50.0% | 0.85 | +26.9% | 0.1061 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 10 | 3 | +0.0% | -0.79 | -100.0% | -0.2623 |
| 8 | 6 | +16.7% | -0.82 | -44.9% | -0.1360 |
| 9 | 9 | +44.4% | 1.18 | +41.7% | 0.1307 |


## 3. COUNTERFACTUAL — rejected signals

HYPOTHETICAL: signals the gates REJECTED, held to resolution at the signal price. Gate opportunity cost, not executed PnL.

| counterfactual | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 123 | 123.0 | +52.8% | -1.60 | 1.9033 | -3.50 | 68.50 | -5.1% | -0.0285 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 77 | +51.9% | -3.08 | -7.1% | -0.0400 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 46 | +54.4% | -0.42 | -1.7% | -0.0092 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 12 | +0.0% | -3.30 | -100.0% | -0.2752 |
| 0.30-0.50 | 34 | +29.4% | -3.92 | -28.2% | -0.1153 |
| 0.50-0.70 | 47 | +59.6% | -0.36 | -1.3% | -0.0076 |
| 0.70-0.90 | 30 | +90.0% | 4.08 | +17.8% | 0.1360 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 6 | 32 | +53.1% | -0.67 | -3.8% | -0.0209 |
| 7 | 59 | +55.9% | -1.64 | -4.7% | -0.0278 |
| 8 | 25 | +48.0% | -0.69 | -5.5% | -0.0278 |
| <6 | 7 | +42.9% | -0.50 | -14.3% | -0.0715 |


## 4. EXECUTION-ADJUSTED bridge (accepted → actual)

Bridge between the accepted-signal counterfactual and actuals on the trades that were attempted. The fill-rate-adjusted EV is a MODEL adjustment, clearly labelled; the sized-vs-actual gap is MEASURED on those trades.

- BET-linked real trades: **20**, ordered **406** ctr, confirmed filled **401** ctr → fill rate **+98.8%**
- Partial-fill trades: **0** · unfilled open orders: **10**
- Counterfactual EV/contract (net of est. taker fee): **-0.0237** → fill-rate-adjusted (modelled): **-0.0234**
- As-sized counterfactual on attempted signals: gross **-14.26** vs actual gross on those trades **8.37** → measured execution gap **-22.63**
- Estimated fee drag: **17.15%** of actual gross

## 5. RECONCILIATION — how the old headline differed, and what is owed

- Trades: 32 total, 0 synthetic excluded. Lifecycle (real): {'EXITED_CLOSED': 5, 'FILLED_OPEN': 17, 'SUBMITTED_UNFILLED': 10}.
- Fill-confirmed realized gross: **5.95**; clean subset: **7.71**.
- Trades linked to REJECTED signals (old-path contamination): **12** [18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32] (stored PnL -2.42).
- Exits booked with NO exchange sell order: **[2]**.
- Settled rows lacking a settlements-table row: **[]** · duplicate settlements: **none** (0 settlements rows total).
- Settleable backlog (filled, exchange-resolved, not yet settled): **12** trades worth **-22.17** at filled quantity — a settlement run will book these; they are NOT in section 1 yet.
- Signals: 351 total; resolution counts {'resolved_BET': 18, 'resolved_REJECT': 123, 'synthetic': 64, 'unresolved_or_unsupported:unresolved': 146}.
- Flag counts (real trades): {'EXIT_NO_EXCHANGE_ORDER': 1, 'LEGACY_INFERRED_FILL': 22, 'REJECT_LINKED': 12}.

## Method notes

- Actual = confirmed filled quantity only (order_lifecycle). Accepted/submitted orders book zero PnL.
- Fees are published-schedule taker ESTIMATES (maker default 0), labelled est everywhere.
- Counterfactuals assume full fill at the signal price; they are hypothetical by construction.
- Synthetic fixtures excluded by reports.is_synthetic_trade + '-SEED-' ticker rule; counted in reconciliation.
- Look-ahead resolution evidence (settlement_ts before signal ts) excluded from counterfactuals and counted.
- roi_rank.py and signal_roi.py remain research ranking tools over counterfactual signal value; this report is the profitability authority.
