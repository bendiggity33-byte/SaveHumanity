# Repository review — 2026-12-29 (session sh059de0bd)

Full-repo review requested with emphasis on API-key security. Scope: all
tracked files (2,616-file registry), `savehumanity/` package, 88 GitHub
workflows, the committed SQLite ledger, and the test suite.

## API key / secret security — verdict: clean, now guarded repo-wide

Audited, no leaks found:

- **Tracked files:** no PEM private-key blocks, no `.pem`/`.key`/`.env`
  files tracked, no vendor token patterns (`ghp_…`, `sk-…`, `AKIA…`).
  Only doc placeholders (`KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...'`)
  in 3 files.
- **Git history:** single squashed commit — no historical key material.
- **`data/savehumanity.db`** (tracked on purpose — carries the ledger):
  all 28 tables × all text columns scanned for key material: 0 hits.
- **How keys are used:** env vars / Actions secrets only
  (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`); signing code never logs key
  material; `ALLOW_REAL_MONEY = False`; demo-host validation is an
  exact-match allowlist with parsed-component checks (scheme, hostname,
  userinfo, query, fragment, port) — probed with 14 attack variants
  (lookalike suffix hosts, userinfo tricks, ports, query strings,
  uppercase, trailing dots, production hosts): all refused.
- **Workflows:** no secret echoing, no `set -x`; 87/88 had `permissions:`
  blocks; no `pull_request_target`.

Hardening applied on top of the existing (session-scoped) guard:

- `tests/test_no_secrets.py` gains a **repo-wide** test: no
  `KALSHI_PRIVATE_KEY='…'` literal assignment anywhere in the tree
  (doc placeholders ending in `...` exempted). Previously this pattern
  was policed only in one session's own files.
- `.github/workflows/tests.yml` was the one workflow without a
  `permissions:` block — now `contents: read`.

## Defects fixed (were xfail-documented, now hard regression tests)

| Defect | Fix | Test now |
|---|---|---|
| #63 lookalike demo hosts accepted (substring check) | Already fixed in canonical client (exact allowlist); stale `xfail` removed | Expanded: 9 refused variants + 3 legit bases construct |
| #81 `KXLOWE*` (Lowe's KPI) miscategorized as Weather | Added `"KXLOWE": "Companies"` to `Config.series_categories` (longest-prefix-first; DB-verified no weather series uses the prefix) | `test_lowes_kpi_not_miscategorized_as_weather` + weather guards |
| #108 settled SYN trades counted in PnL | Already fixed in `reports._trade_stats`; test fixture was stale (schema gained NOT NULL `away_team`/`home_team`/`decision`) | Fixture repaired, xfail removed |
| #109 penny-price contract explosion (3,000 @ $0.005) | Already fixed (documented hard cap 500 in `Config` + `order_plan`); test asserted a pre-fix threshold | Rewritten to pin the documented cap semantics + single-source-of-truth check |
| #63 pattern in the in-package parallel client `savehumanity/arena_d6aa` | `assert_demo_url` used `startswith` prefix matching — `https://demo-api.kalshi.co.evil.example/…` and userinfo tricks **passed**. Rewritten to exact parsed-hostname allowlist | `tests/test_system.py::test_demo_only_hosts` (existing) + manual probe of 7 variants |

Also un-xfailed 4 tests whose documented blockers had already landed
(3× `KalshiDemoClient(force_simulated=…)` API in `h5b2e8c4d071__test_live_sources`,
1× injury-PDF invariant replacement in `test_sh5d9766f0_suite`).

## Dashboard injection hardening (`savehumanity/dashboard.py`)

- `_table._cell` passed raw any string starting with `<svg` — a
  DB-derived value beginning with those characters would be injected
  verbatim. Replaced with a `_RawHtml` str subclass: only this module's
  own sparkline output is constructed as `_RawHtml`; everything else is
  `html.escape`d.
- The ROI headline was escaped *after* `**bold**` substitution and only
  for `&` (with entity patch-backs), so a literal `<` would have passed
  raw. Now `html.escape` first, then bold substitution (byte-identical
  output for legitimate headlines).

## CI green again

- Regenerated stale ROI ranking artifacts (`reports/ROI_ANALYSIS.md`,
  `data/roi_rankings__sh6cae3694.{csv,json}`) — the 2 failing tests were
  DB/code drift in committed snapshots. Regenerated `file_registry.json`
  after edits (excluding local `.arena-venv` so CI reproduction holds).
- `requirements.txt`: added upper bounds (`cryptography<52`,
  `requests<3.1`, `websockets<18`, `pytest<10`) so an untested future
  major can't silently enter CI; verified install + full suite on the
  bounded set.

**Test suite: 1768 passed / 2 failed / 4 xfailed / 5 xpassed →
1779 passed / 0 failed / 1 xfailed / 1 skipped.** The remaining xfail
(`bet_underdogs_lt_50c` empirical invariant) is an owner decision, not
a code defect — left as-is.

## Recommended follow-ups (not done here)

1. **Retire duplicate client trees.** `sh_arena8804f45e/config.py` still
   uses the old `"demo" in url` substring check, and `savehumanity_534a81c9/`,
   `src/`, `arena_*/`, `sh_*/` packs duplicate `kalshi_client`/`config`/
   `gates` etc. The canonical tree is safe; the copies are the risk if
   ever wired up. Consolidate on `savehumanity/` and delete or quarantine
   the rest.
2. **Pin workflow actions by SHA** (88 workflows currently use `@v3/@v4/@v5`
   tags). Tag-pinning is conventional but SHA-pinning is the supply-chain
   hardening step. 61 workflows hold `contents: write` by design (the
   data-publishing cycle) — worth a periodic audit of which truly need it.
3. **f-string SQL**: ~15 sites interpolate table names into SQL; all
   enumerate `sqlite_master`/schema-derived names (not user input), so
   risk is low, but quoting identifiers uniformly would close the class.
4. **Tracked 30 MB DB + generated registries** dominate churn; intentional
   per `.gitignore` notes (ledger continuity between Actions runs), but
   the registry-regeneration step is now required after any code edit —
   consider a pre-commit hook or a CI auto-fix commit.
