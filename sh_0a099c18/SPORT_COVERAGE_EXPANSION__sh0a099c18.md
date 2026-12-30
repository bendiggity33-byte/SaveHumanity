# Eight-sport coverage expansion — session sh0a099c18 (claim #387)

Date: 2026-12-30. Base: `main` @ `162f06e`. Branch: `arena/0a099c18-savehumanity`.
Tracked DB read-only throughout: `data/savehumanity.db` sha256
`5cb195bedf6365b32fed6e44e2e33ea9f8848f56c6cc06cc5b62885207b492eb` before **and**
after every audit in this session (verified by `sha256sum` diff).

**No orders were placed, cancelled, or hedged. No trade, signal, or DB row was
touched. No API key was read** (keys live in GitHub Actions secrets; this
sandbox has no access to them and needed none).

## Coordination (checked before editing, per AGENT_COORDINATION.md)

- **#376** (arena/688f5eaf) claimed this exact scope, status `needs-review`,
  but its branch is **absent from origin** and code search for
  `sport_coverage` returns nothing: the implementation described in its
  comments never pushed and is not on `main`. This session implements the
  scope in suffix-isolated files (`sport_coverage__sh0a099c18.py`) so a late
  688f5eaf push cannot filename-collide.
- **#377** (arena/b682dfa8, branch pushed @ `626438f`, unmerged) owns the
  `pipeline.py` event-direction wiring and `position_guard_b682dfa8.py`.
  This session does **not** touch `pipeline.py`, `market_slate.py`, or
  `cycle__sh9531e0ea.py`. The standalone `classify_candidate` here is
  read-only and unwired; the integration owner should pick one guard.
