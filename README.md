# SaveHumanity — Supreme Master Research Links

> **Master index of every resource:** [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md)

**GITHUB RESEARCH, SIMULATION & ANALYSIS PROJECT** — a self-improving research
and trading system built on the Kalshi **demo** account. NBA, NFL, NCAA college
football, and NCAA college basketball, plus Kalshi weather, culture, crypto,
elections, politics, tech/science, economics, commodities, finance and company
markets.

> ⚠️ **Demo account only.** No real-money trades are ever placed. The Kalshi
> client is bound to the demo base URL and trading is opt-in.

This document is the master index. Every repository, source file, research
document, database, dashboard, workflow and project resource created for this
project is linked below and kept updated.

---

## 1. Project Repositories

| Resource | Link | Purpose |
| --- | --- | --- |
| **SaveHumanity (this repo)** | https://github.com/bendiggity33-byte/SaveHumanity | Central repository: source, data, reports, dashboard, workflows |

All project documents, source files, databases and research are stored in this
organized repository structure. See §3 for the file tree.

---

## 2. Core Source Code

| File | Link | Purpose |
| --- | --- | --- |
| `src/kalshi_client.py` | [link](src/kalshi_client.py) | Kalshi demo REST + WebSocket client, Ed25519 request signing |
| `src/fetch_transport.py` | [link](src/fetch_transport.py) | Cached data transport + markdown table parser |
| `src/sources.py` | [link](src/sources.py) | Canonical data-source URLs + provenance |
| `src/collectors.py` | [link](src/collectors.py) | Parses verified sources into structured records |
| `src/estimators.py` | [link](src/estimators.py) | Two independent estimators; disagreement is the headline signal |
| `src/simulator.py` | [link](src/simulator.py) | Full-game Monte-Carlo simulation + parlay pricing with measured ρ |
| `src/gates.py` | [link](src/gates.py) | Ten validation gates per event + decision engine |
| `src/strategy.py` | [link](src/strategy.py) | Strategy engine: snapshots → simulation → gates → decision |
| `src/executor.py` | [link](src/executor.py) | Seal picks, place demo orders, duplicate prevention |
| `src/ledger.py` | [link](src/ledger.py) | Tamper-evident hash-chained ledger + SQLite analytics store |
| `src/reporting.py` | [link](src/reporting.py) | TRADE ANALYSIS & STRATEGY RESEARCH report generator |
| `src/dashboard.py` | [link](src/dashboard.py) | HTML dashboard (projection vs bet surfaces) |
| `src/pipeline.py` | [link](src/pipeline.py) | End-to-end autonomous pipeline orchestrator |
| `src/unique_names.py` | [link](src/unique_names.py) | Content-addressed, Windows-safe unique file identifiers |

## 3. Tools & Workflows

| Resource | Link | Purpose |
| --- | --- | --- |
| `tools/seed_cache.py` | [link](tools/seed_cache.py) | Installs verified raw fetches into the content cache |
| `tools/rename_unique.py` | [link](tools/rename_unique.py) | Renames deliverable files to unique content-addressed names |
| `.github/workflows/research-pipeline.yml` | [link](.github/workflows/research-pipeline.yml) | GitHub Actions: auth check → pipeline → dashboard → Pages |

## 4. Research Documents & Reports

Deliverable files carry content-addressed unique names (see
`data/rename_manifest.json`). The canonical reports:

| Report | Location | Purpose |
| --- | --- | --- |
| **TRADE ANALYSIS & STRATEGY RESEARCH** | `reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__*.md` | Every trade, entry/exit reasoning, rejections, ROI, correlations, weather investigation, questions, suggestions, limitations |
| **WEATHER MARKET INVESTIGATION** | `reports/WEATHER_MARKET_INVESTIGATION__*.md` | Kalshi KXHIGHNY (NYC daily high) buckets vs NWS forecast and NOAA climatology: per-side reasoning, data-quality findings, forecast-revision status, limitations, questions |
| **Pipeline Summary** | `reports/PIPELINE_SUMMARY__*.json` | Machine-readable run summary: freshness gate, weather summary, ledger integrity |

## 5. Dashboard

| Resource | Location | Purpose |
| --- | --- | --- |
| **Dashboard** | `dashboard/index.html` | Projection (safe to publish) vs bet (gated) surfaces, ranked trades, event-type performance, price-vs-time, price jumps |

