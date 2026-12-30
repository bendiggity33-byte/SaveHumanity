# LIMITATIONS LOG & FLAGGED-FOR-REVIEW

- Generated: 2026-12-30T16:10:35.744513+00:00

Anything unverified is listed here, never silently dropped. Items do not block the dashboard/report publication; they block *trading claims* until resolved.

## Limitations of connected tools / environment
- Kalshi fee EV uses the published ~0.07·C·P·(1−P) formula APPROXIMATELY (live schedule rounds to cents) — verify before trusting sub-cent edges.
- GitHub Actions cron is best-effort (delays/drops); '24/7 tracking' via Actions is poll-per-run checkpointing ticks to disk, not a persistent WebSocket. A persistent host gives true streaming.
- ESPN public API is Tier B provenance (reputable, not league-official); official league stats should progressively replace it. Every fetch records its tier.
- NBA injury-report PDFs: URL rotates (NBA_INJURY_PDF_URL), text extraction is heuristic without a PDF parser, and revision_time falls back to retrieval time until PDF-internal timestamps are parsed. G07 blocks blind betting on stale injury data.
- Arena coordinates are approximate public-address geocodes (verified=FALSE rows in data/arena_coords.csv); travel distances are estimates to be verified per arena.
- GitHub Projects board could not be provisioned from the build sandbox (gh build lacks `project`, token lacked secrets scope — HTTP 403 observed); GitHub Issues + docs/LIMITATIONS_AND_REVIEW_LOG.md coordination table is the fallback of record.
- Unique (<sha256-16>__name>) filenames apply to all content artifacts; tool-required entry-point names (index.html, workflow YAML, __init__.py) stay stable but are UID-registered in data/<uid>__FILE_REGISTRY.json.
- Live Estimator-B shooting splits default to a documented approximation when official splits are unavailable (flagged per-projection); football drive profile is derived from points/game.
- Kalshi demo order placement is runner-jurisdiction dependent: GitHub runners geolocated in Washington receive HTTP 403 (Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports...) while other runners fill identical orders (verified live 2026-12-25: 3 SENT, then a WA-runner run fully blocked). Logged as JURISDICTION_BLOCKED_LOGGED; no retry is attempted.
- KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in this environment — read-only auth check skipped; public demo markets still collected. Set repo secrets (see README) to enable authenticated checks/orders.
- NBA official injury PDF unavailable: NBA_INJURY_PDF_URL not configured; official injury PDF URL rotates daily and must be set by the refresh workflow.. Injuries surface will show the retrieval banner with this failure rather than stale/guessed statuses (gate G07 -> NA/FAIL).
- NBA props: no rosters fetched (scoreboard had no NBA teams) — prop sims skipped this run.

## Flagged for manual review
- Arena coordinates table (data/arena_coords.csv) uses approximate public-address geocodes — verify each arena before using travel gates for real stakes.
- Kalshi fee estimate uses the documented ~0.07·C·P·(1−P) formula APPROXIMATELY; verify against the live fee schedule (rounding to cents) before trusting penny EV.
- GitHub Actions cron is best-effort (delays/drops, minimum intervals) — '24/7' live tracking via Actions is poll-per-run, not a persistent socket; see limitations report.
- ESPN public API is Tier B (reputable but not league-official); official standings/stats PDFs should replace it where the league publishes them.
