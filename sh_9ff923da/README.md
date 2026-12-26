# sh_9ff923da — Tier-B Provenance Evidence Pack (issue #97 follow-ups)

Agent session `arena/9ff923da`, claim issue **#116**. Deliverables for
issue **#97**'s agent-workable follow-ups — **the Tier-B acceptance decision
itself is reserved for the pipeline owner** and is NOT made here.

## What this pack contains

1. **ESPN date-window fix evidence** — the site.api scoreboard accepts one
   date per request; range (`START-END`) returns 400 and comma lists are
   rejected. Multi-day windows = one request per day. Re-measured live by the
   workflow probe on every run. → `data/probe/`, `report/`.
2. **Measured ESPN-vs-independent finals agreement** — 43 NBA games
   (2026-12-20/21/22/23/25): 86/86 team finals agree (0.0% disagreement),
   43/43 winners, 24/24 quarter values, 43/43 internal quarter-sum checks,
   zero coverage gaps. Machine-generated report: `data/agreement/`.
3. **Pre-registered Tier-B policy template** (explicit tiers, per-input
   sha256 manifest, ≤0.25u cap, versioning, expiry, fail-closed ladder) —
   DRAFT, not activated. → `policy/`.

## Layout

```
sh_9ff923da/
  README.md            this file
  src/canonical.py     team canonicalization + Game record
  src/espn_text.py     parser: ESPN scoreboard pages captured as markdown
  src/espn_json.py     parser: site.api scoreboard JSON (Actions path)
  src/br_text.py       parser: BR day pages captured as markdown
  src/agreement.py     the agreement analyzer (metrics + integrity checks)
  src/run_evidence.py  offline orchestrator: fixtures -> corpora -> report
  src/live_probe.py    live probe + daily agreement refresh (Actions only)
  tests/test_pack.py   22 offline tests (parsers, analyzer, corpora, live pure fns)
  data/fixtures/       captured evidence: 2 corpora, 2 verbatim gold pages,
                       OT excerpt, site.api JSON event fixture
  data/agreement/      machine-generated measured report (+ live history)
  data/probe/          workflow-written live probe history
  policy/              pre-registered Tier-B policy template (draft)
  report/              the human-readable evidence report
```

## Guarantees

- **Additive only.** No edits to `savehumanity/pipeline.py` or any canonical
  file (per #97 "What must NOT happen").
- **Fail closed, fail loud.** Strict parsers raise on surprises; live fetch
  failures are logged into evidence and never treated as agreement; no
  fabricated data of any kind.
- **Offline-testable.** All logic is exercised by pytest against captured
  fixtures; the workflow runs the same tests as its gate before any live
  call.
- **Windows-safe, hash-suffixed, unique filenames** throughout.

## Run it

```
python3 -m pytest sh_9ff923da/tests -q
python3 sh_9ff923da/src/run_evidence.py
```

Workflow: `.github/workflows/sh-9ff923da-agreement__<hash>.yml` (daily 13:00
UTC + manual dispatch). It re-runs the tests, rebuilds the corpus report,
probes the ESPN date syntaxes, refreshes live agreement for yesterday, and
commits any new evidence.

Master links: `../SUPREME_MASTER_RESEARCH_LINKS_9ff923da.md`.
