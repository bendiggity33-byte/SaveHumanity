# Limitations & flagged-for-review — session sh670aea0a (2026-12-28)

Scoped companion to `LIMITATIONS_AND_FLAGGED_REVIEW.md` (shared file; this
session did not edit it to avoid write conflicts with parallel agents
#255/#256/#257). Integration agent: please merge L1–L8 below into the shared
log. Nothing here blocks the published reports; every item is either worked
around or carried as an open question (Q1–Q16 in the main report).

## Limitations hit this session (with evidence)

| # | Limitation | Evidence (this session) | Workaround / status |
|---|---|---|---|
| L1 | Sandbox egress reaches only github.com + package registries. Kalshi demo, ESPN, weather.gov, cdn.nba.com all fail. | `curl` probes 2026-12-28: demo.kalshi.co HTTP 000, site.api.espn.com HTTP 000, api.weather.gov HTTP 000, cdn.nba.com HTTP 000; api.github.com HTTP 200. | All live figures come from the committed canonical DB snapshot (Actions-collected). Live refresh remains the scheduled canonical workflow's job (auth → refresh → freshness/provenance gates → rebuild). |
| L2 | No Kalshi demo credentials in this sandbox environment. | `python -m savehumanity --mode auth-check` on a DB copy → `authenticated:false`, "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (expected as GitHub Actions secrets); live trading skipped", exit 0, no order attempted. | Read-only-first protocol verified locally; the same command runs with secrets in Actions (canonical ledger already records 23 auth_check entries). `gh secret list` is 403 for this token (historical L5), but merged main now carries Actions evidence: `data/sh-arena8804f45e-auth-check-result.json` = `status: ok` on `/portfolio/balance` at 2026-12-28T06:33Z (session sh9531e0ea). Secrets exist and authenticate from Actions; they are simply absent from this sandbox. **Owner action if Actions auth ever fails: Settings → Secrets → Actions → KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (demo Ed25519 pair).** |
| L3 | 8 of 10 canonical demo orders are `resting` with no fill/status sync, so realized performance is unknowable for them. | trades table: 2 closed (PnL −$1.25, +$0.66), 8 resting; historical note L18 records demo Sports geo-block 403s on this account. | Carried as Q1 with exact reconciliation procedure (client_order_id → Kalshi order id → status). No PnL is claimed for resting rows anywhere in this session's outputs. |
| L4 | No live settlement labels: `settlements` and `market_resolutions` are empty, every `games.verified=0`. | Table counts in payload; only finals are 2 SEED games with no attached signals (calibration n=0). | Calibration/gate-threshold claims are explicitly not made live. Settlement rule frozen in the preregistration amendment (verified finals only). Q2. |
| L5 | Player props and weather revisions are seed-only. | players: 60/60 `SEED_SYNTHETIC`; player_game_stats: 0 rows; weather_revisions exist only for `KXHIGH-SEED-DEMO`. Real Weather markets: 120 with ticks, 0 revisions. | Props/parlays/weather event-study presented as labelled method demos, never as betting evidence. Live paths specified (Q3, Q4). The assumed rho=0.30 sensitivity is labelled ASSUMED; measured rho is computed only on the synthetic SAMPLE logs. |
| L6 | Retained ticks are too sparse around exits to replay exit rules. | Exit counterfactual: trade #1 has 1 post-entry tick; guard changes 0 first-exits on stored ticks. | Penny-guard retention justified by recorded exit arithmetic, stated as such. Q16 asks for open-position tick retention. |
| L7 | Two systems of record (canonical `savehumanity/` vs legacy `src/` tree) with different portfolios and estimator-B semantics. | Canonical: 10 trades, −$0.59 realized. Legacy `data/h1c335ebb9f3__portfolio.json`: 16 settled, −$0.98, win rate 0.3125. Legacy Estimator B blends the market prior and repeats 0.6378 in 2/12 sims. | This session reports canonical figures only and flags the blend risk as Q5. Retiring the legacy tree is an owner/integration decision; no legacy files were modified. |
| L8 | GitHub Pages publishes only `docs/` from `main`. | `.github/workflows/pages.yml` (path: docs). | This session's dashboard is committed both at `sh_670aea0a/sh670aea0a__dashboard.html` (source of truth) and `docs/sh670aea0a__dashboard.html` (unique name, no overwrite) so it goes live on merge with no integration step. Until merge, the branch preview serves it. |

## Connector / tool limits (manual-review notes)

- **GitHub Projects v2**: token lacks project scope historically (shared log
  L4). Coordination therefore uses the JSON board
  (`data/h04781b50083__coordination_board.json`) + claim issues. This session
  claimed scope as issue #259 before writing code.
- **Web search** was used once to verify Kalshi demo facts against official
  docs (demo base `https://external-api.demo.kalshi.co/trade-api/v2`,
  Ed25519/RSA-PSS dual signing, path-without-query signing rule, 30s
  timestamp tolerance, demo WS host). Citations are in the session log.
  No other external facts were taken from search snippets.
- **Actions cron** cannot hold a 24/7 WebSocket (historical L6 stands);
  polling + short WS dispatch remains the live path. This session added no
  new workflow: the consolidated canonical workflow already implements
  tests → read-only auth → collect/live → settle → exits → reports under a
  single write-serialized concurrency group, and duplicate workflows are
  the known fleet defect (shared log L13/L17).

## Flagged for review (unverified — do not treat as verified)

1. **Fee rate 0.07** on price×(1−price) is an assumption in canonical
   config; reconcile against demo `fees_paid` per fill (Q8).
2. **FALLBACK home-win rates / Pythagorean exponents / margin SDs** are
   literature approximations pending recomputation from official
   traditional + opponent + advanced pages (Q13; shared log flagged #2).
3. **Arena coordinates** travel miles — verify against official arena
   addresses before operational use (shared log flagged #1).
4. **Assumed copula rho = 0.30** in the parlay sensitivity — replaced by the
   measured-rho path as soon as `player_game_stats` exists (Q3).
5. **Sample player logs** (`data/sample_player_logs__sh-84eb2b0337ee94c1.json`)
   are synthetic by their own label; the rho measured on them demonstrates
   method only.
6. **Negative seconds_to_close** (29 ticks) and mean-|Δmid| outliers in the
   time-price buckets indicate collector defects to fix at ingestion (Q10).
7. **Price-move news URLs**: 21 of 4,242 moves carry URLs in the DB
   (`news_status` otherwise NO_NEWS_FOUND) — jump attribution is mostly
   missing (Q9). This session did not invent news links for any jump.
