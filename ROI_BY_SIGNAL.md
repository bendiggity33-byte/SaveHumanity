# ROI by signal, sport, event, and market

> Synthetic rows are mechanism tests only. Archived-DEMO rows have no verified fills. A blank/`—` ROI means no eligible settled sample; it never means zero percent ROI.

## Sport and event-type ROI

| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | Cost $ | PnL $ | ROI % | Win rate | Max DD $ | Risk/reward | Avg gates | Reliable n≥5 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Women's Basketball | 12 | 10 | 35.8677 | 22.1323 | 61.7052 | 90.00% | 4.7296 | 0.6311 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Men's Basketball | 12 | 11 | 31.2711 | 9.7289 | 31.1114 | 72.73% | 3.2932 | 0.8751 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NFL | 12 | 8 | 36.6907 | -6.6907 | -18.2355 | 50.00% | 15.0248 | 0.6610 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NBA | 12 | 7 | 42.7005 | -13.7005 | -32.0851 | 28.57% | 22.6993 | 1.2608 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Football | 12 | 8 | 36.8265 | -14.8265 | -40.2605 | 37.50% | 18.3447 | 0.6648 | 88.33% | yes |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | event_type | full_game_moneyline | 60 | 44 | 183.3566 | -3.3566 | -1.8307 | 59.09% | 22.1712 | 0.6647 | 88.33% | yes |

## Explicit category and market-type fields

The current frozen artifacts do not provide these labels for the non-sports Kalshi categories. No weather, culture, election, politics, mentions, crypto, economics, finance, commodity, company, technology, or science ROI is invented.

| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | ROI % | Reliable n≥5 |
|---|---|---|---|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | category | not_supplied | 60 | 44 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | market_type | not_supplied | 60 | 44 | — | no |

## Market/ticker ROI (settled signals)

Only tickers with at least one eligible settled paper trade are shown here; zero-trade tickers remain in the detailed JSON. Ticker rows are descriptive only and are not ranked; current one-trade ticker samples are not reliable evidence.

| Strategy | Evidence | Ticker | Evaluations | Settled | Cost $ | PnL $ | ROI % | Win rate | Max DD $ | Risk/reward | Reliable n≥5 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-030` | 1 | 1 | 4.9578 | 7.0422 | 142.0436 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-045` | 1 | 1 | 2.1888 | 2.8112 | 128.4358 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-059` | 1 | 1 | 2.2454 | 2.7546 | 122.6798 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-051` | 1 | 1 | 4.7759 | 5.2241 | 109.3850 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-040` | 1 | 1 | 2.3985 | 2.6015 | 108.4634 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-032` | 1 | 1 | 2.5114 | 2.4886 | 99.0906 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-050` | 1 | 1 | 2.1192 | 1.8808 | 88.7542 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-057` | 1 | 1 | 4.8148 | 4.1852 | 86.9234 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-003` | 1 | 1 | 2.1527 | 1.8473 | 85.8149 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-004` | 1 | 1 | 4.8552 | 4.1448 | 85.3685 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-006` | 1 | 1 | 10.2858 | 8.7142 | 84.7200 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-048` | 1 | 1 | 4.9628 | 4.0372 | 81.3503 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-044` | 1 | 1 | 2.2204 | 1.7796 | 80.1476 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-025` | 1 | 1 | 5.0299 | 3.9701 | 78.9295 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-018` | 1 | 1 | 5.0451 | 3.9549 | 78.3901 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-019` | 1 | 1 | 2.2800 | 1.7200 | 75.4369 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-055` | 1 | 1 | 2.3169 | 1.6831 | 72.6427 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-047` | 1 | 1 | 4.6576 | 3.3424 | 71.7610 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-060` | 1 | 1 | 2.4435 | 1.5565 | 63.6979 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-035` | 1 | 1 | 4.9139 | 3.0861 | 62.8039 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-049` | 1 | 1 | 2.4700 | 1.5300 | 61.9459 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-029` | 1 | 1 | 4.9699 | 3.0301 | 60.9695 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-042` | 1 | 1 | 4.9715 | 3.0285 | 60.9185 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-039` | 1 | 1 | 2.5515 | 1.4485 | 56.7722 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-010` | 1 | 1 | 4.7696 | 2.2304 | 46.7619 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-034` | 1 | 1 | 2.3830 | 0.6170 | 25.8942 | 100.00% | 0.0000 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-001` | 1 | 1 | 4.9395 | -4.9395 | -100.0000 | 0.00% | 4.9395 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-005` | 1 | 1 | 4.7296 | -4.7296 | -100.0000 | 0.00% | 4.7296 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-007` | 1 | 1 | 10.0661 | -10.0661 | -100.0000 | 0.00% | 10.0661 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-008` | 1 | 1 | 2.2840 | -2.2840 | -100.0000 | 0.00% | 2.2840 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-009` | 1 | 1 | 2.5850 | -2.5850 | -100.0000 | 0.00% | 2.5850 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-016` | 1 | 1 | 2.3286 | -2.3286 | -100.0000 | 0.00% | 2.3286 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-017` | 1 | 1 | 4.9587 | -4.9587 | -100.0000 | 0.00% | 4.9587 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-023` | 1 | 1 | 2.4253 | -2.4253 | -100.0000 | 0.00% | 2.4253 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-024` | 1 | 1 | 2.4281 | -2.4281 | -100.0000 | 0.00% | 2.4281 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-033` | 1 | 1 | 5.0197 | -5.0197 | -100.0000 | 0.00% | 5.0197 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-036` | 1 | 1 | 5.1410 | -5.1410 | -100.0000 | 0.00% | 5.1410 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-037` | 1 | 1 | 2.1379 | -2.1379 | -100.0000 | 0.00% | 2.1379 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-038` | 1 | 1 | 4.8432 | -4.8432 | -100.0000 | 0.00% | 4.8432 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-041` | 1 | 1 | 10.1430 | -10.1430 | -100.0000 | 0.00% | 10.1430 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-046` | 1 | 1 | 5.0867 | -5.0867 | -100.0000 | 0.00% | 5.0867 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-052` | 1 | 1 | 2.5727 | -2.5727 | -100.0000 | 0.00% | 2.5727 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-053` | 1 | 1 | 10.0938 | -10.0938 | -100.0000 | 0.00% | 10.0938 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-054` | 1 | 1 | 2.2827 | -2.2827 | -100.0000 | 0.00% | 2.2827 | — | no |

