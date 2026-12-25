# Hypothesis & Scientific Method

## Hypothesis (pre-registered, testable)

> **H1:** Full-game simulation results, produced by *two independent estimators*
> and filtered through validation gates, identify mispriced Kalshi markets
> (sports, weather, politics/elections, finance/crypto/commodities, culture,
> tech/science, mentions, economics, companies, perps-style series) with
> positive expected value net of fees, out-of-sample.

Null: gated simulation signals have zero/negative out-of-sample EV once fees
and spread are accounted for. The system is designed to be able to *disprove*
itself — every rejection is logged, every pick is hash-published before the
event, and settlement uses verified finals only.

## Scientific method (the loop this code runs)

1. **Pre-register** each strategy (signal, thresholds, universe, exact
   settlement rule) and freeze its hash *before its first bet*
   (`strategies_prereg/`, `savehumanity/strategies.py`). Editing history is
   impossible; changes require a new version.
2. **Collect** verified data with provenance (source URL, retrieval time,
   content hash) — official/NWS/Kalshi Tier A, ESPN Tier B, news Tier C.
3. **Simulate** with two independent estimators:
   - **A**: closed-form margin model; home-court **pinned** to the measured
     home-win rate (`HCA = sd · Φ⁻¹(home_win_rate)`), never freely fitted.
   - **B**: possession/drive Monte Carlo (different inputs, different machinery).
   - The **disagreement** |P_A − P_B| is the headline confidence signal; the
     blend appears underneath it, and a market-anchored prior
     (`logloss_blend_weights`) is published alongside.
   - Luck is reported as a per-team **z-score**; strategies may not lean on
     teams outside the |z| ≤ 2 noise band (gate G06).
4. **Gate**: up to 10 validation gates per event (freshness, provenance,
   edge, EV after fees, estimator agreement, luck band, injury knowledge,
   rest/travel, liquidity, risk/dedupe/demo-only). **≥75% of applicable
   gates must pass** (8 of 10 when all apply); G10 always hard-blocks.
5. **Size** with the standardised 1-unit confidence system (1 unit = 1%
   bankroll risk; tiers 0.25–2.0 units; quarter-Kelly cap).
6. **Publish** the pick hash to the tamper-evident ledger *before* tip-off.
7. **Execute** on the Kalshi **demo** API only, dry-run by default, with
   deterministic `client_order_id` deduplication. Production hosts are
   rejected in code.
8. **Settle** only from verified official finals / Kalshi resolutions;
   verify the ledger chain afterwards.
9. **Analyse**: ROI by strategy/event type, calibration (log-loss),
   gate-vs-win correlation, price-vs-time statistics, weather
   forecast-revision reactions. Ranked tables + open questions are
   regenerated every run.
10. **Improve**: numbered suggestions with evidence; only bounded, pre-approved
    nudges auto-apply; everything is logged for review. Low performers are
    demoted, winners scaled within risk caps. Loop back to 1 with a new
    pre-registration version.

## Player-prop extension

Daily parlays are built from players who cleared their line in **9 of the
last 10** games, priced with a Gaussian copula using measured correlation
**next to** the naive product (never instead of it). Injury simulation
redistributes minutes/usage and re-prices win probability and prop lines
(`savehumanity/simulator.py`).

## What would falsify H1

Out-of-sample (post-freeze) log-loss no better than the market's, EV/realised
correlation ≤ 0 over ≥30 settled trades per strategy, or gate pass-fraction
uncorrelated with winning. Any of these triggers the redesign path in
`savehumanity/analysis.py:generate_suggestions`.
