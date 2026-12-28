# Decisions — arena/e2f2e383 (2026-12-28)

The owner delegated the open decisions to the agent ("Make all rec decisions and go"). Each decision below is the recommendation from the earlier status reports. Each lists the evidence and what is enforced in code.

## D1 — Provenance policy (issue #97): official-only for bets; ESPN is projections-only
- **Decision:** Bets require Tier-A official provenance. ESPN (Tier-B) data may be shown only as labelled projections or research, never as a bet input.
- **Enforced in code:** `savehumanity/pipeline.py` sets `provenance_ok` from the official ingest; the ESPN fallback is logged as `Tier-B fallback: provenance gate remains official-only (projections only)` (see `ingestions` row in `data/savehumanity.db`).
- **Consequence:** from GitHub Actions the official NBA endpoints are blocked (stats.nba.com timeouts; cdn.nba.com and official.nba.com return 403), so the pipeline makes 0 bets until a Tier-A source becomes reachable. This is intended.
- **Evidence:** `data/h7e0d2c9a441__source_probe.json`; canonical runs 52010415552 and 52195187184.

## D2 — Sports jurisdiction (issue #110): sports trading stays off from the Actions runner
- **Decision:** No sports orders from GitHub Actions. Weather, crypto, and other permitted categories continue. No circumvention (no runner-region changes, no proxies).
- **Enforced in code:** a geo breaker (PR #142, merged as `27b4e80` on `origin/main`) skips the restricted category after the first 403. **This is not yet on this branch** (`arena/e2f2e383-savehumanity` is based on `e9af9f1`); the integration agent must merge `main` before this decision is in force on this branch.
- **Evidence:** issue #110 comments (2026-12-26 22:33 UTC) report 403 for sports from the Actions runner.

## D3 — Coordination board (GitHub Projects): keep GitHub Issues
- **Decision:** Keep the Issues board (`AGENT_COORDINATION.md`). Do not request the `project` token scope; no token changes are made by agents.
- **Evidence:** `gh api graphql createProjectV2` returned `Resource not accessible by integration` (this session).

## Follow-ups
- Integration agent: merge `origin/main` into this branch so D2's breaker takes effect here. A dry-run merge (2026-12-28) found 40 conflicts, almost all in shared generated outputs (docs/*.html, docs/dashboard_data.json, data/savehumanity.db, file_registry.json, reports/*.md). Those files are integration-owned per AGENT_COORDINATION.md, so this branch did not merge main. Resolve by regenerating outputs from the merged code, not by hand-merging.
- Owner: if a Tier-A source is ever approved for Actions, D1 needs no change; the pipeline will pick it up through the official ingest.
