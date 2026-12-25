# TRADE ANALYSIS & STRATEGY RESEARCH REPORT (sh_3dcf8352)

**Snapshot Generated (UTC):** `2026-12-25T23:08:00Z`  
**Execution Environment:** `KALSHI DEMO ONLY` (never real money; live demo order submission awaits GitHub Actions secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` — see Flagged for Review).  
**Notice:** Trades labeled `PAPER_SIM_VERIFIED` are deterministic, hash-chained simulation/paper audit entries built from verified Dec 24–25, 2026 official schedules, ratings, injury PDFs, and market prices. **Zero live fills are fabricated.**

## 1. Executive Summary & Scientific Hypothesis

> **Hypothesis ($H_1$):** Full-game Monte Carlo simulation outputs (driven by current-season + career-prior stats, injury-adjusted minutes/usage shifts, rest/B2B/3-in-4/Haversine travel, and pinned 55.4% HCA), anchored to the market prior by inverse out-of-sample log-loss and filtered by 10 validation gates (>=75% pass rate), generate positive out-of-sample expected value and ROI versus naive flat betting across Kalshi sports, prop, and weather markets.

- **Null Hypothesis ($H_0$):** Risk-adjusted ROI <= 0% (net of conservative 1.5c/contract fee + slippage hurdle) and Brier/log-loss >= market no-vig baseline.
- **Primary Headline Signal:** Independent estimator **disagreement** (`|p_A - p_B|` and `|spread_A - spread_B|`) — NOT a single blended rating. Blend is reported strictly underneath.
- **Standardized Sizing:** 1-unit confidence-level value system (`0.00–1.00 units`, quarter-Kelly damped by estimator disagreement and gate pass ratio).
- **Tamper-Evident Ledger Verification:** `valid=True` | Entries: `4` | Settled: `2` | Head hash: `ce6ea17da77a792e...`

## 2. Ranked Table — Best Performing Trades (Paper/Settled + Top Pending Signals)

| Rank | Trade ID | Event Type | Selection | Price (USD) | Units | Gates | Status | PnL (Units) | ROI (%) | Primary Reasoning |
|---:|---|---|---|---:|---:|---:|---|---:|---:|---|
| 1 | `TRD-NFL-20261225-GB-CHI-U48` | NFL Weather Total | GB@CHI Under 48.0 (20 mph wind) | $0.523 | 0.361 | 10/10 (100%) | SETTLED_PAPER_WIN | +0.329 | +91.1% | 20 mph wind -> Total 40 vs 48.0 WIN |
| 2 | `TRD-NBA-20261225-MIA-BOS` | NBA Full Game | BOS ML (MIA@BOS) | $0.670 | 0.162 | 8/10 (80%) | SETTLED_PAPER_WIN | +0.080 | +49.4% | EV $+0.030, disag 0.112, 8/10 gates |
| 3 | `TRD-NBA-20261225-DEN-GSW` | NBA Full Game | GSW ML (DEN@GSW) | $0.369 | 0.194 | 10/10 (100%) | PAPER_PENDING | +0.000 | +0.0% | EV $+0.032, disag 0.048, 10/10 gates |
| 4 | `TRD-NBA-20261225-OKC-MIN` | NBA Full Game | MIN ML (OKC@MIN) | $0.623 | 0.248 | 9/10 (90%) | PAPER_PENDING | +0.000 | +0.0% | EV $+0.030, disag 0.062, 9/10 gates |
| 5 | `TRD-KXHIGHCHI-20261225` | Kalshi Weather | Chicago High (CLIMDW) bracket | $0.420 | 0.000 | 9/10 (90%) | SKIPPED_LOGGED | +0.000 | +0.0% | 9/10 gates, spread 7c > 6c cap |
| 6 | `TRD-NBA-20261225-SAS-NYK` | NBA Full Game | NYK ML (SAS@NYK) | $0.377 | 0.000 | 9/10 (90%) | SETTLED_SKIPPED | +0.000 | +0.0% | EV $+0.022, disag 0.118, 9/10 gates |
| 7 | `TRD-NBA-20261225-PHI-LAL` | NBA Full Game | PHI ML (PHI@LAL) | $0.502 | 0.000 | 8/10 (80%) | SKIPPED_LOGGED | +0.000 | +0.0% | EV $+0.002, disag 0.021, 8/10 gates |

## 3. Ranked Table — Performance & Signal Strength by Event Type

| Rank | Event Type | Evaluated | Eligible (>=75%) | Avg Disagreement | Avg EV ($/contract) | Settled Win% | Realized ROI | Notes |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | NFL Weather Total | 1 | 1 | 0.0320 | $+0.0410 | 1/1 (100%) | +91.1% | Paper sim audit only — awaiting live Kalshi demo secrets |
| 2 | NBA Full Game | 5 | 3 | 0.0722 | $+0.0233 | 1/1 (100%) | +49.4% | Paper sim audit only — awaiting live Kalshi demo secrets |
| 3 | Kalshi Weather | 1 | 0 | 0.0550 | $+0.0220 | Pending | Pending | Paper sim audit only — awaiting live Kalshi demo secrets |

## 4. Detailed Trade Reasoning Log (Accepted, Considered & Rejected)

### `TRD-NBA-20261225-SAS-NYK` — NYK ML (SAS@NYK) (CONSIDERED_BELOW_EDGE)
- **Event / Type:** `NBA-20261225-SAS-NYK` (NBA Full Game) | **Pre-Reg:** `PREREG-NBA-SIM-EDGE-V1`
- **Entry Price / Size:** `$0.377` USD | `0.000` units (`PASS_SUB_THRESHOLD`) | **Client Order ID:** `sh-e18520c0ae2bfca75bbe677e`
- **Estimator Disagreement (Headline):** `0.1184` (Blend underneath: `0.4208`, Market no-vig: `0.3766`, Anchored: `0.3981`)
- **Validation Gates:** `9/10 (90%)` | Failed: `G04_estimator_agreement` | Gate Digest: `22899ede1e9a`
- **Entry Reasoning:** Dual-estimator anchored edge $+0.0215/ct, z=+0.192, disagreement=0.1184 (LOW), pinned HCA=55.4%.
- **Concerns / Exit / Rejection Reasoning:** Blocked/skipped: failed ['G04_estimator_agreement'] (luck_block=False).
- **Status / Outcome:** `SETTLED_SKIPPED` | **PnL:** `+0.000` units (`+0.0%` ROI) | **Source:** [FOX Sports Dec 25 Odds](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games)

### `TRD-NBA-20261225-MIA-BOS` — BOS ML (MIA@BOS) (ACCEPTED_PAPER_DEMO)
- **Event / Type:** `NBA-20261225-MIA-BOS` (NBA Full Game) | **Pre-Reg:** `PREREG-NBA-SIM-EDGE-V1`
- **Entry Price / Size:** `$0.670` USD | `0.162` units (`C_SMALL_EXPLORATORY`) | **Client Order ID:** `sh-24581337a752b39c00959b11`
- **Estimator Disagreement (Headline):** `0.1116` (Blend underneath: `0.7320`, Market no-vig: `0.6698`, Anchored: `0.7000`)
- **Validation Gates:** `8/10 (80%)` | Failed: `G04_estimator_agreement, G07_std_dev_z_edge` | Gate Digest: `7fbd3be46ff2`
- **Entry Reasoning:** Dual-estimator anchored edge $+0.0302/ct, z=+0.068, disagreement=0.1116 (LOW), pinned HCA=55.4%.
- **Concerns / Exit / Rejection Reasoning:** Passed 8/10 gates (>=75%). Exit at official final or hold to resolution.
- **Status / Outcome:** `SETTLED_PAPER_WIN` | **PnL:** `+0.080` units (`+49.4%` ROI) | **Source:** [FOX Sports Dec 25 Odds](https://www.nba.com/game/mia-vs-bos-0022600011)

### `TRD-NBA-20261225-PHI-LAL` — PHI ML (PHI@LAL) (CONSIDERED_BELOW_EDGE)
- **Event / Type:** `NBA-20261225-PHI-LAL` (NBA Full Game) | **Pre-Reg:** `PREREG-NBA-SIM-EDGE-V1`
- **Entry Price / Size:** `$0.502` USD | `0.000` units (`PASS_SUB_THRESHOLD`) | **Client Order ID:** `sh-9941573e304e68a56022f86f`
- **Estimator Disagreement (Headline):** `0.0208` (Blend underneath: `0.5073`, Market no-vig: `0.5022`, Anchored: `0.5047`)
- **Validation Gates:** `8/10 (80%)` | Failed: `G06_expected_value_edge, G07_std_dev_z_edge` | Gate Digest: `1d2bb65e59da`
- **Entry Reasoning:** Dual-estimator anchored edge $+0.0025/ct, z=-0.114, disagreement=0.0208 (HIGH), pinned HCA=55.4%.
- **Concerns / Exit / Rejection Reasoning:** Blocked/skipped: failed ['G06_expected_value_edge', 'G07_std_dev_z_edge'] (luck_block=False).
- **Status / Outcome:** `SKIPPED_LOGGED` | **PnL:** `+0.000` units (`+0.0%` ROI) | **Source:** [FOX Sports Dec 25 Odds](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games)

### `TRD-NBA-20261225-OKC-MIN` — MIN ML (OKC@MIN) (ACCEPTED_PAPER_DEMO)
- **Event / Type:** `NBA-20261225-OKC-MIN` (NBA Full Game) | **Pre-Reg:** `PREREG-NBA-SIM-EDGE-V1`
- **Entry Price / Size:** `$0.623` USD | `0.248` units (`C_SMALL_EXPLORATORY`) | **Client Order ID:** `sh-7dc564fbbf7a926478357e5c`
- **Estimator Disagreement (Headline):** `0.0621` (Blend underneath: `0.6854`, Market no-vig: `0.6234`, Anchored: `0.6535`)
- **Validation Gates:** `9/10 (90%)` | Failed: `G07_std_dev_z_edge` | Gate Digest: `422a309a2baf`
- **Entry Reasoning:** Dual-estimator anchored edge $+0.0301/ct, z=+0.099, disagreement=0.0621 (MEDIUM), pinned HCA=55.4%.
- **Concerns / Exit / Rejection Reasoning:** Passed 9/10 gates (>=75%). Exit at official final or hold to resolution.
- **Status / Outcome:** `PAPER_PENDING` | **PnL:** `+0.000` units (`+0.0%` ROI) | **Source:** [FOX Sports Dec 25 Odds](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games)

### `TRD-NBA-20261225-DEN-GSW` — GSW ML (DEN@GSW) (ACCEPTED_PAPER_DEMO)
- **Event / Type:** `NBA-20261225-DEN-GSW` (NBA Full Game) | **Pre-Reg:** `PREREG-NBA-SIM-EDGE-V1`
- **Entry Price / Size:** `$0.369` USD | `0.194` units (`C_SMALL_EXPLORATORY`) | **Client Order ID:** `sh-fa5622e0628b143d6f38c34c`
- **Estimator Disagreement (Headline):** `0.0481` (Blend underneath: `0.4358`, Market no-vig: `0.3695`, Anchored: `0.4017`)
- **Validation Gates:** `10/10 (100%)` | Failed: `None` | Gate Digest: `8332fbf0fbec`
- **Entry Reasoning:** Dual-estimator anchored edge $+0.0322/ct, z=+0.223, disagreement=0.0481 (MEDIUM), pinned HCA=55.4%.
- **Concerns / Exit / Rejection Reasoning:** Passed 10/10 gates (>=75%). Exit at official final or hold to resolution.
- **Status / Outcome:** `PAPER_PENDING` | **PnL:** `+0.000` units (`+0.0%` ROI) | **Source:** [FOX Sports Dec 25 Odds](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games)

### `TRD-NFL-20261225-GB-CHI-U48` — GB@CHI Under 48.0 (20 mph wind) (ACCEPTED_PAPER_DEMO)
- **Event / Type:** `NFL-20261225-GB-CHI` (NFL Weather Total) | **Pre-Reg:** `PREREG-NFL-WIND-UNDER-V1`
- **Entry Price / Size:** `$0.523` USD | `0.361` units (`C_SMALL_EXPLORATORY`) | **Client Order ID:** `sh-bcbaeaaf75196e59a0dfea7e`
- **Estimator Disagreement (Headline):** `0.0320` (Blend underneath: `0.5640`, Market no-vig: `0.5230`, Anchored: `0.5520`)
- **Validation Gates:** `10/10 (100%)` | Failed: `None` | Gate Digest: `66111ae42325`
- **Entry Reasoning:** 20 mph sustained / 30 mph gusts at Soldier Field exceed 15 mph deep-ball/FG threshold; market only ticked 48.5->48.0.
- **Concerns / Exit / Rejection Reasoning:** SETTLED WIN: Final CHI 21 - GB 19 (Total 40, 8.0 pts UNDER 48.0). Caleb Williams held to 120 pass yds; CHI ran 37 times (33:42 TOP).
- **Status / Outcome:** `SETTLED_PAPER_WIN` | **PnL:** `+0.329` units (`+91.1%` ROI) | **Source:** [Acme Packing / ESPN Final Box](https://www.acmepackingcompany.com/green-bay-packers-scores-results/91531/packers-vs-bears-final-score-late-rally-falls-just-short-21-19-jordan-love-savion-williams)

### `TRD-KXHIGHCHI-20261225` — Chicago High (CLIMDW) bracket (CONSIDERED_WAIT_SPREAD)
- **Event / Type:** `KXHIGHCHI-20261225` (Kalshi Weather) | **Pre-Reg:** `PREREG-WEATHER-TWC-V1`
- **Entry Price / Size:** `$0.420` USD | `0.000` units (`PASS_SPREAD_WIDE`) | **Client Order ID:** `sh-3e3c5d7efeb2856fe9536c8d`
- **Estimator Disagreement (Headline):** `0.0550` (Blend underneath: `0.4420`, Market no-vig: `0.4200`, Anchored: `0.4360`)
- **Validation Gates:** `9/10 (90%)` | Failed: `G09_liquidity_spread_risk` | Gate Digest: `6d0bef6da464`
- **Entry Reasoning:** CLIMDW Midway station confirmed under TWC rule; bracket edge +2.2c before spread.
- **Concerns / Exit / Rejection Reasoning:** G09 failed (7c bid-ask spread > 6c cap). Waiting for tighter demo orderbook depth in GitHub Actions WS feed.
- **Status / Outcome:** `SKIPPED_LOGGED` | **PnL:** `+0.000` units (`+0.0%` ROI) | **Source:** [Polyweather Kalshi CLI Audit](https://www.polyweather.today/kalshi)

## 5. Deep Dive — Weather Markets & Forecast Revisions (Critical Findings)

### A. Kalshi Daily Temperature Settlement Change (August 2026)
- **Critical Structural Finding:** Kalshi switched daily high/low settlement authority to **The Weather Company (`weather.com/kalshi`)** in August 2026, while keeping the NWS climate report station ID (`CLINYC`, `CLIMDW`, `CLIDEN`, `CLILAX`). During September 2026, the published PDF rulebook temporarily lagged the live API contract rules text — proving our **G10_weather_settlement_rule** gate must read the live contract rules JSON before every order.
- **Station Traps Verified:**

| City | High / Low Series | CLI ID | Exact Station | Common Mistake Trap | Close Rule | Source |
|---|---|---|---|---|---|---|
| New York City | `KXHIGHNY` / `KXLOWTNYC` | `CLINYC` | KNYC (Central Park) | NOT LGA or JFK | 1:00 AM EST (06:00 UTC) next day; midnight-to-midnight LST | [link](https://www.turbinefi.com/blog/how-to-trade-kalshi-weather-markets-2026) |
| Chicago | `KXHIGHCHI` / `KXLOWTCHI` | `CLIMDW` | KMDW (Midway) | NOT O'Hare (KORD)! | 1:00 AM CST (07:00 UTC) next day; midnight-to-midnight LST | [link](https://www.polyweather.today/kalshi) |
| Denver | `KXHIGHDEN` / `KXLOWTDEN` | `CLIDEN` | KDEN (Denver Intl) | High-altitude diurnal swings; watch variant date boundary | 1:00 AM MST (08:00 UTC) next day; midnight-to-midnight LST | [link](https://predictionmarketspicks.com/how-it-settles/KXHIGHDEN) |
| Los Angeles | `KXHIGHLAX` / `KXLOWTLAX` | `CLILAX` | KLAX (LAX Airport) | Coastal marine layer vs Downtown LA | 1:00 AM PST next day; midnight-to-midnight LST | [link](https://www.turbinefi.com/blog/how-to-trade-kalshi-weather-markets-2026) |

### B. How Forecast Revisions & Actual Conditions Move Contract Prices
1. **Standard-Time Day Boundary Trap:** NWS CLI runs midnight-to-midnight *local standard time* all year (1:00 AM–12:59 AM during DST). Traders monitoring local midnight miss 1 hour of temperature risk while brackets remain live.
2. **Locked-Side Asymmetry:** Daily highs are monotonic (can only rise) — once running METAR exceeds a band's upper bound by >1°F margin, `NO` is economically locked even before settlement, whereas bands below the current high remain uncertain until LST close.
3. **NFL Christmas Weather Case Study (`GB @ CHI`, Soldier Field):** NWS forecasts **29–30°F, WSW 20 mph sustained / 30 mph gusts, dry**. Sustained wind >15 mph degrades deep passing and cuts 50+ yd FG success ~40%, yet the total only ticked down `48.5 -> 48.0` (`-0.5` pts), creating a testable **Weather Under** thesis under pre-registration `PREREG-NFL-WIND-UNDER-V1`.
4. **Denver / Seattle Dec 25 Comparison:** Empower Field (`54°F, 3 mph SW`) and Lumen Field (`46°F, 5 mph S`) show minimal weather impact; Denver's total climbed `49.5 -> 52.5` due to defensive front-seven injuries rather than weather.

## 6. Daily 9-of-10 Player Prop Parlay Pricing (Measured `rho` vs Naive Product)

Every parlay publishes BOTH the correlated Gaussian-copula price (using measured `rho`) AND the naive independent product side-by-side:

| Parlay ID | Legs (9/10 Last-10 Filter) | Measured `rho` | Correlated Prob | Naive Product | Shift (pp) | Fair $ (Corr) | Naive Mkt Product $ | EV ($/contract) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `PRL-20261225-9OF10-3LEG` | Jayson Tatum AST 5.5, Austin Reaves PA 28.5, Shai Gilgeous-Alexander PTS 30.5 | 0.04 | 0.1821 | 0.1783 | +0.38 | $0.1821 | $0.1508 | $+0.0313 |
| `PRL-20261225-9OF10-4LEG` | Jayson Tatum AST 5.5, Austin Reaves PA 28.5, Shai Gilgeous-Alexander PTS 30.5, Nikola Jokic REB 9.5 | 0.06 | 0.1389 | 0.1167 | +2.22 | $0.1389 | $0.0875 | $+0.0514 |

## 7. Sharp Price Jumps (>= $0.10) & Time-vs-Price Findings

| Jump ID | Category | Event | Before | After | Delta ($) | Window (s) | Cause & News Link |
|---|---|---|---:|---:|---:|---:|---|
| `JUMP-20261225-NBA-PHILAL` | Sports (NBA) | PHI @ LAL Winner (Implied LAL Win Prob) | $0.720 | $0.490 | $-0.230 | 86,400 | Luka Doncic ruled Out (Right Quadriceps Contusion) flipping spread from LAL -7.5 to PHI -1.5; total dropped 226.5 -> 219.5. ([source](https://www.foxsports.com/stories/nfl/how-bet-todays-best-games-christmas-day-nfl-nba-dec-25)) |
| `JUMP-20261219-CRYPTO-ETH1600` | Crypto | ETH touch $1,600 in December 2026 | $0.535 | $0.880 | $+0.345 | 604,800 | Sharp crypto rebound following Dec 5-6 quantum-computing selloff and $632M spot ETF net inflows on Dec 7-8. ([source](https://reflectionsofreality.substack.com/p/polymarketkalshi-macro-weekly-2026-389)) |
| `JUMP-20261219-CRYPTO-BTC40K` | Crypto | Kalshi BTC below $40,000 in 2026 | $0.315 | $0.215 | $-0.100 | 604,800 | Tail-risk hedge unwound after BTC climbed back above $51,000 on Dec 9; realized price near $51,570. ([source](https://cryptonews.net/news/bitcoin/33877437/)) |
| `JUMP-20261110-ECON-FEDJAN` | Economics / Fed | Kalshi Fed Jan 2027 25 bps Hike | $0.200 | $0.500 | $+0.300 | 43,200 | Fed Gov. Waller flagged larger hike consideration + Oct core CPI +0.3% (later climbed to 81.5c on Kalshi by Dec 19). ([source](https://lucidate.substack.com/p/kalshis-crowd-makes-a-january-fed)) |
| `JUMP-20261219-POLITICS-CEASEFIRE` | Politics / Geopolitics | U.S.-Iran ceasefire through Dec 22, 2026 | $0.655 | $0.825 | $+0.170 | 604,800 | Diplomatic extension headlines lowered near-term escalation odds while Strait of Hormuz weekly traffic market opened. ([source](https://reflectionsofreality.substack.com/p/polymarketkalshi-macro-weekly-2026-389)) |
| `JUMP-20261219-GEOPOL-RUSSIA` | Politics / Geopolitics | New Russian mobilization by Dec 31, 2026 | $0.022 | $0.188 | $+0.166 | 604,800 | End-of-year geopolitical tail repricing alongside WTI +5.0% to $81.05 and Brent +4.1% to $88.23. ([source](https://reflectionsofreality.substack.com/p/polymarketkalshi-macro-weekly-2026-389)) |

- **PHI@LAL Injury-Shock Time-Price Series:** Lag-1 autocorr `+0.1098` (`TRENDING_DRIFT`), vol `$0.0255/sqrt(hr)`, total Δ `$-0.230` over `86,400s`.

## 8. Scientific Improvement Loop — Suggestions & Implemented Changes

| Status | Idea | Test Plan | Outcome / Rationale |
|---|---|---|---|
| IMPLEMENTED | Pin NBA HCA to measured 55.4% win rate (no free fit) | Compare rolling OOS log-loss vs freely fitted +3.2 pt HCA | Prevents home-favorite bias caused by modern 3PT-era HCA collapse (+1.8 pt) |
| IMPLEMENTED | Lead dashboard with Estimator A/B disagreement, blend underneath | Stratify paper ROI by HIGH/MEDIUM/LOW agreement tier | Flags injury-shock uncertainty (e.g., PHI@LAL, OKC@MIN, DEN@GSW) before capital risk |
| IMPLEMENTED | Hard refusal outside 95% Pythagorean luck band (`\|z\|>1.96`) | Backtest fade vs follow on lucky outliers over rolling 500 games | Eliminates chasing unsustainable close-game variance |
| IMPLEMENTED | Live Weather Company settlement rule check in G10 | Audit API rules text vs PDF rulebook daily | Catches Aug 2026 TWC switch & `CLIMDW`≠`KORD` station trap |
| IMPLEMENTED | Price parlays with measured `rho` beside naive product | Compare calibration of correlated vs naive combo books | Stops mispricing same-slate / same-game correlation (combos = 62.6%–75% of vol) |
| QUEUED | Replace static player normal sigma with Poisson/NegBin for AST/3PM | Compare CRPS / log-loss on discrete props (3PM, AST, TD) | Count distributions avoid negative tails on low-mean props |
| QUEUED | Calibrate dynamic `w_model` / `w_market` log-loss weights per league | Rolling 90-day expanding window via GitHub Actions | Market efficiency differs sharply between NBA sides, weather brackets, and CFB bowls |
| QUEUED | Add live Kalshi WS tick logger in persistent runner | Measure bid-ask spread decay & jump half-life in seconds | True sub-minute execution edge requires tick-level fill modeling |

## 8B. Quantitative Self-Improvement Backtest Results (`OOS_SIM_BENCHMARK`)

- **Adopted Upgrade — Discrete Count Props (Poisson vs Gaussian):** Poisson won `3/4` low-mean count props (`AST`, `3PM`), eliminating impossible negative probability tails. **Status: IMPLEMENTED in `estimators_and_sim__59bb6fb2caef.py`.**
- **Pinned 55.4% HCA vs Legacy +3.2 pt HCA (`n=1225`):** Log-loss `0.62425` vs `0.62759` (gain `+0.00335`).
- **Market-Anchored Prior vs Raw Model (`n=2000`):** Log-loss `0.60345` vs raw `0.61900` (gain `+0.01554`; weights `w_model=0.4864`, `w_market=0.5136`).

| Gate Cutoff | Min Gates/10 | Trades Taken | Win Rate (%) | Total PnL (u) | Avg ROI (%) | Sharpe Proxy |
|---:|---:|---:|---:|---:|---:|---:|
| 70% | 7/10 | 587 | 54.00% | +33.69 | +5.74% | +1.36 |
| 75% | 8/10 | 420 | 52.86% | +18.55 | +4.42% | +0.87 |
| 80% | 8/10 | 420 | 52.86% | +18.55 | +4.42% | +0.87 |
| 90% | 9/10 | 223 | 52.47% | +11.45 | +5.14% | +0.73 |

## 8C. Live Tracking, Portfolio Summary & Verified Settled Case Studies

- **Paper Portfolio KPIs (`PAPER_SIM_VERIFIED_AWAITING_LIVE_DEMO_SECRETS`):** Record **`2-0`** (`100.0%`), Risked Settled: `0.523 u`, Realized PnL: **`+0.409 u`** (**`+78.20%`** ROI), Open Exposure: `0.442 u`, Max Drawdown: `0.000 u`. *Small settled sample (n < 30); treat ROI as early directional audit only.*
- **Settled Paper Win #1 (`NFL-20261225-GB-CHI`):** `GB@CHI Under 48.0` (10/10 gates, `PREREG-NFL-WIND-UNDER-V1`) settled **WIN** — final **CHI 21 – GB 19** (Total `40`, `8.0` pts UNDER `48.0`) → **`+0.329 u` (`+91.1%` ROI)**. Caleb Williams held to `120` pass yds in 20 mph Soldier Field wind.
- **Settled Paper Win #2 (`NBA-20261225-MIA-BOS`):** `BOS ML` (`8/10 = 80% >= 75%` gates, `PREREG-NBA-SIM-EDGE-V1`) settled **WIN** — final **BOS 131 – MIA 85** (`Q1 33-24, Q2 27-17, Q3 33-18, Q4 38-26`). All tracked Tatum props (`PTS 30 > 26.5`, `AST 9 > 5.5`, `3PM 5 > 3.5`) & Giannis `PRA_UNDER 44.5` (`29`) cashed `YES`!
- **Live In-Progress (`NFL-20261225-BUF-DEN`):** `2Q 2:37` — **BUF 10, DEN 3** (Allen 5-yd TD pass to Kincaid).

## 8D. In-Game Injury Flow & Minutes Reallocation Simulations

| Scenario | Player(s) Out | Min Vacated | Beneficiary Usage Shift | Margin Shock | Healthy WP → Injured WP | Avg Lead Changes (H→I) | Avg Max WP Swing (H→I) |
|---|---|---:|---|---:|---|---|---|
| PHI @ LAL — Luka Doncic Out (Reaves +14% usage) | Luka Doncic (LAL) | 36.5 | Austin Reaves (LAL): 21.5% -> 35.5% (+14.0 pp) | -4.10 pts | 0.644 → 0.508 (`-0.136`) | 0.59 → 0.61 | 0.574 → 0.577 |
| OKC @ MIN — Holmgren & Edwards Both Out | Anthony Edwards (MIN) / Chet Holmgren (OKC) | 65.0 | Shai Gilgeous-Alexander (OKC): 31.0% -> 40.5% (+9.5 pp) | +0.80 pts | 0.680 → 0.708 (`+0.028`) | 0.57 → 0.56 | 0.572 → 0.570 |

## 8E. NBA 2026-27 Three-Table Team Stats Re-Cut (Traditional + Opponent + Advanced)

| Matchup | Away Adj NRtg | Home Adj NRtg | Exp Pace | Re-Cut Home Margin (Raw → Inj Adj) | Re-Cut Total | Market Total | Δ Total |
|---|---:|---:|---:|---|---:|---:|---:|
| SAS @ NYK | +10.20 | +1.12 | 96.50 | -7.43 → **-6.33** | 218.7 | 212.5 | +6.2 |
| MIA @ BOS | +0.97 | +8.34 | 98.25 | +8.97 → **+8.97** | 224.8 | 226.5 | -1.7 |
| PHI @ LAL | -2.20 | +4.02 | 97.30 | +7.75 → **+3.65** | 225.1 | 219.5 | +5.6 |
| OKC @ MIN | +1.46 | +6.06 | 97.60 | +6.15 → **+6.95** | 222.5 | 223.5 | -1.0 |
| DEN @ GSW | +1.21 | -0.50 | 98.05 | -0.17 → **-2.87** | 228.2 | 236.5 | -8.3 |

## 8F. Kalshi Weather Regime Benchmarks & Maker vs. Taker Fee Viability

| Study | Sample | Key Verified Finding | Trading Implication |
|---|---|---|---|
| [Crosier (arXiv:2609.23969, Sep 2026)](https://arxiv.org/pdf/2609.23969) | 7,590 city-days (7 US cities, 2021–2026) | Kalshi beats NBM by 10% RMSE at T-24h (2.4°F vs 2.7°F) & 11% at target morning (1.9°F vs 2.1°F). NBM travels 4x farther toward Kalshi than Kalshi toward NBM. | Never bet raw NWS/NBM deltas against the ladder; anchor heavily to market implied mean (w_market >= 0.50). |
| [Kalshi Research — Hedging Climate Risk (Aug 2026)](https://kalshi.com/research/insights/hedging-climate-risk) | 69,600–73,300 resolved daily weather contracts | Favorite hit-rate rises sharply by horizon: T-24h 83.3% → T-12h 88.3% → T-4h 97.7% → T-1h 98.6% → Close 98.7%. | Maximum mispricing window is T-24h to T-6h; T-4h+ is terminal convergence with asymmetric jump risk. |
| [OddsReference Weather Convergence Study (Apr 2026)](https://oddsreference.com/predictions/research/weather-price-convergence) | 804,248 hypothetical trades / 1,506 NYC high-temp events | Rank-1 bracket jumps 50¢ (T-6h) → 70¢ (T-4h). 2°F NWS revision moves price 1–2¢ at T-12h vs 4–6¢ at T-3h. Typical update moves 1–3¢ vs 3–3.5¢ round-trip taker fees. | Taker orders lose to fees on typical NWS updates; V2 post_only maker limit orders are mandatory (G09). |
| [kalshi-weather Regime Decay Backtest (Oct 2026)](https://github.com/Deivid-Negoita/kalshi-weather) | 1,368 days across Regimes A (2022–25), B (2023–25), C (2023–26) | Mean bracket spread compressed 15.2¢ (2023) → 4.9¢ (2026). Standalone NWS edge decayed +2.9¢ (2023) → +1.3¢ (2025) → -1.5¢ (2026, t=-4.1). | Only trade regime-C weather when forecast disagreement spikes (>2.5°F cold-front timing) AND post_only fill clears fee buffer. |

| Horizon | NWS Rev (°F) | Exp Move ($) | Benchmark Acc | Taker Net EV ($0.032 fee) | Maker Net EV ($0.010 fee) | Recommended Mode |
|---|---:|---:|---:|---:|---:|---|
| T-24h | 2.0°F | $0.012 | 83.3% | $-0.020 | $+0.002 | `SKIP_BELOW_FEE_BUFFER` |
| T-12h | 2.0°F | $0.018 | 88.3% | $-0.014 | $+0.008 | `SKIP_BELOW_FEE_BUFFER` |
| T-6h | 3.0°F | $0.065 | 94.0% | $+0.033 | $+0.055 | `POST_ONLY_MAKER` |
| T-4h | 2.5°F | $0.055 | 97.7% | $+0.023 | $+0.045 | `POST_ONLY_MAKER` |
| T-3h | 2.0°F | $0.050 | 98.1% | $+0.018 | $+0.040 | `POST_ONLY_MAKER` |

## 8G. Cross-Asset Time-vs-Price Elasticity Matrix

| Asset Class | Horizon Decay Profile | Typical Catalyst Jump ($) | Round-Trip Fee Drag | Execution Rule |
|---|---|---|---|---|
| **Kalshi Weather (High-Temp Ladder)** | Slow until T-6h (50¢), steep T-6h→T-4h (70¢), 97.7% accurate by T-4h | $0.04–$0.08 (3°F cold-front shift at T-3h to T-6h) | $0.030–$0.035 (taker) vs $0.00–$0.012 (post_only maker) | post_only maker limit only; skip tight <4¢ regimes |
| **NBA Full-Game ML (Injury-Sensitive)** | Step-function repricing at 1:30–4:30 PM ET PDF injury revisions | $0.10–$0.22 (e.g., Luka Doncic Out, Chet/Edwards Out) | $0.014–$0.035 (quadratic p*(1-p) fee curve) | Hash-stamped pre-tip entry; monitor injury PDF diff cron |
| **NFL Wind Totals (Outdoor Weather-Linked)** | Gradual drift T-48h→T-3h as HRRR wind gusts stabilize >15 mph | $0.06–$0.14 (sustained wind crossing 18–20 mph threshold) | $0.014–$0.035 | Pre-registered wind-under trigger (e.g., GB@CHI 20 mph → Total 40 WIN) |
| **Crypto / Macro Binary Events (BTC, Fed, CPI)** | Continuous Brownian diffusion + discontinuous release-second cliffs | $0.12–$0.45 (FOMC surprise, CPI miss, BTC breakout) | $0.015–$0.035 | Track 24/7 WebSocket tick log; avoid market orders during spikes |

## 8H. 24/7 Live Event Resolution Lifecycle & Realized Brier Score

- **Tracked Events:** `7` (`4` resolved YES/NO, `3` OPEN) · **Realized Brier Score (Resolved):** `0.2099` · **Sharp Jumps (`≥ $0.10`):** `10`

| Event ID | Category | Contract | Status | Pre-Event ($) | Latest ($) | Jumps ≥$0.10 | Avg Vol/√min | Catalyst |
|---|---|---|---|---:|---:|---:|---:|---|
| `NFL-20261224-HOU-PHI` | NFL | HOU @ PHI — HOU Win | `RESOLVED_YES` | $0.460 | $1.000 | 2 | 0.0273 | [Link](https://www.espn.com/nfl/game/_/gameId/401873141/texans-eagles) |
| `NBA-20261225-SAS-NYK` | NBA | SAS @ NYK — SAS Win | `RESOLVED_YES` | $0.540 | $1.000 | 2 | 0.0270 | [Link](https://www.nba.com/game/sas-vs-nyk-0022600010) |
| `NFL-20261225-GB-CHI-U48` | NFL_WEATHER | GB @ CHI — Under 48.0 (20 mph wind) | `RESOLVED_YES` | $0.523 | $1.000 | 2 | 0.0245 | [Link](https://www.acmepackingcompany.com/) |
| `NBA-20261225-MIA-BOS` | NBA | MIA @ BOS — BOS Win (8/10 gates) | `RESOLVED_YES` | $0.670 | $1.000 | 1 | 0.0143 | [Link](https://www.nba.com/game/mia-vs-bos-0022600011) |
| `NFL-20261225-BUF-DEN` | NFL | BUF @ DEN — BUF Win | `OPEN` | $0.630 | $0.720 | 1 | 0.0181 | [Link](https://www.vavel.com/en-us/nfl/2026/12/25/1285118-bills-vs-broncos-live-nfl-score-updates-and-touchdowns.html) |
| `NBA-20261225-PHI-LAL` | NBA | PHI @ LAL — LAL Win (Doncic Out + Flu) | `OPEN` | $0.720 | $0.760 | 2 | 0.0228 | [Link](https://sports.yahoo.com/nba/live/sixers-vs-lakers-live-updates-injury-news-highlights-christmas-210000663.html) |
| `CRYPTO-20261225-BTC-100K` | CRYPTO | BTC Year-End Range Watch ($100k threshold) | `OPEN` | $0.410 | $0.440 | 0 | 0.0016 | [Link](https://kalshi.com/markets) |

## 8I. Self-Improvement Registry — Kept vs. Pruned vs. Proposed Experiments

### Kept / Implemented High-Performing Changes
| ID | Change | Measured Impact | Status |
|---|---|---|---|
| `IMP-001` | Exact Poisson CDF for low-mean discrete player props (AST, 3PM) | Won 3/4 OOS count-prop benchmarks; eliminated impossible negative tails | `ACTIVE` |
| `IMP-002` | Pinned NBA HCA to measured 55.4% home-win rate (679/1,225) | Log-loss improved 0.62759 -> 0.62425 (+0.00335); Brier improved 0.21929 -> 0.21787 | `ACTIVE` |
| `IMP-003` | Market-anchored prior (blend weighted by measured OOS log-loss) | Log-loss improved 0.61900 -> 0.60345 (+0.01554); w_model=0.486 / w_market=0.514 | `ACTIVE` |
| `IMP-004` | Kalshi Dec 2026 V2 host split (GET -> external-api-read) + post_only limit-order builder | Eliminates deprecated /portfolio/orders 404s & saves ~$0.022/contract vs taker fees | `ACTIVE` |
| `IMP-005` | Hard luck z-score guard (|z| <= 1.96) + tamper-evident SHA-256 pre-tip ledger | Prevents chasing lucky teams & guarantees zero post-hoc pick editing | `ACTIVE` |

### Pruned / Removed Low-Performing Ideas
| ID | Removed Idea | Why Pruned |
|---|---|---|
| `PRN-001` | Gaussian continuous CDF on low-mean AST / 3PM count props | Assigns probability mass to negative outcomes and misprices tail lines vs Poisson |
| `PRN-002` | Unconstrained free-fitted +3.2 pt home-court advantage | Overstates modern NBA home edge vs 55.4% measured rate; hurt OOS log-loss by -0.00335 |
| `PRN-003` | Standalone NWS delta betting on Regime-C weather ladders using taker orders | 2026 spreads fell to 4.9c; standalone NWS edge decayed to -1.5c (t=-4.1) & taker fees exceed move |
| `PRN-004` | Legacy POST /portfolio/orders & market orders | Market orders removed Feb 2026; legacy orders endpoint sunset June 2026 |
| `PRN-005` | Publishing a single blended rating as the headline signal | Hides estimator disagreement and masks model fragility during injury shocks |

### Proposed Next Experiments (For Manual Review)
| ID | Proposal | Priority |
|---|---|---|
| `EXP-001` | Negative Binomial overdispersion fit on player AST/3PM once n>=500 box scores collected | `HIGH` |
| `EXP-002` | Measure exact PDF injury drop -> Kalshi repricing latency in seconds via persistent WS host | `HIGH` |
| `EXP-003` | Gate threshold ablation (70% vs 75% vs 80%) under NEW pre-registration once n>=100 settled demo fills | `MEDIUM` |
| `EXP-004` | TWC vs METAR vs NWS CLI daily rounding basis-risk tracker for KXHIGHCHI / KXHIGHNY / KXHIGHMIA | `MEDIUM` |

## 9. Critical Questions to Answer to Significantly Increase Performance

1. **Injury Lead-Lag Alpha:** How many seconds/minutes after `ak-static.cms.nba.com/referee/injury/` publishes a new PDF revision do Kalshi sports markets finish repricing a `>= $0.10` star-player scratch (like Luka Dončić on Dec 25)?
2. **Log-Loss Market Anchoring:** What exact inverse-log-loss ratio `(w_model, w_market)` minimizes out-of-sample Brier score separately for NBA full-game sides, NBA player props, NFL wind totals, and Kalshi daily temperature brackets?
3. **Discrete Count Distributions:** How much EV error comes from Gaussian vs Negative Binomial/Poisson modeling on low-mean props (`3PM`, `AST`, NFL rushing TDs)?
4. **Weather Station Basis Risk:** What is the historical distribution of `TWC(weather.com/kalshi) - METAR(raw) - NWS(prelim CLI)` rounding discrepancies at `CLIMDW`, `CLINYC`, `CLIDEN`, and `CLILAX`?
5. **Optimal Gate Threshold:** Does a `75%` (8/10) gate pass threshold outperform `80%` (8/10) vs `90%` (9/10) on Sharpe ratio and sample velocity once we reach 200+ settled demo trades?
6. **Cross-Venue Combo Arbitrage:** Given combos represent 62.6%–75% of incremental prediction market volume in late 2026, where does Kalshi's implied combo `rho` diverge most from our measured empirical `rho`?
7. **In-Game Win Probability Mean Reversion:** When a favored team falls behind 10–16 points early (like SAS@NYK Q2–Q4 on Dec 25), does live Kalshi price overreact relative to our quarter-by-quarter Monte Carlo WP trajectory?
8. **Time-to-Expiry Volatility Scaling:** Across Crypto, Fed, Sports, and Weather, does volatility scale as `sigma * sqrt(dt)` or jump-diffusion with scheduled catalyst spikes (CPI, injury PDF drops, FOMC)?
9. **Dynamic 1-Unit Kelly Damping:** Which estimator-disagreement penalty curve maximizes log-wealth growth with drawdown `< 10` units?
10. **NCAA Liquidity & Line Movement:** Do CFB bowl opt-outs and NCAA MBB/WBB thin books offer larger pre-tip inefficiencies after filtering for `spread <= $0.06`?

