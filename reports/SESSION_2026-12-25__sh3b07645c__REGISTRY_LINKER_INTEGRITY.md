# Session report — registry/snapshot integrity, test isolation, Kalshi ticker linker (sh3b07645c)

_Generated 2026-12-25 UTC. Branch `arena/3b07645c-savehumanity` (base `0ebcd06`).
Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/65 ·
Kalshi **DEMO only** — no real-money capability was added or used._

## Executive summary

This session fixed the artefacts that were corrupting themselves on every
parallel merge, stopped the test suite from rewriting tracked files, and
fixed the reason **zero live Kalshi demo markets ever linked to a simulated
game** (so no demo trade could ever be produced by the gated path).
No demo trade was placed in this session: this sandbox has no egress to
Kalshi hosts, the repo secret list returns HTTP 403 to this token, and
placing a trade from here was therefore neither possible nor claimed.
The last verified live evidence remains the Actions auth check committed at
`data/auth_checks/latest_auth_check.json` (2026-12-25T21:32:34Z,
`authenticated: true`, commit `9e09abc`). After this branch merges, the
canonical daily workflows run the fixed linker in Actions where egress works.

## What was broken (evidence, not opinion)

| # | Defect | Evidence | Impact |
|---|---|---|---|
| 1 | `file_registry.json` committed as invalid JSON with 281 unresolved merge-conflict hunks | `json.loads` → "Expecting property name enclosed in double quotes: line 6"; 281× each of the three marker lines | The repo-wide content-address registry was unreadable; every regeneration collided with every other agent's |
| 2 | Registry stored **absolute machine paths** (`/home/user/...` vs `/home/runner/work/...`) | Committed file, both prefixes present interleaved | Regeneration in sandbox vs Actions always conflicts — root cause of #1 |
| 3 | 9 `reports/snapshots/*.md` contained conflict markers | Integrity test failure listing all 9; each conflicted file's clean twin (same report, hash-matching name) also present | Published reports internally inconsistent |
| 4 | Running `pytest` rewrote tracked reports/docs/registry (limitation S7) | `git status` dirty after a test run: 9 reports, 9 docs pages, `file_registry.json`, snapshot churn | Tests manufactured the very merge conflicts in #1/#3 |
| 5 | Market→game linker required **both full team names in the title** | Real demo titles: "Oklahoma City wins" / "Milwaukee wins"; tickers encode both: `KXNBAGAME-26DEC29MILOKC-OKC`. DB: 5,961 `kalshi_demo` markets, **0 linked** | No live market could ever produce a simulated, gated signal |
| 6 | Global 20-page market fetch crowded out sports series | Stored DB: `KXMVECROSSCATEGORY` 1,104 rows + `KXMVEONEMISS` 836 rows vs **4** `KXNBAGAME` rows | Sports universe largely never fetched |
| 7 | Kalshi auth failure aborted sports ingest (`return False`) despite the docstring contract to continue | `savehumanity/pipeline.py` `_live_ingest` | One auth hiccup also destroyed provenance for the cycle |
| 8 | Moneyline selection `ORDER BY ticker LIMIT 1` could price an **away-YES** market as P(home win) | Code inspection; seeded markets hide it (single home market per game) | Latent wrong-probability signals once live linking works |

## Changes made

