# Limitations, tool constraints & flagged-for-review (manual review welcome)

Session arena-3c53ee4a · Updated 2026-12-25. Items marked FLAGGED do not block
the demo system; they block *live-verified claims* until resolved.

## Turn-2 updates (2026-12-25, later session)
- Our auth-check workflow DID run on push (Actions run 51848884388): steps
  checkout/setup/install all succeeded; the auth step itself failed.
  Exact cause unconfirmable from sandbox because run-log download returns
  EOF (`results-receiver.actions.githubusercontent.com` not egress-allowed).
  Most likely missing-secrets (exit 2), possibly signing. Fix shipped:
  auth-check now always writes `data/runtime/auth_check_result.json`, the
  workflow uploads it as an artifact and downgrades exit-2 to a warning.
- GitHub Projects: GraphQL read works (`projectsV2` list succeeds, currently
  empty on repo), but `createProjectV2` returns FORBIDDEN
  ("Resource not accessible by integration") — sandbox token lacks project
  scope. Board creation remains a maintainer action (issue #36, commented).
- Canonical `main` advanced via merge of arena/b6744936 (src/ layout);
  this pack intentionally stays isolated and does not edit canonical paths.
- `nba-refresh` now also writes verified per-game result rows (finals with
  quarter scores) — required before league params can be measured live.

## Sandbox / connector limitations encountered (with evidence)
1. **Egress allowlist** — sandbox reaches only github.com, codeload.github.com,
   api.github.com, registry.npmjs.org, pypi.org, files.pythonhosted.org.
   Direct probes 2026-12-25: `external-api.demo.kalshi.co`, `stats.nba.com`,
   `api.weather.gov`, `www.nba.com`, `docs.kalshi.com` all unreachable via curl.
   Consequence: live collection/trading runs in GitHub Actions; sandbox runs
   are labelled fixture/evaluate-only. Work continued locally (code, tests,
   fixture pipeline) — no step stopped the project.
2. **`gh project` unavailable** — installed gh 2.23 has no `project` subcommand
   (`gh project list` → "unknown command"); `gh issue view` default output also
   errors on deprecated Projects-classic GraphQL fields. Workaround used by all
   sessions: GitHub Issues as the coordination board (#1–#9). A Projects-v2
   board could not be verified from sandbox — FLAGGED for owner review.
3. **`gh secret list` → HTTP 403** ("Resource not accessible by integration"):
   whether `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` exist as repo secrets cannot be
   confirmed from sandbox. The auth-check workflow verifies them in CI and is
   the first run to enable. Secrets are never printed by our code.
4. **`fetch_page` on en.wikipedia.org → HTTP 500** (twice): arena coordinates
   could not be sourced in-sandbox. Design response: travel features require a
   provenance-carrying coordinate CSV; missing = visibly missing (gate-visible).
5. **No `cryptography` in base image** — installed into a local venv for tests;
   CI installs from requirements.txt. Core logic is stdlib-only regardless.

## FLAGGED — verify before any live-verified claim
- **F1 Kalshi V2 orders**: `/portfolio/events/orders` shape verified against
  official docs + Nov-2026 V2 notes (side bid/ask on YES leg, dollar-string
  price 4dp, count string, required time_in_force/self_trade_prevention_type,
  client_order_id idempotency). Legacy `/portfolio/orders` POST reportedly 410.
  Still requires one successful demo auth-check + first demo fill to confirm.
- **F2 Fee model**: `fee = 0.07·C·p·(1−p)` is a documented assumption, not yet
  calibrated against realised demo fills (IMP-01).
- **F3 NBA opponent-stats MeasureType**: `Opponent` follows the known stats-API
  convention; if the endpoint rejects it, collector logs failure and the
  opponent cut stays missing (by design). FLAGGED unverified-live.
- **F4 NBA CDN 403s**: cdn.nba.com bot management frequently 403s data-center
  IPs (publicly documented). Collectors fail closed with provenance of the
  failure; GitHub-hosted runners may hit the same wall — owner may need a
  long-running self-hosted/workstation collector later.
  **Turn-13 runner probe (run 52240521409, evidence on issue #9)**: cdn.nba.com
  schedule+scoreboard = HTTP 403 from runners; stats.nba.com = read timeout.
  BUT official.nba.com injury page = **200 (207KB) with browser UA** (research
  UA gets TLS-reset) — injuries collector now sends browser headers; next
  refresh run verifies end-to-end. ESPN scoreboards (NBA/NFL/NCAAF/NCAAM/
  NCAAW) all 200 from runners; completed-game competitors carry linescores
  (parser now extracts periods; rows stay verified=False).
- **F5 Market→fixture mapping**: "yes = home team wins" is a mapping
  assumption that must be verified per Kalshi series (series rules text)
  before demo orders reference generated tickers. G10 requires explicit
  settlement-rule clarity per candidate.
- **F6 NFL/NCAA feeds**: official machine-readable feeds not yet parsed
  reliably; those leagues stay projection-only (G1 fails closed).
- **F7 Negative-ρ parlay copula**: equicorrelated Gaussian copula is floored
  at independence for ρ<0 (conservative direction documented in code).
- **F8 24/7 WebSocket**: GitHub-hosted runners cannot hold a persistent
  socket; scheduled 15-min polling is the deployed tracker, WS tracker code
  ships for long-running hosts (documented deployment option).
- **F9 GitHub Pages**: branch folders other than `/` or `/docs` cannot be
  Pages sources; this session ships a staging artifact for the integration
  agent (#5) to publish canonically. FLAGGED as integration task.
- **F10 Threshold reading**: "allow up to 75% gates passed" is implemented as
  *floor* 75% (≥8/10 with mandatory gates). If the owner meant a cap or a
  different floor, it's one config value + new preregistration version.

## Permanent guardrails (by design, not limitations)
- DEMO hosts only — client construction refuses non-demo hosts.
- No secrets in repo, logs, reports, or commit messages.
- Synthetic fixture data is always labelled; nothing synthetic is presented
  as verified market/statistical evidence.

## Turn-3 live evidence (Actions, 2026-12-25)
- Auth-check PASSED (run 51849889455) after DER/base64 loader fix: demo secrets
  exist and Ed25519 signing verifies read-only. No orders placed by design.
- Collect loop runs on branch push (run 51850548723 etc.); bot commits back
  ticks/reports/decisions. Findings (data/runtime/findings.json):
  NBA schedule HTTP 403 + injury page HTTP 403 from GitHub-hosted runners
  (F4 confirmed live), markets fetched=1000 usable_priced=23 (demo book is
  mostly 0.00/1.00 placeholders), params unmeasured (0 verified finals).
- Mitigations shipped: file-backed results feed (accumulates across runs),
  ESPN scoreboard fallback for fixtures/finals at verified=False
  (projections only; G1/settlement stay closed). Ratings still require the
  official NBA feed — a self-hosted/workstation collector is the durable fix.

## Turn-4/5 live evidence (Actions, 2026-12-25)
- stats.nba.com ALSO unreachable from runners (scoreboardv3 + team-stats
  timeouts, run 51859778902: ratings=0 via stats host). F4 durable fix
  remains a non-runner collector; ESPN path is projections-only.
- Weather discovery SOLVED (raw-payload forensics): demo `/markets` rows
  carry NO category/series_ticker (empty x1000); category/series live on
  events, and the events list does not nest markets. Working joins:
  (a) GET /events/{ticker} detail (markets = sibling of `event`), and
  (b) direct series pulls GET /markets?series_ticker=KXHIGH* (12 markets
  each for CHI/MIA/LAX). Result run 51862508484: weather_markets=51,
  NWS snapshots written for new-york/chicago/miami/los-angeles with
  provenance + sha256. Revision diffs/lag evidence accumulate from the
  NEXT runs (first snapshots have nothing to diff against yet).
- Remaining weather limits (honest): city resolution is title/rules text
  heuristic; climate-novelty markets (KXWARMING, KXERUPTSUPER,
  KXEARTHQUAKECALIFORNIA) correctly decline city mapping. ESPN finals
  persist in the results feed at verified=False; league params still
  unmeasured (0 verified finals) so no candidate can pass G3 honestly yet.

## Turn-6 weather evidence machinery (2026-12-25)
- Revision diffs are no longer counted-and-discarded: appended to
  `data/weather/revisions.jsonl`; per-market material probability
  revisions (|shift|>=0.08, preregistered) logged to
  `revision_events.jsonl` with real old/new probs; lag half-reaction is
  re-measured every run over logged events (measured=0 until stored
  ticks span the event+6h window — event time = retrieval time, flagged).
- Real KXHIGH subtitle formats captured live: '52° or above', '43° or
  below', '50° to 51°'. Ticker codes do NOT equal thresholds (T51 text is
  52°), so bounds are parsed from subtitle/rules text only; interval
  brackets use P(lo<=obs<hi) under Normal(forecast, sd=3.5F config).
- `model_probs.jsonl` now tracks model prob vs contemporaneous market
  mid per market per run; `score_weather_probs` joins resolved outcomes
  (gate G5 feeder): needs n>=20 resolved tracked markets before any
  weather candidate can pass G5 honestly. Demo markets resolve slowly;
  accumulation is the bottleneck, not code.
- Still config assumptions (flagged): forecast-error sd=3.5F, revision
  threshold 0.08, city centroids, retrieval-time event approximation.

## Turn-7 live evidence (Actions runs 52010126560/52010147498, 2026-12-26)
- Weather candidates evaluated live: 32/run (5 revision signals), 30 persisted
  with full 10-gate reasoning; bankroll_ok=true and prereg_ok=true confirmed
  in-run. allows_trade=0 — correctly blocked by the G5 strategy-mandatory
  supplement (oos n=0). 21 candidates passed the global 75% rule on
  standing-evaluation kind (never executable by prereg design).
- 453 material revision events logged from the Dec25→Dec26 forecast move;
  lag re-measurement begins once stored ticks span event+6h.
- Run 52010126560's weather-track step produced NO output (silent death
  behind the workflow `|| echo` guard; root cause unconfirmed — possibly
  transient runner/network). Mitigation shipped: traceback-logging crash
  guard around track_weather + report/finding persistence on any crash.
  Flagged here for manual review if it recurs.
- Seal policy bug found live: standing evaluations were sealed as picks
  (21 seals). Fixed: only revision-signal gate-passers seal, hash-deduped.
  Pre-fix seals remain in the ledger (tamper-evident: never rewritten);
  they are identifiable by payload kind=standing_evaluation.
- EV/$1 extremes at penny-priced brackets (e.g. 78.9 at ask~0.01) are
  arithmetically correct per staking formula but not scalable — G6 mid>0.01
  floor is the only guard; flagged for future size-aware edge capping.
  **Resolved turn-12**: sizing now floors the effective price at $0.10 for
  the EV ladder/Kelly cap and caps contracts/order at 2,000 (stake
  recomputed); records carry both true-price and sizing EV; leaderboards
  rank on sizing EV. Mid-priced sizing unchanged (tests/test_turn12.py).

## Turn-8 fixes + OOS baseline (2026-12-26, live)
- **CRITICAL BUG FIXED**: pack `.gitignore` excluded `data/runtime/*.db`,
  so the SQLite store (ticks/findings/gate_reports/orders) reset EVERY run —
  cross-run tick accumulation, lag windows, and sharp-move detection were
  structurally impossible. Now tracked (249,856 bytes first bot commit);
  verified live: ticks 1100→2200 across consecutive runs, findings accumulate.
- **HTTP 429 on GET /events** killed the whole discovery try-block in run
  52013851236 (series + settled pulls never ran). Fixed three ways: per-stage
  try isolation (events discovery vs series/settled discovery), GET-only 429
  backoff retry in the Kalshi client (POSTs never auto-retried), and the
  findings.json export now keeps the newest 500 rows (head-truncation would
  have dropped newest findings once DB accumulation began).
- **Settled-market outcome joins live**: 200 settled weather markets pulled;
  OOS scoring (gate G5 feeder) now has **n=36 resolved tracked probs**:
  model log-loss **0.585** vs market-mid **0.231** (Brier 0.114 vs 0.069).
  Honest read: the config-sd (3.5°F) Normal model at decision time is much
  worse than the market — G5 correctly blocks weather execution on BOTH
  sample-size grounds (now satisfied) and performance grounds. Caveats:
  rows include repeated tracking of the same market across runs (correlated,
  effective independent n < 36); sd is an uncalibrated config assumption
  → IMP-06 (per-city sd calibration from station observations).

## Turn-9 OOS diagnosis (2026-12-28 live run, n=168 joined rows)
- Variant scoring: all-rows diff +0.69 log-loss (model 0.967 vs market 0.275);
  latest-per-market diff +0.585 (n=48). **By direction: 'above' brackets
  diff −0.086 (model BEATS market, n=40); 'below' diff +1.98 (n=32);
  interval diff +0.585 (n=96).** By lead: <12h +0.68, 12–36h +0.74.
- Root-cause hypothesis (falsifiable, testing now): daily-high/low markets
  settle on the day's EXTREME temperature, but decision probs used the
  single hourpoint temperature at expiry — afternoon temp for a 5am daily
  low ('below' brackets) is systematically wrong. Daily-extreme aggregates
  now recorded per prob row (forecast_day_max_f/min_f); daymax variant
  scoring begins once post-fix rows resolve. If below/interval diffs do
  not collapse under day-extreme recomputation, the hypothesis dies and
  sd calibration (IMP-06) becomes primary.
- IMP-06 design verified online: `GET api.weather.gov/stations/{id}/observations`
  (7-day retention, fits rolling accumulation); stations KNYC/KMDW/KMIA/KLAX
  for our cities; CLI final reports issue ~1–8am LST next day; NCEI
  daily-summaries (no key) for longer history if needed.
- Full seal→settle lifecycle verified live: 8 sealed picks settlement-checked
  in the ledger (hash_ok + sealed_before_tip all true; 4 won). 200 outcomes
  persisted to data/weather/outcomes.jsonl.

## Turn-11 calibration coverage flaw caught live + fixed (2026-12-28)
- Turn-10's first live calibration rows (4, for local date 2026-12-27) were
  computed from snapshots issued AFTER most of that day had passed, so the
  "forecast day max" covered evening hours only (LA: fc max 56°F vs observed
  71.6°F, err −15.6°F — an artifact of coverage, not forecast skill).
  Pattern across cities (fc_day_max ≈ fc_day_min on partial coverage) made
  the flaw identifiable from the rows themselves.
- Fix: `forecast_extremes.jsonl` ledger records FULL-DAY forecast extremes
  (≥20 hourly points) at issue time; calibration joins completed observed
  days only against PRIOR-issue ledger rows. Legacy partial-coverage rows
  stay in calibration.jsonl for provenance but are excluded from
  calibration_stats and do not block correct rows. First valid joins are
  expected from runs after 2026-12-28 (ledger starts accumulating then).
- daymax_latest OOS variant still n=0 at turn-10 wrap: 84 post-fix prob
  rows carry day aggregates but none had resolved yet (Dec-28 markets
  settle end of local day). Evidence gate unchanged: prereg v3 only after
  n≥20 resolved-with-aggregates.
