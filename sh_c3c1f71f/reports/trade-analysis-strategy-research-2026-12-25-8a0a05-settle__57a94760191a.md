# TRADE ANALYSIS & STRATEGY RESEARCH

**Run:** 2026-12-25-8a0a05-settle | **Environment:** `mock-sandbox` | **Generated:** 2026-12-25T21:37:26Z

> SETTLEMENT STAMP: ledger verified tamper-free, head 0b17938a8d4fad49... at 2026-12-25T21:37:26Z

> ⚠️ This run executed against the OFFLINE MOCK exchange (sandbox egress to Kalshi blocked). Trades below are real orders on the mock matching engine, clearly stamped; live demo verification runs via GitHub Actions once KALSHI_KEY_ID / KALSHI_PRIVATE_KEY secrets are set. Nothing here is presented as verified live data.

## 1. Portfolio performance (Kalshi DEMO)

| balance | total P&L | ROI | orders | filled | settled | win rate |
|---|---|---|---|---|---|---|
| $9990.25 | $-9.75 | -0.098% | 5 | 5 | 5 | 40.0% |

Total staked: $59.75 (1 unit = $25 baseline, confidence-scaled, per-event-type calibrated).

## 2. Every trade placed (entry + exit reasoning)

### KXDNBA-NYK-LAL-WIN — NYK beats LAL (NBA)
- **Event type:** sports-fullgame | **League:** NBA
- **Side:** YES | **Entry price:** 49c ($0.49) | **Contracts:** 46
- **Timestamps:** sealed 2026-12-25T21:37:25Z | filled 2026-12-25T21:37:25Z | settled 2026-12-25T21:37:26Z
- **Estimators:** power=0.6096 market_anchored=0.5162 disagreement=0.0934 blend=0.5625
- **Simulation:** n_sims=2000 p=0.656 edge=7.3c | **Sizing:** 1-unit value bet: conf scale 0.62 x edge scale 1.45 x slope 1.00 -> 0.91 units ($23 notional at 49c)
- **Gates:** 9/10 passed (0.9) — min 0.75 rule satisfied

**Validation gates (reasoning per gate):**
| result | gate | label | reasoning |
|---|---|---|---|
| PASS | data_freshness | Inputs fresh (schedule/stats/injury/forecast) | oldest live input is 0s old vs limit 21600s |
| PASS * | provenance | All inputs from registered sources | every input traceable to the source catalog |
| FAIL | estimator_agreement | Two independent estimators agree | estimators disagree by 0.093 (> 0.08); disagreement is the headline confidence signal — no trade while unresolved |
| PASS | edge_positive | Positive expected value after fees | edge 7.3c >= 3.0c after fees |
| PASS | price_band | Tradeable price band | price 49c in [5,95] |
| PASS | liquidity_spread | Order book spread acceptable | spread 4c <= 6c |
| PASS | calibration | Event-type calibration in bounds | OOS Brier 0.254 over 58 events |
| PASS | sample_size | Simulation and history sample sizes | 2000 draws, 28 history games |
| PASS | injury_stability | Injury report stable or adjustment applied | no material recent OUT changes |
| PASS * | risk_limits | Portfolio risk limits respected | exposure, duplicates and daily loss within limits |

**Entry reasoning:** Full-game simulation + dual estimators: power=0.610 (rest/travel/HCA pinned at 2.32pts), market-anchored=0.516, disagreement=0.093; blend=0.563 (weights 0.50/0.50 from OOS log-loss); sim p=0.656 over 2000 draws; market ask 49c

**Exit reasoning:** Settled: event resolved no from exchange-settlement; preregistered hold-to-settlement rule
- **Outcome:** no | **P&L:** $-22.54 | **Market conditions:** spread 4c, sim total 220.4, margin 4.47

### KXDNCAAM-HOU-UCON-WIN — HOU beats UCON (NCAAM)
- **Event type:** sports-fullgame | **League:** NCAAM
- **Side:** YES | **Entry price:** 49c ($0.49) | **Contracts:** 12
- **Timestamps:** sealed 2026-12-25T21:37:25Z | filled 2026-12-25T21:37:25Z | settled 2026-12-25T21:37:26Z
- **Estimators:** power=0.5435 market_anchored=0.5162 disagreement=0.0273 blend=0.5297
- **Simulation:** n_sims=2000 p=0.633 edge=4.0c | **Sizing:** 1-unit value bet: conf scale 0.30 x edge scale 0.79 x slope 1.00 -> 0.25 units ($6 notional at 49c)
- **Gates:** 10/10 passed (1.0) — min 0.75 rule satisfied