## Trade-level entry/exit, timing, and price movement

`—` means the frozen record did not supply the field. Settlement availability is not an exit fill.

| Strategy | Evidence | Ticker | League | Market | Side | Entry $ | Exit $ | Δ price $ | Entry time | Exit time | Result available | Seconds to close | Outcome | ROI eligible | Trade ROI % | EV/contract | PnL $ |
|---|---|---|---|---|---|---:|---:|---:|---|---|---|---:|---|---|---:|---:|---:|
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-001` | NBA | full_game_moneyline | yes | 0.3949 | — | — | 2026-11-01T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0866 | -4.9395 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-003` | NCAA Football | full_game_moneyline | yes | 0.5207 | — | — | 2026-11-05T19:00:00Z | — | — | 3600.0 | win | yes | 85.8149 | 0.0194 | 1.8473 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-004` | NCAA Men's Basketball | full_game_moneyline | yes | 0.5220 | — | — | 2026-11-07T17:00:00Z | — | — | 3600.0 | win | yes | 85.3685 | 0.0439 | 4.1448 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-005` | NCAA Women's Basketball | full_game_moneyline | yes | 0.4556 | — | — | 2026-11-09T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0894 | -4.7296 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-006` | NBA | full_game_moneyline | yes | 0.5239 | — | — | 2026-11-11T19:00:00Z | — | — | 3600.0 | win | yes | 84.7200 | 0.0779 | 8.7142 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-007` | NFL | full_game_moneyline | no | 0.4403 | — | — | 2026-11-13T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0538 | -10.0661 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-008` | NCAA Football | full_game_moneyline | yes | 0.5537 | — | — | 2026-11-15T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.2301 | -2.2840 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-009` | NCAA Men's Basketball | full_game_moneyline | yes | 0.4995 | — | — | 2026-11-17T19:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1996 | -2.5850 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-010` | NCAA Women's Basketball | full_game_moneyline | no | 0.6658 | — | — | 2026-11-19T17:00:00Z | — | — | 3600.0 | win | yes | 46.7619 | 0.0223 | 2.2304 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-016` | NBA | full_game_moneyline | yes | 0.4484 | — | — | 2026-12-01T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0701 | -2.3286 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-017` | NFL | full_game_moneyline | yes | 0.4336 | — | — | 2026-12-03T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0940 | -4.9587 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-018` | NCAA Football | full_game_moneyline | yes | 0.5432 | — | — | 2026-12-05T19:00:00Z | — | — | 3600.0 | win | yes | 78.3901 | 0.1494 | 3.9549 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-019` | NCAA Men's Basketball | full_game_moneyline | yes | 0.5527 | — | — | 2026-12-07T17:00:00Z | — | — | 3600.0 | win | yes | 75.4369 | 0.0686 | 1.7200 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-023` | NCAA Football | full_game_moneyline | yes | 0.3876 | — | — | 2026-12-15T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.2516 | -2.4253 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-024` | NCAA Men's Basketball | full_game_moneyline | yes | 0.4682 | — | — | 2026-12-17T19:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1260 | -2.4281 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-025` | NCAA Women's Basketball | full_game_moneyline | yes | 0.5415 | — | — | 2026-12-19T17:00:00Z | — | — | 3600.0 | win | yes | 78.9295 | 0.0235 | 3.9701 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-029` | NCAA Men's Basketball | full_game_moneyline | yes | 0.6045 | — | — | 2026-12-27T18:00:00Z | — | — | 3600.0 | win | yes | 60.9695 | 0.0943 | 3.0301 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-030` | NCAA Women's Basketball | full_game_moneyline | yes | 0.3964 | — | — | 2026-12-29T19:00:00Z | — | — | 3600.0 | win | yes | 142.0436 | 0.1026 | 7.0422 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-032` | NFL | full_game_moneyline | yes | 0.4848 | — | — | 2027-01-02T18:00:00Z | — | — | 3600.0 | win | yes | 99.0906 | 0.1286 | 2.4886 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-033` | NCAA Football | full_game_moneyline | yes | 0.4391 | — | — | 2027-01-04T19:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1593 | -5.0197 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-034` | NCAA Men's Basketball | full_game_moneyline | yes | 0.7824 | — | — | 2027-01-06T17:00:00Z | — | — | 3600.0 | win | yes | 25.8942 | 0.0251 | 0.6170 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-035` | NCAA Women's Basketball | full_game_moneyline | yes | 0.5974 | — | — | 2027-01-08T18:00:00Z | — | — | 3600.0 | win | yes | 62.8039 | 0.1100 | 3.0861 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-036` | NBA | full_game_moneyline | yes | 0.4966 | — | — | 2027-01-10T19:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0441 | -5.1410 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-037` | NFL | full_game_moneyline | yes | 0.5170 | — | — | 2027-01-12T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1194 | -2.1379 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-038` | NCAA Football | full_game_moneyline | yes | 0.4232 | — | — | 2027-01-14T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0334 | -4.8432 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-039` | NCAA Men's Basketball | full_game_moneyline | yes | 0.6214 | — | — | 2027-01-16T19:00:00Z | — | — | 3600.0 | win | yes | 56.7722 | 0.0723 | 1.4485 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-040` | NCAA Women's Basketball | full_game_moneyline | yes | 0.4623 | — | — | 2027-01-18T17:00:00Z | — | — | 3600.0 | win | yes | 108.4634 | 0.1784 | 2.6015 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-041` | NBA | full_game_moneyline | no | 0.3464 | — | — | 2027-01-20T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0546 | -10.1430 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-042` | NFL | full_game_moneyline | yes | 0.6047 | — | — | 2027-01-22T19:00:00Z | — | — | 3600.0 | win | yes | 60.9185 | 0.0471 | 3.0285 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-044` | NCAA Men's Basketball | full_game_moneyline | yes | 0.5377 | — | — | 2027-01-26T18:00:00Z | — | — | 3600.0 | win | yes | 80.1476 | 0.1332 | 1.7796 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-045` | NCAA Women's Basketball | full_game_moneyline | yes | 0.4207 | — | — | 2027-01-28T19:00:00Z | — | — | 3600.0 | win | yes | 128.4358 | 0.2081 | 2.8112 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-046` | NBA | full_game_moneyline | yes | 0.4070 | — | — | 2027-01-30T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.0613 | -5.0867 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-047` | NFL | full_game_moneyline | yes | 0.5650 | — | — | 2027-02-01T18:00:00Z | — | — | 3600.0 | win | yes | 71.7610 | 0.0906 | 3.3424 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-048` | NCAA Football | full_game_moneyline | yes | 0.5340 | — | — | 2027-02-03T19:00:00Z | — | — | 3600.0 | win | yes | 81.3503 | 0.0324 | 4.0372 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-049` | NCAA Men's Basketball | full_game_moneyline | yes | 0.6007 | — | — | 2027-02-05T17:00:00Z | — | — | 3600.0 | win | yes | 61.9459 | 0.1565 | 1.5300 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-050` | NCAA Women's Basketball | full_game_moneyline | yes | 0.5123 | — | — | 2027-02-07T18:00:00Z | — | — | 3600.0 | win | yes | 88.7542 | 0.2210 | 1.8808 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-051` | NBA | full_game_moneyline | no | 0.4602 | — | — | 2027-02-09T19:00:00Z | — | — | 3600.0 | win | yes | 109.3850 | 0.0305 | 5.2241 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-052` | NFL | full_game_moneyline | yes | 0.3067 | — | — | 2027-02-11T17:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1832 | -2.5727 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-053` | NCAA Football | full_game_moneyline | yes | 0.4872 | — | — | 2027-02-13T18:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.1054 | -10.0938 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-054` | NCAA Men's Basketball | full_game_moneyline | yes | 0.4393 | — | — | 2027-02-15T19:00:00Z | — | — | 3600.0 | loss | yes | -100.0000 | 0.2464 | -2.2827 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-055` | NCAA Women's Basketball | full_game_moneyline | yes | 0.5620 | — | — | 2027-02-17T17:00:00Z | — | — | 3600.0 | win | yes | 72.6427 | 0.2281 | 1.6831 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-057` | NFL | full_game_moneyline | yes | 0.5175 | — | — | 2027-02-21T19:00:00Z | — | — | 3600.0 | win | yes | 86.9234 | 0.0932 | 4.1852 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-059` | NCAA Men's Basketball | full_game_moneyline | yes | 0.4319 | — | — | 2027-02-25T18:00:00Z | — | — | 3600.0 | win | yes | 122.6798 | 0.1186 | 2.7546 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `PAPER-SYN-060` | NCAA Women's Basketball | full_game_moneyline | yes | 0.5940 | — | — | 2027-02-27T19:00:00Z | — | — | 3600.0 | win | yes | 63.6979 | 0.1961 | 1.5565 |

