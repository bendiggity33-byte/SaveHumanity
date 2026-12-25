# SaveHumanity research and validation method — arena-cb64aa44

**Session:** `arena-cb64aa44-savehumanity`  
**Research date:** 2026-12-25 UTC  
**Status:** proposed research method, not a claim that the system or a strategy has been validated.

## 1. Objective and hypothesis

The hypothesis is that full-game simulations, using only information available at a frozen decision time, can produce probabilities and expected values that remain useful out of sample across sports and Kalshi event markets.

The test is scientific only if all of the following are true:

- the universe, features, thresholds, and settlement rule are frozen before the first bet;
- training, validation, and test periods are separated by event date;
- every prediction is reproducible from the stored snapshot and code version;
- actual outcomes are settled only from verified official finals;
- demo results are reported separately from simulation results and are never represented as real-money performance;
- rejected opportunities and failed gates are retained, not just winning trades.

No trade, price, probability, ROI, or profitability result is asserted by this document.

## 2. Research universe and provenance

The intended universes are NBA, NFL, NCAA football, NCAA women's basketball, NCAA men's basketball, and the requested Kalshi categories. The [source catalog](cb64aa44_source_catalog__51d3241451b6.md) records which sources were actually reachable. A category name in a request is not evidence that a corresponding market or dataset exists.

Every observation must carry:

```text
source_id, exact_url, retrieval_at_utc, source_at_utc, http_status,
content_sha256, parser_version, event_id, market_ticker (when applicable),
raw_payload_location, normalization_version
```

Raw responses are immutable. Normalized rows are derived artifacts and must retain parse errors and missingness. A freshness gate compares source age with decision time; it does not substitute for provenance.

## 3. Two estimators and disagreement as confidence

Use two estimators with different information sets and document any shared inputs:

1. **Production estimator (A):** current-season and career player/team statistics, with empirical shrinkage for small samples and robust dispersion estimates. Team pace, opponent statistics, and minutes are included where available. No closing-market price is an input.
2. **State estimator (B):** recent form, rest/back-to-back/3-in-4 from the official schedule, travel from a sourced arena-coordinate table, injury-report revisions, and available in-game state/play-by-play information. No closing-market price is an input.

Publish `p_A`, `p_B`, their signed difference, and `abs(p_A - p_B)` as the primary disagreement signal. Publish any blend only underneath. A blend is not allowed to hide disagreement or turn an unvalidated model into a high-confidence signal.

The market-anchored prior is a separate input: blend the model line/probability with the closing line using weights estimated from out-of-sample log-loss. Do not use a future closing line in a historical decision snapshot. If the market prior is unavailable, mark it missing rather than inventing a weight.

Pin home-court advantage to the measured home-win rate with a confidence interval; do not fit it freely on the test set. Compute rest, back-to-back, and 3-in-4 from the official schedule, and travel only from sourced arena coordinates.

For each team, report a luck z-score based on actual versus model-expected outcomes and its out-of-sample noise distribution. A strategy may not lean on a team outside the pre-registered noise band. The band must be estimated before the test, not chosen after seeing results.

## 4. Pre-registration and tamper-evident ledger

Before the first bet of a strategy, freeze a file containing:

- strategy ID and code/commit version;
- signal definition and all feature windows;
- universe and identifier mapping;
- estimator and market-prior rules;
- validation-gate thresholds;
- one-unit sizing rule and risk limits;
- exact settlement rule and official result sources;
- train/validation/test dates and exclusion rules.

Publish the hash of each pick before the tip is released. After settlement, verify the hash against the immutable ledger. The ledger must record the previous hash, pick hash, settlement hash, timestamps, and verification status. A missing hash is not a verified pick.

Keep **projection** and **bet** surfaces separate. Projection output is safe to publish only when its provenance and freshness gates pass; bet output remains gated and is never mixed into the projection surface.

## 5. Validation gates (maximum ten per event)

Each event receives at most ten distinct gates. Every gate has an ID, evidence, threshold, result (`pass`, `fail`, or `unknown`), and reasoning. `unknown` is not a pass for execution. Critical gates cannot be waived by a high average score.

Operational interpretation of the requested 75% rule: **at least 75% of the applicable gates must pass**, with no more than ten gates per event, and all critical gates must pass. This interpretation is flagged for review because the wording could be read differently; it is not a claim that any event passed.

