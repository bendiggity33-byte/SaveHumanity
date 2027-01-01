# SaveHumanity authoritative ROI — actual vs counterfactual (never blended)

Generated: `2027-01-01T18:52:05.965108+00:00` · DB sha256 `af8089f3c9362855d87d896e1a3b0e94da9c017f5d7566d09a9bf6346b149c42` · fill columns present: **True**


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
| total | 23 | 23.0 | +26.1% | -0.64 | 0.3148 | -0.95 | 6.95 | -13.7% | -0.0415 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 12 | +33.3% | 0.30 | +8.2% | 0.0253 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 11 | +18.2% | -1.26 | -38.6% | -0.1144 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 14 | +7.1% | -2.29 | -69.6% | -0.1633 |
| 0.30-0.50 | 8 | +50.0% | 0.85 | +26.9% | 0.1061 |
| 0.50-0.70 | 1 | +100.0% | 0.48 | +93.2% | 0.4825 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 10 | 5 | +0.0% | -1.24 | -100.0% | -0.2481 |
| 8 | 9 | +22.2% | -0.89 | -30.8% | -0.0990 |
| 9 | 9 | +44.4% | 1.18 | +41.7% | 0.1307 |


## 3. COUNTERFACTUAL — rejected signals

HYPOTHETICAL: signals the gates REJECTED, held to resolution at the signal price. Gate opportunity cost, not executed PnL.

| counterfactual | n | contracts | win% | gross $ | fees est $ | net $ | stake $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 166 | 166.0 | +53.0% | -1.89 | 2.5813 | -4.47 | 92.47 | -4.8% | -0.0269 |


| strategy | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 77 | +51.9% | -3.08 | -7.1% | -0.0400 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 89 | +53.9% | -1.39 | -2.8% | -0.0156 |


| entry price | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 0.00-0.30 | 17 | +0.0% | -4.63 | -100.0% | -0.2723 |
| 0.30-0.50 | 42 | +26.2% | -6.66 | -37.7% | -0.1586 |
| 0.50-0.70 | 68 | +60.3% | 0.78 | +1.9% | 0.0115 |
| 0.70-0.90 | 39 | +92.3% | 6.04 | +20.2% | 0.1548 |


| gates passed | n | win% | net $ | ROI net | EV/ctr net |
|---|---:|---:|---:|---:|---:|
| 6 | 48 | +50.0% | -2.79 | -10.4% | -0.0582 |
| 7 | 76 | +57.9% | -1.01 | -2.2% | -0.0132 |
| 8 | 33 | +48.5% | -0.44 | -2.7% | -0.0134 |
| <6 | 9 | +44.4% | -0.23 | -5.5% | -0.0256 |


## 4. EXECUTION-ADJUSTED bridge (accepted → actual)

Bridge between the accepted-signal counterfactual and actuals on the trades that were attempted. The fill-rate-adjusted EV is a MODEL adjustment, clearly labelled; the sized-vs-actual gap is MEASURED on those trades.

- BET-linked real trades: **20**, ordered **406** ctr, confirmed filled **401** ctr → fill rate **+98.8%**
- Partial-fill trades: **0** · unfilled open orders: **10**
- Counterfactual EV/contract (net of est. taker fee): **-0.0415** → fill-rate-adjusted (modelled): **-0.0410**
- As-sized counterfactual on attempted signals: gross **-28.85** vs actual gross on those trades **8.37** → measured execution gap **-37.22**
- Estimated fee drag: **17.15%** of actual gross

## 5. RECONCILIATION — how the old headline differed, and what is owed

- Trades: 32 total, 0 synthetic excluded. Lifecycle (real): {'EXITED_CLOSED': 5, 'FILLED_OPEN': 17, 'SUBMITTED_UNFILLED': 10}.
- Fill-confirmed realized gross: **5.95**; clean subset: **7.71**.
- Trades linked to REJECTED signals (old-path contamination): **12** [18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32] (stored PnL -2.42).
- Exits booked with NO exchange sell order: **[2]**.
- Settled rows lacking a settlements-table row: **[]** · duplicate settlements: **none** (0 settlements rows total).
- Settleable backlog (filled, exchange-resolved, not yet settled): **17** trades worth **-34.26** at filled quantity — a settlement run will book these; they are NOT in section 1 yet.
- Signals: 351 total; resolution counts {'resolved_BET': 23, 'resolved_REJECT': 166, 'synthetic': 64, 'unresolved_or_unsupported:unresolved': 98}.
- Flag counts (real trades): {'EXIT_NO_EXCHANGE_ORDER': 1, 'LEGACY_INFERRED_FILL': 22, 'REJECT_LINKED': 12}.

## Method notes

- Actual = confirmed filled quantity only (order_lifecycle). Accepted/submitted orders book zero PnL.
- Fees are published-schedule taker ESTIMATES (maker default 0), labelled est everywhere.
- Counterfactuals assume full fill at the signal price; they are hypothetical by construction.
- Synthetic fixtures excluded by reports.is_synthetic_trade + '-SEED-' ticker rule; counted in reconciliation.
- Look-ahead resolution evidence (settlement_ts before signal ts) excluded from counterfactuals and counted.
- roi_rank.py and signal_roi.py remain research ranking tools over counterfactual signal value; this report is the profitability authority.
