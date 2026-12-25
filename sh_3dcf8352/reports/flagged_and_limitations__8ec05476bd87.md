# FLAGGED FOR REVIEW & CONNECTED-TOOL LIMITATIONS (sh_3dcf8352)

**Updated (UTC):** `2026-12-25T22:50:00Z`

## 1. Connected-Tool & Sandbox Environment Limitations

| Area | Limitation Observed | Impact | Mitigation Implemented | Manual Review Action |
|---|---|---|---|---|
| Sandbox Outbound Network | Egress restricted to GitHub, npm, and PyPI (`external-api.demo.kalshi.co` & `ak-static.cms.nba.com` unreachable via sandbox curl) | Cannot place live HTTP/WS calls directly from sandbox bash | Built full Ed25519/RSA-PSS Kalshi demo client + GitHub Actions workflows that run outside sandbox | Inspect Actions run logs after secrets are set |
| GitHub Actions Secrets API | `gh secret list` returned `HTTP 403: Resource not accessible by integration` | Cannot verify whether `KALSHI_KEY_ID` & `KALSHI_PRIVATE_KEY` exist via API | Auth-check workflow tests safely without logging secrets; returns exit 2 with clear message if absent | Confirm demo Ed25519 secrets are stored in Repo Settings → Secrets → Actions |
| GitHub Projects (Classic) | `gh issue view` emits deprecation warning for `projectCards` GraphQL field; user ProjectsV2 endpoint restricted | Classic Projects board unavailable via default `gh` CLI | Used GitHub Issues (#1–#4) as the live parallel coordination board via REST API | Optional: link Issues #1–#4 to a GitHub Projects v2 board manually |
| Parallel Agent Coordination | 3 parallel sessions (#1 `arena-d6aa0ec7`, #2 `arena-8804f45e`, #3 `arena-681a0b3d`) active simultaneously | Shared paths (`savehumanity/`, `data/`, `SUPREME_MASTER_RESEARCH_LINKS.md`) would conflict on merge | Strictly isolated this session in `sh_3dcf8352/`, `.github/workflows/sh_3dcf8352_*.yml`, and `SUPREME_MASTER_RESEARCH_LINKS_3dcf8352.md` | Designated integration agent merges & updates shared index |
| GitHub Pages Deploy Source | Repo Pages (`https://bendiggity33-byte.github.io/SaveHumanity/`) is enabled with `build_type: workflow` on `main` | Feature branch cannot overwrite production Pages while parallel agents are active | Added artifact-staging workflow (`sh_3dcf8352_run_tests_and_pages_stage.yml`) | Promote dashboard HTML to `main` after integration |

## 2. Flagged Irregularities & Unverified Items (Do Not Block Completion)

| ID | Severity | Item | Evidence / Official Source | Recommended Check |
|---|---|---|---|---|
| FLAG-001 | HIGH | **Kalshi Weather Rulebook Lag (TWC Switch):** Live API switched settlement source to The Weather Company (`weather.com/kalshi`) in Aug 2026 before PDF rulebook caught up in Oct 2026 | [TurbineFi Oct 2026 Audit](https://www.turbinefi.com/blog/how-to-trade-kalshi-weather-markets-2026) | Keep live contract rules check enabled in Gate `G10` before any weather trade |
| FLAG-002 | HIGH | **Live Kalshi Demo Trades Not Yet Executed:** Sandbox egress blocks Kalshi demo API; paper entries in ledger are clearly marked `PAPER_SIM_VERIFIED` | `sh_3dcf8352/core/kalshi_demo_client__9e0bd02262b2.py` | Run `sh_3dcf8352_kalshi_demo_readonly_auth.yml` first, then enable demo execution |
| FLAG-003 | MEDIUM | **NBA Injury PDF Search-Excerpt Truncation:** Players `Draymond Green`, `De'Anthony Melton`, `Thomas Sorber` appear in Dec 24 8PM excerpt but not in Dec 25 8AM search excerpt | [Dec 24 8PM PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-24_08_00PM.pdf) vs [Dec 25 8AM PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_08_00AM.pdf) | Full binary PDF parsing runs in GitHub Actions workflow |
| FLAG-004 | MEDIUM | **2026-27 NBA Team Stats Partial-Source Snapshot:** `PHI`, `OKC`, `DEN`, `GSW` ratings supplemented via FOX Sports / BBRef summary while `SAS`, `NYK`, `BOS`, `MIA`, `LAL`, `MIN` came directly from BBRef ratings page | [Basketball-Reference 2026-27](https://www.basketball-reference.com/leagues/NBA_2027_ratings.html) | Re-pull all 30 teams from NBA.com Traditional, Opponent & Advanced in Actions |
| FLAG-005 | LOW | **Mid-Season `PHI@LAL` Market Discrepancy Between Outlets:** Complex (Dec 24) showed `LAL -3.5` pre-scratch while FOX Sports (Dec 25 11AM ET) showed `PHI -1.5` post-Luka-Out scratch | [FOX Sports Dec 25](https://www.foxsports.com/stories/nba/2026-nba-christmas-day-odds-spreads-lines-what-know-all-5-games) | Logged as verified sharp jump `JUMP-20261225-NBA-PHILAL` (`-23c` implied) |
| FLAG-006 | LOW | **NCAA MBB / WBB Dec 25 Thin Slate:** Holiday break minimizes verified lines today; schema and workflow support are live and waiting for Dec 26–Jan conference slates | [NCAA.com Bowl Schedule](https://www.ncaa.com/news/football/article/2026-12-23/2026-27-college-football-bowl-game-schedule-scores-tv-channels-times) | Monitor automated rolling refresh |

