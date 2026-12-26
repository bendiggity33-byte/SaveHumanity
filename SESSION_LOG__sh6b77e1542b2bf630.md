# Session log — arena/7833df27-savehumanity (2026-12-26)

Claim: issue #37 (read-only `kalshi-auth-check`); session-scoped checkpoint files, branch-local,
no shared outputs modified at generation time (except the mandatory `file_registry.json` regeneration
required for the branch's own CI, since the integrity test requires the registry to match the tree).
Base: 9be0c00850207f7b30ea1a4808463ef12cb3d26d.

## Done
- Ran the full offline seed pipeline from a clean checkout state (`python -m savehumanity.pipeline --mode seed`),
  then **reverted every shared output** it regenerated (`data/savehumanity.db`, `reports/`, `docs/`,
  `file_registry.json`, snapshots) — the shared-output owner (integration agent), and not this session,
  owns those files. The pipeline verified end-to-end and restored code health.
- Verified the committed DB directly: 177 signals (12 BET / 165 REJECT), 1,770 gate rows,
  10 trades (1 closed / 9 resting), 596-entry hash-chain ledger (verify: **OK**), 11 preregistrations,
  4,231 logged price moves (all ≥ $0.10 by definition), 21 jumps with news-link attach, 74 limitations,
  12 weather revisions, 34 live `kalshi_demo` market ingests (4466 markets per 20-page scan, truncated=True).
- Computed gate pass rates on all 177 signals: AGREEMENT 66.7%, CONCENTRATION 100%, EDGE_EV 29.9%,
  EDGE_VS_MARKET 75.3%, EVENT_INTEGRITY 100%, FRESHNESS 90.4%, INJURY_RISK 100%, LIQUIDITY 46.9%,
  LUCK_BAND 100%, PROVENANCE 50.3%, RISK_LIMITS 23.7%, SAMPLE_MC 100%.
- Cross-checked the **1-unit confidence staking** ladder: every BET signal is staked at the Low tier
  (0.25 units; 1 unit = $10.00 at a $1,000 bankroll). No Medium/High tiers. Kelly cross-check values
  recorded in trade entry reasons (range 0.08–0.25 of a unit).
- First action: dispatched the **read-only** `kalshi-auth-check` workflow (`kalshi-auth-check.yml`,
  `contents: read`) on this branch — run id **52011734729**, job conclusion **success**, step conclusion **success**.
  No orders placed by this session (and none possible from the sandbox: egress to Kalshi is blocked,
  verified via `curl`/SSL failure). The job-log download is also blocked by egress (`EOF` on the
  results-receiver host), so the exact balance payload is stated as "passed, unverified" rather than
  invented. Recorded in issue #37.
- Added a session-scoped, hash-named checkpoint pack under `sessions/arena-7833df27-savehumanity/`
  (`checkpoint_generator.py` + content-addressed MD/JSON). All hashed files are Windows-safe
  (ASCII, `[0-9a-f]` prefix, ≤100-char stems, no reserved names).
- Regenerated `file_registry.json` (+3 files, 0 collisions) to satisfy the integrity test CI enforces;
  registry is a shared tracked file, but without it the branch's own CI fails by design.

## Not done / blocked
- No live orders placed, no live trade analysis beyond the committed DB (by design: sandbox egress blocked;
  orders only via the Actions runner, which needs secrets).
- `deploy_dashboard__sh05e56a7778408887.yml` fails with "workflow file issue" — pre-existing, appears on
  multiple branches (arena/c1e62bc3, arena/76c8e7e5, arena/7833df27 on every push), not caused by this session.
  Logged, not fixed (workflow files are a shared output owned by the consolidation effort, issue #71/#88).
- Job-log download for the auth-check run is blocked by sandbox egress; exact balance payload not audited.

## Verification
- `python -m pytest tests/` → **all tests pass** (after registry regeneration; the one failure above was the
  registry/tree drift caused by this session's own new files, fixed by `write_registry`).
- Registry integrity test: 1295 files, 0 collisions. Ledger hash-chain: 596 entries, verify OK.
- Dispatched and confirmed GitHub Actions run 52011734729 (kalshi-auth-check, READ-ONLY): completed/success.

## Flagged items
- `deploy_dashboard__sh05e56a7778408887.yml` "workflow file issue" (pre-existing).
- `kalshi_demo` collector truncates the slate (4,466 markets/page-20 scan, `truncated=True`) — see checkpoint §5/6.
- Price-jump news attach is sparse (21/4,231) — needs investigation (checkpoint §5).
- `CI — tests` and `tests` GitHub workflows were red on the first push (registry drift), then green on the final push.
