# SOURCE VERIFICATION LEDGER

Every claim in this project must name the source it came from and whether that source was
actually fetched and checked in this environment. Nothing is marked verified without a
fetch.

**Status vocabulary**

| Status | Meaning |
|--------|---------|
| `verified` | Fetched in this environment from the URL shown, and the parsed content matched what is used. |
| `declared` | Source is on the official allowlist and is wired into the collectors/workflows, but was **not** fetched here (no egress). |
| `seed` | Synthetic fixture used to exercise the pipeline offline. Never a factual claim. |
| `flagged` | Needs a human check (see "Flagged for Review"). |

## Sources wired into the collectors

| Source | URL | Used for | Status in this environment |
|--------|-----|----------|----------------------------|
| NBA stats | https://stats.nba.com | schedule, standings, traditional/opponent/advanced team stats | `declared` — egress blocked in build sandbox |
| NBA injury report | https://official.nba.com/injury-report | injury status, revision timestamps | `declared` |
| nflverse | https://nflverse.nflverse.com | NFL schedule + team stats | `declared` |
| NFL injuries | https://www.nfl.com/injuries | injury status | `declared` |
| NCAA stats | https://stats.ncaa.org | NCAA football / basketball schedule and stats | `declared` |
| NWS forecast | https://api.weather.gov | weather forecasts | `declared` |
| NOAA | https://www.noaa.gov | weather products, attribution links | `declared` |
| Kalshi demo REST | https://external-api.demo.kalshi.co/trade-api/v2 | markets, orderbook, orders, balance | `declared` — no credentials here; auth check ran in simulated mode |
| Kalshi demo REST (alt) | https://demo-api.kalshi.co/trade-api/v2 | fallback endpoint | `declared` |
| Kalshi demo WS | wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2 | live price ticks | `declared` |

## Live facts verified from GitHub Actions (not from the build sandbox)

| Fact | Evidence |
|------|----------|
| Kalshi **demo** Ed25519 auth succeeds (balance $212.77 at check time) | `data/h5e0c1b8a742__auth_checks.json`, workflow run 51850511539 |
| Signing must cover the **full** path (`/trade-api/v2/...`) — bare-path signing returns 401 `INCORRECT_API_KEY_SIGNATURE` | fixed in `src/h265218fff19__kalshi_client.py`; before/after in the same auth-check history |
| Create-order v1 (`POST /portfolio/orders`) is **410 deprecated**; v2 is `POST /portfolio/events/orders` with `side: bid\|ask`, `count` and `price` as **strings**, `time_in_force`, `self_trade_prevention_type` | `data/h7e0d2c9a441__source_probe.json` → `order_endpoint_probe` / `order_schema_probe` |
| A real demo order can be created and cancelled end to end | `data/h3f7c1d9b248__execution_canary.json` → order `01a2af46-…`, `reduced_by: 1.00` |
| Demo series exist for NBA, NFL, NCAA football, NCAA men's and women's basketball | `data/h2b8d4f6a013__live_slate.json` → `series_checked` (64/68/50/74/62 open markets) |
| Live slate joined 12 priced games; 4 cleared ≥8/10 gates | `data/h9b3c1a7e50d__run_summary.json`, `data/h34ffd845025__gate_evaluations.json` |
| `stats.nba.com` and `stats.ncaa.org` are **blocked** from runners (timeouts / HTTP 403); `official.nba.com` returns 403 | `data/h7e0d2c9a441__source_probe.json` |
| ESPN scoreboard, standings, injuries and single-day scoreboards return 200; ESPN **date-range** scoreboards return HTTP 400 | same probe file (`espn_nba_window`, `espn_nfl_window`) |
| NWS `api.weather.gov` points + gridpoint forecast return 200 | same probe file |
| NFL nflverse schedule CSV returns 200 | same probe file |

Consequence: the live path is **Kalshi demo + ESPN + NWS**, and the previously
documented `stats.nba.com` path stays wired but is marked unreachable rather than
silently replaced.

## What *was* verified in the build sandbox

| Check | Method | Result |
|-------|--------|--------|
| Python 3.11 toolchain | `python3 --version` | verified |
| `cryptography`, `requests`, `pytest` import | `pip install` + import | verified |
| Unit test suite | `python -m pytest -q` | verified — 23 tests pass |
| End-to-end pipeline | `scripts/h7d6de3ea1a5__run_pipeline.py` | verified — runs, writes reports + dashboard |
| Ledger integrity | `verify_chain` on the trade ledger | verified — chain intact |
| Dashboard build | `docs/index.html` generated and non-empty, contains required sections | verified |
| Kalshi demo reachability | verified from Actions (auth + order + cancel) | `verified` |
| Official sports endpoints | blocked from the build sandbox; verified reachability recorded from Actions | `verified` (ESPN/NWS/nflverse) |

## Seed and replay data (not factual)

- `data/hea1409a23d8__schedule_seed.json` — labelled seed slate.
- `data/ha0b8734ddb0__team_stats_seed.json` — **synthetic fixtures** for team and player inputs.
- `data/h70aa3a98392__results_feed.json` — `BT-*` rows are a labelled replay set.
- `data/h476fe101c42__market_snapshots.json` — labelled simulated price paths.
- `data/h3eb52d7d352__arena_coordinates.json` — public venue coordinates; flagged for re-verification.

Any number derived from these rows is an offline demonstration of the machinery, not a
claim about the real world. Live numbers appear only from the scheduled workflows, which
write the same files with real provenance stamps.

## Rule going forward

The pipeline enforces this mechanically: a payload whose provenance source is not on the
official allowlist fails the `data_freshness_provenance` gate, and no live trade can be
placed on it. Only the replay harness may waive that single gate, and the waiver is
printed on the record.
