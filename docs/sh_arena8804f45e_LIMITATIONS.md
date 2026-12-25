# LIMITATIONS — for manual review

This page is the honest boundary of what this build can and cannot claim.
Every item is also surfaced programmatically in the dashboard's
**Flagged / Limitations** tab and in the run's `state` JSON.

## 1. Network egress in the build sandbox

The runner used to build this system can reach only a small allowlist of hosts
(GitHub, npm, PyPI). Everything else fails at the TLS layer:

| Target | Result | Consequence |
|---|---|---|
| `external-api.demo.kalshi.co` | TLS/SSL EOF | no live demo orders from this runner |
| `demo-api.kalshi.co` | TLS/SSL EOF | same |
| `external-api-ws.demo.kalshi.co` | TLS/SSL EOF | no WebSocket stream |
| `official.nba.com`, `nba.com`, `basketball-reference.com` | unreachable | no live stats/schedule/injury PDFs |
| `weather.gov` | unreachable | no live forecasts |

**Mitigation.** The pipeline is written against the real endpoints and runs
unchanged in GitHub Actions, where egress exists and `KALSHI_KEY_ID` /
`KALSHI_PRIVATE_KEY` are present as repository secrets (read-only auth check
first). Until then, the run is marked `mode: degraded`, every dependent number
is labelled `SYNTHETIC_FIXTURE`, and no claim of verified execution is made.

## 2. File naming vs. tooling constraints

Requirement: every file carries a collision-resistant, Windows-safe identifier.
Applied literally to *generated content*: reports, dashboards, ledger-derived
artefacts and archives are written as
`h<sha256(content)[:16]>__<slug>.<ext>` (lowercase, `[a-z0-9_-]` only, no
reserved DOS names, ≤ 200 chars — verified by `sh_arena8804f45e.naming.is_windows_safe`
and by `tests/test_naming.py`).

**Deliberate exceptions** (structural names that tooling requires):
`sh_arena8804f45e/*.py` (Python import paths), `tools/*`, `tests/*`, `.github/workflows/*`,
`dashboard/index.html` (GitHub Pages entry point), `README.md`,
`MASTER_LINKS_sh_arena8804f45e.md`, `FILE_MANIFEST.md`.
Renaming any of these breaks imports, Actions discovery or Pages routing.
Their content hashes are recorded in `FILE_MANIFEST.md`, which is regenerated
every run — that gives the tamper-evidence the naming rule was meant to
provide, without breaking the toolchain.

## 3. GitHub Projects / coordination tooling

- `gh project` is unavailable in gh 2.23.0; Projects (classic) is deprecated
  for this account (GraphQL error on `gh issue view`).
- Coordination therefore uses **GitHub Issues** as the board: one claim issue
  per session recording session ID, branch and file scope, plus a board table
  inside `MASTER_LINKS_sh_arena8804f45e.md`.
- Parallel session `arena-d6aa0ec7` holds claim Issue #1 on a different branch
  with repo-wide scope. This build touches only its own files and does not
  merge that branch; **integration review is required before any merge**.

## 4. Cryptography

`cryptography` is not installed in the sandbox. `sh_arena8804f45e/kalshi_client.py`
therefore ships a dependency-free RFC 8032 Ed25519 implementation and uses
`cryptography` automatically when importable. The pure-Python signer is
verified against the RFC 8032 §7.1 test vector (`tests/test_signing.py`) and is
used for a handful of requests per run, so its speed is irrelevant. If a future
runner installs `cryptography`, signing switches without code changes.

## 5. Market data quality

- Parlay leg correlations (`RHO_TABLE`) are documented placeholders; both the
  naive product and the ρ-priced value are printed. Do not treat the ρ number
  as measured until out-of-sample legs exist.
- League constants (`LEAGUE` dict: σ_margin, σ_total, home-win rates) are
  documented defaults. Home-win rate *is* the pinned input for HCA, but the
  rate itself is a default until the official standings feed is reachable.
- No order-book depth model: slippage is not simulated, only quoted prices.
- Demo exchange liquidity is not representative of production.

## 6. Settlement

Settlement only happens from finals. In the fixture slate, "finals" are
synthetic; they are stamped `FIXTURE-…` and flagged. A live run requires a
verified official final (NBA/official box score) before a settlement block is
appended to the ledger.

