# Expanded-sports safety audit — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby

Session `arena/e5055b7d-savehumanity` (claim #395), base `568d324` (main,
collect snapshot 2026-12-30T05:28Z). Tracked DB `data/savehumanity.db`
SHA-256 `82bd6e70…c16818275` before **and** after every audit in this
session (opened `mode=ro` via `savehumanity.db.connect_readonly`).

**No orders were placed, cancelled, offset or hedged by this session.**
No API keys were read, printed or used (keys remain in Actions secrets).
Other agents' resting/executed trades were audited read-only and left
exactly as found; their disposition is a human decision under defect #389.

Reproduce:

```bash
python -m savehumanity.expanded_sports_audit__she5055b7d --db data/savehumanity.db
python -m pytest tests/test_expanded_sports_audit__she5055b7d.py -q
```

## TL;DR

1. **Coverage ≠ tradability.** On current evidence all 8 sports are
   `RESEARCH_ONLY`: zero sourced team ratings or club codes exist for any
   of them, zero full-game resolutions exist to calibrate against, and
   liquid two-sided full-game quotes are near-zero (NHL GAME 0/44 rows,
   soccer GAME 12/234, tennis matches 4/140, cricket 0/72).
2. **MMA has no market to cover** — no UFC/MMA series or title exists in
   the tracked demo DB. Any MMA registry entry beyond `NO_EVIDENCED_MARKETS`
   would be inventing tickers.
3. **12 of 32 trades do not correlate to a BET signal** (all placed by
   `SH-9531E0EA-integrated-cycle-v1` off REJECT signals; 7 side-flipped;
   10 still open). One event carries genuinely opposing exposure:
   `KXNBAGAME-26DEC29LACIND` (executed YES-LAC 1.0u vs resting YES-IND +
   NO-LAC 0.5u). No offsetting/hedging order was emitted — per owner
   directive and #389, this needs human disposition after an authenticated
   read-only fills/positions reconciliation, not an agent-auto-hedge.
