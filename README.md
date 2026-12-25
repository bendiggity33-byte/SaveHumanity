# SaveHumanity — self-improving research & demo-trading system

An end-to-end, autonomous research pipeline that **simulates → gates → sizes →
executes on the Kalshi *demo* exchange → settles → analyses → improves**, and
publishes the result as reports plus a dashboard.

**Demo account only. No real-money order is ever placed.**

## What it does

1. **Refresh** official schedule, standings, team stats and injuries, and record
   provenance + freshness for each source (a failed fetch is logged, never
   silently substituted).
2. **Simulate** every market twice, with two independent estimators:
   pace-and-efficiency expected margin, and a score-distribution Monte Carlo.
   The **disagreement between them is the headline confidence signal**; the
   blend (weighted by measured out-of-sample log-loss) sits underneath.
   Home-court advantage is **pinned** to the measured home-win rate.
3. **Gate** each event with up to **ten validation gates**, each carrying its
   own reason and evidence. A trade is allowed at **≥ 75 % of gates** (8 of 10).
4. **Size** each position with a **1-unit confidence value-betting system**
   standardised to the simulation (a typical passing edge is exactly 1 unit;
   1 unit = $100 of demo bankroll; capped at 3 units; book capped at 10).
5. **Execute** on the Kalshi demo exchange (Ed25519-signed REST): a read-only
   auth check runs first, client order IDs are deterministic (no duplicates),
   and every pick is hashed into a tamper-evident ledger **before** the order.
6. **Track** price as a function of time, 24/7, and flag every move ≥ $0.10 with
   a news *search* link, not an asserted cause.
7. **Settle** only from finals; unverified finals are stamped and flagged.
8. **Analyse** and **publish**: Trade Analysis & Strategy Research report
   (the primary surface), price×time report, rankings, questions to improve,
   suggestions, limitations, and Flagged for Review.
9. **Improve**: strategies are scored on ROI/Brier with a 95 % interval,
   low performers are proposed for retirement, and implemented changes are
   logged in [docs/CHANGES.md](docs/CHANGES.md).

## Coverage

- Sports: NBA, NFL, NCAA football, NCAA men's and women's basketball
  (full-game markets and player props; props feed the 9-of-last-10 parlay
  builder).
- Kalshi categories wired into the registry: weather, culture, crypto,
  elections, politics, tech & science, mentions, economics, commodities,
  finance, companies, perps, invest.

## Quick start

```bash
python3 -m tools.make_fixtures           # offline synthetic slate (labelled)
python3 -m savehumanity.pipeline         # full run → reports/, dashboard/
python3 -m pytest tests -q               # test suite
```

With demo credentials present (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` PEM) and
egress to `external-api.demo.kalshi.co`, the same command performs the
read-only auth check and then places gated demo orders.

## Layout

```
savehumanity/     core package (client, simulation, gates, ledger, tracking,
                  analysis, dashboard, pipeline, naming, links, config)
tools/            fixture generator, link verifier, auth check
tests/            unit + integration tests
data/             fixtures (labelled), pre-registrations, ledger, logs, archives
reports/          generated reports (hash-named, Windows-safe)
dashboard/        static dashboard (GitHub Pages entry point)
docs/             METHODOLOGY, LIMITATIONS, CHANGES
.github/workflows demo auth check, scheduled pipeline, Pages deployment
```

## Read this before trusting a number

- [docs/METHODOLOGY.md](docs/METHODOLOGY.md) — the pre-specified test of the
  full-game-simulation hypothesis, gate definitions, sizing maths.
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md) — what this runner could not reach
  (Kalshi demo, official stats, injuries, weather), and which numbers are
  therefore synthetic.
- [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md) — every
  resource, every link, and the coordination board for parallel agents.

## Status (honest)

The build sandbox has no egress to the exchange, so the system was developed
against a labelled synthetic slate. **GitHub Actions has egress and has now
verified the real integration:**

| Verified live | Result |
|---|---|
| Read-only demo authentication | `GET /portfolio/balance` → 200 (signed path fixed to include `/trade-api/v2`) |
| Order placement (V2) | `POST /portfolio/events/orders` → 201 + `order_id` on a real NBA demo market |
| Order cancellation | `DELETE /portfolio/events/orders/{id}?market_ticker=…` → ok |
| Exchange-shard funding | transfer between shards accepted (amounts in centicents) |
| Official injury feed | NBA injury PDF fetched, statuses parsed, archived and diffed |

**No strategy position has been placed, and the reason is recorded, not hidden:**
the demo venue returns **zero quoted markets** (4,795–7,615 open markets, none
with a bid, ask or last price), so the price-based gates (edge, spread,
liquidity) cannot pass. The system refuses to trade rather than invent a price.
See [docs/LIMITATIONS.md](docs/LIMITATIONS.md) §10 for the full evidence chain.

Team statistics, schedule and standings inputs remain the labelled synthetic
fixture slate; parsing the official pages is the top open proposal (S-09).
