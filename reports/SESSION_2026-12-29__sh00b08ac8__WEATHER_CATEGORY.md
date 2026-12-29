# Session 2026-12-29 · arena/00b08ac8 · weather category build, settlement-rule capture, honest move feed

Branch `arena/00b08ac8-savehumanity` (from `0138910`). Demo only. No real-money code
path was touched, and no demo order was placed this session (correctly: no
category signal can reach `BET` while `EVENT_INTEGRITY`/`AGREEMENT` fail closed).

## 1. What the audit actually found (evidence, not narrative)

Ran against the committed `data/savehumanity.db` (19 MB, 28 tables):

| finding | number | consequence |
|---|---|---|
| markets | 37,472 | — |
| two-sided books | 2,865 (7.6%) | 92% of the "universe" cannot be priced |
| mids present | 1,573 | — |
| `price_ticks` | 39,966 over 26,836 tickers | 22,799 tickers have exactly **1** tick |
| tickers with >=10 ticks | 115 (max 28 ticks) | per-ticker theta is unestimable |
| `price_moves` logged | 4,244 | — |
| …classified **REAL_MOVE** | **904 (21.3%)** | 3,340 are artifacts (3,189 empty-book first quotes) |
| signals | 243 (19 BET / 224 REJECT) | — |
| trades | 19 (2 closed, -$0.59; 15 executed; 2 resting) | — |
| `settlements` | **0** | every ROI figure in the project is model-implied or MTM |
| `market_resolutions` | 600 (239 yes / 361 no) | none intersect an open trade ticker |
| games verified | 0 of 41 | official-final settlement cannot fire |
| weather normals / actuals | 0 / 0 | weather had **no model at all** |

Direct sandbox probes to Kalshi demo, ESPN and NWS all fail with TLS EOF again
(2026-12-29), so collection stays GitHub-Actions-only. `archive-api.open-meteo.com`
is reachable *through the page-fetch path* but not from `bash`, which is why the
climatology collector is a workflow rather than a pipeline call.

Weather, the category the directive asks about first after sports, was the most
obviously broken: `KXRAINSHARD2` carries ~18k contracts and a real 0.48/0.52
book, and `parse_weather_title` did not recognise **either** rain title shape
(`Rain in <City> in <Mon YYYY>?`, `Will it rain in <City> on <date>?`), nor did
45 of the cities in live titles have coordinates.

## 2. What was built

1. **Settlement rules are now captured, not assumed.** `markets` gains
   `rules_primary`, `rules_secondary`, `market_status`, `result`,
   `expiration_value`, `settlement_sources`, written verbatim from the exchange
   payload on every ingest. A frozen strategy's settlement rule can now be
   checked against the contract that actually settled.
2. **Verified city coordinates.** `scripts/h4d19c7a2b__build_weather_city_coords.py`
   builds `data/weather_city_coords__sh4c8a1f2e.json` (52 cities, 51 with
   coordinates) from the US-Census-derived `kelvins/US-Cities-Database`, with
   per-city ambiguity accounting. Naive averaging had put San Francisco in Daly
   City and Houston in Fort Bend County; the builder keeps the largest 0.1°-deg
   cluster of county rows and records what it dropped. **Springfield is
   refused** (IL/MA/MO) rather than guessed.
3. **Rain-month climatology model.** `savehumanity/weather_normals.py`:
   ERA5 daily precipitation → `p_rain_day` (>= 0.254 mm, the NWS measurable
   threshold) → `P(>=1 rain day in the month)` with a **year-level block
   bootstrap** SE (2,000 resamples, fixed seed) so within-month storm clustering
   is carried into the interval. Refuses fewer than 8 complete years. Nothing
   defaults to 0.5; missing data yields `None`, never a probability.
4. **Category signals on the existing gate roster.**
   `savehumanity/category_signals.py` runs the *unmodified* ten-gate
   `market_slate` profile (`validation.evaluate_market_gates`) and documents, per
   slot, what the evidence is for a non-sports contract (quote age + climatology
   age, hashed ERA5 payload, bootstrap draws as the "sample", one binary contract
   with a live book + future close + settlement rule on file as `EVENT_INTEGRITY`).
   No second gate taxonomy was invented, so "8/10 gates" stays comparable to the
   sports leaderboard.
5. **Out-of-sample backtest that cannot leak the price.**
   `savehumanity/weather_backtest.py` fits on years <= cutoff, scores held-out
   years, and compares Brier vs equal-odds and vs persistence, excluding pairs
   with fewer than 3 held-out years from the aggregate. No market data is read.
6. **Honest >= $0.10 move feed.** `price_tracker.label_moves` persists
   `REAL_MOVE` / `OPEN_BOOK_ARTIFACT` / `WARMUP` / `YOUNG_SERIES` / `NO_BASELINE`
   on every row and `reports/PRICE_MOVE_AUDIT.md` publishes the artifact
   accounting next to the real moves. The largest verified repricings are real
   game swings, e.g. `KXNBAGAME-26DEC25OKCMIN-OKC` 0.335 → 0.955 at
   2026-12-26T03:15:57Z (the complementary MIN leg went 0.665 → 0.045 in the same
   second — internally consistent, which is exactly what the classifier should
   let through).
7. **ERA5 collector workflow** (`h6a1f0d93c4__weather_normals_collect__sh4c8a1f2e.yml`)
   with its own concurrency group, parallel fetches, and **text-only commits**
   (`data/weather_normals__sh4c8a1f2e.jsonl`) so it never races the 19 MB binary
   DB that parallel sessions push every few minutes.

