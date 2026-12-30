# 8-sport coverage expansion — canonical prerequisites + trades↔positions audit

Session **arena/473b08cd-savehumanity**, claim **#401**, base `568d324` (2026-12-30).
Owner asks: expand coverage to NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby;
other agents may have placed trades unknown to this session; every trade must have a
correlating position; do **not** hedge positions to reduce risk.

**Research-only guarantees for this session:** no order placed, cancelled, offset, or
hedged; no DB row written (tracked DB opened `mode=ro` only, SHA-256
`82bd6e7099ef21e066d29b6de9823f66f6869a71b9b0afe1944b433c16818275` before **and** after);
no credential read, printed, or used (keys remain in GitHub Actions secrets; the sandbox
has none); `ALLOW_REAL_MONEY` untouched; no new sport routed onto any order path.

## Coordination — why this is not a sixth registry copy

Six parallel lanes claimed this scope before/with this session (checked the issue/PR
board first, per `AGENT_COORDINATION.md`):

| Lane | Claim / PR | State at audit time |
|---|---|---|
| arena/688f5eaf | #376 | branch never pushed (workspace-only) |
| arena/b682dfa8 | #377 (position guard) | pushed, unmerged; cherry-picked into draft #392 |
| arena/71904ce6 | #386 / PR #390 | research-only registry `sport_expansion.py` |
| arena/0a099c18 | #387 / PR #391 | research-only suffixed registry |
| arena/6a0f7ee3 | #388 (in-progress) | owns `cycle__sh9531e0ea.py` BET-only fix — **not touched here** |
| arena/3ab8efc1 | draft PR #392 | suffixed registry + #377 guard cherry-pick |
| arena/df29ebb6 | PR #393 | review-only report |
| arena/ffb9decc | PR #394 | single-registry design **with emitting** NHL/soccer slate (SH-STRAT-007) |

Adding a fifth registry/models module would make integration worse. This session therefore
lands only the **canonical prerequisites on main that every lane needs** (and that were
missing/wrong on main), plus a draw-aware audit module, and records the integration
recommendation below. Integrator: pick **one** registry/models lane; do not merge all.

## Measured coverage (tracked DB, `mode=ro`, 2026-12-30)

Counts below are re-categorized from stored `series_ticker` values with the updated
`categorize_series`; titles were spot-verified per series.

| Sport | Markets in DB | Evidence | Resolutions | games / team_stats / signals / trades |
|---|---:|---|---:|---:|
| NHL | 3,578 (`KXNHL*`) | `KXNHLGAME` 44 markets / 22 events, 2-leg "<Team> wins" | 0 for `KXNHLGAME`; 35 across `KXNHL*` props | 0 / 0 / 0 / 0 |
| Soccer | 2,460 | 3-leg `*GAME` incl. `-TIE` "Tie is the result": Serie C 45, Bundesliga 30, Serie A 15, Scottish Prem 12, La Liga 12, Malaysia 9, India SL 6, HK Prem 6, Israel NL 15 | 0 for 3-leg series | 0 / 0 / 0 / 0 |
| Tennis | 220 | `KXITF*` 218 (ITF match/set/doubles) + `KXSIXKINGSMATCH` 2 | 0 | 0 / 0 / 0 / 0 |
| Cricket | 72 | T20 36 + WT20 12 + ODI 22 + WODI 2 | 0 | 0 / 0 / 0 / 0 |
| Golf | 1 | `KXPGATOUR` — "Masters Tournament: Brooks Koepka wins" outright | 0 | 0 / 0 / 0 / 0 |
| Rugby | 4 | `KXPREMMATCH` — Premiership ("Northampton Saints wins"…) | 0 | 0 / 0 / 0 / 0 |
| Boxing | 8 | `KXBOXING` — "<fighter> wins" 2-leg bouts | 0 | 0 / 0 / 0 / 0 |
| MMA | **0** | **NO_EVIDENCE** — no `KXUFC*`/`KXMMA*` series in DB; no ticker invented | 0 | 0 / 0 / 0 / 0 |

All eight sports are therefore `MARKETS_ONLY_NO_MODEL_INPUTS`: expanding *coverage*
(markets classified, fetched, resolutions swept, ESPN segments defined, priors recorded)
is honest; *emitting* on any of them is not yet supportable — there are no verified model
inputs (Tier-B ESPN shapes are unverified from this sandbox; egress to ESPN is blocked).

## Landed on main in this PR (canonical prerequisites)