4. **Five open PRs (#390–#394) already implement variants of this scope.**
   Merging more than one registry would be the main integration risk.
   Recommended order below; the only *betting* enablement (#394,
   SH-STRAT-007 NHL/soccer slate) should merge **last**, after Tier-B
   parsers/club-codes/resolutions exist — on today's DB it would emit
   almost nothing anyway, so merging it now buys untested-path risk only.

## Fresh coverage evidence (this base; differs from earlier agents' 162f06e audits)

| Sport | Markets | Full-game markets / events | Two-sided | GAME resolutions | Ratings rows | Club codes | Trades |
|---|---|---|---|---|---|---|---|
| NHL | 3,578 | 44 / 22 (`KXNHLGAME`) | **0** | **0** (35 NHL resolutions are all props) | 0 | 0 | 0 |
| Soccer | 2,368 | 234 / 79 (`*GAME`) | 12 | **0** (63 soccer resolutions are all `KXESOCCERGAME` esports) | 0 | 0 | 0 |
| Tennis | 220 | 140 / 70 | 4 | 0 | 0 | n/a (athletes) | 0 |
| Golf | 1 | 1 / 1 (`KXPGATOUR`, Masters winner) | 1 | 0 | 0 | n/a | 0 |
| MMA | **0** | 0 | 0 | 0 | 0 | 0 | 0 |
| Cricket | 72 | 72 / 36 | **0** | 0 | 0 | 0 | 0 |
| Boxing | 8 | 8 / 4 (`KXBOXING`) | **0** | 0 | 0 | 0 | 0 |
| Rugby | 4 | 4 / 2 (`KXPREMMATCH`) | **0** | 0 | 0 | 0 | 0 |

Censuses behind the table (titles verified in DB):

- **NHL** volume is props (`KXNHLGOAL` 741, `KXNHLPTS` 538, …); full-game
  `KXNHLGAME` is 44 rows/22 events, 41 with `yes_ask = 0`.
- **Soccer** GAME events: **76 are 3-leg** (home / `-TIE` "Tie is the
  result" / away) and **3 are 2-leg** — the 2-leg ones are `KXARGLNBGAME`
  Argentine *basketball* rows sitting under the Soccer category. Structure
  must be derived per event (this module's `derive_event_structure`), never
  assumed from the series name/category.
- **Tennis**: `KXITF*` 218 rows categorized on main; `KXSIXKINGSMATCH`
  2 rows (Zverev/Djokovic) still `Other`.
- **Cricket**: `KXT20MATCH` 36 + `KXODIMATCH` 22 + `KXWT20MATCH` 12
  categorized; `KXWODIMATCH` 2 rows still `Other`.
- **Golf/Boxing/Rugby**: only the handful of rows above, all `Other` on
  main (`KXPGATOUR`, `KXBOXING`, `KXPREMMATCH` titles are `"<name> wins"`).
- **MMA**: series/title search for `UFC`/`MMA`/`MIXED MARTIAL` returns
  nothing (the only `%MMA%` series hit is `KXPREMMATCH` = rugby).
- `team_stats` leagues present: NBA/NCAA/NFL only. `team_abbreviations`:
  NBA only (30). So no expanded sport can pass the slate PROVENANCE gate
  today even if its code path merged — fail-safe, but untested-live.

## Trades ↔ positions correlation (other agents' trades included)

Strict rule (`classify_trade_correlation`): a trade correlates **iff** its
signal row is `BET` on the same ticker and same side.

- 32 trades, 27 open (17 executed + 10 resting); **20 CORRELATING,
  12 NON_CORRELATING**. Every trade joins a signal + market locally and
  carries a `kalshi_order_id` — but local IDs do not prove remote fills;
  `remote_verified=False` throughout (needs #389's authenticated read).
- The 12: ids **18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32**, all
  `SH-9531E0EA-integrated-cycle-v1`, all linked to `REJECT` signals.
  Side-flipped vs their linked signal: **18, 20, 21, 23, 27, 30, 32**.
  Still open: **18, 20, 22, 23, 27, 28, 29, 30, 31, 32** (matches #389).
- Root cause (read-only inspection, fix owned by #388 — not edited here):
  `savehumanity/cycle__sh9531e0ea.py` re-evaluates stored signals with its
  own gates, hard-codes `duplicate_open_order=False` and
  `exposure_after_fraction=0.0`, places on *its own* BET verdict against a
  stored REJECT signal id, and derives the order side independently
  (hence flips). Its dedup key also omits side.
- Per-event open exposure (payoff-set algebra on the full event leg set):
  - `…26DEC29LACIND` — **OPPOSING_EXPOSURE_REVIEW_ONLY** 1.5u:
    trade 14 YES-LAC executed 1.0u (005-v2, correlating) vs trades 29
    YES-IND + 30 NO-LAC resting 0.5u (non-correlating). YES-IND and NO-LAC
    are the same IND direction; both oppose trade 14.
  - `…26DEC29MIADAL` — SAME_DIRECTION_STACK 1.0u (12 YES-MIA exec +
    19 YES-MIA resting + 18 NO-DAL resting ≡ YES-MIA).
  - `…26DEC31ORLIND` — SAME_DIRECTION_STACK 0.75u (16 + 22, both YES-ORL
    executed; 22 is REJECT-linked).
  - `…26DEC29CHIATL` — SAME_DIRECTION_STACK 0.5u (31 YES-ATL + 32 NO-CHI
    ≡ YES-ATL, both resting/non-correlating).
- **Action taken on these positions by this session: none.** No cancels,
  no offsets, no hedges. Owner path is #389: pause the legacy cycle,
  reconcile fills/positions read-only with credentials, then a human
  decides on the resting legs. This module's `can_open_exposure` blocks
  any *new* second position in an occupied event (stack or hedge alike)
  for integrators who wire it in (#377/#388 lanes).

## Review of the parallel lanes (checked 2026-12-30 before claiming #395)

| PR / claim | What it does | Assessment |
|---|---|---|
| #390 (`71904ce6`) | Research registry/models + categorization/SPORT_MAP/estimators hunks + pipeline event-dup hunk + audit report | Sound research-only shape; pipeline hunk duplicates #377's guard — integrator should take one. |
| #391 (`0a099c18`) | Research-only isolated registry/models/audit + GEO_BLOCKED additions | Sound; third competing registry. |
| #392 (`3ab8efc1`) | Research registry + cherry-picked #377 `position_guard_b682dfa8` + pipeline hunk | Most complete *research* bundle; #377 guard is binary-pair-only by design (returns no equivalence ≠2 legs) — correct fail-closed behaviour, complemented by this session's 3-way payoff algebra. |
| #393 (`df29ebb6`) | Review doc only | Superseded by the code PRs; keep as reading. |
| #394 (`ffb9decc`) | NHL/soccer **betting slate** SH-STRAT-007 (draw-aware settlement, 3-way Poisson slate, position audit) + research for other six | The only order-path enablement. Internally disciplined (new strategy id, same hard gates, event dedup, draw-aware settlement), **but premature on current evidence**: VERIFY priors, zero full-game resolutions, zero ratings/codes rows, 0 two-sided NHL GAME quotes. Its Tier-B parsers are fixture-tested only (no egress anywhere). Merge last / split: settlement fix can land independently; slate enablement after parsers + codes + first resolutions. |
| #377 (`b682dfa8`) | Binary event-direction guard + pipeline hunk | Correct scope; merge with #388. |
| #388 (`6a0f7ee3`, in-progress, branch unpushed at check time) | Cycle BET-only + honest dup check + its own registry | Owns the #389 root-cause fix in `cycle__sh9531e0ea.py`. Not duplicated here. |
| #389 (defect) | REJECT-linked open orders + LACIND opposing exposure | Owner disposition path; this audit independently reproduces its numbers on the newer DB. |

### Recommended merge order (for the integrator)

1. **Safety first:** #388 (cycle BET-only/event guard) + #377 (position
   guard) — stops new non-correlating/stacked positions. Pause the legacy
   cycle's order path until these land (#389).
2. **One research registry:** take #392 *or* #390 as canonical and retire
   the other registry modules (#391's, #394's research parts) to avoid
   five competing `SPORT_MAP`/registry truths. Land the evidenced
   categorization hunks **once** (`KXPGATOUR→Golf`, `KXBOXING→Boxing`,
   `KXPREMMATCH→Rugby`, `KXSIXKINGSMATCH→Tennis`, `KXWODIMATCH→Cricket`,
   UFC/MMA/BOXING/RUGBY/GOLF/ATP/WTA token fallbacks) — currently
   duplicated across #390/#391/#392/#394.
3. **Tier-B inputs per sport** (NHL + soccer first): live-shaped fixture
   tests for standings parsers (goals-for/against, draws column), sourced
   club-code capture, then let the expanded resolution sweep accumulate
   full-game resolutions. PROVENANCE stays official-only for orders.
4. **Only then** #394's SH-STRAT-007 slate enablement (or a fresh spec
   cloning its draw-aware settlement), gated additionally on: ≥1 sourced
   ratings row + club-code map per league, non-zero two-sided game
   liquidity, and a watched first live cycle. Confirm the DEMO geo
   posture for NHL/Soccer/Tennis/Cricket (`category_gates.GEO_BLOCKED_CATEGORIES`
   already lists NHL/Soccer/Tennis/Cricket — and legacy NBA/NFL, whose
   demo slate already trades; don't assume either way, verify).
5. **MMA:** trigger to revisit = a UFC/MMA series actually appearing in
   the demo universe. Until then `NO_EVIDENCED_MARKETS` stands.

## What this session changed

| File | Change |
|---|---|
| `savehumanity/expanded_sports_audit__she5055b7d.py` (new) | Registry + per-event structure derivation + payoff-set exposure algebra + strict correlation audit + `can_open_exposure` no-stack/no-hedge predicate + coverage audit + read-only CLI. Imports no order client; AST-tested to contain no order calls. |
| `tests/test_expanded_sports_audit__she5055b7d.py` (new) | 16 tests: binary/3-way/field payoff relations, fail-closed unknowns, correlation strictness, synthetic-DB audits, no-order AST guard, live-DB hash-stability. |
| `sh_e5055b7d/EXPANDED_SPORTS_AUDIT__she5055b7d.md` (new) | This report (isolated dir, not shared `reports/`). |
| `SESSION_LOG__she5055b7d.md` (new) | Session log. |

Explicitly **not** touched (claimed by #376/#377/#388/#394 lanes):
`config.py`, `collectors.py`, `estimators.py`, `kalshi_markets.py`,
`market_slate.py`, `pipeline.py`, `cycle__sh9531e0ea.py`, `sports_data.py`,
DB rows, `reports/`, `docs/`, workflows, registries.

## Verification performed

- New suite: 16 passed. Adjacent suites (gates, ledger, signing, pipeline,
  no-secrets, repo hygiene, market-slate signals, category expansion,
  league coverage, demo guards, order safety, slate-decided guard,
  collect-scoreboard): all passed, exit 0. `ruff check` clean on new files.
- CLI audit vs tracked DB: exit 0, SHA-256 unchanged
  (`82bd6e70…` before/after); output reproduces the tables above.
- Verified at base (pre-existing, not introduced here): none of the new
  files exist in any other lane's namespace (`e5055b7d` unique).

## Limitations / flagged for review

- **Remote positions unverified.** Local `kalshi_order_id` presence ≠
  filled position. Resting trades 18–32 may or may not be live on the demo
  exchange. Authenticated read-only reconciliation is #389 step 2; this
  sandbox has no credentials (by design — keys stay in Actions secrets).
- **Settlement rules VERIFY** for draw-sport NO sides (boxing majority
  draw, rugby draw, cricket ties in limited-overs): whether Kalshi
  settles a 2-leg "X wins" market NO on a draw. No NO-side pricing for
  those sports until the series rules text is read.
- **ESPN segments VERIFY:** no egress from this sandbox; every PR's
  NHL/soccer/tennis segment mappings are unverified against live payloads.
- Prices/counts are a 2026-12-30 snapshot; scheduled collect cycles mutate
  the tracked DB, so re-run the CLI rather than trusting this table later.
- This module is an audit/predicate layer: it does not wire itself into
  `pipeline.py`/`market_slate.py` (those hunks are #377/#388's). An
  integrator wiring `can_open_exposure` in must also keep the existing
  BET-signal correlation requirement — the predicate accepts an optional
  `signal_decision` for exactly that.
