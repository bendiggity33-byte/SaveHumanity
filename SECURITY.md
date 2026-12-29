# Security policy — SaveHumanity

## Scope and hard invariants

This system trades **Kalshi DEMO only**. Real-money trading is hard-disabled
and must stay that way unless a human owner deliberately changes it:

- `ALLOW_REAL_MONEY = False` in `savehumanity/config.py`.
- The trading client (`savehumanity/kalshi_client.py`) only accepts an exact
  allowlist of demo base URLs. Production hosts
  (`external-api.kalshi.com`, `external-api-read.kalshi.com`,
  `trading-api.kalshi.com`, `api.kalshi.com`), lookalike hosts
  (`demo-api.kalshi.co.evil.example`), non-HTTPS schemes, userinfo, query
  strings, and non-443 ports are refused at construction, on every request,
  and again at the order boundary.
- `place_order` additionally fails closed on contradictory live-trading
  intent: `allow_live_trading=True` while `ALLOW_REAL_MONEY=False` is refused
  rather than silently ignored.

## Secrets: how credentials are handled

- The Kalshi API key ID and Ed25519/RSA private key are loaded **only** from
  environment variables (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`) — in CI these
  come from GitHub Actions secrets. They must never be committed, logged,
  printed, or pasted into issues, PRs, artifacts, or dashboards.
- Debug output may show only the PEM header/framing, never key material.
- `.gitignore` covers `.env*`, `*.pem`, `*.key`, and `kalshi_private_key*`.
  If you ever create a local key file with a different name, do not commit it.
- To verify a checkout carries no secrets or production hosts, run:

  ```
  python3 scripts/verify_no_secrets.py
  ```

  Exit code 0 means clean. The scanner is stdlib-only and false-positive
  averse (placeholder PEM fixtures and negative refusal tests are ignored).

## If a key may have leaked

1. **Rotate first, investigate second.** Revoke the key in the Kalshi
   dashboard and issue a new one; update the GitHub Actions secrets.
2. Do not paste the suspect key into any issue, PR, or chat to "show" it.
3. Open a private report (below) describing where it may have been exposed.

## Reporting a vulnerability

Please report security issues privately — do **not** open a public issue for
anything involving credentials or a way to reach a non-demo host:

- Use GitHub's private vulnerability reporting for this repository
  (the **Security** tab → *Report a vulnerability*), or contact the
  repository owner privately.
- Include: affected file/path, commit, impact, and a minimal reproduction
  that contains **no real key material** (use a throwaway generated key).
- We aim to acknowledge within a few days. Fixes land as a scoped claim on
  their own branch per `AGENT_COORDINATION.md`; the integration owner merges
  shared/canonical files.

## Coordinating with other agents

Many agents work in this repository concurrently. Before editing shared or
canonical files (the `savehumanity/` package, DB, `reports/`, `docs/`,
workflows), file a `[CLAIM]` issue for your branch and scope, and keep new
work in isolated files where possible. See `AGENT_COORDINATION.md`.
