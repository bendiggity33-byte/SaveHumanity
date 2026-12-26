# Session log — arena/98297a21-savehumanity (canonical consolidation)

**Branch:** `arena/98297a21-savehumanity` (base `0ebcd06` of `main`)
**Claim:** [Issue #68](https://github.com/bendiggity33-byte/SaveHumanity/issues/68)
**Date:** 2026-12-25 (America/Los_Angeles)

## Mandate this session
Consolidate the canonical `savehumanity/` package into one verified
end-to-end path (research → simulation → 10-gate evaluation → gated Kalshi
**demo** orders → settlement → trade-analysis reports/dashboard), fix what
was broken, and leave a single canonical Actions cycle. Other parallel-agent
trees (`src/`, `sh_*/`, `arena_*/`, `savehumanity_534a81c9/`,
`savehumanity/arena_d6aa/`) were NOT modified.

## Verified findings (with sources)
1. **Kalshi removed the legacy order endpoint.** Official CreateOrder V2 is
   `POST /portfolio/events/orders` (side=`bid|ask`, `count` fixed-point
   string, `price` dollar string in Yes terms, required
   `time_in_force` + `self_trade_prevention_type`); legacy
   `POST /portfolio/orders` (action/side/yes_price-cents) was removed
   June 2026. Sources: [Kalshi API docs — CreateOrder V2](https://docs.kalshi.com/api-reference/orders/create-order-v2),
   corroborated by current SDK/guide references fetched 2026-12-25.
   → Our client would have failed every live order. **Fixed** in
   `savehumanity/kalshi_client.py` (internal action/side API unchanged;
   response normalized to `{"order": {...}}`).
2. **NO-side exits sent the held price as the YES price** (complement bug).
   Fixed in `savehumanity/exits.py`: YES price = `1 − held` for NO sides.
3. **`python -m savehumanity` was broken** (`__main__` imported nonexistent
   `.cli`). Fixed to delegate to `pipeline.main`.
4. **`_live_ingest` returned early on Kalshi auth failure**, skipping
   official sports ingest — contradicting its own docstring and the
   "log and continue" spec. Fixed: failure is logged, ingest continues.
5. **Market ingest `INSERT OR REPLACE` wiped game linkage**
   (`game_id/market_kind/side_team/line` → NULL on every refresh).
   Fixed with `ON CONFLICT(ticker) DO UPDATE` in `kalshi_markets.py`;
   the duplicate lossy ingest in `pipeline.py` now delegates to it.
6. **Committed report snapshots contained real merge-conflict markers**
   (`<<<<<<<`/`=======`/`>>>>>>>` from a bad merge) and the integrity
   test failed on them. Snapshots regenerated clean via the canonical
   pipeline; the test now uses line-anchored marker detection
   (substring `=======` false-positives on table separators).

## Verification performed (this session, all reproducible)
- `python -m pytest tests -q` — **full suite green** (incl. new
  `tests/test_canonical__sh98297a21.py`, 10 tests: V2 body mapping ×4,
  idempotency, NO-exit conversion, live-ingest continuation, linkage
  preservation, entrypoint).
- `python -m savehumanity --mode seed` — 8 signals, **0 bets** (provenance
  gate fails on synthetic seed by design → projections only), ledger chain
  verified (100 entries, ok), reports + dashboard regenerated clean.
- `python -m savehumanity --mode auth-check` — no secrets in sandbox env →
  `authenticated: false` with logged limitation, exit clean (read-only path
  never trades).
- `python -m savehumanity --mode live` — Kalshi auth unavailable here and
  `stats.nba.com` TLS-blocked by sandbox egress allowlist → both logged to
  limitations; pipeline continued on seed fallback, 8 projections, 0 bets.
  **Not** claimed as a live verification — live runs happen in GitHub
  Actions (see canonical workflow).
- Workflow YAML parsed locally (pyyaml): triggers + jobs valid.

## GitHub state checked
- Pages: configured (`https://bendiggity33-byte.github.io/SaveHumanity/`,
  workflow build from `main` `/docs`). Deploys on push to main touching
  `docs/**` via existing `pages.yml`.
- Projects v2: **cannot create** — `createProjectV2` → FORBIDDEN for this
  integration token (same as limitation L4). Coordination stays on
  Issues + `PROJECT_BOARD.md`.
- Secrets: `gh secret list` → 403 for this token (cannot enumerate);
  prior Actions evidence (L5) says demo secrets were present and
  authenticated on another branch. Canonical workflow re-checks read-only
  at the start of every run and logs the result.

## Canonical automation added
`.github/workflows/canonical-cycle__sh98297a21.yml` — tests → read-only
auth check → `*/15` collect | daily `live` | dispatch modes → artifact
commit (shared `savehumanity-write` concurrency group). Activates on
merge to `main` (scheduled workflows run from default branch only).

## Limitations / flagged (detail in LIMITATIONS_AND_FLAGGED_REVIEW.md)
- Sandbox egress allows only github/pypi/npm → no live Kalshi/sports/NWS
  verification possible here; Actions is the live path.
- Demo secrets cannot be verified from this token (403); first canonical
  Actions run is the verification.
- Legacy-bot artifact commits (`[skip ci]`) do not trigger `pages.yml`;
  dashboard redeploy needs a dispatch or a non-bot push to `main/docs`.
- The repo still carries many parallel-agent duplicate trees; this session
  deliberately did not delete other agents' work. Canonical = `savehumanity/`.