Published via GitHub Pages when the workflow runs on `main`.

## 6. Data & Databases

| Resource | Location | Purpose |
| --- | --- | --- |
| Verified raw sources | `data/raw/` | Snapshots of official stats/schedule/Kalshi data (unique-named) |
| Content cache | `data/cache/` | Deterministic, reproducible source cache |
| Tamper-evident ledger | `data/db/ledger.jsonl` | Hash-chained pick log (publish-before-bet) |
| Analytics DB | `data/db/savehumanity.db` | SQLite store: trades, price points, jumps, events |
| Pre-registration (sports) | `data/db/prereg_full_game_sim.json` | Frozen signal/thresholds/universe/settlement rule |
| Pre-registration (weather v2) | `data/db/prereg_weather_kxhighny_v2.json` | Two-estimator weather strategy, frozen before any bet (v1 kept at `prereg_weather_kxhighny.json`, superseded, no bets) |
| Weather observation log | `data/weather/observations.jsonl` | Append-only, hash-chained NWS forecast snapshots and Kalshi bucket quotes (forecast-revision and price-time source) |
| Weather raw snapshots | `data/raw/kalshi_kxhighny_26dec25.json`, `data/raw/nws_okx_34_45_forecast.json`, `data/raw/noaa_central_park_dec_max_normals.json` | Transcribed verified snapshots; kept at fixed names because code reads them by path |

## 7. Provenance (verified sources)

All data is retrieved from official publishers and verified. Provenance is
recorded in `src/sources.py` and embedded in every collected record.

- **NBA (CURRENT, 2026-27)** — Basketball-Reference.com `NBA_2027` standings and per-game stats (retrieved 2026-12-25)
- **NBA (prior, 2025-26)** — Basketball-Reference.com `NBA_2026`; context only, never used as current
- **NFL** — Pro-Football-Reference.com 2026 standings (2026 season is in progress on 2026-12-25)
- **NCAA men's basketball (CURRENT, 2026-27)** — Sports-Reference.com Kansas `2027-schedule`
- **NCAA football** — Sports-Reference.com Georgia 2026 schedule
- **Weather** — NWS `api.weather.gov` OKX 34,45 forecast; NOAA/NWS Central Park 1991-2020 daily max normals (`DailyMaxTNormals.pdf`)
- **Kalshi markets** — Kalshi demo REST API (`external-api.demo.kalshi.co`), KXHIGHNY series

The **freshness gate** (`src/freshness.py`) checks every source's season label and
retrieval age on each run. Any STALE/MISSING source locks the bet surface.

## 8. Kalshi Demo API

- **REST trading (POST/PUT/DELETE):** https://external-api.demo.kalshi.co/trade-api/v2
- **REST reads (GET):** https://external-api-read.demo.kalshi.co/trade-api/v2 (official servers list; the client routes GET here)
- **WebSocket API:** `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`
- **Key type:** Ed25519
- **GitHub Actions secrets:** `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`
- **Order endpoints (verified v8, 2026-12-28):** create `POST /portfolio/events/orders` with `side` = `bid` (buy YES / sell NO) or `ask` (buy NO / sell YES), price in YES terms as a dollar string, count as a string, `time_in_force`, `self_trade_prevention_type`, `client_order_id` (1–64 chars). Cancel `DELETE /portfolio/events/orders/{order_id}`. Sources: https://docs.kalshi.com/getting_started/quick_start_create_order.md , https://docs.kalshi.com/getting_started/order_direction.md , https://docs.kalshi.com/getting_started/order_errors.md , servers list in https://docs.kalshi.com/openapi.yaml
- **Legacy `POST /portfolio/orders` is not used.** The canonical code on `main` records it as removed.

The workflow runs a **read-only authentication check** first, then the full
pipeline.

## 9. Validation Gates

Ten gates per event; a trade is placed only when **no hard gate fails** and at
least **75%** of gates pass (user brief: "allow up to 75% validation gates passed"):

