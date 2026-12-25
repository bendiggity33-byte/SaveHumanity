# Limitations of Connected Tools — Manual Review Log

**Session:** arena-c3c1f71f-savehumanity. Statuses re-checked each cycle;
open items also appear in every report (§11) and on the bet surface.

| ID | Limitation | Status | Workaround in place |
|---|---|---|---|
| LIM-EGRESS-KALSHI | Sandbox cannot reach `*.kalshi.co` (egress allowlist is GitHub/PyPI only; both demo hosts returned HTTP 000) | open | Identical client code path runs against the in-process mock exchange (stamped `environment=mock-sandbox`); live demo calls execute in GitHub Actions workflows with repo secrets |
| LIM-SECRETS | `gh secret list` returns HTTP 403 (integration token cannot manage secrets), so KALSHI_KEY_ID / KALSHI_PRIVATE_KEY cannot be read or set from the sandbox | open — **repo owner must add the two secrets once** | auth-check workflow verifies and reports; live cycle/tracker degrade gracefully to offline analytics with logged limitations (never fabricated) |
| LIM-SPORTS-EGRESS | stats.nba.com / ESPN / api.weather.gov unreachable from sandbox | open | Collectors are implemented + fixture-tested; data-refresh workflow runs them with full egress and records per-source status |
| LIM-GH-PROJECTS | GitHub Projects (v2) board creation unavailable via sandbox gh 2.23 / token | open | Issues used as the coordination board (claim #35 with labels); integration agent may import into a Project |
| LIM-WS-AUTH | WebSocket login not exercised against the live demo host | open (FLAG-WS-AUTH) | REST polling is the primary price×time source; WS is an enhancement |
| LIM-ORDER-SCHEMA | Which order payload schema the demo host currently accepts (modern bid/ask vs legacy yes/no) is only confirmable live | open (FLAG-ORDER-SCHEMA) | Client tries modern first, falls back to legacy on 4xx schema rejection, logs both |
| LIM-ARENA-COORDS | Arena coordinates compiled from general knowledge, not re-fetched from an official source in-sandbox | open (FLAG-ARENA-COORDS) | data-refresh workflow queued to re-verify; table is flagged in every artifact that uses travel distance |
| LIM-NEWS-LINKS | Automated news attribution needs a search API key that is not present | open (FLAG-NEWS-LINKS) | Jumps ≥ $0.10 logged with candidate news-search links for human review |
| LIM-PRICING-SIMPLIFICATION | Kalshi fee modeled as `0.07·p·(1−p)` per contract; maker/taker nuances and demo-fee differences may vary | open | Fee parameter is a single documented constant; first live fills recalibrate it via the self-improvement loop |

## Naming-rule exceptions (platform-mandated exact filenames)

Files that tooling REQUIRES at exact names and therefore cannot carry the
`__<sha256-12>` suffix (documented, exhaustive list):

- `sh_c3c1f71f/__init__.py`, `sh_c3c1f71f/__main__.py` — Python package/CLI
  entry (the hash-name loader lives inside `__init__.py`).
- `sh_c3c1f71f/tests/conftest.py` — pytest discovery.
- `sh_c3c1f71f/.gitignore` — git semantics.
- `.github/workflows/*.yml` — extension mandated; every workflow FILENAME
  still carries the `sh-c3c1f71f-*__<hash12>` unique pattern.
- `index.html` for GitHub Pages — never committed; materialized in the
  deploy artifact only (`sh-c3c1f71f-pages` workflow).
- Repository-root `README.md` — pre-existing shared file owned by the
  integration claim (issue #5), not modified by this session.
- Repository-root `SUPREME_MASTER_RESEARCH_LINKS_c3c1f71f.md` — follows the
  multi-agent branch-local master-links naming convention (`_c3c1f71f`
  suffix makes it collision-proof across parallel agents' root documents);
  the integration agent folds it into the shared root master doc.

Everything else in this scope is `<slug>__<sha256-12>.<ext>`, salted with
the session id, Windows-safe (ASCII, ≤96 chars, no reserved device names,
no trailing dots/spaces) — `uids.verify_tree` enforces this on every CI run.

## Resolution log

- 2026-12-25: fixture market-price formula corrected (probability bias
  found and fixed during E2E testing; logged in commit history).
- 2026-12-25: gate context wiring bug (estimator_disagreement / value)
  found by report inspection and fixed; tests added.
- 2026-12-25: settlement verification date-matching bug fixed (team-name
  only matching could hit older meetings).
