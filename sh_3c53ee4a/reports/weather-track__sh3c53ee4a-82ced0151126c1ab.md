# WEATHER TRACKING (NWS revisions × Kalshi demo weather markets)

_Generated 2026-12-26T21:25:11Z UTC · event-time approximation flagged in lag rows_
- Weather markets seen: 51
- NWS snapshots written: 4
- Revision hourpoints (temp/PoP diffs): 0
- Revision batches logged (revisions.jsonl): 0
- Material prob-revision events logged (|shift|>=0.08): 0
- Model probs tracked this run / total: 48 / 168
- Probs skipped (no threshold / no valid hourpoint): 0 / 0
- OOS weather scoring (gate G5 feeder): {'n': 0, 'note': 'no resolved tracked markets yet'}
- Gate evaluations: 32 evaluated, 0 revision signals, 0 allows_trade, 29 persisted to candidates.jsonl
- Markets scanned: 1051

- Categories seen: {'(empty)': 1048, 'Climate and Weather': 3}
- Series seen (top): {'(empty)': 1048, 'KXWARMING': 1, 'KXERUPTSUPER': 1, 'KXEARTHQUAKECALIFORNIA': 1}
- Raw market payload keys: ['allowed_leg_misses', 'can_close_early', 'close_time', 'created_time', 'custom_strike', 'event_ticker', 'exchange_index', 'expected_expiration_time', 'expiration_value', 'is_provisional', 'last_price_dollars', 'latest_expiration_time', 'market_type', 'mve_collection_ticker', 'mve_selected_legs', 'no_ask_dollars', 'no_bid_dollars', 'no_sub_title', 'notional_value_dollars', 'open_interest_fp', 'open_time', 'previous_price_dollars', 'previous_yes_ask_dollars', 'previous_yes_bid_dollars', 'price_level_structure', 'price_ranges', 'result', 'rules_primary', 'rules_secondary', 'settlement_bounds_type', 'settlement_timer_seconds', 'status', 'strike_type', 'ticker', 'title', 'updated_time', 'volume_24h_fp', 'volume_fp', 'yes_ask_dollars', 'yes_ask_size_fp', 'yes_bid_dollars', 'yes_bid_size_fp', 'yes_sub_title']
- Subtitle samples (strike/bracket text as returned):
  - `KXHIGHNY-26DEC27-T53`: '54° or above'
  - `KXHIGHNY-26DEC27-T46`: '45° or below'
  - `KXHIGHNY-26DEC27-B52.5`: '52° to 53°'
  - `KXHIGHNY-26DEC27-B50.5`: '50° to 51°'
  - `KXHIGHNY-26DEC27-B48.5`: '48° to 49°'

| Ticker | City | Material revisions | Measured (6h window elapsed) | Median half-reaction (min) |
|---|---|---:|---:|---:|
| `KXHIGHCHI-26DEC26-B43.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC26-B45.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC26-T41` | chicago | 66 | 0 | None |
| `KXHIGHCHI-26DEC26-T48` | chicago | 7 | 0 | None |
| `KXHIGHCHI-26DEC27-B44.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC27-T42` | chicago | 62 | 0 | None |
| `KXHIGHLAX-26DEC26-T67` | los angeles | 15 | 0 | None |
| `KXHIGHLAX-26DEC26-T74` | los angeles | 8 | 0 | None |
| `KXHIGHLAX-26DEC27-T71` | los angeles | 11 | 0 | None |
| `KXHIGHLAX-26DEC27-T78` | los angeles | 2 | 0 | None |
| `KXHIGHMIA-26DEC26-T73` | miami | 57 | 0 | None |
| `KXHIGHMIA-26DEC26-T80` | miami | 3 | 0 | None |
| `KXHIGHMIA-26DEC27-T76` | miami | 28 | 0 | None |
| `KXHIGHNY-26DEC26-B48.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC26-T44` | new york | 80 | 0 | None |
| `KXHIGHNY-26DEC26-T51` | new york | 28 | 0 | None |
| `KXHIGHNY-26DEC27-B48.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC27-T46` | new york | 73 | 0 | None |
| `KXHIGHNY-26DEC27-T53` | new york | 8 | 0 | None |


## Gate evaluations this run (STRAT-WEATHER-REV v2)
- Evaluated 32 weather candidates (0 revision signals, 32 standing evaluations); persisted 29 to data/weather/candidates.jsonl (floor: revision signals + |model-mid|>=0.03).
- allows_trade (mandatory gates + >=75% + revision_signal): 0. Gate G5 needs n>=20 resolved OOS markets; currently n=0 — expect 0 until tracked sample resolves.

| Ticker | Kind | Side | Model p | Market mid | EV/$1 | Gates | Mandatory fails |
|---|---|---|---:|---:|---:|---:|---|
| `KXHIGHLAX-26DEC27-T71` | standing_evaluation | yes | 0.999 | 0.165 | 4.070 | 9/10 | - |
| `KXHIGHLAX-26DEC26-T67` | standing_evaluation | yes | 0.999 | 0.175 | 3.814 | 9/10 | - |
| `KXHIGHLAX-26DEC27-B71.5` | standing_evaluation | no | 0.001 | 0.405 | 0.629 | 9/10 | - |
| `KXHIGHMIA-26DEC27-B80.5` | standing_evaluation | no | 0.0029 | 0.405 | 0.625 | 9/10 | - |
| `KXHIGHCHI-26DEC27-B44.5` | standing_evaluation | no | 0.0029 | 0.370 | 0.370 | 9/10 | - |
| `KXHIGHNY-26DEC27-B46.5` | standing_evaluation | no | 0.1037 | 0.365 | 0.331 | 9/10 | - |
| `KXHIGHCHI-26DEC27-B46.5` | standing_evaluation | no | 0.001 | 0.215 | 0.244 | 9/10 | - |
| `KXHIGHNY-26DEC27-B48.5` | standing_evaluation | no | 0.1125 | 0.310 | 0.233 | 9/10 | - |
| `KXHIGHMIA-26DEC27-B82.5` | standing_evaluation | no | 0.001 | 0.105 | 0.097 | 9/10 | - |
| `KXHIGHCHI-26DEC26-T41` | standing_evaluation | yes | 0.8043 | 0.005 | 78.862 | 8/10 | - |
| `KXHIGHMIA-26DEC27-T76` | standing_evaluation | yes | 0.9234 | 0.035 | 11.627 | 8/10 | - |
| `KXHIGHMIA-26DEC26-T73` | standing_evaluation | yes | 0.6125 | 0.030 | 8.642 | 8/10 | - |

Rankings by city (event type):
| City | Evaluated | Revision signals | Mean gates passed | Best EV/$1 |
|---|---:|---:|---:|---:|
| chicago | 8 | 0 | 0.81 | 78.862 |
| new york | 8 | 0 | 0.80 | 6.087 |
| los angeles | 6 | 0 | 0.80 | 4.07 |
| miami | 10 | 0 | 0.79 | 11.627 |
- Note: KXWARMING-50: city not resolved from title (heuristic limit)
- Note: KXERUPTSUPER-0-50JAN01: city not resolved from title (heuristic limit)
- Note: KXEARTHQUAKECALIFORNIA-35: city not resolved from title (heuristic limit)
