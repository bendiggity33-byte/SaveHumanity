# Repository review — arena/9802ce01-savehumanity

Date: 2026-12-29  
Base: `86d0ff8a0d290103936f1df0e4ddf58ce0988277` (`main`)  
Branch: `arena/9802ce01-savehumanity`  
Coordination claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/362

## Executive summary

SaveHumanity is a DEMO-only Kalshi research/trading system with strong
integrity ideas already present: env-loaded credentials, request signing,
pre-registrations, a hash-chained ledger, validation gates, a tamper-evident
SQLite store, and hash/reproducibility checks. The main risks are now less
about any one algorithm and more about scale and coordination: many parallel
session modules, duplicated helpers, large tracked artifacts, committed-data
freshness tests, and several open branches touching the same high-level areas.

This change intentionally stays narrow and additive:

1. Adds `savehumanity.db.connect_readonly()` as the canonical strictly
   read-only SQLite opener.
2. Delegates `savehumanity.deep_analysis.connect_ro()` to that helper while
   preserving its existing public name/signature for research scripts.
3. Adds deterministic SHA-256 helpers (`sha256_bytes`, `sha256_file`,
   `sha256_obj`) next to the existing JSON serialiser.
4. Adds regression tests proving read-only opens cannot write, missing DBs are
   not silently created, hostile path characters are URI-escaped correctly,
   and hash helpers are stable/order-independent.

No database, reports, docs, dashboard output, registry, master links, secrets,
or live/demo orders were modified.

## Credential/security review

The user’s statement that the API key/private key are secure is consistent
with the code paths reviewed:

