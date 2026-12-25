# Limitations log — manual review (SH-UID via `sh8c4f2a9e1b7d6c/uid.py`)

Every limitation encountered, the workaround attempted, and the residual risk. Updated by every cycle; nothing here blocks other workstreams.

| # | Limitation | Evidence | Workaround in place | Residual risk / manual action |
|---|---|---|---|---|
| L1 | Arena sandbox egress allows only github.com + pypi.org (+ npm/codeload). Kalshi demo, stats.nba.com, ESPN, api.weather.gov unreachable from this session | curl probes return 000 for all four hosts (2026-12-25) | All live calls are isolated adapters (`ingest.py`, `kalshi.py`) that log failures and continue; bundled sample snapshot clearly labelled SAMPLE; GitHub Actions (open egress + secrets) performs live refresh | Until Actions runs with secrets, outputs are sample/paper. **Manual: confirm repo secrets exist** |
| L2 | No `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` in this session environment | `cli auth-check` → "not set" (exit 2) | Read-only auth-check is the first step of every workflow; engine refuses live mode without passing auth; workflows read secrets by name | **Manual: add the two Ed25519 demo secrets under Settings → Secrets → Actions** (demo key pair from demo.kalshi.co profile) |
| L3 | `cryptography`/`requests`/`pytest` not installed; assumed stdlib-only | ImportErrors on probe | Pure-Python RFC 8032 Ed25519 (verified vs RFC test vector), urllib transport, unittest suite | Pure-Python signing is slower — irrelevant at this order rate. Revisit only behind the same interface |
| L4 | `gh project` subcommand unavailable in this environment (gh without projects extension) | `gh project list` → "unknown command" | Coordination board maintained as `docs/github-project-board__sh-e99acc030098883f.md` + GitHub Issues fallback | **Flagged:** create a GitHub Project (owner: bendiggity33-byte) and mirror the board; token scopes may need `project` scope |
| L5 | Kalshi demo WS endpoint cannot be exercised from sandbox | wss hosts unreachable (see L1) | REST polling tracker live; WS subscribe payload documented in `kalshi.py:ws_subscribe_hint`; Actions cron polls every 5 min | WS latency/jump timing studied only after Actions runs |
| L6 | Arena coordinates are venue-city public coordinates, not surveyed arena pins | `data/arena_coordinates__sh-f861e7a081d9186c.csv` source column | Travel is used only as a coarse gate/adjustment; source column says "verify exact arena pin in Actions refresh" | **Flagged:** replace with exact venue pins from official arena pages |
| L7 | Bundled sample slate/results are synthetic | `data/sample_slate__sh-1a84ae9b292b1d13.json` label; results feed `status=verified_sample` | Provenance gate waives sample ONLY for PAPER_SAMPLE trades; live mode hard-blocks sample provenance | Never cite sample numbers as real performance |
| L8 | GitHub Actions free-tier cron is best-effort (delays/drops possible) | GitHub platform behaviour | Workflows are idempotent (deterministic client_order_id, append-only logs); settlement re-checks hourly | 24/7 tracking granularity is 5 min on GH cron; WS in Actions tightens this |
| L9 | Kalshi signing string excludes query string (path only) | Kalshi v2 docs behaviour encoded in `kalshi.py:_sign` | Auth-check workflow will surface a signature error immediately if wrong; fix is one line | **Flagged:** verify first Actions auth-check run output |
| L10 | Sample injury reports are text stand-ins, not real PDFs | `data/sample_injuries/*` | `ingest.store_injury_pdf` + parser + diff implemented for real PDFs (text-layer extract step still needed in Actions: pdfminer/pypdf install there, or `pdftotext`) | Add PDF text extraction step to refresh workflow |

## Connector/tool capability summary (for manual review)
- **GitHub (git/gh):** full read/write on this repo from sandbox ✓ (branch push in-session). Projects API ✗ (L4).
- **Kalshi demo REST:** code complete + unit-verified signing; live execution pending secrets + Actions egress (L1/L2).
- **Kalshi demo WS:** documented, not yet exercised (L5).
- **Web search/fetch tools:** available to the agent; primary data paths deliberately use official-source adapters so provenance is auditable in-repo.
- **PyPI:** reachable (dependency installs possible in Actions if ever needed); stdlib chosen to keep the system runnable anywhere.
