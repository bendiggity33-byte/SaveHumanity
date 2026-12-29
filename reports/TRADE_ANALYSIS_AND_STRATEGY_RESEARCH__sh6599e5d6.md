# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi github 4.0 (session arena/6599e5d6)

_Generated 2026-12-29 ~02:50 UTC on branch `arena/6599e5d6-savehumanity` (base `0138910`).
Companion payload: `data/category_leaderboard__sh6599e5d6.json` · leaderboard:
`reports/CATEGORY_LEADERBOARD__sh6599e5d6.md` · read-host probe: `data/readhost_probe__sh6599e5d6.json`._

> **Headline finding (blocking, fixed):** Kalshi's 2026-12-28 read/write host split broke every
> GET in the canonical pipeline (HTTP 410 `read_endpoint_moved` in `pipeline_summary.json` /
> `auth_check_summary.json` at base commit). Reads now route to
> `external-api-read.demo.kalshi.co`, writes stay on `external-api.demo.kalshi.co`, automatically
> in the client (mirrors Kalshi SDK ≥3.42.0). Verified live: read-host exchange status 200
> (trading active), settled `KXNBAGAME` markets return `result`+`settlement_ts`; the trading-host
> GET failed. Docs: https://docs.kalshi.com/getting_started/api_environments

## 1. What changed this session (all on the canonical `savehumanity/` package)

| # | Change | Files | Verification |
|---|---|---|---|
| 1 | **Read/write host routing** (GET→read host, POST/DELETE→trading host, shared host→itself; one-shot 410 fallback for GETs only; mutated lookalike hosts still fail closed with zero transport calls) | `config.py`, `kalshi_client.py`, `kalshi_markets.py` (provenance URL), `settled_history__sh04453c81.py` (GET-only default → read host), `maxexec_c57367ad.py` (probe URL) | New `tests/test_kalshi_read_host_routing__sh6599e5d6.py` (11 tests) + live probe (above) |
| 2 | **Per-series settlement sweeps** — global settled listing is crowded out by 15-min FX (600 stored resolutions, 0 matching any traded ticker); live ingest now also sweeps `PRIORITY_SETTLEMENT_SERIES` (KXNBAGAME/KXNFLGAME/KXNCAAFGAME/KXNCAAMBGAME/KXNCAAWBGAME) | `kalshi_markets.py`, `pipeline.py` | Settled-sample probe: 3 finalized KXNBAGAME markets with results; parser unchanged |
| 3 | **Category models SH-STRAT-007..011** (weather threshold, culture base-rate, elections poll-average, mentions Poisson/NB, numeric lognormal threshold), each with estimators A/B, pre-registered specs frozen **before** any category signal | `category_models.py` (new), `strategies.py` | `tests/test_category_models__sh6599e5d6.py` (18 tests); freeze idempotent, ledger chain OK |
| 4 | **Category gate profiles** — canonical market-profile 10 gates with category evidence; SAMPLE_MC = estimation-sample adequacy (n_eff floor + sampling SE ≤ 0.10, pre-registered `forecast_se_cap`); hard gates PROVENANCE+RISK_LIMITS+EDGE_VS_MARKET+EDGE_EV | `category_models.py: evaluate_category_gates` | Roster/decision tests; no-model ⇒ REJECT test |
| 5 | **Settled-replay backtester + per-category leaderboard + gate-count sweep (k=5..10)** — realized ROI only from verified settlements on file | `category_models.py: settled_replay/gate_sweep_by_category/write_category_reports` | Replay on DB copy (below); counts cross-checked by SQL |
| 6 | **Pipeline `--mode categories`** (paper evaluation, `execution_ready=False`, no orders) + canonical v4 workflow step | `pipeline.py`, `.github/workflows/savehumanity-v4-cycle__sh4b843912.yml` | CLI run on DB copy: completes, reports written, registry updated |
| 7 | **Crowding fixes** — category cycle filters future closes + round-robins categories; `refresh_live_weather` filters future closes (expired rows previously crowded out all live weather) | `category_models.py`, `weather.py` | Copy-DB cycle now sees every live category (below) |

## 2. Data coverage & realized performance (DB snapshot at base commit, replayed 2026-12-29)

| Category | Markets | Ticks | Resolutions | Model signals | Settled W/L | Realized PnL | Realized ROI |
|---|---:|---:|---:|---:|---|---:|---:|
| Sports | 26,203 | 31,903 | 97 | 243 | 1W/1L | −$0.59 | −12.19% (n=2, stake $4.84) |
| Crypto | 3,822 | 3,731 | 46 | 0 | — | — | — |
| Finance | 2,792 | 693 | 0 | 0 | — | — | — |
| Economics | 1,070 | 120 | 0 | 0 | — | — | — |
| Weather | 687 | 655 | 0 | 0 | — | — | — |
| Culture | 336 | 284 | 0 | 0 | — | — | — |
| Commodities | 330 | 342 | 0 | 0 | — | — | — |
| Mentions | 29 | 41 | 0 | 0 | — | — | — |
| Elections/Politics | 47 | 47 | 0 | 0 | — | — | — |
| Other (mostly FX) | 171 | 148 | 454 | 0 | — | — | — |

