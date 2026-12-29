# TRADE ANALYSIS & STRATEGY RESEARCH

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests only. Archived Kalshi DEMO quotes are not official statistics or verified fills; official-final paper settlements are reported separately. Verified-demo performance is zero in this harness because it places no orders.

Strategy: `SH-REPLAY-DEMO-CONSERVATIVE-V1`
Pre-registration SHA-256: `b33a8806ca949204b737b5ffe70567e2ca39b7d1aba0c17755a6d1ba0b78fb3a`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'entries': 34, 'first_bad_seq': None, 'ok': True}**

## 1. Portfolio performance — evidence classes kept separate

| Evidence class | Metric | Value |
|---|---|---|
| Paper / Kalshi DEMO archive + official final | Evaluations | 34 |
| Paper / Kalshi DEMO archive + official final | Paper trades | 0 |
| Paper / Kalshi DEMO archive + official final | Settled paper trades | 0 |
| Paper / Kalshi DEMO archive + official final | Cost basis (USD) | 0 |
| Paper / Kalshi DEMO archive + official final | Paper PnL (USD) | 0 |
| Paper / Kalshi DEMO archive + official final | Paper ROI (%) | — |
| Evidence accounting | Paper records (execution class) | 34 |
| Evidence accounting | Synthetic-fixture market rows | 0 |
| Evidence accounting | Archived-demo market rows | 34 |
| Evidence accounting | Official-final settlement rows | 34 |
| Paper / all classes | Open paper trades | 0 |
| Paper / all classes | Rejected evaluations | 34 |
| Official final feed | Settled paper records using official outcomes | 0 |
| Verified Kalshi demo | Verified demo trades | 0 |
| Verified Kalshi demo | Verified demo PnL / ROI | N/A — no demo order or fill in this harness |

### Calibration (prior events only)

| Metric | Value |
|---|---|
| Prior prediction rows | 0 |
| Model log-loss | — |
| Market log-loss | — |
| Model weight | 0.5 |
| Market weight | 0.5 |
| Calibrated for live anchoring? | False |

## 2. Every paper trade — entry, exit, market conditions, and gates

No paper trades were accepted. Rejected evaluations are retained below; this is a valid fail-closed result.

## 3. Every evaluation — accepted, rejected, and not executed