- Canonical credential loading uses environment variables
  (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`) rather than committed literals.
- Canonical signing code reports only framing/error classes for bad PEMs; it
  does not print private-key material.
- The auth check logs booleans such as `has_private_key=True/False`, not key
  contents.
- `.gitignore` already excludes `.env`, `*.key`, and common Kalshi private-key
  filenames.
- A focused scan found PEM framing strings and generated/placeholder test PEMs,
  not an obvious live private key in canonical paths. Naive scanners will
  false-positive on test fixtures, so any CI secret gate should use an
  allowlist-aware scanner and should distinguish generated test keys from real
  key material.

Recommended follow-up (not required for this narrow change): add a CI secret
scan with explicit test-fixture allowlists, keep GitHub Actions secrets as the
only credential source, and rotate the demo key immediately if it was ever
pasted into chat, logs, commits, or screenshots outside the secret store.

## Implemented improvement

### Central read-only DB access

Before this change, canonical and session code repeatedly spelled read-only
SQLite opens inline, e.g. `sqlite3.connect(f"file:{path}?mode=ro", uri=True)`.
That pattern is easy to get subtly wrong: paths containing `?`, `#`, or spaces
can corrupt the URI, row factory setup can drift, a mistaken non-URI connect
can create an empty DB at a typo’d path, and concurrent writers can surface as
immediate `SQLITE_BUSY` failures.

`db.connect_readonly()` now:

- refuses missing files with a clear `FileNotFoundError` instead of creating
  an empty database;
- builds the SQLite URI with `Path.as_uri()` so special characters are
  percent-encoded;
- sets `sqlite3.Row` consistently;
- sets a 5-second `busy_timeout` where supported; and
- opens with `mode=ro`, so INSERT/UPDATE/DELETE/DDL fail at the SQLite layer.

`deep_analysis.connect_ro()` remains as a compatibility wrapper because older
research scripts import it. The next safe migrations are the remaining
canonical inline opens in `category_sweep.py`, `roi_rank.py`, and
`signal_roi.py`; session-specific copies should be left alone unless their
owning claim is taken over.

### Content hashing helpers

The new `sha256_*` helpers in `savehumanity/db.py` consolidate deterministic
hashing for bytes, streamed files, and JSON-serialisable objects. This is a
small but useful building block for artefact manifests and registry-style
checks. It does not replace the existing ledger/preregistration hashing; it
just gives future canonical code one tested spelling.

## Verification

Targeted tests passed:

```text
python3 -m pytest tests/test_db_readonly_9802ce01.py \
  tests/test_deep_analysis__sh3907b619.py \
  tests/test_deep_analysis__sh6cc22927.py \
  tests/sh_e7bad6cb__test_deep_analysis.py -q
# 23 passed
```

The full suite was also run. It completed with four failures:

1. Two `file_registry.json` currency tests fail because this branch changes
   `savehumanity/db.py`, `savehumanity/deep_analysis.py`, and adds a test. Per
   `AGENT_COORDINATION.md`, `file_registry.json` is a shared output owned by
   the integration agent, so it was intentionally not regenerated here. The
   integration step must regenerate it after merging this scope.
2. Two ROI committed-artifact recomputation tests in
   `tests/test_roi_rank__sh6cae3694.py` fail because the committed payload /
   `reports/ROI_ANALYSIS.md` no longer match recomputation from the current
   DB/code. This appears pre-existing on the base and overlaps the separate
   repo-review/CI-hardening work in PR #359; it was not bundled into this
   narrow DB-helper change.

No tracked runtime artefacts were modified by the test run.

## Prioritised recommendations

### P1 — Resolve the SAMPLE_MC workflow/gate mismatch deliberately (#314)

Issue: https://github.com/bendiggity33-byte/SaveHumanity/issues/314

Canonical workflows set `SH_N_SIMULATIONS=6000` in at least the canonical and
live-cycle workflows, while `Config.min_simulations` is `10_000` and
`Config.max_mc_stderr` is `0.005`. As filed, the gate is structurally hard or
impossible to pass for those cycles. Choose one explicit policy and encode it
in both workflow defaults and config/tests:

- raise canonical workflow sims to at least the gate minimum (with runtime
  budget measured), or
- lower/profile the gate for the 6,000-sim quick cycle while keeping a
  stricter full-evidence profile for promotion decisions.

Do not silently weaken the gate. The right fix is a named profile plus a test
that the workflow’s configured sim count can pass the selected profile.

### P1 — Make simulation persistence idempotent (#277, coordinate with #296)

Issue: https://github.com/bendiggity33-byte/SaveHumanity/issues/277

`savehumanity/pipeline.py` inserts into `simulations` on each run without a
natural uniqueness/dedup key, so repeated cycles inflate rows for the same
seed games. Coordinate with the #296 claim before changing this. A safe design
is a deterministic simulation-run key (game + estimator inputs hash + config
hash + seed/n_sims) with `INSERT ... ON CONFLICT DO NOTHING` or an explicit
run table, plus a migration/backfill note for existing duplicated rows. Keep
the dashboard dedup as defence-in-depth, not the only fix.

### P1 — Split hermetic unit tests from committed-artefact freshness tests

The full suite currently mixes fast unit tests with tests that compare the
working tree to committed DB-derived artefacts and `file_registry.json`. That
makes ordinary code branches fail for shared-output drift they are instructed
not to touch. Recommended split:

- PR/unit lane: hermetic tests using tmp DBs/fixtures; no dependence on
  committed `data/savehumanity.db`, `reports/ROI_ANALYSIS.md`, or registry
  currency.
- Integration/nightly lane: committed-artefact recomputation, registry
  currency, ledger export, and DB invariant checks after bot/integration
  regeneration.

This preserves the valuable freshness checks while making branch CI signal
attributable.

### P1 — Finish canonical read-only migrations, then add a lint/test guard

Migrate remaining canonical inline `mode=ro` opens (`category_sweep.py`,
`roi_rank.py`, `signal_roi.py`) to `db.connect_readonly()` in a separate
claimed scope. After that, add a lightweight AST/grep test that fails if new
canonical modules open the store with ad-hoc `file:...mode=ro` strings.
Session-isolated modules can be allowlisted during transition.

### P2 — Reduce tracked artefact mass and push conflicts

The repo tracks 2,617 files and several very large JSON/JSONL artefacts
(tens of MB). That increases clone time, review noise, and binary/text
conflict risk during multi-agent pushes. Keep hashes/manifests and the
tamper-evident DB/ledger policy in Git, but consider moving bulky snapshots
(price series, dashboards payloads, run manifests) to release assets or
external object storage with content hashes committed. Do this only through
the integration owner because dashboards/reports/regenerators depend on the
current paths.

### P2 — Freeze/justify the duplicate-module strategy

The tree contains both `savehumanity/` and `src/`, plus multiple session copies
(`*_shXXXX.py`, `roi_rank__sh6cae3694.py`, etc.). Some duplication is
intentional for parallel agent isolation, but the canonical import surface
should be documented in one place: which package is canonical for new work,
which modules are frozen session artefacts, and which duplicates are scheduled
for deletion after integration. Avoid deleting session modules in drive-by
changes; use claim issues and import-graph checks.

### P2 — Pin research dependencies for reproducibility

`requirements.txt` uses lower bounds (`cryptography>=42`, `requests>=2.31`,
`websockets>=12`, `pytest>=8`). That is convenient but allows CI/research
results to drift when APIs or defaults change. Prefer a tested lock/constraints
file for Actions and a deprecation policy for major upgrades. At minimum, add
an upper-bound smoke test when upgrading `websockets` or `cryptography`.

### P3 — Small maintainability cleanups

- Replace remaining ad-hoc SHA-256-of-file snippets with `db.sha256_file` /
  `db.sha256_obj` where ownership allows.
- Keep session reports but generate a single index from the integration agent
  rather than editing shared indexes from every branch.
- Add `ruff`/`pyflakes` to a non-blocking or PR-blocking lane once the legacy
  session copies are scoped out; PR #359 appears to be addressing part of this
  separately, so coordinate before duplicating it.

## Coordination notes

This session only claimed the files listed in issue #362. It did not claim or
modify the ROI artefact refresh, SAMPLE_MC policy, simulations idempotency, or
shared registry/report outputs. Open PR #359 touches `deep_analysis.py` only
in unrelated formatting lines; this change’s `connect_ro` delegation should
remain mergeable, but the integration agent should still inspect the combined
diff before merging.
