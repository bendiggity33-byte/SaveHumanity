# OFFICIAL FEED VERIFICATION — NFL / NCAA

_Captured 2026-12-26T21:19:57.776994Z for 20261226; session `arena/9d216590-savehumanity`._

> **READ-ONLY RESEARCH — 0 orders placed.**  Live attempt state: **OFFICIAL_FEED_LIVE_CAPTURED**. ESPN rows are Tier-B, not league-official.

This branch-local evidence pack does not modify the canonical database, pipeline, gates, ledger, dashboard, or shared outputs.

## Source and provenance coverage

| League | Tier | Fetch/JSON | Games | Final candidates | Verified finals | Freshness gate | Provenance gate | Source |
|---|---|---|---|---|---|---|---|---|
| NFL | B | True / True | 2 | 0 | 0 | False | False | https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=20261226 |
| NCAAF | B | True / True | 5 | 1 | 0 | False | False | https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=20261226 |
| NCAAMB | B | True / True | 0 | 0 | 0 | False | False | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?dates=20261226 |
| NCAWB | B | True / True | 0 | 0 | 0 | False | False | https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard?dates=20261226 |

## Games and final-verification reasoning

| League | Game | Date | Away | Home | Status | Away score | Home score | Away periods | Home periods | Tier | Verified final | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFL | 401873145 | 2026-12-26T21:30Z | Cincinnati Bengals | Indianapolis Colts | Scheduled | 0 | 0 | [] | [] | B | False | not a completed final with both scores |
| NFL | 401873147 | 2026-12-27T01:00Z | Washington Commanders | Minnesota Vikings | Scheduled | 0 | 0 | [] | [] | B | False | not a completed final with both scores |
| NCAAF | 401874418 | 2026-12-26T19:00Z | James Madison Dukes | Pittsburgh Panthers | In Progress | 21 | 10 | [7, 14, 0] | [0, 10, 0] | B | False | not a completed final with both scores |
| NCAAF | 401874419 | 2026-12-26T20:30Z | Illinois Fighting Illini | North Carolina Tar Heels | In Progress | 7 | 7 | [7, 0] | [7, 0] | B | False | not a completed final with both scores |
| NCAAF | 401874417 | 2026-12-26T17:00Z | Virginia Cavaliers | Northwestern Wildcats | Final | 14 | 20 | [0, 7, 0, 7] | [0, 7, 3, 10] | B | False | Tier-B source; an official league final is required |
| NCAAF | 401874420 | 2026-12-26T22:30Z | Marshall Thundering Herd | Central Michigan Chippewas | Scheduled | 0 | 0 | [] | [] | B | False | not a completed final with both scores |
| NCAAF | 401874422 | 2026-12-27T00:30Z | Minnesota Golden Gophers | UCF Knights | Scheduled | 0 | 0 | [] | [] | B | False | not a completed final with both scores |

## Coverage summary

| League | Games | Final candidates | Period-consistent finals | Verified finals | Tier-B/synthetic rows |
|---|---|---|---|---|---|
| NFL | 2 | 0 | 0 | 0 | 2 |
| NCAAF | 5 | 1 | 1 | 0 | 5 |
| NCAAMB | 0 | 0 | 0 | 0 | 0 |
| NCAWB | 0 | 0 | 0 | 0 | 0 |

## Errors and Flagged for Review

| League | Type | HTTP | Sanitized message |
|---|---|---|---|

- ESPN/Tier-B data is useful for research but does not satisfy the canonical official-provenance hard gate.
- Retrieval time is not a substitute for a trusted server timestamp; freshness remains false when that timestamp is absent.
- No final is settlement-ready unless an official league source, provenance, and period consistency all pass.
- This pack does not collect player props, injury PDFs, arena coordinates, Kalshi prices, or portfolio performance; those remain separate owned tasks.
- See the sibling JSON snapshot and manifest for payload hashes and reproducibility metadata.
