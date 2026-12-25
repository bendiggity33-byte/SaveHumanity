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

## What *was* verified in this environment

| Check | Method | Result |
|-------|--------|--------|
| Python 3.11 toolchain | `python3 --version` | verified |
| `cryptography`, `requests`, `pytest` import | `pip install` + import | verified |
| Unit test suite | `python -m pytest -q` | verified — 23 tests pass |
| End-to-end pipeline | `scripts/h7d6de3ea1a5__run_pipeline.py` | verified — runs, writes reports + dashboard |
| Ledger integrity | `verify_chain` on the trade ledger | verified — chain intact |
| Dashboard build | `docs/index.html` generated and non-empty, contains required sections | verified |
| Kalshi demo reachability | not attempted without credentials (demo-only policy, no keys here) | `declared`, logged as limitation |
| Official sports endpoints | not reachable from build sandbox | logged as limitation, seed fallback labelled |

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
