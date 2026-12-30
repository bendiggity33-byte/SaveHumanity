# 8-sport coverage review + trade/position audit (session 6a0f7ee3)

Branch `arena/6a0f7ee3-savehumanity`, claim
[#388](https://github.com/bendiggity33-byte/SaveHumanity/issues/388).
Owner ask: expand coverage to NHL, soccer, tennis, golf, MMA, cricket, boxing,
rugby; every order must correlate to a position; never hedge to reduce risk.

**No order was placed, cancelled, hedged, or settled by this session. No DB row
was written.** Every audit below opens the tracked DB with `mode=ro` and runs
`SELECT` only.

> **Reconciliation note (post-merge).** While this branch was open, main merged
> `savehumanity/sports_coverage.py` + the wiring for the same eight sports
> (session 145520e3, a7c2e08f via #408). That module is now the single source
> of truth for the registry, and this branch no longer ships a competing one —
> the earlier draft of this report described a `sport_coverage__sh6a0f7ee3`
> registry that was deleted in the merge. What remains here is the part main
> does not have: the **trade↔signal correlation audit**, the cycle's
> **placement-path guards**, and the two missing models (rugby, cricket).

Reproduce every number here with:

```bash
python -m savehumanity.position_audit__sh6a0f7ee3 --db data/savehumanity.db
```

Raw output is kept verbatim in
`sh_6a0f7ee3/COVERAGE_AUDIT_OUTPUT_sh6a0f7ee3.md` (regenerated at merge time).

## 1. Coverage: what the tracked DB actually proves

Counts are derived from the merged `sports_coverage.SPORTS_COVERAGE` series
lists against stored rows. Counting by series (not by stored `category`) is
the honest measure: rows ingested before a series was categorized still read
`category='Other'` (golf, boxing, rugby at audit time).

| sport | tier (merged registry) | structure | markets | two-sided | signals | trades |
|---|---|---|---|---|---|---|
| NHL | slate | two-leg moneyline | 2,157 | 0.1% | 0 | 0 |
| Soccer | research | 3-way incl. TIE | 556 | 10.8% | 0 | 0 |
| Tennis | research | two-leg match winner | 138 | 2.9% | 0 | 0 |
| Cricket | research | two-leg match winner | 70 | 0.0% | 0 | 0 |
| Boxing | research | two-leg head-to-head | 8 | 0.0% | 0 | 0 |
| Rugby | research | two-leg moneyline | 4 | 0.0% | 0 | 0 |
| Golf | research | outright field | 1 | 100% (n=1) | 0 | 0 |
| MMA | research | two-leg head-to-head | 0 | n/a | 0 | 0 |

What this means for "expanding coverage", in order of importance:

* **Structure, not series count, decides eligibility.** Soccer `*GAME` events
  carry a TIE leg, golf is an outright field, so neither can go through the
  two-leg slate path — they are `research` in the merged registry, correctly.
* **MMA has no evidenced series.** `KXPREMMATCH` is Premiership **Rugby**
  (Northampton/Harlequin, Gloucester/Bristol). No MMA ticker is invented here.
* **Book liquidity is the real gate.** Even NHL — the one sport the merged
  registry puts in the `slate` tier — has a two-sided book on only 0.1% of its
  stored rows, and **zero** NHL signals or trades exist. Adding a series to a
  list does not create a tradeable market; the existing gates (spread, OI,
  staleness, provenance) refuse these rows, which is the system working.
* **One genuinely missing model per sport family** was added here: rugby union
  draws (`rugby_margin_3way`) and limited-overs cricket
  (`cricket_margin_prob`). The merged wave covers soccer (Poisson), tennis/Elo,
  golf (softmax) and NHL (via `estimators.MARGIN_SD["NHL"]`).

Note for the integration agent: `market_slate.GAME_SERIES_LEAGUE` now contains
`KXNHLGAME` (from the merged wave). That means NHL **can** reach the emitting
slate path under existing strategy ids, whose frozen universes are NBA/NFL/
NCAA. This session did not change that either way — it is a pre-registration
question for the owner, not a merge-conflict decision.

## 2. Owner directive: every trade must correlate to a position

`audit_trade_position_integrity` checks each trade row against its signal and
its market (the dimension `sports_coverage.audit_open_positions` does not
cover — that one clusters open trades per event):

1. **ORPHAN_TRADE** (ERROR) — no `signals` row, or no `markets` row.
2. **SIGNAL_MISMATCH** (ERROR) — the signal is not `BET`, or the trade's
   ticker/side differs from the signal's. This is "a trade must correlate to a
   position", caught at the position's origin.
3. **HEDGE_PAIR** (ERROR) — open exposure on *both outcomes* of one event.
   YES on A plus NO on B pays on A either way: that is duplicate exposure
   (WARN), not a hedge. HEDGE_PAIR fires only when both *teams* are backed.
4. **STALE_OPEN_TRADE** (WARN) — `close_time` passed, row still open.
5. **BET_WITHOUT_TRADE** (INFO) — a BET signal with no trade: expected on a
   geo-blocked or window-refused order attempt, but each needs a
   `limitations_log` entry.

## 3. Live audit output (read-only, tracked DB)

Verbatim: `sh_6a0f7ee3/COVERAGE_AUDIT_OUTPUT_sh6a0f7ee3.md`. Headline:

* **27 of 32 trades open**, all NBA `KXNBAGAME`.
* **0 ORPHAN_TRADE** — every trade points at a stored market row, so
  "correlating position" holds at row level. The failures are in *direction*,
  *decision provenance* and *event-level stacking*.
* **13 SIGNAL_MISMATCH** — 7 hang off `REJECT` signals, 6 more are side
  flips away from their signal's side.
* **7 STALE_OPEN_TRADE** — executed Dec 26-28, `close_time` already past,
  still `executed`. They need verified finals; a back-fill is not a fix.
* **1 HEDGE_PAIR** — `KXNBAGAME-26DEC29LACIND` (trades 14, 29, 30) backs both
  outcomes. This is the only true hedge in the book; do not extend it.
* **4 DUPLICATE_EXPOSURE** — MIADAL (3 trades on MIA, 1.00 units), LACIND,
  CHIATL, ORLIND.

### 3.1 The cycle fix (the origin of those orders)

`cycle__sh9531e0ea.run_cycle` previously:

* evaluated every stored signal regardless of its `decision`, so a `REJECT`
  signal could be re-scored into a BET and ordered;
* derived the order side from `model_prob` instead of taking the signal's side,
  so a low-probability signal could be ordered on the opposite side;
* deduplicated on `client_order_id` only — keyed per ticker and strategy id —
  so the *other leg of the same event* passed the check;
* hard-coded `exposure_after_fraction=0.0` and `duplicate_open_order=False`.

Now: BET-only, side correlation (flips refused and logged), event-level dedup
(`_open_event_position`, any strategy, either leg), real open exposure
including the prospective position, and a fail-closed correlation check that
the ticker has a stored market row whose event holds at least two legs.

Dry run on a **copy** of the tracked DB (`client=None, execute=False`):
**54 candidates → 52 refused as non-BET, 2 refused as side flips, 0 orders,
0 errors.** The unfixed cycle would have re-scored all 54.

## 4. Changes in this branch (post-merge delta)

| file | change | risk |
|---|---|---|
| `savehumanity/position_audit__sh6a0f7ee3.py` | NEW: trade↔signal correlation audit, per-sport DB evidence counts (delegating to `sports_coverage`), `rugby_margin_3way`, `cricket_margin_prob`, read-only CLI | none when unused |
| `savehumanity/cycle__sh9531e0ea.py` | BET-only + side correlation + event dedup + real exposure + fail-closed counterparty check | **strictly fewer orders** |
| `savehumanity/config.py` | +`KXWODIMATCH`→Cricket, `KXSIXKINGSMATCH`→Tennis (both were `Other`) | categorization only |
| `tests/test_position_audit__sh6a0f7ee3.py` | NEW: 7 tests | - |
| `tests/test_cycle__sh9531e0ea.py` | +3 placement-guard tests | - |
| `sh_6a0f7ee3/*` | this report + raw audit output | - |
| `file_registry.json` | regenerated (repo integrity tests require it) | - |

Dropped during the merge to avoid duplication: my own 8-sport registry, the
pure models main already ships (soccer/tennis/golf/Elo), the NHL/Rugby
`MARGIN_SD` priors (main has NHL 2.9; rugby is covered by
`rugby_margin_3way`'s own SD), the `KXNHL` league prefix / `KXNHLGAME`
resolution sweep / NHL Tier-B leagues (all merged from main), and the
duplicate auditor CLI.

Explicitly not touched: frozen strategy universes, `market_slate` leg
registry, README/reports/docs/workflows, DB rows, any secret.

## 5. Recommended next steps (in order)

1. **Settle or write off the 7 stale executed trades** from verified finals
   (`settlement.settle_ready_trades`); if the finals are missing, record them
   as un-settleable rather than guessing a side.
2. **Do not extend the LACIND hedge.** New orders on that event are refused by
   the cycle guard and by `sports_coverage.position_block_reason`; trades
   14/29/30 need a documented disposition (settle normally, never offset).
3. **Decide the NHL pre-registration question.** `KXNHLGAME` is now in the
   slate registry while the frozen strategy universes are NBA/NFL/NCAA. Either
   freeze an NHL strategy spec before the first order, or remove the series
   from the slate list — but do not leave it half-promoted.
4. **Two guards, one owner.** `sports_coverage.position_block_reason` (main,
   in `pipeline`/`market_slate`) and `_open_event_position` (this branch, in
   the cycle) both refuse an event with an open position. They agree today;
   the integration agent should fold the cycle's call into
   `position_block_reason` and delete the local copy, or document why both
   exist. Duplicated guards drift.
5. **NHL model re-fit before any signal.** No NHL finals are stored, so
   `MARGIN_SD["NHL"]` is a VERIFY prior. Collect verified finals, re-fit, then
   promote.
6. **Soccer needs 3-way support** (`p_draw` path + leg-count-aware integrity)
   before any soccer model is used.
7. **Tennis/golf/boxing/MMA need a player/field rating store.** There is no
   equivalent of `team_stats` for individuals; Elo and softmax are only as good
   as the ratings fed to them.
8. **MMA needs an evidenced series** before it gets a strategy. Re-run this
   audit when MMA rows appear.

## 6. Limitations of this report

* No resolved NHL/Soccer/Tennis/Cricket/Golf/Boxing/Rugby **GAME** market
  exists in the demo DB (NHL resolutions are props only), so the rugby and
  cricket priors here are **untested hypotheses**, not calibration results.
* Two-sided-share figures are demo-environment quotes, not live liquidity.
* The pair logic assumes an event's two `markets` rows are complementary. That
  holds for every GAME series inspected (KXNBAGAME 68/68 events 2-leg,
  KXNHLGAME 15/15) and is reported as NONBINARY_EVENT_STACK (WARN) otherwise.
* Counts here come from the merged registry's series lists, so they are
  narrower than `config.series_categories` (which knows more soccer/cricket
  prefixes). A series absent from both a registry list and the category map
  would be invisible to every count in this report.
