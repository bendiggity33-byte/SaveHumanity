# 09 — Official data sources & collection

All collectors store: source URL, retrieval timestamp (UTC), sha256, bytes —
and the refresh workflow rebuilds **only if the freshness+provenance gate passes**.

## NBA (wired)
- **Team stats ×3 (re-read each refresh, model inputs re-cut from all three):**
  stats.nba.com `leaguedashteamstats` with `MeasureType=Base` (traditional),
  `Opponent`, `Advanced`. URL templates in `config.NBA_STATS`.
  ⚠️ stats.nba.com may throttle/blank cloud IPs — failure is logged, gate fails closed.
- **Schedule:** `https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json`
  (configurable; verify filename variant on first successful fetch). Rest/B2B/3-in-4 computed from it.
- **Injury report:** official page
  `https://official.nba.com/nba-injury-report-{season}-season/` — every linked PDF is
  stored timestamped (`data/official/nba_injuries/`), indexed in
  `injury_reports_index.csv` with **report revision label + retrieval time**
  (shown in the dashboard Injuries banner), and diffed vs the previous set
  (new/superseded/unchanged by sha256; line-level diff when a PDF extractor is present).
- **Finals feed:** `data/official/games.csv` — exactly one row per game:
  `date, home/away teams, final score, quarter scores (q1..q4 × home/away), source_url, verified_final`.
  Settlement (`settle_from_official_finals`) fires only when `verified_final ∈ {1,true,yes}`.

## NFL / NCAA (loaders ready, feeds to wire — Limitation L7)
`load_games_csv` + settlement work for any league once an official CSV/JSON is
pointed at `data/official/`. Sources to use: NFL official schedule/stats pages,
NCAA official stats (stats.ncaa.org) / conference sites — record the exact URL +
retrieval hash per file; never scrape a scores site and call it "official".

## Player data
Current-season + career season values feed `prop_probability`
(last-10 window + career seasons for measured SD; simulation centre optionally
minutes/injury-adjusted). NBA: `playerCareerStats` via the same stats host
(in CI), NFL/NCAA: official game logs per above. Keep raw files timestamped;
re-cut inputs each refresh instead of editing history.
