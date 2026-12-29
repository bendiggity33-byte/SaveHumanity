# Trade Analysis & Strategy Research — session arena/2f20767d (2026-12-29)

**Directive:** "Kalshi github 4.0" — expand to weather, culture, elections,
politics and mentions (plus crypto/economics/finance/commodities/companies/
tech-science), category-specific predictive models, competing validation-gate
strategies (up to 10 gates), ROI measured independently per category, maximum
data collection, freeze-before-test discipline, demo-only.

**Frozen spec:** `strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json`
sha256 `11ebbfd3e1ed0ab7eb6513aa0a6ba1a41cabc97e16a48be1ec2642e7cae6f763`
(verified by the sweep runner before evaluation; abort-on-mismatch).
**Machine payload:** `data/category_sweep__sh2f20767d.json` ·
**Tournament report:** `reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md`

> **No orders were placed in this session.** Sandbox egress cannot reach
> Kalshi (GitHub/PyPI allowlist only — same constraint as prior sessions);
> live verification is via the new Actions workflow on dispatch. Geo-blocked
> categories remain research-only by gate design (see §4).

---

## 1. What the audit found (the actual bottleneck was data, not models)

Canonical DB at base `c2d5826b` (42,845 markets / 4,160 resolutions / 42,462 ticks):

| Category | Stored markets | Resolutions | Resolutions w/ ticks | Model existed? |
|---|---:|---:|---:|---|
| Elections/Politics | **0** | 0 | 0 | No |
| Politics | 47 | 0 | 0 | No |
| Mentions | 37 | 0 | 0 | No |
| Culture | 342 | 0 | 0 | No |
| Weather | 727 | 40 | 0 | Event study only |
| Crypto | 3,867 | 137 | 0 | No |
| Economics | 1,720 | 373 | 0 | No |
| Finance | 2,792 | 0 | 0 | No |
| Commodities | 330 | 0 | 0 | No |

Category probe (2026-12-28, in-repo `data/category_probe/history__sh41d75d7f.jsonl`)
counted **19,959 open Elections markets and 12,325 Entertainment markets live**
while the DB held zero elections rows. Root causes, in order:

1. `ingest_research_markets()` — the function that fetches the weather /
   crypto / finance per-series universes — had **no production caller**.
   Both `_collect` and `_live_ingest` called the global+sports ingest only,
   and the global newest-first listing is crowded out by high-churn series.
2. Resolution sweeps defaulted to the five sports full-game series only
   (anti-crowding protection sports received in sh5b82e809 was never
   extended to non-sports).
3. No category had a predictive model: weather had a forecast-revision
   event study but no threshold probability; politics/mentions/culture had
   neither. Hence even where contracts were stored, no signal layer existed
   to emit (or log) model probabilities at tick time — so a REAL model ROI
   cannot be reconstructed retroactively. That is now the documented gap,
   not a modelling oversight to paper over.
4. **Weather defect:** `refresh_live_weather()` selected
   `ORDER BY close_time ASC LIMIT 240` — the oldest contracts first, all
   already closed and skipped — so it created **zero** live `weather_events`
   in production (DB held only 6 duplicate SEED_SYNTHETIC rows). Fixed this
   session (open contracts first, soonest-closing first, `skipped_closed`
   counter) with a regression test using 300 closed + 1 open contracts.

## 2. What was built

### 2.1 Category predictive models — `savehumanity/category_models.py`
Pure, deterministic, stdlib-only; returns `None` (never a guessed 0.5) when
inputs are missing:

- **Weather:** Normal temperature distribution; σ by lead-time table
  (frozen; Celsius scaled 5/9); above/below/between forms. (The canonical
  `weather.py` path keeps its fixed-σ=3.5 `contract_prob`; the two coexist
  and the difference is documented — lead-time scaling is the new model's
  contribution, to be validated against realised forecast errors, never
  fitted on the evaluation sample.)
- **Crypto/Finance/Commodities/Economics/Companies:** GBM lognormal
  threshold/range probabilities; drift default 0 (random-walk null);
  σ from trailing log-returns when supplied, else frozen per-category
  defaults (BTC-class crypto 0.70, finance 0.20, commodities 0.25, econ 0.10).
- **Mentions/Politics counts:** Poisson ↔ Negative-Binomial (method of
  moments; NB only with ≥8 observations and overdispersion). Covers
  Truth Social posts, presidential actions, executive orders, nominations,
  endorsements, photo days — the exact contract shapes already in the DB.
- **Elections/Politics:** precision-shrunk poll average → win probability
  with frozen poll-noise (1.5pp) + systematic-error (2.5pp) scales (human
  margin denominator uses both candidates); approval-threshold Normal.
- **Culture:** log-linear trend with frozen 0.5 slope shrinkage → lognormal
  predictive; Poisson/NB fallback under 4 observations.
- Calibration helpers: Brier, log-loss, reliability bins, Platt scaling
  (refuses to fit below n=30 — repo standing rule).