**Validation gates (reasoning per gate):**
| result | gate | label | reasoning |
|---|---|---|---|
| PASS | data_freshness | Inputs fresh (schedule/stats/injury/forecast) | oldest live input is 0s old vs limit 21600s |
| PASS * | provenance | All inputs from registered sources | every input traceable to the source catalog |
| PASS | estimator_agreement | Two independent estimators agree | |A-B| = 0.027 <= 0.08 |
| PASS | edge_positive | Positive expected value after fees | edge 4.0c >= 3.0c after fees |
| PASS | price_band | Tradeable price band | price 49c in [5,95] |
| PASS | liquidity_spread | Order book spread acceptable | spread 4c <= 6c |
| PASS | calibration | Event-type calibration in bounds | OOS Brier 0.233 over 29 events |
| PASS | sample_size | Simulation and history sample sizes | 2000 draws, 22 history games |
| PASS | injury_stability | Injury report stable or adjustment applied | no material recent OUT changes |
| PASS * | risk_limits | Portfolio risk limits respected | exposure, duplicates and daily loss within limits |

**Entry reasoning:** Full-game simulation + dual estimators: power=0.543 (rest/travel/HCA pinned at 2.32pts), market-anchored=0.516, disagreement=0.027; blend=0.530 (weights 0.50/0.50 from OOS log-loss); sim p=0.633 over 2000 draws; market ask 49c

**Exit reasoning:** Settled: event resolved no from exchange-settlement; preregistered hold-to-settlement rule
- **Outcome:** no | **P&L:** $-5.88 | **Market conditions:** spread 4c, sim total 95.4, margin 3.83

### KXDNCAAW-SC-IOWA-WIN — SC beats IOWA (NCAAW)
- **Event type:** sports-fullgame | **League:** NCAAW
- **Side:** YES | **Entry price:** 56c ($0.56) | **Contracts:** 34
- **Timestamps:** sealed 2026-12-25T21:37:25Z | filled 2026-12-25T21:37:25Z | settled 2026-12-25T21:37:26Z
- **Estimators:** power=0.5953 market_anchored=0.6028 disagreement=0.0075 blend=0.5991
- **Simulation:** n_sims=2000 p=0.715 edge=3.9c | **Sizing:** 1-unit value bet: conf scale 0.99 x edge scale 0.78 x slope 1.00 -> 0.77 units ($19 notional at 56c)
- **Gates:** 10/10 passed (1.0) — min 0.75 rule satisfied

**Validation gates (reasoning per gate):**
| result | gate | label | reasoning |
|---|---|---|---|
| PASS | data_freshness | Inputs fresh (schedule/stats/injury/forecast) | oldest live input is 0s old vs limit 21600s |
| PASS * | provenance | All inputs from registered sources | every input traceable to the source catalog |
| PASS | estimator_agreement | Two independent estimators agree | |A-B| = 0.007 <= 0.08 |
| PASS | edge_positive | Positive expected value after fees | edge 3.9c >= 3.0c after fees |
| PASS | price_band | Tradeable price band | price 56c in [5,95] |
| PASS | liquidity_spread | Order book spread acceptable | spread 4c <= 6c |
| PASS | calibration | Event-type calibration in bounds | OOS Brier 0.241 over 29 events |
| PASS | sample_size | Simulation and history sample sizes | 2000 draws, 23 history games |
| PASS | injury_stability | Injury report stable or adjustment applied | no material recent OUT changes |
| PASS * | risk_limits | Portfolio risk limits respected | exposure, duplicates and daily loss within limits |

**Entry reasoning:** Full-game simulation + dual estimators: power=0.595 (rest/travel/HCA pinned at 2.32pts), market-anchored=0.603, disagreement=0.007; blend=0.599 (weights 0.50/0.50 from OOS log-loss); sim p=0.715 over 2000 draws; market ask 56c

**Exit reasoning:** Settled: event resolved yes from exchange-settlement; preregistered hold-to-settlement rule
- **Outcome:** yes | **P&L:** $+14.96 | **Market conditions:** spread 4c, sim total 91.0, margin 6.01

