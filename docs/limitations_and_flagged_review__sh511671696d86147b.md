# Limitations & Flagged for Review

> Manual-review section. Flagged items do **not** block publication of the
> dashboard/reports, but each one blocks the specific confidence claim noted.
> Owner: session `arena/814a7b9c-savehumanity` (2026-12-25).

## Connector / tool limitations encountered (and workarounds in use)
1. **Arena sandbox bash egress is allowlist-only** (github/pypi/npm). Direct
   curl to Kalshi demo and ESPN from bash fails (TLS reset). **Workaround used:**
   verified live snapshots fetched via the browser fetch tool and committed as
   `data/processed/seed_snapshot.json` with provenance; full live collection is
   delegated to GitHub Actions (open egress). *Resolve:* none needed in Actions.
2. **No Kalshi credentials exist in this sandbox environment.** Env check
   2026-12-25: `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` absent. Therefore **no demo
   order has been placed from here** — claiming otherwise would be fabrication.
   *Owner action:* create a **demo** Ed25519 keypair, add repo secrets (see
   `github_actions_secrets_setup` doc + Issue #210). Until then all records are
   honestly labelled `PAPER`/projection, and execution code is unit-tested +
   dry-run verified (`sent:false`).
3. **`gh project` subcommand unavailable** in this sandbox's gh build, and
   Projects v2 needs token scopes. **Workaround:** central coordination board
   mirrored in `docs/coordination_and_project_board__*.md` + GitHub Issues
   (#1–#4). Migrate the board to a GitHub Project when scopes allow.
4. **GitHub Pages** may require a one-time Settings → Pages → Source:
   “GitHub Actions” toggle by the repo owner; the deploy workflow is ready and
   will report clearly if disabled (Issue #210).

## Flagged for technical review (verify before trusting live execution)
5. **Kalshi order payload shape** (`count_fp`, `yes_price_dollars`, `client_order_id`)
   follows current v2 docs as implemented — **verify against the live demo docs
   and a $0.01 test order before the first `--execute-demo` run.** Signature
   string is `timestamp_ms + METHOD + path` (no query) per docs; the read-only
   auth-check workflow is the verification step and must pass first.
6. **Kalshi fee approximation** `ceil(0.07·C·p·(1−p))¢` — verify against the
   current fee schedule; fees directly affect G03/staking.
7. **ESPN statistics endpoints** for the three team-stat views
   (traditional/opponent/advanced) are attempted in order with failures logged
   (`team_statistics`) — confirm the surviving URL schema in Actions logs and
   pin it (Issue #21).
8. **Arena coordinates** are approximate arena pins sourced for the Wikipedia
   NBA arenas list; verify each pin before travel distance influences stakes
   (Issue #22). `src/core_stats__*.py:ARENA_COORDS`.
9. **Demo-market series tickers** for weather/crypto/politics/etc. in
   `SERIES` are starting points; Kalshi lists/renames series — each run logs
   per-series success/failure; prune dead tickers from logs (Issue #23).
10. **Parlay rho default 0.15** is an explicitly-labelled unmeasured shrinkage
    prior until paired game-log residuals ≥5 exist; copula price is always
    printed next to the naive product so nothing is hidden.
11. **HCA prior fallback:** with <20 verified finals the pipeline uses a 3.0-pt
    NBA prior **labelled `PRIOR_FALLBACK_UNMEASURED`** in logs/dashboard. It is
    replaced automatically by the pinned measured rate once finals accumulate.
    Estimator B (player MC) requires player season data; when unavailable,
    disagreement is `NA` — never invented.
12. **Injury PDF:** the pipeline archives timestamped JSON snapshots and diffs
    consecutive reports (status changes). If the league posts PDF-only reports
    for a league, the ESPN injuries feed is the fallback and the banner shows
    revision + retrieval times either way.

## Verified facts (checked against primary sources, 2026-12-25)
- ESPN NBA scoreboard: **San Antonio Spurs 93** (21,33,14,25) **@ New York Knicks 91**
  (18,24,19,30), Madison Square Garden, `STATUS_FINAL`, records SA 27–6 / NY 15–16.
  Source: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261225
- Kalshi demo `KXNBAGAME` open markets 2026-12-29 (MIL@OKC, HOU@LAL) listed
  2026-12-25T21:06:23Z with **$0.0000 prices, zero volume/OI** — correctly
  HARD-VETOED by G02 in the offline run. Source:
  https://external-api.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME&status=open&limit=3
- System tests: **19/19 unit tests pass**; offline pipeline run: 3 markets
  evaluated, 0 bets (hard veto), 3 rejections fully reasoned; synthetic backtest
  exercised 300 paper trades (labelled SYNTHETIC, not real performance).
