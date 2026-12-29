# SUGGESTIONS & IMPROVEMENTS — arena/24f09b77

Status: **LOCAL VALIDATION GREEN; INTEGRATION AND LIVE READ-ONLY CHECK PENDING**. Evidence links are repo-relative. No suggestion below authorizes a real-money path or an unreviewed demo order.

## Prioritized queue

| Priority | Owner | Suggestion | Evidence / acceptance test |
|---|---|---|---|
| P0 | Legacy execution/workflow owners (#309, #278, #297, incident #182 owners) | Keep legacy order placement disabled until endpoint/auth compatibility, read-only pre-trade reconciliation, exposure reconstruction, and concurrent-writer safety are demonstrated. Then run read-only auth first and a dry-run cycle before any separately reviewed demo execution. | Existing limitations L10/L21; legacy `_open_exposure_units()` currently returns 0; this session changed no workflow enablement and placed no orders. |
| P0 | Integration owner for #312 / PR #327 | Review and land the narrow identity fix with its regression tests; regenerate content metadata; run read-only live verification without orders. | 41 session-focused tests, 1,577 merged-tree full-suite pytest passes, and 136 unittest-discovery tests pass; fake-client ask/exact-settlement integration passes; all 48 original derived rows match source event identity. Live verification remains pending. |
| P0 | #293 migration owner | Make simulation dedup conflict-aware and archive every original row/notes payload on a DB copy. Do **not** automatically retain latest per game while numeric versions conflict. | `data/simulation_duplicate_audit__sh24f09b77.json`: every game has `[13,1]`; all singletons change `n_sims` 20,000→6,000; three also change model probabilities. Source DB unchanged. |
| P1 | Canonical collector owner (#295/#305 coordination) | Classify dead (`0/0`), placeholder (`0/1`), one-sided, crossed, expired, and valid books at ingestion; preserve raw bid/ask/status/close/retrieval fields. Never derive a tradable mid from a dead book. | `data/market_book_audit__sh24f09b77.json`: 28,268 no-positive-ask and 7,399 ask≥1 among 37,472 rows; only 938 valid-shape/future-close at audit, with stale data and no status column. |
| P1 | Sports/market-linking owners (#266/#298/#305 coordination) | Build sourced league-scoped club-code mappings and exact event links; retain unmatched rows as unmatched rather than fuzzy matching. | 854/924 full-game rows lack `game_id`; 19 snapshot abbreviations cross leagues; exact-code fail-closed tests in `tests/test_league_identity__sh24f09b77.py`. |
| P1 | Canonical pipeline/#293 owner | Decide whether simulation identity includes `n_sims`, estimator version, notes/provenance, and market inputs before adding a uniqueness constraint. Add new-only tests on a copy; preserve unsuccessful experiments. | Full-payload dedup leaves 16 distinct payloads; numeric dedup leaves 8; these are not interchangeable operations. |
| P1 | Data freshness owner | Compute freshness from each row's `retrieved_at` and source URL rather than a hard-coded age; record stale/partial league fetches independently. | Legacy live age is currently hard-coded to 0.05h; market audit's latest retrieval was 19.89h old at census. |
| P2 | Actions owner | Retrieve the failed job logs through an accessible Actions UI/artifact route and identify the actual assertion before changing tests or dependencies. | Jobs `162203298787`/`162202239116`; blob download EOF; annotations only say exit code 1. Old `data/ci-tests.txt` is not current root-cause evidence. |
| P2 | Legacy research owner | League-scope venue/travel mappings and replace the history `p_win_expected=0.5` placeholder with sealed pre-game probabilities before using luck z-scores as validated evidence. | `src/arena_coordinates_sh2c892a902e460f914.py` and `_team_history`; explicitly not changed in this narrow claim. |
| P2 | Integration owner | Regenerate the shared SUPREME MASTER RESEARCH LINKS on the integration branch after merge; this session supplies a session-scoped link appendix to avoid a branch-wide unrelated rewrite. | `SUPREME_MASTER_RESEARCH_LINKS__sh24f09b77.md` and `file_registry.json`. |

## Approaches rejected or deferred

- **Fuzzy team/market matching:** rejected. Substring and hand-guessed aliases can select the wrong league, date, side, or prop.
- **Team-pair settlement fallback:** rejected. Exact event ID plus league/teams/side/ticker is required; incomplete legacy records are skipped and audited.
- **Bid fallback for a YES purchase:** rejected. The executable purchase price is the verified ask; one-sided/crossed/closed/expired books fail closed.
- **Latest-per-game simulation deletion:** deferred. Numeric conflicts and notes variation require archive and owner review.
- **Calling every past close time “exchange closed”:** rejected. The canonical table lacks status; the audit says `close_time_passed`.
- **Repeated Actions blob-log downloads:** abandoned after EOF on both the CLI and job-logs API routes. Metadata was collected instead; root cause remains open.
- **Claiming ROI or promoting gates from this audit:** rejected. No new settled OOS sample or live execution was produced.

## Resumable next actions

1. Integration owner: review PR #327 and the remote CI result. The original remote test-job root cause remains unknown because Actions log blobs returned EOF; local merged-tree validation is green.
2. Read-only simulation handoffs were posted on #277/#293 and the market census on #305; do not edit their files or scopes.
3. On an accessible Actions runner, perform read-only auth and dry-run verification only after integration review. Compare every result row's `(event_id, league)` to its source event and verify zero orders.
4. Keep real-money actions, demo orders, and manual workflow dispatch prohibited unless separately reviewed and authorized.