| Gate | Type | What it checks | Missing data |
| --- | --- | --- | --- |
| edge | hard | Model edge ≥ 0.05 | fails |
| ev | hard | Expected value/unit ≥ 0.04 | fails |
| estimator_agreement | hard | Two-estimator disagreement ≤ 0.20 | fails |
| liquidity | hard | Two-sided quote, spread ≤ 0.05 (last-trade prints never count) | fails |
| price_band | soft | Market price within 0.10–0.90 | fails |
| uncertainty | soft | Probability-scale σ ≤ 0.18 (not margin points) | fails |
| rest | soft | Rest/schedule factor from the official schedule | fails |
| luck_zscore | soft | Team luck \|z\| ≤ 2.0 (noise band; refuses teams outside it) | fails |
| sample_size | soft | Historical sample ≥ 30 | fails |
| time_value | soft | Resolution horizon ≥ 60 s (24/7 horizon) | fails |

v3 change (2026-12-25): `home` (home advantage now enters the model as a
measured parameter) and `confidence` (duplicates estimator agreement) were
replaced by `luck_zscore` and `time_value`. Before v3, `rest`, `home`, `uncertainty`,
`luck_zscore`, and `time_value` defaulted to *pass* on missing data. They now fail.
Weather uses its own ten-gate kit (`weather_gate_kit`) with `forecast_fresh`.

**Flagged:** the home-advantage constants in `src/estimators.py` (0.60 NBA, etc.) are
hard-coded placeholders, not measured home-win rates. They are not yet pinned to data.

## 10. Central GitHub Project & Parallel-Agent Coordination

Task tracking, ownership and dependencies live in the central GitHub Project
for this repository. Agents claim tasks by recording session ID + file scope
before starting; scopes are non-overlapping; shared outputs (master DB,
dashboard, this index) are updated only by the designated integration agent.

## 11. Flagged for Review

Irregularities and unverified items. They do not block completion. Each has the evidence used.

**Weather, 2026-12-25 (KXHIGHNY-26DEC25)**
- **Official high was 55 °F, not 54 °F and not the forecast 41 °F.** The NWS daily climate report for Central Park (issued 2026-12-26 06:47Z, product 34b3ef77) reads a maximum of 55 °F at 12:00 AM LST. Source: https://api.weather.gov/products/34b3ef77-fd9f-4a18-8a5e-38b6b11422a4 (saved verbatim in `data/raw/nws_cli_clinyc_2026-12-25.json`). Our earlier 54 °F came from the KNYC observations feed, which has no record at 05:00Z (the first hour of the local day), so it was incomplete.
- **Estimator A used the wrong number.** It used "41 °F" from a daytime period whose endTime (18:00 local) is corroborated by the current feed, but whose startTime (17:00) was not re-verified. That period is not the day's high. The Dec 25 daytime period is no longer in the NWS feed, so no forecast estimator can be formed for that day. The pipeline now records `NO_NWS_DAYTIME_FORECAST` and decides nothing.
- **Earlier settlement guess was wrong.** The v3 README said B53.5 (53–54 °F) would settle YES. Kalshi has since finalized KXHIGHNY-26DEC25: **B55.5 (55–56 °F) settled YES**, and all five other buckets settled NO (settlement_ts 2026-12-26T13:26:12Z). Source: https://external-api.demo.kalshi.co/trade-api/v2/events/KXHIGHNY-26DEC25?with_nested_markets=true (saved in `data/raw/kalshi_kxhighny_26dec25_settled.json`). The settlement source is The Weather Company CLINYC, and the NWS CLI value (55 °F) falls inside the winning bucket. No position was held, so no P&L arises.
- **The quoted book is inconsistent.** T51 and B51.5 both show YES ask 0.99 and NO bid 0.01. Those are mutually exclusive outcomes, and the NO sides are quoted at 1.00. The last-trade prints (0.99) look stale. This is a data-quality flag, not a trading signal.
- **Bucket list complete.** All six KXHIGHNY-26DEC25 markets were read from the finalized event: T51, B51.5, B53.5, B55.5, B57.5, T58.
- **Sigma values are assumptions**: 3 °F for the forecast and 7 °F for climatology. They are not calibrated against CLINYC history.
- **The NOAA normal (42 °F)** is a 1991–2020 mean, not a same-day forecast.

