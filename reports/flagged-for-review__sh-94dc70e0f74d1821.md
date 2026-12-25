# Flagged for Review

Unverified / irregular items that do NOT block publication. Each carries its source so a human can verify and request changes.

| # | Item | Status | Source to verify |
|---|---|---|---|
| F1 | Kalshi demo secrets not yet present in repo Actions secrets (auth-check will fail until added) | BLOCKS live demo orders only; paper cycle unaffected | Settings → Secrets → Actions (KALSHI_KEY_ID, KALSHI_PRIVATE_KEY) |
| F2 | Kalshi v2 signature string = timestamp+method+path (query excluded) | Encoded; first Actions auth-check run is the verification | https://docs.kalshi.com — "Creating API keys / signing" |
| F3 | Arena coordinates are venue-city approximations | Travel gate is coarse (±100 km class errors possible) | Official arena pages linked in `data/arena_coordinates__sh-f861e7a081d9186c.csv` |
| F4 | Sample slate/results/props are synthetic | Labelled everywhere; never presented as live | `data/sample_slate__sh-1a84ae9b292b1d13.json` label field |
| F5 | Jump "candidate cause" news links are unverified search URLs | Labelled UNVERIFIED in report/dashboard | Open link, confirm timestamped story precedes the jump |
| F6 | GitHub Project creation FORBIDDEN for integration token (GraphQL `createProjectV2` → 403, attempted; reads work) | Board kept in-repo + Issues (#17–#19, #36) | Limitation L4; Issue #36 |
| F7 | Weather sample series is synthetic; revision-lag conclusion needs live NWS+Kalshi data | Pipeline correct; parameters provisional | https://api.weather.gov (live refresh in Actions) |
| F8 | Estimator B points proxy constants (0.55 damping, 110 anchor) are documented heuristics, not fitted | Pre-registered as v1; ablation queued (Suggestions #1) | `estimators.py` docstrings; report §11 Q3 |
| F9 | Miami/New York sample final was edited to a decisive 108–104 (was a 104–104 tie in draft data) — settlement now correctly skips ties entirely | Guardrail added: ties never settle | `engine.settle_from_official_results` tie guard + test |
| F10 | Python `hash()`-seeded RNG replaced with crc32 for cross-run reproducibility | Fixed during build after first-run failure | `simulation.py` (zlib.crc32 seeds) |
| F11 | WS client handshake/message shapes untested against the live demo endpoint | Codec unit-tested; live connection impossible from sandbox | `wsfeed.py`; first Actions `ws-tracker` run is the verification (soft-fail otherwise) |
| F12 | GitHub Pages deploys observed FAILING on parallel sessions' branches (repo-level, not this branch's workflow) | `gh run list` 2026-12-25: deploy_dashboard/Publish dashboard runs completed/failure on other arena branches | Owner enables Pages source=GitHub Actions (Issue #33); this branch's daily-cycle uses the standard upload/deploy-pages pair |
