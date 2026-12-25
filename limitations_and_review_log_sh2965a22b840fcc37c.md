# Limitations & Flagged-for-Review Log (manual review)

> Rule: nothing is marked verified without an official-source check + link.
> Items here do NOT block completion; review and request changes after reading.

## Connector / environment limitations (with attempted resolution)
| # | Limitation | Evidence | Resolution attempted / status |
|---|---|---|---|
| L1 | This sandbox's egress allows only github/npm/pypi: Kalshi demo + ESPN + Open-Meteo + NBA.com are unreachable here (TLS EOF). | Cycle log 2026-12-25: all live fetches failed, fixture fallback engaged. | System runs these fetches in GitHub Actions (full internet). Locally it degrades to a labelled SYNTHETIC fixture that can never pass freshness gate G1. |
| L2 | No `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` secrets exist in this environment (and secret listing returned 403 for the sandbox token). | `--auth-check-only` → BLOCKED exit 2. | `kalshi-auth-check.yml` performs the read-only check in CI once the owner adds the two demo secrets. No trade is claimed until that passes in CI. |
| L3 | Scheduled workflows (cron) only run from the default branch. | Workflows are on `arena/37e08203-savehumanity`. | Merge the branch PR to `main`; the 15-min cycle + daily settle then activate automatically. |
| L4 | GitHub Pages source may require a one-time Settings enablement. | `daily-settle-and-pages.yml` uses configure-pages/upload/deploy actions. | If Pages is off, the workflow's configure step enables the Actions source on most repos; dashboard also committed at `docs/index.html` for manual Pages-from-branch fallback. |
| L5 | `gh project` subcommand unavailable in this sandbox's gh build; Projects API scope unverified. | `gh project list` → unknown command. | Coordination uses GitHub Issues + `project_board_and_agent_coordination_*.md` as the board of record; retry Project creation from a current gh / web UI and link it in SUPREME MASTER RESEARCH LINKS. |
| L6 | Player-prop game logs: no committed collector file yet (`data/player_game_logs.json`). | Props lane logs "screen not run" instead of fabricating a parlay. | 9-of-10 screen + rho pricing are implemented and unit-tested; populate the JSON from official logs in CI to activate daily parlays. |
| L7 | Kalshi WebSocket collector is a minimal stdlib RFC6455 client (no reconnect/backoff yet). | `core_kalshi_client.ws_collect_price`. | REST tick polling every 15 min is the primary 24/7 store; WS is an optional capture mode (`--ws-collect`). Add reconnect loop after first CI runs. |
| L8 | Kalshi order body uses `count_fp` (current API). Signature path excludes query string per Kalshi docs. | `core_kalshi_client.place_order`. | Both MUST be confirmed by the CI auth-check + first demo order; if the demo API rejects `count_fp`, fall back to `count`. Flagged, not assumed. |
| L9 | Arena coordinates are metro-centre approximations (2dp), suitable for relative travel fatigue only. | `arena_coordinates` module provenance note. | Replace with exact venue geocodes from official team sites when extending coverage (NCAA breadth especially). |
| L10 | Weather lane maps cities by title keyword to a 10-city table; unmapped tickers are research-only this cycle. | Engine `run_weather_lane`. | Extend CITY_COORDS from contract metadata; Kalshi weather series metadata review queued. |
| L11 | Estimator B blend weight is a 0.50 prior until ≥20 settlements exist (gate G9 = na). | Estimator output `weight_basis`. | Automatic once settlements accrue in CI; until then disagreement is the honest headline. |

## Flagged for Review
- F1: Confirm demo-account key type is Ed25519 PKCS#8 PEM (cookie-cutter Kalshi demo keys are). Pure-Python signer verified vs RFC 8032.
- F2: Confirm Pages URL after first deploy; add it to SUPREME MASTER RESEARCH LINKS.
- F3: Decide whether `KALSHI_TRADING_ENABLED=1` in the 15-min cycle is desired, or gate placement to `--dry-run` until auth-check passes green once.
- F4: NCAA arena-coordinate coverage is partial (NBA/NFL metros only); travel_miles returns None (→ G6 partial) for unmapped teams by design.
