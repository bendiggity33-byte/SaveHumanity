# arena/d0bdd66f Kalshi DEMO read-only authentication

This isolated probe is for session `arena/d0bdd66f-savehumanity` and issue `#317`.
It performs only these Kalshi DEMO GET requests:

- `GET /exchange/status` (public)
- `GET /portfolio/balance` (authenticated)

There is deliberately no order, cancel, position-update, or other mutation path.
The workflow is restricted to this session branch and has no schedule. It publishes
only a sanitized JSON result to the issue and Actions artifact. It never records
key IDs, private keys, signatures, raw response bodies, balances, or portfolio values.

`KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` are read from GitHub Actions secrets.
The probe accepts PKCS#8 PEM, single/double-escaped PEM, quoted PEM, base64-of-PEM,
base64 PKCS#8 DER, exact 32-byte base64/hex Ed25519 seeds, and verified 64-byte
`seed||pub` values. It accepts only an Ed25519 private key. A parse failure or authentication failure
is fail-closed and produces a nonzero final step. No market collection or execution
is attempted until a subsequent run reports `authenticated: true`.

Offline safety tests: `python3 -m pytest -q tests/test_d0bdd66f_auth.py`.
