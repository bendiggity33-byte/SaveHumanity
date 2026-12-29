# Arena coordinate verification — session arena/282c1422 (2026-12-29)

Claim: [#304](https://github.com/bendiggity33-byte/SaveHumanity/issues/304) · Scope: `data/arena_coordinates.csv` only (the #38 coordinate half).
Branch: `arena/282c1422-savehumanity` (base `013891099f`).

## 1. What changed

| Item | Before | After |
|---|---|---|
| Rows | 30 NBA teams | 30 NBA teams (no rows added or removed) |
| `UNVERIFIED_ROUNDED_COMPILED_2025-12-25` | 22 | **0** |
| Rows updated | — | 22 (lat/lon, `source_url`, `status`) |
| Rows untouched | 8 (`VERIFIED_WIKIPEDIA_2026-12-26`) | 8 |
| File encoding | CRLF | CRLF (preserved) |

Status values now used for the 22 rows:

- `WIKI_INFOBOX_VIA_SEARCH_2026-12-29`: coordinates quoted from the English Wikipedia infobox in search-engine results (15 rows).
- `WIKI_INFOBOX_SIMPLE_EN_VIA_SEARCH_2026-12-29`: coordinates from the Simple English Wikipedia infobox (4 rows: Dallas, Detroit, Milwaukee, Oklahoma City).
- `SECONDARY_OSM_2026-12-29`: OpenStreetMap-derived pages (Mapcarta, latlong.net) (3 rows: Atlanta, Denver, Phoenix). Wikipedia infobox not retrieved for these.

## 2. Method and its limits (read this before relying on the status tags)

- **Direct Wikipedia article fetches failed in this session.** Every `en.wikipedia.org/wiki/<arena>` request returned HTTP 500 from the fetch tool, including the MediaWiki API and REST summary endpoints. The sandbox also has no route to Wikipedia from bash (egress is limited to github, npm, and pypi).
- Coordinates were therefore taken from **search-engine result text that quotes the Wikipedia infobox** (`Coordinates: 42°21′58.69″N …`), and from OSM-based mirrors where no infobox was quoted. The status tags say which is which. A direct re-check against the live article is still open (see §6).
- The 8 rows already marked `VERIFIED_WIKIPEDIA_2026-12-26` were not re-checked and are not changed.

## 3. Material findings

- **Little Caesars Arena (Detroit Pistons)** was off by about 0.008° latitude (about 900 m). The old value 42.333 is the rounded wrong figure; the Wikipedia infobox value is 42°20′28″N = 42.34111.
- **Barclays Center (Brooklyn Nets)** was off by about 0.0028° longitude (about 240 m).
- The other 20 rows changed by 0.0001–0.001° (roughly 10–110 m). Most of this is three-decimal rounding.

## 4. Effect on the simulations (measured, not assumed)

Travel distance uses great-circle distance between arena pins (`savehumanity/sports_data.py::arena_travel_miles`). Old vs new CSV, all 435 NBA team pairs:

| Metric | Value |
|---|---|
| Max absolute change | 0.557 mi (Detroit–Orlando, 957.65 → 958.21) |
| Median absolute change | 0.022 mi |
| Pairs changed by more than 0.5 mi | 4 of 435 |

**Conclusion:** the rounding errors had almost no effect on the travel features. The fix improves provenance and auditability. It does not materially change model outputs, and it should not be presented as an accuracy improvement.

## 5. Verification performed

- `tests/test_arena_coordinates_nba__sh87ff47d5.py` (7 tests, including the 30-row, provenance and schedule-coverage checks): **pass** after the change.
- CSV parses with `csv.DictReader` (30 rows, CRLF retained). Distance comparison computed in-process (script not committed).
- Not run: full suite. Only the arena and collector tests were touched by this change; the full suite was run on the branch before the edit (1526 passed, 1 skipped, 4 xfailed, 5 xpassed).

## 6. Open items (flagged for review)

- **L-coord-1:** direct re-check of the 22 rows against the live English Wikipedia infobox, once article fetches work again. Until then the status tags should be read as "quoted in search results".
- **L-coord-2:** Phoenix and Atlanta still rely on secondary sources and no Wikipedia infobox was read for either. For Phoenix, latlong.net (33.445938, -112.071487) and Tripomatic (33°26′45.337″N, 112°4′16.374″W) agree to under 0.0001°. For Atlanta, two Mapcarta/City2map-style pages give 33.75717, -84.39635 and 33.7575, -84.39667, which differ by about 0.0003°. The pin used is the first, which is the OSM-based value.
- **L-coord-3:** the arena names in the CSV (for example "Mortgage Matchup Center" for Phoenix and "Rocket Arena" for Cleveland) follow current branding as reported in the sources quoted here. Naming does not affect the lookup, which keys on the team name.
- Issue #38 has a second half (Tier-A official stats ingestion). It is not part of this change and remains unclaimed by this session.