| File | Change |
|---|---|
| `savehumanity/ids.py` | Registry paths are repo-relative only; cache/venv dirs skipped; `write_registry` creates its root. Deterministic across sandbox/Actions. |
| `savehumanity/pipeline.py` | `artifact_root` parameter (+ `--artifact-root` CLI): reports/docs/registry output is separable from input fixtures; auth failure now continues to sports ingest; moneyline market must be home-YES (`side_team` NULL-legacy or home), away-only games emit no moneyline signal and count `moneyline_away_only_skipped`. |
| `savehumanity/sports_data.py` | `parse_event_ticker` / `split_codes` (ambiguity-refusing), `abbrev_map_from_rows`, `upsert_team_abbreviations`; parsers retain official `TEAM_ABBREVIATION`; `fetch_official_nba` persists the sourced map (logs when absent); `link_markets_to_games` v2 = ticker/date/codes path (unique scheduled game required) → unchanged both-names title fallback; `*GAME` moneylines get `side_team`+`market_kind`; prop series get `game_id` only (player `side_team` never overwritten). |
| `savehumanity/db.py` | New `team_abbreviations(league, abbrev, team_name, source, retrieved_at)` table (created on every `connect()`). |
| `savehumanity/kalshi_markets.py` | Per-series fetch for `KXNBAGAME, KXNFLGAME, KXNCAAFGAME, KXNCAAMBGAME, KXNCAAWBGAME` after the global listing, deduped by ticker; per-series failures logged, never fatal. Counts in `summary["kalshi_sports_series_fetched"]`. |
| `sh_arena8804f45e/kalshi_client.py` | Connection-log path honours `SH_CONNECTION_LOG` (default unchanged). |
| `tests/conftest.py` (new) | Autouse fixture redirecting that log to tmp for every test. |
| `tests/test_pipeline_seed.py`, `test_collect_scoreboard.py`, `test_exits_tiers_official_ingest__sh3210d634.py` | Pass `artifact_root=<tmp>`; surfaces asserted under tmp. |
| `tests/test_market_linking__sh3b07645c.py` (new) | 11 tests: real-ticker parsing, ambiguity refusal, sourced-map building, ticker linking + side semantics, wrong-date/unknown-code refusal, prop `side_team` preservation, per-series recovery, away-YES pipeline guard. |
| `tests/h9c4e2a7b803__test_data_integrity.py` | Line-anchored conflict scan (incl. root registry), recursive JSON parse, and a registry test: parses, relative paths only, `unique_id == sh-<sha256[:16]>`, no collisions, **matches a fresh rebuild of the tree**. |
| `reports/snapshots/` | Deleted the 9 conflicted duplicate snapshots; kept the 9 clean hash-matching twins (byte-identical to the main reports). |
| `file_registry.json` | Regenerated clean (relative paths) after all other edits. |

## Verification performed

| Check | Result |
|---|---|
| Targeted suites (linker, seed pipeline, collect, Kalshi markets, exits/ingest, ids, naming) | 76 passed |
| New linker test module | 11 passed |
| Linker against a **copy** of the committed DB (5,961 real demo markets) + official-style games/abbrev map for MIL@OKC, HOU@LAL (2026-12-29) and GB@CHI (2026-12-25) | **42 markets linked** (was 0): 4 NBA moneylines with correct `side_team`/`market_kind='moneyline'`, 38 NFL event markets with `game_id` only. Committed DB untouched. |
| Away-YES moneyline guard | Away-only → 0 signals + skip counted; home-YES → exactly 1 signal at the home price |
| Full suite | **393 passed, 3 xfailed** (baseline at session start: 381 passed, 1 failed — the integrity failure this session fixes) in 7.75s; `git status` after the run shows only this session's intended edits |
| `git status` after full `pytest` | Only this session's intended edits (S7 isolation holds; the legacy connection-log writer is redirected) |
| Secrets visibility from this token | `gh secret list` → HTTP 403 (known limitation L5); **not** treated as evidence either way |

## Trade analysis (current committed state — no performance claim)

The committed DB contains **zero trades** (open or settled) and 48 signals,
all `REJECT`. That is the provenance hard gate working on synthetic seed
fallback data, not a strategy result. Rankings by ROI are therefore
impossible (`n=0` settled) and none is invented here.

| Strategy | Signals | Decisions | Avg EV $/contract | Max EV |
|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator (v1 ids in DB) | 24 | 0 BET / 24 REJECT | −0.011 | 0.051 |
| SH-STRAT-002-player-prop-edge-z (v1 ids in DB) | 24 | 0 BET / 24 REJECT | −0.127 | 0.247 |

Gate pass counts over those 48 signals (10 gates each):

| Gate | Passed | Gate | Passed |
|---|---|---|---|
| PROVENANCE (hard) | 0/48 | AGREEMENT | 36/48 |
| EDGE_EV | 18/48 | LIQUIDITY | 24/48 |
| RISK_LIMITS (hard) | 18/48 | CONCENTRATION | 48/48 |
| FRESHNESS | 48/48 | INJURY_RISK | 48/48 |
| SAMPLE_MC | 48/48 | LUCK_BAND | 48/48 |

