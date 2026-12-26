# Session log — arena/0672a977-savehumanity (official ingest robustness)

**Branch:** `arena/0672a977-savehumanity` (base `68bb68f` of `main`)
**Claim:** [Issue #80](https://github.com/bendiggity33-byte/SaveHumanity/issues/80)
**Date:** 2026-12-25

## Problem (from live main DB, session sh98297a21 evidence)
Canonical live cycles ingest ~10k Kalshi demo markets but record zero
bets: every cycle logs `official NBA stats fetch failed: The read
operation timed out`, so provenance stays false. Root causes in
`savehumanity/sports_data.py`: 20s single-attempt timeout, 2-header
request (stats.nba.com throttles thin clients), and the first endpoint
failure aborting the entire ingest.

## Fixes (canonical package only)
1. **Browser-grade stats.nba.com headers** (full Chrome UA, Origin,
   `x-nba-stats-token: true`, Accept-Language, keep-alive).
2. **`fetch_bytes` retries** (3 attempts, exponential backoff) on
   timeout/network/429/5xx; 30s timeout. GET-only helper by construction.
3. **Per-endpoint isolation** in `fetch_official_nba`: traditional page
   is required for rows; opponent/advanced failures are logged and the
   parser proceeds (missing fields stay NULL, never invented).
4. **ESPN Tier-B fallback** (`_espn_fallback_team_rows`): if the official
   traditional page yields no rows, measured ESPN standings pf/pa are
   stored with honest source label + payload hash. `ok` stays False —
   the PROVENANCE hard gate remains official-only, so fallback rows feed
   projections but can never place bets.
5. **Pipeline**: seed fiction is now loaded only when NO real team rows
   exist (previously seed rows shadowed real fallback rows by insertion
   order in `_team_stats`).

## Verification
- `tests/test_official_ingest__sh0672a977.py` (6 tests): headers, retry
  then success, no-retry on 404, opponent-endpoint failure isolation,
  ESPN fallback stores real rows with `ok=False`, seed-not-shadowing.
  Plus canonical + official-ingest suites and the full `tests/` suite
  green locally.
- Live verification is via the canonical Actions workflow after merge
  (sandbox egress cannot reach stats.nba.com): check committed DB
  `limitations_log` + `team_stats.source` on main.

## Flagged
- If stats.nba.com still times out from Actions egress after headers+
  retries, provenance remains false by design (safe) and projections run
  on ESPN Tier-B rows. Next step then would be an official CDN mirror
  (cdn.nba.com static JSON) — not implemented this session (unverified
  here, would need live probing in Actions first).
- Workflow consolidation (#71) untouched (non-overlapping scope).

## Live verification addendum (2026-12-26 ~00:15Z)
- Dispatch 51866606287 (live, post-merge code): artifacts landed (bot
  commit ff5d98d). DB evidence: `espn_standings_fallback` ingestion
  23:54:47Z, 30 ESPN Tier-B team rows stored, signals 56->64,
  trades still 0, per-game provenance failures logged (correct).
  => stats.nba.com still times out from Actions egress even with
  browser headers + retries; fallback works exactly as designed.
- Dispatch 51866797922 (this session): pipeline steps all success;
  artifact push failed LOUDLY (new behavior) after 8 attempts raced
  concurrent bot commits on main (00:02/00:10/00:15 commits). Fleet
  single-writer contention is the remaining issue -> tracked by the
  workflow-consolidation work (#71), not this scope.
- Next step for official provenance: probe cdn.nba.com static JSON
  from Actions (official.nba.com is reachable — injury PDF ingested;
  only stats.nba.com host times out). Do not guess endpoints without
  a live probe record.
