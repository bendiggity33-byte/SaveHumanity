# WEATHER TRACKING (NWS revisions × Kalshi demo weather markets)

_Generated 2026-12-25T23:39:47Z UTC · event-time approximation flagged in lag rows_
- Weather markets seen: 51
- NWS snapshots written: 4
- Revision hourpoints (temp/PoP diffs): 0
- Revision batches logged (revisions.jsonl): 0
- Material prob-revision events logged (|shift|>=0.08): 0
- Model probs tracked this run / total: 48 / 72
- Probs skipped (no threshold / no valid hourpoint): 0 / 0
- OOS weather scoring (gate G5 feeder): {'n': 0, 'note': 'no resolved tracked markets yet'}
- Markets scanned: 1051

- Categories seen: {'(empty)': 1048, 'Climate and Weather': 3}
- Series seen (top): {'(empty)': 1048, 'KXWARMING': 1, 'KXERUPTSUPER': 1, 'KXEARTHQUAKECALIFORNIA': 1}
- Raw market payload keys: ['allowed_leg_misses', 'can_close_early', 'close_time', 'created_time', 'custom_strike', 'event_ticker', 'exchange_index', 'expected_expiration_time', 'expiration_value', 'is_provisional', 'last_price_dollars', 'latest_expiration_time', 'market_type', 'mve_collection_ticker', 'mve_selected_legs', 'no_ask_dollars', 'no_bid_dollars', 'no_sub_title', 'notional_value_dollars', 'open_interest_fp', 'open_time', 'previous_price_dollars', 'previous_yes_ask_dollars', 'previous_yes_bid_dollars', 'price_level_structure', 'price_ranges', 'result', 'rules_primary', 'rules_secondary', 'settlement_bounds_type', 'settlement_timer_seconds', 'status', 'strike_type', 'ticker', 'title', 'updated_time', 'volume_24h_fp', 'volume_fp', 'yes_ask_dollars', 'yes_ask_size_fp', 'yes_bid_dollars', 'yes_bid_size_fp', 'yes_sub_title']
- Subtitle samples (strike/bracket text as returned):
  - `KXHIGHNY-26DEC26-T51`: '52° or above'
  - `KXHIGHNY-26DEC26-T44`: '43° or below'
  - `KXHIGHNY-26DEC26-B50.5`: '50° to 51°'
  - `KXHIGHNY-26DEC26-B48.5`: '48° to 49°'
  - `KXHIGHNY-26DEC26-B46.5`: '46° to 47°'

- Note: KXWARMING-50: city not resolved from title (heuristic limit)
- Note: KXERUPTSUPER-0-50JAN01: city not resolved from title (heuristic limit)
- Note: KXEARTHQUAKECALIFORNIA-35: city not resolved from title (heuristic limit)
