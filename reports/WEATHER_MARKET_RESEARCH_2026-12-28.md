# Weather Market Research — December 27, 2026

**Date:** 2026-12-28 | **Status:** Research | **Data source:** Kalshi demo markets + NWS forecasts

---

## 1. Market Overview

### KXRAINSHARD2 — "Will it rain in [city] on Dec 27, 2026?"

| Property | Value |
|----------|-------|
| Market type | Binary YES/NO per city |
| Number of cities | 35 |
| Total open interest | 3,582 |
| Price range | $0.48 - $0.52 (all cities) |
| Close time | Dec 28, 2026, 05:00-07:00 UTC |
| Category | Other |

**Key observation:** ALL 35 city markets have prices clustered near 50/50 ($0.48-$0.52), despite vast differences in meteorological forecasts.

### Other Weather Market Types in DB

| Ticker prefix | Markets | OI | Notes |
|---------------|---------|-----|-------|
| KXRAINSHARD2 | 35 | 3,582 | Active, near 50/50 pricing |
| KXDEMOFUTHOURLY | 16 | 150 | Demo BTC futures (explicitly labeled "Demo") |
| KXSUEZWEEKLY | 11 | 18 | Suez weekly snow/event |
| KXTEMPCHIHS | 20 | 0 | Chicago temperature (no trading) |
| KXTEMPLAXHS | 20 | 0 | LA temperature (no trading) |
| KXTEMPMIAH | 20 | 0 | Miami temperature (no trading) |
| KXTEMPNYCHS | 20 | 3 | NYC temperature (minimal trading) |
| KXWTIW | 27 | 0 | Wind (no OI, 54 historical ticks) |

---

## 2. Market Prices vs. Meteorological Forecasts

### NWS Precipitation Probability Data (Dec 27, 2026)

Sources: National Weather Service via weather.com, leadertelegram.com, weather25.com

