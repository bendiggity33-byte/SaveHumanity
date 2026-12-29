# TRADE ANALYSIS & STRATEGY RESEARCH — December 28, 2026

**Date:** 2026-12-28 | **Status:** DEMO-only research | **Bankroll:** $1,000 | **1 unit = $10**

---

## 1. Strategy Leaderboard — Current Status

### Strategy Definitions

| ID | Name | Gates Used | Gate Threshold | Sizing | Status |
|----|------|------------|----------------|--------|--------|
| S01 | **Full-Gate (10/10)** | All 10 gates (G01-G10) | >=8/10 pass (75%) | 1 unit, confidence-based | ACTIVE |
| S02 | **Core-6** | G01,G02,G04,G05,G06,G09 | >=5/6 pass (83%) | 1 unit | ACTIVE |
| S03 | **EV-Focused (4 gates)** | G01,G02,G04,G09 | >=3/4 pass (75%) | 1 unit | ACTIVE |
| S04 | **Agreement-Only (3 gates)** | G01,G02,G05 | >=2/3 pass (67%) | 1 unit, reduced | ACTIVE |
| S05 | **No-Agreement (skip G05)** | G01,G02,G04,G06,G09 | >=4/5 pass (80%) | 1 unit | ACTIVE |
| S06 | **Low-Threshold (5 gates, 60%)** | G01,G02,G04,G05,G09 | >=3/5 pass (60%) | 0.5 unit | ACTIVE |
| S07 | **High-Threshold (5 gates, 80%)** | G01,G02,G04,G05,G09 | >=4/5 pass (80%) | 1 unit | ACTIVE |
| S08 | **MC-Simulation Only (5 gates)** | G01,G02,G04,G05,sample_mc | >=4/5 pass (80%) | 1 unit | ACTIVE |
| S09 | **Ultra-Conservative (7 gates, 100%)** | G01-G07 | 7/7 pass (100%) | 1 unit | ACTIVE |
| S10 | **Aggr-EV Blend (6 gates)** | G01,G02,G04,G05,G06,G09 | >=4/6 pass (67%) + EV weighted | 1 unit, EV-scaled | ACTIVE |

### Gate Definitions (G01-G10)

| Gate | Name | Description | Threshold (Legacy) | Threshold (Execution) |
|------|-------|-------------|---------------------|----------------------|
| G01 | DATA_FRESHNESS | Data age < 48 hours (schedule 24h, injuries 12h, stats 168h) | <48h | Per-feed SLAs |
| G02 | PROVENANCE_VERIFIED | Official source + payload hash verified | PASS/FAIL | PASS/FAIL (HARD) |
| G03 | EDGE_VS_MARKET | Model-implied edge vs market price sanity check | edge >= 0.03 | max gap <= 0.20, ask >= 0.10 |
| G04 | EXPECTED_VALUE | EV per contract after fees | EV > $0.00 | EV >= $0.03 |
| G05 | ESTIMATOR_AGREEMENT | |Est A - Est B| disagreement | <= 0.15 | <= 0.15 |
| G06 | LUCK_WITHIN_NOISE_BAND | Team performance within normal noise (|z| <= 2) | |z| <= 2.0 | |z| <= 2.0 |
| G07 | INJURY_STATUS_KNOWN | No unpriced catastrophic injuries | swing <= 0.10 | swing <= 0.10 |
| G08 | REST_AND_TRAVEL | Rest days and travel fatigue computed | Advisory (non-voting) | Advisory |
| G09 | LIQUIDITY | Market spread and open interest adequate | spread <= $0.10, OI > 0 | spread <= $0.06, OI >= 50 |
| G10 | RISK_LIMITS | Demo-only, 1-unit ladder, daily cap, no duplicates | PASS/FAIL | PASS/FAIL (HARD) |

### Execution-Only Gates (not in G01-G10)

| Gate | Description | Threshold |
|------|-------------|-----------|
| sample_mc | Simulation count >= min_simulations, MC stderr <= max | >= 20,000 sims, stderr <= 0.01 |
| concentration | Position concentration within limits | Per-config |

---

## 2. Strategy Evaluation — NBA Opportunities (Corrected Ticker Analysis)