### 2.2 Category validation gates — `savehumanity/category_gates.py`
Ten-gate roster per category with stable keys and honest category names
(FORECAST_FRESHNESS / POLL_DIVERSITY / VOLATILITY_KNOWN / RATE_STABILITY…).
Semantics mirror canonical evaluators: NA never passes; complete roster
required; hard sets STRICT / STANDARD / PROV_ONLY / NONE_DIAGNOSTIC frozen
in the spec; k=1..10 sweepable (40 configs/category). **Trade-mode safety
gates (DEMO_ALLOWED, NO_DUPLICATE) are hard regardless of k** — a test
caught the first draft letting a geo-blocked category TRADE at k=5; fixed
before landing. Geo-blocked categories (documented DEMO 403 list) are
`research_only=True, actionable=False` in research mode and fail closed in
trade mode. This module cannot place orders.

### 2.3 Collector expansion — `savehumanity/kalshi_markets.py`, `pipeline.py`, `config.py`
- `discover_category_series()`: paginates public GET `/events`, groups by
  Kalshi's own `category` field (Elections / Politics / Mentions /
  Entertainment / Climate and Weather / Economics / Financials /
  Commodities / Companies / Science and Technology / Crypto), returns the
  live series_tickers. **No ticker is ever guessed** — election series are
  discovered from the listing, the category_probe pattern lifted into the
  collector. Fail-soft for clients without `get_events`.
- Static lists extended only with DB-title-verified series (audit counts in
  code comments): politics (11), mentions (3), culture (5), crypto/finance/
  commodities additions (10). `ingest_research_markets` now wires static +
  discovered (cap 120) in one provenance batch, and **the hourly live leg
  calls it** (the */15 collect leg stays global-only by cadence design;
  ticks are recorded for all live-book markets regardless).
- `RESEARCH_RESOLUTION_SERIES` (sports + weather subset + verified
  non-sports) is the new default settled sweep. Existing test updated from
  equality to superset (sports coverage unchanged).
- `config.py` fifth mapping wave (title-verified): KXTRUMPENDORSEMENTS /
  KXMAMDANIEO / KXTRUMPVH → Politics, KXCOPPERD → Commodities,
  KXNORTHSTARSNOW → Weather, KXISRNLGAME → Soccer. KXQUICKSETTLE stays
  Other (frozen precedent respected). KXNCAAHGAME (4 rows, ambiguous sport)
  deliberately left Other per the tiny-series evidence standard.

### 2.4 Sweep engine + automation — `savehumanity/category_sweep.py`
Read-only DB (`mode=ro`); verifies prereg hash first. REAL tier: coverage
audit, market-price calibration on resolved+ticked contracts (labelled
counterfactual baseline, with near-close/last-tick caveat: 42,462 ticks over
27,184 tickers ≈ 1 tick/ticker, so last-tick prices are often post-convergence),
per-category model-ROI status. SYNTHETIC_STUDY tier: seeded DGPs that
deliberately mismatch the fitted models (§5). New daily Actions workflow
`.github/workflows/category-expansion__sh2f20767d.yml` (auth-first,
read-only, commits text/JSON only — never the DB; shares `savehumanity-write`).

## 3. Results — REAL tier

Market calibration on resolved+ticked (n≥30 only for NBA):

| Category | n | Market Brier | Market log-loss | Buy-YES@last-tick EV |
|---|---:|---:|---:|---:|
| NBA | 46 | 0.1866 | 0.5839 | −0.0221 |
| NFL | 26 | 0.1580 | 0.4819 | +0.0042 |
| NCAA Football | 13 | 0.1831 | 0.5547 | +0.0185 |

All non-sports categories: **model ROI = INSUFFICIENT_DATA** (0 resolved with
ticks; economics has 373 resolutions but zero tick-joined contracts and no
stored model inputs). Nobody should quote a non-sports ROI from this repo
yet — the honest deliverable is the collector + models + gates that make
the next ≥30-settled/category sample measurable.

## 4. Results — SYNTHETIC_STUDY tier (mechanics validation only)

