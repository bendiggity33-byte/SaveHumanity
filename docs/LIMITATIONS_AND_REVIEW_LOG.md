# Limitations & Review Log (manual-review section)

This document is the durable home for tool limitations, coordination rules,
and the change/suggestion log. The per-run generated version is
`reports/<uid>__LIMITATIONS_AND_FLAGGED_FOR_REVIEW.md`; this file is the
human-maintained source that pipeline runs append context to.

## Known limitations (verified 2026-12-25)

1. **No Kalshi credentials in the build sandbox.** `KALSHI_KEY_ID` /
   `KALSHI_PRIVATE_KEY` were not present in the environment where this system
   was built, so no authenticated demo call or real demo order could be
   executed in-session. Mitigations shipped: public (unauthenticated) demo
   market collection works; the read-only auth-check workflow is the first
   run in Actions; orders remain dry-run until secrets + `KALSHI_DEMO_LIVE=1`.
   *Action for reviewer:* add repo secrets, run the auth-check workflow.
1b. **Demo ORDER placement enabled in workflow (2026-12-25, per project
   directive).** Read-only auth VERIFIED (`AUTHENTICATED`). The daily-slate
   workflow now defaults `KALSHI_DEMO_LIVE=1` (repo variable can override to
   0 to force dry-run; the build token could not set variables — 403). Code
   caps still apply: demo hosts only, ≤2 units/event, ≤10 units/run-day,
   deterministic `client_order_id` dedupe across runs, never retried. See
   issue #37. Push-triggered runs on this branch therefore place real
   DEMO orders for gate-passing opportunities (deduped).
2. **Sandbox network allowlist.** In the build environment, direct `curl` to
   Kalshi/ESPN was blocked (only package registries + GitHub reachable from
   bash). The Kalshi demo public API *was* verified reachable via the fetch
   tool (live markets returned, 2026-12-25T21:06Z). GitHub Actions runners
   have open egress, so scheduled workflows collect directly.
3. **GitHub token scopes.** `gh secret list` returned 403 and this `gh`
   build lacks the `project` command, so secrets could not be inspected nor
   a Projects board provisioned from the sandbox. Coordination fallback:
   GitHub Issues + the table below. *Action:* provision the Project board
   (org/repo Projects enabled, verified via API) and mirror statuses.
4. **GitHub Actions cron is best-effort.** "24/7 live tracking" via Actions
   is poll-per-run (delays/drops, ~5 min minimum granularity, runs can be
   cancelled under load). True streaming needs a persistent host; the REST
   tracker is written to checkpoint ticks to disk so either host works.
   WebSocket collection requires the optional `websockets` package and a
   long-lived process — REST polling is the shipped baseline.
5. **Fee formula is approximate.** EV uses ≈0.07·C·P·(1−P) (published
   schedule rounds up to cents). Verify against the live fee schedule
   before trusting sub-cent EV.
6. **ESPN ≠ official.** ESPN's public API is Tier B. League-official stats
   (NBA/NCAA PDFs & feeds) should progressively replace it; provenance tier
   is recorded per fetch so the swap is auditable.
7. **NBA injury PDF parsing is heuristic.** URLs rotate daily
   (`NBA_INJURY_PDF_URL` must be set by the refresh workflow); text
   extraction is best-effort without a PDF library; status diffs must be
   eyeballed against the PDF before betting (G07).
8. **Arena coordinates are approximate** public-address geocodes
   (`verified=FALSE` in the CSV). Travel distances are therefore estimates.
9. **Unique filenames vs tool-required names.** Content artifacts use
   `<sha256-16>__<name>`; code entry-points that GitHub/Pages/Python require
   under fixed names (`index.html`, workflow YAML, `__init__.py`,
   `requirements.txt`) keep stable names but are covered by the UID registry
   (`data/<uid>__FILE_REGISTRY.json`). `savehumanity/unique_names.py` can
   rename any file on demand.
10. **Sample data is synthetic.** `--mode sample` exists to prove mechanics;
    every output is labelled. Do not quote fixture numbers as market facts.
11. **Live estimator inputs** (team season lines from official stats) are
    wired defensively: when a source field is missing the projection is
    marked unavailable and gates go NA — never fabricated.

## Parallel-agent coordination

- Check this file + GitHub Issues before claiming work. Claim = comment with
  **session ID + file scope + start time**. Never edit another agent's
  claimed scope; log a request instead.
- Shared outputs (ledger, results feed, master links, dashboard JSON) are
  updated only by the integration run (the pipeline) after individual tasks
  checkpoint. Stale claims (>60 min, no progress) may be taken over with a
  handoff note here.
- Branch per task family; commit early/often; record sources + verification
  for anything marked done. Unverified items go to *Flagged for Review*,
  they never block publication.

| Task | Status | Owner (session) | Files | Depends on |
|---|---|---|---|---|
| Core engines (models/gates/ledger/client) | done | arena/534a81c9 | savehumanity/* | — |
| Dashboard (projection vs bet split) | done | arena/534a81c9 | docs/index.html | pipeline JSON |
| GitHub Actions schedules | done (pending secrets) | arena/534a81c9 | .github/workflows/* | repo secrets |
| Live official-stats ingestion (Tier A pages) | needs review | unclaimed | savehumanity/collectors.py | NBA/NCAA PDF URLs |
| WebSocket streaming tracker | needs review | unclaimed | savehumanity/tracking.py | persistent host |
| Project board provisioning | needs review | unclaimed | (GitHub UI/API) | token with project scope |

## Change & suggestion log

- v1.0.0 (2026-12-25): initial end-to-end system. See the generated
  TRADE_ANALYSIS report §9 for per-run suggestions with evidence.
- 2026-12-30 (arena/66fe8bc8): Priority programme landed — confirmed-fill
  accounting (`order_lifecycle`, settlement/exits fill-gated), single
  authoritative ROI system (`reports/AUTHORITATIVE_ROI.md`), shared
  workflow write-lock + DB checkpoints, deterministic per-game seeds.
  Full suite 1,986 tests green. Details, verified numbers, unresolved
  issues and next-session checkpoint:
  `docs/PRIORITY_PROGRAMME_2026-12-30_arena66fe8bc8.md`.