**Weather, Dec 26 (KXHIGHNY-26DEC26)**
- **The floor is 46 F.** KNYC read 7.8 C (46 F) at 19:51Z and 20:51Z. The NWS afternoon forecast was 45 F. Source: `data/raw/knyc_observations_2026-12-26.json` (from the NWS observations API). The feed has no 09:51Z reading, and nothing after 20:51Z was read.
- **Settled.** Kalshi finalized KXHIGHNY-26DEC26 at `settlement_ts` 2026-12-27T13:26:02Z. **B46.5 (46–47 °F) settled YES**; the other five buckets settled NO. Source: `data/raw/kalshi_kxhighny_26dec26_settled__3ET4G77GK6TTKD8AY12N0GNK72.json` (fields read from the event response, chunks 0–2 of 3). The Weather Company CLINYC is the settlement source; the KNYC feed read 46 °F through 20:51Z, its last reading. The floor rule matched the outcome. This is one event, judged after the fact.
- **Quotes were stale.** Every Dec 26 market shows `updated_time` 2026-12-25T11:06:36Z, about 37 hours before the 21:51Z fetch. The API does not say whether the book is live. Source: `data/raw/kalshi_kxhighny_26dec26_quotes.json`.
- **Two bucket NO outcomes were logically certain given the floor, and both proved correct at settlement.** T44 (<44) and B44.5 (44–45) settled NO. Their NO asks were 0.90 and 0.84 in the stale snapshot. Both were REJECTED (stale quote, no authenticated executor, no pre-registration) and logged to `data/weather/decisions.jsonl`, with the settled outcome recorded as `weather_event_settled`. Nothing was sent to Kalshi, so no P&L arises.
- **Settlement caveat.** Kalshi settles on The Weather Company CLINYC, not the KNYC ASOS feed. The Dec 25 settlement (55 F) matched the NWS CLI, which supports the two agreeing. A 1 F difference at the floor is not excluded.
- **Rule derived after the observations.** The floor rule was written after the Dec 26 readings were read, so it is not out-of-sample for Dec 26. It needs a pre-registration frozen before its first bet. No pre-registration file has been frozen for it (a post-hoc freeze would misrepresent it as prospective, so it was not written).

**Timestamps and provenance (2026-12-25)**
- **NWS retrieval time.** Earlier notes put the NWS fetch at 22:52Z. Its server `generatedAt` is 2026-12-25T23:30:41Z (saved value). A later fetch returned `generatedAt` 2026-12-26T21:22:17Z, which matches the sandbox clock. The 22:52Z note is treated as wrong; it is not checked against a second source.
- **Kalshi self-stamp superseded.** The earlier 22:54Z self-stamp and the yes_ask 1.00 values in the Kalshi file are superseded. The current file holds live values with `retrieved_utc` 23:31:17Z, an upper bound from the clock, not a server time.
- **NOAA 22:58Z stamp is unflagged.** The NOAA normals stamp was written by hand and has not been verified against the source document's own date.
- **Dec 25 NWS stub is unverified.** The "Christmas Day" period (17:00–18:00 local, 41 °F) is kept under `expired_periods_NOT_IN_CURRENT_FEED`. Its startTime is not confirmed, and the endTimes of periods 1–13 were assigned by hand.
- **Official NWS CLI for Dec 25 is read** (55 °F max, consistent with the Kalshi winner; see above). The CLI is an independent NWS value, not the settlement source.
- **Clock conflicts with the task date (2026-12-25).** The sandbox clock and the server data now read later than 2026-12-26 (sandbox 2026-12-28T00:32Z at the v7 check; NWS generatedAt 2026-12-26T21:22:17Z; Kalshi KXHIGHNY-26DEC25 settled 2026-12-26T13:26Z; KXHIGHNY-26DEC26 settled 2026-12-27T13:26Z). The task date is 2026-12-25. Both cannot be true. The repo follows the server timestamps for data and flags the task-date mismatch here. If the server clock is right, the Dec 25 event is settled, and the Dec 26 event is the live weather market.
- **KNYC observations: 05:00Z hour is missing from the feed.** The feed starts at 05:11Z for the local day. A 04:00–06:00Z query returns only 04:15Z and 04:35Z (Dec 24 local, 60 °F) and 05:11Z onward. The CLI reports 55 °F at 12:00 AM LST (05:00Z), which the feed does not return. Treat the feed as incomplete for the first local hour.

