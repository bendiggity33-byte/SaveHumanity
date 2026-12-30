# Trade reconciliation — three separate books

> Hypothetical profitability is never actual trading profitability. Book 1 is the only realised demo-account money; Book 2 is counterfactual (1 contract, no order implied); Book 3 is a historical backtest. Fill prices are locally recorded limit prices — fills-API verification is unavailable from the sandbox and labelled UNVERIFIED, not fabricated.

- Trades total: 32; buckets: open_filled_assumed=17, open_resting=10, settled_realized=5.
- Open exposure (sent orders only): $92.22.
- Settlements rows: 0 (0 trades duplicated).

## Book 1 — ACTUAL demo-account (settled, sent, booked)

- n=5 trades across 4 events; wins=2.
- stake=$14.71; gross PnL=$+5.95 (ROI 0.4045); fees=$0.75 {'recorded_fee_usd': 0, 'estimated_no_record': 5}; net PnL=$+5.20 (ROI 0.3535).
- max drawdown=$2.42; fills: UNVERIFIED_LOCAL_LIMIT_PRICE (fills API unreachable from sandbox).
- Resting/executed-but-unsettled orders are exposure above, NOT zero-PnL results, and contribute nothing to this book.

## Book 2 — COUNTERFACTUAL signal ROI (hypothetical)

- n=63 resolved signals across 16 events; wins=31.
- stake=$32.65; net PnL=$-1.65; ROI=-0.0506. Method: 1 contract at recorded price to resolution, net published fee (signal_roi rule); hypothetical — no order implied.

## Book 3 — Backtest

- {'status': 'NOT_COMPUTED_HERE', 'detail': 'see authoritative_report realized gate tournament; model-implied EV sweeps are not ROI'}

## Discrepancies

- **duplicate_open_same_ticker_side**: KXNBAGAME-26DEC29MIADAL-MIA side=yes trades [12, 19]
- **duplicate_open_same_ticker_side**: KXNBAGAME-26DEC31ORLIND-ORL side=yes trades [16, 22]
- **hedged_event_both_sides_open**: event KXNBAGAME-26DEC29CHIATL open both sides: no=[32]; yes=[31]
- **hedged_event_both_sides_open**: event KXNBAGAME-26DEC29LACIND open both sides: no=[30]; yes=[14, 29]
- **hedged_event_both_sides_open**: event KXNBAGAME-26DEC29MIADAL open both sides: no=[18]; yes=[12, 19]
- **open_after_resolution**: trade 3 KXNBAGAME-26DEC26PHXDAL-PHX status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 4 KXNBAGAME-26DEC26MEMLAC-LAC status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 5 KXNBAGAME-26DEC26CHAATL-CHA status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 6 KXNBAGAME-26DEC27PHILAC-LAC status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 7 KXNBAGAME-26DEC27CHAMIA-CHA status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 8 KXNBAGAME-26DEC27MILORL-MIL status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 9 KXNBAGAME-26DEC27OKCHOU-OKC status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution
- **open_after_resolution**: trade 10 KXNBAGAME-26DEC28CLEBOS-CLE status=executed bucket=open_filled_assumed but market resolved (result in market_resolutions) — unsettled past resolution