**Reading this honestly:** realized ROI exists only for Sports and only from the 2 closed demo
trades (17 further trades are executed/resting with no settlement row — the settlements table is
empty and `settle_from_kalshi_resolutions` defaults OFF by frozen-spec policy). Every other
category reports `—`, not 0%. The binding constraint on measuring ROI is **settlement coverage**,
which change #2 addresses in the live cycle (per-series sweeps; first live run after merge is the
test). Market-mid calibration vs settlements could only be scored on n=2 ticks (Other) because
ticks exist for almost none of the settled tickers — labelled NO_MODEL in the payload.

### Gate-count sweep on stored signals (model-implied, NOT realized)
NBA (n=215 signals): k≥5..8 → 19 bets, stake $45.19, model-implied +$41.10 (+90.95%);
k≥9 → 10 bets, +146.36%; k≥10 → 1 bet (unstable). NFL/NCAA-MBB stored signals: 0 qualifying bets
at every k (EV filter binds). Interpretation: with disagreement caps off (disagreement is not
stored per signal — see Flagged #3), gate count alone barely discriminates in the 5–8 range;
the EV floor does the work. Do not promote any config on model-implied numbers.

### Rejected opportunities / binding gates (243 stored signals)
Gate-pass histogram: {4:1, 5:22, 6:83, 7:80, 8:47, 9:9, 10:1}; BETs on file: 19.
Hard-gate failures: PROVENANCE 112, RISK_LIMITS 191 (seed/simulation signals are execution-not-ready
by design). Single-gate "repairs" unlock 0 (hard failures block); the repair path is ingestion
(provenance batches + live auth), not threshold loosening — consistent with prior sessions.

## 3. First category-cycle run (DB copy, 2026-12-29, paper)
Live (future-close) markets evaluated by category: Commodities 82, Culture 81, Economics 81,
Finance 81, Elections/Politics 33, Mentions 21, Crypto 9, Tech/Science 9, Weather 3 → **0 signals,
0 paper bets, 400 no-model rejections counted**. Reasons, per category:
Weather — snapshot's live temperature markets have expired; remaining future weather is monthly
rain/snow (precip titles without the temperature shape `parse_weather_title` models); stored
revisions are seed-only. Culture — 0 same-series verified settlements on file (< 10 floor).
Elections/Mentions/Numeric — no poll/count/spot feeders exist in-repo yet (hook inputs only;
absent input = no model = no guess). This is the correct first-run outcome: the machinery refuses
to invent edges. In Actions, fresh ingest + `refresh_live_weather` each cycle supply weather
inputs; culture accumulates settlements via change #2.

## 4. Correlations & lessons learned
- **Settlement crowding is systemic, not incidental:** the same newest-first crowding hit (a) the
  global settled listing (FX 15M), (b) `refresh_live_weather` (expired rows), (c) the first
  category-cycle query (hourly Finance). All three now filter/sweep explicitly. Any future
  "global listing" consumer should assume crowding until proven otherwise.
- **Model-implied ROI ≫ realized ROI** (NBA +91% model-implied vs −12% realized on the only 2
  closed trades, different samples). Leaderboards that mix the two are how self-deception happens;
  payloads now carry separate labelled fields.
- **Sample-size honesty changes gate outcomes:** with `SE ≤ 0.02` the category SAMPLE_MC gate
  would fail near-constantly (real samples ≠ 10k sims). Frozen instead at SE ≤ 0.10 with binding
  n_eff floors — stated in every category spec, so the choice is auditable and revisable only by
  a new strategy version.

## 5. SUGGESTIONS & IMPROVEMENTS (this session; also appended to SUGGESTIONS_AND_CHANGES.md)
| # | Suggestion | Test | Verdict |
|---|---|---|---|
| S15 | Route GETs to the read host automatically (410 fix) | Mock-transport routing tests + live probe (200 status, settled sample) | **Implemented** |
| S16 | Per-series settled sweeps for priority sports series | Live settled KXNBAGAME sample parsing; first Actions live run pending | **Implemented** (verify `resolutions_recorded` & `resolution_series_fetched` in next live summary) |
| S17 | Category model families 007–011 with A/B estimators + 10-gate profiles | 18 unit tests incl. no-model→REJECT, roster exactness, freeze-before-bet | **Implemented (paper)**; live feeders for polls/counts/spot **queued** |
| S18 | Store estimator disagreement on signals (enables capped gate sweeps) | Schema change + tournament re-run | **Queued** — flagged below |
| S19 | Monthly rain/snow title parser + estimator | Coverage audit: 433 future weather markets, 276 precip-class parses, 0 modeled | **Queued** — needs settlement-source verification first |

## 6. FLAGGED FOR REVIEW (manual / owner decisions; work continues around all of them)
1. **Authenticated read-host check cannot be verified from this sandbox** (no secrets here; bash
   egress to kalshi.com TLS-blocked). Next Actions `auth-check`/`live` run on the merged branch is
   the verification: expect `authenticated: true` with `read_base_url`/`trade_base_url` logged.
2. **Legacy trees** (`src/*`, `savehumanity/arena_d6aa/`, `sh_arena8804f45e/` has own handling)
   still contain trade-host GET patterns. They are non-canonical (canonical = `savehumanity/`);
   consolidation/deletion is an owner action — flagged, not performed unilaterally.
3. ~~Signals table has no disagreement column~~ **RESOLVED (S18, this session):** `signals.disagreement`
   column + migration + backfill (243/243 on copy); all insert sites persist it. Capped sweep:
   NBA k>=5..8 → 8 bets, model-implied +28.01%, mark-to-market −2.32% (vs uncapped +90.95%/19 bets).
   k>=9 → 3 bets, unstable. NFL/NCAA-MBB still 0 bets at every k.
4. ~~Weather monthly rain/snow has no parser/estimator~~ **RESOLVED (S19, this session):** settlement
   sources verified live (rain = NWS CLI station monthly precip strictly > strike; snow = Weather
   Company station snowfall). Parsers, `floor_strike`→`markets.line` capture, month-total feeder
   (archive MTD + 16d forecast; refuses beyond horizon), 49-city coords, direction-aware Gaussian
   estimator (`precip_sigma` = 25% of strike, VERIFY prior). Copy wiring test: 124 monthly revisions,
   62 signals, 0 bets (dead books). Real forecasts land on first Actions categories run.
5. **Poll / mention-count / spot-vol live feeders do not exist yet** — models are hook-driven and
   unit-tested; wiring a polls API / count scraper / spot feed is future work with its own
   provenance spec.
6. **Category demo execution is paper-only** (`--mode categories` never orders). Live placement
   for 007–011 requires an owner decision + pipeline wiring (signals already carry client_order_id
   dedup fields via staking helpers).
7. **≈90 accumulated workflows** — canonical replacement exists (`savehumanity-v4-cycle__sh4b843912.yml`,
   now incl. the categories step); deleting the rest remains an owner action.
8. **Market-calibration scoring is tick-starved** (n=2): settled tickers rarely have pre-close
   ticks stored. The */15 collector on the read host is the fix path; re-measure after a week of ticks.

## 7. Checkpoint — resume here next session
1. Merge branch → Actions: confirm auth-check on read host, then one `live` run; check
   `resolutions_recorded`, `resolution_series_fetched`, `category_cycle` in summaries.
2. Re-run settled replay; watch Sports settled W/L grow beyond n=2 before drawing any ROI conclusion.
3. ~~S18/S19~~ **DONE this session** (see §6 items 3–4 + SUGGESTIONS verdicts). Next: wire poll/count
   feeders (S17 follow-up); re-measure sweep after live read-host ticks accumulate.
4. Freeze discipline: any threshold change to 007–011 ships as a new strategy_id version.


## 8. Addendum — S18/S19 completion record (same session)
- **S18:** `signals.disagreement REAL` (SCHEMA + idempotent ALTER). `db.backfill_signal_disagreement`:
  latest simulation same game at/before signal ts, else AGREEMENT-gate value; never overwrites.
  Copy result: 243/243 signals backfilled. Gate sweep now reads stored values (cap 0.15 live config).
- **S19:** `_SNOW_RE`/`_RAIN_RE` month bounds; `_strike_to_line` (floor_strike → ticker suffix);
  `fetch_openmeteo_month_total` (ERA5 archive MTD + forecast remaining, cm/mm→in; `value=None` when
  month-end beyond horizon); `backfill_precip_thresholds` for pre-S19 rows; estimator uses
  `markets.line` strike for rain. Sigma prior flagged VERIFY (re-estimate from forecast-vs-settlement pairs).
- **Not yet observed (honest gaps):** live Open-Meteo values (sandbox egress blocked — Actions only);
  rain strikes in stored rows until next ingest or `backfill_precip_thresholds` via line (line itself
  fills on next ingest); snow settlement uses Weather Company station data — our Open-Meteo grid is a
  modelling input (tier B), not settlement-grade.
