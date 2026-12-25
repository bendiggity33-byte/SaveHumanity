# SaveHumanity — Self-Improving Research & Trading System (Kalshi DEMO only)

An autonomous research/trading pipeline: collect verified data → simulate full
games and player props → evaluate **10 validation gates per event (≥75% must
pass)** → standardized **1-unit confidence sizing** → execute on the **Kalshi
demo** account (never real money) → settle from verified finals → publish a
detailed trade-analysis report → feed results back into strategy suggestions.

Master index of every resource: **[SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md)**
Dashboard (GitHub Pages, after first deploy): https://bendiggity33-byte.github.io/SaveHumanity/

## ⚠️ Demo only
All trading targets Kalshi **demo** hosts with demo keys. Production hosts are
deliberately absent from the code. If credentials are missing, the system runs
in labelled paper mode and continues all other work.

## The hypothesis & method
See `docs/sh8b3f2a9c_f3539ed3_HYPOTHESIS_AND_SCIENTIFIC_METHOD.md`:
full-game simulation as the basis for entries; two independent estimators with
**disagreement as the headline confidence** (blend underneath, never headline
alone); home-court pinned to the measured home-win rate; market-anchored prior
weighted by out-of-sample log-loss; luck z-scores (refuse teams outside the
|z|≤2 noise band); rest/back-to-back/3-in-4 + travel from the official schedule;
injury impacts modelled only when quantified in source data.

## Validation gates (10 per event, ≥75% to trade)
G01 edge EV · G02 estimator agreement · G03 data freshness/provenance ·
G04 liquidity · G05 sample size · G06 luck band · G07 injury certainty ·
G08 sharp-move sanity (≥$0.10) · G09 out-of-sample skill · G10 risk/dedup.
With 10 gates, ≥8 must pass. Every candidate — accepted or rejected — logs
gate-by-gate reasoning in the TRADE ANALYSIS report.

## Quick start
```bash
python3 -m unittest discover -s tests -p "*test*.py" -v   # 18 tests, stdlib only
python3 system/sh8b3f2a9c_e08a1218_main.py run --paper    # collect→simulate→gate→paper-trade→report→dashboard
python3 system/sh8b3f2a9c_e08a1218_main.py auth-check     # read-only demo auth check (needs secrets)
python3 system/sh8b3f2a9c_e08a1218_main.py settle          # settle from verified finals only
python3 system/sh8b3f2a9c_e08a1218_main.py verify-ledger   # tamper-evident chain check
python3 system/sh8b3f2a9c_e08a1218_main.py track-live      # lightweight poll: price vs time, track until resolved yes/no
python3 system/sh8b3f2a9c_e08a1218_main.py ws-capture --seconds 30   # signed demo WebSocket capture (needs secrets)
python3 system/sh8b3f2a9c_e08a1218_main.py backfill --days 30        # verified-finals history for the estimators
python3 system/sh8b3f2a9c_e08a1218_main.py portfolio      # read-only demo balance/positions/fills snapshot
```
No third-party packages required (Ed25519 signing is pure-Python RFC 8032;
RSA keys use the openssl CLI). Runs on Python 3.11.

## Kalshi demo connection (GitHub Actions secrets)
Set repo secrets **`KALSHI_KEY_ID`** and **`KALSHI_PRIVATE_KEY`** (Ed25519 PEM
from demo.kalshi.co → Account & security → API Keys). The
`kalshi-auth-check` workflow runs a **read-only** balance check first.
Hosts: reads `https://external-api.read.demo.kalshi.co/trade-api/v2`,
writes `https://external-api.demo.kalshi.co/trade-api/v2`,
WS `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`.
Sources: https://docs.kalshi.com/getting_started/api_keys ·
https://docs.kalshi.com/getting_started/api_environments

## Automation (GitHub Actions)
- Daily research (collect→simulate→gate→trade→report, commits artifacts back)
- Live tracker every 15 min (price as a function of time; ≥$0.10 moves + news links)
- Settlement run daily 06:00 UTC (verified finals only)
- Auth check weekly + on demand · Pages deploy on push

## Dashboard surfaces (never mixed)
**Projection** surface = safe to publish now (probabilities, disagreement
headline, verified finals). **Bet** surface = gated only (gate-passed trades
with 1-unit sizing; rejections listed separately with reasons).

## Coverage
Sports: NBA, NFL, NCAA football, NCAA men's & women's basketball (full-game +
player props; daily parlays from players clearing lines 9+/10, priced with
measured/default copula rho next to the naive product).
Kalshi categories tracked for time–price research: weather, culture, crypto,
elections, politics, tech, science, mentions, economics, commodities, finance,
companies, perps, invest, sports.

## Parallel-agent coordination
Central board: GitHub Issue "Central coordination board" on this repo
(GitHub Projects extension unavailable here — see LIMITATIONS log L5).
Before starting: check the board, claim a task with your session ID + file
scope, never modify another agent's claimed files; shared outputs
(`data/ trading ledger, dashboard, SUPREME links`) are updated only by the
integration agent after verification. Stale claims (>60 min, no progress) may
be taken over with a handoff note. Current session: `arena/8b3f8f36-savehumanity`
(branch `arena/8b3f8f36-savehumanity`).

## File naming
All substantive files: `sh8b3f2a9c_<hash8>_<logical>.<ext>` (Windows-safe,
collision-proof vs parallel projects). Exceptions (platform-mandated):
README.md, SUPREME_MASTER_RESEARCH_LINKS.md, .gitignore, docs/index.html.
Manifest: `system/sh8b3f2a9c_399afa56_rename_manifest.py`.

## Limitations & flagged-for-review
See `docs/sh8b3f2a9c_a86a93dc_LIMITATIONS_AND_REVIEW_LOG.md` (15 tracked items,
including: set the two Kalshi demo secrets; first-live-run verifications;
stats.nba.com access; arena-coordinate sourcing; WebSocket client pending).
Flagged/unverified items never block publication — they are labelled.