| ID | Game | League | Side | Price $ | Model p | EV $ | Units | Decision | Gates | Failed gates | Concerns |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 401909100 | NBA | yes | 0.62 | 0.6309 | -0.0056 | 0 | REJECT | 4/10 (40.0%) | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 2 | 401873143 | NFL | no | 0.35 | 0.3734 | 0.0075 | 0 | REJECT | 4/10 (40.0%) | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 3 | 401909101 | NBA | yes | 0.43 | 0.6271 | 0.18 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 4 | 401910188 | NBA | no | 0.34 | 0.4928 | 0.1371 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 5 | 401910191 | NBA | no | 0.4 | 0.4997 | 0.0829 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 6 | 401910192 | NBA | yes | 0.38 | 0.5 | 0.1036 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 7 | 401910193 | NBA | no | 0.44 | 0.5013 | 0.0441 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 8 | 401910194 | NBA | yes | 0.24 | 0.4928 | 0.24 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 9 | 401910187 | NBA | yes | 0.33 | 0.4964 | 0.1509 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 10 | 401874418 | NCAA Football | yes | 0.25 | 0.6554 | 0.3923 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 11 | 401873145 | NFL | yes | 0.2 | 0.6435 | 0.4323 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 12 | 401910189 | NBA | yes | 0.44 | 0.502 | 0.0448 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK, LIQUIDITY | PROVENANCE, LUCK_BAND, INJURY_RISK, LIQUIDITY |
| 13 | 401910190 | NBA | no | 0.45 | 0.4976 | 0.0302 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 14 | 401873146 | NFL | yes | 0.38 | 0.6319 | 0.2354 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 15 | 401873149 | NFL | yes | 0.59 | 0.633 | 0.0261 | 0 | REJECT | 4/10 (40.0%) | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 16 | 401873151 | NFL | yes | 0.56 | 0.638 | 0.0608 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 17 | 401873144 | NFL | yes | 0.38 | 0.6476 | 0.2511 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 18 | 401873148 | NFL | no | 0.24 | 0.3633 | 0.1105 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 19 | 401873150 | NFL | yes | 0.34 | 0.6356 | 0.2799 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 20 | 401910195 | NBA | no | 0.1 | 0.5662 | 0.4599 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 21 | 401873152 | NFL | yes | 0.6 | 0.6266 | 0.0098 | 0 | REJECT | 4/10 (40.0%) | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS | PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 22 | 401873153 | NFL | yes | 0.43 | 0.6476 | 0.2005 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 23 | 401910200 | NBA | yes | 0.44 | 0.5352 | 0.0779 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 24 | 401910196 | NBA | no | 0.23 | 0.6002 | 0.3578 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 25 | 401910197 | NBA | no | 0.22 | 0.8401 | 0.6081 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |
| 26 | 401910198 | NBA | no | 0.22 | 0.5364 | 0.3044 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |
| 27 | 401910199 | NBA | no | 0.26 | 0.4019 | 0.1285 | 0 | REJECT | 7/10 (70.0%) | PROVENANCE, LUCK_BAND, INJURY_RISK | PROVENANCE, LUCK_BAND, INJURY_RISK |
| 28 | 401910204 | NBA | no | 0.51 | 0.5091 | -0.0184 | 0 | REJECT | 6/10 (60.0%) | EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS | EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 29 | 401910201 | NBA | yes | 0.53 | 0.6455 | 0.0981 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |
| 30 | 401910203 | NBA | no | 0.19 | 0.4738 | 0.2731 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |
| 31 | 401873154 | NFL | yes | 0.38 | 0.6435 | 0.247 | 0 | REJECT | 6/10 (60.0%) | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK | PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK |
| 32 | 401910202 | NBA | no | 0.37 | 0.4561 | 0.0698 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |
| 33 | 401910205 | NBA | yes | 0.19 | 0.1956 | -0.0052 | 0 | REJECT | 6/10 (60.0%) | EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS | EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS |
| 34 | 401910206 | NBA | no | 0.48 | 0.8116 | 0.3142 | 0 | REJECT | 8/10 (80.0%) | LUCK_BAND, INJURY_RISK | LUCK_BAND, INJURY_RISK |

### Rejection reasoning and concerns

