# WEATHER TRACKING (NWS revisions × Kalshi demo weather markets)

_Generated 2026-12-28T05:33:48Z UTC · event-time approximation flagged in lag rows_
- Weather markets seen: 39
- NWS snapshots written: 4
- Revision hourpoints (temp/PoP diffs): 1
- Revision batches logged (revisions.jsonl): 1
- Material prob-revision events logged (|shift|>=0.08): 0
- Model probs tracked this run / total: 36 / 348
- Probs skipped (no threshold / no valid hourpoint): 0 / 0
- OOS weather scoring (gate G5 feeder): {'n': 168, 'model_logloss': 0.9668, 'market_logloss': 0.2754, 'model_brier': 0.2077, 'market_brier': 0.0829, 'note': 'tracked model probs vs contemporaneous market mid, resolved outcomes only'}
- Gate evaluations: 24 evaluated, 0 revision signals, 0 allows_trade, 21 persisted to candidates.jsonl
- Markets scanned: 1039

- Categories seen: {'(empty)': 1036, 'Climate and Weather': 3}
- Series seen (top): {'(empty)': 1036, 'KXWARMING': 1, 'KXERUPTSUPER': 1, 'KXEARTHQUAKECALIFORNIA': 1}
- Raw market payload keys: ['allowed_leg_misses', 'can_close_early', 'close_time', 'created_time', 'custom_strike', 'event_ticker', 'exchange_index', 'expected_expiration_time', 'expiration_value', 'last_price_dollars', 'latest_expiration_time', 'market_type', 'mve_collection_ticker', 'mve_selected_legs', 'no_ask_dollars', 'no_bid_dollars', 'no_sub_title', 'notional_value_dollars', 'open_interest_fp', 'open_time', 'previous_price_dollars', 'previous_yes_ask_dollars', 'previous_yes_bid_dollars', 'price_level_structure', 'price_ranges', 'result', 'rules_primary', 'rules_secondary', 'settlement_bounds_type', 'settlement_timer_seconds', 'status', 'strike_type', 'ticker', 'title', 'updated_time', 'volume_24h_fp', 'volume_fp', 'yes_ask_dollars', 'yes_ask_size_fp', 'yes_bid_dollars', 'yes_bid_size_fp', 'yes_sub_title']
- Subtitle samples (strike/bracket text as returned):
  - `KXHIGHNY-26DEC28-T55`: '56° or above'
  - `KXHIGHNY-26DEC28-T48`: '47° or below'
  - `KXHIGHNY-26DEC28-B54.5`: '54° to 55°'
  - `KXHIGHNY-26DEC28-B52.5`: '52° to 53°'
  - `KXHIGHNY-26DEC28-B50.5`: '50° to 51°'

| Ticker | City | Material revisions | Measured (6h window elapsed) | Median half-reaction (min) |
|---|---|---:|---:|---:|
| `KXHIGHCHI-26DEC26-B43.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC26-B45.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC26-T41` | chicago | 66 | 0 | None |
| `KXHIGHCHI-26DEC26-T48` | chicago | 7 | 0 | None |
| `KXHIGHCHI-26DEC27-B44.5` | chicago | 2 | 0 | None |
| `KXHIGHCHI-26DEC27-T42` | chicago | 107 | 0 | None |
| `KXHIGHCHI-26DEC28-B45.5` | chicago | 1 | 0 | None |
| `KXHIGHCHI-26DEC28-T41` | chicago | 55 | 0 | None |
| `KXHIGHCHI-26DEC28-T48` | chicago | 6 | 0 | None |
| `KXHIGHLAX-26DEC26-T67` | los angeles | 15 | 0 | None |
| `KXHIGHLAX-26DEC26-T74` | los angeles | 8 | 0 | None |
| `KXHIGHLAX-26DEC27-T71` | los angeles | 15 | 0 | None |
| `KXHIGHLAX-26DEC27-T78` | los angeles | 2 | 0 | None |
| `KXHIGHLAX-26DEC28-T68` | los angeles | 6 | 0 | None |
| `KXHIGHMIA-26DEC26-T73` | miami | 57 | 0 | None |
| `KXHIGHMIA-26DEC26-T80` | miami | 3 | 0 | None |
| `KXHIGHMIA-26DEC27-T76` | miami | 51 | 0 | None |
| `KXHIGHMIA-26DEC28-B69.5` | miami | 1 | 0 | None |
| `KXHIGHMIA-26DEC28-T69` | miami | 84 | 0 | None |
| `KXHIGHMIA-26DEC28-T76` | miami | 23 | 0 | None |
| `KXHIGHNY-26DEC26-B48.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC26-T44` | new york | 80 | 0 | None |
| `KXHIGHNY-26DEC26-T51` | new york | 28 | 0 | None |
| `KXHIGHNY-26DEC27-B46.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC27-B48.5` | new york | 3 | 0 | None |
| `KXHIGHNY-26DEC27-B50.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC27-T46` | new york | 150 | 0 | None |
| `KXHIGHNY-26DEC27-T53` | new york | 13 | 0 | None |
| `KXHIGHNY-26DEC28-B48.5` | new york | 2 | 0 | None |
| `KXHIGHNY-26DEC28-B50.5` | new york | 1 | 0 | None |
| `KXHIGHNY-26DEC28-T48` | new york | 53 | 0 | None |


