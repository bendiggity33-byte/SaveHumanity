# Security policy

SaveHumanity is a **Kalshi DEMO-only** research/trading lab. It is designed so
that no code path can place a real-money order, and so that API credentials are
never written to disk, logs, or git. This document describes those guarantees,
where they live in code, and what to do if something goes wrong.

## 1. Demo-only hard guard (no real money)

- `savehumanity/config.py` defines `ALLOW_REAL_MONEY = False`. It is a module
  constant, not an env-tunable, and `savehumanity/research_cycle__sh292edc48.py`
  asserts it is `False` at import.
- `savehumanity/kalshi_client.py::place_order` refuses to send an order when the
  flag would permit live trading without an explicit per-client allowlist, and
  calls `_assert_demo_base_url` again at the order boundary.
- `_assert_demo_base_url` requires an **exact** match to the demo read / trading /
  shared base URLs. It rejects lookalikes by checking scheme (`https`), an exact
  hostname set, the `/trade-api/v2` path, port `None`/`443`, and the absence of
  userinfo / query / fragment. This is validated at client construction, on every
  request, on every retry attempt, and before every order.
- Redirects are blocked (`_NoDemoRedirect`), so a response cannot bounce a demo
  request to another host.
- `POST` requests are **never** retried automatically (duplicate-order risk);
  only idempotent `GET`s retry on 429/5xx.

Regression coverage: `tests/test_kalshi_payload_audit__sh2a16c81d.py`
(`test_lookalike_non_demo_host_refused`, `test_exact_demo_hosts_still_accepted`),
`tests/test_kalshi_payload_audit__sh2a16c81d.py`, and the read/trade routing tests
under `tests/test_kalshi_read_routing__*.py`.

## 2. Credentials

- Secrets are read **only** from environment variables:
  - `KALSHI_KEY_ID`
  - `KALSHI_PRIVATE_KEY` (full PEM, or a base64/DER body — see
    `savehumanity/signing.py::normalize_pem`)
- In CI they come from GitHub Actions repository secrets (`secrets.KALSHI_KEY_ID`,
  `secrets.KALSHI_PRIVATE_KEY`). No workflow commits or echoes them.
- Key material is **never printed or logged**. Diagnostics print only:
  - a boolean presence flag (`has_key_id`, `has_private_key`), and
  - the PEM framing line via `signing.pem_header()` (e.g. `-----BEGIN PRIVATE KEY-----`).
  See `savehumanity/auth_check.py` for the reference pattern.
- Nothing secret is tracked in git. `.gitignore` excludes `.env`, `.env.*`
  (with a `!.env.example` carve-out for the placeholder-only template),
  `*.pem`, `*.key`, `kalshi_private_key*`, `kalshi-private-key*`, and
  `kalshi-private-key*`. `git ls-files` contains no key/credential files.
- Signing (`savehumanity/signing.py`) supports Ed25519 and RSA-PSS/SHA-256 and
  signs `timestamp + METHOD + full-path`; if the `cryptography` dependency is
  missing it raises `SigningUnavailable` rather than fabricating a signature.

These are **demo** API keys. A demo key cannot move real money, but treat it as a
secret anyway — rotate it if exposed.

## 3. If a key is exposed

1. Revoke/rotate the key in the Kalshi **demo** API settings.
2. Update the `KALSHI_PRIVATE_KEY` / `KALSHI_KEY_ID` GitHub Actions secrets.
3. Treat any exposure as a process incident: check `data/` and workflow logs for
   accidental dumps. Because demo keys cannot place real-money trades, the blast
   radius is limited to the demo account.

## 4. Reporting a vulnerability

Open a GitHub issue with the `security` label, or contact the maintainers
privately. Please do **not** open a public issue containing a working exploit, key
material, or a reproducible path to a live-money order. We aim to acknowledge
reports within a few business days.

## 5. Scope notes

- This is research software. Model outputs, ROI figures, and gate decisions are
  not financial advice and carry no correctness guarantee.
- The published dashboards/reports contain only demo and paper-trading data.

## 6. Local template & automated guards (added 2026-12-29, arena/99fbdecd)

- `.env.example` is the placeholder-only local template (no values). It is
  carved out of the `.env.*` ignore via `!.env.example` in `.gitignore` —
  without the negation the template itself could never be committed, which
  historically pushed people toward ad-hoc secret files. Copy it to a
  git-ignored `.env` locally; in CI, values come from Actions secrets only.
- `tests/test_repo_security_hygiene.py` runs in CI and fails if: any
  `.pem`/`.key`/`.env` file appears in the tree, a hard-coded
  `KALSHI_PRIVATE_KEY` value appears in canonical code or workflows, or
  `ALLOW_REAL_MONEY` stops being `False`. It complements
  `tests/test_no_secrets.py` (repo-wide token-pattern scan).
- Dependency hygiene: `requirements.txt` carries upper bounds so a surprise
  major release cannot silently change signing/HTTP behaviour; Dependabot
  (`.github/dependabot.yml`) proposes bumps gated by the full test suite.
