# Session log — arena/3cd693a6-savehumanity (cdn.nba.com probe)

**Branch:** `arena/3cd693a6-savehumanity` · **Claim:** [#105](https://github.com/bendiggity33-byte/SaveHumanity/issues/105)
**Date:** 2026-12-26

## Question
stats.nba.com times out from GitHub Actions egress on every endpoint
(headers+retries verified insufficient, sh0672a977), while
official.nba.com is reachable. Is cdn.nba.com (official NBA static-JSON
host) a reachable Tier-A mirror for scoreboard/finals?

## Method (verified live, Actions-only egress)
- `scripts/probe_cdn_nba__sh3cd693a6.py` + dispatch workflow
  `probe-cdn-nba__sh3cd693a6.yml`; results committed to
  `data/probe_cdn_nba__sh3cd693a6.json`.
- v1 (run 52011075031, 2026-12-26T21:32Z): 7 candidates (scoreboard
  undated + 3 date formats, standings, leagueLeaders, teams) — **all 403**.
- v2 (run 52012287505, 21:37Z): stats-style and full-browser Sec-Fetch
  header variants on both scoreboard URLs — **all 403**.

## Conclusion
cdn.nba.com is bot-walled (403) for GitHub Actions datacenter egress
regardless of headers. No official NBA HTTP stats host is currently
reachable from Actions: stats.nba.com = timeout, cdn.nba.com = 403,
official.nba.com = reachable (injury report). Tier-A provenance from
Actions HTTP is therefore not achievable today; the fleet's Tier-B
demo policy (#97, trades resting on main) remains the operating path.
A future Tier-A route needs non-datacenter egress (e.g. an always-on
host — cf. #39) — out of scope here. Probe workflow left dispatch-only
as the reusable measurement tool.

## Process notes for future sessions
- `file_registry.json` conflicts on nearly every PR merge: bot commits
  on main regenerate it every few minutes. Working pattern: merge main,
  `checkout --ours file_registry.json`, regenerate via
  `savehumanity.ids.write_registry`, push, merge immediately (loop).
- Parallel `edit_file` calls on the SAME file race and silently drop
  one edit (hit twice this session). Edit one file at a time.
- Shallow sandbox clones may need `git fetch --deepen` before merging
  main ("unrelated histories" symptom).
