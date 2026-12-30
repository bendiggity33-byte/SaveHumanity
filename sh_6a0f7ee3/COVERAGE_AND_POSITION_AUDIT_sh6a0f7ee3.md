# 8-sport coverage expansion + trade/position audit (session 6a0f7ee3)

Branch `arena/6a0f7ee3-savehumanity`, claim
[#388](https://github.com/bendiggity33-byte/SaveHumanity/issues/388).
Owner ask: expand coverage to NHL, soccer, tennis, golf, MMA, cricket, boxing,
rugby; every order must correlate to a position; never hedge to reduce risk.

**No order was placed, cancelled, hedged, or settled by this session. No DB row
was written.** Every audit below opens the tracked DB with `mode=ro` and runs
`SELECT` only.

Reproduce every number here with:

```bash
python -m savehumanity.sport_coverage__sh6a0f7ee3 --db data/savehumanity.db        # tables + findings
python -m savehumanity.sport_coverage__sh6a0f7ee3 --db data/savehumanity.db --json  # machine-readable
```

Raw output of both is kept verbatim in
`sh_6a0f7ee3/COVERAGE_AUDIT_OUTPUT_sh6a0f7ee3.md`.

## 1. What the tracked demo DB actually proves

Series counts are the honest evidence column: rows ingested before this session
still carry `category='Other'` for golf, boxing and rugby, so the
stored-category count understates what exists. A Kalshi series name that does
not exist returns zero rows, never wrong rows — so every number below was
verified against the titles of stored rows, not guessed.

| sport | status | markets (stored cat) | markets (by series) | two-sided book | resolutions | games | team_stats | signals | trades |
|---|---|---|---|---|---|---|---|---|---|
| NHL | ingest_wired | 3,465 | 2,674 | 0.1% | 35 (props only) | 0 | 0 | 0 | 0 |
| Soccer | model_ready | 2,357 | 2,142 | 2.8% | 0 | 0 | 0 | 0 | 0 |
| Tennis | model_ready | 218 | 220 | 1.8% | 0 | 0 | 0 | 0 | 0 |
| Golf | research_only | 0 | 1 | 0% | 0 | 0 | 0 | 0 | 0 |
| MMA | research_only | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 |
| Cricket | research_only | 70 | 72 | 0.0% | 0 | 0 | 0 | 0 | 0 |
| Boxing | research_only | 0 | 8 | 0% | 0 | 0 | 0 | 0 | 0 |
| Rugby | research_only | 0 | 4 | 0% | 0 | 0 | 0 | 0 | 0 |

Evidenced series per sport (titles verified in the tracked DB; the full list
lives in `SPORT_REGISTRY`):

* **NHL** — `KXNHLGAME` (2-leg "X wins" pairs, 15/15 events exactly 2 legs),
  props `KXNHLGOAL/PTS/AST/FIRSTGOAL/TEAMTOTAL/TOTAL/SPREAD`.
* **Soccer** — multi-league `*GAME` series that are **3-leg incl. TIE**
  (e.g. `KXEFLL2GAME-27JAN01ACSSHR-{ACS,SHR,TIE}`), plus totals/spreads/
  scores/BTTS.
* **Tennis** — `KXITFMATCH`, `KXITFWMATCH`, `KXSIXKINGSMATCH` (Zverev/Djokovic).
  No ATP/WTA series exists in the demo DB.
* **Golf** — `KXPGATOUR` outright field market ("Masters Tournament: Brooks
  Koepka wins").
* **MMA** — **nothing.** `KXPREMMATCH` is Premiership **Rugby**
  (Northampton/Harlequin, Gloucester/Bristol), not MMA. No ticker invented.
* **Cricket** — `KXT20MATCH`, `KXODIMATCH`, `KXWODIMATCH`.
* **Boxing** — `KXBOXING` (2-leg pairs).
* **Rugby** — `KXPREMMATCH` (2-leg pairs).

## 2. Decisions and why

### 2.1 Structure decides the model — the margin model does not transfer

| structure | sports | model (pure function, in `sport_coverage__sh6a0f7ee3.py`) |
|---|---|---|
| binary, 2 complementary legs | NHL, boxing, MMA | Normal margin in goals/points (`nhl_margin_prob`) or rating logistic (`elo_win_prob`) |
| binary, player not team | tennis | `elo_win_prob` |
| 3-way with draw | soccer, rugby | independent Poisson (`soccer_poisson`), Normal margin + draw band (`rugby_margin_3way`) |
| multi-competitor outright | golf | field softmax (`field_softmax`) |
| format-dependent | cricket | crude run-margin prior (`cricket_margin_prob`), explicitly VERIFY |

Soccer GAME markets are three-leg in the tracked DB. The binary slate requires
exactly two legs, so **soccer was deliberately NOT added to
`market_slate.GAME_SERIES_LEAGUE`** — that is the most important *non-change*
in this session, and a test pins it. Same for golf (field), cricket and rugby
(draws).

Every model returns `None` on missing/invalid inputs rather than inventing a
number, so a caller that forgets to validate still fails closed.

### 2.2 Onboarding phase per sport (nothing is order-enabled)

`SPORT_REGISTRY` carries a `status` and a `betting_gate` per sport. All eight
are `research_only`, `ingest_wired` or `model_ready`; **none is `live`**, and a
test asserts every gate names a frozen strategy spec. The emitting universes
(SH-STRAT-001/005) cover only NBA/NFL/NCAA, so betting a new sport today would
break the pre-registration freeze. First sport to go live should be **NHL**
(binary two-leg structure, ingest wired), and only after a frozen `SH-STRAT-007`
spec exists and the priors are re-fitted from verified finals.

### 2.3 Book liquidity, not series count, is the real gate

Even the NHL, the most promising new sport by structure, is effectively
one-sided in the demo environment (0.1% of rows have both a bid and an ask
inside (0,1); soccer 2.8%, tennis 1.8%, cricket 0%). An ask-priced entry needs a
two-sided book to be executable, so the sequence must be
ingest -> model -> frozen spec -> *liquidity re-check*, never ingest -> order.
The existing gates (spread, OI, staleness, provenance) refuse most of these
rows anyway; that is the system working, not an obstacle to route around.

## 3. Owner directive: every trade must correlate to a position

`audit_trade_position_integrity` enforces four invariants, read-only:

1. **ORPHAN_TRADE** (ERROR) — trade with no `signals` row or no `markets` row.
2. **SIGNAL_MISMATCH** (ERROR) — the trade's signal is not `BET`, or the
   trade's `ticker`/`side` differs from the signal's. This is the
   "no trade without a correlating position" rule.
3. **HEDGE_PAIR** (ERROR) — open exposure on *both outcomes* of one event.
   In a binary two-leg pair, YES on leg A plus NO on leg B both pay if A wins:
   that is duplicate exposure, not a hedge, so it is reported as
   DUPLICATE_EXPOSURE (WARN); HEDGE_PAIR fires only when both *teams* are
   backed.
4. **STALE_OPEN_TRADE** (WARN) — `close_time` in the past but the row is
   still open.

Two corrections to the assumptions this session started with, both found by
the audit of the live DB:

* The `SH-9531E0EA` pairs are mostly same-direction duplicates as expected —
  **but event `KXNBAGAME-26DEC29LACIND` (trades 14, 29, 30) does back both
  outcomes.** A true hedge exists in the book today and must not be extended.
* Signal mismatches number **13**, not 7: the 7 REJECT-linked trades #377 found
  plus 6 more where the trade side is the flip of the signal side. Killing the
  side flip is the single biggest correctness fix available.

### 3.1 The cycle fix (a code fix, not a policy note)

`cycle__sh9531e0ea.run_cycle` previously:

* evaluated every stored signal regardless of its `decision`, so a `REJECT`
  signal could be re-evaluated into a BET and ordered;
* derived the order side from `model_prob` instead of taking the signal's side,
  so a low-probability signal could be ordered on the opposite side;
* deduplicated on `client_order_id` only — keyed per ticker and strategy id —
  so the *other leg of the same event* passed the check;
* hard-coded `exposure_after_fraction=0.0` and `duplicate_open_order=False`
  into the gate call.

Now: BET-only (non-BET signals are rejected before evaluation), side
correlation (a flip is refused and logged), event-level dedup
(`_open_event_position`, any strategy, either leg), real open-exposure
computation, and a fail-closed correlation check that the ticker has a stored
market row whose event holds at least two legs. Three tests cover the non-BET
refusal, the side-flip refusal and the second-order-on-same-event refusal.

## 4. Live audit output (read-only, tracked DB)

Verbatim: `sh_6a0f7ee3/COVERAGE_AUDIT_OUTPUT_sh6a0f7ee3.md`. Headline findings:

* **27 of 32 trades open**, all NBA `KXNBAGAME`.
* **7 STALE_OPEN_TRADE**: executed Dec 26-28, `close_time` already past, still
  `executed`. They need verified finals to settle — never a back-fill.
* **13 SIGNAL_MISMATCH**: 7 hang off REJECT signals (per #377) and 6 are
  side-flipped away from their signal.
* **1 HEDGE_PAIR**: `KXNBAGAME-26DEC29LACIND` backs both IND and LAC.
* **4 DUPLICATE_EXPOSURE**: MIADAL (3 trades on MIA, 1.00 units), LACIND
  (2 on IND), CHIATL (2 on ATL), ORLIND (2 on ORL).
* **4 BET_WITHOUT_TRADE** (INFO): a BET signal with no trade is expected on a
  geo-blocked or failed order attempt, but each should have a
  `limitations_log` entry explaining it; verify.
* **0 ORPHAN_TRADE**: every existing trade points at a stored market row, so
  "correlating position" holds at the row level today — the failures are all
  in *direction*, *decision provenance* and *event-level stacking*.

### 4.1 Dry-run validation of the fixed cycle (no client, execute=False, DB copy)

```
candidates 54 | bet_decisions 0 | orders 0 | errors []
refusals: {'not BET': 52, 'side flip': 2}
```

Run against a **copy** of the tracked DB with `client=None, execute=False`. The
unfixed cycle would have re-scored all 54 stored signals; the fixed one refuses
52 of them up front because their stored decision is not `BET`, and refuses the
remaining 2 because the order side would have flipped away from the signal's
side. Zero orders, zero errors, no writes to the real DB. This is the
mechanism that produced the 13 mismatched trades in section 4 — and it is now
closed on the placement path.

## 5. Changes in this branch

| file | change | risk |
|---|---|---|
| `savehumanity/sport_coverage__sh6a0f7ee3.py` | NEW: 8-sport registry, 6 pure models, coverage + integrity audits, read-only CLI | none when unused |
| `savehumanity/config.py` | +5 evidenced series (Golf/Rugby/Boxing/Cricket/Tennis), +4 combat/field tokens | categorization only |
| `savehumanity/collectors.py` | `SPORT_MAP["NHL"]`; goal-stat fallbacks for standings | additive key lookups |
| `savehumanity/estimators.py` | `MARGIN_SD["NHL"|"Rugby"]`, `PYTH_EXPONENT["NHL"]` (VERIFY priors) | unused until wired |
| `savehumanity/kalshi_markets.py` | `LEAGUE_PREFIXES["KXNHL"]`, `SPORTS_FULLGAME_SERIES += "KXNHLGAME"` | more ingest, no orders |
| `savehumanity/sports_data.py` | `ESPN_TIERB_LEAGUES["NHL"]` | Tier-B stays verified=0 |
| `config/hf44041e6763__universes.json` | NHL universe declared research-only | declaration only |
| `savehumanity/cycle__sh9531e0ea.py` | BET-only + side correlation + event dedup + real exposure | **strictly fewer orders** |
| `tests/test_sport_coverage__sh6a0f7ee3.py` | NEW: 15 tests | - |
| `tests/test_cycle__sh9531e0ea.py` | +3 placement-guard tests | - |
| `file_registry.json` | regenerated (repo integrity tests require it) | - |

Full suite: **1851 passed, 1 skipped, 1 xfailed**.

Explicitly not touched: frozen strategy universes, `market_slate` emitting
registry, README/reports/docs/workflows, DB rows, any secret.

## 6. Recommended next steps (in order)

1. **Settle or write off the 7 stale executed trades.** Settlement must come
   from verified finals (`settlement.settle_ready_trades`); if the finals are
   missing, record them as un-settleable in the limitations log rather than
   guessing a side.
2. **Do not extend the LACIND hedge.** New orders on that event are refused by
   the cycle guard; trades 14/29/30 need a documented disposition (settle
   normally, never add an offsetting leg).
3. **Merge one position guard, not two.** #377 (`arena/b682dfa8`, commit
   `626438f5`) implements the same YES-A≡NO-B equivalence plus a fail-closed
   `pipeline._emit_signal` hunk. This branch's guard sits in the cycle's own
   order path where the bad orders actually originated. An integration agent
   should keep #377's pipeline hunk, keep this cycle fix (it is the only fix for
   the cycle's BET-only/side-flip defects) and delete one of the two auditor
   CLIs — duplicated guards drift, which is a worse risk than either bug.
4. **NHL first, only after a re-fit.** Gather verified NHL finals, re-fit
   `MARGIN_SD["NHL"]`/`PYTH_EXPONENT["NHL"]`, then freeze `SH-STRAT-007` with
   the demo-only guarantee and re-check two-sided share before the first order.
5. **Soccer needs 3-way slate support first.** A `p_draw` path and a
   leg-count-aware integrity check are prerequisites; until then soccer stays
   `model_ready`, not wired.
6. **MMA needs an evidenced series.** Do not create a strategy for a market
   that cannot be priced; re-run the audit when MMA rows appear.
7. **Tennis/golf/boxing need a player/field rating store.** There is no
   equivalent of `team_stats` for individuals — `elo_win_prob` and
   `field_softmax` are only as good as the ratings fed to them.
8. **Coordination.** #376 owns the registry/models/config/collectors scope and
   was never pushed to origin, so this session's overlapping edits were written
   blind: the integration agent must diff the two `SPORT_REGISTRY`s and keep
   one. #385 owns the backfill. Shared outputs (`reports/`, `docs/`, `README`,
   master links) stay with the integration agent; this session touched only
   `file_registry.json`, which the repo's own integrity tests force.

## 7. Limitations of this report

* No resolved NHL/Soccer/Tennis/Cricket/Golf/Boxing/Rugby **GAME** market
  exists in the demo DB (NHL resolutions are props only: 14 FIRST-GOAL, 8
  2P-total, 5 PTS, 5 GOAL), so **none of the new models could be back-tested
  here.** The priors are literature-scale VERIFY values, not calibration
  results — treat every number from them as a hypothesis.
* Two-sided-share figures are demo-environment quotes, not live liquidity.
* The integrity audit's pair logic assumes the event's two `markets` rows are
  complementary. That holds for every GAME series inspected (KXNBAGAME 68/68
  events 2-leg, KXNHLGAME 15/15) and is reported as NONBINARY_EVENT_STACK
  (WARN) when it does not hold.
* `SPORT_REGISTRY["Soccer"]["kalshi_series"]` lists the leagues seen in the
  demo DB, not the full Kalshi soccer catalogue; `config.series_categories`
  covers more prefixes than the registry enumerates.
