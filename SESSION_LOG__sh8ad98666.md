# Session arena/8ad98666-savehumanity — multi-league market-coverage & readiness audit

**Status:** complete (offline, read-only). No orders placed. No network/Kalshi/ESPN/NWS calls.
**Branch:** `arena/8ad98666-savehumanity` (base `main@0138910`)
**Claim:** issue #305
**Files (session-isolated only):** `savehumanity/league_coverage__sh8ad98666.py` · `tests/test_league_coverage__sh8ad98666.py` · `reports/LEAGUE_COVERAGE__sh8ad98666.md` · `data/league_coverage/league_coverage__sh8ad98666.json` · this log

## What this session did
Built and ran a read-only audit of the stored canonical sports universe
(NBA, NFL, NCAA Football, NCAA Men's & Women's Basketball) covering: market storage (book quality, two-sided share, avg mid, per-series breakdown), signals (decision split, provenance split seed/real, gates, per-strategy counts), simulations (Estimator A/B/C non-null rates, final_home_win), games (status/verified mix), trades (status/source/unit totals, average entry price), resolutions (yes-rates), price ticks (rows/tickers span), plus a detection of same-event opposing-side resting/executed trades.

## Findings (evidence-backed, in the report)
1. NBA stores 13,793 markets with 19 BET signals and 19 trades; NFL/NCAAF/NCAA-MB/NCAA-WB store 5,529/633/664/631 markets but **zero** BET signals outside the stored SEED fixtures.
2. 112 of 243 stored signals are SEED-ticker fixtures (unlinked to real markets). Real tickers (131 signals) only ever appear in NBA.
3. All 19 BET signals are real-ticker KXNBAGAME; total 7.5 units; min EV $0.035, mean EV $0.085.
4. **Estimator C is unpopulated (0/56 rows)** in the stored simulations table — the headline Estimator-C backfill gap (cross-ref #300).
5. Two-sided book share: NBA 6.0%, NFL 8.0%, NCAAF 2.7%, NCAA-MB 0.9%, NCAA-WB 0.0%. All categories dominated by dead books.
6. Zero verified finals/external results in the stored DB.
7. Opposing-side same-event hold on KXNBAGAME-26DEC29MIADAL (1 executed MIA-yes 10 @ 0.47 + 1 resting DAL-no 5 @ 0.45 + 1 resting MIA-yes 5 @ 0.47) — flagged, not fixed (#298 owns the exposure/dup fix).

## Non-goals / explicit hand-offs
- No REST-routing, gate-threshold, settlement, or exposure fixes here — those are claimed by #294/#300/#296/#298/#297.
- No shared-file edits (file_registry, SUPREME_MASTER_RESEARCH_LINKS, dashboard, reports) — integration-owned.
- No order placement (sandbox egress blocked; Actions read-only verification is #294's scope).

## Verification
- 14 offline tests (`tests/test_league_coverage__sh8ad98666.py`): pure-fixture classification, read-only DB semantics, audit build, provenance split, gates/bet aggregates, trades/resolutions/ticks, rendered report contains, fixture canonical-DB smoke (verify size unchanged, read-only).
- `python3 -m savehumanity.league_coverage__sh8ad98666` runs in ~0.35s; output JSON + MD written.
- Full suite green at final commit: **1540 passed, 1 skipped, 4 xfailed, 5 xpassed**.

## Checkpoints for the next session
- `data/league_coverage/league_coverage__sh8ad98666.json` is the durable artifact; re-run to regenerate.
- If the read-host routing lands (#294), the same audit can be re-run after one canonical collect to refresh market/tick numbers — **not re-done online here** (sandbox egress blocked).