- **`savehumanity/config.py`** — sixth-wave evidenced mappings out of `Other`
  (`KXPGATOUR→Golf`, `KXPREMMATCH→Rugby`, `KXBOXING→Boxing`,
  `KXSIXKINGSMATCH→Tennis`, `KXWODIMATCH→Cricket`, `KXSERIEC/KXMYSL/KXINDSLGAME/KXHKPLGAME→Soccer`;
  94 stored-`Other` rows reclassify on next re-ingest). Exact-token heuristics for
  future series (`UFC/MMA`, `BOXING`, `RUGBY`, `GOLF/PGA`, `ATP/WTA/TENNIS`, `NHL/HOCKEY`,
  `SOCCER`, `CRICKET`). Frozen guards pinned by test: `KXGOLD→Commodities` (never Golf),
  `KXWT20→Cricket` (never WTA), `KXQUICKSETTLE→Other`, `KXLOWE→Companies`,
  `KXINDSNOWM→Weather`.
- **`savehumanity/kalshi_markets.py`** — `LEAGUE_PREFIXES` for the evidenced expanded
  series (metadata only; `KXINDSNOWM` deliberately unlabelled); `SPORTS_FULLGAME_SERIES`
  += `KXNHLGAME` + the nine evidenced soccer `*GAME` series, which also sweeps them into
  resolution ingest via `RESEARCH_RESOLUTION_SERIES`. `KXEPLGAME` deliberately **absent**
  (0 DB rows — unevidenced). This is fetch/resolution wiring only — **not** slate routing
  (`market_slate.GAME_SERIES_LEAGUE` unchanged, pinned by test).
- **`savehumanity/collectors.py`** — `SPORT_MAP` Tier-B ESPN segments for
  NHL/EPL/Bundesliga/Serie A/La Liga/MLS/ATP/WTA/PGA/UFC (VERIFY-on-Actions, fail-soft);
  boxing/rugby/cricket deliberately absent (no verified segment). Live Tier-B ingest
  (`ESPN_TIERB_LEAGUES`) deliberately **not** extended until shapes verify live.
  `parse_espn_team_lines` no longer stamps basketball shooting defaults on
  non-basketball sports.
- **`savehumanity/estimators.py`** — VERIFY-flagged priors: NHL goals (margin SD 1.9,
  Pythagorean 2.0), Soccer goals (1.6 / 1.4), Rugby Union points (11.0 / 2.5),
  Cricket by format (T20 28 runs / ODI 45). Legacy league values unchanged.
- **`savehumanity/category_gates.py`** — `Golf/MMA/Boxing/Rugby` added to
  `GEO_BLOCKED_CATEGORIES` (same documented DEMO "Sports" geo-block as NHL/Soccer):
  research-only, fail-closed.
- **`savehumanity/settlement.py`** — **draw-aware moneyline settlement (bug fixed):**
  a drawn final previously paid the AWAY leg (`home_won=False` → away YES won).
  Now: team legs pay YES only on a strict win, an explicit Draw/Tie `side_team` pays
  YES only on a draw, NO-side flips as before, decisive US-league results unchanged.
- **`savehumanity/pipeline.py`** — one hunk in `_emit_signal`: the duplicate check now
  ORs the event-level open-position check (`market_slate._open_position_in_event`,
  event_ticker looked up from `markets`) into `duplicate_open_order`. Previously the main
  path checked only `client_order_id` (strategy-keyed), so a second position — stacked
  or opposite/hedging — in an occupied event could be placed. Now: **one correlating
  position per event** on the canonical path. (Integrator: if #377's guard lands instead,
  drop this hunk — see recommendation 2.)