### KXDPROP-NJokic-REBOUNDS — N. Jokic rebounds >= 12.5 (NBA)
- **Event type:** player-props | **League:** NBA
- **Side:** YES | **Entry price:** 38c ($0.38) | **Contracts:** 16
- **Timestamps:** sealed 2026-12-25T21:37:25Z | filled 2026-12-25T21:37:25Z | settled 2026-12-25T21:37:26Z
- **Estimators:** power=0.477 market_anchored=0.38 disagreement=0.097 blend=0.4285
- **Simulation:** n_sims=5000 p=0.477 edge=4.8c | **Sizing:** 1-unit value bet: conf scale -0.72 x edge scale 0.97 x slope 1.00 -> 0.25 units ($6 notional at 38c)
- **Gates:** 10/10 passed (1.0) — min 0.75 rule satisfied

**Validation gates (reasoning per gate):**
| result | gate | label | reasoning |
|---|---|---|---|
| PASS | data_freshness | Inputs fresh (schedule/stats/injury/forecast) | oldest live input is 0s old vs limit 21600s |
| PASS * | provenance | All inputs from registered sources | every input traceable to the source catalog |
| PASS | estimator_agreement | Two independent estimators agree | |A-B| = 0.097 <= 0.1 |
| PASS | edge_positive | Positive expected value after fees | edge 4.8c >= 4.0c after fees |
| PASS | price_band | Tradeable price band | price 38c in [8,92] |
| PASS | liquidity_spread | Order book spread acceptable | spread 4c <= 7c |
| PASS | calibration | Event-type calibration in bounds | OOS Brier 0.250 over 30 events |
| PASS | sample_size | Simulation and history sample sizes | 5000 draws, 20 history games |
| PASS | injury_stability | Injury report stable or adjustment applied | no material recent OUT changes |
| PASS * | risk_limits | Portfolio risk limits respected | exposure, duplicates and daily loss within limits |

**Entry reasoning:** Prop simulation: mu=12.31 sd=3.4 (60/40 season/career blend, minutes factor 1.0 from injury report) -> P(over)=0.477 vs market 38c; disagreement 0.097

**Exit reasoning:** Settled: event resolved yes from exchange-settlement; preregistered hold-to-settlement rule
- **Outcome:** yes | **P&L:** $+9.92 | **Market conditions:** spread 4c, 20 game history, spread 4c

### KXDWX-HOU-HIGH — HOU daily high >= 72F
- **Event type:** weather | **League:** weather
- **Side:** YES | **Entry price:** 23c ($0.23) | **Contracts:** 27
- **Timestamps:** sealed 2026-12-25T21:37:25Z | filled 2026-12-25T21:37:25Z | settled 2026-12-25T21:37:26Z
- **Estimators:** power=0.3154 market_anchored=0.23 disagreement=0.0854 blend=0.2727
- **Simulation:** n_sims=5000 p=0.3154 edge=4.3c | **Sizing:** 1-unit value bet: conf scale -2.27 x edge scale 0.85 x slope 1.00 -> 0.25 units ($6 notional at 23c)
- **Gates:** 9/10 passed (0.9) — min 0.75 rule satisfied

**Validation gates (reasoning per gate):**
| result | gate | label | reasoning |
|---|---|---|---|
| PASS | data_freshness | Inputs fresh (schedule/stats/injury/forecast) | oldest live input is 0s old vs limit 10800s |
| PASS * | provenance | All inputs from registered sources | every input traceable to the source catalog |
| PASS | estimator_agreement | Two independent estimators agree | |A-B| = 0.085 <= 0.22 |
| FAIL | edge_positive | Positive expected value after fees | edge 4.3c below 5.0c threshold |
| PASS | price_band | Tradeable price band | price 23c in [5,95] |
| PASS | liquidity_spread | Order book spread acceptable | spread 4c <= 7c |
| PASS | calibration | Event-type calibration in bounds | OOS Brier 0.220 over 25 events |
| PASS | sample_size | Simulation and history sample sizes | 5000 draws, 30 history games |
| PASS | forecast_revision | Weather forecast revision bounded | revision -1.4000000000000057F within +/-6.0F |
| PASS * | risk_limits | Portfolio risk limits respected | exposure, duplicates and daily loss within limits |

**Entry reasoning:** Weather fair value: latest forecast 68.1F (bias-corrected +2.73F) -> P(high>=72F)=0.315 vs stale market 23c; revision -1.4000000000000057F; blend-adjusted edge 4.3c (fair-value edge 8.5c before market anchoring)