**Kalshi auth (v4)**
- **Signing was corrected to the documented spec (docs.kalshi.com, API keys).** Headers are `KALSHI-ACCESS-KEY`, `KALSHI-ACCESS-SIGNATURE`, `KALSHI-ACCESS-TIMESTAMP`. The signed text is the timestamp in ms plus the method plus the path with no query string. The key loader accepts PEM, base64 PEM, base64 DER, or a raw 32-byte Ed25519 seed. Before this fix, every signed call would have returned 401.
- **Verified offline only.** `tests/test_kalshi_auth.py` signs real requests and verifies them with the matching public key. No authenticated call to the demo API has succeeded from this sandbox, because egress to Kalshi is blocked. The unauthenticated `GET /exchange/status` reports `trading_active: true` on the demo host.
- **Order path verified against the quick start, not the reference page.** `POST /portfolio/events/orders` is confirmed by https://docs.kalshi.com/getting_started/quick_start_create_order.md (v8). The create-order-v2 reference page did not load, so the full request schema, the `ask`-side price rule and the `count` format are still unverified against the reference. No order has been sent from this branch.
- **Auth check** now calls `GET /portfolio/balance` (documented). The earlier `/users/me` and `/portfolio/status` calls have been removed.

**Sports and general**
- **No live Kalshi order has been placed from the sandbox.** Sandbox egress to Kalshi is blocked (TLS EOF) and the demo key secrets cannot be read (`gh secret list` returns 403). Orders can only come from the GitHub Actions workflow (`.github/workflows/research-pipeline.yml`) with `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`.
- **Workflow path was wrong until this session.** The workflow lived at `workflows/`, which GitHub does not run. It now lives at `.github/workflows/`. Nothing in the workflow had run before the move.
- **Home-advantage constants are not measured.** The NBA 0.60 and other values in `src/estimators.py` and `src/strategy.py` are placeholders, not pinned to measured home-win rates.
- **Home gate dropped from the kit (scope decision, not reviewed).** The brief asks for measured home-court advantage. v3 removed the `home` gate from the sports kit, because the input is a placeholder. The brief is therefore only partly met until home advantage is measured and the gate is restored.
- **Real-market prior still uses the market mid as a placeholder.** `src/pipeline.py` logs these markets as rejections with edge 0, so nothing is traded off the market's own price. The independent, market-anchored prior is not built. `rho` is 0 for real-market parlay pricing, so the measured-rho parlay requirement is also unmet.
- **Full KXHIGHNY bucket lists enumerated** for Dec 25 and Dec 26 (six markets each). Both events are finalized. No position was taken in either.
- **Local tamper-evident ledger file is missing from this checkout.** `data/db/ledger.jsonl` is gitignored (regenerated each run, per `.gitignore`), and this checkout has no copy. Earlier notes cite 64 records. Those records cannot be verified here, so the published-hash claim for the ledger is unverified until the file is regenerated or restored from a published artifact. The weather decision log (`data/weather/decisions.jsonl`) is tracked and verifies (3 records).
- **Kansas and NBA per-game coverage is partial.** Only the top 20 rows of each per-game table were read. Other rows are a limitation, not a claim.
- **Coordination board on #25 verified by readback.** Our CLAIM (2026-12-25T22:51:02Z) and STATUS comments for b19b175, c8d172d and 32555c6 are visible on the issue. Other sessions also hold claims on #25, and their scopes are not touched.
- **Market-anchored prior is inert.** `src/prior.py` fits the closing-line blend weight by out-of-sample log-loss, but there are 0 settled out-of-sample pairs (minimum 100). Real Kalshi sports markets therefore have no measured blend weight and no independent estimator, so they are logged as rejections.
- **Simulated fixtures are paper only.** The NBA "pairings" are not scheduled games and have no Kalshi market.
- **Player props use a proxy line** (points − 1.5), because no book line or per-game log feed is connected. Parlay prices are not market prices.
- **Ledger count is cumulative.** `ledger_integrity.records` counts every record across all runs, not per run (8, then 16, then 64 as runs were appended). Rejections repeat on each run; only `filled` rows are orders.
- **The ledger is not published.** `data/db/ledger.jsonl` and `savehumanity.db` are git-ignored runtime state. The hash-chained weather observation log is tracked.
- **Kalshi WebSocket is not connected** (wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2 is listed, not verified). Issue #39.
- **GitHub Pages is not verified live.** Enabling Pages is an owner action (#33).
- **NFL team statistics page not fetched** (`NOT_FETCHED`, non-blocking).
- **Injury-report PDFs and the official finals/quarter-score feed** are not connected (issues #38, #39; T-22/T-23).
- **Rename manifest**: each run leaves a new hash-named copy of each generated report. Only the newest copy of each family is kept in `reports/`.

## 13. Changelog (session 80986f65, 2026-12-25)

- **Current season switched** from NBA 2025-26 to 2026-27 (`NBA_2027` standings and per-game stats) and NCAA Kansas to 2026-27. Prior seasons are kept as context.
- **Freshness + provenance gate** added (`src/freshness.py`) and wired into the pipeline. Trading requires PASS.
- **Gate threshold** changed to 75% (was 60%). Liquidity gate fixed: it used to pass only at zero spread.
- **Parser fixes:** NBA standings seed markers stripped (`Boston Celtics(1)`); Sports-Reference CBB schedule opponent/home-away columns corrected (the opponent was the conference).
- **Circular prior removed:** markets were priced with `prior = market mid`, so the model had zero edge by construction. Those markets are now logged as rejections.
- **Synthetic fixtures no longer sealed as trades:** the 0.55 "market line" was invented and is now paper-only.
- **Non-deterministic seed fixed:** `hash()` changed between processes; a SHA-256 seed is used.
- **Weather module** (`src/weather.py`): two independent normal estimators (NWS forecast, NOAA climatology), disagreement-gated, hash-chained observation log, pre-registration v2, and the investigation report.
- **Dashboard:** freshness banner with per-source retrieval times, weather section, and a Flagged-for-Review list.
- **Rename tool:** path-keyed snapshots excluded; manifest now merges history.
- **Tests:** 34 passing (`python -m unittest discover -s tests`).

### v3 (same session, later)
- **Workflow moved** from `workflows/` to `.github/workflows/`, where GitHub reads it.
- **Weather:** Dec 25 has no daytime forecast in the current NWS feed. The pipeline no longer crashes. It records `NO_NWS_DAYTIME_FORECAST` and decides nothing. Added an observed-max diagnostic (KNYC, 54 °F), which is not a trading input.
- **Gates:** `rest`, `home`, `uncertainty`, `luck_zscore`, and `time_value` now **fail** on missing data (they previously passed). The z-score band is 2.0 (the code had a half-scale bug). Uncertainty is on a probability scale, not margin points. The sports kit is `edge, ev, estimator_agreement, liquidity, price_band, uncertainty, rest, luck_zscore, sample_size, time_value`. Fabricated `sample_n=30`, `home=0.60`, and `rest=1.0` defaults were removed.
- **Prior:** `src/prior.py` fits the market-anchored blend weight by out-of-sample log-loss. It needs ≥100 settled pairs and returns `None` until then.
- **Pre-registration** is write-once. The rewrite that changed `frozen_at` on each run is fixed.
- **Master links:** `SUPREME_MASTER_RESEARCH_LINKS.md`, generated by `tools/build_master_links.py`. `tools/verify_links.py` checks the GitHub links.
- **Raw data:** `kalshi_kxhighny_26dec25.json` and `nws_okx_34_45_forecast.json` were re-transcribed from the 2026-12-25 fetches. Their timestamps are now server-side or upper-bound, not self-set. New `knyc_observations_2026-12-25.json` (official NWS observations).
- **Tests:** 45 passing (`python -m unittest discover -s tests`).

### v4 (same session, later still)
- **Kalshi auth corrected** against the documented spec: header names, query-free signed path, PEM and Ed25519/RSA key loading. The auth check and the ping now use documented endpoints. `tests/test_kalshi_auth.py` added.
- **Gates:** the sports kit is the 10-gate set above. The `home` and `confidence` gates are not present. The weather kit is also 10 gates.
- **Links:** `SUPREME_MASTER_RESEARCH_LINKS.md` regenerated. `tools/verify_links.py` reports 0 failures for GitHub links (66 at the time of the check, 67 after the new test file was added).
- **Tests:** 53 passing.

### v5 (2026-12-26 server time)
- **Weather settled.** Kalshi KXHIGHNY-26DEC25 is finalized: B55.5 YES, five other buckets NO. The NWS CLI (55 °F) agrees. The earlier B53.5 guess and the 54 °F "observed max" are both corrected in section 11.
- **Code:** `src/weather.py` `settlement_check()` reads the finalized event and the CLI, checks the winning bucket matches the CLI value, and adds section "0a" to the report. Test: `tests/test_settlement.py`.
- **Tests:** 57 passing.

### v6 (2026-12-26 server time, later)
- **Dec 26 weather checked.** KXHIGHNY-26DEC26 is open. KNYC reached 46 F by 19:51Z, above the NWS afternoon forecast of 45 F. Because the daily maximum can only rise, the 44-45 and <44 buckets settle NO if the reading holds. The two NO candidates are logged as REJECTED: the quotes are about 35 h old, the sandbox has no authenticated executor, and no pre-registration covers the rule.
- **Code:** `src/weather_nowcast.py` (floor logic, decision log, report) and `tests/test_weather_nowcast.py`. Decisions go to `data/weather/decisions.jsonl`, which is hash-chained.
- **Sections added:** 14 (Limitations summary), 15 (Suggestions and open questions), 16 (Trade ranking, currently empty).
- **Tests:** 63 passing.

### v7 (2026-12-28 server time, later still)
- **Dec 26 weather settled and checked.** KXHIGHNY-26DEC26 finalized: B46.5 YES, the other five NO (settlement_ts 2026-12-27T13:26:02Z). Raw: `data/raw/kalshi_kxhighny_26dec26_settled__3ET4G77GK6TTKD8AY12N0GNK72.json`. The first draft of that raw file was corrected after an audit. Its values had come from earlier snapshots, and the KNYC claims for hours after 20:51Z were removed. The file now holds only fields read from the event response.
- **Settlement check and outcome record.** `src/weather_nowcast.py` gained `check_settlement()` and `record_outcome()`. The outcome is written once to `data/weather/decisions.jsonl` (hash-chained, duplicate-guarded). Both certain-NO candidates were correct. Nothing was traded.
- **Pre-registration not frozen.** The post-hoc floor rule was not frozen as a pre-registration. It must be pre-registered before its first bet.
- **Tests:** 65 passing (`tests/test_weather_nowcast.py` gained 3 settlement tests). `tools/verify_links.py`: 77 GitHub links, 0 failures.
- **Environment:** `cryptography` and `pyyaml` were reinstalled in this sandbox; the auth tests need `cryptography`.
- **Hash-suffix rename is incomplete (flagged).** The Dec 26 settled raw file is now `kalshi_kxhighny_26dec26_settled__3ET4G77GK6TTKD8AY12N0GNK72.json`. Nine raw files, the two weather JSONL logs, and the pre-registration files still lack suffixes: `data/raw/kalshi_kxhighny_26dec25.json`, `kalshi_kxhighny_26dec25_settled.json`, `kalshi_kxhighny_26dec26_quotes.json`, `knyc_observations_2026-12-25.json`, `knyc_observations_2026-12-26.json`, `noaa_central_park_dec_max_normals.json`, `nws_cli_clinyc_2026-12-25.json`, `nws_okx_34_45_forecast.json`, `nws_okx_34_45_forecast_2026-12-26.json`; `data/weather/decisions.jsonl` and `observations.jsonl`; and `data/db/prereg_*.json`. Code and hash-chained records reference them by path, so renaming them needs coordinated updates (and, for pre-registrations, a note that the hash changes). Not done in v7.

### v8 (2026-12-28 server time, later still)
- **Order API corrected to the official path.** `src/kalshi_client.py` placed orders with the legacy `POST /portfolio/orders` (`action`/`side`/`yes_price`/`type`) and cancelled with `POST /portfolio/orders/cancel`. Both are replaced: `build_order_body()` is a pure, offline builder for `POST /portfolio/events/orders` (bid/ask book sides, YES-terms dollar price, validated before any request), and `cancel_order` uses `DELETE /portfolio/events/orders/{order_id}`. `place_market_order` and `place_limit_order` now raise instead of sending an unpriced order.
- **Executor fixed.** `src/executor.py` called the removed market-order helper. It now uses `place_order` with the published pick hash (first 64 chars) as the `client_order_id`, so retries are idempotent. Order sending is still gated by `allow_trading`, which defaults off. No order was placed.
- **GET routing.** Per the official servers list, GET requests now go to `external-api-read.demo.kalshi.co`; POST/DELETE stay on the trading host. Not yet exercised from Actions.
- **Tests:** 70 passing (`tests/test_kalshi_orders.py` adds 6 offline tests for body mapping, validation and host routing).
- **Coordination:** the canonical order path on `main` (`savehumanity/kalshi_client.py`) already uses the v2 endpoint. The unrecorded resting order from run 52013461482 (issue #182) is not this branch's concern and was not touched. No live dispatch was performed.

### v9 (2026-12-28 server time, later still still)
- **KXHIGHNY-26DEC27 close snapshot.** The event is closed (close 2026-12-28T04:59Z) and not yet settled. Raw: `data/raw/kalshi_kxhighny_26dec27_close_snapshot__37TNXVNDNC5YTJCG34G50HXNQG.json` (last prints, volume and open interest; yes bid/ask 0.00/1.00 on every bucket, so no two-sided book). Source: https://external-api.demo.kalshi.co/trade-api/v2/events/KXHIGHNY-26DEC27?with_nested_markets=true
- **KNYC Dec 27 observations.** 26 readings from 05:51Z Dec 27 to 04:51Z Dec 28, read from all 8 chunks. Raw: `data/raw/knyc_observations_2026-12-27__5VXTCXM72VX21VPAX1AW2Y3KD4.json`. Observed maximum through the last reading: 7.8 °C = 46 °F, first reached at 16:51Z. The 05:00–05:50Z window is missing from the feed.
- **Study report.** `reports/WEATHER_KXHIGHNY_26DEC27_CLOSE_STUDY__3SN7J002F1SX42QF3CMQF04D56.md`: close prices vs. the floor rule, with volume caveats. It makes no mispricing claim. Thin-volume last prints (T53 2.36 contracts; B50.5 49.25) may be stale.
- **Clock.** Kalshi `updated_time` for KXHIGHNY-26DEC27 is 2026-12-28T04:59Z, later than the sandbox clock (about 00:40Z when read). The conflict with the 2026-12-25 task date remains open.
- **No orders, no ledger writes.** Nothing was traded or added to the canonical ledger from this branch.

## 12. How to Run

```bash
python -m venv .venv && . .venv/bin/activate
pip install cryptography requests
python tools/seed_cache.py        # install verified data cache
python -m src.pipeline            # run end-to-end (seals picks, no live trades)
python -m src.pipeline --trade    # place Kalshi demo orders (needs secrets)
python -m src.dashboard           # build the dashboard
python tools/rename_unique.py     # rename deliverables to unique ids
```

---

_Last updated: 2026-12-25 (session 80986f65). This document is kept current as new resources are added._

## 14. Limitations (summary)

Full list with evidence is in section 11. The main limits for review:
- No order has been placed. The sandbox has no Kalshi secrets and no authenticated path, and the GitHub Actions workflow is not registered for this branch.
- Quotes in the repo are snapshots, not live prices. Several are about 35 hours old.
- The weather estimators use assumed spreads (sd 3 F and 7 F). They are not calibrated.
- The home-advantage constants, the market-anchored prior (needs 100 settled pairs), and player props (proxy lines) are not measured.
- The sandbox clock (2026-12-26) conflicts with the task date (2026-12-25).

## 15. Suggestions and Open Questions

Suggestions (none implemented unless marked):
1. **Get authenticated demo access working** before anything else. Without it, the system can record prices but cannot test the strategy against fills. The fix is to register the workflow on `main` or use a branch that GitHub already registers, then run the read-only check.
2. **Refresh quotes at each run and reject any quote older than the limit.** `src/weather_nowcast.py` already does this check, but the upstream snapshots must be re-fetched first.
3. **Pre-register the floor rule before the next bet.** Write it into `data/db/` with its hash, thresholds, and settlement source, then trade only events after the freeze.
4. **Calibrate the forecast spread** against CLINYC history before using estimator sigmas.
5. **Add the 09:51Z-style gap check** to the observation pipeline, so missing hours are flagged rather than silently skipped.

Open questions that would most improve decisions:
- How often do quotes update intraday on the demo book, and does the one-sided book (for example, B46.5 yes_ask 1.00) ever clear at a fair price?
- Does The Weather Company CLINYC match the KNYC ASOS daily maximum on every day, or only most days? Ten or more matched days are needed before a floor rule can rely on it.
- For weather buckets, how much of the price move comes from a forecast revision versus an observed reading?
- Does a 1-unit sizing rule beat a flat one over the first 30 settled weather events?

## 16. Trade Ranking

No orders have been placed, so there are no trades to rank.

| Rank | Trade | Event type | ROI | Status |
|---|---|---|---|---|
| - | none | - | - | No authenticated execution path yet |

Event-type ranking: none. See section 14 for why.