## 7. Injury data

The official PDFs could not be downloaded from this runner. The ingestion,
archival (timestamp + sha256) and diff logic is real and exercised on text
extracts in `data/injuries/`, but there is no claim that those extracts match
the current official report. The Injuries banner shows revision time,
retrieval time and a STALE marker for exactly this reason.

## 8. Statistical limits

- Minimum useful sample for the H1 test is on the order of hundreds of
  settlements; current counts are far below that, and every ROI is labelled
  `insufficient_sample`.
- Brier/log-loss on tens of observations cannot separate skill from noise.
- Walk-forward on a synthetic slate can only test machinery, not edge.

## 9. Tooling gaps logged for review

| Item | Status | Where logged |
|---|---|---|
| WebSocket streaming client | specified, not implemented (stdlib has no WS) | METHODOLOGY §10 |
| GitHub Pages first deployment | workflow added; needs a push + Actions run to confirm | `.github/workflows/pages.yml` |
| Demo API egress | blocked in sandbox | `data/connection-log.jsonl` |
| gh projects API | unavailable | this file §3 |
| Parlay ρ measurement | placeholder | `simulation.RHO_TABLE` |
| Per-player minutes redistribution | proposed (S-05), not implemented | suggestions panel |


## 10. Demo venue reality (observed live, 2026-12-25)

Once GitHub Actions had egress, the demo API was exercised for real. What it
actually does — each item observed, not assumed:

| Observation | Evidence | Consequence |
|---|---|---|
| Read-only auth **works** | `GET /portfolio/balance` → 200 after fixing the signed path to include `/trade-api/v2` | credentials + Ed25519 signing verified |
| Legacy order endpoint is gone | `POST /portfolio/orders` → **410 `deprecated_v1_order_endpoint`** | V2 path implemented: `POST /portfolio/events/orders` |
| Cash is split across exchange shards | `insufficient_shard_balance` on a basketball market (shard 3) with $197 on the account | shard funding added (`POST /portfolio/intra_exchange_instance_transfer`, amount in **centicents**, `source`/`destination` = `event_contract`) |
| Shard balances are dollar strings | `balance_breakdown: [{"exchange_index":0,"balance":"73.6864"}]` | parser normalises dollars→cents |
| Repeated IDs are refused | `409 order_already_exists` for an ID previously used and cancelled | per-attempt UUID nonce, one retry on 409 |
| Rate limits are tight | `429 too_many_requests` on repeated reads | GETs retry 3× (1/2/4 s) behind a 200 ms throttle; writes never retry |
| **The order books are empty** | 4,795–7,615 open markets discovered; **0** with a bid, ask or last price across every probed series (KXNBAGAME 64, KXNFLGAME 68, KXNCAAFGAME 50, KXNCAAMBGAME 74, KXHIGHNY 12, KXBTC 200, KXCPI 176 …) | no market price exists → G05 edge, G06 spread and G07 liquidity cannot pass → **no strategy trade is permitted** |
| The write path itself works | validation order on `KXNBAGAME-26DEC27MINGSW-GSW`: accepted **201 + order_id**, then `DELETE /portfolio/events/orders/{id}?market_ticker=…` → ok | create+cancel proven end-to-end on a real NBA demo market |

**What this means.** The system refuses to trade rather than invent a price — that
is the gate design working, not a missing feature. To place a *strategy* position
the venue must quote something; alternatives are (a) allow maker bids at our own
fair value on an empty book (a different, explicitly-labelled strategy with its
own pre-registration), or (b) wait for a quoted venue. Both are logged as open
proposals (S-08) rather than silently switched on.

## 11. Data still synthetic

Official **injury** reports are real (PDF fetched, parsed, archived, diffed).
Official **team statistics, schedule and standings** pages are reachable from
Actions but are not yet parsed into the model: those inputs remain the
`SYNTHETIC_FIXTURE` slate and every dependent number says so. Parsing them is
the single highest-value next step (proposal S-09).

## 12. 2026-12-25 merge reconciliation with `main` (how this session coexists)

`main` moved from `dcd3279` to `b0a1e41` (120 commits) while this branch was open,
carrying several *parallel* sessions that had independently built `savehumanity/`,
`src/`, `sh_030118ca/`, `sh_c3c1f71f/`, their own workflows, reports and docs.
The two trees collided on 12 paths, including the package name itself.