- **401909100 (KXNBAGAME-26DEC25OKCMIN-MIN)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6717, disagreement=0.0817 (headline); blend=0.6309; market-anchor final home=0.6309 (calibrated=False, n=0); side=YES price=$0.6200 (explicit_home_price), model side p=0.6309, net EV=$-0.0056/contract; 4/10 gates (40.0%); sizing=None tier; disagreement=0.0817; EV=$-0.0056; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'EDGE_EV', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=FAIL, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401873143 (KXNFLGAME-26DEC25LARSEA-SEA)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6633, disagreement=0.0733 (headline); blend=0.6266; market-anchor final home=0.6266 (calibrated=False, n=0); side=NO price=$0.3500 (explicit_away_price), model side p=0.3734, net EV=$0.0075/contract; 4/10 gates (40.0%); sizing=None tier; disagreement=0.0733; EV=$0.0075; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'EDGE_EV', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=FAIL, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401909101 (KXNBAGAME-26DEC25DENGSW-GSW)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6643, disagreement=0.0743 (headline); blend=0.6271; market-anchor final home=0.6271 (calibrated=False, n=0); side=YES price=$0.4300 (explicit_home_price), model side p=0.6271, net EV=$0.1800/contract; 6/10 gates (60.0%); sizing=Medium tier; disagreement=0.0743; EV=$0.1800; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910188 (KXNBAGAME-26DEC26CHAATL-ATL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.5142, disagreement=0.0141 (headline); blend=0.5072; market-anchor final home=0.5072 (calibrated=False, n=2); side=NO price=$0.3400 (explicit_away_price), model side p=0.4928, net EV=$0.1371/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0141; EV=$0.1371; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910191 (KXNBAGAME-26DEC26TORORL-ORL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.5005, disagreement=0.0004 (headline); blend=0.5003; market-anchor final home=0.5003 (calibrated=False, n=2); side=NO price=$0.4000 (explicit_away_price), model side p=0.4997, net EV=$0.0829/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0004; EV=$0.0829; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910192 (KXNBAGAME-26DEC26DETCHI-CHI)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.5000, disagreement=0.0001 (headline); blend=0.5000; market-anchor final home=0.5000 (calibrated=False, n=2); side=YES price=$0.3800 (explicit_home_price), model side p=0.5000, net EV=$0.1036/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0001; EV=$0.1036; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910193 (KXNBAGAME-26DEC26PHXDAL-DAL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.4973, disagreement=0.0028 (headline); blend=0.4987; market-anchor final home=0.4987 (calibrated=False, n=2); side=NO price=$0.4400 (explicit_away_price), model side p=0.5013, net EV=$0.0441/contract; 7/10 gates (70.0%); sizing=Medium tier; disagreement=0.0028; EV=$0.0441; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910194 (KXNBAGAME-26DEC26MEMLAC-LAC)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.4855, disagreement=0.0146 (headline); blend=0.4928; market-anchor final home=0.4928 (calibrated=False, n=2); side=YES price=$0.2400 (explicit_home_price), model side p=0.4928, net EV=$0.2400/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0146; EV=$0.2400; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910187 (KXNBAGAME-26DEC26PORWAS-WAS)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.4928, disagreement=0.0073 (headline); blend=0.4964; market-anchor final home=0.4964 (calibrated=False, n=2); side=YES price=$0.3300 (explicit_home_price), model side p=0.4964, net EV=$0.1509/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0073; EV=$0.1509; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401874418 (KXNCAAFGAME-26DEC26JMUPITT-PITT)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.7208, disagreement=0.1308 (headline); blend=0.6554; market-anchor final home=0.6554 (calibrated=False, n=2); side=YES price=$0.2500 (explicit_home_price), model side p=0.6554, net EV=$0.3923/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.1308; EV=$0.3923; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873145 (KXNFLGAME-26DEC26CININD-IND)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6970, disagreement=0.1070 (headline); blend=0.6435; market-anchor final home=0.6435 (calibrated=False, n=2); side=YES price=$0.2000 (explicit_home_price), model side p=0.6435, net EV=$0.4323/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.1070; EV=$0.4323; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910189 (KXNBAGAME-26DEC26INDUTA-UTA)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.5040, disagreement=0.0039 (headline); blend=0.5020; market-anchor final home=0.5020 (calibrated=False, n=2); side=YES price=$0.4400 (explicit_home_price), model side p=0.5020, net EV=$0.0448/contract; 6/10 gates (60.0%); sizing=Medium tier; disagreement=0.0039; EV=$0.0448; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK', 'LIQUIDITY']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=FAIL, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK, LIQUIDITY; no position, no PnL.
- **401910190 (KXNBAGAME-26DEC26NOPBKN-BKN)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5001, B=0.5048, disagreement=0.0047 (headline); blend=0.5024; market-anchor final home=0.5024 (calibrated=False, n=2); side=NO price=$0.4500 (explicit_away_price), model side p=0.4976, net EV=$0.0302/contract; 7/10 gates (70.0%); sizing=Medium tier; disagreement=0.0047; EV=$0.0302; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873146 (KXNFLGAME-26DEC27TBATL-ATL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6737, disagreement=0.0837 (headline); blend=0.6319; market-anchor final home=0.6319 (calibrated=False, n=10); side=YES price=$0.3800 (explicit_home_price), model side p=0.6319, net EV=$0.2354/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.0837; EV=$0.2354; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873149 (KXNFLGAME-26DEC27CLEBAL-BAL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6760, disagreement=0.0860 (headline); blend=0.6330; market-anchor final home=0.6330 (calibrated=False, n=10); side=YES price=$0.5900 (explicit_home_price), model side p=0.6330, net EV=$0.0261/contract; 4/10 gates (40.0%); sizing=None tier; disagreement=0.0860; EV=$0.0261; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'EDGE_EV', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=FAIL, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401873151 (KXNFLGAME-26DEC27NENYJ-NYJ)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6860, disagreement=0.0960 (headline); blend=0.6380; market-anchor final home=0.6380 (calibrated=False, n=10); side=YES price=$0.5600 (explicit_home_price), model side p=0.6380, net EV=$0.0608/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.0960; EV=$0.0608; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873144 (KXNFLGAME-26DEC27CARPIT-PIT)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.7053, disagreement=0.1153 (headline); blend=0.6476; market-anchor final home=0.6476 (calibrated=False, n=10); side=YES price=$0.3800 (explicit_home_price), model side p=0.6476, net EV=$0.2511/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.1153; EV=$0.2511; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873148 (KXNFLGAME-26DEC27ARINO-NO)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6835, disagreement=0.0935 (headline); blend=0.6367; market-anchor final home=0.6367 (calibrated=False, n=10); side=NO price=$0.2400 (explicit_away_price), model side p=0.3633, net EV=$0.1105/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.0935; EV=$0.1105; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873150 (KXNFLGAME-26DEC27LACMIA-MIA)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6813, disagreement=0.0913 (headline); blend=0.6356; market-anchor final home=0.6356 (calibrated=False, n=10); side=YES price=$0.3400 (explicit_home_price), model side p=0.6356, net EV=$0.2799/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.0913; EV=$0.2799; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910195 (KXNBAGAME-26DEC27OKCHOU-HOU)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.4421, B=0.4255, disagreement=0.0166 (headline); blend=0.4338; market-anchor final home=0.4338 (calibrated=False, n=10); side=NO price=$0.1000 (explicit_away_price), model side p=0.5662, net EV=$0.4599/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0166; EV=$0.4599; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873152 (KXNFLGAME-26DEC27TENLV-LV)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6633, disagreement=0.0733 (headline); blend=0.6266; market-anchor final home=0.6266 (calibrated=False, n=10); side=YES price=$0.6000 (explicit_home_price), model side p=0.6266, net EV=$0.0098/contract; 4/10 gates (40.0%); sizing=None tier; disagreement=0.0733; EV=$0.0098; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'EDGE_EV', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=FAIL, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401873153 (KXNFLGAME-26DEC27SFKC-KC)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.7053, disagreement=0.1153 (headline); blend=0.6476; market-anchor final home=0.6476 (calibrated=False, n=10); side=YES price=$0.4300 (explicit_home_price), model side p=0.6476, net EV=$0.2005/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.1153; EV=$0.2005; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910200 (KXNBAGAME-26DEC27UTASAC-SAC)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5333, B=0.5370, disagreement=0.0037 (headline); blend=0.5352; market-anchor final home=0.5352 (calibrated=False, n=10); side=YES price=$0.4400 (explicit_home_price), model side p=0.5352, net EV=$0.0779/contract; 7/10 gates (70.0%); sizing=High tier; disagreement=0.0037; EV=$0.0779; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910196 (KXNBAGAME-26DEC27WASCLE-CLE)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.4176, B=0.3820, disagreement=0.0356 (headline); blend=0.3998; market-anchor final home=0.3998 (calibrated=False, n=10); side=NO price=$0.2300 (explicit_away_price), model side p=0.6002, net EV=$0.3578/contract; 7/10 gates (70.0%); sizing=Medium tier; disagreement=0.0356; EV=$0.3578; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910197 (KXNBAGAME-26DEC27CHAMIA-MIA)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.1488, B=0.1710, disagreement=0.0222 (headline); blend=0.1599; market-anchor final home=0.1599 (calibrated=False, n=10); side=NO price=$0.2200 (explicit_away_price), model side p=0.8401, net EV=$0.6081/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0222; EV=$0.6081; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910198 (KXNBAGAME-26DEC27BKNNYK-NYK)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.4586, B=0.4685, disagreement=0.0099 (headline); blend=0.4636; market-anchor final home=0.4636 (calibrated=False, n=10); side=NO price=$0.2200 (explicit_away_price), model side p=0.5364, net EV=$0.3044/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0099; EV=$0.3044; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910199 (KXNBAGAME-26DEC27MILORL-ORL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5826, B=0.6135, disagreement=0.0309 (headline); blend=0.5981; market-anchor final home=0.5981 (calibrated=False, n=10); side=NO price=$0.2600 (explicit_away_price), model side p=0.4019, net EV=$0.1285/contract; 7/10 gates (70.0%); sizing=Medium tier; disagreement=0.0309; EV=$0.1285; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910204 (KXNBAGAME-26DEC27MINGSW-GSW)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.4918, B=0.4900, disagreement=0.0018 (headline); blend=0.4909; market-anchor final home=0.4909 (calibrated=False, n=10); side=NO price=$0.5100 (explicit_away_price), model side p=0.5091, net EV=$-0.0184/contract; 6/10 gates (60.0%); sizing=None tier; disagreement=0.0018; EV=$-0.0184; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401910201 (KXNBAGAME-26DEC27PORDET-DET)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.6540, B=0.6370, disagreement=0.0170 (headline); blend=0.6455; market-anchor final home=0.6455 (calibrated=False, n=10); side=YES price=$0.5300 (explicit_home_price), model side p=0.6455, net EV=$0.0981/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0170; EV=$0.0981; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910203 (KXNBAGAME-26DEC27INDDEN-DEN)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5333, B=0.5190, disagreement=0.0143 (headline); blend=0.5262; market-anchor final home=0.5262 (calibrated=False, n=10); side=NO price=$0.1900 (explicit_away_price), model side p=0.4738, net EV=$0.2731/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0143; EV=$0.2731; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401873154 (KXNFLGAME-26DEC27JACDAL-DAL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5900, B=0.6970, disagreement=0.1070 (headline); blend=0.6435; market-anchor final home=0.6435 (calibrated=False, n=10); side=YES price=$0.3800 (explicit_home_price), model side p=0.6435, net EV=$0.2470/contract; 6/10 gates (60.0%); sizing=Low tier; disagreement=0.1070; EV=$0.2470; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['PROVENANCE', 'AGREEMENT', 'LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=FAIL, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: PROVENANCE, AGREEMENT, LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910202 (KXNBAGAME-26DEC27ATLSAS-SAS)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.5498, B=0.5380, disagreement=0.0118 (headline); blend=0.5439; market-anchor final home=0.5439 (calibrated=False, n=10); side=NO price=$0.3700 (explicit_away_price), model side p=0.4561, net EV=$0.0698/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0118; EV=$0.0698; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.
- **401910205 (KXNBAGAME-26DEC27PHILAC-LAC)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.1797, B=0.2115, disagreement=0.0318 (headline); blend=0.1956; market-anchor final home=0.1956 (calibrated=False, n=10); side=YES price=$0.1900 (explicit_home_price), model side p=0.1956, net EV=$-0.0052/contract; 6/10 gates (60.0%); sizing=None tier; disagreement=0.0318; EV=$-0.0052; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'INJURY_RISK', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, INJURY_RISK, RISK_LIMITS; no position, no PnL.
- **401910206 (KXNBAGAME-26DEC27MEMLAL-LAL)**: SH-REPLAY-DEMO-CONSERVATIVE-V1: A=0.1797, B=0.1970, disagreement=0.0173 (headline); blend=0.1884; market-anchor final home=0.1884 (calibrated=False, n=10); side=NO price=$0.4800 (explicit_away_price), model side p=0.8116, net EV=$0.3142/contract; 8/10 gates (80.0%); sizing=High tier; disagreement=0.0173; EV=$0.3142; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['LUCK_BAND', 'INJURY_RISK']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=FAIL, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
  Concerns: LUCK_BAND, INJURY_RISK; no position, no PnL.

## 4. Signal strength and estimator disagreement

| Game | Estimator A | Estimator B | Disagreement (headline) | Blend | Market home | Final home | MC stderr |
|---|---|---|---|---|---|---|---|
| 401909100 | 0.59 | 0.6717 | 0.0817 | 0.6309 | 0.62 | 0.6309 | see gate SAMPLE_MC |
| 401873143 | 0.59 | 0.6633 | 0.0733 | 0.6266 | 0.66 | 0.6266 | see gate SAMPLE_MC |
| 401909101 | 0.59 | 0.6643 | 0.0743 | 0.6271 | 0.43 | 0.6271 | see gate SAMPLE_MC |
| 401910188 | 0.5001 | 0.5142 | 0.0141 | 0.5072 | 0.67 | 0.5072 | see gate SAMPLE_MC |
| 401910191 | 0.5001 | 0.5005 | 0.0004 | 0.5003 | 0.61 | 0.5003 | see gate SAMPLE_MC |
| 401910192 | 0.5001 | 0.5 | 0.0001 | 0.5 | 0.38 | 0.5 | see gate SAMPLE_MC |
| 401910193 | 0.5001 | 0.4973 | 0.0028 | 0.4987 | 0.57 | 0.4987 | see gate SAMPLE_MC |
| 401910194 | 0.5001 | 0.4855 | 0.0146 | 0.4928 | 0.24 | 0.4928 | see gate SAMPLE_MC |
| 401910187 | 0.5001 | 0.4928 | 0.0073 | 0.4964 | 0.33 | 0.4964 | see gate SAMPLE_MC |
| 401874418 | 0.59 | 0.7208 | 0.1308 | 0.6554 | 0.25 | 0.6554 | see gate SAMPLE_MC |
| 401873145 | 0.59 | 0.697 | 0.107 | 0.6435 | 0.2 | 0.6435 | see gate SAMPLE_MC |
| 401910189 | 0.5001 | 0.504 | 0.0039 | 0.502 | 0.44 | 0.502 | see gate SAMPLE_MC |
| 401910190 | 0.5001 | 0.5048 | 0.0047 | 0.5024 | 0.56 | 0.5024 | see gate SAMPLE_MC |
| 401873146 | 0.59 | 0.6737 | 0.0837 | 0.6319 | 0.38 | 0.6319 | see gate SAMPLE_MC |
| 401873149 | 0.59 | 0.676 | 0.086 | 0.633 | 0.59 | 0.633 | see gate SAMPLE_MC |
| 401873151 | 0.59 | 0.686 | 0.096 | 0.638 | 0.56 | 0.638 | see gate SAMPLE_MC |
| 401873144 | 0.59 | 0.7053 | 0.1153 | 0.6476 | 0.38 | 0.6476 | see gate SAMPLE_MC |
| 401873148 | 0.59 | 0.6835 | 0.0935 | 0.6367 | 0.77 | 0.6367 | see gate SAMPLE_MC |
| 401873150 | 0.59 | 0.6813 | 0.0913 | 0.6356 | 0.34 | 0.6356 | see gate SAMPLE_MC |
| 401910195 | 0.4421 | 0.4255 | 0.0166 | 0.4338 | 0.91 | 0.4338 | see gate SAMPLE_MC |
| 401873152 | 0.59 | 0.6633 | 0.0733 | 0.6266 | 0.6 | 0.6266 | see gate SAMPLE_MC |
| 401873153 | 0.59 | 0.7053 | 0.1153 | 0.6476 | 0.43 | 0.6476 | see gate SAMPLE_MC |
| 401910200 | 0.5333 | 0.537 | 0.0037 | 0.5352 | 0.44 | 0.5352 | see gate SAMPLE_MC |
| 401910196 | 0.4176 | 0.382 | 0.0356 | 0.3998 | 0.78 | 0.3998 | see gate SAMPLE_MC |
| 401910197 | 0.1488 | 0.171 | 0.0222 | 0.1599 | 0.79 | 0.1599 | see gate SAMPLE_MC |
| 401910198 | 0.4586 | 0.4685 | 0.0099 | 0.4636 | 0.79 | 0.4636 | see gate SAMPLE_MC |
| 401910199 | 0.5826 | 0.6135 | 0.0309 | 0.5981 | 0.75 | 0.5981 | see gate SAMPLE_MC |
| 401910204 | 0.4918 | 0.49 | 0.0018 | 0.4909 | 0.5 | 0.4909 | see gate SAMPLE_MC |
| 401910201 | 0.654 | 0.637 | 0.017 | 0.6455 | 0.53 | 0.6455 | see gate SAMPLE_MC |
| 401910203 | 0.5333 | 0.519 | 0.0143 | 0.5262 | 0.83 | 0.5262 | see gate SAMPLE_MC |
| 401873154 | 0.59 | 0.697 | 0.107 | 0.6435 | 0.38 | 0.6435 | see gate SAMPLE_MC |
| 401910202 | 0.5498 | 0.538 | 0.0118 | 0.5439 | 0.64 | 0.5439 | see gate SAMPLE_MC |
| 401910205 | 0.1797 | 0.2115 | 0.0318 | 0.1956 | 0.19 | 0.1956 | see gate SAMPLE_MC |
| 401910206 | 0.1797 | 0.197 | 0.0173 | 0.1884 | 0.54 | 0.1884 | see gate SAMPLE_MC |

Disagreement is the headline confidence signal; the blend and market-anchored probability sit underneath it. A high pass count never overrides a failed hard gate.

## 5. Correlations and research diagnostics

Insufficient settled paper trades for a correlation estimate; no correlation is claimed.

## 6. Daily parlays / player props

No verified player game-log feed was supplied to this harness, so no 9-of-last-10 parlay is priced or published. The canonical pipeline's parlay module remains a separate claimed scope. This is an explicit data gap, not a zero-probability parlay.
