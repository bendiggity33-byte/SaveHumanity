# sh_14e309be — official-source verification pack

**Session:** arena-14e309be-savehumanity · **Claim:** [issue #58](https://github.com/bendiggity33-byte/SaveHumanity/issues/58)
· **Branch:** `arena/14e309be-savehumanity`
· **Tasks addressed:** #21 (ESPN endpoint verification), #22 (arena
coordinate pins), partial #19/#38 (arena-coordinate provenance).

Non-overlapping scope: everything under `sh_14e309be/`, workflows named
`sh-14e309be-*__<hash>.yml`, root doc
`SUPREME_MASTER_RESEARCH_LINKS_14e309be.md`. Purely additive; shared files
untouched.

## What this pack delivers

1. **Verified arena/stadium coordinate table** — 62 team rows (30 NBA, 32
   NFL) covering 60 unique venues. Each row: venue, city/state, lat/lon,
   OSM object id + citable URL, Wikipedia page where cross-checked, ESPN
   venue id where anchored, notes on renames/replacements, source links,
   collection timestamp. Live-collected 2026-12-25 through the session's
   page-fetcher (ESPN site/core APIs, Wikipedia list pages + REST v1
   summaries, OpenStreetMap Nominatim).
2. **Delta report vs the flagged table** (`FLAG-ARENA-COORDS` in
   sh_c3c1f71f): 2 wrong-venue pins (SFO 54.8 km off — pinned Levi's
   Stadium for the Warriors; DAL 27 km off — pinned AT&T Stadium for the
   Mavericks), 1 replaced stadium (BUF, new Highmark opened 2026),
   3 materially-off pins (ATL/DTW/BUF-class), 8 within noise, 9 college
   tokens documented out-of-scope.
3. **ESPN endpoint registry** — 16 entries probed live with statuses,
   evidence, and schema notes; answers coordination issue #21 for
   traditional (verified), opponent (not public on ESPN — NBA.com gated,
   flagged), advanced (partial on ESPN, full at NBA.com, flagged).
4. **Live re-verification collector** — runnable in Actions (full egress)
   and the sandbox (records graceful failures, never fabricates).
5. **Weekly workflow** re-verifying anchors, cross-checks, and registry
   endpoints, committing fresh verification records.
6. **Tests** — 20 tests covering the table, registry, report, uids, and
   the expected delta findings.

## Quick start

```bash
python3 -m pytest sh_14e309be/tests -q     # 20 tests
python3 -m sh_14e309be export              # write CSV/JSON artifacts
python3 -m sh_14e309be report              # verification report (md)
python3 -m sh_14e309be delta               # delta vs flagged CSV
python3 -m sh_14e309be verify              # naming-tree verification
python3 -m sh_14e309be collect             # live re-verify (network optional)
```

## Key findings

- **Texans venue is currently "Reliant Stadium"** on ESPN (venue 3891), the
  OSM object, AND the Wikipedia list — three independent live sources; the
  commonly assumed "NRG Stadium" was not confirmed by any of them.
- **PHX arena is "Mortgage Matchup Center"** per ESPN fullName (venue 1949)
  while ESPN's shortName field still says "Talking Stick Resort Arena" —
  stale-field data-quality trap for integrators.
- **Renamed venues verified in OSM under new names:** Rocket Arena (CLE),
  Xfinity Mobile Arena (PHI), Northwest Stadium (WAS), Huntington Bank
  Field (CLE-NFL), Acrisure Stadium (PIT), Paycor Stadium (CIN).
- **New stadiums:** Highmark Stadium (BUF, 2026) verified; future Titans
  (2027), Browns (2029), Commanders (2030), Bears/Broncos/Chiefs (2031)
  documented from the NFL list page.
- **ESPN venue objects carry NO coordinates** (name + city only) — the
  pipeline's travel-distance computation must source coordinates from the
  geo chain in this table, refreshed by the workflow.

## Integration notes

- File names are `<slug>__<sha256-12>` (salt: session id), Windows-safe;
  `python3 -m sh_14e309be verify` enforces the convention in-scope.
- Consumers should match on `team_abbr + league` and use `osm_url` /
  `wikipedia_page` as the per-row source links; rows lacking `osm_url`
  are flagged (only U.S. Bank Stadium — Wikipedia coordinates).
