# sh_030118ca — Limitations & manual-review log

**Session:** arena-030118ca-savehumanity · **Date:** 2026-12-25 (UTC)
**Design:** Every limitation is timestamped. Unverified items are in this log, not silently dropped.

## L-01 — Sandbox egress to Kalshi demo API blocked
- **Observed:** direct HTTP probe returns `<urlopen error TLS/SSL connection has been closed (EOF)>`.
- **Consequence:** local signed-auth verification is impossible from the sandbox.
- **Resolution path:** the GitHub Actions workflow `sh_030118ca_read_only_auth_check.yml` runs the read-only probe (public exchange status + signed balance read ONLY if secrets are present). This is the intended "first run".
- **Status:** open (pending first Actions run).

## L-02 — `gh secret list` = 403
- **Observed:** `gh secret list` returns `HTTP 403: Resource not accessible by integration`.
- **Consequence:** this session cannot confirm whether `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` exist in Actions. The workflow is built to report that output safely ("NOT_CONFIGURED") without printing values.
- **Status:** open (owner/maintainer must confirm secrets exist and re-run the workflow).

## L-03 — GitHub Projects not available via `gh` (2.23)
- **Observed:** `gh project list` fails: unknown command. GraphQL `repository.projects` is deprecated; Projects v2 returned no projects for this user.
- **Resolution path:** Issues used as the coordination board (issues #1–#8) — consistent with the "Issues used as board" dependency note in parallel claims #2/#3/#5.

## L-04 — Shared outputs are owned by other sessions
- **Observed:** Issues #2 (arena-8804f45e), #3 (arena-681a0b3d) and #5 (arena-0ce80721, integration) claim `savehumanity/`, `data/`, `reports/`, `docs/`, `tests/`, `dashboard/`, `.github/workflows/`, `SUPREME_MASTER_RESEARCH_LINKS.md`, `README.md` on branches other than mine.
- **Resolution:** this session produces `sh_030118ca/` artifacts only; master links integration requested via the integration agent.
- **Status:** open (integration request pending).

## L-05 — Illustrative default parameters (not verified official stats)
- **Observed:** full-game simulation uses illustrative TeamSeason defaults (points_for, σ, home_court_points) — no official current-season NBA/NFL/NCAA data feed is available in this sandbox.
- **Consequence:** no trades on illustrative parameters must be treated as real performance.
- **Resolution:** official data must be ingested from official sources (per claims) before any numeric outcome is published.
- **Status:** open.

## L-06 — The 75% gate semantics ambiguity
- **Observed:** the prompt says "Allow up to 75% validation gates passed to place trade". Reading A (implemented): ≥75% gates must pass. Reading B (rejected): ≤75% must pass.
- **Status:** flagged for manual review; design locked at Reading A per the locked design intent ("validation gates that select only the best performing signals").

## L-07 — WebSocket tracking/market-price-as-function-of-time
- **Observed:** the WebSocket read client (`wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`) is not implemented in this session — REST-only read-only probe is implemented.
- **Status:** open; needed for live price-time tracking.

## L-08 — Weather settlement rulebooks
- **Observed:** Kalshi daily-high temperature series settles on The Weather Company (Aug 2026); precipitation/snowfall on NWS; revisions after expiration never count; NCEI corrections don't count. Rulebook text differs; verify current rules before any weather bet.
- **Status:** flagged for review (verified sources cited in `docs/weather_markets_investigation__da20b9939e370228.md`).

## Manual review checklist
- [ ] `gh secret list` returns 200 after this workflow is enabled (operator confirm step).
- [ ] GitHub Actions first read-only auth check passes (workflow run, sanitized evidence only).
- [ ] Frozen preregistration approved by owner before first real demo trade.
- [ ] Settlement feed: official finals → settlement chain → hash verified.
