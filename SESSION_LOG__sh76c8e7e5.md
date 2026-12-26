# Session log — arena/76c8e7e5-savehumanity (2026-12-25)

Claim: [#88](https://github.com/bendiggity33-byte/SaveHumanity/issues/88) (+ comment on #71).
Branch: `arena/76c8e7e5-savehumanity` from `e9af9f13` (main). Scope: canonical `savehumanity/`
package + its six scheduled workflows only; isolated parallel trees untouched.

## What was done
1. **Audit** of every prompt requirement against the canonical pipeline (previous sessions'
   parallel trees left alone). Verified still-true: 10 gates @ ≥75% incl. hard PROVENANCE +
   RISK_LIMITS; 1-unit confidence tiers (1.0/0.5/0.25/0); dual estimators with pinned HCA;
   luck-z band; market-anchored blend; sealed hash-chained ledger + pre-registrations;
   verified-finals-only settlement (moneyline/total-push/props); injury PDF store+diff;
   projection/bet dashboard split with disagreement headline; ≥$0.10 move alerts with news links.
2. **Workflow consolidation (Issue #71, canonical scope)**: one consolidated workflow
   `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml` — tests → read-only auth-check
   FIRST → collect */15 + full live hourly (:00) → ledger verify → artifact commit. Six superseded
   canonical workflows are dispatch-only now. YAML-validated with pyyaml.
3. **OOS circularity fix**: `_oos_evaluation` now trains market-anchor weights on
   `simulations.blended_home_win` (pre-market) instead of the already-blended signal prob.
4. **Priced 9-of-10 parlays**: legs computed pre-simulation, joint measured-rho prob + naive
   product in ledger `parlay_candidate` entries and PARLAYS.md (seed: 3 priced; e.g. 0.1749 vs 0.1707).
5. **Resolution tracking**: `status=settled` sweep → `market_resolutions` (yes/no, settlement_ts);
   fields verified against official Kalshi Get Markets docs (fetched 2026-12-25). Listed in DAILY_SLATE.md.
6. **Injury game-flow**: per-player minutes/production deltas + team deltas + win-prob trajectory
   (uniform-across-quarters assumption documented in output) in simulation notes + trade report.
7. **Settlement stamps** visible in trade report + dashboard (stored `settled_at` now rendered).
8. **Daily slate**: unlinked Kalshi sports markets section (price USD · seconds-to-close) + resolutions.
9. **Categories**: API `category` preferred when present (official payloads currently have none);
   token heuristics added (Perps/BTC/GOLD/MENTION/...). One bug caught by test: `KXPERP` token needs
   KX-prefix stripping — fixed.
10. **Docs**: LIMITATIONS session section, PROJECT_BOARD claim, master-links generator facts
    (Pages verified enabled + live URL fetched), SUPREME_MASTER_RESEARCH_LINKS regenerated on this branch.

## Verification (all run this session)
- New tests: `tests/test_canonical_gaps__sh76c8e7e5.py` — 7 passed.
- Full suite: `python -m pytest tests/ -q` — **all passed** (after standalone `write_registry` as
  the final step; see limitation W8 on the pipeline-internal registry being stale by one append).
- Seed pipeline end-to-end: 8 signals, **0 bets** (PROVENANCE hard gate fails synthetic seed by
  design — correct behaviour), 3 parlays priced, ledger chain ok, 0 errors, 828 files registered.
- Kalshi docs fetched and cited: Get Markets (status filter incl. `settled`, `result`,
  `settlement_ts`, dollar-string prices, no `category` field).
- GitHub Pages: API + live fetch of https://bendiggity33-byte.github.io/SaveHumanity/ returns the
  dashboard. `gh secret list` still 403 for this token (presence proven only via Actions auth step).

## Live dispatch
Done 2026-12-25 (all via workflow_dispatch on this branch — the new consolidated
workflow file itself is not dispatchable until it exists on the default branch, a GitHub
limitation; the superseded-but-on-main `kalshi-demo-auth-check.yml` /
`daily-slate-refresh.yml` were dispatched against this branch's code instead):

- **Read-only auth check** — run [51865303061](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51865303061) SUCCESS.
  Committed sanitized `data/auth_checks/latest_auth_check.json`: `secrets_present=true`,
  `authenticated=true`, `exchange_status_ok=true`. (Secrets list API stays 403 for this token;
  presence is proven by this run.)
- **Full live pipeline** — run [51865360989](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51865360989) SUCCESS (10m12s).
  Kalshi DEMO markets ingested: 10,259 rows (8 linked to games). **New resolution sweep live-proven:
  600 settled markets stored (217 yes / 383 no)** in `market_resolutions`. Injury PDF stored.
  **Demo trades placed: 0** — correctly. `stats.nba.com` team-stats/scoreboard reads timed out from
  Actions (known open issue #80 / limitation L16, owned by arena/0672a977), so provenance stayed
  false (ESPN Tier-B fallback = projections only), only seed-fixture games were simulated, and all
  8 signals were REJECT at the hard PROVENANCE gate. The gate doing its job is the finding; first
  gated demo fills require the #80 ingest fix to land on main.
- **CI on push** — run [51865283376](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51865283376) SUCCESS
  (full pytest + seed smoke on GitHub runners). One parallel-tree workflow
  (sh8b3f2a9c Publish dashboard) failed with "branch not allowed to deploy to github-pages"
  (environment protection) — expected on non-main branches, not the canonical pages.yml.
- Bot commits on this branch: `5e9f730` (auth result), `e3372ca` (live artifacts).

## Flagged for review
- ~50 isolated parallel-tree workflows remain (owners consolidate per-tree; #71 stays open).
- One-line-per-player sim limitation for parlay legs (market line wins over 9-of-10 line).
- Uniform-across-quarters injury-flow assumption; calibration constants unchanged (see OPEN_QUESTIONS).
- Pipeline-internal `write_registry` ordering (stale DB hash by one ledger append) — regenerate standalone before commit.
