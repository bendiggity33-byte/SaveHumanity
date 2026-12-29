# Security & repo-health review — session arena/322a3fd6

- Session / branch: `arena/322a3fd6-savehumanity` (base commit `5f5acce`)
- Date: 2026-12-29 (UTC)
- Claim: #367 (opened before any edits, per `AGENT_COORDINATION.md`)
- Owner input: API key / private key are held securely (GitHub Actions
  secrets). This review verifies that claim against the repository state
  only — no credential values were read, printed, or needed.

## 1. Credential security — verdict: consistent with the owner's statement

Verified by inspection of all tracked files at base `5f5acce`:

- **No secret files tracked.** No `.env`, `*.pem`, `*.key`, or
  `kalshi_private_key*` files exist in the tree (tracked or untracked), and
  secret-bearing filenames are covered by `.gitignore`.
- **Secrets are referenced, never embedded.** Every credential-pattern hit
  in tracked text is either a workflow reference to
  `secrets.KALSHI_KEY_ID` / `secrets.KALSHI_PRIVATE_KEY` or code reading
  those values from the environment. No literal key/token values found.
- **All `BEGIN PRIVATE KEY` hits are templates, not keys.** Each inspected
  hit is either string-building code
  (`"-----BEGIN PRIVATE KEY-----\n" + "\n".join(lines) + ...` in
  `savehumanity/kalshi_client.py`, `savehumanity/signing.py`) or a
  documentation example containing `...` / `…`
  (`savehumanity/auth_check.py`, `docs/HOW_TO_USE_THIS_SYSTEM.md`, the
  demo-auth runbooks). No key material is committed anywhere.
- **Error paths do not leak key material.** PEM normalization and signing
  failures report only framing/lengths/error classes
  (`pem_header()` returns just the first framing line; DER-fallback errors
  are class names). Keys are never logged by the canonical client.
- **Existing guards pass:** `tests/test_no_secrets.py` and
  `tests/test_kalshi_secret_pem.py` are green. A stronger standalone
  scanner is already in review as claim #358 — adopt it when merged
  rather than duplicating it here.

Limit of this check: repository evidence cannot audit the GitHub secret
values themselves. Nothing in the repo indicates rotation is needed.

## 2. Demo-only enforcement — defense in depth (no gaps found)

The canonical client (`savehumanity/kalshi_client.py`, `config.py`) layers
the demo-only boundary:

1. `ALLOW_REAL_MONEY = False` in `config.py`; `Config.from_env()` reads
   only bankroll/simulation/seed variables — there is no env switch that
   can enable real-money trading.
2. `_assert_demo_base_url()` requires an **exact-match** allowlisted demo
   base plus parsed-component validation (https scheme, demo hostname,
   `/trade-api/v2` path, no query/fragment/userinfo, port 443-or-absent).
   The production hosts (`api.kalshi.com`,
   `external-api-read.kalshi.com`) are deliberately not allowlisted, and
   lookalike hosts (`demo-api.kalshi.co.evil.invalid`) fail closed.
3. Revalidation happens at construction, at order time, and **on every
   request** (`request()` + `_base_for_method()`), including after callers
   mutate `base_url`, `read_base_url`, or `trade_base_url`.
4. `place_order()` applies a two-key gate: the project flag must be on
   **and** the client instance must carry explicit `allow_live_trading`.
5. HTTP redirects are refused (`_NoDemoRedirect`) and the final response
   origin is checked against the request base.
6. Market ingest refuses non-demo clients before fetching
   (`kalshi_markets.ingest_kalshi_markets`, covered by existing tests).

### Added by this session (claim #367)

`tests/test_demo_safety_invariants__sh322a3fd6.py` — 9 tests pinning the
layers not previously covered: env-cannot-enable-real-money, the
two-key `place_order` gate firing before any transport call, all
configured REST/WS hosts being demo-only, production/malformed base
refusal (incl. the production read host and WS-scheme-as-REST-base), and
per-request revalidation of mutated read/trade bases.

## 3. Repo-health observations (routed to owners — not fixed here)

This session deliberately touched no shared outputs and no claimed scope.
Recommendations for the responsible owners:

- **Tracked-data bloat** *(integration agent)*: 2,617 tracked files.
  Largest artifacts at base include
  `data/sh8b3f2a9c_8753329b_time_price.jsonl` (~76.8 MB),
  `state/price-series__sh-98fac96a54f6fae7.jsonl` (~41.4 MB),
  `data/savehumanity.db` (~30.9 MB), `data/LEDGER.jsonl` (~17.6 MB), and an
  apparently duplicated dashboard pair —
  `docs/data/dashboard_latest.json` and
  `docs/data/7ce5fec3d3f18b67__dashboard.json` are identical in size
  (17,745,466 bytes each). Recommend Git LFS or external artifact storage
  for runtime data/DB files, deduping the dashboard copies, and keeping
  new captures out of git.
- **Workflow proliferation** *(issues #71/#88, audit #297)*: 88 files in
  `.github/workflows/`, including many session-scoped duplicates of the
  auth-check / cycle / pages jobs. Consolidation is already tracked;
  defect #314 (SAMPLE_MC gate cannot pass at 6,000 sims vs the 10,000
  minimum) belongs to that work.
- **Parallel duplicate trees** *(integration agent)*: numerous session
  copies (`savehumanity_*`, `sh_*`, `src/` duplicates, repeated
  `SUPREME_MASTER_RESEARCH_LINKS_*` / `SESSION_LOG_*` files) bloat review
  and risk drift. Recommend a deliberate dedupe pass once current claims
  land. The read-only audit tool in claim #360 is the right vehicle for
  inventorying this; this note intentionally does not duplicate it.
- **Lint hygiene** *(module owners, optional)*: pyflakes over
  `savehumanity/*.py` surfaced only cosmetic warnings (unused
  imports/locals, f-strings without placeholders) and no undefined-name
  errors in the inspected output — no correctness defect found.

## 4. Changes made by this session

| File | Change |
|---|---|
| `tests/test_demo_safety_invariants__sh322a3fd6.py` | New: 9 demo-only invariant tests |
| `arena_322a3fd6/SECURITY_AND_REPO_REVIEW__sh322a3fd6.md` | New: this review note |

Explicitly not touched: `savehumanity/*`, `.github/workflows/*`,
`.gitignore` (#360), `tools/credential_guard__e367962d.py` (#358), ROI/DB
(#336), `data/`, `docs/`, `reports/`, `file_registry.json`,
`SUPREME_MASTER_RESEARCH_LINKS.md`, `README.md`.

## 5. Verification performed

- Baseline focused set (canonical safety, signing, signing-path,
  read/trade routing, no-secrets, secret-PEM): **73 passed**, exit 0.
- New invariant tests: **9 passed**, exit 0.
- Combined rerun of both sets before commit (see claim #367 comment for
  the recorded result).
- Secret scans described in §1 (tracked-file inventory, pattern greps,
  `BEGIN PRIVATE KEY` context inspection): no committed secret material.