Price moves ≥ $0.10 on record: 6. **Flagged:** several share an identical
`to_price` of 0.50 (e.g. `KXNBAPRA-26DEC25PHILAL-PHIDWADE45-10` 0.71→0.50),
which looks like a stale/seed tick contaminating the move detector rather
than a market jump — investigate before citing any move alert (see Q7).

## Questions that would significantly increase performance (prioritised)

1. **Official NBA availability in Actions:** stats.nba.com timed out in the
   last live runs, forcing seed fallback and PROVENANCE=0 forever. Does the
   retry/header set now succeed, or is an ESPN tier-B schedule/stats fallback
   (with provenance still gated separately) the right next build?
2. **TEAM_ABBREVIATION presence:** the new ticker linker needs it from the
   official payloads. When the next live run lands, does
   `summary["official_nba"]["team_abbreviations"]` come back ~30, or 0 with
   the new logged error? If 0, populate from player payloads/ESPN teams.
3. **Per-series fetch yield:** after merge, do `kalshi_sports_series_fetched`
   counts show full NBA/NFL/NCAA game slates (not 4 NBA rows)?
4. **First linked slate quality:** with linking fixed, how many markets link
   per game day, and what share of signals then pass ≥8/10 gates incl. hard
   gates? That pass-rate — not seed EV — is the first real performance signal.
5. **Fee schedule:** `fee_rate=0.07` is still an assumption flagged VERIFY;
   confirm against the current Kalshi demo fee schedule before scaling units.
6. **Gate ablation:** at n≥100 settled picks, which gates actually predict
   profit? (Existing issue #18; needs a fresh pre-registration.)
7. **Price-move artefacts:** why do multiple `price_moves` land exactly on
   0.50? Tick-source mixing (seed vs demo) in `detect_moves` needs a guard.
8. **Workflow consolidation:** 46 workflow files (many duplicate crons from
   parallel sessions) — consolidate to the canonical live cycle + auth-check
   + pages (issue filed this session).
9. **Weather edge:** with linking fixed for sports, apply the same
   event-ticker parsing discipline to `KXHIGH*` series and re-run the
   forecast-revision event study on linked, priced markets only.
10. **Bankroll/unit confirmation:** 1 unit = 1% of a $1,000 demo baseline is
    still the working assumption (LIMITATIONS D3) — confirm or change the
    one constant in `config.py`.

## Limitations & flagged for review (this session)

- Sandbox egress reaches only allowlisted hosts (GitHub/registries); Kalshi,
  stats.nba.com, ESPN and NWS were **not** contacted from here. Live-path
  verification is by unit tests + the DB-copy experiment + prior Actions runs.
- `gh secret list` → 403 for this token (limitation L5, unchanged). Secrets'
  presence is evidenced only by the committed sanitized auth result.
- `workflow_dispatch` for a branch-only workflow is not possible pre-merge;
  the fixed code first runs live when this PR merges to `main` (or via the
  daily crons thereafter). I did not dispatch workflows against `main`.
- The `team_abbreviations` table is populated on the NBA official path only.
  NFL/NCAA linking works when their fetchers upsert abbreviations (the GB/CHI
  verification above used a fixture map; the NFL official fetcher remains
  the open item behind issue #11/#38).
- `KXNCAAFGAME` is in the per-series list from stored price-series artefacts;
  a wrong series name returns zero rows (safe), but verify against the
  official series list in the next Actions run.
- The registry-freshness test will (correctly) fail if a future change adds
  files without regenerating `file_registry.json` — regenerate with
  `python -c "from pathlib import Path; from savehumanity.ids import write_registry; write_registry(Path('.'))"`.

## Links

- Claim & coordination: https://github.com/bendiggity33-byte/SaveHumanity/issues/65
- Branch: https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/3b07645c-savehumanity
- Prior live-auth evidence: `data/auth_checks/latest_auth_check.json` (committed, sanitized)
- Canonical system: `savehumanity/pipeline.py` · gates/1-unit staking: `savehumanity/gates.py`, `savehumanity/staking.py`
- Full limitations log: `LIMITATIONS_AND_FLAGGED_REVIEW.md` · master links: `SUPREME_MASTER_RESEARCH_LINKS.md`
