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
| **Pipeline Summary** | `reports/PIPELINE_SUMMARY__*.json` | Machine-readable run summary + ledger integrity |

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
| Pre-registration | `data/db/prereg_full_game_sim.json` | Frozen signal/thresholds/universe/settlement rule |

## 7. Provenance (verified sources)

All data is retrieved from official publishers and verified. Provenance is
recorded in `src/sources.py` and embedded in every collected record.

- **NBA** — Basketball-Reference.com (2025-26 standings, per-game player stats)
- **NFL** — Pro-Football-Reference.com (2026 standings)
- **NCAA football / basketball** — Sports-Reference.com (team schedules/results)
- **Kalshi markets** — Kalshi demo REST API (`external-api.demo.kalshi.co`)

## 8. Kalshi Demo API

- **REST Trade API:** https://external-api.demo.kalshi.co/trade-api/v2
- **WebSocket API:** `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`
- **Key type:** Ed25519
- **GitHub Actions secrets:** `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`

The workflow runs a **read-only authentication check** first, then the full
pipeline.

## 9. Validation Gates

Ten gates per event; a trade is placed only when **no hard gate fails** and at
least **60%** of gates pass:

| Gate | Type | What it checks |
| --- | --- | --- |
| edge | hard | Model edge ≥ 0.05 |
| ev | hard | Expected value/unit ≥ 0.04 |
| estimator_agreement | hard | Two-estimator disagreement ≤ 0.20 |
| liquidity | soft | Orderbook spread |
| price_band | soft | Market price within 0.10–0.90 |
| uncertainty | soft | Simulation σ within band |
| rest | soft | Rest/schedule factor |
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

- NCAA generic stats index pages returned fetch errors; NCAA snapshots use
  team-specific schedule pages (see report §9 Limitations).
- No official injury-report source is connected; injury counts default to 0.
- Kalshi event dumps exceed single-response size; snapshots are depth-limited.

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

_Last updated: 2026-12-25. This document is kept current as new resources are added._
