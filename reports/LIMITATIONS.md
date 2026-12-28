# LIMITATIONS & CONNECTED-TOOL REVIEW LOG

_Generated 2026-12-26 21:31:40Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Manual-review section: every connector/tool limit encountered, its impact, the workaround in place, and status. Items here do NOT block research — work continues around them.
| ID | Area | Issue | Impact | Workaround | Status |
|---|---|---|---|---|---|
| 1 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 2 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 3 | pipeline | seed mode uses SYNTHETIC data (fictional players) | provenance gate fails by design; projections only, no bets | run --mode live in GitHub Actions with official sources | open |
| 4 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 5 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 6 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 7 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 8 | sports_data | official NBA stats fetch failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 9 | kalshi | live auth failed: HTTP 429 GET /portfolio/balance: {"error":{"code":"too_many_requests","message":"too many requests"}} | market ingest skipped; sports ingest continues | verify secrets; demo hosts reachable only from Actions egress | open |
| 10 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 11 | sports_data | official NBA ingest failed: The read operation timed out | provenance gate will fail; projections only | retry from Actions; check stats.nba.com blocking/headers | open |
| 12 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 13 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 14 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 15 | sports_data | partial official ingest errors: ['nba_stats_traditional: The read operation timed out', 'nba_stats_opponent: The read operation timed out', 'nba_stats_advanced: The read operation timed out', 'player stats: The read operation timed out', 'team abbreviations: no TEAM_ABBREVIATION values in official payloads; Kalshi ticker linker will fall back to title matching only', 'scoreboard 2026-12-26: The read operation timed out', 'scoreboard 2026-12-25: The read operation timed out'] | affected feeds stale this cycle; parsed rows still provenance-valid | check stats.nba.com endpoint responses in Actions logs | open |

## Standing known limits (documented at build time)
- Sandbox egress allowlist blocks kalshi.com + official sports hosts (TLS reset observed 2026-12-25): live calls run in GitHub Actions; pipeline degrades gracefully offline.
- `gh` CLI in this environment has no `project` subcommand and Projects-classic GraphQL is deprecated: GitHub Issues + labels are the coordination board (see AGENT_COORDINATION.md).
- GitHub secrets cannot be listed with the sandbox token (403 Resource not accessible by integration): KALSHI_KEY_ID/KALSHI_PRIVATE_KEY presence is verified by the auth-check workflow result, not from here.
- GitHub Pages/Actions cron cannot poll per-second 24/7: price-time series is per-run ticks in Actions + optional long-running WS recorder job (see workflows).
- Pythagorean exponents, margin SDs, fatigue coefficients, fee_rate=7% are documented calibration inputs flagged VERIFY — re-estimate from official fills/finals before trusting live edges.
- Arena coordinates are city-center PROVISIONAL (verify) values pending a sourced arena table.
- Kalshi fee schedule and prop-market availability change over time; verify against current Kalshi docs before live placement.
- v2 exit thresholds ($0.10 stop, $0.30 take-profit, 50% hard stop) are pre-registered assumptions, not yet calibrated on live closes (zero live closes to date): calibrate from exit_evaluation ledger history before treating them as fitted.
- Official NBA parsers are unit-tested on faithful resultSets fixtures; the first live Actions payload may expose header drift (stats.nba.com changes shapes without notice) — parser failures degrade to seed-provenance=False, never to silent wrong data.
- Player season_sd and last-10 prop hit counts are unavailable from season aggregates: simulator falls back to sqrt(mean) SD and the 9-of-10 parlay builder needs a game-log feed that does not exist yet.
- scoreboardV2 team names resolved via TEAM_ID map built from the same run's team-stats pages; if that map misses an expansion/relocated team, the game row stores the numeric ID and simulation skips it (logged), rather than guessing a name.
- Thirty workflows accumulated from parallel sessions (many overlapping crons committing to the same branch). The canonical savehumanity cycle is .github/workflows/h<hash>__savehumanity_live_cycle.yml; owner consolidation of the rest is flagged here and in Issue #43, not performed unilaterally.
- Strategy IDs v1 (SH-STRAT-00x without -v2) remain frozen in preregistrations/ledger as history; reports may show both v1 and v2 signals across the transition. Never edit a frozen spec in place — version the ID.

## Session arena/e2f2e383 — 2026-12-26 (Actions-verified run)

Verified from GitHub Actions (the only place Kalshi demo and NBA endpoints are reachable):