- **NEW `savehumanity/trade_position_audit__sh473b08cd.py`** — read-only, draw-aware
  trades↔signals/positions auditor (CLI: `python -m
  savehumanity.trade_position_audit__sh473b08cd data/savehumanity.db`).
  Binary `YES-A ≡ NO-B` equivalence is claimed **only** for exactly-2-ticker events;
  3-leg `-TIE` soccer events get **no inferred equivalence** (issue #389 point 4).
  `hedge_orders_emitted`/`orders_emitted` are always 0.

## Fresh trades↔positions audit (other agents' trades, 2026-12-30)

32 trades (27 open: 17 executed + 10 resting; 5 closed). **0 orphans** (every trade has a
signal + market row + `kalshi_order_id`), **0 unconfirmed** exchange orders. Findings:

- **12 `SIGNAL_MISMATCH`** — trades that do **not** correlate to a BET signal on the same
  ticker+side: **10 open (ERROR)** — ids 18, 20, 22, 23, 27, 28, 29, 30, 31, 32 (all
  `SH-9531E0EA-integrated-cycle-v1`, 7 of them side-flipped vs their linked REJECT
  signal) — plus 2 closed (WARN: 21, 24). This is the #389 defect class, reproduced
  exactly. Mechanism (read from `cycle__sh9531e0ea.py`, **not** modified here — #388's
  lane): it re-gates *stored* signals of any decision, recomputes side from
  `model_prob ≥ 0.5` instead of the linked signal's side, passes
  `duplicate_open_order=False` and a hardcoded `event_integrity=(True, …)`, then links
  the new trade to the old signal row. Its workflow runs every 15 minutes.
- **1 `SAME_TICKER_OPPOSITE_SIDE` (ERROR)** — `KXNBAGAME-26DEC29LACIND`: trade 14
  (YES-LAC, executed, 1.0u, BET signal 220) vs trades 29/30 (YES-IND + NO-LAC, resting).
  YES-LAC and NO-LAC on the *same ticker* is exact-complement exposure. Flagged
  `REVIEW_ONLY_NO_AUTOMATIC_HEDGE_OR_CANCEL` — **nothing was offset, cancelled, or hedged.**
- **3 `DUPLICATE_EXPOSURE` (WARN)** — same-direction stacking: CHIATL trades 31+32
  (both back ATL, 0.50u), MIADAL trades 12+18+19 (all back MIA, 1.00u), ORLIND trades
  16+22 (both back ORL, 0.75u).
- **INFO:** 4 BET signals have no trade (safe direction — failed/geo-blocked sends).

**Owner actions recommended (not performed here):** (1) pause the
`cycle__sh9531e0ea` scheduled workflow pending #388's BET-only fix; (2) run one
authenticated **read-only** fills/positions/orders reconciliation (Actions secrets) and
correlate order/fill IDs + net quantities — DB rows alone cannot prove exchange-side
positions for resting orders; (3) disposition trades 14/29/30 by owner decision —
never by an automated hedge.

## Integration recommendation (for the integrator)

1. **Land the canonical prerequisites first** (this PR), and dedupe the identical hunks
   in PR #390/#391/#392/#394 (`config.py`/`collectors.py`/`estimators.py`/
   `kalshi_markets.py`) — the lanes largely converge; keep one copy per file.
2. **Pick one placement guard:** #377's `position_guard_b682dfa8` (direction-precise for
   2-ticker events, conservative block otherwise) *or* this PR's pipeline event-level
   hunk (any second open position in the event blocks) *or* PR #394's `position_audit`.
   All three enforce "no second position in an occupied event"; do not merge two
   pipeline hunks. This PR's auditor is audit-only and can coexist with any of them.
3. **Pick one registry/models lane:** PR #390 (clean canonical names, research-only) or
   PR #391 (broadest model families, suffixed) for the research tier. PR #394's
   single-registry design is architecturally the cleanest and its draw-aware settlement
   agrees with this PR — but its **emitting** NHL/soccer slate (SH-STRAT-007) should be a
   separate, owner-gated follow-up *after*: ESPN NHL/soccer stat shapes verify on an
   Actions cycle, `KXEPLGAME`-class series evidence exists, #388's cycle fix lands, and
   read-only exchange reconciliation is done. Merging #394 wholesale today would put an
   order path on unverified inputs.
4. **MMA stays NO_EVIDENCE** until a series actually appears in the fetched universe;
   the token heuristic will classify it when it does.
5. Per-sport next step: NHL first (2-leg, fetch/resolutions now wired; needs Tier-B
   verification + frozen prereg), then soccer (needs a real 3-way draw model —
   Poisson/Dixon-Coles candidates exist in #391/#394), tennis/cricket (mapped; format-
   split models), rugby/boxing (evidence thin; ESPN segments unverified), golf outrights
   last (multi-competitor market — different model family entirely).

## Verification performed

- New tests: `tests/test_sport_expansion_canonical__sh473b08cd.py` (14) +
  `tests/test_trade_position_audit__sh473b08cd.py` (9) — categorization/guards, league
  prefixes, fetch-vs-slate routing, ESPN fail-soft, no-basketball-defaults, priors,
  geo-block, draw settlement (away-leg regression), pipeline event guard (blocked +
  clear control), auditor classes incl. 3-way no-equivalence and read-only enforcement.
- Adjacent suites green (canonical gaps, category expansion, kalshi markets, market
  linking, resolution ingest, settlement/strategies/weather, estimators, defects
  108/111, order safety, system, pipeline seed, market slate signals, gates) and a
  seed-mode pipeline smoke run (`signals>0, bets=0, errors=[]` — provenance still
  correctly blocks seed bets). Full suite + scoped `file_registry.json` sync: see PR.
- Read-only audit CLI run against the tracked DB (output summarized above); DB SHA-256
  identical before/after. No network in tests; ESPN/Kalshi egress is blocked in this
  sandbox (verified: ESPN fetch fails closed), so all new ESPN segments are labelled
  VERIFY-on-Actions rather than claimed verified.
