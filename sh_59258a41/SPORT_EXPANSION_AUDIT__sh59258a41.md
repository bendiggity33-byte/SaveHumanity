# 8-sport expansion audit — session sh59258a41 (claim #398)

Owner ask: expand coverage to NHL, soccer, tennis, golf, MMA, cricket,
boxing, rugby; review the repo and make recommended changes; another agent
may have placed trades this session is unaware of; any trade must have a
correlating position; do **not** hedge positions to reduce risk.

**Policy compliance of this session:** research-only. No order placed,
cancelled, or hedged. No API keys read, printed, or used (keys live in
Actions secrets; this sandbox holds none). DB opened `mode=ro` only —
SHA-256 `82bd6e70…` byte-identical before/after every audit run.
`hedge_orders_emitted = orders_placed = orders_cancelled = 0` in every
audit summary (pinned by test).

**Coordination:** six parallel lanes claimed this scope before this
session (#376 unpushed, #385 unpushed, #386→PR #390, #387→PR #391,
#388 in-progress cycle fix, #377 guard pushed as `626438f`, plus
PR #392/#393/#394). This session therefore does **not** add a fifth
registry/model clone. Its lane is the one none of them ship on `main`
today: a **rules-aware** trades↔positions audit (payoff sets; binary
YES-A≡NO-B only for verified 2-leg events; 3-way TIE semantics; UNKNOWN
fail-closed — the #389 point-4 gap), an Other-bucket leakage detector,
and a resolved-market calibration baseline, plus the title-evidenced
config wave all lanes agree on.

Base: `main` 568d324. Module: `savehumanity/sport_expansion_audit__sh59258a41.py`
(`python -m savehumanity.sport_expansion_audit__sh59258a41 --db data/savehumanity.db`,
exit 1 iff ERROR findings exist).

---

## 1. Measured coverage (fresh audit, base 568d324)

| Sport | Markets (union) | By stored category | Resolutions | Games | Team stats | Status |
|---|---:|---:|---:|---:|---:|---|
| NHL | 3,578 | 3,578 | 35 (props only; KXNHLGAME 0) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Soccer | 2,413 | 2,368 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Tennis | 218 | 218 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Cricket | 72 | 70 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Boxing | 8 | 0 (Other) | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Rugby | 4 | 0 (Other) | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Golf | 1 | 0 (Other) | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| MMA | 0 | 0 | 0 | 0 | 0 | NO_EVIDENCED_MARKETS |

Title evidence verified row-by-row for every Other-bucket series:
`KXPGATOUR` "Masters Tournament: Brooks Koepka wins" (Golf),
`KXPREMMATCH` "Northampton Saints wins" (Rugby), `KXBOXING` "Jean Carlos
Vargas wins" (Boxing), `KXSIXKINGSMATCH` "Alexander Zverev wins"
(Tennis), `KXWODIMATCH` "Uttarakhand Women wins" (Cricket),
`KXSERIECGAME` 3-leg incl. "Tie is the result" `-TIE` (Soccer).
MMA: zero rows, zero UFC/mixed-martial-arts titles — **no series exists
to map; none invented.** Tennis series in DB are `KXITF*`
(MATCH/WMATCH/SETWINNER/DOUBLES); cricket `KXT20MATCH`/`KXODIMATCH`/
`KXWT20*`. Soccer GAME series actually present: `KXSERIECGAME` (45),
`KXBUNDESLIGAGAME` (30), `KXEFLL2GAME` (30), `KXUAEPLGAME` (21),
`KXLIGAMXGAME` (18), `KXSERIEAGAME` (15), **`KXLALIGA2GAME`** (15),
`KXSCOTTISHPREMGAME` (12). `KXEPLGAME`: 0 rows.

**Other-bucket leakage detector** (stored category ≠ `categorize_series`):
7 series / 77 rows — the six rows above plus `KXISRNLGAME` (15 rows,
already mapped on main; stored labels predate the mapping). All
reclassify on next re-ingest; the audit rewrites nothing.

**Calibration baseline:** NHL has 35 resolutions but **0 usable pairs**
(joined markets carry `yes_mid = NULL`); all other target sports have 0
resolutions — partly because the default resolution sweep
(`kalshi_markets.RESEARCH_RESOLUTION_SERIES` = legacy full-game series)
never queried the new sports. Baseline is honestly `None`, not a guessed
number. Any future per-sport model must first fix resolution ingest,
then beat this baseline once pairs exist.

## 2. Other agents' trades ↔ positions (fresh audit)

32 trades (17 executed + 10 resting + 5 closed), **0 orphans** — every
trade has a signal row, a market row, and a `kalshi_order_id`. But
correlation to a *valid* position fails for the legacy lane:

- **12 trades correlate to REJECT signals** (10 open, 2 closed), 7 of
  them side-flipped vs their signal. All from the `SH-9531E0EA`
  integrated cycle (hard-coded `duplicate_open_order=False`, no
  `decision='BET'` requirement — #377/#388/#389).
- **Opposing exposure (exactly 1 event):** `KXNBAGAME-26DEC29LACIND` —
  trade 14 YES-LAC executed (BET signal) vs trades 29 (YES-IND) and 30
  (NO-LAC ≡ IND direction, binary event) resting. Flagged
  `OPPOSING_EXPOSURE_REVIEW_ONLY`. **Nothing was hedged, cancelled, or
  offset by this session**; disposition is the owner's (cancel resting
  legs via the owner-approved path, or let the exit/settlement ladder
  resolve them — do not add offsetting orders).
- **Same-direction stacks (duplicate exposure, 6 pairs):** MIADAL
  (12/18/19 — YES-MIA + NO-DAL + YES-MIA are one bet), CHIATL (31/32),
  ORLIND (16/22), and LACIND 29/30 among themselves. These are *not*
  hedges; leg-counting audits that call every two-leg event "hedged"
  overstate the count (see §3 on PR #394's "3 hedged events").
- Exchange-side positions/fills were **not** verified: that needs one
  authenticated read-only GET cycle in Actions with secrets (#309 lane).
  Local resting ≠ exchange-open is possible; do not infer fills from
  ticker/side alone (#389).

Root-cause fix remains #388 (BET-only + event-direction guard in the
legacy cycle) and #377's guard on the canonical pipeline. Until #388
lands, the legacy cycle's scheduled path should stay paused (#389).

## 3. Comparative review of the parallel lanes (diff-inspected)

| Lane | Ships | Strengths (verified in diff) | Risks / integrator notes |
|---|---|---|---|
| #377 → PR #392 cherry-pick (`position_guard_b682dfa8.py`) | Binary-pair guard + pipeline hunk | Original reviewed guard; `>2`-ticker events block conservatively; fail-closed | `event_direction_blocked` returns False for markets with no stored event_ticker (seed flows) — relies on client_order_id check there. Binary equivalence is blocking-only; audit semantics need payoff sets (this module) |
| PR #390 (`sport_expansion.py`) | Registry/models + resolution sweep + pipeline hunk | `EXPANDED_SPORTS_RESOLUTION_SERIES` sweep (new sports had 0 resolutions partly because never queried); full audit CLI | Pipeline guard duplicates #377's — take one, not both. Registry stale in PR (integrator regen) |
| PR #391 (`sport_coverage__sh0a099c18.py`) | Research-only registry/models + geo-block | Geo-block includes Golf/Rugby/MMA/Boxing (fail-closed); caught Poisson truncation + tennis 6–6 bugs | No resolution sweep; models duplicate #390/#392 |
| PR #392 (`sport_expansion__3ab8efc1.py`) | 3-way-aware classifier, MC models + #377 cherry-pick | Cleanest dedupe intent; payoff-vector classifier | Third registry clone; docs-only evidence file in shared `docs/` |
| PR #394 (`sport_leagues.py`, SH-STRAT-007) | NHL/soccer **slate-eligible (emitting)**; draw-aware settlement; pipeline guard via `position_audit` | Single-registry design is the best long-term shape; draw-aware `_side_won`; wrong-shape slate refusals | **Hold the emitting tier.** Its table calls `KXLALIGAGAME` "DB-verified 3-leg", but this DB has `KXLALIGA2GAME` (15 rows) and zero `KXLALIGAGAME` rows — that series string is unverified (fail-soft zero-row fetch, but the claim is wrong). `KXEPLGAME` likewise 0 rows (PR marks VERIFY). ESPN soccer/NHL stat shapes unverified live. "3 hedged events" disagrees with payoff-set audit (1 opposing event; rest are same-direction stacks) |

### Recommended integrator order

1. **Land #388's cycle fix (BET-only) and keep the legacy cycle paused
   until it does** (#389) — this is the only change that stops new
   REJECT-linked trades at the source.
2. **Land one event-direction guard on the canonical pipeline** —
   PR #392's cherry-picked #377 guard (reviewed original) preferred over
   PR #390's one-line equivalent and PR #394's `position_audit` variant.
   Keep this module's payoff-set audit as the *reporting* layer (it
   classifies 3-way exposure the blocking guard deliberately refuses to
   reason about).
3. **Land the config sixth wave once** (all lanes agree; this PR carries
   it: six evidenced prefixes + whole-token heuristics, `KXGOLD`/
   `KXQUICKSETTLE` guards pinned) **with geo-block additions** for
   Golf/Rugby/Boxing/MMA so new labels stay fail-closed research-only.
4. **Take PR #390's resolution-series sweep** so soccer/tennis/cricket/
   golf/rugby/boxing resolutions start accumulating (today: 0).
5. **Take exactly one registry/model lane** (PR #391 research-only or
   PR #394's `sport_leagues.py` research tier). Do not merge all four.
6. **Hold PR #394's SH-STRAT-007 emitting tier** until one Actions
   verification cycle confirms live: `KXEPLGAME` existence, the correct
   La Liga series string (`KXLALIGA2GAME` vs `KXLALIGAGAME`), and ESPN
   `soccer/*` + `hockey/nhl` standings shapes against its parsers.
   Its draw-aware settlement fix should land with the research tier —
   it is correct-by-construction and needed before any 3-way slate.
7. Promote sports to slate one at a time, each with a sourced ratings
   feed + title/ticker linker + frozen spec (roadmap §4). No sport with
   `MARKETS_ONLY_NO_MODEL_INPUTS` status emits orders.

## 4. Per-sport enablement roadmap (what is missing, per sport)

| Sport | Evidence today | Missing before any order path |
|---|---|---|
| NHL | 3,578 mkts, 35 prop resolutions, 0 games/stats | ESPN `hockey/nhl` Tier-B ingest verified live; goal-margin prior fitted on verified finals; frozen spec. Closest to ready. |
| Soccer | 2,413 mkts (45 Serie C in Other→now mapped), 0 resolutions | Resolution sweep on; correct per-league GAME series strings verified live (La Liga discrepancy above); T20-style 3-leg slate shapes; ESPN `soccer/*` verified |
| Tennis | 218 KXITF mkts | ATP/WTA rankings + surface Elo feed; surname-code title linker (ESPN scoreboard names ≠ ticker codes) |
| Golf | 1 outright market | Field outrights only — multi-competitor pricing/settlement rules; no 2-leg slate possible |
| MMA | **none** | Wait for an evidenced series to appear in ingest; then sourced fighter ratings. Nothing to enable today |
| Cricket | 72 mkts | Per-format (T20/ODI) ratings; tie/super-over settlement rules verified from rules text; time-embedded event-ticker parser |
| Boxing | 8 mkts (4 bouts) | Sourced boxer ratings; draw-settlement rule verified |
| Rugby | 4 mkts (Premiership) | Verify ESPN rugby segment before guessing one; points-margin prior fitted |

## 5. Changes in this PR

- NEW `savehumanity/sport_expansion_audit__sh59258a41.py` — coverage +
  leakage audit, rules-aware position audit (payoff sets, UNKNOWN
  fail-closed, `hedge_orders_emitted=0`), calibration baseline, RO CLI.
- `savehumanity/config.py` — sixth-wave mappings (`KXPGATOUR→Golf`,
  `KXPREMMATCH→Rugby`, `KXBOXING→Boxing`, `KXSIXKINGSMATCH→Tennis`,
  `KXWODIMATCH→Cricket`, `KXSERIECGAME→Soccer`) + whole-token heuristics
  (UFC/MMA/BOXING/RUGBY/GOLF/PGA/ATP/WTA/NHL/SOCCER/CRICKET).
- `savehumanity/category_gates.py` — `GEO_BLOCKED_CATEGORIES` +=
  Golf/Rugby/Boxing/MMA (fail-closed for the new labels).
- NEW `tests/test_sport_expansion_audit__sh59258a41.py` (23 tests),
  NEW this report, scoped `file_registry.json` sync.

Explicitly not touched: `pipeline.py` (#377 lane), `cycle__sh9531e0ea.py`
(#388), `collectors.py`/`estimators.py`/`kalshi_markets.py`/
`market_slate.py`/`settlement.py`/`strategies.py`/`sports_data.py`
(#376/#386/#394 lanes), DB rows, README/reports/docs/workflows.

## 6. Verification performed

- 23 new tests pass (mappings incl. frozen guards, payoff sets for
  binary/3-way/unknown, synthetic LACIND/MIADAL/Serie-C shapes, orphan/
  REJECT/side-flip, calibration arithmetic + honest-None, module has no
  order path, DB bytes unchanged under RO audit).
- CLI on tracked DB: coverage table above, 18 ERROR / 9 WARN findings,
  exit 1, DB SHA-256 unchanged.
- Adjacent suites + registry-currency test: see PR body.

## 7. Limitations

- Exchange-side positions/fills not verified (needs Actions secrets;
  GET-only reconciliation is #309's lane). Local `resting` status is not
  proof of an open exchange position.
- ESPN segments for the new sports are **not** claimed verified here —
  sandbox egress cannot reach ESPN; PR #394's parsers remain VERIFY.
- Calibration baseline unavailable (0 usable pairs) — stated, not filled.
- DB counts drift between base commits (568d324 vs lanes' 162f06e:
  NHL 3,578 vs 3,465 markets); series/title evidence was re-verified on
  this base, trade findings (32 trades) are identical across bases.