- **Kalshi demo auth: PASS.** `kalshi-auth-check.yml` (run 52010077713) exited 0. The CLI returns 0 only on `AUTH OK` with a balance payload. Ed25519 signing works with the repo secrets.
- **Canonical live cycle: PASS** (run 52010415552). Unit tests, auth check, collect, full live pipeline, and ledger chain verification all succeeded. Output committed as `dc0c598`.
- **Outcome: 0 bets, 64 signals, 640 gate evaluations.** Gates blocked every bet, as designed. The blocker is that official NBA stats did not load: `stats.nba.com` timed out on every attempt from Actions. The PROVENANCE hard gate therefore fails, and the run is projections-only.
- **Source probe** (run 52011694663, `data/h7e0d2c9a441__source_probe.json`): ESPN NBA/NFL/NCAA scoreboards, standings, and injuries returned HTTP 200 with latencies under 200 ms. `stats.nba.com` scoreboard and leaguedash endpoints both hit read timeouts. `nba_official_injury` returned 403. `ncaa_stats` returned 403. The ESPN fallback is Tier-B and does not satisfy the official-only provenance gate.

### Incident: unrecorded demo order placed by the source probe

- The probe `scripts/hcd93882162b__probe_sources.py` used POST to test order schemas. One payload (`count_str_price_str`) returned success. That placed a real DEMO resting order (1 contract, $0.01 bid) that was never written to the trade ledger.
- **Remediation:** POST probes removed. Probe now has no order-placing code path.
- **Cleanup:** `scripts/cancel_probe_orders.py` ran as dry run, then with `--execute`. It cancelled exactly two orders matching the signature (price $0.01, 1 remaining contract, empty client_order_id):
  - `01a2b445-b930-7c6e-b456-542c5c6a15d4` (KXNBAGAME-26DEC29LACIND-LAC), cancelled, `reduced_by 1.00`
  - `01a2af3f-7020-791f-bbd6-2263b774894d` (KXNBAGAME-26DEC29MILOKC-OKC), cancelled, `reduced_by 1.00`
  - Audit logs: `data/order_hygiene/20261226T213652Z__cancel_probe_orders.json` (dry run), and the execute log in the same directory.

### Unattributed resting demo orders: NOT cancelled, needs manual review

The audit log lists these resting orders. They are not in the `trades` table (0 rows), and they do not match the probe signature, so I did not cancel them:

| order_id (prefix) | ticker | side/action | price | remaining | client_order_id |
|---|---|---|---|---|---|
| 01a2af72-a198… | KXNCAAFGAME-27JAN02OHIONDSU-OHIO | yes/buy | 0.21 | 11 | 5cb57f74b0fa7b8b |
| 01a2af72-9db0… | KXNCAAFGAME-26DEC28ARMYVT-VT | yes/buy | 0.58 | 4 | b2d2815174271240 |
| 01a2af72-9db0… | KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | yes/buy | 0.33 | 29 | 56b4d0658e238e62 |
| 01a2af4c-0e98… | KXNCAAFGAME-26DEC31FLANEB-NEB | yes/buy | 0.42 | 5 | 7381574b1e533cd1 |
| 01a2af4c-0e98… | KXNCAAFGAME-26DEC30LOUAUB-LOU | yes/buy | 0.31 | 7 | 9a62876dfceb9965 |
| 01a2ab0f-5b00… | KXNBAGAME-26DEC29MIADAL-DAL | yes/sell | 0.54 | 1 | probe-v2-no-1 |

- Six orders carry bot-style `client_order_id`s, which suggests a prior live run placed them. The DB `trades` table has zero rows, so the ledger does not record them. This is a trade-recording gap or a DB that was reset between runs. Either way it must be reconciled.
- `probe-v2-no-1` looks like a probe artifact, but no probe in this repo uses that name. Not attributed.
- **Action for the owner:** confirm whether these are intended demo positions. If not, cancel them using the same script with an extended signature. Do not cancel without reviewing the reasoning, because they may be valid strategy trades.

### Other limitations found

- `savehumanity/arena_d6aa/kalshi_client.py` `cancel_order` still uses the removed v1 path `/trade-api/v2/portfolio/orders/{id}`. Not used by the live pipeline (which uses `savehumanity/kalshi_client.py`), but it is a latent bug.
- GitHub will not dispatch a new workflow file until it is on the default branch. Workflows added on this branch can only be run by adding steps to existing workflows.
- `gh run view --log` and artifact downloads fail with EOF from the results receiver. Run status and step conclusions are still available through the API, but log text is not.
- Kalshi global open-market listing hits the 20-page cap every run (logged). Sports games are covered by per-series fetches (`KXNBAGAME`, `KXNFLGAME`, and others).

## Session arena/e2f2e383 — 2026-12-26 (second pass)

