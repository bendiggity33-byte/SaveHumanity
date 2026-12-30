# 8-sport expansion — coverage + trades<->positions audit (__sh8cb7fc82)

- DB: `data/savehumanity.db` opened **mode=ro**; sha256 before `5a3c953f5c8084dd14519bcf07156c316737f21450b98b0d357da2c8a0a23358` after `5a3c953f5c8084dd14519bcf07156c316737f21450b98b0d357da2c8a0a23358` (UNCHANGED).
- No orders placed/cancelled/hedged by this audit (`orders_emitted=0`, `hedge_orders_emitted=0`). Research-only: no sport below is emitting.

## Measured coverage (tracked DB, this audit)

| Sport | Markets | Full-game | Resolutions | Games | Team stats | Signals (BET) | Trades | Price ticks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NHL | 3,581 | 44 | 35 | 0 | 0 | 0 (0) | 0 | 371 |
| Soccer | 2,460 | 126 | 0 | 0 | 0 | 0 (0) | 0 | 1,570 |
| Tennis | 218 | 218 | 0 | 0 | 0 | 0 (0) | 0 | 151 |
| Golf | 1 | 1 | 0 | 0 | 0 | 0 (0) | 0 | 2 |
| MMA | 0 | 0 | 0 | 0 | 0 | 0 (0) | 0 | 0 |
| Cricket | 70 | 70 | 0 | 0 | 0 | 0 (0) | 0 | 36 |
| Boxing | 8 | 8 | 0 | 0 | 0 | 0 (0) | 0 | 0 |
| Rugby | 4 | 4 | 0 | 0 | 0 | 0 (0) | 0 | 2 |

## Trades <-> positions correlation audit

- trades=32 open=27 exchange_correlation=UNVERIFIED_NO_EXCHANGE_SNAPSHOT (run the GET-only snapshot in Actions; sandbox holds no keys by design)
- finding counts: {'REJECT_LINKED': 12, 'SIDE_FLIP_VS_SIGNAL': 7, 'SAME_DIRECTION': 4, 'DUPLICATE_EXACT': 2, 'OPPOSING_EXACT': 2}

| Trade | Ticker | Side | Status | Signal | Findings |
|---:|---|---|---|---:|---|
| 18 | KXNBAGAME-26DEC29MIADAL-DAL | no | resting | 213 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 20 | KXNBAGAME-27JAN03MEMORL-MEM | no | resting | 297 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 21 | KXNBAGAME-26DEC31ORLIND-IND | no | closed | 279 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 22 | KXNBAGAME-26DEC31ORLIND-ORL | yes | executed | 278 | REJECT_LINKED |
| 23 | KXNBAGAME-26DEC31MIAOKC-MIA | no | resting | 273 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 24 | KXNBAGAME-26DEC28MINDEN-DEN | yes | closed | 203 | REJECT_LINKED |
| 27 | KXNBAGAME-26DEC30PHIPHX-PHI | no | resting | 323 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 28 | KXNBAGAME-26DEC29HOULAL-HOU | yes | resting | 309 | REJECT_LINKED |
| 29 | KXNBAGAME-26DEC29LACIND-IND | yes | resting | 321 | REJECT_LINKED |
| 30 | KXNBAGAME-26DEC29LACIND-LAC | no | resting | 320 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |
| 31 | KXNBAGAME-26DEC29CHIATL-ATL | yes | resting | 311 | REJECT_LINKED |
| 32 | KXNBAGAME-26DEC29CHIATL-CHI | no | resting | 310 | REJECT_LINKED, SIDE_FLIP_VS_SIGNAL |

### Same-event open-trade conflicts (REVIEW ONLY — never auto-hedged)

| Trades | Event | Classification |
|---|---|---|
| [12, 18] | KXNBAGAME-26DEC29MIADAL | SAME_DIRECTION |
| [12, 19] | KXNBAGAME-26DEC29MIADAL | DUPLICATE_EXACT |
| [14, 29] | KXNBAGAME-26DEC29LACIND | OPPOSING_EXACT |
| [14, 30] | KXNBAGAME-26DEC29LACIND | OPPOSING_EXACT |
| [16, 22] | KXNBAGAME-26DEC31ORLIND | DUPLICATE_EXACT |
| [18, 19] | KXNBAGAME-26DEC29MIADAL | SAME_DIRECTION |
| [29, 30] | KXNBAGAME-26DEC29LACIND | SAME_DIRECTION |
| [31, 32] | KXNBAGAME-26DEC29CHIATL | SAME_DIRECTION |

## Interpretation