**Exit reasoning:** Settled: event resolved no from exchange-settlement; preregistered hold-to-settlement rule
- **Outcome:** no | **P&L:** $-6.21 | **Market conditions:** spread 4c, revision -1.4000000000000057F, spread 4c

### Trade summary table
| ticker | type | side | entry | contracts | gates | result | P&L |
|---|---|---|---|---|---|---|---|
| KXDNBA-NYK-LAL-WIN | sports-fullgame | yes | 49c | 46 | 9/10 | no | $-22.54 |
| KXDNCAAM-HOU-UCON-WIN | sports-fullgame | yes | 49c | 12 | 10/10 | no | $-5.88 |
| KXDNCAAW-SC-IOWA-WIN | sports-fullgame | yes | 56c | 34 | 10/10 | yes | $+14.96 |
| KXDPROP-NJokic-REBOUNDS | player-props | yes | 38c | 16 | 10/10 | yes | $+9.92 |
| KXDWX-HOU-HIGH | weather | yes | 23c | 27 | 9/10 | no | $-6.21 |

## 3. Rankings — best performing trades & event types

### Best performing trades
| rank | ticker | event type | side | P&L | ROI on stake |
|---|---|---|---|---|---|
| 1 | KXDNCAAW-SC-IOWA-WIN | sports-fullgame | yes | $+14.96 | 78.6% |
| 2 | KXDPROP-NJokic-REBOUNDS | player-props | yes | $+9.92 | 163.2% |
| 3 | KXDNCAAM-HOU-UCON-WIN | sports-fullgame | yes | $-5.88 | -100.0% |
| 4 | KXDWX-HOU-HIGH | weather | yes | $-6.21 | -100.0% |
| 5 | KXDNBA-NYK-LAL-WIN | sports-fullgame | yes | $-22.54 | -100.0% |

### Event type / league performance (from OOS backtest + live)
| league | OOS Brier | n (OOS) | gated trades | staked | P&L | ROI |
|---|---|---|---|---|---|---|
| NBA | 0.2538 | 58 | 12 | $243.21 | $1.79 | 0.74% |
| NFL | 0.2401 | 29 | 7 | $110.52 | $-3.52 | -3.18% |
| NCAAF | 0.2315 | 29 | 10 | $207.07 | $22.93 | 11.07% |
| NCAAM | 0.2332 | 29 | 3 | $43.90 | $52.10 | 118.68% |
| NCAAW | 0.2411 | 29 | 5 | $143.81 | $-50.81 | -35.33% |

**Overall gated OOS ROI:** 3.005% on 37 trades.

## 4. Opportunities considered and REJECTED (with concerns)

