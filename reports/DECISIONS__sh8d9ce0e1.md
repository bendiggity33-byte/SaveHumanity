# Decisions log — session arena/8d9ce0e1-savehumanity (2026-12-28)

Owner instruction: "Make all decisions recommended and continue." Each decision below records the
recommendation from `reports/CATEGORY_REACHABILITY_ANALYSIS__sh41d75d7f.md` section 6, what was
done, and the evidence checked first.

## D1 — Eligibility canary (APPROVED, executed once)

- **Decision:** one 1-contract demo order, passive (joins the bid), in a non-documented-block category, cancelled immediately. The category is Financials, series `KXINXU`.
- **Why this category:** Financials is not on the 403 list. It has 420 open markets, of which 134 are two-sided (`category_probe` run 52198597542). It carries no provenance dependency, so it tests the account and runner only.
- **Pre-registration:** [`strategies_prereg/8d9ce0e1a7c3f512__SH-CANARY-ELIG-KXINXU-001_v1.0.0.json`](../strategies_prereg/8d9ce0e1a7c3f512__SH-CANARY-ELIG-KXINXU-001_v1.0.0.json), sealed in [`data/canary/prereg_seal__sh8d9ce0e1.json`](../data/canary/prereg_seal__sh8d9ce0e1.json).
- **Guards:** one order ever (ledger-enforced); the attempt is written to the ledger before the send; any unknown state blocks later runs; demo host only; no real-money path.
- **Result:** see the section "D1 result" below, filled in from the evidence file.

## D2 — Jurisdiction question for the documented block (ACCEPTED as recommended)

- **Decision:** accept the sports block for this account and runner. Do not route around it (no VPN, proxy, region spoofing, or alternate account). Sports stays out of the order path. Reopen only if Kalshi lifts the restriction or an owner-approved, permitted-region runner exists.
- **Evidence checked first:** the earlier execution canary, `data/h3f7c1d9b248__execution_canary.json`, recorded a successful create and cancel on sports ticker `KXNBAGAME-26DEC29MILOKC-OKC` at 2026-12-25 22:16:17 UTC. Sports orders later returned the Washington 403 (`reports/LIMITATIONS.md` rows 62–64). The block therefore looks time- or session-dependent. It was not a fixed property of the account. This is recorded as an open question, not as a finding that sports trades are possible.
- **Action:** the decision is recorded here and in issue #110. No code path was added to bypass the existing geo breaker.

## D3 — Provenance for the weather track (ACCEPTED as recommended)

- **Decision:** the weather track uses NWS (`api.weather.gov`) forecasts as the official provenance source, stored with a retrieval timestamp and payload sha256. Tier-B ESPN is not used for weather or for any order.
- **Phase:** collect-only. No order may be placed under the registration, `SH-WX-KXHIGH-NWS-COLLECT-001` (see `strategies_prereg/8d9ce0e1b04e9a26__SH-WX-KXHIGH-NWS-COLLECT-001_v1.0.0.json`). Phase 2 needs a new strategy id after at least 100 settled city-days and a passing eligibility canary for KXHIGH.
- **Not changed:** the existing gate code in `savehumanity/` and the Tier-A-only sports policy (#97) are unchanged. The sports-provenance question stays open as a separate owner item.

## D1 result

_(Filled from `data/canary/canary_evidence__sh8d9ce0e1.json` after the run.)_
