# LIMITATIONS & FLAG FOR REVIEW LOG

Manual-review items. Nothing here blocks the pipeline; each item either
auto-degrades (logged, other work continues) or is gated.

| # | Limitation | Evidence / source | Handling | Status |
|---|---|---|---|---|
| L1 | This sandbox's egress is allowlist-only (github/pypi/npm). Direct calls to Kalshi, ESPN, NBA, NWS fail TLS from here (`curl` SSL_ERROR_SYSCALL, 2026-12-25). | Local run: collection_ok = 0/9 | Live collection runs in GitHub Actions (full egress). Local runs use the labelled bundled snapshot. Endpoint reachability was verified via the fetch tool instead (ESPN scoreboard + Kalshi demo markets returned real JSON, 2026-12-25). | Open — verify first Actions run |
| L2 | GitHub Actions secrets `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` could not be listed from this session (`gh secret list` → HTTP 403 Resource not accessible by integration). | gh output 2026-12-25 | User must set both secrets in repo Settings → Secrets → Actions (DEMO key pair from demo.kalshi.co → Account → API Keys, Ed25519). Auth-check workflow is read-only first. | **Action needed by user** |
| L3 | Ed25519 pure-Python signer tested for shape/determinism locally, NOT yet against Kalshi's server. | Unit test `test_ed25519_sign_roundtrip_shape` | First auth-check run verifies; RSA fallback via openssl CLI. Signature recipe per official docs (timestamp+METHOD+path, no query). | Open — verify on first auth-check |
| L4 | Kalshi order payload fields evolve (`count_fp`/`price_dollars` vs legacy ints). Client sends both forms. | docs.kalshi.com quick-start (accessed 2026-12-25) | Before first live demo order, compare payload vs current OpenAPI; dry-run mode exercises payload safely. | Open — verify in Actions |
| L5 | `gh project` extension unavailable in this environment; GitHub Projects board could not be created/listed. | `gh project list` → unknown command | Fallback coordination: central GitHub Issue + agent claim protocol in README + this log. Replace with a Project when extension/scopes available. | Open |
| L6 | ESPN public JSON is unofficial (no SLA). Used for schedule/finals with source URL recorded per game. | site.api.espn.com | Settlement requires completed + both scores + linescores; prefer league-official feeds when adapters are added. | Flagged |
| L7 | stats.nba.com (traditional/opponent/advanced pages) commonly 403s datacenter IPs. Three-page re-cut of model inputs not yet live-verified. | Adapter logs failures honestly | Attempt logged each run; ESPN + fixture fallback. Manual review: add residential-proxy-free official source or NBA API keys. | Open |
| L8 | Arena coordinates are city-centre approximations. | arena_coordinates.json provenance | Travel distance is informative/regime-flagged, not yet a hard bet gate. Replace with sourced venue coordinates (e.g. OpenStreetMap nodes). | Flagged |
| L9 | NBA injury PDF diff uses regex over raw (compressed) PDF bytes — may under-report status lines. | fetch_nba_injury_pdfs note | PDFs stored with sha + timestamp regardless; diff marked best-effort. Improve with a real PDF text extractor. | Flagged |
| L10 | NFL Dec 25 GB score was not in the fetched chunk (only CHI 21 + linescores [7,0,7,7] seen). | ESPN NFL scoreboard fetch 2026-12-25 | Stored as null; settlement blocked until verified. No score invented. | Open — backfill on next collect |
| L11 | Kalshi series tickers (KXNBAGAME, KXNFL, KXCFB, KXCBB…) are search-sourced candidates. | Web search 2026-12-25 | Collectors use `/series` discovery-first; candidates are fallbacks. | Flagged |
| L12 | WebSocket live streaming NOT yet wired (REST candlestick polling implemented). Signed WS handshake per docs: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2 | kalshi_client constants | 15-min Actions tracker covers price-vs-time; add WS client for tick-level tracking. | Open |
| L13 | Historical training data: live backfill is today-only scoreboards + snapshot. Elo/Stats need rolling history. | collect_all | Actions daily runs accumulate results in data/ (append). Bootstrap longer history via dated scoreboard fetches. | Open |
| L14 | Default copula rho=0.30 and parlay rho are assumptions until measured (Q2). | simulation.py | Naive product always printed beside correlated price. | Flagged |
| L16 | GitHub Pages environment protection blocks deploys from non-default branches ("Branch arena/… is not allowed to deploy to github-pages", verified in Actions runs 51848629921/51848646157, 2026-12-25). | gh run view | Dashboard will deploy from `main` after merge (pages workflow verified valid — it evaluated and reached the environment gate). Local preview server works meanwhile. | Resolved by merge |
| L17 | GitHub only registers/evaluates workflows on non-default branches when they carry push/PR triggers; schedule/dispatch-only workflows register after merge to main. | gh workflow list 2026-12-25 | Auth-check given a safe read-only push trigger so it registers on the working branch; daily/live/settle register on merge. Workflow YAML itself validated via Pages/dispatch runs. | Documented |
| L18 | Parallel agents are actively working on sibling branches (arena/0ce80721, arena/814a7b9c, arena/37e08203, arena/d6aa0ec7, arena/681a0b3d, arena/b6744936…; PR #34 merged to main during this session). | gh run list | Hashed filenames prevent file collisions; coordination board = Issue #25. Integration agent must reconcile sibling implementations at merge (prefer keeping each session's hashed modules; dedupe logic, not names). | Open — integration |
| L15 | File-naming exceptions: `README.md`, `SUPREME_MASTER_RESEARCH_LINKS.md`, `.gitignore`, `docs/index.html` (GitHub Pages entrypoint), workflow filenames under `.github/workflows/` are hashed but Actions-compatible. All other substantive files carry `sh8b3f2a9c_<hash8>_` prefixes. | rename manifest | See system/sh8b3f2a9c_399afa56_rename_manifest.py | Documented |

## Unverified items (explicit)
- No real demo order has been placed from this sandbox (no secrets, no egress).
  Paper-mode placement through the full pipeline IS verified locally:
  1 paper_fixture trade (KXNBAGAME-SYNTH-NYSA, 8/10 gates) + 1 rejection, ledger chained.
- Kalshi demo public markets endpoint verified via fetch tool (3 DOGE markets seen, initialized).
- ESPN Dec 25 NBA final verified: SA 93 @ NY 91 (linescores stored). NFL CHI 21 verified; GB pending.
