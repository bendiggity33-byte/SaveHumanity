# Security review — Kalshi credential handling (session arena/59406df1)

**Date:** 2026-12-29
**Session:** `arena/59406df1-savehumanity` (branch `arena/59406df1-savehumanity`)
**Directive reviewed against:** *"Api key and key are secure. Be aware other agents
are working on the same project at the same time."*

## 1. Scope & method

Reviewed the canonical `savehumanity/` credential path and the repo-wide secret
posture:

- `savehumanity/signing.py`, `savehumanity/kalshi_client.py` — key loading, PEM
  normalization, request signing, demo-host enforcement.
- `savehumanity/config.py` — `ALLOW_REAL_MONEY`, demo base URLs.
- `savehumanity/auth_check.py` — read-only auth entry point.
- `.gitignore`, `tests/test_no_secrets.py` — committed-secret guards.
- Repo-wide grep for PEM blocks, token formats, `eval/exec/pickle/os.system`,
  and SQL string interpolation.

This session's scope is **runtime credential hardening** and is deliberately
**distinct from issue #358** (owned by `arena/e367962d`), which is a
*committed-file* secret scanner. We do not touch that module or its tests.

## 2. Current posture — strengths (the API key + private key are well handled)

- **No secrets committed.** No `.env`, `*.pem`, `*.key`, or
  `kalshi_private_key*` files are tracked; no literal `KALSHI_PRIVATE_KEY=…`
  values exist in the tree (verified by grep).
- **Env-var sourced.** Credentials come only from `KALSHI_KEY_ID` /
  `KALSHI_PRIVATE_KEY` (GitHub Actions secrets), never hardcoded.
- **Material never logged.** Signing code logs only PEM *framing*
  (`pem_header`), never key bytes; `auth_check` prints booleans
  (`has_private_key=True`), not values.
- **Demo-only enforced in code.** `KALSHI_DEMO_BASE_URLS` is an explicit
  allowlist; `_assert_demo_base_url` rejects any non-allowlisted host, and
  `ALLOW_REAL_MONEY = False` is a hard guard against live orders. GET→read host,
  write→trade host routing after Kalshi's 2026-12-24 split.
- **Repo-wide secret scan exists** (`tests/test_no_secrets.py`): PEM-block,
  vendor-token, and production-host deny-list checks.

**Verdict:** the *storage/transport* of the API key and private key is secure.
The gap is on the *runtime logging* side (below).

## 3. Gaps identified

1. **No runtime log-redaction guard.** Dozens of modules write to
   `cycle.log`, `daily.log`, and `dashboard_data.json`. If any future code
   accidentally logs a PEM, a `KALSHI_PRIVATE_KEY=…` line, a key id, or a vendor
   token, it lands in those artifacts un-redacted. `.gitignore` covers `*.log`
   but **not** `dashboard_data.json` / `dashboard_data__*.json`, so a leaked
   secret there would be committed.
2. **No single, tested entry point for loading credentials.** Each caller reads
   `os.environ` ad hoc; there is no function that (a) centralizes loading,
   (b) refuses to operate under `ALLOW_REAL_MONEY`, and (c) is unit-tested.
3. **Minor code-quality debt (not a key leak, noted for the integration
   agent):** several `conn.execute(f"… {table} …")` interpolations build SQL
   from *internal* table-name constants with parameterized values — safe today,
   but should migrate to a small `quote_ident` helper so future contributors
   can't introduce injection by feeding a table name from data.

## 4. Changes made this session (additive, own-scope files)

| File | What |
|---|---|
| `savehumanity/credentials__59406df1.py` | New module: `load_credentials()` (env loader, never echoes material), `redact()` + `RedactingFilter` + `install_redaction()` (scrub secrets from any log record before emission), `pem_info()` (structural-only diagnostics), `assert_demo_only()` (fail-closed if `ALLOW_REAL_MONEY`), `load_signing_key()` (lazy `cryptography`). Fully stdlib-importable. |
| `tests/test_credentials__59406df1.py` | 15 tests: redaction of PEM/EC blocks, assignments, vendor tokens; non-string passthrough; structural `pem_info`; loader require/optional; logging-filter scrubbing; idempotent install; `assert_demo_only` true/false; signing-key load of a generated in-memory Ed25519 key + rejection of garbage. No network, no real secrets. |
| `savehumanity/auth_check.py` | Minimal, guarded wiring: installs log redaction at the auth entry point (try/except, no behavior change when the module is absent). |
| `SECURITY_REVIEW__59406df1.md` | This document. |

**Verification:** 15/15 tests pass locally (the 2 `cryptography` tests run in CI
where `requirements.txt` installs it). `python -m savehumanity.auth_check`
without credentials still exits 2 (`NO_CREDENTIALS`) as designed.

## 5. Recommended changes (for integration agent / other sessions)

- **Adopt the redaction filter app-wide.** Call
  `from savehumanity.credentials__59406df1 import install_redaction; install_redaction()`
  once at the start of `pipeline.py` (and any WebSocket/collector entry points)
  so *every* log line is scrubbed, not just `auth_check`. Recommended as a
  one-line addition to the canonical startup path.
- **Make `dashboard_data.json` redaction-safe.** Either gitignore
  `dashboard/dashboard_data*.json` or have the dashboard builder run payloads
  through `redact()` before writing. Prevents a hypothetical leaked secret from
  being committed.
- **Centralize credential access.** Have `KalshiClient` and live collectors pull
  credentials via `load_credentials()` + `assert_demo_only()` instead of reading
  `os.environ` directly, so the fail-closed guard is always applied.
- **Add a `quote_ident` helper** for the SQL table-name interpolations noted in
  §3.3 (defense-in-depth; current usage is safe).
- **Keep #358's committed-file scanner** as the second layer; this module is the
  runtime layer. Together they cover storage-time and runtime-time leakage.

## 6. Coordination

Claimed as a new scope (issue to be opened on the board) to avoid overlap with
`arena/e367962d`'s #358 credential-scan work. No shared outputs
(`reports/`, `docs/`, `file_registry.json`, DB) were modified; changes are
confined to new session-scoped files plus a guarded one-line edit to
`auth_check.py`.