## Gate and execution audit

| Strategy | Evidence | BET / REJECT | Gates | Avg pass fraction | Failed gates | Quoted price fields (all decisions) | Exit price fields (all decisions) | Exit-time fields (all decisions) |
|---|---|---:|---:|---:|---|---|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 0 / 34 | 10 | 68.53% | {"EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} | 34/34 | 0/34 | 0/34 |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 0 / 34 | 10 | 64.41% | {"AGREEMENT": 14, "EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} | 34/34 | 0/34 | 0/34 |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 0 / 34 | 10 | 67.65% | {"AGREEMENT": 5, "EDGE_EV": 5, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 5} | 34/34 | 0/34 | 0/34 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 44 / 16 | 10 | 88.33% | {"AGREEMENT": 3, "EDGE_EV": 16, "LUCK_BAND": 35, "RISK_LIMITS": 16} | 60/60 | 0/60 | 0/60 |

## Gate-ablation status

**INSUFFICIENT_SAMPLE**: Only 0 actual settled picks with verified outcomes; 100 required before ablation conclusions or threshold proposals.

Input: {'records': 177, 'picks': 12, 'trade_records': 10, 'provenance_ok': 89, 'settled_picks': 0, 'verified_outcomes': 0, 'synthetic_or_seed_records': 88, 'recorded_pnl_without_settled_pick': 1, 'closed_or_early_exit_without_verified_outcome': 1}; requirements: {'fold_size': 25, 'min_settled_picks': 100, 'min_train': 50}. No new experiment was run.