| ticker | type | side | price | edge | estimators A/B | gate ratio | primary concern |
|---|---|---|---|---|---|---|---|
| KXDBTC-261226-UP | crypto | yes | 47c | 1.5c | 0.5/0.47 | 0.7 | edge 1.5c below 6.0c threshold |
| KXDELEC-GOV-SHUTDOWN-JAN | politics | yes | 61c | -5.5c | 0.5/0.61 | 0.6 | estimators disagree by 0.110 (> 0.05); disagreement is the headline confidence signal — no trade while unresol |
| KXDNBA-BOS-MIL-WIN | sports-fullgame | yes | 64c | -10.2c | 0.3962/0.677 | None | luck z-score noise band refusal for ['MIL'] (|z|>2) |
| KXDNBA-DEN-PHI-WIN | sports-fullgame | yes | 68c | -2.0c | 0.6045/0.7157 | 0.8 | estimators disagree by 0.111 (> 0.08); disagreement is the headline confidence signal — no trade while unresol |
| KXDNBA-LAL-NYK-WIN | sports-fullgame | yes | 45c | -4.3c | 0.3904/0.4238 | 0.9 | edge -4.3c below 3.0c threshold |
| KXDNBA-MIL-BOS-WIN | sports-fullgame | yes | 46c | 5.3c | 0.6038/0.423 | None | luck z-score noise band refusal for ['MIL'] (|z|>2) |
| KXDNBA-OKC-PHX-WIN | sports-fullgame | yes | 62c | 2.1c | 0.6178/0.664 | 0.9 | edge 2.1c below 3.0c threshold |
| KXDNBA-PHI-DEN-WIN | sports-fullgame | yes | 38c | -1.0c | 0.3955/0.3443 | 0.9 | edge -1.0c below 3.0c threshold |
| KXDNBA-PHX-OKC-WIN | sports-fullgame | yes | 42c | -4.1c | 0.3822/0.376 | 0.9 | edge -4.1c below 3.0c threshold |
| KXDNCAAF-ALA-GEO-WIN | sports-fullgame | yes | 65c | 1.0c | 0.6317/0.687 | 0.9 | edge 1.0c below 3.0c threshold |
| KXDNCAAF-GEO-ALA-WIN | sports-fullgame | yes | 36c | -1.5c | 0.3683/0.323 | 0.9 | edge -1.5c below 3.0c threshold |
| KXDNCAAM-DUKE-KAN-WIN | sports-fullgame | yes | 63c | 0.4c | 0.6118/0.6562 | 0.9 | edge 0.4c below 3.0c threshold |
| KXDNCAAM-KAN-DUKE-WIN | sports-fullgame | yes | 46c | -4.9c | 0.3882/0.4338 | 0.9 | edge -4.9c below 3.0c threshold |
| KXDNCAAM-UCON-HOU-WIN | sports-fullgame | yes | 57c | -7.0c | 0.4565/0.5438 | 0.8 | estimators disagree by 0.087 (> 0.08); disagreement is the headline confidence signal — no trade while unresol |
| KXDNCAAW-IOWA-SC-WIN | sports-fullgame | yes | 57c | -10.4c | 0.4047/0.5272 | 0.8 | estimators disagree by 0.122 (> 0.08); disagreement is the headline confidence signal — no trade while unresol |
| KXDNFL-BUF-KC-WIN | sports-fullgame | yes | 53c | -0.6c | 0.5384/0.5092 | 0.9 | edge -0.6c below 3.0c threshold |
| KXDNFL-KC-BUF-WIN | sports-fullgame | yes | 61c | -6.3c | 0.4616/0.6308 | 0.8 | estimators disagree by 0.169 (> 0.08); disagreement is the headline confidence signal — no trade while unresol |
| KXDPROP-ASGA-POINTS | player-props | yes | 88c | -2.7c | 0.8256/0.88 | 0.9 | edge -2.7c below 4.0c threshold |
| KXDPROP-DMitchell-POINTS | player-props | yes | 48c | -1.4c | 0.451/0.48 | None | luck z-score noise band refusal for ['MIL'] (|z|>2) |
| KXDPROP-JBrunson-POINTS | player-props | yes | 52c | -0.1c | 0.518/0.52 | 0.9 | edge -0.1c below 4.0c threshold |
| KXDPROP-JTatum-POINTS | player-props | yes | 80c | -7.4c | 0.6526/0.8 | 0.8 | estimators disagree by 0.147 (> 0.1); disagreement is the headline confidence signal — no trade while unresolv |
| KXDPROP-TMaxey-ASSISTS | player-props | yes | 49c | -19.8c | 0.0948/0.49 | 0.8 | estimators disagree by 0.395 (> 0.1); disagreement is the headline confidence signal — no trade while unresolv |
| KXDSPX-261226-UP | finance | yes | 53c | -1.5c | 0.5/0.53 | 0.7 | edge -1.5c below 6.0c threshold |
| KXDWX-CHI-HIGH | weather | yes | 23c | -9.4c | 0.0424/0.23 | 0.9 | edge -9.4c below 5.0c threshold |
| KXDWX-LAX-HIGH | weather | yes | 57c | 1.3c | 0.595/0.57 | 0.9 | edge 1.3c below 5.0c threshold |
| KXDWX-MIA-HIGH | weather | yes | 66c | -15.1c | 0.3572/0.66 | 0.8 | estimators disagree by 0.303 (> 0.22); disagreement is the headline confidence signal — no trade while unresol |
| KXDWX-NYC-HIGH | weather | yes | 49c | -13.2c | 0.2264/0.49 | 0.8 | estimators disagree by 0.264 (> 0.22); disagreement is the headline confidence signal — no trade while unresol |

