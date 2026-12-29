# Non-Sports Market Research — December 27-28, 2026

**Date:** 2026-12-28 | **Status:** Research | **Categories explored:** Weather, Politics, Mentions, MVE, KXNRA

---

## 1. Category Overview

### Markets Table by Category (from DB)

| Category | Total Markets | Active (ask>$0.01) | Notes |
|----------|--------------|---------------------|-------|
| NBA | 13,107 | 3,056 | Primary sports category |
| **Other** | **11,500** | **4,369** | **Catch-all: weather, politics, MVE, synthetic** |
| NFL | 5,529 | 970 | Primary sports category |
| NCAA Men's Basketball | 664 | 130 | |
| NCAA Football | 633 | 81 | |
| NCAA Women's Basketball | 631 | 14 | |
| NHL | 422 | 4 | |
| Crypto | 355 | 78 | FX rates, demo BTC futures |
| Esports | 271 | 140 | Dota 2, ITE, League, etc. |
| **Weather** | **120** | **0** | **Sub-category of Other** |
| Baseball | 63 | 0 | |
| Soccer | 51 | 0 | EPL, Champions League |
| Intl Hockey | 50 | 0 | |
| Intl Basketball | 45 | 0 | |
| Cricket | 18 | 0 | |
| **Mentions** | **8** | **2** | **Social media mention markets** |
| Culture | 3 | 0 | |
| Perps/Futures | 2 | 2 | |

---

## 2. Weather Markets

### KXRAINSHARD2 — Active Rain Binary Markets

**Structure:** 35 independent YES/NO markets — "Will it rain in [city] on Dec 27, 2026?"

| Property | Value |
|----------|-------|
| Cities | 35 (TTN, OKC, LEX, EWR, NYC, WPB, DEN, STL, SGF, BOS, SATX, PHX, AUS, DC, CLL, TPA, CHI, MIN, ABQ, HOU, SEA, DTW, CMH, PIT, NOLA, DAL, SFO, MIA, LV, PHIL, LAX, IND, ATL, MKE, PVD) |
| Total OI | 3,582 |
| Price range | $0.48 - $0.52 (uniform near 50/50) |
| Close time | Dec 28, 2026, 05:00-07:00 UTC |
| Ticks | 75 |

**Pricing anomaly:** All 35 markets priced near 50/50, despite NWS forecasts showing rain probabilities from 2% (Phoenix) to 94% (San Francisco). This is inconsistent with both NWS data AND Kalshi's own KXRAINWKND market (where odds range 2%-94%).

**EV analysis:** If NWS forecasts are accurate, 22 cities show YES value >$0.05, 10 cities show NO value >$0.05. Top EV: SFO YES +$0.42, PHX NO +$0.50, SATX NO +$0.50.

**Assessment:** LOW CONFIDENCE — likely demo/synthetic pricing or data collected at market open. Awaiting settlement to validate.

### Other Weather Sub-Categories

| Ticker | Markets | OI | Status |
|--------|---------|-----|--------|
| KXDEMOFUTHOURLY | 16 | 150 | Demo BTC futures (explicitly labeled "Demo") |
| KXSUEZWEEKLY | 11 | 18 | Weekly snow/event — minimal trading |
| KXTEMPCHIHS/LAX/MIA/NYC | 80 total | 3 | Temperature markets — no/zero trading |
| KXWTIW | 27 | 0 | Wind — no OI, 54 historical ticks |

**Assessment:** Temperature and wind markets have no meaningful trading. Only KXRAINSHARD2 has active OI.

---

## 3. Politics Markets

### Active Politics Markets (OI > 0)