n=400/category, seed 20261229, 400 cells (10 categories × k=1..10 × 4 hard
sets). Best-of-40 per category (winner's-curse maxima — see warning):

| Category | Best config | n | Win% | ROI% | t | MaxDD $ | Model Brier |
|---|---|---:|---:|---:|---:|---:|---:|
| Weather | k=9 STANDARD | 141 | 62.4 | +0.11 | 0.01 | 31.14 | 0.178 |
| Culture | k=1 STANDARD | 271 | 72.7 | +2.69 | 0.31 | 47.65 | 0.137 |
| Elections/Politics | k=1 STANDARD | 301 | 90.7 | **−5.40** | −2.51 | 50.81 | 0.060 |
| Politics | k=10 STRICT | 138 | 55.8 | +19.09 | 1.57 | 20.34 | 0.213 |
| Mentions | k=1 STRICT | 82 | 57.3 | +2.54 | 0.14 | 34.17 | 0.259 |
| Crypto | k=9 STRICT | 39 | 76.9 | +12.62 | 1.01 | 15.26 | 0.212 |
| Economics | k=1 STRICT | 66 | 83.3 | −1.10 | −0.16 | 16.08 | 0.079 |
| Finance | k=1 STRICT | 78 | 84.6 | +8.84 | 1.24 | 25.88 | 0.113 |
| Commodities | k=9 STANDARD | 115 | 76.5 | +7.41 | 1.04 | 16.92 | 0.133 |
| Tech/Science | k=10 STRICT | 82 | 59.8 | +34.12 | 1.66 | 25.11 | 0.257 |

**Strategy comparison & lessons:**

- **Winner's curse:** max |t| among category bests is 2.51; 36/400 cells reach
  |t|≥2 unadjusted (≈5% false-positive expectation under global null;
  Bonferroni needs |t|≳3.8). Positive synthetic ROIs are expected maxima of
  noise. **No configuration is promoted** (spec promotion rule).
- **Gate count k does not drive synthetic ROI:** curve flat k=1..6,
  corr(k, ROI)=+0.01 pooled. Freshness/agreement gates rarely bind on
  synthetic draws; EDGE_EV (STRICT) is the only hard set that changes
  selection (STANDARD≡PROV_ONLY≡NONE here because synthetic candidates
  always supply provenance + within-cap risk). On REAL data the binding
  gates will be LIQUIDITY/PROVENANCE — re-measure there.
- **High win rate ≠ profit:** Elections 90.7% wins yet −5.4% ROI (t=−2.51) —
  cheap-side wins, expensive losses, fees. The poll-shrinkage model under
  per-market systematic error is the DGP's designed failure mode; REAL poll
  inputs must be collected before trusting it.
- **Rejected opportunities (by design):** canonical filters (price ≥$0.10,
  model–market gap ≤0.20, 1-unit tiers, EV>0 tiers) rejected the majority
  of synthetic count candidates with extreme model probabilities — in
  Mentions gen, e.g. model 0.84 vs ask 0.23 is treated as model error, not
  edge (the a0e84508 lesson, enforced mechanically via `trade_pnl`).
- **Correlations:** pooled corr(Brier, ROI)=+0.54 is a category-mix artifact
  (diffuse-probability count categories have both high Brier and more
  quote-noise mispricing in the DGP); not causal, not actionable.
- Weather best config ≈ breakeven (t=0.01) despite the model seeing the true
  forecast mean — because true σ is 1.3× the model table, exactly the
  miscalibration the lead-time σ table must be validated against in REAL
  forecast-error data (now collectable: live revisions will accumulate
  post-fix).

## 5. DGP vs model (synthetic tier — deliberate mismatches)

| Category | DGP (truth) | Fitted model | Mismatch |
|---|---|---|---|
| Weather | actual ~ N(μ, 1.3σ_table); forecast error 0.7σ_true | σ = lead-time table | under-dispersed |
| Crypto/Fin/Econ/Comm | GBM drift +5%/yr, vol 1.15× default | drift 0, default vol | drift+vol miss |
| Mentions/Politics/Tech | Gamma–Poisson NB, wobbled rate | NB/Poisson on trailing hist | regime wobble |
| Elections | per-market systematic poll error N(0,2.5pp) | frozen 1.5/2.5pp scales, 50/50 prior shrink | shrink-to-50 bias |
| Culture | unshrunk log-trend, σ_log 0.30 | slope ×0.5 shrink | trend lag |
| Market quotes (all) | true p + N(0,0.04), spreads 1–6¢ | executable bid/ask | noise harvesting bounded by fees |

## 6. Rejected / deferred work (with reasons)

- **Hard-coding election series tickers** (KXPRES-KXPRESPARTY etc. from web
  search snippets): rejected — unverified against the demo listing; wrong
  names return zero rows silently. Discovery from `/events` is strictly
  safer and self-maintaining.
- **Reconstructing historical non-sports model ROI** from resolutions alone:
  rejected — model inputs (forecasts/spots/counts/polls at tick time) were
  never persisted; any reconstruction would be fabrication. Published as
  INSUFFICIENT_DATA instead.
- **Live category signal emission into the sports pipeline:** deferred —
  needs the discovery collector's first live Actions run + ≥30 settled per
  category before gates can be promoted; wiring unvalidated signals into
  `_process_game` now would contaminate the frozen sports evaluation.
- **Dashboard rebuild:** skipped — `dashboard_data` regeneration is owned by
  the canonical cycle; sweep artifacts are JSON/MD. Recorded in session log.

## 7. Next steps (priority order)

1. Dispatch `category-expansion__sh2f20767d.yml` once; verify
   `discovered_category_series_total` ≥ 1 and Elections markets landing in
   the next canonical live cycle's DB commit.
2. Verify weather `events_created ≥ 1` on the next live cycle (defect fix).
3. Emit category *signals* (model prob + gate eval logged per candidate,
   research-only mode) for Weather/Crypto/Economics first (not geo-blocked);
   Mentions/Elections/Culture stay research-only until the account-region
   owner decision (L18) resolves.
4. Accumulate ≥30 settled/category with stored inputs; re-run this sweep
   (REAL tier replaces synthetic for those cells); only then discuss k/hard-set
   promotion under the frozen promotion rule.
5. Validate weather σ table against realised forecast errors from stored
   revisions (amend via -v2 prereg if miscalibrated — never refit silently).
