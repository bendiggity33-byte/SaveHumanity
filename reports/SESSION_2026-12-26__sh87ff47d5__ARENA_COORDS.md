# Session arena/87ff47d5-savehumanity (2026-12-26) — NBA arena coordinates / travel miles

Claim: issue #19 (narrowed scope; comment posted before work).

## Defect found
- `savehumanity/pipeline.py` loads `data/arena_coordinates.csv`. That file held 12
  non-NBA placeholder teams ("Aurora Aces", "Bay City Mariners", ...). No NBA
  team name matched, so `arena_travel_miles()` returned `0.0` for every NBA game
  and the travel term in the rest/travel model was always zero.
- `data/arena_coordinates.json` (30 real NBA arenas) was never read by the pipeline.

## Fix
- `scripts/build_nba_arena_coords__sh87ff47d5.py` regenerates the CSV from the JSON
  with **ESPN display names** (matching `data/feeds/schedule_NBA_*.json`), plus
  `source_url` and `status` per row.
- `LA Clippers` (Intuit Dome) corrected: 33.933,-118.343 → 33.9451,-118.3431
  (Wikipedia infobox, fetched 2026-12-26; the old value was ~1.3 km off).

## Verification (2026-12-26)
| Team (ESPN name) | Arena | Wikipedia check | Result |
|---|---|---|---|
| LA Clippers | Intuit Dome | https://en.wikipedia.org/wiki/Intuit_Dome | corrected |
| Indiana Pacers | Gainbridge Fieldhouse | https://en.wikipedia.org/wiki/Gainbridge_Fieldhouse | matches (rounded) |
| Orlando Magic | Kia Center | https://en.wikipedia.org/wiki/Kia_Center | matches (rounded) |
| Houston Rockets | Toyota Center | https://en.wikipedia.org/wiki/Toyota_Center | matches |
| Minnesota Timberwolves | Target Center | https://en.wikipedia.org/wiki/Target_Center | matches |
| Portland Trail Blazers | Moda Center | https://en.wikipedia.org/wiki/Moda_Center | matches |
| New Orleans Pelicans | Smoothie King Center | https://en.wikipedia.org/wiki/Smoothie_King_Center | matches |
| Philadelphia 76ers | Xfinity Mobile Arena (ex-Wells Fargo Center) | https://en.wikipedia.org/wiki/Xfinity_Mobile_Arena | matches |
| 22 other teams | — | Wikipedia article fetches returned HTTP 500 for several (Rocket Arena, Footprint Center, Golden 1 Center, Frost Bank Center, Delta Center, Paycom Center) or were not fetched | **UNVERIFIED** — rounded values kept, status column says so |

## Tests
- `tests/test_arena_coordinates_nba__sh87ff47d5.py` (4 tests): 30 rows with provenance;
  every schedule team name covered; Boston→LA ≈ 2,600 mi and LA Clippers↔Lakers 5–20 mi
  (travel non-zero); Intuit pin matches Wikipedia.
- Full suite `python -m pytest tests/` green after `write_registry` regeneration.

## Irregularities / open
- Renamed arenas seen in Wikipedia: Cleveland "Rocket Arena" (table name), Phoenix
  "Mortgage Matchup Center" (table name), Philadelphia "Xfinity Mobile Arena" (table
  had the old name; coordinates unchanged). Naming not confirmed against an official
  team page — flagged.
- Only the LA Clippers and 7 others were verified; the remaining 22 rows are
  `UNVERIFIED_ROUNDED_COMPILED_2025-12-25`. Issue #19 stays open for them.
- Egress: the sandbox cannot reach en.wikipedia.org directly; checks used the page-fetch tool.
