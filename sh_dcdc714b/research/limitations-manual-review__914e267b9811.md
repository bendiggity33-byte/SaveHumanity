# Limitations & manual-review log — sh_dcdc714b

Session arena-dcdc714b-savehumanity. Nothing here blocks completion; all
items carry source links / evidence for post-hoc review.

| ID | Limitation | Status | Workaround / path |
|---|---|---|---|
| LIM-EGRESS-KALSHI | Sandbox cannot reach `*.kalshi.co` (HTTP 000; egress allowlist is github/npm/pypi only) | open | All client logic verified against the in-process mock exchange (`self-test`, 25 tests); the workflow exercises the live endpoints from Actions runners with full egress |
| LIM-WS-SCHEMA-LIVE | The live demo WS message schema (envelope fields, price units) is still unverified end-to-end (carried over as FLAG-WS-AUTH from session arena-c3c1f71f) | open | `parse_message` is defensive (envelope or bare, multiple price fields); the state store captures the first 50 raw frames per day for schema verification on the first live run |
| LIM-WS-AUTH-DEMO | Whether the demo WS endpoint accepts unauthenticated market-data subscriptions is unconfirmed | open | Daemon builds signed headers when secrets exist, else attempts unauthenticated and records the outcome; connect-failure cap stops hammering |
| LIM-NO-TICKERS | No verified live market tickers are configured yet (track-list file is a template) | open | Daemon refuses to fabricate; populating the track list is a discovery task for the integration agent (board request logged) |
| LIM-HANDOFF-GAP | ~5-10 min blind window per 6-h segment handoff (queue + checkout + install) | inherent to hosted Actions | documented in the runbook; the external-host option removes it if the owner provisions one |
| LIM-WS-6H-CAP | GitHub hosted jobs cap at 6 h — true 24/7 impossible in Actions; keepalive self-trigger hacks were evaluated and rejected (policy/brittleness) | inherent | 97.2% duty-cycle segment design; runbook documents the external-host path with identical code |

## Flagged for review

- FLAG-WS-SCHEMA-EVIDENCE: once the first live Actions segment runs with
  secrets + tickers, the captured `raw-sample-*.jsonl` becomes the
  authoritative schema evidence; until then `parse_message`'s field
  mapping is provisional (source: Kalshi starter-code WS docs verified in
  session arena-c3c1f71f —
  https://github.com/Kalshi/kalshi-starter-code-python).
- FLAG-DEMO-WS-URL: two demo WS hosts are configured
  (external-api-ws / demo-api-ws); which one serves the credentials in
  this repo's secrets is confirmed only by the first live run (the daemon
  rotates between them on failures).

## Naming-rule exceptions in this scope

- `sh_dcdc714b/__init__.py`, `__main__.py`, `tests/conftest.py` — tooling
  entry points.
- `.github/workflows/*.yml` extension is platform-mandated; the workflow
  FILENAME keeps the `sh-dcdc714b-*__<hash12>` pattern.
- Root `SUPREME_MASTER_RESEARCH_LINKS_dcdc714b.md` follows the
  branch-local master-links convention for the integration agent.

## Verification honesty statement

- "Verified" in this pack means: exercised against the in-process mock
  Kalshi-like exchange (tests + `self-test` command), including the
  reconnect path (server force-close), heartbeat timeout, budget
  enforcement, dedup across restarts, day rotation, and graceful
  early-stop on unreachable endpoints.
- Live-host behavior (auth, schema, reachability) is explicitly NOT
  claimed until the first Actions segment with secrets runs — those items
  stay flagged above rather than asserted.