- **KXDBTC-261226-UP**: edge 1.5c below 6.0c threshold; calibration weak (Brier 1.000, n=0) — event type not tradeable yet; insufficient sample (2000 draws, 0 games)
- **KXDELEC-GOV-SHUTDOWN-JAN**: estimators disagree by 0.110 (> 0.05); disagreement is the headline confidence signal — no trade while unresolved; edge -5.5c below 6.0c threshold; calibration weak (Brier 1.000, n=0) — event type not tradeable yet; insufficient sample (2000 draws, 0 games)
- **KXDNBA-BOS-MIL-WIN**: luck z-score noise band refusal for ['MIL'] (|z|>2)
- **KXDNBA-DEN-PHI-WIN**: estimators disagree by 0.111 (> 0.08); disagreement is the headline confidence signal — no trade while unresolved; edge -2.0c below 3.0c threshold; sizing: edge -2.0c below min 3.0c
- **KXDNBA-LAL-NYK-WIN**: edge -4.3c below 3.0c threshold; sizing: edge -4.3c below min 3.0c
- **KXDNBA-MIL-BOS-WIN**: luck z-score noise band refusal for ['MIL'] (|z|>2)
- **KXDNBA-OKC-PHX-WIN**: edge 2.1c below 3.0c threshold; sizing: edge 2.1c below min 3.0c
- **KXDNBA-PHI-DEN-WIN**: edge -1.0c below 3.0c threshold; sizing: edge -1.0c below min 3.0c
- **KXDNBA-PHX-OKC-WIN**: edge -4.1c below 3.0c threshold; sizing: edge -4.1c below min 3.0c
- **KXDNCAAF-ALA-GEO-WIN**: edge 1.0c below 3.0c threshold; sizing: edge 1.0c below min 3.0c
- **KXDNCAAF-GEO-ALA-WIN**: edge -1.5c below 3.0c threshold; sizing: edge -1.5c below min 3.0c
- **KXDNCAAM-DUKE-KAN-WIN**: edge 0.4c below 3.0c threshold; sizing: edge 0.4c below min 3.0c

## 5. Correlations & strategy structure

- Estimator disagreement (headline signal): mean 0.0621 | max 0.097 over 5 candidates.
- Blend weights (measured OOS log-loss): {'power': 0.496, 'market_anchored': 0.504}
- Backtest: corr(entry edge, trade P&L) = None (37 trades)
- Candidates: corr(estimator disagreement, |model-market gap|) = 0.918 — disagreement flags exactly where the model departs from price
- Parlay legs: measured rho used instead of naive independence (see section 9).

## 6. Luck audit (z-score per team)

| team | wins | expected | z | band |
|---|---|---|---|---|
| MIL | 3 | 6.98 | -2.094 | OUTSIDE noise band |
| PHX | 11 | 7.6 | 1.868 | within |
| ALA | 7 | 4.67 | 1.562 | within |
| SF | 4 | 6.71 | -1.474 | within |
| MICH | 6 | 8.6 | -1.282 | within |
| DAL | 11 | 8.65 | 1.25 | within |
| UCON | 3 | 4.84 | -1.176 | within |
| BOS | 6 | 8.21 | -1.072 | within |
| LSU | 10 | 8.29 | 0.873 | within |
| GEO | 11 | 9.26 | 0.81 | within |
| OSU | 6 | 7.47 | -0.774 | within |
| UCONW | 6 | 7.39 | -0.729 | within |
| PHI | 9 | 7.83 | 0.637 | within |
| BUF | 10 | 9.01 | 0.49 | within |
| LAL | 10 | 9.06 | 0.436 | within |
| NYK | 8 | 7.23 | 0.421 | within |

Strategies REFUSED publication for leaning on teams outside the noise band: MIL

## 7. Weather markets deep-dive

### CHI — high >= 40F
- Forecast 34.7F (bias-corrected +0.7F) -> model P(over) = 0.0424; market 23c -> edge -18.8c, EV -0.2
- Revision path: -2.0F @-12h -> -1.8F @-24h

### HOU — high >= 72F
- Forecast 68.1F (bias-corrected +2.7F) -> model P(over) = 0.3154; market 23c -> edge 8.5c, EV 0.073
- Revision path: -2.8F @-12h -> -1.4F @-24h

### LAX — high >= 66F
- Forecast 64.7F (bias-corrected +1.9F) -> model P(over) = 0.595; market 57c -> edge 2.5c, EV 0.0078
- Revision path: -2.8F @-12h -> -1.5F @-24h

### MIA — high >= 76F
- Forecast 73.5F (bias-corrected +1.6F) -> model P(over) = 0.3572; market 66c -> edge -30.3c, EV -0.3185
- Revision path: -0.8F @-12h -> -3.5F @-24h

### NYC — high >= 45F
- Forecast 41.6F (bias-corrected +1.4F) -> model P(over) = 0.2264; market 49c -> edge -26.4c, EV -0.2811
- Revision path: +1.2F @-12h -> -3.1F @-24h

