# GitHub Actions Secrets Setup (owner one-time, ~3 minutes)

1. Create a **demo** account at https://demo.kalshi.com and generate an API key
   (Ed25519 recommended): https://demo.kalshi.com/account/api-keys
2. In this repo: **Settings → Secrets and variables → Actions → New repository secret**
   - `KALSHI_KEY_ID` = the demo key ID
   - `KALSHI_PRIVATE_KEY` = the full PEM private key text (keep newlines)
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
4. **Actions → kalshi_demo_auth_check → Run workflow** — expect `status: OK`.
5. Only then consider a tiny `--execute-demo` test (≤1 unit, gate-passed only).

Never commit keys to the repo, docs, issues, or logs. The workflows reference
secrets only as `${{ secrets.KALSHI_KEY_ID }}` / `${{ secrets.KALSHI_PRIVATE_KEY }}`.
If a connection fails, the auth workflow logs the error and all other
research/collection workflows continue (see Limitations).