| Ticker | Title | Bid | Ask | Last | OI | Assessment |
|--------|-------|-----|-----|------|-----|------------|
| KXTRUMPNOMNUM-26DEC27-T1 | ≥1 presidential nomination to Senate (week Dec27) | $0.01 | $0.99 | $0.02 | 56 | Very thin, near-boundary |
| KXTRUMPAPPROVE-26DEC26-E37.4 | Trump RCP approval = exactly 37.4 on Dec26 | $0.00 | $1.00 | $0.01 | 42 | Precise-number market, very low probability |
| KXAPRPOTUS-27JAN01-38.2 | Approval 38.1-38.3 on Jan1 (RealClearPolitics) | $0.16 | $0.99 | $0.17 | 20 | Range market, some trading |
| KXTRUMPNOMNUM-26DEC27-T10 | ≥10 nominations (week Dec27) | $0.01 | $0.99 | $0.98 | 11 | Inverse of T1 |
| KXTRUMPPHOTO-27JAN03-T3 | <3 days with Getty photo of Trump (Dec28-Jan3) | $0.01 | $0.92 | $0.91 | 8 | Photo-count market |
| KXAPRPOTUS-27JAN01-37.3 | Approval 37.2-37.4 on Jan1 | $0.06 | $0.99 | $0.98 | 7 | Adjacent range |
| KXTRUMPPHOTO-27JAN03-7 | Exactly 7 days with Getty photo | $0.01 | $0.92 | $0.91 | 5 | Precise count |

### Politics Market Types

1. **KXTRUMPNOMNUM** — Presidential nomination count to Senate (integer, range bins)
2. **KXTRUMPAPPROVE / KXAPRPOTUS** — Trump approval rating (RealClearPolitics), precise or range
3. **KXTRUMPPHOTO** — Getty Images editorial photo count (integer, range bins)
4. **KXTRUTHSOCIAL** — Truth Social post count (integer, range bins) — NO trading (OI=0)
5. **KXTRUMPENDORSEMENTS** — Trump endorsements on Truth Social — NO trading (OI=0)

### Assessment

- **Extremely thin trading** — all markets have bid=$0.01, ask=$0.99-$1.00
- **Measurable outcomes** — approval ratings, nomination counts, photo counts are verifiable
- **Low liquidity** — OI ranges from 5 to 56, bid-ask spreads are $0.98-$0.99
- **Potential for research** — these markets test whether political forecasting can beat naive probabilities
- **Not actionable for trading** — spreads too wide, OI too low for meaningful positions

---

## 4. Mentions & MVE Markets

### Mentions Category (8 markets, 2 active)

The "Mentions" category has minimal presence. Most "mention-like" markets are actually in the "Other" category.

### KXMVEONEMISS & KXMVECROSSCATEGORY — Multi-Variant Event Markets

These are Kalshi's multi-variant event contracts — bundles of yes/no outcomes for sports-related events.

**KXMVEONEMISS** (674 markets, 836 ticks, OI ~350-397 each):
- Title format: "yes [Team A],yes [Team B],yes [Team C]..."
- Example: "yes UT Arlington,yes South Carolina,yes New York J..."
- These appear to be sports outcome bundles (team wins, player achievements)
- All have bid=$0.00, ask=$1.00 — no real trading, but high OI
- **Not "mentions" in the social media sense**

**KXMVECROSSCATEGORY** (863 markets, 1,104 ticks, OI ~365-5,168 each):
- Similar structure to MVEONEMISS
- Largest: S2026E5WFHB2N66RPUO2O (OI=5,168, last=$0.18)
- Title format: "yes [Team A],yes [Team B]..."
- **Cross-category sports bundles, not social media mentions**

**Assessment:** These are sports-related multi-variant contracts mislabeled or categorized as "Other". They do NOT represent social media mention tracking. No actionable research angle for "mentions" category.

---

## 5. KXNRA Synthetic Research Markets

### KXNRA (National Research? — SEED synthetic)

