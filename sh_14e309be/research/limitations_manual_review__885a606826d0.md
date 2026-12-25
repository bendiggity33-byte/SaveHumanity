# Limitations & manual-review log — sh_14e309be

Session arena-14e309be-savehumanity. Nothing here blocks completion; all
items are published with source links for post-hoc review.

## Transport / environment limitations

| ID | Limitation | Status | Workaround |
|---|---|---|---|
| LIM-SPORTS-EGRESS | Sandbox curl cannot reach ESPN/Wikipedia/OSM (egress allowlist: github/npm/pypi only) | open | All live fetches went through the Arena page-fetcher proxy (a different transport); the collector + weekly workflow re-verify from GitHub Actions runners with normal egress |
| LIM-WIKI-REST-RATE | Wikipedia REST v1 summaries intermittently return HTTP 500 under bursts (observed: 9/10 parallel, then 4/4; single retries later succeeded) | open | Nominatim used as the primary coordinate source; Wikipedia REST kept for cross-checks with small batches + backoff; collector sleeps 1.1 s between calls |
| LIM-WIKI-LIST-CHUNKS | The NBA arenas list page's later chunks (M–Z rows) repeatedly failed through the transport | open | M–Z venues verified per-venue instead (OSM objects + venue pages + ESPN anchors); the list-page link is still cited for the A–L rows it provided |
| LIM-SPARQL | Wikidata SPARQL endpoint returned HTTP 500 through the transport (would have batched coordinates in one query) | open | Per-venue Nominatim queries instead |
| LIM-STANDINGS | ESPN NBA standings endpoint failed through this transport with and without season params | open | Registry entry marked `failed`; re-probe from Actions in the weekly workflow |

## Data-quality flags (Flagged for Review)

| ID | Item | Sources |
|---|---|---|
| FLAG-RELIANT-NAME | Texans venue shows "Reliant Stadium" on ESPN (venue id 3891), the OSM object, and the Wikipedia NFL list row — three live sources agree; the commonly assumed "NRG Stadium" was NOT confirmed by any live source this session. If the operator believes the name is different, re-verify manually before staking. | [ESPN teams/34](https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/34), [OSM way 119422708](https://www.openstreetmap.org/way/119422708), [Wikipedia list](https://en.wikipedia.org/wiki/List_of_current_NFL_stadiums) |
| FLAG-USBANK-OSM | Nominatim's top hit for U.S. Bank Stadium is the adjacent light-rail station (node 1819181065, class railway); table coordinates come from the Wikipedia REST summary (44.974, −93.258) whose extract confirms Vikings home venue. | [Wikipedia](https://en.wikipedia.org/wiki/U.S._Bank_Stadium), [Nominatim](https://nominatim.openstreetmap.org/search?q=U.S.+Bank+Stadium+Minneapolis&format=json&limit=1) |
| FLAG-ESPN-SHORTNAME | ESPN venue `shortName` can be stale vs `fullName` (PHX: fullName "Mortgage Matchup Center", shortName "Talking Stick Resort Arena"). Integrators must use `fullName`. | [ESPN teams/21](https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/21) |
| FLAG-OPPONENT-ADVANCED | ESPN public endpoints do not expose opponent-split or full advanced team stats; NBA.com's official stats API is datacenter-IP-gated (blocked). | [registry entry](../data/espn-endpoint-registry__2ccbaa8dccec.json), [stats.nba.com](https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&Season=2026-27&SeasonType=Regular+Season&PerMode=PerGame&LeagueID=00) |
| FLAG-OLD-CSV-WRONG-PINS | The earlier FLAG-ARENA-COORDS table pinned wrong venues for SFO (Levi's Stadium, 54.8 km from Chase Center) and DAL (AT&T Stadium, 27 km from American Airlines Center) and missed the 2026 BUF stadium replacement — evidence the flag was warranted; this pack supersedes it. | delta report §5 |
| FLAG-COLLEGE-VENUES | 9 college tokens in the old table (BHM CMH RDU MCI BDL IAH CAE DSM BTR) remain unverified — out of this claim's NBA/NFL scope; logged as a follow-up task on the board. | delta report §5 |

## Naming-rule exceptions in this scope

- `sh_14e309be/__init__.py`, `__main__.py`, `tests/conftest.py` — tooling
  entry points.
- `.github/workflows/*.yml` extension is platform-mandated; the workflow
  FILENAME keeps the `sh-14e309be-*__<hash12>` pattern.
- Root `SUPREME_MASTER_RESEARCH_LINKS_14e309be.md` follows the branch-local
  master-links convention (`_14e309be` suffix) for the integration agent.
- Repo-root files owned by other agents' claims are never touched by this
  pack; `verify` enforces naming inside `sh_14e309be/` only (repo root is
  informational).

## Resolution log

- 2026-12-25 (first Actions run, workflow run 51861375743 on main):
  collector ran with full egress — 5/5 ESPN anchors fetched (all venues
  correct), 5/5 Wikipedia cross-checks within 250 m (max 83 m),
  5/6 registry probes responded. Two collector bugs found and fixed:
  anchor comparison was strict-equality against ESPN fullName which
  appends the city ("Toyota Center (Houston)") — now prefix-matched; the
  venue-by-id probe substituted a team id into the venue URL (HTTP 404) —
  venue templates now use venue id 1394. Re-run expected 16/16.
- 2026-12-25: sandbox collect run recorded 16 graceful network failures
  (nothing fabricated) — LIM-SPORTS-EGRESS.

- Rows are "verified" = at least one live source fetched THIS session with
  a recorded URL + timestamp; double-sourced rows are called out in the
  report (cross-checks ≤ 100 m disagreement).
- No coordinate was taken from memory. Names that could not be confirmed
  live (none) would have been flagged instead of recorded.
- The sandbox page-fetcher is a proxy; requests from it may be cached.
  Where freshness mattered (renames), ESPN + OSM + Wikipedia agreement was
  required and discrepancies are flagged rather than resolved by guesswork.
