# Sport-expansion evidence + payoff-set guard — session shf5ecea1c (claim #403)

Owner ask: expand coverage to NHL, soccer, tennis, golf, MMA, cricket,
boxing, rugby; review repo and make recommended changes; another agent may
have placed trades — any trade must have a correlating position; do NOT
hedge positions to reduce risk. API keys are in Actions secrets: this
session did not read, print or use them, and placed/cancelled **no orders**
(companion audit output: `orders_placed=0, orders_cancelled=0,
hedge_orders_emitted=0`; tracked DB SHA-256 identical before/after every
audit run, `82bd6e70…8275`).

## Coordination (read this first)

At claim time six sessions held this same owner ask (#376, #377, #385,
#386, #387, #388) with PRs #390–#394 open. All five PRs edit the same
`config.py` / `collectors.py` / `estimators.py` hunks. This session
therefore touched **none** of `config.py, collectors.py, estimators.py,
pipeline.py, cycle__sh9531e0ea.py, market_slate.py, kalshi_markets.py,
sports_data.py, category_gates.py` (all claimed), no shared
reports/registry/master-links, and no DB rows. Deliverables are two new
isolated modules + tests + this report, mergeable in any order relative
to #390–#394:

| File | What |
|---|---|
| `savehumanity/event_direction_guard__shf5ecea1c.py` | Payoff-set direction algebra + `placement_decision` + trade↔signal correlation + read-only audit CLI |
| `savehumanity/sport_evidence__shf5ecea1c.py` | Current-DB evidence audit for the 8 sports (counts computed live, nothing hardcoded) |
| `tests/test_event_direction_guard__shf5ecea1c.py` (13) | Binary/3-way/field payoff semantics, LACIND-shaped seed, ro-hash invariant |
| `tests/test_sport_evidence__shf5ecea1c.py` (3) | Statuses/structures on seeded DB, config traps pinned |

Reproduce:

```bash
python3 -m savehumanity.sport_evidence__shf5ecea1c --db data/savehumanity.db
python3 -m savehumanity.event_direction_guard__shf5ecea1c --db data/savehumanity.db --strict   # exit 1 today: anomalies below
python3 -m pytest tests/test_event_direction_guard__shf5ecea1c.py tests/test_sport_evidence__shf5ecea1c.py -q
```

## 1. What coverage actually exists today (tracked DB @ 568d324)

Game/match series only (props excluded). `resolutions / signals / trades /
games_rows` are **zero for every target sport** — today "coverage" is
stored market rows, with no model inputs, signals, settlements or sourced
results behind any of the eight. That is the honest baseline any expansion
PR must move, and why resolution backfill (#385 lane) precedes any ROI claim.

| Sport | Status | Markets/Events | Structure as stored | Stored correctly? |
|---|---|---|---|---|
| NHL | EVIDENCED | 44 / 22 (`KXNHLGAME`) | binary pair, 2 legs ×22 | yes (`NHL`) |
| Soccer | EVIDENCED | 276 / 92 (17 `*_GAME` series) | **3-way incl. `-TIE` leg, every series** | mostly; `KXSERIECGAME` (45) + `KXISRNLGAME` (15) stored `Other` |
| Tennis | EVIDENCED | 140 / 70 (`KXITFMATCH/W`, `KXSIXKINGSMATCH`) | binary pair | Six Kings stored `Other` |
| Golf | **PARTIAL** | 1 / 1 (`KXPGATOUR-MAST27-BKOE`) | **single stored leg of a field outright** | stored `Other` |
| MMA | **NO_EVIDENCED_MARKETS** | 0 / 0 | — (`KXUFC`/`KXMMA`: zero rows) | — |
| Cricket | EVIDENCED | 72 / 36 (`KXT20/ODI/WT20/WODI MATCH`) | binary pair as listed (tie/no-result per venue rules) | WODI stored `Other` |
| Boxing | EVIDENCED | 8 / 4 (`KXBOXING`) | binary pair as listed (ruled draw settles NO) | stored `Other` |
| Rugby | EVIDENCED | 4 / 2 (`KXPREMMATCH`, titles verified: Northampton/Harlequins, Gloucester/Bristol) | binary pair as listed | stored `Other` |

Soccer specifics an integrator must not miss:

- **`KXEPLGAME` does not exist in the DB (0 rows)** — Premier League rows
  are props (`KXEPLGOAL/TOTAL/SPREAD…`). Any slate fetch of `KXEPLGAME`
  (PR #394 lists it VERIFY/pattern-evidenced) will log a miss until Kalshi
  lists it; do not read a miss as "no EPL markets".
- Every evidenced real soccer `*_GAME` series is uniformly 3-leg with a
  `-TIE` leg titled "Tie is the result" (Bundesliga 30/10, Serie A 15/5,
  Serie C 45/15, La Liga 12/4, EFL L1+L2, UAEPL, Liga MX, SaudiPL, …).
  A binary moneyline model/guard applied to these tickers is simply wrong.
- Unverified `-TIE`-carrying candidates (`KXCOPADOBRASILGAME`,
  `KXMYSLGAME`, `KXHKPLGAME`, `KXINDSLGAME`, `KXTACAPORTGAME`) were
  **excluded** from the overlay: titles not verified by this session.

Config-prefix table for the integrator's sixth wave (evidenced, still
`Other` today): `KXPGATOUR→Golf`, `KXPREMMATCH→Rugby`, `KXBOXING→Boxing`,
`KXWODIMATCH→Cricket`, `KXSIXKINGSMATCH→Tennis`, `KXSERIECGAME→Soccer`
(`KXISRNLGAME→Soccer` already in config wave 5; stored rows self-heal on
re-ingest). Traps pinned by test: `KXGOLD` stays Commodities (longest-
prefix), `KXQUICKSETTLE` stays Other (frozen), and no bare `GOLF` token
heuristic — ingest tickers carry `KXPGATOUR-…`, no GOLF token exists.

## 2. Trades ↔ positions: another agent's trades ARE in the book (issue #389 confirmed, sharpened)

Read-only audit of the 32 tracked trades (`event_direction_guard…`):

- **10 open trades are REJECT-linked** (ids 18, 20, 22, 23, 27, 28, 29, 30,
  31, 32 — all `SH-9531E0EA-integrated-cycle-v1`); **6 also flip side**
  vs their linked signal. Zero orphans: every trade has a signal row, which
  is precisely why "has a signal" is not correlation — the signal says REJECT.
- **4 events carry multiple open legs** — more than #389's LACIND:
  - `…26DEC29LACIND` (14 executed YES-LAC BET + 29 resting YES-IND + 30 resting
    NO-LAC; both resting legs REJECT-linked): pairs = 2× DISJOINT_OPPOSING vs
    trade 14, 1× IDENTICAL (29≡30, both IND). → `OPPOSING_EXPOSURE_REVIEW_ONLY`.
    Resting ≠ filled: not proof of an exchange hedge; remote order/fill state
    is unverified (no credentials in any sandbox session — owner/Actions only).
  - `…26DEC29MIADAL` (12 executed YES-MIA + 18 resting NO-DAL + 19 resting
    YES-MIA): all 3 pairs IDENTICAL_DIRECTION (stacked MIA ×3 across two
    strategies, incl. two trades on the *same* BET signal 212).
  - `…26DEC31ORLIND` (16 executed YES-ORL BET-slate + 22 **executed**
    YES-ORL REJECT-linked): IDENTICAL stacking, both executed-like.
  - `…26DEC29CHIATL` (31 YES-ATL + 32 NO-CHI, both resting REJECT-linked):
    IDENTICAL_DIRECTION (both ATL) via two tickers.
- Root cause in `cycle__sh9531e0ea.py` (fix owned by #388 — cited, not
  edited here): candidates are re-evaluated fresh (line 450 `ORDER BY s.id
  DESC`, dedup per *ticker* only at 451–456 — not per event), the gate call
  hardcodes `duplicate_open_order=False` (line 470) and
  `event_integrity=(True, "stored two-leg market row")` (line 471), the
  placed side is derived from `model_prob ≥ 0.5` rather than the stored
  signal's side, and the only duplicate check is `client_order_id` keyed by
  ticker (line 473) — so YES-A/NO-B, a second strategy, or a re-evaluated
  REJECT→BET all slip through. The canonical pipeline has the same
  ticker-only dup shape (`pipeline.py` `_emit_signal`, ~line 702:
  `client_order_id(strategy, ticker|game|side)`) — market_slate's
  `_open_position_in_event` (line 348) is the only event-level check today.

**No hedge was placed by this session and none is recommended.** Opposing/
stacked legs above are flagged `REVIEW_ONLY` for the owner/integrator to
reconcile against authenticated read-only positions/fills (#389 step 2);
auto-cancelling another agent's resting orders from a sandbox is out of
scope and out of policy.

## 3. The guard: payoff sets, fail-closed

`payoff_outcomes(ticker, side, complete_stored_legs)` →
YES pays `{leg}`, NO pays `{all other outcomes}`; pairs classify as
IDENTICAL / DISJOINT_OPPOSING / OVERLAPPING / UNKNOWN. Consequences the
binary helpers in #377/PRs get wrong on expansion sports:

- Soccer 3-way: YES-A vs NO-B = **OVERLAPPING** (`{A}` vs `{A,TIE}`), not
  identical — binary logic would call it a duplicate and, worse, treating
  NO-B as "the A position" misstates exposure by the draw outcome.
- Golf: one stored leg ⇒ space `SINGLE_LEG_UNKNOWN` ⇒ payoff `None` ⇒
  every same-event placement BLOCKs fail-closed. A field can never be
  binary-guarded from a truncated leg set.
- `placement_decision`: ALLOW ⇔ no open leg in the event; any same-event
  open leg BLOCKs (duplicate / opposing / overlapping / unknown), and
  missing/incomplete legs BLOCK with `BLOCK_UNKNOWN_EVENT_STRUCTURE…`.
  Event completeness is evidence-based: an event whose stored leg count
  deviates from its series' modal count is treated incomplete. It never
  emits or suggests an offsetting order.
- `signal_correlation`: clean ⇔ exact BET signal + same ticker + same side.

Suggested wiring (integrator, one line each): pipeline `_emit_signal` and
legacy cycle (post-#388-fix) call `placement_decision(candidate, open_trades,
legs_by_event)` before `place_order`; keep market_slate's existing
event check (it is already event-level and strategy-agnostic).

## 4. Ranked recommendations

1. **(Owner/integrator, via #388/#389 — highest risk) Pause & fix the
   legacy cycle order path** per §2 lines: require the *stored* signal to
   be BET with matching ticker+side (drop fresh re-evaluation as the
   placement authority), pass real `duplicate_open_order` from an
   event-level check (this guard or `_open_position_in_event`), stop
   hardcoding `event_integrity`, dedup per event not per ticker. Then run
   authenticated read-only fills/positions/orders reconciliation for trades
   18–32 before re-enabling. Do not cancel/offset from sandbox sessions.
2. **Pick ONE expansion PR as canonical; do not merge all five.** On
   reading, PR #394 (`ffb9decc`: single league registry deriving the five
   scattered dicts, soccer 3-way Poisson slate for evidenced leagues,
   research-tier honesty for tennis/MMA/boxing/golf/rugby/cricket,
   SH-STRAT-007 prereg) is the most complete base; fold #377's pipeline
   guard in via PR #392's cherry-pick, and this session's payoff guard
   *over* any binary-equivalence helper for soccer/field events (binary
   helpers remain correct for the legacy five + NHL/cricket/boxing pairs
   as listed). The other four PRs' config/collectors/estimators hunks are
   near-duplicates — merging them guarantees conflicts for no gain.
3. **Config sixth wave** (prefix table §1) with the two pinned traps;
   accept that stored rows self-heal only on re-ingest.
4. **MMA stays research-blocked**: zero evidenced series. Registering
   tokens (`KXUFC/KXMMA`) in PR #394 is fine; claiming MMA coverage or
   fetching guessed series is not. Same discipline for `KXEPLGAME`.
5. **Golf**: fix the outright ingest (full field legs) before any model;
   until then `PARTIAL_SINGLE_LEG_AS_STORED` — field-softmax research only.
6. **Settlement evidence before signals**: all 8 sports have 0 resolutions
   for game/match series (NHL *props* have 35 — not game outcomes).
   #385's bounded backfill + verified finals are prerequisites for any
   gated signal, let alone promotion. Tier-B ESPN rows must stay
   `verified=0` (never pass PROVENANCE) per existing policy.

## 5. Verification performed

- 16 new tests pass; adjacent `test_gates/test_signing/test_ledger` pass.
- Both CLIs run against tracked DB read-only; DB hash unchanged.
- Coverage audit reproduces §1/§2 numbers exactly (rerun commands above;
  `--strict` guard exits 1 by design while §2 anomalies stand).
- No network calls, no credential/env reads, no order-path symbols in new
  modules (asserted in test); no tracked file modified outside the four
  new files + this report.