## Gate evaluations this run (STRAT-WEATHER-REV v2)
- Evaluated 24 weather candidates (0 revision signals, 24 standing evaluations); persisted 21 to data/weather/candidates.jsonl (floor: revision signals + |model-mid|>=0.03).
- allows_trade (mandatory gates + >=75% + revision_signal): 0. Gate G5 needs n>=20 resolved OOS markets; currently n=168 — expect 0 until tracked sample resolves.

| Ticker | Kind | Side | Model p | Market mid | EV/$1 | Gates | Mandatory fails |
|---|---|---|---:|---:|---:|---:|---|
| `KXHIGHLAX-26DEC28-T68` | standing_evaluation | yes | 0.999 | 0.045 | 18.813 | 9/10 | - |
| `KXHIGHCHI-26DEC27-T42` | standing_evaluation | yes | 0.9234 | 0.175 | 4.045 | 9/10 | - |
| `KXHIGHCHI-26DEC28-T41` | standing_evaluation | yes | 0.8043 | 0.245 | 2.145 | 9/10 | - |
| `KXHIGHMIA-26DEC28-B71.5` | standing_evaluation | no | 0.0205 | 0.450 | 0.700 | 9/10 | - |
| `KXHIGHNY-26DEC28-T48` | standing_evaluation | no | 0.3875 | 0.645 | 0.643 | 9/10 | - |
| `KXHIGHLAX-26DEC28-B72.5` | standing_evaluation | no | 0.001 | 0.425 | 0.595 | 9/10 | - |
| `KXHIGHMIA-26DEC28-B69.5` | standing_evaluation | no | 0.05 | 0.325 | 0.300 | 9/10 | - |
| `KXHIGHCHI-26DEC28-B43.5` | standing_evaluation | no | 0.0333 | 0.245 | 0.249 | 9/10 | - |
| `KXHIGHNY-26DEC28-B48.5` | standing_evaluation | no | 0.1125 | 0.260 | 0.153 | 9/10 | - |
| `KXHIGHLAX-26DEC28-B68.5` | standing_evaluation | no | 0.001 | 0.125 | 0.121 | 9/10 | - |
| `KXHIGHMIA-26DEC28-T69` | standing_evaluation | yes | 0.8735 | 0.050 | 7.172 | 8/10 | - |
| `KXHIGHLAX-26DEC27-T71` | standing_evaluation | yes | 0.999 | 0.070 | 5.576 | 8/10 | - |

Rankings by city (event type):
| City | Evaluated | Revision signals | Mean gates passed | Best EV/$1 |
|---|---:|---:|---:|---:|
| miami | 4 | 0 | 0.85 | 7.172 |
| los angeles | 7 | 0 | 0.81 | 18.813 |
| new york | 5 | 0 | 0.80 | 0.643 |
| chicago | 8 | 0 | 0.80 | 4.045 |

## OOS diagnosis (variant scoring over persisted tracks)

- all_rows (current G5 definition): n=168, model log-loss 0.9668 vs market 0.2754 (diff 0.6914)
- latest_per_market (deduped): n=48, model 0.849 vs market 0.2643 (diff 0.5847)
- daymax_latest (daily-extreme recomputation): n=0, model n/a vs market n/a (diff n/a; excluded 48 without day aggregate)
- by direction (mean model-market log-loss diff): {'above': {'n': 40, 'mean_diff': -0.0863}, 'below': {'n': 32, 'mean_diff': 1.981}, 'interval': {'n': 96, 'mean_diff': 0.5854}}
- by lead time: {'12-36h': {'n': 36, 'mean_diff': 0.737}, '<12h': {'n': 132, 'mean_diff': 0.6789}}
- Diagnosis only; G5 definition unchanged until preregistration amendment.

## Forecast calibration (IMP-06: forecast − observed day extremes)
- chicago: n=1 days, bias_max -8.0°F sd_max None°F, bias_min -0.4°F sd_min None°F (config sd=3.5°F)
- los angeles: n=1 days, bias_max -15.6°F sd_max None°F, bias_min 6.0°F sd_min None°F (config sd=3.5°F)
- miami: n=1 days, bias_max -3.8°F sd_max None°F, bias_min 6.0°F sd_min None°F (config sd=3.5°F)
- new york: n=1 days, bias_max 3.0°F sd_max None°F, bias_min 13.0°F sd_min None°F (config sd=3.5°F)
- Note: KXWARMING-50: city not resolved from title (heuristic limit)
- Note: KXERUPTSUPER-0-50JAN01: city not resolved from title (heuristic limit)
- Note: KXEARTHQUAKECALIFORNIA-35: city not resolved from title (heuristic limit)
