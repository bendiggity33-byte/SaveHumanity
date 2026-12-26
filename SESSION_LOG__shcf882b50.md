# Session sh_cf882b50 — log

Branch: `arena/cf882b50-savehumanity` (from 6469fa1) · Claim: issue #127
(`status:in-progress` → `status:needs-review` on PR) · Date: 2026-12-26

## Scope (non-overlapping)
Read-only, branch-local analysis pack: >=$0.10 price-jump news investigation,
2026-12-26 slate price×time report, weather-series coverage audit.
No canonical `savehumanity/` edits (defects #108–#111 owned by #122/#123;
registry test by #90; Tier-B by #116; CDN by #105/#112; injury-flow by #118).
DB opened `mode=ro`. No shared outputs hand-edited (registry regenerated
mechanically via `savehumanity.ids.write_registry`, as PR #91 did).

## Baseline verification
- `/tmp/shvenv` venv (outside repo) + `pip install -r requirements.txt`.
- Full suite at base commit: all passing (568 tests, 3 xfail/strict-marked).
- A repo-local `.arena-venv/` first broke `test_file_registry_parses…`:
  `build_registry` skip_dirs lacks venv patterns beyond `.venv`.
  → `.gitignore` now covers `.arena-venv/` + `venv/`; ids.py gap flagged
  for integration owner (#90) in the report §8. Not fixed in canonical code
  (scope owned elsewhere).

## Findings (scripts/sh_cf882b50__jump_slate_weather_analysis.py)
1. Stored `price_moves` feed is 75% artifact: 3,186/4,231 rows have
   `from_price=0.00` (empty 0/0 book → first priced tick); `bid=0/ask=1`
   placeholder ticks create mid=0.50 ghosts (limitation S15). LINKED rows
   (21) reuse stale `from_price=0.58` and opaque Google News redirects.
2. Recomputed from valid books only (0<bid≤ask<1, spread≤$0.10):
   **52 jump ticks / 40 clusters**. Top clusters all verified against news:
   PHI@LAL (23-9 Q3 run, 126-104), OKC@MIN (Q4 takeover, 114-107),
   BUF@DEN (DEN 20-17 → Allen 46yd TD 1:10 left, 24-20), plus mirrors.
   Sources cited in report table (ESPN/CBS/Reuters/Bills.com, searched
   2026-12-26). Remaining clusters are same-game prop repricings.
3. Time×price: `seconds_to_close` is to market close (1–3 days out), so
   in-play jumps sit at 160k–210k s. Mean |Δmid| falls with s2c
   (24–72h: $0.00235 vs >72h: $0.00184); near-close buckets are ~empty
   (n≤126, unchanged repeated quotes). Valid-book ticks cap at 40/ticker.
4. Slate 2026-12-26: 30 full-game markets (8 NBA, 5 NCAAF, 2 NFL) with
   latest-tick bid/ask/mid/last + seconds-to-close; 378–719 prop markets
   per NBA event. `players.last10_over_counts` is `{}` for all 60
   SEED_SYNTHETIC rows and `player_game_stats` is empty → 9-of-10 parlay
   research blocked on real player logs (flagged, not faked).
5. Weather: 120 real markets (10 non-US cities × high/low × 6 buckets);
   forecast revisions exist ONLY for `KXHIGH-SEED-DEMO`; actuals = 0 rows.
   Live check (Kalshi demo GET, 21:23Z): Tokyo RJTT Dec 26 closed,
   unresolved, settlement source = **The Weather Company**, not NWS.

## Live-access limits (honest)
Sandbox bash egress blocks kalshi.com/stats.nba.com/NWS (allowlist).
Live reads used the fetch tool (Kalshi demo markets GET, ESPN scoreboard
API) at 2026-12-26T21:23Z; no demo orders placed from sandbox. Canonical
execution remains the Actions cycle with repo secrets (#37/#30).

## Files
- `scripts/sh_cf882b50__jump_slate_weather_analysis.py` (stdlib, read-only)
- `reports/JUMP_NEWS_SLATE_WEATHER__sh_cf882b50.md` (main deliverable)
- `data/sh_cf882b50__jump_slate_weather.json`
- `docs/sh_cf882b50__jump_slate_weather.html` (projection-surface page)
- `tests/test_sh_cf882b50__analysis.py` (5 tests)
- `.gitignore` (+`.arena-venv/`, `venv/`), `file_registry.json` (regen)

## Verification
- `pytest tests/test_sh_cf882b50__analysis.py` — 5 passed.
- `pytest tests/` full suite after registry regen — see PR checks.
- Re-run: `/tmp/shvenv/bin/python scripts/sh_cf882b50__jump_slate_weather_analysis.py`