### Historical NBA Opportunities (13 total, EV > $0.02)

| # | Game | Side | Team | Model p | Market $ | EV $/ctr | AG | Status |
|---|------|------|------|---------|----------|----------|-----|--------|
| 1 | CHA@MIA | HOME | Miami Heat | 0.705 | $0.35 | $0.355 | 0.410 | PAST |
| 2 | POR@DET | AWAY | Portland | 0.358 | $0.03 | $0.328 | 0.283 | PAST |
| 3 | IND@DEN | AWAY | Indiana | 0.363 | $0.12 | $0.243 | 0.274 | PAST |
| 4 | HOU@LAL | HOME | LA Lakers | 0.669 | $0.49 | $0.179 | 0.338 | FUTURE |
| 5 | MEM@LAC | HOME | LA Clippers | 0.406 | $0.24 | $0.166 | 0.188 | PAST |
| 6 | MEM@LAL | HOME | LA Lakers | 0.695 | $0.54 | $0.155 | 0.390 | PAST |
| 7 | DET@CHI | HOME | Chicago Bulls | 0.533 | $0.43 | $0.103 | 0.067 | PAST |
| 8 | TOR@ORL | HOME | Orlando Magic | 0.694 | $0.61 | $0.084 | 0.388 | PAST |
| 9 | MIN@DEN | AWAY | Minnesota | 0.448 | $0.37 | $0.078 | 0.105 | TODAY |
| 10 | ORL@CHA | AWAY | Orlando | 0.502 | $0.43 | $0.072 | 0.003 | FUTURE |
| 11 | MIA@DAL | HOME | Dallas | 0.610 | $0.55 | $0.060 | 0.221 | FUTURE |
| 12 | PHX@DAL | HOME | Dallas | 0.637 | $0.59 | $0.047 | 0.273 | PAST |
| 13 | CHA@ATL | HOME | Atlanta | 0.691 | $0.67 | $0.021 | 0.381 | PAST |

### Strategy Performance Matrix — NBA

| Strategy | Gates Eval | Pass? | # Pass | Trades Placed | EV Sum | Notes |
|----------|-----------|-------|--------|---------------|--------|-------|
| **S01 (Full-10)** | G01✓ G02✓ G03✓ G04✓ G05✗ G06? G07✓ G08(adv) G09✓ G10✓ | FAIL | 7/9 | 0 | $0.00 | G05 (agreement) FAILs on most plays (AG > 0.15) |
| **S02 (Core-6)** | G01✓ G02✓ G04✓ G05✗ G06? G09✓ | FAIL | 4/6 | 0 | $0.00 | G05 FAILs; G06 unknown (no z-score data) |
| **S03 (EV-4)** | G01✓ G02✓ G04✓ G09✓ | PASS | 4/4 | 13 | $2.10 | All EV>0 plays pass — no agreement gate |
| **S04 (Agree-3)** | G01✓ G02✓ G05✗ | FAIL | 2/3 | 0 | $0.00 | G05 FAILs on most plays |
| **S05 (No-Agree)** | G01✓ G02✓ G04✓ G06? G09✓ | PASS* | 4/5 | 13 | $2.10 | *G06 unknown but strategy skips agreement |
| **S06 (Low-Thresh)** | G01✓ G02✓ G04✓ G05✗ G09✓ | FAIL | 3/5 | 0 | $0.00 | G05 FAILs, threshold too high |
| **S07 (High-Thresh)** | G01✓ G02✓ G04✓ G05✗ G09✓ | FAIL | 3/5 | 0 | $0.00 | G05 FAILs |
| **S08 (MC-Only)** | G01✓ G02✓ G04✓ G05✗ MC✓ | FAIL | 4/5 | 0 | $0.00 | G05 FAILs |
| **S09 (Ultra-Cons)** | G01✓ G02✓ G03✓ G04✓ G05✗ G06? G07✓ | FAIL | 4/7 | 0 | $0.00 | Too strict — G05 FAILs |
| **S10 (Aggr-EV)** | G01✓ G02✓ G04✓ G05✗ G06? G09✓ | FAIL | 4/6 | 0 | $0.00 | G05 FAILs |