## Source fingerprints

| Strategy | Evidence | Source | Result SHA-256 | Records SHA-256 | Strategy SHA-256 |
|---|---|---|---|---|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/result.json` | `c0fe90395b4b2e5c4c279eeb4dde7307e00fe9efee4d775a71d518354e19ff74` | `43746cb2497a939cda773748a8b135e64e596dead8e9738506cbeb039631fe96` | `197a5e7e12adeb4726a4081b8c1a6de854b178311344295462b4cb44b6667044` |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/result.json` | `59e490adb0ed85f31ef47c6355154a01190b3dc8d0da7e75127a7e6719a28db3` | `dc27f0528cf98eae792875db8824fe8b7f16749c355ec4ac5f3f12f5ee087db7` | `b33a8806ca949204b737b5ffe70567e2ca39b7d1aba0c17755a6d1ba0b78fb3a` |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/result.json` | `e17771ecdf2ab1ab7eb3db69ff6e09270415e03d4b90585459e3b14c0804c91e` | `f3ff03f8bd1df0fdb68d7b2685c23fa0c72fe8675af5c7d0dfa5387e5ebb5d90` | `14e6802831001cb5e85c171b6523689ac943ae3344a2c8640ae03e5192ced367` |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json` | `21f279a13761fff6ff4d60cd61785a343fd95f7e5c4c108c270d585af237d2bd` | `081cd8e6b406eb993ded8d3075dd211fc5b6b84ce291f249bbd8e5011ac3de67` | `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8` |
