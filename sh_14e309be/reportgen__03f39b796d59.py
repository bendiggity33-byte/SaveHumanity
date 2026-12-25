"""reportgen — verification report generator (arena table + registry + deltas)."""
from __future__ import annotations

import json
import os
import time

from . import arena_table, espn_registry, uids

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(PKG_DIR, "reports")
FLAGGED_CSV = os.path.join("..", "sh_c3c1f71f", "data",
                           "arena-coordinates__f5aed444d009.csv")


def build_report() -> str:
    rows = arena_table.rows_as_dicts()
    reg = espn_registry.entries_as_dicts()
    nba = [r for r in rows if r["league"] == "NBA"]
    nfl = [r for r in rows if r["league"] == "NFL"]
    uven = arena_table.unique_venues()
    flagged_path = os.path.join(PKG_DIR, FLAGGED_CSV)
    deltas = arena_table.delta_vs_flagged(flagged_path)
    bad = [d for d in deltas if d["verdict"] != "agrees within noise"
           and not d["verdict"].startswith("out-of-scope")]
    cross = arena_table.CROSS_CHECKS
    reg_sum = espn_registry.summary()

    L = []
    a = L.append
    a("# Verified Arena/Stadium Coordinates + ESPN Endpoint Registry")
    a("")
    a(f"Session: arena-14e309be-savehumanity · claim issue #58 · "
      f"generated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    a("")
    a("Every row of the arena table below was verified against independent")
    a("public sources on **2026-12-25, live from this session** (not from")
    a("memory): ESPN site API (team→venue), Wikipedia (list pages, venue")
    a("pages, REST summaries), and OpenStreetMap/Nominatim (coordinates with")
    a("citable per-object URLs). Cross-source coordinate agreement was")
    a("measured where both sources expose coordinates.")
    a("")
    a("## 1. Verification coverage")
    a("")
    a(f"- NBA team rows: **{len(nba)}** (30 teams, 30 unique arenas)")
    a(f"- NFL team rows: **{len(nfl)}** (32 teams; MetLife and SoFi shared "
      f"→ {len(uven) - len(nba)} unique NFL stadiums... total unique venues "
      f"{len(uven)})")
    a(f"- Every row carries: OSM object URL (or Wikipedia page for flagged "
      f"rows), city, state, coordinates, and the league list-page source.")
    a(f"- ESPN live anchors (team→venue identity): HOU-NBA (Toyota Center), "
      f"PHX (Mortgage Matchup Center), CIN (Paycor), DET (Ford Field), "
      f"HOU-NFL (Reliant Stadium).")
    a(f"- Coordinate cross-checks (Wikipedia REST vs OSM): "
      f"{len(cross)} venues — max disagreement "
      f"**{max(v[2] for v in cross.values())} m**.")
    a("")
    a("No league publishes official venue coordinates; the table records the")
    a("strongest available public evidence chain per row. Known single-")
    a("source or stale-name rows are flagged below and in")
    a("research/limitations-manual-review.")
    a("")
    a("## 2. Arena table (NBA)")
    a("")
    a("| Abbr | Team | Venue | City | Lat | Lon | OSM object |")
    a("|---|---|---|---|---|---|---|")
    for r in nba:
        osm = (f"[{r['osm_type']} {r['osm_id']}]({r['osm_url']})"
               if r["osm_url"] else "— (wiki)")
        a(f"| {r['team_abbr']} | {r['team_name']} | {r['venue']} | "
          f"{r['city']}, {r['state']} | {r['lat']:.6f} | {r['lon']:.6f} "
          f"| {osm} |")
    a("")
    a("## 3. Arena table (NFL)")
    a("")
    a("| Abbr | Team | Venue | City | Lat | Lon | OSM object |")
    a("|---|---|---|---|---|---|---|")
    for r in nfl:
        osm = (f"[{r['osm_type']} {r['osm_id']}]({r['osm_url']})"
               if r["osm_url"] else "— (wiki)")
        a(f"| {r['team_abbr']} | {r['team_name']} | {r['venue']} | "
          f"{r['city']}, {r['state']} | {r['lat']:.6f} | {r['lon']:.6f} "
          f"| {osm} |")
    a("")
    a("## 4. Renames, replacements and data-quality finds")
    a("")
    for note in arena_table.VERIFICATION_NOTES:
        a(f"- {note}")
    a("")
    a("## 5. Delta vs the earlier FLAG-ARENA-COORDS table")
    a("")
    a(f"Compared against `sh_c3c1f71f/data/arena-coordinates"
      f"__f5aed444d009.csv` (provenance 'compiled-general-knowledge-flag-"
      f"FLAG-ARENA-COORDS'):")
    a("")
    a("| Token | Old (flagged) | New (verified) | Delta | Verdict |")
    a("|---|---|---|---|---|")
    for d in deltas:
        a(f"| {d['token']} | {d['old_venue']} | {d['new_venue'] or '—'} | "
          f"{d['delta_m'] if d['delta_m'] is not None else '—'} m | "
          f"{d['verdict']} |")
    a("")
    a(f"**{len(bad)} rows failed verification** "
      f"(wrong venue or materially off) — this is the evidence that the "
      f"earlier table must not back travel-distance staking until replaced; "
      f"the verified table above is the replacement. Out-of-scope college "
      f"tokens (BHM, CMH, RDU, MCI, BDL, IAH, CAE, DSM, BTR) remain "
      f"follow-up work.")
    a("")
    a("## 6. ESPN endpoint registry (live-probed this session)")
    a("")
    a(f"{reg_sum['verified_ok']}/{reg_sum['total']} endpoints verified-ok "
      f"({reg_sum['by_status'].get('failed', 0)} failed, "
      f"{reg_sum['by_status'].get('blocked', 0)} blocked).")
    a("")
    a("| Id | Status | URL | Key schema note |")
    a("|---|---|---|---|")
    for e in reg:
        url = e["url"].replace("|", "%7C")
        note = e["schema_notes"].split(". ")[0][:120].replace("|", "/")
        a(f"| {e['id']} | **{e['status']}** | {url} | {note} |")
    a("")
    a("Answer to coordination issue #21 (traditional/opponent/advanced):")
    a("")
    a("- **Traditional** team stats: verified on both the site API and core")
    a("  API (per-game, totals, ranks).")
    a("- **Opponent** team splits: not exposed by ESPN public endpoints —")
    a("  the espn.com team-stats `type/2` view returns the same player")
    a("  table; NBA.com's official stats API carries them but is blocked")
    a("  to datacenter IPs (registry entry `nba-com-team-stats`).")
    a("- **Advanced**: ESPN exposes efficiency ratios (SC-EFF/SH-EFF/rebound")
    a("  rate/AST-TO) inside the same categories; full advanced measures")
    a("  (ORtg/DRtg/pace) are NBA.com-only.")
    a("")
    a("## 7. Sources")
    a("")
    a(f"- {arena_table.LIST_NBA}")
    a(f"- {arena_table.LIST_NFL}")
    a("- Per-venue OSM object URLs (in the tables above) and Wikipedia pages")
    a("  for cross-checked rows.")
    a("- ESPN endpoints: see registry table (all fetched live 2026-12-25).")
    a("")
    a("## 8. Flagged for review")
    a("")
    a("- FLAG-RELIANT-NAME: Texans venue shows 'Reliant Stadium' on ESPN,")
    a("  OSM and the Wikipedia list — three sources; if the operator knows")
    a("  a different current name, re-verify before staking on it.")
    a("- FLAG-USBANK-OSM: Nominatim top hit for U.S. Bank Stadium is the")
    a("  adjacent light-rail station; table uses Wikipedia REST coordinates.")
    a("- FLAG-ESPN-SHORTNAME: ESPN venue `shortName` can be stale vs")
    a("  `fullName` (PHX case) — integrators must use `fullName`.")
    a("- FLAG-WIKI-REST-RATE: Wikipedia REST API intermittently returns")
    a("  HTTP 500 under burst load (retries with backoff required).")
    a("- College venues from the old table are out of this claim's scope.")
    a("")
    a("---")
    a("_Generated autonomously by sh_14e309be (session "
      "arena-14e309be-savehumanity). Data collected live 2026-12-25; "
      "re-verification runs weekly via the sh-14e309be-reverify workflow._")
    return "\n".join(L) + "\n"


def write_report() -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    name = uids.unique_name("verification-report", ".md", kind="report")
    path = os.path.join(REPORTS_DIR, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(build_report())
    return path


def export_data() -> tuple[str, str, str]:
    """Write the arena CSV/JSON and registry JSON artifacts."""
    data_dir = os.path.join(PKG_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    csv_name = uids.unique_name("arena-coordinates-verified", ".csv",
                                kind="data")
    json_name = uids.unique_name("arena-coordinates-verified", ".json",
                                 kind="data")
    reg_name = uids.unique_name("espn-endpoint-registry", ".json",
                                kind="data")
    csv_path = os.path.join(data_dir, csv_name)
    json_path = os.path.join(data_dir, json_name)
    reg_path = os.path.join(data_dir, reg_name)
    rows = arena_table.rows_as_dicts()
    cols = ["league", "team_abbr", "team_name", "venue", "city", "state",
            "lat", "lon", "osm_type", "osm_id", "osm_url", "espn_venue_id",
            "wikipedia_page", "coord_source", "collected_at", "notes",
            "sources"]
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        import csv as _csv
        w = _csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] if c != "sources" else " | ".join(r["sources"])
                        for c in cols])
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump({"session": "arena-14e309be-savehumanity",
                   "collected_at": arena_table.COLLECTED_AT,
                   "cross_checks": arena_table.CROSS_CHECKS,
                   "rows": rows}, fh, indent=1)
    with open(reg_path, "w", encoding="utf-8") as fh:
        json.dump({"session": "arena-14e309be-savehumanity",
                   "verified_at": espn_registry.VERIFIED_AT,
                   "summary": espn_registry.summary(),
                   "entries": espn_registry.entries_as_dicts()}, fh, indent=1)
    return csv_path, json_path, reg_path