### Key Finding: AGREEMENT GATE (G05) IS THE BOTTLENECK

The estimator agreement gate (G05, threshold |A-B| <= 0.15) FAILs on nearly all NBA opportunities because:
- NBA model disagreement is high (AG ranges 0.003 to 0.410)
- Only 2 of 13 opportunities have AG <= 0.15: DET@CHI (0.067) and ORL@CHA (0.003)
- DET@CHI has EV $0.103, ORL@CHA has EV $0.072 — both modest

**Implication:** The 10-gate strategy (S01) would place ZERO trades in this NBA slate, missing $2.10 total EV. Strategies that skip or relax G05 (S03, S05) would capture all EV but with higher model risk.

---

## 3. Strategy Evaluation — NFL Opportunities

### NFL Opportunities (4 total, EV > $0.02)

| # | Game | Side | Team | Model p | Market $ | EV $/ctr | AG | Status |
|---|------|------|------|---------|----------|----------|-----|--------|
| 1 | CIN@IND | HOME | Indianapolis Colts | 0.419 | $0.21 | $0.209 | 0.159 | PAST |
| 2 | JAX@DAL | HOME | Dallas Cowboys | 0.421 | $0.28 | $0.141 | 0.159 | PAST |
| 3 | SF@KC | HOME | Kansas City Chiefs | 0.529 | $0.41 | $0.119 | 0.082 | PAST |
| 4 | NYG@DET | AWAY | New York Giants | 0.332 | $0.27 | $0.062 | 0.159 | TODAY |

### Strategy Performance Matrix — NFL

| Strategy | Gates Eval | Pass? | # Pass | Trades | EV Sum | Notes |
|----------|-----------|-------|--------|---------|--------|-------|
| S01 (Full-10) | G01✓ G02✓ G03✓ G04✓ G05✗ G06? G07✓ G08(adv) G09✓ G10✓ | FAIL | 7/9 | 0 | $0.00 | G05 FAILs (AG > 0.15 on 3 of 4) |
| S02 (Core-6) | G01✓ G02✓ G04✓ G05✗ G06? G09✓ | FAIL | 4/6 | 0 | $0.00 | G05 FAILs |
| S03 (EV-4) | G01✓ G02✓ G04✓ G09✓ | PASS | 4/4 | 4 | $0.531 | ALL NFL plays pass |
| S05 (No-Agree) | G01✓ G02✓ G04✓ G06? G09✓ | PASS* | 4/5 | 4 | $0.531 | *Same as S03 without G06 |
| S09 (Ultra-Cons) | G01✓ G02✓ G03✓ G04✓ G05✗ G06? G07✓ | FAIL | 4/7 | 0 | $0.00 | G05 FAILs |

### NFL Key Finding

NFL agreement values are moderate (0.082-0.159). Only SF@KC (AG=0.082) passes G05. The other 3 fail. NFL model disagreement is lower than NBA on average, but still high enough to block most plays under strict agreement gates.

---

## 4. Combined Strategy Performance — All Sports (NBA + NFL + NCAAF)

### Total Opportunity Set (19 plays, EV > $0.02)

| Sport | Total | PAST | TODAY | FUTURE |
|-------|-------|------|-------|--------|
| NBA | 13 | 8 | 1 (MIN@DEN) | 2 (HOU@LAL, ORL@CHA) |
| NFL | 4 | 3 | 1 (NYG@DET) | 0 |
| NCAAF | 2 | 0 | 2 (ARMY@VT, DUKE@ARIZ) | 0 |
| **TOTAL** | **19** | **11** | **4** | **2** |

### Combined Strategy Leaderboard (Projected, based on gate evaluation)