| Ticker | Title | Bid | Ask | OI |
|--------|-------|-----|-----|-----|
| KXNRA-SEED-AUREMP-AUR | Aurora Aces win (SEED synthetic) | $0.56 | $0.60 | 500 |
| KXNRA-SEED-HARLAK-HAR | Harbor City Tides win (SEED synthetic) | $0.45 | $0.49 | 500 |
| KXNRA-SEEDP001-PROP | Robin Sample 1 over 24.0 pts | $0.48 | $0.54 | 120 |
| KXNRA-SEEDP002-PROP | Alex Fiction 2 over 22.0 pts | $0.48 | $0.54 | 120 |
| KXNRA-SEEDP025-PROP | Jamie Example 25 over 23.0 pts | $0.48 | $0.54 | 120 |
| KXNRA-SEEDP026-PROP | Casey Armchair 26 over 24.0 pts | $0.48 | $0.54 | 120 |

**Assessment:** These are explicitly labeled "SEED synthetic" — demo markets for research/testing. Fictional teams and players. Useful for testing trading strategies without real-money risk, but not representative of real market behavior.

---

## 6. Other Notable Non-Sports Markets

### KXDIESELD — Diesel Price

| Ticker | Title | Bid | Ask | Last | OI |
|--------|-------|-----|-----|------|-----|
| KXDIESELD-26DEC26-T4.955 | Diesel price >$4.955 on Dec26 | $0.03 | $0.04 | $0.12 | 405 |

**Assessment:** Real market on a measurable economic outcome (diesel price). Some trading activity (OI=405, last=$0.12). Worth monitoring for economics/commodities research.

### Crypto/FX Markets

| Ticker prefix | Description | Active markets | Notes |
|---------------|-------------|----------------|-------|
| KXUSD* | USD/X currency pairs (CNY, KRW, MYR, etc.) | 280+ | No ticks (prices static) |
| KXETHMAXH/MINH | Ethereum max/min price | 31 | No ticks |
| KXSOLMAXH/MINH | Solana max/min price | 16 | No ticks |
| KXWTIW | WTI Oil | 27 | 54 ticks, no OI |
| KXDEMOFUTHOURLY | Demo BTC futures | 16 | 150 OI, explicitly "Demo" |

**Assessment:** FX and crypto markets have no price movement data (0 ticks). Not useful for research without live data.

---

## 7. Research Priorities for Non-Sports Categories

### High Priority
1. **Weather (KXRAINSHARD2):** Track settlement Dec 28 — validate pricing mechanism. If real, massive EV opportunities.
2. **Diesel (KXDIESELD):** Monitor price movements — economic indicator with real trading.

### Medium Priority
3. **Politics (KXTRUMPAPPROVE, KXAPRPOTUS):** Track approval rating outcomes — test political forecasting models.
4. **KXNRA synthetic:** Use for strategy testing (low-variance, controlled environment).

### Low Priority
5. **MVEONEMISS/MVECROSSCATEGORY:** Sports bundles — already covered by sports research.
6. **Temperature/Wind:** No trading — skip until liquidity develops.
7. **Crypto/FX:** No price data — skip until live ticks available.
8. **Truth Social/Endorsements:** No trading (OI=0) — skip.

---

## 8. Data Collection Summary

### Collected This Session
- ✅ 35 KXRAINSHARD2 market prices, OI, tick data
- ✅ NWS precipitation forecasts for 35 cities (Dec 27, 2026)
- ✅ Kalshi KXRAINWKND odds for 37 cities (from Frenzy Capital)
- ✅ All politics markets with OI > 0 (7 markets)
- ✅ All MVEONEMISS and MVECROSSCATEGORY market samples
- ✅ KXNRA synthetic markets (6 markets)
- ✅ KXDIESELD market data
- ✅ Category structure documentation (18 categories, 36,822 total markets)

### To Collect (Future Sessions)
- ⬜ KXRAINSHARD2 settlement results (Dec 28-29, 2026)
- ⬜ KXRAINWKND settlement results (for comparison)
- ⬜ Real-time price updates for weather markets
- ⬜ Historical settlement data for politics markets
- ⬜ Diesel price time series
- ⬜ Kalshi API live data (if credentials available)

---

*End of report.*
