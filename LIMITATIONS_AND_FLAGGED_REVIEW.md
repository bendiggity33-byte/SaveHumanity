# Limitations & flagged-for-review log

Every limit below was hit during the build. Items are *worked around or logged*,
never silently dropped. Reviewer: anything under "Needs your decision" blocks
nothing — the system runs in a safe degraded mode until you rule on it.

## Connector / environment limitations (with workarounds in place)
| # | Limitation | Evidence | Workaround / status |
|---|---|---|---|
| L1 | This sandbox cannot reach Kalshi, ESPN, BRef or NWS hosts (TLS reset / allowlist). Only github.com + package registries resolve. | `curl` to demo-api.kalshi.co, site.api.espn.com, api.weather.gov, basketball-reference.com all failed 2026-12-25 while `api.github.com` worked. | All network code is stdlib-urllib with graceful `FeedError/KalshiError` logging (`data/connector_failures.jsonl`); GitHub Actions runners have open internet and run the same commands live. Offline seed fixture (labeled synthetic) verifies the pipeline end-to-end. |
| L2 | No `cryptography`/`requests`/`websockets` in sandbox or plain CI. | `importlib.find_spec` → all False. | Pure-Python Ed25519 (RFC 8032 test vector verified) + RSA-PSS (OpenSSL-verified) signer fallback; hand-rolled RFC6455 WS client (frame round-trip + RFC accept-key verified). Workflows optionally `pip install cryptography` for speed. |
| L3 | Kalshi key-type discrepancy: operator brief says Ed25519; Kalshi's official starter code (verified 2026-12-25) signs RSA-PSS. | `Kalshi/kalshi-starter-code-python/clients.py`: PSS/SHA256/MGF1/SALT32, msg = ts+method+path. | Signer auto-detects BOTH PEM types. First Actions run (`kalshi-auth-check`) is read-only and prints detected key type — if Kalshi rejects, that log line is the diagnostic. |
| L4 | GitHub Projects v2 creation forbidden for this token (`Resource not accessible by integration`). | GraphQL `createProjectV2` → FORBIDDEN 2026-12-25. | Board = Issues + `PROJECT_BOARD.md`. Claim issue #1 records session/scope per parallel-agent protocol. Re-try Project creation with a PAT (project scope) later. |
| L5 | `gh secret list` → 403 for integration token; cannot verify whether `KALSHI_KEY_ID/KALSHI_PRIVATE_KEY` secrets exist on the repo. | HTTP 403 Resource not accessible by integration. | `kalshi-auth-check` workflow fails loudly with instructions if secrets are absent. **Action for owner: add both secrets (demo key pair) in Settings → Secrets → Actions.** |
| L6 | GitHub Actions cron cannot hold a 24/7 WebSocket (5-min cron granularity, job timeouts). | Platform constraint. | Scheduled 5-min REST polling + dispatch mode holding WS for N seconds (`live-tracking.yml`). True 24/7 needs a small always-on host; code path is identical. |
| L7 | No pandas/numpy — correlations, copula, calibration implemented in pure stdlib. | find_spec False. | Pure implementations in `parlays.py`/`analytics.py` with tests; numerically adequate at this scale. Vectorize later if tick volume grows. |
| L8 | ESPN site API is undocumented/public; field shapes can change without notice. | Adapter-level knowledge. | Defensive parser (`parse_espn_events`) + provenance hashes; a shape change fails loudly into `connector_failures.jsonl` instead of producing bad inputs. BRef HTML tables are the backstop (tier-B). |
| L9 | GitHub Pages cannot be enabled with this token (403 `Resource not accessible by integration` on POST /pages). | gh api attempt 2026-12-25. | `pages.yml` workflow is ready; enabling Pages once (Settings → Pages → GitHub Actions, or POST /pages with a repo-admin PAT) makes it live on merge to main. Dashboard is also served locally via `cli serve`. |

## Flagged for review (unverified items — do not treat as verified)
1. **Arena coordinates** (`data/arena_coordinates.json`) are compiled from public
   listings and rounded; verify against official arena addresses before using
   travel miles operationally. Source note is embedded in the file.
2. **FALLBACK_HOME_WIN_RATE** values in `simulation.py` are long-run league
   approximations used only until the standings/finals feed supplies the measured
   current-season rate, at which point the pinned HCA uses the measured rate.
3. **"≥75% of gates" semantics**: with 10 integer gates the effective threshold is
   8/10 (pass_fraction ≥ 0.75). If you meant "allow even at exactly 75%" with a
   different gate count, say so — it's one constant in `gates.py` + pre-registrations.
4. **Kalshi order payload fields** (`count`, `yes_price` cents) follow Kalshi v2
   docs as of the verified starter code; perps/fp contracts and any 2026 API
   revision must be re-checked in the auth-check run output before `--execute`.
5. **Seed fixture results** in the committed report/dashboard are synthetic
   pipeline-verification data (labeled PAPER + SEED everywhere). Do not cite its
   ROI as performance. Real performance starts accumulating once the daily-slate
   workflow runs with secrets set.
6. **ESPN/BRef "official" tiering**: ESPN is the leagues' data partner (tier-A here);
   Basketball-Reference is a secondary archive (tier-B). If you require league-direct
   feeds (stats.nba.com etc. need keys/headers), that is a credential decision.
7. **PDF injury text extraction** is heuristic (Flate streams + Tj). Originals are
   always stored with hashes; verify any diff that drives a trade against the PDF.

## Needs your decision
- D1: Add `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (Kalshi **demo** key pair) as repo Actions secrets.
- D2: Enable GitHub Pages (Settings → Pages → GitHub Actions) for the dashboard URL in the master links doc; workflow `pages.yml` is ready and triggers on merge to `main`.
- D3: Confirm gate-threshold semantics (item 3 above) and default bankroll for unit sizing ($1,000 demo = $10/unit baseline in code).