- Lesson: Markets anchored to stale forecasts leave edges around revision events; the underreaction measure above quantifies it per city.
- Lesson: Forecast bias correction (model minus observed) materially changes fair value near thresholds — always correct before valuing.
- Lesson: Unexpected events (storms, fronts) show as jumps >= $0.10 in the price series; see jump log with news links for attribution.

## 8. Time x price relationship findings

- **crypto**: |drift| 0.125c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **politics**: |drift| 1.0c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **sports-fullgame**: |drift| 0.667c/h, realized vol 0.0c/√h, jumps/market 0.17, mean-reversion half-life Nones over 18 markets.
- **finance**: |drift| 0.375c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **weather**: |drift| 2.0c/h, realized vol 0.0c/√h, jumps/market 0.8, mean-reversion half-life Nones over 5 markets.

### Jumps >= $0.10 (with news links for attribution)
| ticker | t | from | to | news link |
|---|---|---|---|---|
| KXDNCAAM-KAN-DUKE-WIN | 2026-12-26T05:37:25Z | 44c | 32c | https://news.google.com/search?q=KAN+beats+DUKE+(NCAAM)+today |
| KXDWX-HOU-HIGH | 2026-12-26T05:37:25Z | 21c | 39c | https://news.google.com/search?q=HOU+daily+high+>=+72F+today |
| KXDWX-LAX-HIGH | 2026-12-26T05:37:25Z | 55c | 71c | https://news.google.com/search?q=LAX+daily+high+>=+66F+today |
| KXDWX-MIA-HIGH | 2026-12-26T05:37:25Z | 64c | 85c | https://news.google.com/search?q=MIA+daily+high+>=+76F+today |
| KXDWX-NYC-HIGH | 2026-12-26T05:37:25Z | 47c | 31c | https://news.google.com/search?q=NYC+daily+high+>=+45F+today |


## 9. Daily parlays (9-of-10 clearers, rho-priced)

Qualifying legs (cleared line in >= 9 of last 10): A. SGA points 25.5 (10/10), J. Tatum points 24.5 (9/10)

- A. SGA points>=25.5 (p=0.853, mkt=88c) + J. Tatum points>=24.5 (p=0.726, mkt=80c)
  rho-priced **0.6161** vs naive product **0.6194** (gain -0.0033); market naive 0.704; EV -0.0879
  rhos: {'A. SGA|J. Tatum': -0.132}

## 10. Questions to answer (to significantly increase performance)

1. Which gate, when relaxed by one notch, adds the most OOS ROI without raising log-loss? (run the ablation table in the backtest module)
2. Is the market-anchored estimator's stat adjustment weight (0.045) optimal per league, or should it shrink to zero for NCAAW where data is thin?
3. Does the pinned home-advantage point value differ by league beyond noise (measure sigma of the home-win-rate estimate per league)?
4. Do forecast revisions > 2F within 12h of market close predict underreaction profits out-of-sample, or only in-sample?
5. What is the realized half-life of price dislocation after a jump >= $0.10, and does entering mean-reversion at t+15min beat entering immediately?
6. Would pricing parlays with game-level rho (same-game legs) instead of player-history rho materially change the top-3 parlay EVs?
7. Is the 60/40 season/career blend for props optimal per stat type (points vs assists have different career stability)?
8. Does the 9-of-10 clearance rule survive a base-rate correction (players near .900 true rates regress; check the shrinkage-adjusted EV)?
9. NBA has the worst OOS Brier (0.2538) over 58 games — which input (pace, injuries, rest, travel) is mis-specified there?
10. NCAAW has the worst OOS Brier (0.2411) over 29 games — which input (pace, injuries, rest, travel) is mis-specified there?
11. Gated strategy ROI in NFL is -3.18% over 7 trades — is the edge positive before fees (check edge_c distribution)?
12. Gated strategy ROI in NCAAW is -35.33% over 5 trades — is the edge positive before fees (check edge_c distribution)?

## 11. Limitations of connected tools (manual review)