- **Official NBA CDN is blocked from Actions.** `cdn.nba.com` schedule and today's-scoreboard JSON both return HTTP 403 (response in 24–145 ms). This is an explicit block, not a timeout. Requests were not disguised to get past it. `stats.nba.com` (scoreboard, leaguedash, leaguestandings) still times out. Evidence: `data/h7e0d2c9a441__source_probe.json`, claim issue #168, comment on #105. Result: no Tier-A official source is currently reachable, so the provenance gate blocks bets.
- **GitHub Projects (v2) unavailable.** `createProjectV2` returns `Resource not accessible by integration`. The token lacks the `project` scope, and this `gh` has no `project` subcommand. GitHub Issues remain the coordination board (see `AGENT_COORDINATION.md`). Connector limitation, not resolved here. Owner action: add `project` scope to the GH token, or accept Issues as the board.
- **Geo-403 conflict (issue #110).** Issue #110 reports Kalshi sports trading blocked from the Actions runner in Washington. This session's Actions runs showed Kalshi market listing returning HTTP 200 (200 markets), and a demo order at 1 contract at $0.01 was accepted. Likely runner-region dependent. Recommend logging the runner region per run. Evidence comment posted on #110.
- **Provenance policy decision still open (issue #97).** Under Tier-A only, the pipeline makes 0 bets from Actions. Owner decision needed. This session did not change the policy.
- **Source probe fixed to be read-only.** Order POST probes were removed earlier this session; the probe now only issues GET requests and the hygiene step (dry-run by default).

## Session arena/e2f2e383 — 2026-12-26 (third pass: checkout recovery)

- **Workspace reset between sessions.** At the start of this session the local checkout was at base commit `e9af9f1` (main) with 46 modified and 8 untracked files, and had no local ref for `origin/arena/e2f2e383-savehumanity`. The remote branch (tip `85201ee`) held all prior work. Recovery: full backup of the working tree to a temporary directory outside the repo, then `git reset --hard origin/arena/e2f2e383-savehumanity` and `git clean -fd`. The modified files were regenerated outputs. The one substantive edit (probe POST removal) is already in the remote commits. Two untracked injury PDFs in the backup are already tracked on the remote. The backup is outside the repository and will not persist across sessions.
- **Order-hygiene audit trail verified.** `data/order_hygiene/` holds three logs: dry run (`213652Z`, 2 probe matches), execute (`213843Z`, both cancelled), and a later dry run (`214846Z`, 6 resting, 0 cancelled). The 6 unattributed resting orders remain open and are still listed for manual review.
- **Test suite re-verified** in a fresh venv from `requirements.txt` on the remote tip. All tests pass.
- **Open items unchanged:** provenance policy (#97), GitHub Projects scope (token lacks `project`), NBA official endpoints 403/timeout from Actions, claim #168 has no responses yet.

## Session arena/e2f2e383 — 2026-12-28 (collection pass)

- **Collect-only canonical cycle: PASS** (run 52195187184, commit `ca25b1f3`). Auth check, unit tests, price collection, and ledger verification all passed. No orders were placed (`full_pipeline=false`).
- **Price-tick growth:** 54,366 → 72,931 ticks across the session's runs. Breakdown by category in `reports/coverage/CATEGORY_COVERAGE__e2f2e383.md` (generated by `scripts/category_coverage_report.py`).
- **Coverage gap:** about 15% of ticks (300 series) are unclassified, mostly esports and non-US soccer totals. Classification rules need extending with evidence before they are reported as a category.
- **Sports orders remain blocked:** issue #110 (updated 2026-12-26 22:33 UTC) records that Kalshi DEMO returns 403 for sports markets from the Actions runner. This is a jurisdiction or account restriction. Sports trading stays off; the code breaker remains in place. Circumventing the restriction (runner-region changes, proxies) was not attempted.
- **Working-tree recovery again:** the checkout was reset to base `e9af9f1` at session start (shallow clone). Recovered with `git reset --hard origin/arena/e2f2e383-savehumanity` after a backup outside the repo. Backup is not persisted.
- **Open decisions (unchanged):** provenance Tier-B acceptance (#97), sports jurisdiction (#110), GitHub Projects `project` scope (no response on #168).

## Session arena/e2f2e383 — 2026-12-28 (status pass)

- **Decisions D1–D3 acknowledged** on issues #97 and #110 (comments 2026-12-28 05:32 UTC). The owner delegated the decisions; see `reports/DECISIONS__e2f2e383.md`.
- **Cross-agent evidence (issue #110, session arena/41d75d7f):** a read-only category probe lists 161,836 open demo markets. The documented-block categories (Sports, Elections, Politics, Mentions, Science and Technology) hold 66.1% of them. Eligibility of the other categories is not tested, because the probe is GET-only.
- **Still blocked on this branch:** official NBA data from Actions (403 and timeouts; Tier-A only), and the sports breaker, which needs the integration merge of `main` (40 conflicts in shared outputs).
- **Nothing else unblocked.** The remaining required work (trade analysis, ROI reports, weather study, pre-registrations, master links) needs official data or the integration merge.
