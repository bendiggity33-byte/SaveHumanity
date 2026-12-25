# LIMITATIONS — for manual review

This page is the honest boundary of what this build can and cannot claim.
Every item is also surfaced programmatically in the dashboard's
**Flagged / Limitations** tab and in the run's `state` JSON.

## 1. Network egress in the build sandbox

The runner used to build this system can reach only a small allowlist of hosts
(GitHub, npm, PyPI). Everything else fails at the TLS layer:

| Target | Result | Consequence |
|---|---|---|
| `external-api.demo.kalshi.co` | TLS/SSL EOF | no live demo orders from this runner |
| `demo-api.kalshi.co` | TLS/SSL EOF | same |
| `external-api-ws.demo.kalshi.co` | TLS/SSL EOF | no WebSocket stream |
| `official.nba.com`, `nba.com`, `basketball-reference.com` | unreachable | no live stats/schedule/injury PDFs |
| `weather.gov` | unreachable | no live forecasts |

**Mitigation.** The pipeline is written against the real endpoints and runs
unchanged in GitHub Actions, where egress exists and `KALSHI_KEY_ID` /
`KALSHI_PRIVATE_KEY` are present as repository secrets (read-only auth check
first). Until then, the run is marked `mode: degraded`, every dependent number
is labelled `SYNTHETIC_FIXTURE`, and no claim of verified execution is made.

## 2. File naming vs. tooling constraints

Requirement: every file carries a collision-resistant, Windows-safe identifier.
Applied literally to *generated content*: reports, dashboards, ledger-derived
artefacts and archives are written as
`h<sha256(content)[:16]>__<slug>.<ext>` (lowercase, `[a-z0-9_-]` only, no
reserved DOS names, ≤ 200 chars — verified by `savehumanity.naming.is_windows_safe`
and by `tests/test_naming.py`).

**Deliberate exceptions** (structural names that tooling requires):
`savehumanity/*.py` (Python import paths), `tools/*`, `tests/*`, `.github/workflows/*`,
`dashboard/index.html` (GitHub Pages entry point), `README.md`,
`SUPREME_MASTER_RESEARCH_LINKS.md`, `FILE_MANIFEST.md`.
Renaming any of these breaks imports, Actions discovery or Pages routing.
Their content hashes are recorded in `FILE_MANIFEST.md`, which is regenerated
every run — that gives the tamper-evidence the naming rule was meant to
provide, without breaking the toolchain.

## 3. GitHub Projects / coordination tooling

- `gh project` is unavailable in gh 2.23.0; Projects (classic) is deprecated
  for this account (GraphQL error on `gh issue view`).
- Coordination therefore uses **GitHub Issues** as the board: one claim issue
  per session recording session ID, branch and file scope, plus a board table
  inside `SUPREME_MASTER_RESEARCH_LINKS.md`.
- Parallel session `arena-d6aa0ec7` holds claim Issue #1 on a different branch
  with repo-wide scope. This build touches only its own files and does not
  merge that branch; **integration review is required before any merge**.

## 4. Cryptography

`cryptography` is not installed in the sandbox. `savehumanity/kalshi_client.py`
therefore ships a dependency-free RFC 8032 Ed25519 implementation and uses
`cryptography` automatically when importable. The pure-Python signer is
verified against the RFC 8032 §7.1 test vector (`tests/test_signing.py`) and is
used for a handful of requests per run, so its speed is irrelevant. If a future
runner installs `cryptography`, signing switches without code changes.

## 5. Market data quality

- Parlay leg correlations (`RHO_TABLE`) are documented placeholders; both the
  naive product and the ρ-priced value are printed. Do not treat the ρ number
  as measured until out-of-sample legs exist.
- League constants (`LEAGUE` dict: σ_margin, σ_total, home-win rates) are
  documented defaults. Home-win rate *is* the pinned input for HCA, but the
  rate itself is a default until the official standings feed is reachable.
- No order-book depth model: slippage is not simulated, only quoted prices.
- Demo exchange liquidity is not representative of production.

## 6. Settlement

Settlement only happens from finals. In the fixture slate, "finals" are
synthetic; they are stamped `FIXTURE-…` and flagged. A live run requires a
verified official final (NBA/official box score) before a settlement block is
appended to the ledger.

## 7. Injury data

The official PDFs could not be downloaded from this runner. The ingestion,
archival (timestamp + sha256) and diff logic is real and exercised on text
extracts in `data/injuries/`, but there is no claim that those extracts match
the current official report. The Injuries banner shows revision time,
retrieval time and a STALE marker for exactly this reason.

## 8. Statistical limits

- Minimum useful sample for the H1 test is on the order of hundreds of
  settlements; current counts are far below that, and every ROI is labelled
  `insufficient_sample`.
- Brier/log-loss on tens of observations cannot separate skill from noise.
- Walk-forward on a synthetic slate can only test machinery, not edge.

## 9. Tooling gaps logged for review

| Item | Status | Where logged |
|---|---|---|
| WebSocket streaming client | specified, not implemented (stdlib has no WS) | METHODOLOGY §10 |
| GitHub Pages first deployment | workflow added; needs a push + Actions run to confirm | `.github/workflows/pages.yml` |
| Demo API egress | blocked in sandbox | `data/connection-log.jsonl` |
| gh projects API | unavailable | this file §3 |
| Parlay ρ measurement | placeholder | `simulation.RHO_TABLE` |
| Per-player minutes redistribution | proposed (S-05), not implemented | suggestions panel |
