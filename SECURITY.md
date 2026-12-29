# Security policy

## Scope: DEMO only, by construction

This system trades **Kalshi demo only**. Real-money trading is hard-disabled
in code (`ALLOW_REAL_MONEY = False` in `savehumanity/config.py`; the client
refuses every non-allowlisted host at construction *and* at the order
boundary — see `_assert_demo_base_url` in `savehumanity/kalshi_client.py`).
**Never use production Kalshi keys with this repository.** If you have a
production key, it does not belong here, in CI, or in any env file used by
this code.

## Where credentials live (and nowhere else)

| Credential | Authorized locations | Never |
|---|---|---|
| Kalshi demo API key ID (`KALSHI_KEY_ID`) | GitHub Actions secrets; local env / git-ignored `.env` | Committed files, logs, issues, artifacts |
| Kalshi demo private key (`KALSHI_PRIVATE_KEY`) | GitHub Actions secrets; local env pointing at a file outside the repo | Committed files (`.pem`/`.key` are git-ignored), chat, tickets |

* `.env.example` is the only tracked env template and holds placeholders
  only (`tests/test_repo_guards.py` asserts this).
* `scripts/check_no_secrets.py` (CI + pre-commit) and
  `tests/test_no_secrets.py` fail on complete PEM blocks, vendor-token
  shapes, literal `KALSHI_PRIVATE_KEY=` assignments, and bearer tokens.
  Output shows file/line/pattern only — never matched values.
* Secrets are read from the environment (`os.environ`), are never logged,
  and signing errors report only the PEM header line and error classes
  (`savehumanity/signing.py`).

## Workflow rules for secrets

1. A workflow that injects `secrets.KALSHI_*` must not run that job on
   `pull_request` events: PR code + secrets + a write-capable token is the
   classic "pwn request" pattern. Gate secret jobs to
   `workflow_dispatch`/`schedule`/`push` (model:
   `.github/workflows/sh_5d9766f0_ci.yml`, where the auth job requires an
   explicit dispatch input). `tests.yml` and CI hold no secrets at all.
2. Default token permission is `contents: read`. `contents: write` exists
   only where a scheduled cycle deliberately commits regenerated
   data/reports back (the commit-back design in `docs/REPO_MAP.md`).
3. Never print, echo, or upload secret values or signed headers. Sanitized
   auth results (status booleans only) are the approved artifact shape.

## Reporting a vulnerability or a suspected leak

Do **not** open a public issue containing credential material, keys, or
proof-of-exploit details.

1. If a Kalshi key may have leaked: revoke/regenerate it in Kalshi **demo**
   API settings first, then update the GitHub Actions secret. Assume any
   value that reached git history is public forever (history purge =
   `git filter-repo` + force-push + key rotation, in that order — rotation
   alone is not optional).
2. Report everything else via GitHub private vulnerability reporting
   (Security → Advisories) on this repository, or contact the maintainer
   privately through GitHub. Include affected paths/commits and impact;
   redact secrets to their first/last 4 characters if you must identify one.

## Supported versions

Only `main` receives security fixes. Frozen per-session packs (see
`docs/REPO_MAP.md`) are hash-pinned historical evidence and are not patched
in place; fixes land in the canonical `savehumanity/` package.
