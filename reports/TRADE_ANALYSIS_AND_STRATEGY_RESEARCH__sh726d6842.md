# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 (session arena/726d6842)

_Generated 2026-12-28T07:15:41.757250+00:00 · Preregistration frozen before analysis: `strategies/prereg_sh726d6842/prereg_kalshi4_726d6842__v1.json` (sha256 in sidecar). Canonical frozen strategies/gates unchanged by this session. Kalshi DEMO only._

## 0. Provenance & honesty box
- Kalshi resolutions loaded: **972** finalized tickers; ESPN finals loaded: **80**.
- Kalshi DEMO auth in this environment: `{"authenticated": false, "reason": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in this environment (secrets live in GitHub Actions; see workflow). No order attempted."}`
- DB counts: `{"markets": 37472, "price_ticks": 36774, "price_moves": 4244, "signals": 243, "validation_gates": 2430, "trades": 17, "settlements": 0, "market_resolutions": 600, "games": 41}`
- SEED_SYNTHETIC rows are **never** settled and never count toward ROI. Counterfactual (rejected-signal) results are labelled CF; they measure threshold policy on identical signals, not live performance.
- Fee model: taker fee `ceil(0.07·C·P·(1−P))` to the cent (VERIFY vs primary schedule; parallel session #274 owns the official fee module). Gross and net ROI are both reported.

## 1. Settlement bridge — the 8 resting demo trades (PO S23)
| # | Ticker | Status | Tier | Contracts @ price | Outcome | Gross PnL | Fee | Net PnL | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | closed | DUAL_SOURCE | 125 @ $0.02 | LOSE | $-2.50 | $0.18 | $-2.68 | Kalshi=no ESPN=no PHI 126 @ LAL 104 (2026-12-25T22:00Z, ESPN scoreboard (league-official feed)) |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | closed | DUAL_SOURCE | 6 @ $0.39 | WIN | $3.66 | $0.10 | $3.56 | Kalshi=yes ESPN=yes OKC 114 @ MIN 107 (2026-12-26T01:00Z, ESPN scoreboard (league-official feed)) |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | executed | DUAL_SOURCE | 6 @ $0.36 | LOSE | $-2.16 | $0.10 | $-2.26 | Kalshi=no ESPN=no PHX 109 @ DAL 117 (2026-12-27T01:00Z, ESPN scoreboard (league-official feed)) |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | executed | DUAL_SOURCE | 10 @ $0.25 | LOSE | $-2.50 | $0.14 | $-2.64 | Kalshi=no ESPN=no MEM 122 @ LAC 100 (2026-12-27T03:30Z, ESPN scoreboard (league-official feed)) |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | executed | DUAL_SOURCE | 6 @ $0.37 | WIN | $3.78 | $0.10 | $3.68 | Kalshi=yes ESPN=yes CHA 111 @ ATL 107 (2026-12-26T20:30Z, ESPN scoreboard (league-official feed)) |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | executed | ESPN_ONLY | 8 @ $0.29 | LOSE | $-2.32 | $0.12 | $-2.44 | Kalshi=None ESPN=no PHI 119 @ LAC 117 (2026-12-28T02:00Z, ESPN scoreboard (league-official feed)) |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | executed | DUAL_SOURCE | 7 @ $0.35 | WIN | $4.55 | $0.12 | $4.43 | Kalshi=yes ESPN=yes CHA 129 @ MIA 123 (2026-12-27T23:00Z, ESPN scoreboard (league-official feed)) |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | executed | DUAL_SOURCE | 9 @ $0.27 | LOSE | $-2.43 | $0.13 | $-2.56 | Kalshi=no ESPN=no MIL 92 @ ORL 113 (2026-12-27T23:00Z, ESPN scoreboard (league-official feed)) |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | executed | DUAL_SOURCE | 8 @ $0.29 | WIN | $5.68 | $0.12 | $5.56 | Kalshi=yes ESPN=yes OKC 119 @ HOU 102 (2026-12-27T20:30Z, ESPN scoreboard (league-official feed)) |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | executed | UNSETTLED_NO_SOURCE | 11 @ $0.21 | — | — | — | — | Kalshi=None ESPN=None |
| 11 | `KXNBAGAME-26DEC28MINDEN-MIN` | executed | UNSETTLED_NO_SOURCE | 14 @ $0.35 | — | — | — | — | Kalshi=None ESPN=None |
| 12 | `KXNBAGAME-26DEC29MIADAL-MIA` | executed | UNSETTLED_NO_SOURCE | 10 @ $0.47 | — | — | — | — | Kalshi=None ESPN=None |
| 13 | `KXNBAGAME-26DEC29PHISAC-SAC` | executed | UNSETTLED_NO_SOURCE | 20 @ $0.24 | — | — | — | — | Kalshi=None ESPN=None |
| 14 | `KXNBAGAME-26DEC29LACIND-LAC` | executed | UNSETTLED_NO_SOURCE | 40 @ $0.25 | — | — | — | — | Kalshi=None ESPN=None |
| 15 | `KXNBAGAME-26DEC31MILATL-MIL` | executed | UNSETTLED_NO_SOURCE | 17 @ $0.28 | — | — | — | — | Kalshi=None ESPN=None |
| 16 | `KXNBAGAME-26DEC31ORLIND-ORL` | executed | UNSETTLED_NO_SOURCE | 10 @ $0.50 | — | — | — | — | Kalshi=None ESPN=None |
| 17 | `KXNBAGAME-26DEC31LACCLE-LAC` | executed | UNSETTLED_NO_SOURCE | 40 @ $0.25 | — | — | — | — | Kalshi=None ESPN=None |

**Settled this bridge: n=7, wins=3 (42.86%), gross $4.60, net $3.77, ROI net 22.99%, max drawdown $4.90. Contract-weighted breakeven 0.3191, mean-trade breakeven 0.327, Wilson95 [0.1582, 0.7495], Poisson-binomial test {'expected_wins_at_breakeven': 2.289, 'z': 0.576, 'p_one_sided': 0.28244}. Two canonically CLOSED (exited) trades are excluded from this settlement summary — their realized exit PnL is in the canonical report; counting both exit and settlement would double-count.
- **Assumed-held caveat:** canonical pipeline treats open/resting/executed demo orders as held positions. `executed` in the freshest DB implies a fill was recorded by the live pipeline; `resting` fills remain unverified offline. Live Actions reconciliation (order-status read) must confirm fills before this PnL is booked against the demo account. Settlement here is as-if-held.

## 2. Gate-count ablation k=0..10 (counterfactual, frozen signals)
Every stored kalshi_demo signal settled at its stored price/units (rejected 0-unit signals at preregistered Low 0.25u). 'Plain' = gates_passed ≥ k. 'Hard' additionally requires PROVENANCE and RISK_LIMITS passed (canonical hard gates).

| k (min gates) | n | Wins | Win% | Cost $ | Net PnL $ | ROI net % | ROI gross % | EV/contract net | MaxDD $ | Wilson95 | Beats breakeven? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 1 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 2 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 3 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 4 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 5 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 6 | 35 | 17 | 48.57% | 80.34 | 1.62 | 2.02% | 5.80% | 0.00535 | 7.53 | [0.33, 0.6443] | False |
| 7 | 28 | 12 | 42.86% | 64.82 | 0.51 | 0.79% | 4.91% | 0.00182 | 10.14 | [0.2651, 0.6093] | False |
| 8 | 14 | 7 | 50.00% | 33.59 | 10.75 | 32.00% | 36.95% | 0.04931 | 4.9 | [0.268, 0.732] | False |
| 9 | 6 | 3 | 50.00% | 14.47 | 3.78 | 26.12% | 31.31% | 0.02363 | 2.68 | [0.1876, 0.8124] | False |
| 10 | 1 | 0 | 0.00% | 2.46 | -2.57 | -104.47% | -100.00% | -0.42833 | 2.57 | [0.0, 0.7934] | False |

Hard-gate variant:

| k | n (hard ok) | Win% | Net PnL $ | ROI net % |
|---|---|---|---|---|
| 0 | 9 | 44.44% | 4.52 | 21.14% |
| 1 | 9 | 44.44% | 4.52 | 21.14% |
| 2 | 9 | 44.44% | 4.52 | 21.14% |
| 3 | 9 | 44.44% | 4.52 | 21.14% |
| 4 | 9 | 44.44% | 4.52 | 21.14% |
| 5 | 9 | 44.44% | 4.52 | 21.14% |
| 6 | 9 | 44.44% | 4.52 | 21.14% |
| 7 | 9 | 44.44% | 4.52 | 21.14% |
| 8 | 9 | 44.44% | 4.52 | 21.14% |
| 9 | 6 | 50.00% | 3.78 | 26.12% |
| 10 | 1 | 0.00% | -2.57 | -104.47% |

**Promotion rule check (preregistered):** a k-variant needs n≥30 settled CF, net ROI>0, Wilson lower bound > breakeven. See table; canonical live threshold (≥8/10 + hard gates) is **not** changed by this session regardless of CF outcome.

## 3. Strategy leaderboard
### Counterfactual by strategy
| Strategy | n | Win% | ROI net % | EV/contract | MaxDD $ |
|---|---|---|---|---|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 35 | 48.57% | 2.02% | 0.00535 | 7.53 |

### Counterfactual by category / by original decision
- By category: `{"NBA": {"n": 35, "wins": 17, "win_rate": 0.4857, "wilson95": [0.33, 0.6443], "cost_usd": 80.34, "fees_usd": 3.04, "contracts": 303, "pnl_gross_usd": 4.66, "pnl_net_usd": 1.62, "roi_gross_pct": 5.8, "roi_net_pct": 2.02, "ev_per_contract_net": 0.00535, "breakeven_win_rate_net_contract_weighted": 0.2752, "breakeven_mean_trade_prob": 0.5101, "poisson_binomial_test": {"expected_wins_at_breakeven": 17.853, "z": -0.313, "p_one_sided": 0.62269}, "wilson_beats_mean_breakeven": false, "p_value_vs_breakeven": 0.00643, "max_drawdown_usd": 7.53}}`
- By decision: `{"BET": {"n": 9, "wins": 4, "win_rate": 0.4444, "wilson95": [0.1888, 0.7333], "cost_usd": 21.38, "fees_usd": 1.1, "contracts": 183, "pnl_gross_usd": 5.62, "pnl_net_usd": 4.52, "roi_gross_pct": 26.29, "roi_net_pct": 21.14, "ev_per_contract_net": 0.0247, "breakeven_win_rate_net_contract_weighted": 0.1228, "breakeven_mean_trade_prob": 0.3156, "poisson_binomial_test": {"expected_wins_at_breakeven": 2.84, "z": 0.859, "p_one_sided": 0.19509}, "wilson_beats_mean_breakeven": false, "p_value_vs_breakeven": 0.01719, "max_drawdown_usd": 4.9}, "REJECT": {"n": 26, "wins": 13, "win_rate": 0.5, "wilson95": [0.3206, 0.6794], "cost_usd": 58.96, "fees_usd": 1.94, "contracts": 120, "pnl_gross_usd": -0.96, "pnl_net_usd": -2.9, "roi_gross_pct": -1.63, "roi_net_pct": -4.92, "ev_per_contract_net": -0.02417, "breakeven_win_rate_net_contract_weighted": 0.5075, "breakeven_mean_trade_prob": 0.5774, "poisson_binomial_test": {"expected_wins_at_breakeven": 15.013, "z": -0.848, "p_one_sided": 0.80185}, "wilson_beats_mean_breakeven": false, "p_value_vs_breakeven": 0.60746, "max_drawdown_usd": 10.51}}`

### Calibration (settled counterfactual signals)
- model_prob: Brier 0.22902, logloss 0.64913, n=35
- market_prob: Brier 0.25116, logloss 0.69065, n=35
- By gates-passed bucket: `{"0-5": {"model": {"n": 0, "brier": null, "logloss": null}, "market": {"n": 0, "brier": null, "logloss": null}}, "6-7": {"model": {"n": 21, "brier": 0.22937, "logloss": 0.65036}, "market": {"n": 21, "brier": 0.25311, "logloss": 0.70038}}, "8": {"model": {"n": 8, "brier": 0.23192, "logloss": 0.65545}, "market": {"n": 8, "brier": 0.25299, "logloss": 0.70097}}, "9-10": {"model": {"n": 6, "brier": 0.22393, "logloss": 0.63637}, "market": {"n": 6, "brier": 0.24188, "logloss": 0.64286}}}`
- Actual settled demo trades (this bridge): n=7, ROI net 22.99%.

### Per-gate slices (counterfactual pass vs fail ROI)
| Gate | Pass n / ROI net % | Fail n / ROI net % | Reading |
|---|---|---|---|
| agreement | 8 / -18.29% | 27 / 8.20% | |
| edge_ev | 15 / 34.92% | 20 / -24.31% | |
| edge_vs_market | 33 / -2.01% | 2 / 66.53% | |
| liquidity | 19 / 4.64% | 16 / -1.19% | |
| risk_limits | 9 / 21.14% | 26 / -4.92% | |

## 4. Price × time study
- Moves total 4244; series-init artifacts (from_price=$0) excluded: **3186**; usable ≥$0.10 from positive price: 1058.
- Jump→resolution alignment: 28/50 = 56.00% (p vs 0.5: 0.23994). Alignment >50% = jumps tend to move toward the eventual winner (continuation); <50% = fade signal.
- By time-to-close: `{"1-6h": {"aligned": 18, "n": 35, "rate": 0.5143, "p_vs_0.5": 0.5}, "6-24h": {"aligned": 8, "n": 11, "rate": 0.7273, "p_vs_0.5": 0.11328}, "<1h to close": {"aligned": 2, "n": 4, "rate": 0.5, "p_vs_0.5": 0.6875}}`
- By category: `{"NBA": {"aligned": 20, "n": 27, "rate": 0.7407, "p_vs_0.5": 0.00958}, "NFL": {"aligned": 8, "n": 23, "rate": 0.3478, "p_vs_0.5": 0.95343}}`
- By series family: `{"KXNBAGAME": {"aligned": 20, "n": 27, "rate": 0.7407, "p_vs_0.5": 0.00958}, "KXNFLGAME": {"aligned": 8, "n": 23, "rate": 0.3478, "p_vs_0.5": 0.95343}}`
- Tick spread by hours-to-close: `{"1-6h": {"n": 31, "mean": 0.01452, "median": 0.01}, "6-24h": {"n": 24, "mean": 0.01167, "median": 0.01}, "<1h": {"n": 47, "mean": 0.39489, "median": 0.4}, ">24h": {"n": 5863, "mean": 0.04515, "median": 0.02}}` (NOTE: Kalshi close_time can be days after the sporting event; the <1h bucket for unresolved tickers therefore contains post-event illiquid books — read with the by-hours-to-outcome jump buckets, which use resolution time.)
- Tick activity (|Δmid|/hour) by hours-to-close: `{"1-6h": {"n": 25, "mean": 0.47108, "median": 0.28267}, "6-24h": {"n": 25, "mean": 0.18177, "median": 0.04916}, "<1h": {"n": 14, "mean": 0.30733, "median": 0.18147}, ">24h": {"n": 8016, "mean": 0.12, "median": 0.0069}}`
- Last-tick calibration: `{"overall": {"n": 60, "brier": 0.22776, "logloss": 0.69336}, "by_family": {"KXNBAGAME": {"n": 34, "brier": 0.24183, "logloss": 0.75658}, "KXNFLGAME": {"n": 24, "brier": 0.20599, "logloss": 0.60381}, "KXQUICKSETTLE": {"n": 2, "brier": 0.25, "logloss": 0.69315}}}`
- Tick-derived jumps (consecutive valid-quote |Δmid|≥$0.10 on resolved tickers): 11/14 aligned = 0.7857 (p vs 0.5: 0.02869); by hours-to-outcome `{"1-6h": {"aligned": 7, "n": 8, "rate": 0.875, "p_vs_0.5": 0.03516}, "6-24h": {"aligned": 4, "n": 6, "rate": 0.6667, "p_vs_0.5": 0.34375}}`; by family `{"KXNBAGAME": {"aligned": 8, "n": 10, "rate": 0.8, "p_vs_0.5": 0.05469}, "KXNFLGAME": {"aligned": 3, "n": 4, "rate": 0.75, "p_vs_0.5": 0.3125}}`

## 5. Weather study
- Resolved weather markets: 96; by family: `{"KXHIGHNY": {"n": 12, "yes_rate": 0.1667}, "KXRAIN": {"n": 84, "yes_rate": 0.1905}}`
- Last-tick Brier by family: `{}`
- Stored forecast file ok/errors: 24/8; canonical non-seed revisions: 0; canonical actuals: 0.
- Note: In-repo forecast snapshots are largely fetch errors (blocked-egress sandbox); canonical weather_revisions are seed-only. Live NWS collection is wired in collect_live() for Actions.

## 6. Synthetic gate operating characteristics (H3 — mechanics only, NOT market evidence)
_SYNTHETIC mechanics study. Parameters are invented to show how required-gate-count interacts with gate informativeness; this is NOT evidence about real Kalshi markets._ · seed 7266842, n=20000/regime

### informative
| k | Selected | Selection % | Win% | ROI net % |
|---|---|---|---|---|
| 0 | 8346 | 41.73% | 57.18% | 15.12% |
| 1 | 8346 | 41.73% | 57.18% | 15.12% |
| 2 | 8346 | 41.73% | 57.18% | 15.12% |
| 3 | 8346 | 41.73% | 57.18% | 15.12% |
| 4 | 8345 | 41.73% | 57.18% | 15.13% |
| 5 | 8336 | 41.68% | 57.15% | 15.04% |
| 6 | 8273 | 41.37% | 57.20% | 15.25% |
| 7 | 7927 | 39.63% | 57.25% | 15.54% |
| 8 | 6800 | 34.00% | 57.24% | 16.23% |
| 9 | 4468 | 22.34% | 56.67% | 15.42% |
| 10 | 1558 | 7.79% | 57.25% | 15.46% |

### uninformative
| k | Selected | Selection % | Win% | ROI net % |
|---|---|---|---|---|
| 0 | 8219 | 41.09% | 57.43% | 13.81% |
| 1 | 8219 | 41.09% | 57.43% | 13.81% |
| 2 | 8214 | 41.07% | 57.44% | 13.85% |
| 3 | 8177 | 40.88% | 57.38% | 13.75% |
| 4 | 7989 | 39.95% | 57.47% | 13.63% |
| 5 | 7448 | 37.24% | 57.25% | 12.96% |
| 6 | 6164 | 30.82% | 57.40% | 13.29% |
| 7 | 4203 | 21.02% | 57.36% | 13.44% |
| 8 | 2113 | 10.56% | 57.22% | 15.69% |
| 9 | 687 | 3.43% | 57.21% | 15.97% |
| 10 | 123 | 0.62% | 51.22% | 5.35% |

### adversarial
| k | Selected | Selection % | Win% | ROI net % |
|---|---|---|---|---|
| 0 | 8358 | 41.79% | 57.87% | 15.23% |
| 1 | 8339 | 41.69% | 57.86% | 15.20% |
| 2 | 8166 | 40.83% | 57.94% | 15.56% |
| 3 | 7515 | 37.57% | 58.08% | 15.90% |
| 4 | 6098 | 30.49% | 58.23% | 16.10% |
| 5 | 4121 | 20.61% | 56.90% | 12.19% |
| 6 | 2191 | 10.95% | 56.60% | 11.13% |
| 7 | 871 | 4.35% | 55.91% | 10.27% |
| 8 | 232 | 1.16% | 50.86% | 7.02% |
| 9 | 35 | 0.18% | 40.00% | -23.55% |
| 10 | 1 | 0.01% | 100.00% | 146.47% |

## 7. Full-game MC injury swing (H4, canonical simulate_game)
_canonical savehumanity.simulation.simulate_game, fixed synthetic rosters (star-led), seeded_

| Scenario | EstB home win | Injury swing | Exp home pts | Healthy exp pts | Margin mean | Margin SD | MC stderr |
|---|---|---|---|---|---|---|---|
| home star OUT | 0.4828 | 0.134 | 73.95 | 78.0 | 1.27 | 15.33 | 0.00645 |
| away star OUT | 0.6222 | 0.1179 | 78.0 | 78.0 | 2.34 | 15.58 | 0.00626 |
| home star QUESTIONABLE | 0.5235 | 0.0401 | 76.78 | 78.0 | 0.64 | 16.8 | 0.00645 |
| both stars OUT | 0.5553 | 0.0099 | 73.95 | 78.0 | 1.79 | 13.92 | 0.00642 |
| home 2 starters OUT | 0.4314 | 0.2201 | 71.25 | 78.0 | 0.92 | 14.56 | 0.00639 |
| home star DOUBTFUL | 0.4789 | 0.1006 | 74.96 | 78.0 | -0.13 | 16.12 | 0.00645 |
| no injuries (control) | 0.5588 | 0.0 | 78.0 | 78.0 | 1.82 | 16.85 | 0.00641 |

- Share of injury scenarios with swing ≥0.03: 0.8333; max swing 0.2201.

## 8. Estimator A vs market (context, no ROI claimed)
- Home-win rate used: 0.585 (fallback 0.585 (canonical games have no verified finals; flagged)); linked moneyline games: 35; disagreement stats: `{"n": 35, "mean_abs_disagreement": 0.1557, "median_abs_disagreement": 0.1196, "max_abs_disagreement": 0.5388}`. Moneyline home-side rows only (prop/total markets excluded — their yes_mid is not a game prob). team_stats provenance is a single ESPN Tier-B batch hash for all rows (see limitations).

## 9. Rejected opportunities & lessons
- Every rejected stored signal is preserved in the payload (`counterfactual_signals`) with its failed gates — rejections are training data (§2–3), not waste.
- Series-initialization ticks (from_price=$0.00, 3,186 of 4,242 stored moves) had been inflating jump alerts; all ≥$0.10 statistics here exclude them (canonical fix queued as S25).
- team_stats carries a single payload hash for all 42 rows (one ESPN Tier-B batch) — treat Estimator-A inputs as batch-provenance, not per-row verified.
- Canonical `simulations` table remains non-idempotent (52 rows = 4 seed games × 13 cycles, issue #277); this session deduplicates by reading latest state only and does not write simulations.

## 10. What would change live behaviour (requires new preregistration + owner review)
- Any gate-count threshold change: only via the preregistered promotion rule in §2, reviewed against live demo settlements (n currently far below 30 per variant).
- Settlement bridge logic here is reusable by the canonical pipeline (dual-source tiering) — proposed as an integration PR, not silently merged into frozen code.

_End of Kalshi 4.0 trade analysis (sh726d6842). Payload: `data/kalshi4_726d6842__payload.json`._
