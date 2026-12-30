# Coverage expansion + trade↔position review — session arena/e5944949 (2026-12-30)

Owner ask: review the repo, expand coverage to NHL, soccer, tennis, golf,
MMA, cricket, boxing, rugby; make recommended improvements; other agents are
working in the same project; another agent may have placed trades — every
trade must have a correlating position and **no position may be hedged to
reduce risk**.

DB used for every measurement below: `data/savehumanity.db` (tracked DB),
read-only (`mode=ro`). SHA-256 before == after this session:
`5cb195bedf6365b32fed6e44e2e33ea9f8848f56c6cc06cc5b62885207b492eb`.
No credentials were read, requested, or printed; no network call to Kalshi
was made or attempted (this sandbox has no Kalshi egress). **No orders were
placed, cancelled, or modified by this session; no position was hedged,
reduced, or increased.**

---

## 1. Coordination stance — what was deliberately NOT done

Open `[CLAIM]` issues show this exact scope is owned by parallel sessions:

| Claim | Owner branch | Scope |
|---|---|---|
| #376 | `arena/688f5eaf-savehumanity` (unpushed; needs-review) | `savehumanity/sport_coverage.py` (new), `config.py` `categorize_series` taxonomy (Golf/Rugby/tennis slam/UFC tokens + KXPGATOUR/KXPREMMATCH/KXSIXKINGSMATCH…), `collectors.py` SPORT_MAP (Tier-B), `estimators.py` MARGIN_SD/PYTH, `tests/test_sport_coverage__sh688f5eaf.py` |
| #377 | `arena/b682dfa8-savehumanity` @ `626438f` (pushed; needs-review) | `savehumanity/position_guard_b682dfa8.py`, one fail-closed hunk in `pipeline.py`, `scripts/audit_trades_positions_b682dfa8.py`, `tests/test_position_guard_b682dfa8.py`, `sh_b682dfa8/TRADE_POSITION_AUDIT_b682dfa8.md` |
| #385 | `arena/ca6cca3a-savehumanity` (needs-review) | bounded, dry-run evidence backfill of open markets + resolutions — follow-up to #376 |
| #367/#362/#360/#358… | various | safety/audit lanes (untouched) |

