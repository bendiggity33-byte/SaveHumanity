# SaveHumanity — Supreme Master Research Links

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
| `workflows/research-pipeline.yml` | [link](workflows/research-pipeline.yml) | GitHub Actions: auth check → pipeline → dashboard → Pages |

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

- **REST Trade API:** https://external-api.demo.kalshi.co/trade-api/v2
- **WebSocket API:** `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`
- **Key type:** Ed25519
- **GitHub Actions secrets:** `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`

The workflow runs a **read-only authentication check** first, then the full
pipeline.

## 9. Validation Gates

Ten gates per event; a trade is placed only when **no hard gate fails** and at
least **75%** of gates pass (user brief: "allow up to 75% validation gates passed"):

| Gate | Type | What it checks |
| --- | --- | --- |
| edge | hard | Model edge ≥ 0.05 |
| ev | hard | Expected value/unit ≥ 0.04 |
| estimator_agreement | hard | Two-estimator disagreement ≤ 0.20 |
| liquidity | hard | Two-sided quote, spread ≤ 0.05 (last-trade prints never count) |
| price_band | soft | Market price within 0.10–0.90 |
| uncertainty | soft | Simulation σ within band |
| rest | soft | Rest/schedule factor (sports; defaults to pass when no schedule data — flagged) |
| home | soft | Measured home-court factor |
| sample_size | soft | Enough historical sample |
| confidence | soft | Estimator confidence |

## 10. Central GitHub Project & Parallel-Agent Coordination

Task tracking, ownership and dependencies live in the central GitHub Project
for this repository. Agents claim tasks by recording session ID + file scope
before starting; scopes are non-overlapping; shared outputs (master DB,
dashboard, this index) are updated only by the designated integration agent.

## 11. Flagged for Review

Irregularities and unverified items are published here (not blocking):

- **No live Kalshi order has been placed from the sandbox.** Sandbox egress to
  `demo-api` is blocked and the demo key secrets are not present; trades can only
  go through the GitHub Actions workflow with `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`.
- **Weather standard deviations are assumptions**: 3 °F (NWS forecast error) and
  7 °F (climatology). They must be calibrated against CLINYC history before any
  weather bet is considered. Kalshi settles on The Weather Company's CLINYC reading, not the NWS grid point.
- **Weather quotes are one-sided** (yes bid 0.00 / ask 1.00 on the two captured buckets) while last-trade prints show 0.99 on both. The last print is recorded but never used as an executable price.
- **Sports markets have no independent estimator yet.** Kalshi sports markets are logged as rejections; no sports position can pass estimator agreement.
- **Simulated fixtures are paper only.** The NBA "pairings" are not scheduled games and have no Kalshi market.
- **Player props use a proxy line** (points − 1.5) because no sportsbook or per-game log feed is connected. Parlay prices are therefore not market prices.
- **NFL team statistics page not yet fetched** (listed as `NOT_FETCHED`, non-blocking).
- **Kansas men's schedule** is the 2026-27 season; NCAA football is the 2026 season (in progress 2026-12-25).
- **Injury-report PDFs, official finals/quarter-score feed, persistent WebSocket tracker** are not yet connected (see issues #38, #39).
- **Kalshi event pagination:** KXHIGHNY-26DEC25 was captured for 2 of its buckets with complete fields; the rest is only reachable through the live API in CI.
- **Rename manifest** keeps the latest mapping per run. Older unique-named copies remain on disk as audit history.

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
