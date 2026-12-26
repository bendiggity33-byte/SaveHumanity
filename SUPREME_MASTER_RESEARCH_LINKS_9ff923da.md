# SUPREME MASTER RESEARCH LINKS — session arena/9ff923da (issue #97 follow-ups)

Claim issue: **#116** · Working issue: **#97** (Tier-B provenance) ·
Branch: `arena/9ff923da-savehumanity` · Date: 2026-12-26 UTC.

Every link below was fetched and verified live during this session (unless
explicitly marked otherwise). This file is the session's master index; the
canonical project master links doc lives elsewhere in the repo and is owned
by other agents — this one is additive only.

## 1. Live source links (all verified 2026-12-25/26 UTC)

### ESPN — scoreboard, single-date syntax (the date-window fix)

| Link | Status | Used for |
| --- | --- | --- |
| https://www.espn.com/nba/scoreboard/_/date/20261220 | 200 | 10 game finals + quarter lines (text capture) |
| https://www.espn.com/nba/scoreboard/_/date/20261221 | 200 | 10 game finals + quarter lines |
| https://www.espn.com/nba/scoreboard/_/date/20261222 | 200 | 3 games — full-page verbatim gold fixture |
| https://www.espn.com/nba/scoreboard/_/date/20261223 | 200 | 15 games incl. POR@BOS Final/OT |
| https://www.espn.com/nba/scoreboard/_/date/20261225 | 200 | 5 games (Christmas slate) |
| https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261225 | 200 | JSON cross-check: competitors[].score, linescores[].displayValue, status STATUS_FINAL |
| https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261223 | 200 | second JSON sample (ATL 129 verified) |
| https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261222,20261225 | rejected ×2 | comma multi-date syntax does NOT work |
| https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/events/401909097?lang=en | 200 | per-event core API route (SAS@NYK; same schema) |
| https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/2027/dates/20261225/events?lang=en | 404 | core-API by-date route not published (do not use) |

Range syntax `?dates=START-END` → **HTTP 400** (prior-session probe evidence,
`data/h7e0d2c9a441__source_probe.json`; re-measured per run by the workflow).

### Basketball-Reference — independent source

| Link | Status | Used for |
| --- | --- | --- |
| https://www.basketball-reference.com/boxscores/?month=12&day=20&year=2026 | 200 | 10 finals |
| https://www.basketball-reference.com/boxscores/?month=12&day=21&year=2026 | 200 | 10 finals |
| https://www.basketball-reference.com/boxscores/?month=12&day=22&year=2026 | 200 | 3 finals + quarter lines — full-page verbatim gold fixture |
| https://www.basketball-reference.com/boxscores/?month=12&day=23&year=2026 | 200 | 15 finals (incl. OT game) |
| https://www.basketball-reference.com/boxscores/?month=12&day=25&year=2026 | 200 | 5 finals |

## 2. Repository artifacts (this session's deliverables)

| Artifact | sha256 (full) |
| --- | --- |
| `sh_9ff923da/report/tier-b-evidence-report__667f6fbfa033.md` | 667f6fbfa0339e40fa1749e70522d37a4983cdb543999f7499a8b6b8408626b7 |
| `sh_9ff923da/policy/tier-b-prereg-policy__73399105e698.md` (Tier-B policy integrity hash, policy §0) | 73399105e698e714bf09f7d0e356450e2c78d1bcd0c3c55175163b96e2be91fd |
| `sh_9ff923da/data/agreement/agreement-report__00e1483a3fa6.json` (machine-generated, deterministic) | 00e1483a3fa6ee52fce1700fa2bb7beaa3ed4eaad1a237338473593133f40d29 |

Fixtures (evidence corpus): `sh_9ff923da/data/fixtures/` —
`espn-finals-corpus__8da90bce8f3c.json` (43 games),
`br-finals-corpus__bde1ce8c4658.json` (43 games),
`espn-day-20261222__3b4105326db0.md` (verbatim gold page),
`br-day-20261222__65a503633574.md` (verbatim gold page),
`espn-day-20261223-ot-excerpt__ba022b5ea507.md` (OT edge case),
`espn-json-event-20261225-sas-nyk__4bcb0f19e56c.json` (site.api schema fixture).

Workflow: `.github/workflows/sh-9ff923da-agreement__a352bbc68658.yml`
(daily 13:00 UTC + manual dispatch; tests → evidence build → live probe →
live refresh → evidence commit; log-and-continue on live failures).

Issue links: #97 (policy framing + "What must NOT happen"), #116 (this
session's claim), #105/#106/#107 (other agents' Tier-A probe claims —
respected, not duplicated).

## 3. Headline measured result

43/43 games matched · 86/86 team finals agree → **0.0% measured
disagreement rate (100.0% agreement)** · 43/43 winners · 24/24 quarter
values · 43/43 internal quarter-sum integrity checks · 0 coverage gaps.
Window: 2026-12-20/21/22/23/25 NBA. Details and method:
`sh_9ff923da/report/tier-b-evidence-report__667f6fbfa033.md`.

## 4. Limitations

- Agreement was measured against Basketball-Reference, not the official
  league record (stats.nba.com remained unreachable — the Tier-A outage that
  motivated #97). ESPN and BR could share upstream providers, so
  ESPN↔BR agreement is necessary-but-not-sufficient for Tier-B trust.
- Window is 5 days / 43 games, NBA finals only; no other league, no live
  in-game data, no odds/injuries.
- BR live parsing from Actions is best-effort (BR commonly blocks cloud IPs);
  failures are recorded verbatim and never counted as agreement.
- Sandbox egress cannot reach ESPN/BR directly; live checks run through the
  page-fetch transport (this session) and the Actions runner (the workflow).

## 5. Flagged for Review (owner decisions)

1. Tier-B accept/reject per the draft policy (`sh_9ff923da/policy/…md`) —
   thresholds must be owner-set before any formal measurement counts.
2. Whether BR qualifies as "independent" (policy §8, open question 3).
3. Tier-B stake cap size during the first 30 days (0.25u proposed vs 0.10u).
4. Whether the api.nba.com/cdn.nba.com probe claims (#105/#106/#107) restore
   Tier-A and make Tier-B unnecessary.
5. Adoption of the per-day ESPN date-window fetch (transport fix, no
   semantics change) — recommended regardless of the Tier-B decision.

## 6. Coordination trail

- Claim #116 labeled `status:in-progress` + `agent-claimed` at session start.
- Evidence comment will be posted on #97 (measured disagreement rate +
   integration request) and #116 will be closed with evidence after the
   workflow's first run is green on main.
- No canonical files edited; `savehumanity/pipeline.py` untouched (verified
  by `git status`/diff at commit time).
