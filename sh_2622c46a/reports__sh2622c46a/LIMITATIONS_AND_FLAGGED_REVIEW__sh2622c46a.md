# LIMITATIONS & FLAGGED FOR REVIEW — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:41:47.240001+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `6e8c9d49f3d083dcdaa3e026…` | Ledger verify: `{'ok': True, 'entries': 656, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


## Connector / environment limitations (this session)

| # | Limitation | Evidence | Workaround |
| --- | --- | --- | --- |
| L1 | Sandbox egress allowlist blocks Kalshi/ESPN/NWS/NBA hosts (SSL_ERROR_SYSCALL). | curl probes 2026-12-28T00:34Z: demo-api.kalshi.co, site.api.espn.com, api.weather.gov all reset; api.github.com works. | fetch_page tool reached ESPN (JSON returned); Actions workflows run same code with open egress. Failures logged, work continued. |
| L2 | No KALSHI_KEY_ID/KALSHI_PRIVATE_KEY in sandbox env (Actions-only). | env scan: only GITHUB_TOKEN present. BUT Actions run 52196286366 (demo-auth-check, this branch) returned status=ok, demo_only=true, checked 2026-12-28T00:38:09Z; canonical cycle run 52196534527 auth step also authenticated=true at 00:41:12Z and completed a collect (markets 26,227→30,537). | RESOLVED via Actions secrets. Sandbox-local authenticated calls remain impossible; all authenticated work runs in Actions. First collect attempt (52196351240) failed unit tests on a stale file_registry after the auth bot commit — regenerated, re-dispatched, succeeded. |
| L3 | GitHub Projects v2 unavailable to this token (prior sessions). | See LIMITATIONS_AND_FLAGGED_REVIEW.md L4. | Board = Issues + PROJECT_BOARD.md; this session claimed via issue #213. |
| L4 | No verified outcomes: settlements=0, market_resolutions=0. | counts=0/0 | All ROI/skill claims restricted to closed DEMO trades (n=2) + clearly-labelled sizing MC. |
| L5 | player_game_stats empty; players/simulations/weather are SEED-sourced. | player_game_stats=0 | 9-of-10 and estimator reports label source per row; live logs are the #1 data task. |

## Flagged for review (unverified — do not cite as verified)

- Resting trades past/near game date without status sync: ['KXNBAGAME-26DEC26PHXDAL-PHX', 'KXNBAGAME-26DEC26MEMLAC-LAC', 'KXNBAGAME-26DEC26CHAATL-CHA', 'KXNBAGAME-26DEC27PHILAC-LAC', 'KXNBAGAME-26DEC27CHAMIA-CHA', 'KXNBAGAME-26DEC27MILORL-MIL', 'KXNBAGAME-26DEC27OKCHOU-OKC', 'KXNBAGAME-26DEC28CLEBOS-CLE']
- Phantom jump alerts (from $0.00): 3186 of 4246 stored moves.
- Negative seconds_to_close ticks: 24; placeholder ticks excluded: 20702.
- Kalshi demo close_time ≈ tip+2d for Dec-28 games (settlement buffer) — seconds-to-close must use exchange close consistently.
- '≥75% of 10 gates' = 8/10 effectively; confirm owner intent if a different denominator was meant.
- Normal scoring model for props ignores skew/rotation; career vs season prob differences shown side-by-side.