Reconciliation rule actually applied — nothing of the other sessions was edited:

| Shared path | Resolution | This session's equivalent |
|---|---|---|
| `savehumanity/*` | kept **`main`'s** package untouched | `sh_arena8804f45e/*` |
| `README.md` | **`main`'s** | `README_sh_arena8804f45e.md` |
| `SUPREME_MASTER_RESEARCH_LINKS.md` | **`main`'s** (repo-wide index) | `MASTER_LINKS_sh_arena8804f45e.md` |
| `dashboard/index.html` | **`main`'s** | `reports/h…__dashboard-*.html`, `sh_arena8804f45e/dashboard.html` |
| `FILE_MANIFEST.md` / `.json` | **`main`'s** (repo-wide) | `FILE_MANIFEST_sh_arena8804f45e.md` (58 files, session scope) |
| `docs/*.html`, `reports/*.md` | **`main`'s** | `docs/sh_arena8804f45e_*`, `reports/h…__*` |
| `.github/workflows/pages.yml` | **`main`'s** (main owns Pages) | — (deleted on this branch) |
| `.gitignore` | `main`'s verbatim + 2 appended lines | — |
| runtime artefacts | **`main`'s** `data/*` untouched | `data/sh-arena8804f45e-*` |

`git diff --name-status origin/main` after the merge shows **no modification and
no deletion of any file `main` owns** (`.gitignore` gains two appended lines and
nothing else changes). This branch is purely additive, so the parallel sessions
behave exactly as they do on `main`.

### Ownership is defined once, in code

`sh_arena8804f45e/scope.py` decides what is "this session's file": its package
directory, `data/sh-arena8804f45e-*`, `docs/sh_arena8804f45e_*`, its three root
documents, its two workflows, `reports/h<16 hex>__{trade-analysis,price-time,
state,dashboard}-*`, and any `tests/`/`tools/` file that references the package
by name. Guards import that module instead of guessing:

* `sh_arena8804f45e.naming.build_manifest` → the session manifest only.
* `tools/verify_links.py` → manifest / hash-naming / secret checks in that scope.
* `tests/test_no_secrets.py` and the new `tests/test_scope.py` → same scope,
  plus a repo-wide assertion that no *complete* PEM private-key block exists.

### Known cross-session frictions (flagged, deliberately not "fixed" here)

1. **`reports/` is shared.** `main`'s sessions publish `reports/DAILY_SLATE.md`,
   `RANKINGS.md`, `TRADE_ANALYSIS_STRATEGY_RESEARCH.md`, … and this session
   publishes only `reports/h…__{trade-analysis,price-time,state,dashboard}-*`.
   Verified: this session's "every generated name starts with `h`" guard runs
   against its **own run directory**, not the shared `reports/`, so the two
   naming schemes coexist and `main`'s files are never renamed or re-checked.
   This session's dashboard also lives at `sh_arena8804f45e/dashboard.html`.
2. **The combined test suite mutates the published site.** `main`'s
   `tests/test_system.py` / `test_pipeline_seed.py` run *their* pipeline against
   the real `docs/` and `reports/` paths, so a local `pytest tests` rewrites those
   HTML/MD files (timestamp-only diffs observed) and drops `reports/snapshots/…`.
   This branch restores all of it before committing — restoring **only** the
   files `main` owns, never a blanket `git checkout -- docs reports` (that also
   reverts this session's own docs; it did once during this merge). The real fix
   (temp directories) belongs to whoever owns those tests.
3. **The secret scanner had to become session-aware.** Repo-wide, another session
   legitimately documents the PEM private-key header in
   `kalshi_demo_auth_runbook_sh2e5eff9aca1c23216.md` and builds the marker inside
   `tests/test_naming_ed25519_sh2ce59e8f0b5161306.py`. Both were read by hand:
   prose and a test fixture, **no key material**. The guard now fails on (a) a
   header followed by key-shaped base64 or (b) a complete PEM block (header +
   ≥3 base64 body lines + footer) anywhere in the tree, inside this session's
   files or outside it.
4. **Dependency gap:** `main`'s `tests/test_gates_staking_kalshi.py` needs
   `cryptography`; without it the module fails to *collect* (pre-existing on
   `main`, listed in `requirements.txt`, installed for the local run — not a
   merge defect).
