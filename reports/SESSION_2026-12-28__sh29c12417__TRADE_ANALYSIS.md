# Trade Analysis & Strategy Research Report — Session `sh_29c12417` (2026-12-28)

**Session ID:** `arena/29c12417-savehumanity` (`sh_29c12417`)  
**Claim Issue:** [#224](https://github.com/bendiggity33-byte/SaveHumanity/issues/224)  
**Data Source:** `data/savehumanity.db` (read-only audit)  
**Artifact:** `sh_29c12417/output/audit_payload__sh29c12417_342e4dd18b81.json` (Windows-safe SHA-256 unique name)

---

## 1. Executive Summary
- **Validation Gates (>=75% threshold):** 49 of 193 unique signals (25.39%) passed >=75% of their 10 validation gates across 1,930 total gate evaluations.
- **Gate Ablation Findings:**
  - **Bottlenecks (<50% pass rate):** `RISK_LIMITS` (21.76%), `EDGE_EV` (30.57%), `PROVENANCE` (46.11%), `LIQUIDITY` (47.15%).
  - **Discriminating (50%-99%):** `AGREEMENT` (67.36%), `EDGE_VS_MARKET` (75.28%), `FRESHNESS` (88.08%).
  - **Redundant (100% pass rate):** `CONCENTRATION`, `EVENT_INTEGRITY`, `INJURY_RISK`, `LUCK_BAND`, `SAMPLE_MC` (all 100.0%).
- **Tamper-Evident Ledger:** 656 / 656 ledger rows (100.0%) have non-empty cryptographic hashes.
- **Time x Price Microstructure:** 35,618 `price_ticks` and 4,240 `price_moves` tracked.
- **Weather Study:** 6 `weather_events` and 18 `weather_revisions` recorded; 0 `weather_actuals` settled yet.

---

## 2. Prioritized Research Questions to Increase Performance
1. **[P0 — Weather]** Why are `weather_actuals=0` despite 18 `weather_revisions`? Connecting NWS actuals settlement will unlock forecast-revision alpha.
2. **[P1 — Validation Gates]** Gates `['RISK_LIMITS', 'EDGE_EV', 'PROVENANCE']` pass <50% of signals. Are their thresholds miscalibrated or are they filtering genuine negative-EV noise?
3. **[P1 — Execution Volume]** Only 10 demo trades exist across 193 signals. Which specific gate combinations block the remaining >=75% signals?

---

## 3. Verification & Flagged Irregularities
- **Tests:** `python3 -m pytest tests/test_sh29c12417_audit.py -v` -> 3 passed.
- **Flagged for Review:** `CONCENTRATION`, `EVENT_INTEGRITY`, `INJURY_RISK`, `LUCK_BAND`, and `SAMPLE_MC` have 100% pass rates and provide zero filtering power; they should be tightened or replaced with higher-signal gates.