## 3. What the fail-closed design means right now

The weather strategy **cannot** produce a demo bet yet, by construction:

* no `rules_primary` on any stored market row → `EVENT_INTEGRITY` fails;
* no POP forecasts stored for a city → `AGREEMENT` fails (comparing climatology
  with itself would be a fake pass);
* climatology rows only arrive from the collector workflow.

That is the intended behaviour, and it is tested
(`tests/h5d2e9b17a4__test_weather_normals.py`). A model that cannot yet clear its
own gates must not be given a demo bankroll to "see what happens".

## 4. Next highest-value work (queued)

1. Land one canonical ingest so `rules_primary` is populated for live contracts;
   then `EVENT_INTEGRITY` becomes satisfiable on merit.
2. Let the collector's POP refresh fill `weather_forecast_days`; then AGREEMENT
   has a genuine second estimator and the first weather signals can reach a BET
   decision — still gated by EV and liquidity.
3. Extend the same evidence-substitution pattern to crypto/economics/finance
   (3,822 / 1,070 / 2,792 markets, **0** labelled outcomes): they need an
   outcome collector before any model is worth writing.
4. Keep pushing on the real blocker: 0 settlements. Nothing in this repo can
   report realized ROI until resolved tickers intersect open trades or official
   finals verify.

## 5. Addendum — what the first REAL ERA5 data changed (03:50Z)

The collector landed 20 (city, month) climatologies over 11 cities (Jan + Dec,
9 years each). Two results, both negative and both important:

**5.1 The any-rain monthly model is mathematically saturated.**
Atlanta January: `p_rain_day = 0.4301`, so `1-(1-0.4301)**31 = 1.0000`. Every wet
city returns "certain". The monthly pass therefore refuses to price a saturated
window, and refuses entirely when `rules_primary` is absent or names an amount
threshold it cannot model (`monthly_rule_interpretation`). Consequence: monthly
rain contracts need an **amount** model (e.g. total precipitation vs threshold),
and the threshold must come from the contract's rule text. That is the next build,
and it is blocked on rule capture (W1), not on statistics.

**5.2 The first backtest looked perfect and meant nothing.**
With all predictions at 1.000 and all outcomes at 1.00, Brier was `3.8e-07` and
"beats equal odds" by a mile. That is a degenerate model. The backtest now
reports **Brier Skill Score against the training base rate** and flags pairs as
`degenerate` when the outcome never varies or predictions saturate; such pairs are
excluded from the aggregate, and the report says an empty aggregate is the correct
result. Re-run on the same data: 20/20 pairs degenerate, aggregate empty.

Real-data state at 03:50Z: 35 daily rain contracts are live with volume, and the
daily pass correctly refuses all 35 — 33 for missing settlement rules, 2 for an
ambiguous city. Nothing is being bet, and every refusal names its cause in the
signal reason and in the run summary.

## 6. Addendum — the amount model on REAL totals (04:15Z)

Monthly totals per year are now stored (`totals_json`), so the estimator the data
demands actually runs. Real output for `P(monthly total >= 1 inch)`, January and
December, 9 ERA5 years (threshold 25.4 mm, nonparametric exceedance + bootstrap):

| city | Jan | Dec | max observed month |
|---|---|---|---|
| Albuquerque | 0.333 (se 0.160) | 0.111 (se 0.105) | 57.2 mm |
| Atlanta | 1.000 (se 0) | 1.000 (se 0) | 220.1 mm |
| Austin | 0.889 (se 0.106) | 0.778 (se 0.141) | 104.6 mm |
| Boston | 1.000 (se 0) | 1.000 (se 0) | 192.6 mm |
| Columbus | 1.000 (se 0) | 1.000 (se 0) | 127.2 mm |
| Dallas | 1.000 (se 0) | 0.889 (se 0.106) | 149.7 mm |
| Denver | 0.444 (se 0.164) | 0.111 (se 0.105) | 38.9 mm |

These are usable, discriminating probabilities for dry/marginal cities and
correctly saturated for wet ones — the opposite of the any-rain model. They still
cannot trade: the contracts' rule text is not on file yet (W1), so
`EVENT_INTEGRITY`/rule interpretation fails closed, and no weather demo order is
placed.

Data plumbing added so the evidence survives the branch: `weather_calibration`
buckets (POP vs observed, per city) are now exported/imported as JSONL exactly
like the normals, because the 19 MB binary DB is written by several sessions every
few minutes and a collector cannot race it.

## 7. Checkpoint for the next session

State to resume from:

* `data/weather_normals__sh4c8a1f2e.jsonl` — ERA5 climatology (20 rows / 11 cities
  at 04:15Z, growing ~6 cities per 4-hourly collector run; 45 cities needed).
* `data/weather_calibration__sh4c8a1f2e.jsonl` — forecast-vs-observed buckets
  (appears once the collector has ≥20 matched pairs per city/bucket).
* Code: `weather_normals.py` (climatology + amount + POP), `weather_calibration.py`
  (empirical evidence), `category_signals.py` (two estimators, rule routing),
  `weather_backtest.py` (degeneracy-aware scoring), `price_move_report.py`
  (honest move feed).
* Blocked on ONE ingest: `rules_primary` population. Until that lands, every
  weather contract is refused by design and the run summary says why.
* Next three actions: (1) let the collector finish the city list; (2) land a
  canonical ingest so rules exist; (3) re-run the amount model against the real
  contract thresholds and only then evaluate gates on merit.