- Corrections to #376/#377 evidence notes from the current DB: **boxing does
  have evidence** (`KXBOXING`, 8 markets — #376 said 0, pre-dating later
  ingest cycles); trade count is now **32** (#377 audited 27); and one event
  (below) now carries genuinely opposing exposure.

## Measured coverage (tracked DB, `mode=ro`, 2026-12-30)

| Sport | Markets (stored cat. / evidenced prefix / union) | Resolutions | Games | Team stats | Signals/trades on them | Readiness |
|---|---|---|---|---|---|---|
| NHL | 3,465 / 3,465 / 3,465 | 35 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Soccer | 2,357 / 1,897 / 2,357 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Tennis | 218 / 220 / 220 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Cricket | 70 / 72 / 72 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Golf | 0 / 1 (`KXPGATOUR`) / 1 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Rugby | 0 / 4 (`KXPREMMATCH`) / 4 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| Boxing | 0 / 8 (`KXBOXING`) / 8 | 0 | 0 | 0 | 0 / 0 | `MARKETS_ONLY_NO_MODEL_INPUTS` |
| MMA | 0 / 0 / 0 | 0 | 0 | 0 | 0 / 0 | `NO_EVIDENCED_MARKETS` |

Honest reading: **ingest/label coverage exists; model-input coverage does
not.** No target sport has a single `games` or `team_stats` row, so every
model below returns its probability only when a caller supplies real inputs
— nothing here promotes any sport to an emitting strategy, and all eight
categories are geo-block fail-closed / research-only (`category_gates`).

## What changed

New: `savehumanity/sport_coverage__sh0a099c18.py` (registry + pure models +
read-only audits + CLI), `tests/test_sport_coverage__sh0a099c18.py` (40 tests),
this report. Append-only canonical hunks (integration-flagged):

- `config.py` — sixth categorization wave, every title DB-verified:
  `KXPGATOUR→Golf`, `KXPREMMATCH→Rugby`, `KXBOXING→Boxing`,
  `KXSIXKINGSMATCH→Tennis`, `KXWODIMATCH→Cricket`; exact-token fallbacks
  `UFC/MMA→MMA`, `BOXING→Boxing`, `RUGBY→Rugby`, `GOLF/PGA→Golf`,
  `ATP/WTA→Tennis`, `NHL→NHL`. Frozen guards pinned by test
  (`KXGOLD→Commodities`, `KXWT20MATCH→Cricket`, `KXLOW*` weather/`KXLOWE`
  companies, `KXQUICKSETTLE→Other`). Stored `Other` rows heal to the new
  labels on the next ingest refresh (upserts rewrite `category`).
- `collectors.py` — `SPORT_MAP` += NHL `hockey/nhl`, EPL `soccer/eng.1`,
  MLS `soccer/usa.1`, PGA `golf/pga` (Tier-B, fail-soft provenance as
  before). Tennis/MMA/boxing/cricket/rugby segments deliberately **not**
  added: slugs unverifiable from this sandbox (ESPN egress blocked, curl
  = `000`) and not uniform league codes — recorded as `None` in the
  registry rather than invented.
- `estimators.py` — `MARGIN_SD` += NHL 2.8, Soccer 1.7, Rugby 13.5 and
  `PYTH_EXPONENT` += NHL 2.0, all marked **VERIFY** priors. Cricket SD and
  Soccer/Rugby PYTH deliberately absent (format-dependent variance; draws
  break the no-draw Pythagorean formula) — rationale inline.
- `category_gates.py` — `GEO_BLOCKED_CATEGORIES` += Golf, Rugby, MMA,
  Boxing (new labels fail closed in `mode="trade"`).

Models (pure, deterministic, `None` on missing/invalid inputs — never 0.5):
soccer independent-Poisson 3-way + totals/BTTS; NHL regulation Poisson with
OT/shootout split; tennis exact point→game→set→match DP hierarchy
(best-of-3/5); golf field rating softmax; MMA/boxing Elo logistic + method
shares; cricket Normal margin/totals by format (T20/ODI/Test SD priors,
VERIFY); rugby Normal-margin 3-way with draw band. Two bugs were caught by
tests during review and fixed: a Poisson grid-truncation mass leak at
mean 3.0 (adaptive grid now) and a tennis 6–6 reach overcount (set prob at
p=0.5 must be exactly 0.5; now is).

## Trades ↔ positions correlation audit (other agents' trades included)

Reproduce: `.venv/bin/python -m savehumanity.sport_coverage__sh0a099c18 --db data/savehumanity.db`
(exit 1 while ERROR findings exist; DB sha256 unchanged by the run).

- 32 trades total, **27 open** (17 executed + 10 resting), 21 open events.
- **Correlation keys all present: 0 orphan-signal, 0 orphan-market,
  0 missing `kalshi_order_id`** — every trade correlates to a signal row, a
  market row, and an exchange order id in the DB. (Exchange-side positions
  themselves were not fetched: that needs the demo keys in Actions — see
  limitations. The DB order id is the offline correlation proof available.)
- **7 trades are side-flipped vs their signal** (18, 20, 21, 23, 27, 30, 32 —
  all `NO` vs signal `YES` on the same ticker) and **10 open trades hang off
  `REJECT` signals** (18, 20, 22, 23, 27, 28, 29, 30, 31, 32; +2 closed as
  WARN). All are `SH-9531E0EA-integrated-cycle-v1` — same lane as #377's
  pipeline-guard finding. Flagged for that owner; **not modified here**.
- **Same-direction stacking** (YES-A ≡ NO-B, one outcome repeated):
  `KXNBAGAME-26DEC29MIADAL` (MIA: 0.5u executed + 0.25u + 0.25u resting),
  `…26DEC31ORLIND` (ORL 0.75u executed), `…26DEC29CHIATL` (ATL 0.5u resting).
- **`HEDGE_REVIEW` — opposing exposure present:**
  `KXNBAGAME-26DEC29LACIND` — trade 14 `YES-LAC` executed 1.0u
  (SH-STRAT-005 v2) vs resting trades 29 `YES-IND` 0.25u + 30 `NO-LAC`
  0.25u (≡ YES-IND, SH-9531E0EA). Normalized teams `{LAC, IND}` on one
  event. **This audit emitted no offsetting order** (`hedge_orders_emitted=0`,
  `action=REVIEW_ONLY_NO_AUTOMATIC_HEDGE`) and recommends none: hedging to
  "reduce risk" is out of policy for this system. Disposition (let the
  resting legs lapse / owner cancels / owner holds both) is a human owner
  decision on the resting legs — this session touched nothing.
- 4 `BET` signals without trades (140, 176, 253, 270) — INFO only; the safe
  direction (failed attempts are logged exchange-side as 403/409 per #377).

## Limitations / next steps (not blocking, recorded honestly)

1. ESPN NHL/EPL/MLS/PGA segments are well-known slugs but **not live-probed**
   (sandbox egress to ESPN returns `000`). First Actions run with network
   should probe `espn_scoreboard` per key and record provenance; wrong slugs
   fail soft, never silently.
2. **Exchange-side position proof remains open**: one authenticated demo
   `GET /portfolio/positions` pass in Actions (secrets present) correlated
   against these 27 open trades — exactly #377's `--exchange-check`. Until
   then, correlation here means DB signal+market+order-id, not a live
   position read. No key was read or needed in this session.
3. Geo status is runner-region dependent (NBA demo orders executed from
   Actions despite the documented sports 403). Per-category egress probe
   before any order-path enablement; until then all eight stay research-only.
4. All margin-SD / cricket-format / Elo-scale numbers are documented VERIFY
   priors. Re-estimate from verified finals (Tier-A results feed) once any
   target-sport games land; there are none yet.
5. Content for `file_registry.json` was synced scoped to this change's code
   files only (bot-drifted runtime outputs left to the integration owner,
   per AGENT_COORDINATION.md shared-outputs rule).

## Verification

- New suite: **40 passed** (`tests/test_sport_coverage__sh0a099c18.py`).
- Adjacent suites (category expansion, canonical gaps, payload audit,
  estimators/simulation, scoreboard, category probe): **123 passed** incl. new.
- `ruff check` on all touched files: clean. `py_compile`: clean.
- Full suite: only the two `file_registry.json` currency tests failed
  (expected pre-sync; both pass after the scoped sync in this change).
- Live DB audit above: exit 1 with 18 ERROR / 5 WARN / 4 INFO findings,
  `hedge_orders_emitted=0`, DB sha256 byte-identical before/after.