- `REJECT_LINKED` / `SIDE_FLIP_VS_SIGNAL` trades must never be treated as model positions: the linked signal did not authorise that ticker+side. They are flagged for owner reconciliation (issue #389) — this audit cancels and hedges nothing.
- A resting order is not a filled position. Exchange correlation needs BOTH a positions snapshot (filled) and an open-orders snapshot (resting), matched on ticker+side+quantity — ticker presence alone proves nothing.
- New-sport markets existing in the DB is NOT coverage: with zero games/team_stats/signals, no model probability exists for these sports yet. Registry + fail-closed models are the honest first step; Tier-B ingest in Actions and calibration sample sizes come next.

## What this change lands (session __sh8cb7fc82, issue #411)

- `savehumanity/sport_expansion__sh8cb7fc82.py` — research-only registry for
  the 8 sports (evidenced series only; MMA honestly empty), fail-closed
  probability models (soccer/NHL Poisson incl. draw+OT, tennis
  point→game→tiebreak→set→match, golf field softmax, MMA/boxing
  rating-logistic with draw mass, cricket Normal run-margin, rugby Normal
  3-way), payoff-set `classify_pair`/`pre_trade_check`, and the read-only
  trades↔positions auditor above. `emitting=False` everywhere.
- `settlement.py` — draw-aware moneyline: a draw no longer pays the away
  leg (or an explicit Draw leg on an away win); unknown team strings stay
  open instead of being guessed as the away club.
- `pipeline.py` — `_emit_signal` now ORs an event-level open-position
  check into the duplicate guard, so a second strategy/agent cannot open
  the opposite leg of a game already held.
- `config.py` / `collectors.py` / `estimators.py` / `kalshi_markets.py` —
  sixth-wave evidenced mappings (KXBOXING→Boxing, KXPREMMATCH→Rugby,
  KXPGATOUR→Golf, 3-leg soccer series→Soccer), exact-token heuristics,
  Tier-B ESPN segments for NHL/soccer(EPL)/tennis(ATP)/golf(PGA)/MMA(UFC)
  (VERIFY-on-Actions; boxing/rugby/cricket absent by design), NHL full-game
  + evidenced soccer series in the resolution sweep, and VERIFY-flagged
  MARGIN_SD/PYTH priors. Frozen guards pinned by tests: KXGOLD stays
  Commodities, KXQUICKSETTLE stays Other.

## Cross-agent coordination / integration recommendation (PRs #390–#410, defect #389)

Ten-plus parallel lanes claim this scope. Merge conflicts between them are
guaranteed; the integrator should pick **one lane per concern**, not merge
wholesale:

| Concern | Recommendation |
|---|---|
| Canonical mappings/prereqs (config/collectors/estimators/settlement) | Take ONE of PR #410 (#401) or this change — they overlap almost exactly; this change's settlement additionally returns `None` on an unknown club string. |
| Registry + models | Keep exactly one. PR #394's registry is only justified if its emitting SH-STRAT-007 slate is approved by the owner; otherwise a research-only registry (#390/#404 lane) plus this change's models. Do not land several registries. |
| Trades↔positions / payoff-set guard | The draw-aware lanes (#402, #406, #407, #410, this change) are the only ones that refuse YES-A≡NO-B inference on 3-leg/draw-possible events. Any guard that assumes binary complements everywhere reintroduces defect #389 for soccer/boxing/rugby. |
| Legacy cycle REJECT orders | #388 owns `cycle__sh9531e0ea.py`. This change does not touch it; its `pre_trade_check` is the drop-in pre-order guard for that lane. |
| Emitting NHL/soccer slate (PR #394 SH-STRAT-007) | Owner decision, not an integration detail: requires a frozen pre-registration and a calibration sample (below) before demo capital. Nothing here enables it. |

## Next steps per sport (in order)

1. **Exchange correlation (all sports, immediate):** run the authenticated
   GET-only snapshot in Actions (positions + open orders → JSON) and feed
   `--positions-json`/`--open-orders-json` to this CLI. Until then every
   open DB trade — especially the 12 REJECT-linked ones — is
   `UNVERIFIED_NO_EXCHANGE_SNAPSHOT`, and resting orders must not be
   mistaken for filled positions. No order is cancelled or hedged by the
   audit; reconciliation of trades 18–32 is an owner action (#389).
2. **Tier-B ingest in Actions:** NHL + soccer(EPL exemplar) standings/
   scoreboards via the new SPORT_MAP keys (VERIFY segments live; ESPN is
   Tier-B, verified=0, projections/calibration only).
3. **Calibration before any emitting pilot:** per sport/league, ≥200
   resolved full-game markets with stored model probabilities, reported
   as calibration/log-loss vs market (the ROI harness pattern), before a
   frozen pre-registration is even drafted.
4. **Soccer slate design must be 3-way** (home/draw/away legs incl. -TIE),
   priced on the executable ask per leg; golf needs full-field winner
   markets modelled as a field, never as binary complements; MMA/boxing
   need a sourced ratings feed decision (no Tier-A/B source identified —
   do not substitute news/social ratings).
