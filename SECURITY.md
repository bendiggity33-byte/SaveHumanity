# Security — SaveHumanity

## Scope: DEMO only, by construction

This system trades **Kalshi demo** markets only. Real-money trading is
hard-disabled in the canonical package:

- `savehumanity/config.py` — `ALLOW_REAL_MONEY = False`.
- `savehumanity/kalshi_client.py` — `_assert_demo_base_url()` accepts only the
  exact allowlisted demo base URLs (read / trading / shared hosts) and refuses
  production or lookalike hosts (userinfo, query/fragment, non-HTTPS, and
  substring tricks such as `demo-api.kalshi.co.evil.invalid` all fail closed).
- Signing (`savehumanity/signing.py`) signs `timestamp_ms + METHOD + path`; the
  hostname is never signed, so the read/trade host split cannot weaken auth.

**Never use real-money keys here.** If a real key is ever pasted into this
repo, treat it as compromised: revoke it at Kalshi immediately — deleting the
commit does not un-leak it.

## Where the API key lives

The demo keypair lives **only** in GitHub Actions repository secrets:

| Secret | Used as |
|---|---|
| `KALSHI_KEY_ID` | `KALSHI-ACCESS-KEY` header |
| `KALSHI_PRIVATE_KEY` | Ed25519 / RSA-PSS signing key (full PEM text) |

Rules that keep it there:

- Workflows reference secrets only as `${{ secrets.KALSHI_KEY_ID }}` /
  `${{ secrets.KALSHI_PRIVATE_KEY }}` in step `env:` blocks. No workflow,
  script, doc, or test may contain a key value, an `echo` of a secret, or a
  hard-coded assignment.
- Code reads the keypair exclusively from the environment
  (`os.environ.get("KALSHI_KEY_ID")` / `...("KALSHI_PRIVATE_KEY")`). The
  library never logs key material — `signing.normalize_pem()` / `pem_header()`
  repair framing and report only the first structural PEM line.
- Locally, put values in a git-ignored `.env` (start from `.env.example`).
  `*.pem`, `*.key`, `.env*` (except `.env.example`) are ignored by git.
- `tests/test_no_secrets.py` and `tests/test_repo_security_hygiene.py` guard
  the tree in CI: no PEM key blocks, no vendor token patterns
  (`ghp_…`, `sk-…`, `AKIA…`), no credential assignments, no tracked
  `.pem`/`.key`/`.env` files, and production Kalshi hosts stay out of code.

## Reporting a suspected leak

1. Revoke/rotate the key at https://demo.kalshi.com/account/api-keys first.
2. Update the GitHub Actions secrets.
3. Open a private security advisory on GitHub (do **not** paste the key into
   an issue, PR, or log).

## Dependency hygiene

- `requirements.txt` carries upper bounds so a surprise major release cannot
  silently change signing/HTTP behaviour; Dependabot (`.github/dependabot.yml`)
  proposes bumps weekly for pip and GitHub Actions.
- Before merging a bump, run the full suite (see `CONTRIBUTING.md`).