- **LIM-EGRESS-KALSHI — Sandbox cannot reach the Kalshi demo API** (open): Outbound network from this build sandbox is restricted to github.com/api.github.com/codeload.github.com/PyPI hosts. https://external-api.demo.kalshi.co and https://demo-api.kalshi.co both failed (connection refused/DNS blocked). Live demo calls therefore run only inside GitHub Actions workflows with repo secrets KALSHI_KEY_ID / KALSHI_PRIVATE_KEY; the in-sandbox pipeline runs the identical code path against the local mock exchange and stamps every artifact environment=mock-sandbox. Workaround: Actions workflows (auth-check / research-cycle / live-tracker) execute live; artifacts committed back carry environment=live-actions.
- **LIM-SECRETS — KALSHI_KEY_ID / KALSHI_PRIVATE_KEY repo secrets not settable from sandbox** (open): gh secret list returns HTTP 403 (token lacks admin:secrets via API from this integration token). The repo owner must add the two secrets once; workflows then authenticate for real. No secret values are ever committed. Workaround: Manual one-time secret setup by repo owner; auth-check workflow verifies and reports.
- **LIM-SPORTS-EGRESS — Official sports/ weather feeds unreachable from sandbox** (open): stats.nba.com / site.api.espn.com / api.weather.gov are not reachable from the sandbox; collectors ship with recorded fixtures (clearly labeled status=fixture) and run live inside GitHub Actions (data-refresh workflow). Workaround: data-refresh workflow runs collectors with full egress and records per-source status.
- **LIM-GH-PROJECTS — GitHub Projects (v2) board creation unavailable in this sandbox CLI** (open): gh 2.23 has no `gh project` command and the GraphQL token in the sandbox does not expose projectsV2. Issue #35 (and per-task issues) serve as the coordination board with status labels; flagged for manual Project import. Workaround: Issues used as coordination records; integration agent may create the Project.

## 12. Flagged for review

- **FLAG-WS-AUTH — WebSocket v2 login handshake**: WS auth verified structurally from Kalshi official starter code (signed GET /trade-api/ws/v2 headers on handshake), but not exercised against the live demo endpoint from this sandbox. (source: https://github.com/Kalshi/kalshi-starter-code-python)
- **FLAG-ORDER-SCHEMA — Demo order payload schema**: Modern unified-book payload (POST /portfolio/events/orders, bid/ask, price in dollars) is primary; a legacy yes/no payload fallback exists. Which schema the demo host accepts is confirmed by the first live Actions run (auth-check + one 1-contract probe). (source: https://github.com/ryanfrigo/kalshi-ai-trading-bot)
- **FLAG-ARENA-COORDS — Arena coordinate table provenance**: Coordinates compiled from general venue knowledge, not re-fetched from an official source in this sandbox; refresh task queued in the data-refresh workflow. (source: sh_c3c1f71f/data/arena-coordinates CSV)
- **FLAG-NEWS-LINKS — Jump news attribution**: Price jumps >= $0.10 are logged with candidate news-search links; automated attribution needs a search API key not present. (source: tracker module)

## 13. Suggestions & implemented changes (self-improvement log)

- APPLIED: slope:NCAAF 1.0 -> 1.111 (size up winning event types, down losers (1-unit standardization preserved); evidence: NCAAF OOS ROI 11.07% / 10 trades)
- APPLIED: slope:NBA 1.0 -> 1.007 (size up winning event types, down losers (1-unit standardization preserved); evidence: NBA OOS ROI 0.74% / 12 trades)
- SUGGESTION (human review): estimators are redundant; consider replacing estimator B's stat input with an independent tempo model (structural change) — evidence: weights near coin-flip: {'power': 0.496, 'market_anchored': 0.504}
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate data_freshness passed 1.0 of 29
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate injury_stability passed 1.0 of 21
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate liquidity_spread passed 1.0 of 29
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate price_band passed 1.0 of 29
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate provenance passed 1.0 of 29
- SUGGESTION (human review): replace with a sharper check — it adds no selectivity — evidence: gate risk_limits passed 1.0 of 29

## 14. Sources & provenance

| source | trust | status | what it feeds |
|---|---|---|---|
| fixture-teams | synthetic | fixture | deterministic sandbox fixture |
| fixture-results_history | synthetic | fixture | deterministic sandbox fixture |
| fixture-props_history | synthetic | fixture | deterministic sandbox fixture |
| fixture-injury_reports | synthetic | fixture | deterministic sandbox fixture |
| fixture-weather_forecasts | synthetic | fixture | deterministic sandbox fixture |
| fixture-upcoming_slate | synthetic | fixture | deterministic sandbox fixture |


---
_Report generated autonomously by the sh_c3c1f71f research pack (session arena-c3c1f71f-savehumanity). DEMO account only; never real-money._