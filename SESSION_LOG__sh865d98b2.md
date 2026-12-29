# Session log — arena/865d98b2-savehumanity (Kalshi read-host migration + host split)

**Branch:** `arena/865d98b2-savehumanity` (base `0138910` of `main`)
**Date:** 2026-12-29 · **Mode:** read-only research + code migration (no demo orders placed this session)
**Claim:** Fix the Kalshi REST read-host migration breakage that exits every read with HTTP 410 (read_endpoint_moved).

## Problem (evidence, base cycle 2026-12-29T02:29:54Z)
The last scheduled `collect` cycle (commit `0138910`) wrote `pipeline_summary.json` with
`"Kalshi market fetch failed: HTTP 410 GET /markets?... : read_endpoint_moved — Use https://external-api-read.demo.kalshi.co with the same request path."`
and `auth_check_summary.json` with the identical 410 on `GET /exchange/status`.
Kalshi split REST reads across a dedicated read host on 2026-12-24 (docs:
https://docs.kalshi.com/getting_started/api_environments) and stopped accepting GETs on
the trading host on 2026-12-28. This branch therefore could not collect any market data,
and every read-only auth check failed closed.

## Fix (central package + parallel-session trees)
Implemented the documented two-host split in `savehumanity/`:
- `config.py`: `KALSHI_DEMO_READ_BASE_URL` (default read host), `KALSHI_DEMO_WRITE_BASE_URL`
  (trading host), legacy shared host kept in the allow-list. `KALSHI_DEMO_BASE_URLS[0]`
  is now the read host (data-read source).
- `kalshi_client.py`: `KalshiClient` now takes `read_base_url`/`write_base_url`. Default
  construction: GET → read host, POST/PUT/DELETE → trading host. An explicit `base_url`
  keeps legacy single-host behavior (both hosts the given one — existing tests unchanged).
  `base_url` remains a back-compat property alias for the trading host; mutating it locks
  the read host to the same value (per-request refusal, original safety semantics).
  Per-request validation re-checks BOTH hosts; redirect checks compare against the actually
  requested host. `place_order` always revalidates the write host.
- Provenance: market ingest `source_url` now records the host that actually served the GET
  (`read_base_url`), not the trading host.
- `category_probe__sh41d75d7f.py` default base → read host; reported base URL → read host.
- `settled_history__sh04453c81.py` iterates candidates in the same order (read host first).
- Workflow read-only GETs (`sh8b476043` gates audit, `sh_3dcf8352` readonly auth + rolling
  refresh, `sh_5d9766f0` CI, `sh_8b476043` CLI probe, `sh_2622c46a` live probe) → read host.

Parallel-session trees made consistent where they were read-only/GET (minimal, honest edits):
`sh_arena8804f45e/kalshi_client.py` (GETs via imported `DEMO_READ_BASE`),
`savehumanity/arena_d6aa/` (read_base default + allowlist + GET routing),
`savehumanity_534a81c9/` (config + GET routing), `src/h3ddd1ed648b__config.py`,
`src/h265218fff19__kalshi_client.py` (read_url routing), `src/kalshi_client__sh3540e5294dff36ee.py`
(GET → read host), `src/savehumanity_ea3c7a92/` (read host), `arena_11840982/*` (GET-only client
default + allowlist), `arena_11840982/research_core__3810383b529b.py` (default).

## Pre-existing defects observed (not silently patched)
- `savehumanity/auth_check.py` imports `KalshiConfig`/`KalshiDemoClient` from `savehumanity.config`
  which does not define them (ImportError). Left as-is; the canonical read-only path is
  `tools/auth_check.py` (read-only, uses `sh_arena8804f45e`) and the pipeline auth-check mode.
- `savehumanity/maxexec_c57367ad.py` references `KalshiDemoClient(key_id=..., private_key_pem=...).auth_check()`
  and `place_order(..., price_dollars=...)` — no such class existed in `savehumanity/kalshi_client.py`.
  Added a back-compat alias `KalshiDemoClient = KalshiClient` so imports resolve and the
  order path still fails closed in the same `except Exception` fallback (same behavior as
  the old ImportError path).
- Prose mentions of the trading host as venue documentation (e.g. `sh_c3c1f71f` source tables,
  `arena_d6aa` docstrings, `src/kalshi_client__sh3540e5294dff36ee.py` docstring) were left as
  documentation, not lied about; they remain day-to-day references, not behavioral code.

## Verification
- `tests/test_read_write_hosts__sh_508432e.py` (8 new tests): default host routing, legacy
  single-host behavior, explicit read/write overrides, mock-transport GET/POST URLs,
  mutation refusal (reads + writes), read-host ingest provenance. All green.
- Full suite (`tests/`): **1534 passed, 1 skipped, 4 xfailed, 5 xpassed** (green on this tree).
- Registry regenerated deterministically: 2,393 files, 0 collisions; the two
  registry-freshness suites pass.
- Gate-tournament leaderboard re-run offline on the canonical DB (reproducible; only the
  generated timestamp changed): **243 stored signals, 8 bets emitting**; top STABLE config
  `k9|prov+risk|ev0.0|disNone|px0.0` (10 bets, model ROI 123.5%, MTM ROI 19.0%, n=10).
  This is hypothesis ordering only — no configuration is promoted to emitting on model-implied
  ROI (settled_n=0; see leaderboard caveat and L32).

## Not done this session (out of scope / blocked)
- No demo orders placed (auth + collect paths verified read-only; live execution stays gated
  by PROVENANCE and settled evidence — untouched).
- Live end-to-end verification runs only in GitHub Actions (sandbox egress blocked to Kalshi);
  see LIMITATIONS.

## Live verification addendum (2026-12-29)

**Read-only demo auth check — LIVE GREEN on this branch.**
Workflow `demo-auth-check (read-only)` (run #52436780913, branch
arena/865d98b2-savehumanity): every step `success` — checkout, setup-python,
crypto deps, `Read-only demo auth check`, sanitized publish, connection log
upload. This is the read-only gate the canonical cycle runs before any
execution; it now routes through the read host (`external-api-read.demo.kalshi.co`)
and passes.

**Canonical cycle (mode=collect) — NOT GREEN; flagged for review, not papered over.**
Dispatched twice at 2026-12-29T03:00:36Z (run #52437533206) and
2026-12-29T03:21:25Z (run #52440274647): both failed deterministically in the
step `Unit tests (offline, no secrets needed)` (`python -m pytest tests/ -q`,
66–88s into the job), with every later step skipped. The canonical workflow has
also failed at this same step throughout today for OTHER branches and for
`main` (runs #52435263369 [02:43 branch a4989387], #52434909422 [02:40 branch
d76ebae8], #52434555873/#52417114318/#52408959858/#52402789947/#52395593182/
#52387717903 — all `main`) — i.e. this is a systemic, pre-existing failure of
the consolidated workflow, NOT caused by this session.

Reproduction locally: `.venv/bin/python -m pytest tests/ -q` (and an identical
fresh clone + fresh venv from PyPI, same requirements.txt, same Python 3.11)
both pass with **1534 passed, 1 skipped, 4 xfailed, 5 xpassed** (~115s). The
~66–88s in-CI failure and the absence of a downloadable CI log (results
receiver EOF in this sandbox) prevent a root cause assignment. Repro does NOT
verify: the DB/ledger write paths and the commit/artifact steps were never
exercised in CI (they are `skip`ped when unit tests fail).

**sh_c3c1f71f data-refresh run #52430758909 (main, 2026-12-29T02:08:55Z)** —
failure with no step-level detail visible (logs unavailable). That workflow
(official schedule/stats/injuries/weather) imports `sh_c3c1f71f/sportsdata__
d678f485967f.py` (GET-only kalshi-demo URL at line 61 still on the trading
host, out of this session's scope per user instruction). Flagged, not silently
repaired.