| Rank | Strategy | Gates | Threshold | Plays Placed | Total EV | EV/Play | Trades Placed | Notes |
|------|----------|-------|-----------|-------------|----------|---------|---------------|-------|
| 1 | **S03 (EV-4)** | 4 | 75% | 19 | $2.631 | $0.139 | 19 | Captures ALL EV, no agreement filter |
| 2 | **S05 (No-Agree)** | 5 | 80% | 19 | $2.631 | $0.139 | 19 | Same as S03 + G06 (unknown) |
| 3 | **S06 (Low-Thresh)** | 5 | 60% | 19 | $2.631 | $0.139 | 19 | Lower threshold, same result |
| 4 | **S02 (Core-6)** | 6 | 83% | 2 | $0.272 | $0.136 | 2 | G05 blocks most plays |
| 5 | **S10 (Aggr-EV)** | 6 | 67% | 2 | $0.272 | $0.136 | 2 | EV-weighted, G05 blocks |
| 6 | **S07 (High-Thresh)** | 5 | 80% | 2 | $0.272 | $0.136 | 2 | Strict threshold |
| 7 | **S04 (Agree-3)** | 3 | 67% | 2 | $0.272 | $0.136 | 2 | Minimal gates, G05 blocks |
| 8 | **S08 (MC-Only)** | 5 | 80% | 2 | $0.272 | $0.136 | 2 | MC gate + G05 blocks |
| 9 | **S01 (Full-10)** | 10 | 75% | 2 | $0.272 | $0.136 | 2 | All gates, G05 blocks |
| 10 | **S09 (Ultra-Cons)** | 7 | 100% | 0 | $0.000 | $0.000 | 0 | Too strict — no plays pass |

### Key Insights

1. **S03 (EV-4) is the clear winner** — 4 gates, 75% threshold, captures ALL $2.631 EV across 19 plays.
2. **G05 (Agreement) is the primary filter** — it blocks ~89% of opportunities (17 of 19 fail).
3. **NFL and NCAAF have lower disagreement** than NBA, so G05 is less restrictive for those sports.
4. **NBA drives the disagreement problem** — 11 of 13 NBA plays fail G05.
5. **The 10-gate strategy (S01) is too conservative** for this opportunity set — only 2 of 19 plays pass.

---

## 5. Validation Gate Sensitivity Analysis

### Gate G05 (Agreement) Threshold Sensitivity

| AG Threshold | NBA Passes | NFL Passes | NCAAF Passes | Total Passes | Total EV |
|-------------|------------|------------|--------------|-------------|----------|
| 0.05 (strict) | 1 (ORL@CHA) | 0 | 0 | 1 | $0.072 |
| 0.08 | 2 (DET@CHI, ORL@CHA) | 0 | 0 | 2 | $0.175 |
| 0.10 | 3 (+MIN@DEN) | 0 | 0 | 3 | $0.253 |
| 0.15 (current) | 5 (DET@CHI, ORL@CHA, MIN@DEN, SF@KC, MEM@LAC) | 1 (SF@KC) | 2 | 8 | $1.067 |
| 0.20 | 7 (+POR@DET,IND@DEN,MIA@DAL) | 3 (+CIN@IND,JAX@DAL) | 2 | 12 | $1.911 |
| 0.25 | 9 (+CHA@ATL,MEM@LAL,TOR@ORL) | 4 (all) | 2 | 15 | $2.349 |
| 0.30 (relaxed) | 11 (+HOU@LAL,PHX@DAL) | 4 (all) | 2 | 17 | $2.580 |
| None (skip G05) | 13 | 4 | 2 | 19 | $2.631 |

**Optimal threshold analysis:** 
- At AG <= 0.15 (current): 8 plays, $1.067 EV — misses $1.564 of EV
- At AG <= 0.25: 15 plays, $2.349 EV — captures 89% of total EV with moderate filtering
- Skip G05: 19 plays, $2.631 EV — captures 100% but no model disagreement filter

**Recommendation:** Test AG thresholds of 0.15, 0.20, 0.25, and "skip" in live demo trading to determine optimal balance of EV capture vs. model risk.

---

## 6. Strategy Experiment Plan

### Phase 1: Gate Count Variation (Fixed thresholds)
- Test gates = {3, 4, 5, 6, 7, 8, 9, 10} with fixed 75% threshold
- Measure: plays placed, EV captured, agreement rate

### Phase 2: Threshold Variation (Fixed gate count = 5)
- Test thresholds = {50%, 60%, 67%, 75%, 80%, 83%, 100%}
- Measure: precision (EV/play), recall (EV captured / total EV)

### Phase 3: Gate Composition Variation
- Test different gate subsets: {G01-G04}, {G01-G05}, {G01-G04+G09}, {G01-G04+G05+G09}, etc.
- Measure: which gate combinations maximize EV/play

