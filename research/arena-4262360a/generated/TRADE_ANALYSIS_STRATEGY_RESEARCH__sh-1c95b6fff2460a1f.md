# TRADE ANALYSIS & STRATEGY RESEARCH

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests, not official statistics, live quotes, verified demo fills, or evidence of profitable betting. Verified-demo performance is reported separately and is zero in this harness.

Strategy: `SH-STRAT-005-walkforward-calibration-v1`
Pre-registration SHA-256: `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 104, 'first_bad_seq': None}**

## 1. Portfolio performance — evidence classes kept separate

| Evidence class | Metric | Value |
|---|---|---|
| Paper / synthetic | Evaluations | 60 |
| Paper / synthetic | Paper trades | 44 |
| Paper / synthetic | Settled paper trades | 44 |
| Paper / synthetic | Cost basis (USD) | 183.357 |
| Paper / synthetic | Paper PnL (USD) | -3.3566 |
| Paper / synthetic | Paper ROI (%) | -1.8307 |
| Paper / synthetic | Paper win rate | 0.5909 |
| Paper / synthetic | Open paper trades | 0 |
| Paper / synthetic | Rejected evaluations | 16 |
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


### Trade 1 — SYN-001 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5240, B=0.4725, disagreement=0.0515 (headline); blend=0.4982; market-anchor final home=0.4982 (calibrated=False, n=0); side=YES price=$0.3949 (explicit_home_price), model side p=0.4982, net EV=$0.0866/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0515; EV=$0.0866; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 1 110 @ NBA Home 1 100; outcome=loss; PnL=$-4.9395.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-001', 'home_price_usd': 0.3949, 'away_price_usd': 0.6051, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.3949 / 0.4982 / $0.0866 per contract
- **Size:** 0.5 unit(s), 12 contract(s), stake $4.9395
- **Outcome / PnL / ROI:** loss / -4.9395213516 / -100.0
- **Pick hash / published before tip:** `2eea3b1d8a421e3f09dd80a9b7f2f31ddc813d9dbb16dc51a0c30985ba14a2f2` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.0866 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.051454 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 5.34732, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011163} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.023113, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004739 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 12, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 3 — SYN-003 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5771, B=0.5380, disagreement=0.0391 (headline); blend=0.5575; market-anchor final home=0.5575 (calibrated=False, n=0); side=YES price=$0.5207 (explicit_home_price), model side p=0.5575, net EV=$0.0194/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.0391; EV=$0.0194; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 1 93 @ NCAA Football Home 1 115; outcome=win; PnL=$1.8473.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-003', 'home_price_usd': 0.5207, 'away_price_usd': 0.4793, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5207 / 0.5575 / $0.0194 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.1527
- **Outcome / PnL / ROI:** win / 1.8473199771999997 / 85.8148892373323
- **Pick hash / published before tip:** `00e8aaeefa0af4427f202e00095718b9229ea5b620b66156d74672af00cfdb07` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.01936 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.039061 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.7306, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011148} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002083 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 4 — SYN-004 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6217, B=0.5450, disagreement=0.0767 (headline); blend=0.5833; market-anchor final home=0.5833 (calibrated=False, n=0); side=YES price=$0.5220 (explicit_home_price), model side p=0.5833, net EV=$0.0439/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0767; EV=$0.0439; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 1 102 @ NCAA Men's Basketball Home 1 106; outcome=win; PnL=$4.1448.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-004', 'home_price_usd': 0.522, 'away_price_usd': 0.478, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5220 / 0.5833 / $0.0439 per contract
- **Size:** 0.5 unit(s), 9 contract(s), stake $4.8552
- **Outcome / PnL / ROI:** win / 4.1448049199999994 / 85.36845279551567
- **Pick hash / published before tip:** `4177b377f286ac6fe5d2bf51bb6074abc8fe1ac2e1de0f42098305dba06e217b` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.043876 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.076684 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 5.45815, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011135} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004698 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 9, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 5 — SYN-005 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5863, B=0.5385, disagreement=0.0478 (headline); blend=0.5624; market-anchor final home=0.5624 (calibrated=False, n=0); side=YES price=$0.4556 (explicit_home_price), model side p=0.5624, net EV=$0.0894/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0478; EV=$0.0894; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 1 118 @ NCAA Women's Basketball Home 1 109; outcome=loss; PnL=$-4.7296.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-005', 'home_price_usd': 0.4556, 'away_price_usd': 0.5444, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4556 / 0.5624 / $0.0894 per contract
- **Size:** 0.5 unit(s), 10 contract(s), stake $4.7296
- **Outcome / PnL / ROI:** loss / -4.729620048 / -100.0
- **Pick hash / published before tip:** `9d9c3719048b2457518a51e48192d51c37357e051707b9d19a41032d035df2eb` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.08944 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.047803 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.7042, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011147} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004556 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 10, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 6 — SYN-006 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6285, B=0.6100, disagreement=0.0185 (headline); blend=0.6193; market-anchor final home=0.6193 (calibrated=False, n=0); side=YES price=$0.5239 (explicit_home_price), model side p=0.6193, net EV=$0.0779/contract; 9/10 gates (90.0%); sizing=High tier; disagreement=0.0185; EV=$0.0779; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 2 80 @ NBA Home 2 114; outcome=win; PnL=$8.7142.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-006', 'home_price_usd': 0.5239, 'away_price_usd': 0.4761, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5239 / 0.6193 / $0.0779 per contract
- **Size:** 1.0 unit(s), 19 contract(s), stake $10.2858
- **Outcome / PnL / ROI:** win / 8.714159709299999 / 84.71995931318276
- **Pick hash / published before tip:** `97a18d9de44d4d9a602ee5abcf6549965f961adfef09b1f4837487eec7e01994` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.077903 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.018526 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 15.60336, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010906} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.009954 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 1.0, 'contracts': 19, 'duplicate': False, 'daily_units_after': 1.0, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 7 — SYN-007 (NO)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.4903, B=0.4870, disagreement=0.0033 (headline); blend=0.4886; market-anchor final home=0.4886 (calibrated=False, n=0); side=NO price=$0.4403 (explicit_away_price), model side p=0.5114, net EV=$0.0538/contract; 10/10 gates (100.0%); sizing=High tier; disagreement=0.0033; EV=$0.0538; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 2 99 @ NFL Home 2 111; outcome=loss; PnL=$-10.0661.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-007', 'home_price_usd': 0.5597, 'away_price_usd': 0.4403, 'selected_price_basis': 'explicit_away_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4403 / 0.5114 / $0.0538 per contract
- **Size:** 1.0 unit(s), 22 contract(s), stake $10.0661
- **Outcome / PnL / ROI:** loss / -10.066111301400001 / -100.0
- **Pick hash / published before tip:** `ee91dacbc5f41994fb7e0052d8ff17b9af161fd30de17f731bb3d104f86bac75` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.053808 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.003283 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.83099, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011177} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.009687 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 1.0, 'contracts': 22, 'duplicate': False, 'daily_units_after': 1.0, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 8 — SYN-008 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8523, B=0.7500, disagreement=0.1023 (headline); blend=0.8011; market-anchor final home=0.8011 (calibrated=False, n=0); side=YES price=$0.5537 (explicit_home_price), model side p=0.8011, net EV=$0.2301/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.1023; EV=$0.2301; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 2 122 @ NCAA Football Home 2 116; outcome=loss; PnL=$-2.2840.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-008', 'home_price_usd': 0.5537, 'away_price_usd': 0.4463, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5537 / 0.8011 / $0.2301 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.2840
- **Outcome / PnL / ROI:** loss / -2.2839925668 / -100.0
- **Pick hash / published before tip:** `99f5144fc345252803d39747ee39d071714ef39aa4f10074d27266ea0d3b987f` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.230145 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.102287 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.36814, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.009682} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002215 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 9 — SYN-009 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8168, B=0.6165, disagreement=0.2003 (headline); blend=0.7166; market-anchor final home=0.7166 (calibrated=False, n=0); side=YES price=$0.4995 (explicit_home_price), model side p=0.7166, net EV=$0.1996/contract; 8/10 gates (80.0%); sizing=Low tier; disagreement=0.2003; EV=$0.1996; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 2 104 @ NCAA Men's Basketball Home 2 85; outcome=loss; PnL=$-2.5850.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-009', 'home_price_usd': 0.4995, 'away_price_usd': 0.5005, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4995 / 0.7166 / $0.1996 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.5850
- **Outcome / PnL / ROI:** loss / -2.5849999125 / -100.0
- **Pick hash / published before tip:** `ce5fb58f8119d26e45bd90df76e7a5ee15c2b86ac8915a47ff576f3ec3c93e81` / True
- **Concerns:** AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.199632 | net EV/contract >= $0.01 |
| AGREEMENT | FAIL | 0.200264 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 6.92291, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010873} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002498 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 10 — SYN-010 (NO)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.2981, B=0.2945, disagreement=0.0036 (headline); blend=0.2963; market-anchor final home=0.2963 (calibrated=False, n=0); side=NO price=$0.6658 (explicit_away_price), model side p=0.7037, net EV=$0.0223/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0036; EV=$0.0223; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 2 120 @ NCAA Women's Basketball Home 2 90; outcome=win; PnL=$2.2304.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-010', 'home_price_usd': 0.3342, 'away_price_usd': 0.6658, 'selected_price_basis': 'explicit_away_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.6658 / 0.7037 / $0.0223 per contract
- **Size:** 0.5 unit(s), 7 contract(s), stake $4.7696
- **Outcome / PnL / ROI:** win / 2.2303699236000005 / 46.76190580556362
- **Pick hash / published before tip:** `63ff6b002f9ec12bb4d469fbdef2a5d1f234b92e99f08e16c347179d5fad97dd` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.022308 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.003633 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 9.37719, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010192} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.011882, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004661 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 7, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 16 — SYN-016 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5782, B=0.4935, disagreement=0.0847 (headline); blend=0.5358; market-anchor final home=0.5358 (calibrated=False, n=0); side=YES price=$0.4484 (explicit_home_price), model side p=0.5358, net EV=$0.0701/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.0847; EV=$0.0701; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 4 109 @ NBA Home 4 81; outcome=loss; PnL=$-2.3286.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-016', 'home_price_usd': 0.4484, 'away_price_usd': 0.5516, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4484 / 0.5358 / $0.0701 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.3286
- **Outcome / PnL / ROI:** loss / -2.328568104 / -100.0
- **Pick hash / published before tip:** `fd9c51125224ecfed2c96173f0ff37f92fad408bee77e65e29a68b9d89c734be` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.070117 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.084661 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 9.55596, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011179} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002242 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 17 — SYN-017 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5811, B=0.5085, disagreement=0.0726 (headline); blend=0.5448; market-anchor final home=0.5448 (calibrated=False, n=0); side=YES price=$0.4336 (explicit_home_price), model side p=0.5448, net EV=$0.0940/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0726; EV=$0.0940; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 4 111 @ NFL Home 4 93; outcome=loss; PnL=$-4.9587.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-017', 'home_price_usd': 0.4336, 'away_price_usd': 0.5664, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4336 / 0.5448 / $0.0940 per contract
- **Size:** 0.5 unit(s), 11 contract(s), stake $4.9587
- **Outcome / PnL / ROI:** loss / -4.9587051008 / -100.0
- **Pick hash / published before tip:** `1ae78330e25e6d93f9ddcb98043ec1b6b942a303041e549bd014669837ed33ec` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.094032 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.072648 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.67119, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011179} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.00477 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 11, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 18 — SYN-018 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7325, B=0.6875, disagreement=0.0450 (headline); blend=0.7100; market-anchor final home=0.7100 (calibrated=False, n=0); side=YES price=$0.5432 (explicit_home_price), model side p=0.7100, net EV=$0.1494/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0450; EV=$0.1494; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 4 85 @ NCAA Football Home 4 115; outcome=win; PnL=$3.9549.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-018', 'home_price_usd': 0.5432, 'away_price_usd': 0.4568, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5432 / 0.7100 / $0.1494 per contract
- **Size:** 0.5 unit(s), 9 contract(s), stake $5.0451
- **Outcome / PnL / ROI:** win / 3.9548757312 / 78.39005583386115
- **Pick hash / published before tip:** `3eb977cc958e84de3b6bb8e8beecf7903ba58b71641d88382b01015191fb9e27` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.149417 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.044972 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.76286, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010364} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004889 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 9, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 19 — SYN-019 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6967, B=0.5805, disagreement=0.1162 (headline); blend=0.6386; market-anchor final home=0.6386 (calibrated=False, n=0); side=YES price=$0.5527 (explicit_home_price), model side p=0.6386, net EV=$0.0686/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1162; EV=$0.0686; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 4 91 @ NCAA Men's Basketball Home 4 108; outcome=win; PnL=$1.7200.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-019', 'home_price_usd': 0.5527, 'away_price_usd': 0.4473, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5527 / 0.6386 / $0.0686 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.2800
- **Outcome / PnL / ROI:** win / 1.7199776412 / 75.43687607104181
- **Pick hash / published before tip:** `3d377f8f670838f11f8c835594fb46e979791d52fe0d06c9e488c8ad11d1438c` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.068599 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.116209 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.93, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011034} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.02156, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002211 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 23 — SYN-023 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7092, B=0.6025, disagreement=0.1067 (headline); blend=0.6559; market-anchor final home=0.6559 (calibrated=False, n=0); side=YES price=$0.3876 (explicit_home_price), model side p=0.6559, net EV=$0.2516/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.1067; EV=$0.2516; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 5 122 @ NCAA Football Home 5 85; outcome=loss; PnL=$-2.4253.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-023', 'home_price_usd': 0.3876, 'away_price_usd': 0.6124, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.3876 / 0.6559 / $0.2516 per contract
- **Size:** 0.25 unit(s), 6 contract(s), stake $2.4253
- **Outcome / PnL / ROI:** loss / -2.4252938208 / -100.0
- **Pick hash / published before tip:** `2a5a46321dd4a9fae90c0bbe2951071c5fe96e67f39b0c611124f736bcc98259` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.251636 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.106704 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.64926, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010943} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002326 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 6, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 24 — SYN-024 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6803, B=0.5430, disagreement=0.1373 (headline); blend=0.6116; market-anchor final home=0.6116 (calibrated=False, n=0); side=YES price=$0.4682 (explicit_home_price), model side p=0.6116, net EV=$0.1260/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1373; EV=$0.1260; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 5 119 @ NCAA Men's Basketball Home 5 108; outcome=loss; PnL=$-2.4281.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-024', 'home_price_usd': 0.4682, 'away_price_usd': 0.5318, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4682 / 0.6116 / $0.1260 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.4281
- **Outcome / PnL / ROI:** loss / -2.428146066 / -100.0
- **Pick hash / published before tip:** `46cfbe2f32b53b4a7c3f1d66fd28c0c6c9419c6d38fd05bb2cac8b47af454d6f` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.126016 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.137291 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.25607, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011139} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002341 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 25 — SYN-025 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5828, B=0.5820, disagreement=0.0008 (headline); blend=0.5824; market-anchor final home=0.5824 (calibrated=False, n=0); side=YES price=$0.5415 (explicit_home_price), model side p=0.5824, net EV=$0.0235/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0008; EV=$0.0235; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 5 103 @ NCAA Women's Basketball Home 5 108; outcome=win; PnL=$3.9701.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-025', 'home_price_usd': 0.5415, 'away_price_usd': 0.4585, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5415 / 0.5824 / $0.0235 per contract
- **Size:** 0.5 unit(s), 9 contract(s), stake $5.0299
- **Outcome / PnL / ROI:** win / 3.9700850175 / 78.9294656333687
- **Pick hash / published before tip:** `bd41fec32ac05a8d0403d9fff583d9ca6734fb6b96f1e55c007e445899ac5371` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.023507 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.000773 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 6.37546, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011029} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004874 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 9, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 29 — SYN-029 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7491, B=0.6820, disagreement=0.0671 (headline); blend=0.7156; market-anchor final home=0.7156 (calibrated=False, n=0); side=YES price=$0.6045 (explicit_home_price), model side p=0.7156, net EV=$0.0943/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0671; EV=$0.0943; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 6 99 @ NCAA Men's Basketball Home 6 118; outcome=win; PnL=$3.0301.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-029', 'home_price_usd': 0.6045, 'away_price_usd': 0.3955, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.6045 / 0.7156 / $0.0943 per contract
- **Size:** 0.5 unit(s), 8 contract(s), stake $4.9699
- **Outcome / PnL / ROI:** win / 3.0301153399999996 / 60.96953042769406
- **Pick hash / published before tip:** `84f36ebcd18fe795dacc0a9c0c8c331b4bb396f8d2dd4a2f26c0a9a7ac2f6f50` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.094331 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.067132 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 5.21129, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010413} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004836 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 8, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 30 — SYN-030 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5485, B=0.4830, disagreement=0.0655 (headline); blend=0.5157; market-anchor final home=0.5157 (calibrated=False, n=0); side=YES price=$0.3964 (explicit_home_price), model side p=0.5157, net EV=$0.1026/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0655; EV=$0.1026; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 6 97 @ NCAA Women's Basketball Home 6 105; outcome=win; PnL=$7.0422.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-030', 'home_price_usd': 0.3964, 'away_price_usd': 0.6036, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.3964 / 0.5157 / $0.1026 per contract
- **Size:** 0.5 unit(s), 12 contract(s), stake $4.9578
- **Outcome / PnL / ROI:** win / 7.0422156864000005 / 142.04360740506743
- **Pick hash / published before tip:** `ed2727e2bfe4495dd26cca8e0a1f1eca87f2d226a8e2cf842c4a724c2790b1d5` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.102591 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.06548 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 5.19034, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011174} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004757 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 12, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 32 — SYN-032 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6733, B=0.5885, disagreement=0.0848 (headline); blend=0.6309; market-anchor final home=0.6309 (calibrated=False, n=0); side=YES price=$0.4848 (explicit_home_price), model side p=0.6309, net EV=$0.1286/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.0848; EV=$0.1286; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 7 105 @ NFL Home 7 108; outcome=win; PnL=$2.4886.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-032', 'home_price_usd': 0.4848, 'away_price_usd': 0.5152, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4848 / 0.6309 / $0.1286 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.5114
- **Outcome / PnL / ROI:** win / 2.488580864 / 99.09062284058346
- **Pick hash / published before tip:** `8b8a841fb903ef4ec4488edc7198680a95fa3fa1a3f354ae0517a454b2114105` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.128605 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.084778 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.83789, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011004} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002424 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 33 — SYN-033 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6488, B=0.5825, disagreement=0.0663 (headline); blend=0.6156; market-anchor final home=0.6156 (calibrated=False, n=0); side=YES price=$0.4391 (explicit_home_price), model side p=0.6156, net EV=$0.1593/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0663; EV=$0.1593; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 7 107 @ NCAA Football Home 7 103; outcome=loss; PnL=$-5.0197.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-033', 'home_price_usd': 0.4391, 'away_price_usd': 0.5609, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4391 / 0.6156 / $0.1593 per contract
- **Size:** 0.5 unit(s), 11 contract(s), stake $5.0197
- **Outcome / PnL / ROI:** loss / -5.0197442162999995 / -100.0
- **Pick hash / published before tip:** `576f30280251c6c5dd2a67932b0952481412a955497e8a7bf1d3e872c344a99f` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.159305 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.06629 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.83875, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011027} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.00483 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 11, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 34 — SYN-034 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8652, B=0.7735, disagreement=0.0917 (headline); blend=0.8194; market-anchor final home=0.8194 (calibrated=False, n=0); side=YES price=$0.7824 (explicit_home_price), model side p=0.8194, net EV=$0.0251/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.0917; EV=$0.0251; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 7 103 @ NCAA Men's Basketball Home 7 133; outcome=win; PnL=$0.6170.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-034', 'home_price_usd': 0.7824, 'away_price_usd': 0.2176, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.7824 / 0.8194 / $0.0251 per contract
- **Size:** 0.25 unit(s), 3 contract(s), stake $2.3830
- **Outcome / PnL / ROI:** win / 0.6170474496 / 25.894239878860496
- **Pick hash / published before tip:** `2cae39aaed286379b73081efeeeffa2724b4776f5169bad2a3c5441f9b8872b6` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.025051 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.091736 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 9.10773, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.009359} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002347 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 3, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 35 — SYN-035 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7620, B=0.6865, disagreement=0.0755 (headline); blend=0.7243; market-anchor final home=0.7243 (calibrated=False, n=0); side=YES price=$0.5974 (explicit_home_price), model side p=0.7243, net EV=$0.1100/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0755; EV=$0.1100; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 7 90 @ NCAA Women's Basketball Home 7 118; outcome=win; PnL=$3.0861.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-035', 'home_price_usd': 0.5974, 'away_price_usd': 0.4026, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5974 / 0.7243 / $0.1100 per contract
- **Size:** 0.5 unit(s), 8 contract(s), stake $4.9139
- **Outcome / PnL / ROI:** win / 3.0861125855999996 / 62.80389283149302
- **Pick hash / published before tip:** `16789e68b9ac7c33424b56afc9816ae3987b19ff82cdb0f005d00f2e4bd30896` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.110018 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.075508 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 10.55907, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010373} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004779 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 8, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 36 — SYN-036 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5859, B=0.5305, disagreement=0.0554 (headline); blend=0.5582; market-anchor final home=0.5582 (calibrated=False, n=0); side=YES price=$0.4966 (explicit_home_price), model side p=0.5582, net EV=$0.0441/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0554; EV=$0.0441; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 8 121 @ NBA Home 8 111; outcome=loss; PnL=$-5.1410.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-036', 'home_price_usd': 0.4966, 'away_price_usd': 0.5034, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4966 / 0.5582 / $0.0441 per contract
- **Size:** 0.5 unit(s), 10 contract(s), stake $5.1410
- **Outcome / PnL / ROI:** loss / -5.140991908 / -100.0
- **Pick hash / published before tip:** `5a8caae482c89812c188978535f0b3675216af5133c1456efbf9fc4e18d53527` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.044109 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.055416 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.5507, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.01116} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004966 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 10, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 37 — SYN-037 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7147, B=0.5930, disagreement=0.1217 (headline); blend=0.6538; market-anchor final home=0.6538 (calibrated=False, n=0); side=YES price=$0.5170 (explicit_home_price), model side p=0.6538, net EV=$0.1194/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.1217; EV=$0.1194; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 8 114 @ NFL Home 8 84; outcome=loss; PnL=$-2.1379.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-037', 'home_price_usd': 0.517, 'away_price_usd': 0.483, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5170 / 0.6538 / $0.1194 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.1379
- **Outcome / PnL / ROI:** loss / -2.13791908 / -100.0
- **Pick hash / published before tip:** `045711b5e0e16f4c559b09d5f524349d543b706e5ed577259cc29f2e77003a4d` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.119358 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.121675 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.54579, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010985} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.017674, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002068 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 38 — SYN-038 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.4994, B=0.4480, disagreement=0.0514 (headline); blend=0.4737; market-anchor final home=0.4737 (calibrated=False, n=0); side=YES price=$0.4232 (explicit_home_price), model side p=0.4737, net EV=$0.0334/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0514; EV=$0.0334; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 8 111 @ NCAA Football Home 8 95; outcome=loss; PnL=$-4.8432.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-038', 'home_price_usd': 0.4232, 'away_price_usd': 0.5768, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4232 / 0.4737 / $0.0334 per contract
- **Size:** 0.5 unit(s), 11 contract(s), stake $4.8432
- **Outcome / PnL / ROI:** loss / -4.8431583552 / -100.0
- **Pick hash / published before tip:** `c7d9fe4593dcc0c68aabbeb97963ea87d85ae113424030f5505a866263243a17` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.033407 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.051389 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.5938, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.01112} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004655 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 11, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 39 — SYN-039 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7708, B=0.6495, disagreement=0.1213 (headline); blend=0.7101; market-anchor final home=0.7101 (calibrated=False, n=0); side=YES price=$0.6214 (explicit_home_price), model side p=0.7101, net EV=$0.0723/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1213; EV=$0.0723; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 8 100 @ NCAA Men's Basketball Home 8 117; outcome=win; PnL=$1.4485.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-039', 'home_price_usd': 0.6214, 'away_price_usd': 0.3786, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.6214 / 0.7101 / $0.0723 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.5515
- **Outcome / PnL / ROI:** win / 1.4485266288000003 / 56.77216329789617
- **Pick hash / published before tip:** `35c071616be8c6c34e64c8117cd5e236f22019e8cb47c982c0062c74c0c49155` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.072267 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.121271 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 4.9813, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010669} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002486 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 40 — SYN-040 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7203, B=0.5960, disagreement=0.1243 (headline); blend=0.6581; market-anchor final home=0.6581 (calibrated=False, n=0); side=YES price=$0.4623 (explicit_home_price), model side p=0.6581, net EV=$0.1784/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1243; EV=$0.1784; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 8 89 @ NCAA Women's Basketball Home 8 115; outcome=win; PnL=$2.6015.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-040', 'home_price_usd': 0.4623, 'away_price_usd': 0.5377, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4623 / 0.6581 / $0.1784 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.3985
- **Outcome / PnL / ROI:** win / 2.6014974515000007 / 108.46340159725709
- **Pick hash / published before tip:** `048e3df5d11a836dc52fe552fbe632b9db6c138c89629c3ace780d7f14eb68d1` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.178431 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.124263 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.07376, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010972} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002312 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 41 — SYN-041 (NO)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5868, B=0.5795, disagreement=0.0073 (headline); blend=0.5831; market-anchor final home=0.5831 (calibrated=False, n=0); side=NO price=$0.3464 (explicit_away_price), model side p=0.4169, net EV=$0.0546/contract; 9/10 gates (90.0%); sizing=High tier; disagreement=0.0073; EV=$0.0546; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 9 98 @ NBA Home 9 109; outcome=loss; PnL=$-10.1430.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-041', 'home_price_usd': 0.6536, 'away_price_usd': 0.3464, 'selected_price_basis': 'explicit_away_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.3464 / 0.4169 / $0.0546 per contract
- **Size:** 1.0 unit(s), 28 contract(s), stake $10.1430
- **Outcome / PnL / ROI:** loss / -10.1429577984 / -100.0
- **Pick hash / published before tip:** `561f54e73267a6a13329f1fa4ffd80c2f3f966e7701929c3c41f2c058ee62abd` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.054616 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.007272 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 8.96916, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011038} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.009699 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 1.0, 'contracts': 28, 'duplicate': False, 'daily_units_after': 1.0, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 42 — SYN-042 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6972, B=0.6400, disagreement=0.0572 (headline); blend=0.6686; market-anchor final home=0.6686 (calibrated=False, n=0); side=YES price=$0.6047 (explicit_home_price), model side p=0.6686, net EV=$0.0471/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0572; EV=$0.0471; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 9 78 @ NFL Home 9 107; outcome=win; PnL=$3.0285.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-042', 'home_price_usd': 0.6047, 'away_price_usd': 0.3953, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.6047 / 0.6686 / $0.0471 per contract
- **Size:** 0.5 unit(s), 8 contract(s), stake $4.9715
- **Outcome / PnL / ROI:** win / 3.0285387704 / 60.91848312862482
- **Pick hash / published before tip:** `60975aa15fd892cf5967b1e57467d36ad338cdefa377a4f4ca86cc044eb65d33` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.047149 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.057163 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.80286, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010733} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004838 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 8, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 44 — SYN-044 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7580, B=0.6185, disagreement=0.1395 (headline); blend=0.6883; market-anchor final home=0.6883 (calibrated=False, n=0); side=YES price=$0.5377 (explicit_home_price), model side p=0.6883, net EV=$0.1332/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1395; EV=$0.1332; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 9 102 @ NCAA Men's Basketball Home 9 112; outcome=win; PnL=$1.7796.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-044', 'home_price_usd': 0.5377, 'away_price_usd': 0.4623, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5377 / 0.6883 / $0.1332 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.2204
- **Outcome / PnL / ROI:** win / 1.7795979612000001 / 80.1475557175119
- **Pick hash / published before tip:** `2f009e5c62204d0808c497b710cc4d56b9fd0e503acd09f877aecc7abc6f2ee0` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.133163 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.139526 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 5.95752, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010862} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002151 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 45 — SYN-045 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7132, B=0.5785, disagreement=0.1347 (headline); blend=0.6458; market-anchor final home=0.6458 (calibrated=False, n=0); side=YES price=$0.4207 (explicit_home_price), model side p=0.6458, net EV=$0.2081/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1347; EV=$0.2081; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 9 110 @ NCAA Women's Basketball Home 9 123; outcome=win; PnL=$2.8112.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-045', 'home_price_usd': 0.4207, 'away_price_usd': 0.5793, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4207 / 0.6458 / $0.2081 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.1888
- **Outcome / PnL / ROI:** win / 2.8112009715 / 128.43577390595502
- **Pick hash / published before tip:** `918ae05f626ae520db11c3b028b68a9dd5d07d173f692cd977ec8684d9056e5e` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.208066 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.134651 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 9.55861, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011042} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002103 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 46 — SYN-046 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5023, B=0.4680, disagreement=0.0343 (headline); blend=0.4852; market-anchor final home=0.4852 (calibrated=False, n=0); side=YES price=$0.4070 (explicit_home_price), model side p=0.4852, net EV=$0.0613/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0343; EV=$0.0613; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 10 114 @ NBA Home 10 106; outcome=loss; PnL=$-5.0867.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-046', 'home_price_usd': 0.407, 'away_price_usd': 0.593, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4070 / 0.4852 / $0.0613 per contract
- **Size:** 0.5 unit(s), 12 contract(s), stake $5.0867
- **Outcome / PnL / ROI:** loss / -5.08673484 / -100.0
- **Pick hash / published before tip:** `6a946684a5a8022eb80ed9f6a8ac8fd3984bf8ce9e7ccb1cf466437613a2054a` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.061266 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.034322 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 12.62531, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011157} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.022989, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004884 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 12, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 47 — SYN-047 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7106, B=0.6350, disagreement=0.0756 (headline); blend=0.6728; market-anchor final home=0.6728 (calibrated=False, n=0); side=YES price=$0.5650 (explicit_home_price), model side p=0.6728, net EV=$0.0906/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0756; EV=$0.0906; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 10 108 @ NFL Home 10 124; outcome=win; PnL=$3.3424.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-047', 'home_price_usd': 0.565, 'away_price_usd': 0.435, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5650 / 0.6728 / $0.0906 per contract
- **Size:** 0.5 unit(s), 8 contract(s), stake $4.6576
- **Outcome / PnL / ROI:** win / 3.342366 / 71.76102716529465
- **Pick hash / published before tip:** `632147da607f0752ab01d99b5c504dec9326f8b834122b5368f97e7552ba1beb` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.090594 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.075596 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.99314, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010765} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.00452 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 8, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 48 — SYN-048 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5912, B=0.5765, disagreement=0.0147 (headline); blend=0.5838; market-anchor final home=0.5838 (calibrated=False, n=0); side=YES price=$0.5340 (explicit_home_price), model side p=0.5838, net EV=$0.0324/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0147; EV=$0.0324; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 10 90 @ NCAA Football Home 10 91; outcome=win; PnL=$4.0372.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-048', 'home_price_usd': 0.534, 'away_price_usd': 0.466, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5340 / 0.5838 / $0.0324 per contract
- **Size:** 0.5 unit(s), 9 contract(s), stake $4.9628
- **Outcome / PnL / ROI:** win / 4.03722828 / 81.35027173887416
- **Pick hash / published before tip:** `50f77e1958da1840514687140fb904e1b07d9ac422a30cb98a3b60312265ab88` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.032425 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.014688 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.63443, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011049} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004806 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 9, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 49 — SYN-049 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8544, B=0.6935, disagreement=0.1609 (headline); blend=0.7739; market-anchor final home=0.7739 (calibrated=False, n=0); side=YES price=$0.6007 (explicit_home_price), model side p=0.7739, net EV=$0.1565/contract; 8/10 gates (80.0%); sizing=Low tier; disagreement=0.1609; EV=$0.1565; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 10 91 @ NCAA Men's Basketball Home 10 108; outcome=win; PnL=$1.5300.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-049', 'home_price_usd': 0.6007, 'away_price_usd': 0.3993, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.6007 / 0.7739 / $0.1565 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.4700
- **Outcome / PnL / ROI:** win / 1.5300393371999998 / 61.945898987132644
- **Pick hash / published before tip:** `7e1b9d8d249d2c1bfa56d4ac35e648336d0777d14ee43a7983b50034fab01b2f` / True
- **Concerns:** AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.156456 | net EV/contract >= $0.01 |
| AGREEMENT | FAIL | 0.160892 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.84299, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010309} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002403 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 50 — SYN-050 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8135, B=0.6880, disagreement=0.1255 (headline); blend=0.7508; market-anchor final home=0.7508 (calibrated=False, n=0); side=YES price=$0.5123 (explicit_home_price), model side p=0.7508, net EV=$0.2210/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1255; EV=$0.2210; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 10 83 @ NCAA Women's Basketball Home 10 119; outcome=win; PnL=$1.8808.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-050', 'home_price_usd': 0.5123, 'away_price_usd': 0.4877, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5123 / 0.7508 / $0.2210 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.1192
- **Outcome / PnL / ROI:** win / 1.8808423612 / 88.75424493031349
- **Pick hash / published before tip:** `5158aafe53f58a28936821ef9329ead8d3f6702dc6d2dfea10f526c889da5104` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.220978 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.125534 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 3.92439, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.01036} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002049 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 51 — SYN-051 (NO)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.4909, B=0.4930, disagreement=0.0021 (headline); blend=0.4919; market-anchor final home=0.4919 (calibrated=False, n=0); side=NO price=$0.4602 (explicit_away_price), model side p=0.5081, net EV=$0.0305/contract; 9/10 gates (90.0%); sizing=Medium tier; disagreement=0.0021; EV=$0.0305; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NBA Away 11 126 @ NBA Home 11 93; outcome=win; PnL=$5.2241.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-051', 'home_price_usd': 0.5398, 'away_price_usd': 0.4602, 'selected_price_basis': 'explicit_away_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4602 / 0.5081 / $0.0305 per contract
- **Size:** 0.5 unit(s), 10 contract(s), stake $4.7759
- **Outcome / PnL / ROI:** win / 5.224108828 / 109.38500564308922
- **Pick hash / published before tip:** `ee0a38fa320951e1cfe72b40eb46e5ee2407ad300b8b6c77f978e3b94fc63691` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.030473 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.002125 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.45801, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011179} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004602 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 10, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 52 — SYN-052 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.5555, B=0.4540, disagreement=0.1015 (headline); blend=0.5047; market-anchor final home=0.5047 (calibrated=False, n=0); side=YES price=$0.3067 (explicit_home_price), model side p=0.5047, net EV=$0.1832/contract; 10/10 gates (100.0%); sizing=Low tier; disagreement=0.1015; EV=$0.1832; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 11 115 @ NFL Home 11 95; outcome=loss; PnL=$-2.5727.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-052', 'home_price_usd': 0.3067, 'away_price_usd': 0.6933, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.3067 / 0.5047 / $0.1832 per contract
- **Size:** 0.25 unit(s), 8 contract(s), stake $2.5727
- **Outcome / PnL / ROI:** loss / -2.5726756616 / -100.0
- **Pick hash / published before tip:** `2fc5327ea7e9b2a3cba84692dbcd53e5990db5b9e1c8dd3284826ba840309269` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.18316 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.101488 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.6543, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011133} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002454 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 8, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 53 — SYN-053 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6231, B=0.5970, disagreement=0.0261 (headline); blend=0.6101; market-anchor final home=0.6101 (calibrated=False, n=0); side=YES price=$0.4872 (explicit_home_price), model side p=0.6101, net EV=$0.1054/contract; 10/10 gates (100.0%); sizing=High tier; disagreement=0.0261; EV=$0.1054; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Football Away 11 112 @ NCAA Football Home 11 95; outcome=loss; PnL=$-10.0938.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-053', 'home_price_usd': 0.4872, 'away_price_usd': 0.5128, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4872 / 0.6101 / $0.1054 per contract
- **Size:** 1.0 unit(s), 20 contract(s), stake $10.0938
- **Outcome / PnL / ROI:** loss / -10.093770624000001 / -100.0
- **Pick hash / published before tip:** `e4f475d28662f117ed478407b340f4c2cba2f3a539933fdd4ef27d9de26f0347` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.105367 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.026111 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.62805, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010968} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.009744 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 1.0, 'contracts': 20, 'duplicate': False, 'daily_units_after': 1.0, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 54 — SYN-054 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.7915, B=0.6145, disagreement=0.1770 (headline); blend=0.7030; market-anchor final home=0.7030 (calibrated=False, n=0); side=YES price=$0.4393 (explicit_home_price), model side p=0.7030, net EV=$0.2464/contract; 8/10 gates (80.0%); sizing=Low tier; disagreement=0.1770; EV=$0.2464; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=FAIL, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 11 109 @ NCAA Men's Basketball Home 11 99; outcome=loss; PnL=$-2.2827.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-054', 'home_price_usd': 0.4393, 'away_price_usd': 0.5607, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4393 / 0.7030 / $0.2464 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.2827
- **Outcome / PnL / ROI:** loss / -2.2827104285 / -100.0
- **Pick hash / published before tip:** `a5b79d107ed7edd0258bc404ce4591e64c78e22e452a92546812cf55f916645c` / True
- **Concerns:** AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.246437 | net EV/contract >= $0.01 |
| AGREEMENT | FAIL | 0.176958 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 6.14621, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010883} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002197 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 55 — SYN-055 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8731, B=0.7415, disagreement=0.1316 (headline); blend=0.8073; market-anchor final home=0.8073 (calibrated=False, n=0); side=YES price=$0.5620 (explicit_home_price), model side p=0.8073, net EV=$0.2281/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1316; EV=$0.2281; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 11 108 @ NCAA Women's Basketball Home 11 118; outcome=win; PnL=$1.6831.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-055', 'home_price_usd': 0.562, 'away_price_usd': 0.438, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5620 / 0.8073 / $0.2281 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.3169
- **Outcome / PnL / ROI:** win / 1.6830763199999998 / 72.6427173466499
- **Pick hash / published before tip:** `461079b700b152497ae8fa9390ecbcfeac81525bb8b0bf859a42a1092e40baa8` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.228091 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.131645 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 7.91894, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.00979} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.007886, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002248 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 57 — SYN-057 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6619, B=0.5945, disagreement=0.0674 (headline); blend=0.6282; market-anchor final home=0.6282 (calibrated=False, n=0); side=YES price=$0.5175 (explicit_home_price), model side p=0.6282, net EV=$0.0932/contract; 10/10 gates (100.0%); sizing=Medium tier; disagreement=0.0674; EV=$0.0932; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NFL Away 12 92 @ NFL Home 12 121; outcome=win; PnL=$4.1852.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-057', 'home_price_usd': 0.5175, 'away_price_usd': 0.4825, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5175 / 0.6282 / $0.0932 per contract
- **Size:** 0.5 unit(s), 9 contract(s), stake $4.8148
- **Outcome / PnL / ROI:** win / 4.1851929375 / 86.92337788768873
- **Pick hash / published before tip:** `ccd2d23597b93a0d9503cc79f3906c634a1b06096e092b31e62f16a0d28431c9` / True
- **Concerns:** paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.093244 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.067444 | \|A-B\| <= 0.15 |
| LUCK_BAND | PASS | {'z': 0.7157, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.010979} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.004658 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.5, 'contracts': 9, 'duplicate': False, 'daily_units_after': 0.5, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 59 — SYN-059 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.6279, B=0.5075, disagreement=0.1204 (headline); blend=0.5677; market-anchor final home=0.5677 (calibrated=False, n=0); side=YES price=$0.4319 (explicit_home_price), model side p=0.5677, net EV=$0.1186/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1204; EV=$0.1186; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Men's Basketball Away 12 82 @ NCAA Men's Basketball Home 12 85; outcome=win; PnL=$2.7546.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-059', 'home_price_usd': 0.4319, 'away_price_usd': 0.5681, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.4319 / 0.5677 / $0.1186 per contract
- **Size:** 0.25 unit(s), 5 contract(s), stake $2.2454
- **Outcome / PnL / ROI:** win / 2.7546231635000002 / 122.67977110665274
- **Pick hash / published before tip:** `75ff0331afbf4bb461708dc00adb445e64035d94a0e2cfbbf9ed17b2eedfe2ef` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.118605 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.120361 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 9.17954, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.011179} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002159 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 5, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

### Trade 60 — SYN-060 (YES)

- **Entry reasoning:** SH-STRAT-005-walkforward-calibration-v1: A=0.8680, B=0.7460, disagreement=0.1220 (headline); blend=0.8070; market-anchor final home=0.8070 (calibrated=False, n=0); side=YES price=$0.5940 (explicit_home_price), model side p=0.8070, net EV=$0.1961/contract; 9/10 gates (90.0%); sizing=Low tier; disagreement=0.1220; EV=$0.1961; 1 unit=$10.00; cap=1.0 unit. Accepted for PAPER ONLY; no order sent. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=PASS, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=PASS.
- **Exit / settlement reasoning:** Settled from SYNTHETIC_FIXTURE_NOT_OFFICIAL: NCAA Women's Basketball Away 12 109 @ NCAA Women's Basketball Home 12 110; outcome=win; PnL=$1.5565.
- **Market conditions:** {'spread_usd': 0.04, 'open_interest': 120, 'evidence_class': 'synthetic_fixture', 'source_url': 'seed-fixture://synthetic/SYN-060', 'home_price_usd': 0.594, 'away_price_usd': 0.406, 'selected_price_basis': 'explicit_home_price', 'selected_price_verified': True}
- **Price / model / EV:** $0.5940 / 0.8070 / $0.1961 per contract
- **Size:** 0.25 unit(s), 4 contract(s), stake $2.4435
- **Outcome / PnL / ROI:** win / 1.55647408 / 63.697874749779615
- **Pick hash / published before tip:** `79ac7095a95995b3d8ae94970c7c4ac310a9acd49c40b28314e3be2b22ecee2e` / True
- **Concerns:** LUCK_BAND, paper-only evidence; not a verified demo fill

| Gate | Status | Value | Reason |
|---|---|---|---|
| FRESHNESS | PASS | {'age_hours': 1.0, 'valid_tip': True, 'valid_evaluated': True, 'valid_retrieved': True, 'strictly_before_tip': True, 'valid_final_timing': True} | valid retrieval/evaluation/tip timestamps required; evaluation strictly before tip; verified finals require final_at >= tip and > evaluation; age must be 0..24.0h |
| PROVENANCE | PASS | True | paper accepts labelled synthetic fixtures; live requires official_verified + source URL/hash; live calibration may use only live evidence |
| EDGE_EV | PASS | 0.196097 | net EV/contract >= $0.01 |
| AGREEMENT | PASS | 0.121957 | \|A-B\| <= 0.15 |
| LUCK_BAND | FAIL | {'z': 8.28445, 'available': True} | pre-game \|luck z\| <= 3.0 and sufficient season history |
| SAMPLE_MC | PASS | {'n_sims': 2000, 'mc_stderr': 0.009734} | n_sims>=500 and MC stderr<=0.03 |
| INJURY_RISK | PASS | {'injury_swing': 0.0, 'status_known': True, 'unpriced_out': False} | injury status known, swing within band, and no unpriced relied-player OUT |
| LIQUIDITY | PASS | {'spread_usd': 0.04, 'open_interest': 120} | spread<=$0.06 and OI>=50 |
| CONCENTRATION | PASS | 0.002376 | event exposure<=0.2 of bankroll |
| RISK_LIMITS | PASS | {'units': 0.25, 'contracts': 4, 'duplicate': False, 'daily_units_after': 0.25, 'mode': 'paper'} | positive capped stake, no duplicate, daily unit cap; harness never sends orders |

## 3. Every evaluation — accepted, rejected, and not executed

| ID | Game | League | Side | Price $ | Model p | EV $ | Units | Decision | Gates | Failed gates | Concerns |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SYN-001 | NBA | yes | 0.3949 | 0.4982 | 0.0866 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 2 | SYN-002 | NFL | yes | 0.5532 | 0.5667 | -0.0038 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 3 | SYN-003 | NCAA Football | yes | 0.5207 | 0.5575 | 0.0194 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 4 | SYN-004 | NCAA Men's Basketball | yes | 0.522 | 0.5833 | 0.0439 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 5 | SYN-005 | NCAA Women's Basketball | yes | 0.4556 | 0.5624 | 0.0894 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 6 | SYN-006 | NBA | yes | 0.5239 | 0.6193 | 0.0779 | 1 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 7 | SYN-007 | NFL | no | 0.4403 | 0.5114 | 0.0538 | 1 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 8 | SYN-008 | NCAA Football | yes | 0.5537 | 0.8011 | 0.2301 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 9 | SYN-009 | NCAA Men's Basketball | yes | 0.4995 | 0.7166 | 0.1996 | 0.25 | BET | 8/10 (80.0%) | AGREEMENT, LUCK_BAND | AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill |
| 10 | SYN-010 | NCAA Women's Basketball | no | 0.6658 | 0.7037 | 0.0223 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 11 | SYN-011 | NBA | yes | 0.6015 | 0.6128 | -0.0055 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 12 | SYN-012 | NFL | yes | 0.5023 | 0.5271 | 0.0073 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 13 | SYN-013 | NCAA Football | no | 0.4371 | 0.4575 | 0.0032 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 14 | SYN-014 | NCAA Men's Basketball | yes | 0.6331 | 0.6403 | -0.009 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 15 | SYN-015 | NCAA Women's Basketball | no | 0.5261 | 0.5301 | -0.0135 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 16 | SYN-016 | NBA | yes | 0.4484 | 0.5358 | 0.0701 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 17 | SYN-017 | NFL | yes | 0.4336 | 0.5448 | 0.094 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 18 | SYN-018 | NCAA Football | yes | 0.5432 | 0.71 | 0.1494 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 19 | SYN-019 | NCAA Men's Basketball | yes | 0.5527 | 0.6386 | 0.0686 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 20 | SYN-020 | NCAA Women's Basketball | no | 0.4479 | 0.4552 | -0.01 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 21 | SYN-021 | NBA | yes | 0.5214 | 0.5403 | 0.0014 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 22 | SYN-022 | NFL | no | 0.4315 | 0.4422 | -0.0065 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 23 | SYN-023 | NCAA Football | yes | 0.3876 | 0.6559 | 0.2516 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 24 | SYN-024 | NCAA Men's Basketball | yes | 0.4682 | 0.6116 | 0.126 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 25 | SYN-025 | NCAA Women's Basketball | yes | 0.5415 | 0.5824 | 0.0235 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 26 | SYN-026 | NBA | no | 0.4481 | 0.4626 | -0.0028 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 27 | SYN-027 | NFL | yes | 0.7118 | 0.7289 | 0.0027 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 28 | SYN-028 | NCAA Football | yes | 0.6059 | 0.6167 | -0.0059 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 29 | SYN-029 | NCAA Men's Basketball | yes | 0.6045 | 0.7156 | 0.0943 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 30 | SYN-030 | NCAA Women's Basketball | yes | 0.3964 | 0.5157 | 0.1026 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 31 | SYN-031 | NBA | no | 0.5362 | 0.5517 | -0.0019 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 32 | SYN-032 | NFL | yes | 0.4848 | 0.6309 | 0.1286 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 33 | SYN-033 | NCAA Football | yes | 0.4391 | 0.6156 | 0.1593 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 34 | SYN-034 | NCAA Men's Basketball | yes | 0.7824 | 0.8194 | 0.0251 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 35 | SYN-035 | NCAA Women's Basketball | yes | 0.5974 | 0.7243 | 0.11 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 36 | SYN-036 | NBA | yes | 0.4966 | 0.5582 | 0.0441 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 37 | SYN-037 | NFL | yes | 0.517 | 0.6538 | 0.1194 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 38 | SYN-038 | NCAA Football | yes | 0.4232 | 0.4737 | 0.0334 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 39 | SYN-039 | NCAA Men's Basketball | yes | 0.6214 | 0.7101 | 0.0723 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 40 | SYN-040 | NCAA Women's Basketball | yes | 0.4623 | 0.6581 | 0.1784 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 41 | SYN-041 | NBA | no | 0.3464 | 0.4169 | 0.0546 | 1 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 42 | SYN-042 | NFL | yes | 0.6047 | 0.6686 | 0.0471 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 43 | SYN-043 | NCAA Football | no | 0.4571 | 0.4585 | -0.016 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 44 | SYN-044 | NCAA Men's Basketball | yes | 0.5377 | 0.6883 | 0.1332 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 45 | SYN-045 | NCAA Women's Basketball | yes | 0.4207 | 0.6458 | 0.2081 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 46 | SYN-046 | NBA | yes | 0.407 | 0.4852 | 0.0613 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 47 | SYN-047 | NFL | yes | 0.565 | 0.6728 | 0.0906 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 48 | SYN-048 | NCAA Football | yes | 0.534 | 0.5838 | 0.0324 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 49 | SYN-049 | NCAA Men's Basketball | yes | 0.6007 | 0.7739 | 0.1565 | 0.25 | BET | 8/10 (80.0%) | AGREEMENT, LUCK_BAND | AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill |
| 50 | SYN-050 | NCAA Women's Basketball | yes | 0.5123 | 0.7508 | 0.221 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 51 | SYN-051 | NBA | no | 0.4602 | 0.5081 | 0.0305 | 0.5 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 52 | SYN-052 | NFL | yes | 0.3067 | 0.5047 | 0.1832 | 0.25 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 53 | SYN-053 | NCAA Football | yes | 0.4872 | 0.6101 | 0.1054 | 1 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 54 | SYN-054 | NCAA Men's Basketball | yes | 0.4393 | 0.703 | 0.2464 | 0.25 | BET | 8/10 (80.0%) | AGREEMENT, LUCK_BAND | AGREEMENT, LUCK_BAND, paper-only evidence; not a verified demo fill |
| 55 | SYN-055 | NCAA Women's Basketball | yes | 0.562 | 0.8073 | 0.2281 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 56 | SYN-056 | NBA | no | 0.5044 | 0.5251 | 0.0032 | 0 | REJECT | 7/10 (70.0%) | EDGE_EV, LUCK_BAND, RISK_LIMITS | EDGE_EV, LUCK_BAND, RISK_LIMITS |
| 57 | SYN-057 | NFL | yes | 0.5175 | 0.6282 | 0.0932 | 0.5 | BET | 10/10 (100.0%) |  | paper-only evidence; not a verified demo fill |
| 58 | SYN-058 | NCAA Football | yes | 0.4709 | 0.4719 | -0.0164 | 0 | REJECT | 8/10 (80.0%) | EDGE_EV, RISK_LIMITS | EDGE_EV, RISK_LIMITS |
| 59 | SYN-059 | NCAA Men's Basketball | yes | 0.4319 | 0.5677 | 0.1186 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |
| 60 | SYN-060 | NCAA Women's Basketball | yes | 0.594 | 0.807 | 0.1961 | 0.25 | BET | 9/10 (90.0%) | LUCK_BAND | LUCK_BAND, paper-only evidence; not a verified demo fill |

### Rejection reasoning and concerns

- **SYN-002 (PAPER-SYN-002)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5900, B=0.5435, disagreement=0.0465 (headline); blend=0.5667; market-anchor final home=0.5667 (calibrated=False, n=0); side=YES price=$0.5532 (explicit_home_price), model side p=0.5667, net EV=$-0.0038/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0465; EV=$-0.0038; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-011 (PAPER-SYN-011)**: SH-STRAT-005-walkforward-calibration-v1: A=0.6180, B=0.6075, disagreement=0.0105 (headline); blend=0.6128; market-anchor final home=0.6128 (calibrated=False, n=0); side=YES price=$0.6015 (explicit_home_price), model side p=0.6128, net EV=$-0.0055/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0105; EV=$-0.0055; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-012 (PAPER-SYN-012)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5277, B=0.5265, disagreement=0.0012 (headline); blend=0.5271; market-anchor final home=0.5271 (calibrated=False, n=0); side=YES price=$0.5023 (explicit_home_price), model side p=0.5271, net EV=$0.0073/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0012; EV=$0.0073; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-013 (PAPER-SYN-013)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5434, B=0.5415, disagreement=0.0019 (headline); blend=0.5425; market-anchor final home=0.5425 (calibrated=False, n=0); side=NO price=$0.4371 (explicit_away_price), model side p=0.4575, net EV=$0.0032/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0019; EV=$0.0032; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-014 (PAPER-SYN-014)**: SH-STRAT-005-walkforward-calibration-v1: A=0.6572, B=0.6235, disagreement=0.0337 (headline); blend=0.6403; market-anchor final home=0.6403 (calibrated=False, n=0); side=YES price=$0.6331 (explicit_home_price), model side p=0.6403, net EV=$-0.0090/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0337; EV=$-0.0090; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-015 (PAPER-SYN-015)**: SH-STRAT-005-walkforward-calibration-v1: A=0.4674, B=0.4725, disagreement=0.0051 (headline); blend=0.4699; market-anchor final home=0.4699 (calibrated=False, n=0); side=NO price=$0.5261 (explicit_away_price), model side p=0.5301, net EV=$-0.0135/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0051; EV=$-0.0135; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-020 (PAPER-SYN-020)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5460, B=0.5435, disagreement=0.0025 (headline); blend=0.5448; market-anchor final home=0.5448 (calibrated=False, n=0); side=NO price=$0.4479 (explicit_away_price), model side p=0.4552, net EV=$-0.0100/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0025; EV=$-0.0100; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-021 (PAPER-SYN-021)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5426, B=0.5380, disagreement=0.0046 (headline); blend=0.5403; market-anchor final home=0.5403 (calibrated=False, n=0); side=YES price=$0.5214 (explicit_home_price), model side p=0.5403, net EV=$0.0014/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0046; EV=$0.0014; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-022 (PAPER-SYN-022)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5676, B=0.5480, disagreement=0.0196 (headline); blend=0.5578; market-anchor final home=0.5578 (calibrated=False, n=0); side=NO price=$0.4315 (explicit_away_price), model side p=0.4422, net EV=$-0.0065/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0196; EV=$-0.0065; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-026 (PAPER-SYN-026)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5589, B=0.5160, disagreement=0.0429 (headline); blend=0.5374; market-anchor final home=0.5374 (calibrated=False, n=0); side=NO price=$0.4481 (explicit_away_price), model side p=0.4626, net EV=$-0.0028/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0429; EV=$-0.0028; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-027 (PAPER-SYN-027)**: SH-STRAT-005-walkforward-calibration-v1: A=0.7557, B=0.7020, disagreement=0.0537 (headline); blend=0.7289; market-anchor final home=0.7289 (calibrated=False, n=0); side=YES price=$0.7118 (explicit_home_price), model side p=0.7289, net EV=$0.0027/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0537; EV=$0.0027; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-028 (PAPER-SYN-028)**: SH-STRAT-005-walkforward-calibration-v1: A=0.6404, B=0.5930, disagreement=0.0474 (headline); blend=0.6167; market-anchor final home=0.6167 (calibrated=False, n=0); side=YES price=$0.6059 (explicit_home_price), model side p=0.6167, net EV=$-0.0059/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0474; EV=$-0.0059; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-031 (PAPER-SYN-031)**: SH-STRAT-005-walkforward-calibration-v1: A=0.4476, B=0.4490, disagreement=0.0014 (headline); blend=0.4483; market-anchor final home=0.4483 (calibrated=False, n=0); side=NO price=$0.5362 (explicit_away_price), model side p=0.5517, net EV=$-0.0019/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0014; EV=$-0.0019; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-043 (PAPER-SYN-043)**: SH-STRAT-005-walkforward-calibration-v1: A=0.5356, B=0.5475, disagreement=0.0119 (headline); blend=0.5415; market-anchor final home=0.5415 (calibrated=False, n=0); side=NO price=$0.4571 (explicit_away_price), model side p=0.4585, net EV=$-0.0160/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0119; EV=$-0.0160; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.
- **SYN-056 (PAPER-SYN-056)**: SH-STRAT-005-walkforward-calibration-v1: A=0.4743, B=0.4755, disagreement=0.0012 (headline); blend=0.4749; market-anchor final home=0.4749 (calibrated=False, n=0); side=NO price=$0.5044 (explicit_away_price), model side p=0.5251, net EV=$0.0032/contract; 7/10 gates (70.0%); sizing=None tier; disagreement=0.0012; EV=$0.0032; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'LUCK_BAND', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=FAIL, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, LUCK_BAND, RISK_LIMITS; no position, no PnL.
- **SYN-058 (PAPER-SYN-058)**: SH-STRAT-005-walkforward-calibration-v1: A=0.4923, B=0.4515, disagreement=0.0408 (headline); blend=0.4719; market-anchor final home=0.4719 (calibrated=False, n=0); side=YES price=$0.4709 (explicit_home_price), model side p=0.4719, net EV=$-0.0164/contract; 8/10 gates (80.0%); sizing=None tier; disagreement=0.0408; EV=$-0.0164; 1 unit=$10.00; cap=1.0 unit. Rejected/no position; failed=['EDGE_EV', 'RISK_LIMITS']. Gates: FRESHNESS=PASS, PROVENANCE=PASS, EDGE_EV=FAIL, AGREEMENT=PASS, LUCK_BAND=PASS, SAMPLE_MC=PASS, INJURY_RISK=PASS, LIQUIDITY=PASS, CONCENTRATION=PASS, RISK_LIMITS=FAIL.
  Concerns: EDGE_EV, RISK_LIMITS; no position, no PnL.

## 4. Signal strength and estimator disagreement

| Game | Estimator A | Estimator B | Disagreement (headline) | Blend | Market home | Final home | MC stderr |
|---|---|---|---|---|---|---|---|
| SYN-001 | 0.524 | 0.4725 | 0.0515 | 0.4982 | 0.3949 | 0.4982 | see gate SAMPLE_MC |
| SYN-002 | 0.59 | 0.5435 | 0.0465 | 0.5667 | 0.5532 | 0.5667 | see gate SAMPLE_MC |
| SYN-003 | 0.5771 | 0.538 | 0.0391 | 0.5575 | 0.5207 | 0.5575 | see gate SAMPLE_MC |
| SYN-004 | 0.6217 | 0.545 | 0.0767 | 0.5833 | 0.522 | 0.5833 | see gate SAMPLE_MC |
| SYN-005 | 0.5863 | 0.5385 | 0.0478 | 0.5624 | 0.4556 | 0.5624 | see gate SAMPLE_MC |
| SYN-006 | 0.6285 | 0.61 | 0.0185 | 0.6193 | 0.5239 | 0.6193 | see gate SAMPLE_MC |
| SYN-007 | 0.4903 | 0.487 | 0.0033 | 0.4886 | 0.5597 | 0.4886 | see gate SAMPLE_MC |
| SYN-008 | 0.8523 | 0.75 | 0.1023 | 0.8011 | 0.5537 | 0.8011 | see gate SAMPLE_MC |
| SYN-009 | 0.8168 | 0.6165 | 0.2003 | 0.7166 | 0.4995 | 0.7166 | see gate SAMPLE_MC |
| SYN-010 | 0.2981 | 0.2945 | 0.0036 | 0.2963 | 0.3342 | 0.2963 | see gate SAMPLE_MC |
| SYN-011 | 0.618 | 0.6075 | 0.0105 | 0.6128 | 0.6015 | 0.6128 | see gate SAMPLE_MC |
| SYN-012 | 0.5277 | 0.5265 | 0.0012 | 0.5271 | 0.5023 | 0.5271 | see gate SAMPLE_MC |
| SYN-013 | 0.5434 | 0.5415 | 0.0019 | 0.5425 | 0.5629 | 0.5425 | see gate SAMPLE_MC |
| SYN-014 | 0.6572 | 0.6235 | 0.0337 | 0.6403 | 0.6331 | 0.6403 | see gate SAMPLE_MC |
| SYN-015 | 0.4674 | 0.4725 | 0.0051 | 0.4699 | 0.4739 | 0.4699 | see gate SAMPLE_MC |
| SYN-016 | 0.5782 | 0.4935 | 0.0847 | 0.5358 | 0.4484 | 0.5358 | see gate SAMPLE_MC |
| SYN-017 | 0.5811 | 0.5085 | 0.0726 | 0.5448 | 0.4336 | 0.5448 | see gate SAMPLE_MC |
| SYN-018 | 0.7325 | 0.6875 | 0.045 | 0.71 | 0.5432 | 0.71 | see gate SAMPLE_MC |
| SYN-019 | 0.6967 | 0.5805 | 0.1162 | 0.6386 | 0.5527 | 0.6386 | see gate SAMPLE_MC |
| SYN-020 | 0.546 | 0.5435 | 0.0025 | 0.5448 | 0.5521 | 0.5448 | see gate SAMPLE_MC |
| SYN-021 | 0.5426 | 0.538 | 0.0046 | 0.5403 | 0.5214 | 0.5403 | see gate SAMPLE_MC |
| SYN-022 | 0.5676 | 0.548 | 0.0196 | 0.5578 | 0.5685 | 0.5578 | see gate SAMPLE_MC |
| SYN-023 | 0.7092 | 0.6025 | 0.1067 | 0.6559 | 0.3876 | 0.6559 | see gate SAMPLE_MC |
| SYN-024 | 0.6803 | 0.543 | 0.1373 | 0.6116 | 0.4682 | 0.6116 | see gate SAMPLE_MC |
| SYN-025 | 0.5828 | 0.582 | 0.0008 | 0.5824 | 0.5415 | 0.5824 | see gate SAMPLE_MC |
| SYN-026 | 0.5589 | 0.516 | 0.0429 | 0.5374 | 0.5519 | 0.5374 | see gate SAMPLE_MC |
| SYN-027 | 0.7557 | 0.702 | 0.0537 | 0.7289 | 0.7118 | 0.7289 | see gate SAMPLE_MC |
| SYN-028 | 0.6404 | 0.593 | 0.0474 | 0.6167 | 0.6059 | 0.6167 | see gate SAMPLE_MC |
| SYN-029 | 0.7491 | 0.682 | 0.0671 | 0.7156 | 0.6045 | 0.7156 | see gate SAMPLE_MC |
| SYN-030 | 0.5485 | 0.483 | 0.0655 | 0.5157 | 0.3964 | 0.5157 | see gate SAMPLE_MC |
| SYN-031 | 0.4476 | 0.449 | 0.0014 | 0.4483 | 0.4638 | 0.4483 | see gate SAMPLE_MC |
| SYN-032 | 0.6733 | 0.5885 | 0.0848 | 0.6309 | 0.4848 | 0.6309 | see gate SAMPLE_MC |
| SYN-033 | 0.6488 | 0.5825 | 0.0663 | 0.6156 | 0.4391 | 0.6156 | see gate SAMPLE_MC |
| SYN-034 | 0.8652 | 0.7735 | 0.0917 | 0.8194 | 0.7824 | 0.8194 | see gate SAMPLE_MC |
| SYN-035 | 0.762 | 0.6865 | 0.0755 | 0.7243 | 0.5974 | 0.7243 | see gate SAMPLE_MC |
| SYN-036 | 0.5859 | 0.5305 | 0.0554 | 0.5582 | 0.4966 | 0.5582 | see gate SAMPLE_MC |
| SYN-037 | 0.7147 | 0.593 | 0.1217 | 0.6538 | 0.517 | 0.6538 | see gate SAMPLE_MC |
| SYN-038 | 0.4994 | 0.448 | 0.0514 | 0.4737 | 0.4232 | 0.4737 | see gate SAMPLE_MC |
| SYN-039 | 0.7708 | 0.6495 | 0.1213 | 0.7101 | 0.6214 | 0.7101 | see gate SAMPLE_MC |
| SYN-040 | 0.7203 | 0.596 | 0.1243 | 0.6581 | 0.4623 | 0.6581 | see gate SAMPLE_MC |
| SYN-041 | 0.5868 | 0.5795 | 0.0073 | 0.5831 | 0.6536 | 0.5831 | see gate SAMPLE_MC |
| SYN-042 | 0.6972 | 0.64 | 0.0572 | 0.6686 | 0.6047 | 0.6686 | see gate SAMPLE_MC |
| SYN-043 | 0.5356 | 0.5475 | 0.0119 | 0.5415 | 0.5429 | 0.5415 | see gate SAMPLE_MC |
| SYN-044 | 0.758 | 0.6185 | 0.1395 | 0.6883 | 0.5377 | 0.6883 | see gate SAMPLE_MC |
| SYN-045 | 0.7132 | 0.5785 | 0.1347 | 0.6458 | 0.4207 | 0.6458 | see gate SAMPLE_MC |
| SYN-046 | 0.5023 | 0.468 | 0.0343 | 0.4852 | 0.407 | 0.4852 | see gate SAMPLE_MC |
| SYN-047 | 0.7106 | 0.635 | 0.0756 | 0.6728 | 0.565 | 0.6728 | see gate SAMPLE_MC |
| SYN-048 | 0.5912 | 0.5765 | 0.0147 | 0.5838 | 0.534 | 0.5838 | see gate SAMPLE_MC |
| SYN-049 | 0.8544 | 0.6935 | 0.1609 | 0.7739 | 0.6007 | 0.7739 | see gate SAMPLE_MC |
| SYN-050 | 0.8135 | 0.688 | 0.1255 | 0.7508 | 0.5123 | 0.7508 | see gate SAMPLE_MC |
| SYN-051 | 0.4909 | 0.493 | 0.0021 | 0.4919 | 0.5398 | 0.4919 | see gate SAMPLE_MC |
| SYN-052 | 0.5555 | 0.454 | 0.1015 | 0.5047 | 0.3067 | 0.5047 | see gate SAMPLE_MC |
| SYN-053 | 0.6231 | 0.597 | 0.0261 | 0.6101 | 0.4872 | 0.6101 | see gate SAMPLE_MC |
| SYN-054 | 0.7915 | 0.6145 | 0.177 | 0.703 | 0.4393 | 0.703 | see gate SAMPLE_MC |
| SYN-055 | 0.8731 | 0.7415 | 0.1316 | 0.8073 | 0.562 | 0.8073 | see gate SAMPLE_MC |
| SYN-056 | 0.4743 | 0.4755 | 0.0012 | 0.4749 | 0.4956 | 0.4749 | see gate SAMPLE_MC |
| SYN-057 | 0.6619 | 0.5945 | 0.0674 | 0.6282 | 0.5175 | 0.6282 | see gate SAMPLE_MC |
| SYN-058 | 0.4923 | 0.4515 | 0.0408 | 0.4719 | 0.4709 | 0.4719 | see gate SAMPLE_MC |
| SYN-059 | 0.6279 | 0.5075 | 0.1204 | 0.5677 | 0.4319 | 0.5677 | see gate SAMPLE_MC |
| SYN-060 | 0.868 | 0.746 | 0.122 | 0.807 | 0.594 | 0.807 | see gate SAMPLE_MC |

Disagreement is the headline confidence signal; the blend and market-anchored probability sit underneath it. A high pass count never overrides a failed hard gate.

## 5. Correlations and research diagnostics

Pearson correlation(disagreement, paper PnL), n=44: **0.08231223029205095**

## 6. Daily parlays / player props

No verified player game-log feed was supplied to this harness, so no 9-of-last-10 parlay is priced or published. The canonical pipeline's parlay module remains a separate claimed scope. This is an explicit data gap, not a zero-probability parlay.