Untouched on purpose: `config.py`, `collectors.py`, `estimators.py`,
`pipeline.py`, `market_slate.py` (flagged other-owned in #377),
`cycle__sh9531e0ea.py`, `sport_coverage.py` (doesn't exist on this branch),
`position_guard_b682dfa8.py`, DB rows, `reports/`, `docs/`, README,
workflows, `file_registry.json`, `SUPREME_MASTER_RESEARCH_LINKS.md`.
Reproducing #376/#377 work here would create merge conflicts at integration,
so this branch instead (a) makes one additive, evidence-only change nobody
owns, (b) re-verifies the trade/position findings independently against the
current DB, and (c) records measured evidence + prioritized recommendations.

## 2. What changed on this branch

### 2.1 `savehumanity/kalshi_markets.py` — additive `LEAGUE_PREFIXES` (league layer only)

`markets.league` was NULL for **all** NHL/soccer/tennis/cricket/golf/rugby/
boxing rows (only NBA/NFL/NCAA stamped). 32 new evidence-only
prefixes added (5 existing → 37 total); nothing else touched. Stored categories are unchanged, and
Kafka-style upsert keeps existing linkage (`COALESCE(excluded.league, markets.league)`),
so existing rows inherit the new league on the next re-fetch of each market —
no DB rewrite was performed or allowed by this session.

Newly evidenced (all verified against the tracked DB on 2026-12-30; each
prefix maps series that are stored as that sport — or as `Other`, the
misclassification flagged for #376 at the category layer):

- `KXNHL` → NHL (20 stored series; category always NHL)
- Soccer (all 125 stored soccer series; category always Soccer): `KXEPL`, `KXEFL` (covers EFLL1/EFLL2/EFLCHAMPIONSHIP), `KXENGNL`, `KXBUNDESLIGA`, `KXLALIGA` (incl `KXLALIGA2GAME`), `KXSERIEA`, `KXSERIEB`, `KXLIGAPORTUGAL` (incl `KXLIGAPORTUGAL2*`), `KXSCOTTISHPREM`, `KXSCOCHAMP`, `KXALEAGUE` (incl `KXALEAGUEW*`), `KXUAEPL`, `KXSAUDIPL`, `KXBELGIANPL`, `KXISRPL`, `KXBOTOLA`, `KXTHAIL1`, `KXIDNSL`, `KXAFCCL`, `KXARGLNB`, `KXLIGAMX`, `KXVLEAGUE1`
- Tennis: `KXITF` (ITF futures/challengers, category Tennis), `KXSIXKINGSMATCH` (Six Kings Slam; Zverev/Djokovic titles; stored Other)
- Cricket: `KXT20MATCH`, `KXWT20MATCH`, `KXODIMATCH` (category Cricket), `KXWODIMATCH` (women's domestic T20 — “Uttarakhand Women”; stored Other)
- Golf: `KXPGATOUR` (Masters Tournament market, “Brooks Koepka wins”; stored Other)
- Rugby: `KXPREMMATCH` (Premiership Rugby — Northampton Saints / Harlequin FC / Gloucester; stored Other)
- Boxing: `KXBOXING` (8 markets; pro boxers — Kazuto Ioka, Jean Carlos Vargas, Daiya Kira; stored Other)

Cross-check (mechanical, this session): applying the extended `league_for()`
to all **848** distinct stored series tickers contradicts **zero** stored
categories — every series newly tagged is sport-consistent (the only two
non-exact matches, `KXWODIMATCH` and `KXSIXKINGSMATCH`, are deliberate
`Other`→`Cricket`/`Tennis` corrections, flagged to #376).

Deliberately **not** mapped: MMA (`KXUFC`/`KXMMA`/any) — zero series evidence
in the stored DB (NO_EVIDENCE). Intl Hockey (AHL/KHL/ELH/SHL/Liiga, 104
markets) — different scope, not requested. `KXESOCCERGAME` (esports soccer,
2,583 markets) — must never be read as regular soccer; covered by test.

### 2.2 NEW `tests/test_league_prefixes__e5944949.py`

9 tests: existing mappings unchanged; NHL/soccer/tennis/cricket/golf/rugby/
boxing evidence asserted; MMA must stay unmapped; esports-soccer isolation;
longest-prefix behavior preserved. All pass.

### 2.3 NEW `sh_e5944949/COVERAGE_AND_TRADE_REVIEW__e5944949.md` — this report.

### 2.4 Test suite result

Full suite (`.venv`, Python 3.11): **2 failures, both pre-existing and
integration-owned** — `test_file_registry_parses_is_relative_and_current` and
`test_registry_current_except_volatile_run_outputs` assert
`file_registry.json` matches the tree; this branch intentionally does not
update that integration-owned shared output, so those two fail until the
integration agent rebuilds the registry. Everything else passes
(including the 9 new tests and all adjacent ingest/gating suites).

## 3. Measured coverage today (tracked DB, read-only)

| Sport | Markets (stored cat.) | Stored series | market_resolutions | games | team_stats | signals | trades |
|---|---|---|---|---|---|---|---|
| NHL | 3,465 | 20 | 35 | 0 | 0 | 0 | 0 |
| Soccer | 2,357 | 125 | 0 | 0 | 0 | 0 | 0 |
| Tennis | 218 | 7 | 0 | 0 | 0 | 0 | 0 |
| Cricket | 70 | 4 | 0 | 0 | 0 | 0 | 0 |
| Golf | 1 (Other) | 1 | 0 | 0 | 0 | 0 | 0 |
| Rugby | 4 (Other) | 1 | 0 | 0 | 0 | 0 | 0 |
| Boxing | 8 (Other) | 1 | 0 | 0 | 0 | 0 | 0 |
| MMA | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **6,123** | | 35 | 0 | 0 | 0 | 0 |

Consequences (all favorable / fail-closed, and they must stay that way):

1. **No sport in the eight has model inputs** (no games/stats rows) and **no
   provenance path** — the PROVENANCE hard gate cannot pass for any of them;
   the system physically cannot legitimately place a BET today. That is the
   correct posture and is enforced by the existing validation layer, not by
   this change.
2. **Soccer GAME markets are 3-way.** Stored leg titles read “… wins” /
   “Tie is the result” (e.g., `KXBUNDESLIGAGAME`, `KXLALIGAGAME`): a draw is
   its own tradable leg, and YES-A≡NO-B equivalence fails outright. NFL can
   also tie; NHL/NBA cannot (overtime decides). Any pair-equivalence logic
   from NBA/NHL (incl. #377's guard) is invalid for soccer and draw-capable
   events.
3. **Evidence is thin at the far end**: golf = 1 market, rugby = 4, boxing =
   8, MMA = 0, cricket = lower-tier domestic T20/ODI (plus 2 women's rows),
   tennis = ITF futures + one slam exhibition. These are taxonomy targets,
   not calibratable universes.
4. **`markets.league` NULL everywhere in the eight** — fixed at the league
   layer for future ingests by §2.1; the category-layer fix (`Other` →
   Golf/Rugby/Boxing/Tennis/Cricket) is #376's lane.
5. `market_resolutions` holds 4,777 rows overall, but only NHL (35) has any
   for the eight sports — and `settlements` has **0** rows at all. Settlement
   for these sports must only ever be wired from official sources.
6. Esports (`KXESOCCERGAME` 2,583 markets, esports basketball/football) must
   remain taxonomically separate from real soccer — easy misread, test added.

## 4. Trades ↔ correlating positions — the “another agent” question

All **32** trades (27 open) are NBA full-game; **zero** trades touch the
eight target sports. Every open trade correlates to a signal and a markets
row (0 orphans). But the trade ledger shows a parallel placement path that
bypasses the BET gate:

**12 orders were placed off `decision=REJECT` signals** by strategy
`SH-9531E0EA-integrated-cycle-v1` (all also `league=NULL`, persisted under
the integrated-cycle path rather than the main pipeline's gate):

- trades 18 (KXNBAGAME-26DEC29MIADAL-DAL NO), 20 (27JAN03MEMORL-MEM NO),
  21 (26DEC31ORLIND-IND NO), 22 (26DEC31ORLIND-ORL YES), 23
  (26DEC31MIAOKC-MIA NO), 24 (26DEC28MINDEN-DEN YES), 27
  (26DEC30PHIPHX-PHI NO), 28 (26DEC29HOULAL-HOU YES), 29
  (26DEC29LACIND-IND YES), 30 (26DEC29LACIND-LAC NO), 31
  (26DEC29CHIATL-ATL YES), 32 (26DEC29CHIATL-CHI NO).

This is out of policy: an order exists where the pre-registered gate said no
bet. I did not alter, cancel, or offset any of them. The owning agent /
integration owner should quarantine that placement path and reconcile.

**Opposing exposure on one event — the exact “reduce risk” hedge you asked
to avoid:**

- Event `KXNBAGAME-26DEC29LACIND` holds, if resting orders fill:
  executed trade 14 (YES LAC, 40 @ $0.25 = $10.00, signal 220 BET) against
  resting cycle-agent trade 29 (YES IND, 9 @ $0.26) **and** resting trade 30
  (NO LAC, 9 @ $0.26 — economically long IND). Both outcomes of the same
  event would be held simultaneously. Net if filled: LAC 31 vs IND 18
  contracts. **I placed nothing and hedged nothing; this needs owner
  review** — accept the residual or cancel the two resting REJECT-signal
  legs through your own order path. Do not offset with new orders.

**Same-outcome duplicates across cycles** (correlated doubling, not
hedging, but violates one-open-position-per-event):

- `KXNBAGAME-26DEC29MIADAL`: trades 12+18+19 → MIA ×3 (1.00 units)
- `KXNBAGAME-26DEC29CHIATL`: trades 31+32 → ATL ×2 (both tickers back ATL)
- `KXNBAGAME-26DEC31ORLIND`: trades 16+22 → ORL ×2
- `KXNBAGAME-26DEC29LACIND`: trades 29+30 → IND ×2

**Safe direction:** 4 BET signals with no correlating trade (140, 176, 253,
270 — order-path failures recorded in limitations_log).

**Independent verification:** I re-ran #377's offline auditor
(`origin/arena/b682dfa8-savehumanity@626438f:scripts/audit_trades_positions_b682dfa8.py`)
against this DB, read-only, no `--exchange-check` (that half requires Actions
DEMO secrets; not available or usable here). Result: **13 ERROR** (12
`SIGNAL_MISMATCH` + 1 `HEDGE_PAIR` on LACIND), **4 WARN**
(`DUPLICATE_EXPOSURE` CHIATL/LACIND/MIADAL/ORLIND), **1 INFO** (BET-without-trade).
Resting statuses remain unverified against the exchange: the DB proves local
intent, not remote fill/position. Per #309/#377, only an Actions-side
read-only `GET /portfolio/positions` can close that gap.

**Do not promote #377's guard yet.** Integration review (arena/bbe700c1)
found it fails open on unknown events and infers binary-pair equivalence from
ticker count — invalid for soccer/rugby/boxing (draw-capable) and any
tie-capable series. Until fixed and re-reviewed, the correct control is the
one used here: offline audit + human review; **never** an automatic offset.
For the eight-sport expansion specifically, pair-equivalence must be disabled
entirely for draw-capable events and the guard must fail closed.

## 5. Recommendations (prioritized)

**R1 — Integration order.** Merge #376 (taxonomy/registry) first, then #377
(only after its review findings are fixed and it fails closed on unknown /
draw-capable events), then #385 (dry-run backfill). Integration rebuilds
`file_registry.json` (the 2 failing tests then pass).
**R2 — Provenance before any order path, per sport.** No BET eligibility
until an official-source adapter with hashed batches exists (NHL: official
NHL stats/public API; soccer: league-official providers; tennis: ATP/WTA
official; golf: PGA Tour official; cricket: ICC/board official; rugby:
Premiership Rugby official; boxing/MMA: expect none — keep research-only).
Tier-B ESPN stays `verified=0`, driving projections/calibration only.
**R3 — Draw modeling is mandatory.** Soccer/rugby/boxing/MMA/NFL-tie need
explicit draw/tie probabilities (e.g., Dixon–Coles/Poisson with a draw leg);
never feed them the NBA binary-pair machinery; YES-A≡NO-B banned there.
**R4 — Staged rollout per sport:** MARKETS_ONLY → shadow projections →
pre-registered paper signals → (owner decision) penny-sized live demo BET.
NHL is the only sport with resolution evidence (35) and clean official/Tier-B
feeds — candidate for shadow projections first.
**R5 — Boxing:** map `KXBOXING` at the category layer (it is `Other` today);
verify series settlement rules (draw/TKO/retirement) on the Kalshi series
page before modeling; 8 markets is a watchlist, not a universe.
**R6 — MMA:** keep NO_EVIDENCE; taxonomy tokens only (via #376); revisit
when markets appear. Do not create orders, signals, or "coverage" claims.
**R7 — Geo/egress probe per category** from Actions before any order-path
enablement (NBA demo orders executed from Actions despite NHL/Soccer/Tennis/
Cricket being in `GEO_BLOCKED_CATEGORIES`; runner region dictates).
**R8 — League backfill.** This branch stamps `markets.league` from the next
ingest onward; do **not** rewrite the tracked DB out-of-band. #376 handles
stored `Other` categories.
**R9 — Trade hygiene (owner actions, not performed here):** (a) quarantine
and audit `SH-9531E0EA-integrated-cycle-v1` placement path (12 REJECT-signal
orders); (b) LACIND — accept or cancel resting 29/30 via your own order
path; never offset; (c) one-open-position-per-event enforced across **all**
cycle paths, not only `market_slate`; (d) weekly offline trade↔position
audit of the kind re-run in §4.
**R10 — No-hedge is policy everywhere.** Exits must never sell an offsetting
leg in the same event; keep the current direction-preserving exit discipline
(hard stop / thesis invalidation / verified settlement) for new sports too.
**R11 — Evidence hygiene.** Golf/rugby/boxing/slam-tennis/women's-cricket
are single-digit-to-low-double-digit market counts — report them as such;
no calibration or sizing off them.
**R12 — Settlement only from official sources.** Tier-B finals may flip
tracked games to final for exit calibration only (the
`link_espn_finals_to_slate_games` pattern); never for payouts of the eight
sports until official adapters exist.

## 6. Verification performed

- Read-only SQLite for every figure; DB SHA-256 identical before/after.
- Mechanical cross-check of the extended `league_for()` against all 848
  stored series tickers (zero category contradictions).
- Independent offline re-run of #377's auditor (`mode=ro`, no secrets):
  13 ERROR / 4 WARN / 1 INFO as itemized in §4.
- `.venv` full pytest: only the 2 integration-owned registry-freshness tests
  fail; 9 new tests pass; adjacent ingest/gating suites pass.
- `python -m py_compile savehumanity/kalshi_markets.py` — clean.
- No Kalshi/network calls; no secrets read; no DB writes; `git status` on
  this branch contains only: `savehumanity/kalshi_markets.py`,
  `tests/test_league_prefixes__e5944949.py`, this report.

## 7. Limitations

- Exchange-side correlation unverifiable from this sandbox (DB intent ≠
  remote fill). Actions-side read-only position check is the closing step.
- Boxing/golf/rugby/slam/women's-cricket titles corroborate sport, but
  per-series settlement rules (draws, ties, retirements) must be verified on
  Kalshi before any modeling — and were not exercised here.
- DB snapshot is 2026-12-30 ~05:13 UTC; other agents write concurrently, so
  counts drift between audits (b682dfa8 measured 27 trades/22 open on
  2026-12-29; now 32/27).
- Prefix mappings reflect stored evidence as of this audit; future series
  stay unclassified until reviewed — by design, not oversight.
- `markets.league` for historical rows remains NULL until each market is
  re-fetched post-integration; fixing that out-of-band would violate the
  no-shared-outputs rule.