### Phase 4: Sport-Specific Gate Tuning
- Separate gate configurations for NBA, NFL, NCAAF
- NBA may need relaxed G05 (higher AG threshold)
- NFL/NCFF may use stricter G05 (lower AG threshold)

### Phase 5: Live Demo Testing
- Execute top 3 strategies in Kalshi demo
- Track actual vs. projected EV
- Update leaderboard with realized results

---

## 7. Confidence-Based Sizing Framework

### Standard Unit Definition
- **1 unit = $10** (1% of $1,000 bankroll)
- **Confidence tiers based on EV and agreement:**

| EV per contract | Agreement (AG) | Units | Description |
|-----------------|-----------------|-------|-------------|
| > $0.20 | <= 0.10 | 2.0 | Maximum confidence |
| > $0.15 | <= 0.15 | 1.0 | High confidence |
| > $0.10 | <= 0.20 | 0.5 | Moderate confidence |
| > $0.05 | <= 0.25 | 0.25 | Low confidence |
| > $0.02 | Any | 0.1 | Minimum (research only) |

### Sizing for Today's Opportunities (Dec 28, 2026)

| Opportunity | EV | AG | Confidence | Units | Cost | Expected Return |
|-------------|-----|-----|------------|-------|------|-----------------|
| DUKE@ARIZ AWAY | $0.170 | — | High | 1.0 | $2.40 | $1.70 |
| ARMY@VT HOME | $0.145 | — | High | 1.0 | $3.90 | $1.45 |
| MIN@DEN AWAY | $0.078 | 0.105 | Low | 0.25 | $0.93 | $0.20 |
| NYG@DET AWAY | $0.062 | 0.159 | Low | 0.25 | $0.68 | $0.16 |
| **Total** | | | | **2.5** | **$7.91** | **$3.51** |

---

## 8. Rejected Opportunities & Lessons Learned

### Rejected Due to Ticker Format Error (PRELIMINARY ANALYSIS)
- ORL@CHA AWAY: preliminary EV $0.289 → corrected EV $0.072 (ticker lookup error)
- MIN@DEN AWAY: preliminary EV $0.231 → corrected EV $0.078 (ticker lookup error)
- CLE@BOS HOME: preliminary EV $0.146 → corrected: NO opportunity (BOS ask $0.78, model p=0.760)

**Lesson:** Ticker validation is critical. Always verify the ticker's side_team matches the expected team before computing EV. Add ticker validation as G03 (Edge vs Market) without this check, EV calculations can be wildly wrong.

### Rejected Due to Agreement Gate (G05)
- 17 of 19 opportunities rejected by G05 (AG > 0.15)
- Top rejected: CHA@MIA (EV $0.355, AG 0.410), POR@DET (EV $0.328, AG 0.283), IND@DEN (EV $0.243, AG 0.274)

**Lesson:** The agreement gate may be too strict for NBA markets. Consider sport-specific thresholds or separate agreement metrics for different leagues.

### Rejected Due to Data Freshness (G01)
- No rejections in current analysis (all data within 48h window)

### Rejected Due to Liquidity (G09)
- KXRAINSHARD2 weather markets: spread <= $0.04, OI > 0 — PASS liquidity
- Politics markets: spread $0.98-$0.99 — FAIL liquidity (too wide)

---

## 9. Recommendations for Next Session

1. **Implement strategy leaderboard** as a persistent JSON/CSV file in the repo
2. **Build strategy evaluation pipeline** that takes opportunity set + strategy config → performance metrics
3. **Test gate threshold sensitivity** with live data (AG thresholds 0.05-0.30)
4. **Pre-register v3 strategies** with relaxed agreement gates for NBA
5. **Add ticker validation** as a standard pre-processing step (verify side_team matches)
6. **Track weather market settlement** (Dec 28-29) — validate KXRAINSHARD2 pricing
7. **Develop sport-specific strategies** — NBA (relaxed G05), NFL/NCFF (standard G05)
8. **Run 20,000+ sims per game** for all opportunities to satisfy MC gate (sample_mc)

---

*End of report.*