| # | Gate | Required evidence and conservative rule |
|---|---|---|
| G01 | Provenance and freshness | Official source, raw hash, source/retrieval times present; feed is fresh enough for the decision horizon. |
| G02 | Event and market state | Event is in the intended universe; market is open and unresolved for entry; exact settlement rule is known. |
| G03 | Identifier and universe integrity | Player/team/event IDs are unique and joined without duplicates or ambiguous teams. |
| G04 | Estimator disagreement | `abs(p_A-p_B)` is inside the calibrated out-of-sample disagreement band; both estimators are reported. |
| G05 | Home advantage and luck | Home-win rate is measured, and team luck z-score is inside the pre-registered noise band. |
| G06 | Schedule, travel, and injuries | Rest/B2B/3-in-4 are computed from the schedule; travel coordinates are sourced; injury revision and retrieval times are visible. Missing required data fails closed. |
| G07 | Out-of-sample quality | Minimum sample and calibration/log-loss criteria are met on data not used for fitting. No test-set tuning. |
| G08 | Value and risk | Side-specific expected value is positive after fees/slippage, and the one-unit risk cap and position limits are satisfied. |
| G09 | Correlation and parlay disclosure | Dependencies/rho are estimated out of sample; naive product and correlation-adjusted price are both printed. Invalid joint probabilities fail. |
| G10 | Execution and audit safety | Demo-only guard, duplicate-order check, immutable ledger, entry/exit reasons, and settlement verification are present. No real-money host or credential is used. |

For exits, G02 and G10 are especially important: use the exact settlement rule, verify the official final, and record exit price/time/reason. An exit is not inferred from a price move alone.

## 6. Full-game simulation and validation design

1. Freeze a decision-time snapshot and the pre-registration.
2. Split by event date into training, validation, and test periods; do not randomly shuffle games across periods.
3. Estimate current and career distributions with explicit missing-data and small-sample rules.
4. Simulate full games and player outcomes using the frozen features. Preserve correlation between legs instead of assuming independence.
5. Evaluate calibration, log-loss, Brier score, ROI, drawdown, and correlation on the test period.
6. Apply the ten gates to every considered event. Record accepted and rejected opportunities, including concerns.
7. Only an eligible, authorized **demo** execution may create an order. Record order ID, client order ID, side, contracts, price, timestamp, reasoning, fills, exit, and outcome.
8. Settle from official finals, verify the ledger hash, and feed the result into the next versioned research cycle.

A backtest is not promoted solely because it looks profitable. Promotion requires out-of-sample evidence, adequate sample size, stable calibration, and a review of failures. Low-performing ideas are retired or rewritten with a new pre-registration; they are not silently edited to make results look better.

### Candidate parlay screen

“Players who cleared the line in 9 of their last 10 games” is only a candidate screen. Require at least ten eligible games, define pushes and line changes, prevent lookahead, and test it independently. It is not implemented or validated here.

For two binary legs with marginal probabilities `p1` and `p2`, a simple correlated-joint estimate is:

```text
cov = rho * sqrt(p1 * (1-p1) * p2 * (1-p2))
joint = p1 * p2 + cov
```

Check the joint probability against valid Fréchet bounds. For more than two legs, use a documented multivariate model; do not present a pairwise formula as a complete parlay solution. Always print the naive product next to the correlated estimate and label the estimate's limitations.

## 7. One-unit confidence value-betting rule

All sizing is for a **demo account only**. Define one risk unit before trading as a pre-registered fraction of demo equity, with a hard contract and loss cap. The actual demo balance must come from an authenticated demo read; no balance is assumed here.

For a YES contract bought at dollar price `q` (for example, 55 cents is `q=0.55`), with model probability `p` and per-contract cost `c` for fees/slippage:

```text
EV_per_contract = p * (1-q) - (1-p) * q - c
                = p - q - c
```

For NO, use the NO price and `1-p`, not the YES probability with the YES price. If the expected value is not positive after costs, do not enter.

For a long contract with price `q`, maximum loss before fees is `q` per contract. A conservative sizing rule is:

```text
unit_risk = pre_registered_demo_risk_fraction * demo_equity
contracts = min(floor(unit_risk / q), pre_registered_contract_cap)
eligible_unit_count = 1 if all gates pass and contracts >= 1 else 0
```

Thus eligible bets are standardized to **one unit**, never scaled above one unit by confidence, and ineligible bets have zero units. Fees, exchange limits, and liquidity can reduce the actual size. This is a risk rule, not a promise of profit; no martingale or uncapped Kelly sizing is allowed.

## 8. Time-price, weather, and news research

Store price as a function of time with `observed_at_ms`, bid/ask/mid in USD, event close time, market status, and source. Analyze returns and volatility over explicit horizons without lookahead. Convert cents to dollars consistently and retain the raw integer fields.

For weather markets, align forecast issue time, forecast revision, retrieval time, actual observation time, unexpected weather event, and contract-price snapshots by location and event time. Investigate whether revisions and unexpected conditions precede price changes. A price jump of at least `$0.10` in either direction is flagged for review, not automatically attributed to news.

For each flagged jump, attach candidate official/news links and timestamp evidence. Correlation or temporal proximity is not causation. Use an event-study or controlled regression design and retain negative results.

## 9. Trade analysis and strategy research report requirements

The eventual report must include one row for every considered and placed trade:

```text
trade_id, event_id, market_ticker, side, contracts, entry_price_usd,
entry_at_utc, exit_price_usd, exit_at_utc, outcome_yes_no,
entry_reason, exit_reason, accepted_or_rejected, concerns,
market_conditions, gate_results, fees, pnl_usd, roi, correlations,
strategy_version, simulation_version, ledger_verification, lessons
```

Include simple rankings for best-performing trades and event types. Include ROI, correlation, signal strength, limitations, and rejected opportunities. If there are no trades, the tables must say `N/A — no verified trades`; they must not be filled with synthetic results.

### Current verified-trade tables

| Rank | Trade | Event type | ROI | Reason |
|---:|---|---|---:|---|
| N/A | No verified trades in this research scope | N/A | N/A | No orders placed |

| Rank | Event type | Trades | ROI | Limitation |
|---:|---|---:|---:|---|
| N/A | No verified event-type results | 0 | N/A | No demo execution or settlement performed |

## 10. Questions to answer to significantly increase performance

1. Do the two estimators disagree systematically by league, venue, or market type?
2. Which features improve out-of-sample log-loss rather than merely in-sample accuracy?
3. Is home-court advantage stable after rest, travel, and opponent strength are controlled?
4. How often do injury-report revisions change minutes, game flow, and win probability?
5. Do current-season and career estimates need different shrinkage by player or team?
6. Are the 9-of-10 parlay screen results better than a pre-registered baseline after correlation and pushes?
7. Does the market-anchored prior improve out-of-sample log-loss without leaking future information?
8. Which validation gates actually predict settled outcomes, and which are redundant?
9. Does one-unit sizing remain profitable after fees, slippage, and liquidity constraints?
10. How do price and volatility behave by time to event close and by event category?
11. Do weather forecast revisions precede price jumps, and do actual observations add information beyond forecasts?
12. Which news events coincide with jumps of at least $0.10, and which are spurious?
13. Are correlations between player props and full-game markets stable out of sample?
14. How much does missing injury, schedule, or coordinate data reduce usable coverage?
15. Do results remain stable across NBA, NFL, NCAA men's, and NCAA women's universes?
16. Does settlement latency or report revision delay create avoidable errors?
17. Which rejected opportunities later become profitable, and what gate caused rejection?
18. Does strategy performance degrade after a regime change or a new data source?
19. Can a strategy be retired without hiding prior losses or changing its historical pre-registration?
20. What minimum sample size is needed before a strategy is promoted to live demo tracking?

## 11. Suggestions and implementation status

| Suggestion | Test required | Status |
|---|---|---|
| Add source freshness and content-hash gates | Replay snapshots with stale, missing, and duplicate sources | Proposed; not implemented here |
| Publish estimator disagreement before blend | Compare disagreement strata against out-of-sample error | Proposed |
| Use measured home-win rate and luck noise band | Time-series backtest with frozen band | Proposed |
| Add correlated parlay pricing and naive-product disclosure | Compare rho models with independence baseline | Proposed |
| Use side-specific EV after costs and one-unit cap | Demo-only paper sizing simulation | Proposed |
| Add weather revision/event-study pipeline | Align official forecasts, observations, and price snapshots | Proposed |
| Add immutable pick/settlement ledger | Tamper and missing-hash tests | Proposed |
| Retire low-performing ideas through versioned pre-registration | Review change log and out-of-sample results | Proposed |

## 12. Limitations and flagged items for manual review

- No Kalshi REST or WebSocket connection, authentication check, balance read, market read, or order was performed in this scope. The sandbox's outbound allowlist does not include the Kalshi hosts; documentation was retrieved through the research tool instead.
- No `KALSHI_KEY_ID` or `KALSHI_PRIVATE_KEY` value was available or read. GitHub secret metadata listing returned HTTP 403. A workflow must reference secrets without printing them and must begin with a read-only demo authentication check.
- No GitHub Project existed in the authenticated account at verification. The installed gh CLI lacks the Projects command; Issues are a coordination record, not a verified Projects board.
- NBA FAQ restricts downloads for academic/personal use; automated collection needs terms review and attribution. Dynamic HTML is not a stable bulk API.
- NCAA `stats.ncaa.org` returned HTTP 500 and the base football category URL failed; category-specific NCAA.com pages worked. These failures remain flagged.
- NFL/NBA injury pages do not establish that every report is available as a PDF. PDF archiving and consecutive diffs remain unimplemented.
- No official per-game result feed with quarter scores was collected; no game was settled.
- No sourced arena-coordinate table, raw play-by-play dataset, complete player career history, or full current slate was collected.
- No market catalog was collected for the requested Kalshi categories; no existence or price claim is made.
- No dashboard, shared master-links file, workflow, or shared output was modified because those paths are covered by other active agent claims. Integration must review and link these branch-local artifacts.

See the companion [flagged review log](cb64aa44_flagged_review__5ae13053e2f6.md) and [verification log](cb64aa44_verification_log__67b162ac0883.json).