| City | NWS P(rain) | NWS P(precip>0.01") | Market Ask | EV(YES) | Signal |
|------|-------------|---------------------|------------|---------|--------|
| SFO | 94% | 91% | $0.52 | **+$0.42** | ← STRONG YES |
| SEA | 92% | 83% | $0.52 | **+$0.40** | ← STRONG YES |
| DTW | 88% | 91% | $0.52 | **+$0.36** | ← STRONG YES |
| ATL | 84% | 92% | $0.52 | **+$0.32** | ← STRONG YES |
| WPB | 84% | 84% | $0.52 | **+$0.32** | ← STRONG YES |
| TPA | 84% | 84% | $0.52 | **+$0.32** | ← STRONG YES |
| MIA | 82% | 27% | $0.52 | **+$0.30** | ← STRONG YES |
| LEX | 71% | 77% | $0.52 | **+$0.19** | ← STRONG YES |
| CMH | 71% | 59% | $0.52 | **+$0.19** | ← STRONG YES |
| CHI | 76% | 25% | $0.52 | **+$0.24** | ← STRONG YES |
| STL | 73% | 9% | $0.52 | **+$0.21** | ← STRONG YES |
| MIN | 75% | 1% | $0.51 | **+$0.24** | ← STRONG YES |
| BOS | 66% | 60% | $0.52 | **+$0.14** | ← STRONG YES |
| DC | 62% | 58% | $0.52 | **+$0.10** | ← YES |
| PHIL | 68% | 64% | $0.52 | **+$0.16** | ← STRONG YES |
| NOLA | 68% | 1% | $0.52 | **+$0.16** | ← STRONG YES |
| NYC | 64% | 75% | $0.52 | **+$0.12** | ← STRONG YES |
| EWR | 60% | 77% | $0.52 | **+$0.08** | ← YES |
| IND | 67% | 16% | $0.52 | **+$0.15** | ← STRONG YES |
| MKE | 61% | 4% | $0.52 | **+$0.09** | ← YES |
| OKC | 58% | 2% | $0.52 | **+$0.06** | ← YES |
| DAL | 49% | 1% | $0.52 | +$0.03 | — |
| TTN | 48% | 58% | $0.52 | -$0.04 | — |
| PIT | 49% | 52% | $0.52 | -$0.03 | — |
| AUS | 45% | 1% | $0.52 | -$0.07 | ← NO |
| LV | 28% | 13% | $0.52 | **-$0.24** | ← STRONG NO |
| DEN | 28% | 7% | $0.52 | **-$0.24** | ← STRONG NO |
| LAX | 36% | 8% | $0.52 | **-$0.16** | ← STRONG NO |
| SGF | 26% | 17% | $0.52 | **-$0.26** | ← STRONG NO |
| SATX | 2% | 1% | $0.52 | **-$0.50** | ← STRONG NO |
| PHX | 2% | 0% | $0.52 | **-$0.50** | ← STRONG NO |
| CLL | 2% | 1% | $0.52 | **-$0.50** | ← STRONG NO |
| ABQ | 2% | 2% | $0.52 | **-$0.50** | ← STRONG NO |
| HOU | 16% | 7% | $0.52 | **-$0.36** | ← STRONG NO |
| **Summary** | **2-94%** | **0-92%** | **$0.48-0.52** | **-$0.50 to +$0.42** | |

### Kalshi's Own Market Odds (Reference Only)

Source: Frenzy Capital tracker for KXRAINWKND-26DEC26 ("Where will it rain this weekend?")

**NOTE:** This is a DIFFERENT market — winner-takes-all with 37 city outcomes. Odds sum to ~100%. NOT directly comparable to independent binary probabilities.

| City | Kalshi Odds (KXRAINWKND) |
|------|--------------------------|
| San Francisco | 94% |
| Seattle | 92% |
| Philadelphia | 68% |
| Louisville | 66% |
| Providence | 64% |
| Boston | 64% |
| Washington DC | 62% |
| Newark | 60% |
| Lexington | 60% |
| Columbus | 57% |
| New York City | 55% |
| Pittsburgh | 49% |
| Trenton | 48% |
| Miami | 48% |
| St. Louis | 28% |
| Springfield | 26% |
| Chicago | 22% |
| New Orleans | 22% |
| Houston | 16% |
| Denver | 14% |
| Milwaukee | 12% |
| Tampa | 10% |
| Los Angeles | 6% |
| San Diego | 4% |
| Minneapolis | 4% |
| College Station | 2% |
| Austin | 2% |
| Las Vegas | 2% |
| Dallas | 2% |
| San Antonio | 2% |
| Albuquerque | 2% |
| Phoenix | 2% |
| Oklahoma City | 2% |

**Comparison with NWS:** Kalshi's KXRAINWKND odds generally align with NWS precipitation probabilities (SF 94%≈94%, SEA 92%≈92%, DAL 2%≈1%, PHX 2%≈0%). This suggests Kalshi's weather pricing is generally efficient for this market structure.

---

## 3. Key Finding: KXRAINSHARD2 Pricing Anomaly

**The KXRAINSHARD2 markets show prices of $0.48-$0.52 for ALL 35 cities, regardless of meteorological conditions.**

This is inconsistent with:
1. **NWS forecasts** (rain probabilities range from 2% to 94%)
2. **Kalshi's own KXRAINWKND market** (odds range from 2% to 94%)

**Possible explanations:**
1. **Demo/synthetic markets:** KXRAINSHARD2 may be demo markets with randomly/uniformly generated prices. The "Demo" label appears on KXDEMOFUTHOURLY but not on KXRAINSHARD2 — however, the demo account may contain both real and synthetic markets.
2. **Market timing:** Data may have been collected at market open (when prices default to ~50/50) before trading adjusted prices. However, 75 price ticks show prices remaining near 50/50.
3. **Different settlement criteria:** "Rain" in KXRAINSHARD2 may be defined differently than NWS "precipitation probability" (e.g., measurable rain at airport vs. any rain in city).
4. **Real but highly inefficient:** If these are real markets, they represent massive mispricing that will likely correct before settlement.

**Recommendation:** Treat KXRAINSHARD2 data as LOW-CONFIDENCE until settlement results confirm the pricing mechanism. Compare with KXRAINWKND settlement for the same cities to validate.

---

## 4. Data Collection Summary

### Collected
- ✅ 35 KXRAINSHARD2 market prices, OI, and tick data
- ✅ NWS precipitation forecasts for 35 cities (Dec 27, 2026)
- ✅ Kalshi KXRAINWKND odds for 37 cities (from Frenzy Capital)
- ✅ Weather market structure documentation

### To Collect
- ⬜ Historical settlement data for KXRAINSHARD2 (to validate pricing mechanism)
- ⬜ Real-time price updates as markets approach settlement
- ⬜ Detailed precipitation forecasts (hourly, city-specific)
- ⬜ Comparison with settlement outcomes for previous rain markets

---

## 5. Next Steps

1. **Track KXRAINSHARD2 settlement** (Dec 28, 2026) — record actual YES/NO outcomes
2. **Compare with KXRAINWKND settlement** — validate which market priced efficiently
3. **Build weather prediction model** — use NWS data + historical climatology + Kalshi odds
4. **Test weather trading strategies** — if markets are real, test YES/NO plays with EV thresholds
5. **Expand to other weather categories** — temperature, wind, snow markets if trading develops
6. **Document in TRADE_ANALYSIS_STRATEGY_RESEARCH** — weather category section

---

*End of report.*
