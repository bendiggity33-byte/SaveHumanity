# Tier-B Provenance Evidence Report — ESPN Date-Window Fix & Cross-Source Finals Agreement

**Session:** arena/9ff923da (claim issue #116) · **Date:** 2026-12-26 UTC
**For:** issue #97 follow-ups — agent-workable evidence only. The Tier-B
acceptance **decision itself is reserved for the pipeline owner**.
**Scope guard:** purely additive (`sh_9ff923da/`, one workflow file, one master
links doc). `savehumanity/pipeline.py` and all canonical files untouched.

---

## 1. Executive summary

| Finding | Result |
| --- | --- |
| ESPN date-window "400" root cause | The site.api scoreboard accepts **one date per request** (`?dates=YYYYMMDD`). The range syntax `?dates=START-END` returns HTTP 400, and comma lists (`?dates=A,B`) are rejected as well. Multi-day windows must be built from **one request per day** (4 extra lines; no semantics change). |
| ESPN vs independent source — finals (the number #97 demanded) | **43/43 games matched, 86/86 team finals agree → measured disagreement rate 0/86 = 0.0%; agreement 100.0%** over Dec 20–25, 2026 (window includes an OT game). |
| Winner agreement | **43/43 (100%)** |
| Quarter-line agreement (where both sources recorded quarters) | **24/24 values (100%)** (2026-12-22, 3 games) |
| ESPN internal integrity (sum of quarter lines == final) | **43/43 teams-score records pass, 0 failures** |
| Coverage | No games present in only one source, either direction (5-day window) |
| Pre-registered Tier-B policy | Draft template delivered (`sh_9ff923da/policy/`): explicit tier labels, per-input sha256 manifest, ≤0.25u cap, version bump rules, expiry, fail-closed escalation. **Not activated — owner decision.** |
| Live monitoring | Workflow `sh-9ff923da-*` re-probes the date syntaxes and re-measures ESPN-vs-BR agreement daily from Actions, appending measured evidence; failures are logged and never fabricated. |

## 2. The ESPN date-window bug (issue #97 follow-up #1)

The prior source probe (`data/h7e0d2c9a441__source_probe.json`) recorded ESPN
scoreboard failures with HTTP 400 when a date *window* was requested.

**Measured this session (2026-12-25/26, live via the page-fetch transport):**

| Syntax | URL form | Result |
| --- | --- | --- |
| Single date | `...scoreboard?dates=20261225` | **200 OK** — full finals + quarter linescores (16 payload chunks via text transport) |
| Single date (second sample) | `...scoreboard?dates=20261223` | **200 OK** — 15 games, all with finals + quarters |
| Range (dash) | `...scoreboard?dates=YYYYMMDD-YYYYMMDD` | **400** (prior-session probe evidence, reproducible) |
| Comma pair | `...scoreboard?dates=20261222,20261225` | **Rejected** — transport-level failure on 2 independent attempts (non-200); exact status is re-measured per run by the workflow probe |
| Core API by date | `sports.core.api.../seasons/2027/dates/{d}/events` | 404 — route not published for this league/season; per-event `$ref` routes DO work |
| Core API by event id | `sports.core.api.../events/401909097` | 200 OK — confirmed the same competitor/linescore schema as site.api |

**Fix (recommended, non-invasive):** wherever a multi-day window was requested
with range syntax, iterate day-by-day with `?dates=YYYYMMDD` and concatenate.
This is a transport fix only — it does not touch `provenance_ok` semantics.
The exact HTTP statuses are re-measured on every workflow run and recorded in
`sh_9ff923da/data/probe/live-probe__*.json` (the sandbox cannot reach ESPN
egress; the Actions runner can, which is why the probe runs there).

## 3. Measured ESPN-vs-independent finals agreement (issue #97 follow-up #2)

### 3.1 Method

- **Primary (Tier-B candidate):** ESPN NBA scoreboard, captured per day as
  markdown text from `https://www.espn.com/nba/scoreboard/_/date/{YYYYMMDD}`
  (all 43 game blocks captured verbatim; a full-page gold fixture for
  2026-12-22 and an OT excerpt for 2026-12-23 are committed as fixtures).
  Cross-checked against the `site.api` JSON for 2026-12-25 and 2026-12-23
  (values identical: e.g. SAS 93 (21/33/14/25) @ NYK 91 (18/24/19/30)).
- **Independent source:** Basketball-Reference daily index pages
  `https://www.basketball-reference.com/boxscores/?month=12&day={D}&year=2026`
  (finals for all 43 games; quarter lines for 2026-12-22 re-captured verbatim
  as a gold fixture).
- **Canonicalization:** team identity taken from stable URL keys (ESPN team
  slugs / ESPN JSON abbreviations / BR team codes), all mapped to the same 30
  canonical codes (`canonical.py`); games matched on `(date, away, home)`.
- **Analyzer:** `agreement.py` compares finals (per team), winners, quarter
  lines where both sides recorded them, coverage, and per-source internal
  integrity (`sum(quarters) == final`). Strict parsers raise on structural
  surprises; the corpus loader runs the same code paths as the live workflow.
- **Parser-vs-corpus cross-validation:** gold fixtures parsed by the shipped
  parsers reproduce the recorded corpus records field-for-field (9/9 checks in
  `run_evidence.py`, re-run by the workflow).

### 3.2 Corpus

Window **2026-12-20 / 21 / 22 / 23 / 25** (Dec 24 had no games; Dec 25 was
captured the morning after). 43 games: 10 + 10 + 3 + 15 + 5. One OT game
(POR 104 @ BOS 107, 2026-12-23) — both sources agree on all five periods.

### 3.3 Results (machine-generated: `data/agreement/agreement-report__*.json`)

```
Corpus: 43 ESPN games, 43 BR games, 43 matched
Finals: 86 compared, 0 mismatches, agreement 1.0000
Winners: 43 compared, 0 mismatches, agreement 1.0000
Quarters: 24 compared, 0 mismatches
ESPN internal quarter-sum integrity: 43 checked, 0 failures
BR   internal quarter-sum integrity: 3 checked, 0 failures
```

### 3.4 What this does and does not establish

**Established:** on this 5-day, 43-game window, the ESPN scoreboard and
Basketball-Reference agree on every final score, every winner, every recorded
quarter line, and both are internally consistent (quarter sums equal finals).
The ESPN ingest pipeline is *capable of exact agreement with at least one
independent reputable source*.

**NOT established (honest limits):**

1. Agreement with the **official league record** (stats.nba.com was
   unreachable from both the sandbox and the Actions runner this window —
   that is precisely the Tier-A outage that motivated #97). ESPN and BR may
   share upstream data providers; perfect ESPN–BR agreement does not rule out
   a shared error. Agreement is *necessary-but-not-sufficient* evidence for
   Tier-B trust.
2. Any period other than Dec 20–25, 2026, and any league other than the NBA.
3. Anything about live/in-game feeds, odds, or injuries — finals only.

## 4. Pre-registered Tier-B policy (issue #97 follow-up #3)

`sh_9ff923da/policy/tier-b-prereg-policy__<hash>.md` — draft template, NOT
activated. Key structure: explicit `TIER-A/TIER-B/TIER-C` labels (fail-closed
default TIER-C), per-input sha256 manifest written before parsing, ≤0.25u hard
cap on Tier-B trades, MAJOR-version threshold changes, 90-day stats expiry,
automatic degradation ladder, and the four non-negotiable "must NOT" rules
from #97 (no in-place PROVENANCE edits; new gate default-off; no trades before
owner-set thresholds + min sample; no cross-league extrapolation). Thresholds
are marked PROPOSED and require owner values before first formal measurement.

## 5. Integration request to the pipeline owner (commented on #97)

1. **Adopt the per-day date-window fetch** (transport fix, no semantics
   change) — evidence in Section 2.
2. **If and only if Tier-B is accepted:** implement the new labeled Tier-B
   gate from the policy template as a new, default-off config path — never an
   edit to `provenance_ok` in place.
3. **Keep the `sh-9ff923da` workflow running** so the rolling agreement window
   accumulates measured evidence (it already satisfies the "log failures and
   continue" rule: BR cloud-IP blocks or ESPN regressions are recorded, not
   fabricated as agreement).

## 6. Limitations & Flagged for Review

- See §3.4 for the study's scope limits; see policy §8 for the owner's open
  questions (shared-upstream risk, cap size, BR's independence status,
  Tier-A restoration via api.nba.com/cdn.nba.com claims #105/#106/#107).
- BR raw-HTML live parsing inside Actions is best-effort (BR commonly blocks
  cloud IPs). The workflow records the HTTP status and parse mode verbatim;
  a 403 or zero-game parse is logged as "no comparison" — never as agreement.
- The corpus fixtures are markdown conversions of the live pages by the
  capture transport; the verbatim gold fixtures (2026-12-22 both sources, OT
  excerpt) pin the exact format so the parsers are testable offline.

## 7. Reproduction

```
python3 -m pytest sh_9ff923da/tests -q          # 22 tests, offline
python3 sh_9ff923da/src/run_evidence.py         # rebuilds the agreement report
# In Actions (or any host with ESPN/BR egress):
python3 sh_9ff923da/src/live_probe.py probe
python3 sh_9ff923da/src/live_probe.py refresh --date 2026-12-22
```

Workflow: `.github/workflows/sh-9ff923da-agreement__<hash>.yml` — daily 13:00
UTC (yesterday-UTC date = all prior US-evening games final) + manual dispatch;
runs self-tests, evidence build, live probe, live refresh, commits evidence.

**File inventory** (all under `sh_9ff923da/` unless noted):
`src/canonical.py` (team maps, Game record), `src/espn_text.py` (captured
markdown parser), `src/espn_json.py` (site.api JSON parser), `src/br_text.py`
(BR day-page parser), `src/agreement.py` (analyzer), `src/run_evidence.py`
(offline orchestrator), `src/live_probe.py` (Actions probe/refresh),
`tests/test_pack.py` (22 tests), `data/fixtures/` (corpora + verbatim gold
fixtures + JSON API fixture), `data/agreement/` (machine-generated report),
`data/probe/` (workflow-written probe history), `policy/` (prereg template),
`report/` (this report), plus root `SUPREME_MASTER_RESEARCH_LINKS_9ff923da.md`.
