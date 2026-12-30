# 8-Sport Expansion Review — PRs #390–#394 + Rules-Aware Position Audit

Session: `arena/d62c3eb3-savehumanity` · Claim: #400 · Base: `568d324` (main)
Mode: RESEARCH-ONLY. No orders placed/cancelled/hedged by this session; no DB
writes (mode=ro, SHA-256 verified before/after: `82bd6e70…6875` unchanged);
no API keys read (keys live in Actions secrets only).

## 1. Fresh DB evidence (tracked `data/savehumanity.db` @ 568d324, mode=ro)

Command: `python -m savehumanity.rules_aware_position_audit__shd62c3eb3 --db data/savehumanity.db`
(full JSON: `sh_d62c3eb3/audit__shd62c3eb3.json`; exit 1 = critical findings present)

| Sport | Stored markets | games | team_stats | Status |
|---|---:|---:|---:|---|
| NHL | 3,578 (category) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Soccer | 2,368 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Tennis | 218 (+KXSIXKINGSMATCH in Other) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Cricket | 70 by category, 72 by evidenced series (KXWODIMATCH still Other) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Golf | 1 (KXPGATOUR, still Other) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Boxing | 8 (KXBOXING, still Other) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Rugby | 4 (KXPREMMATCH, still Other) | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| MMA | 0 | 0 | 0 | NO_EVIDENCED_MARKETS (taxonomy only — do not invent tickers) |

Coverage today is ingest-labels only. Every expansion sport has markets but
zero games/team_stats/signals — nothing can be simulated or settled for them
until Tier-B (or better) model inputs exist. NHL (3,578) and soccer (2,368)
have the deepest market coverage and are correctly first for slate wiring.

### Trades ↔ positions (27 open trades, 21 events — other agents' trades incl.)

- **10 REJECT-linked trades** (18, 20, 22, 23, 27, 28, 29, 30, 31, 32), 6 also
  side-flipped vs their linked signal — exactly issue #389. Our classifier:
  `flags={REJECT_LINKED: 10, SIDE_FLIP: 6}`; every other open trade correlates
  (BET signal + same ticker/side + sent order). 0 orphan/unsent trades.
- **Pairwise payoff relations (6 same-direction pairs, 2 opposing pairs):**
  - `KXNBAGAME-26DEC29LACIND` [14, 29, 30]: 14 YES-LAC vs 29 YES-IND and
    30 NO-LAC are **OPPOSING_EXPOSURE** (disjoint payoff sets) — a potential
    local hedge created by the legacy cycle, *not* proof of an exchange fill
    (29/30 are resting; remote state needs one authenticated read-only
    reconciliation — see §4).
  - `MIADAL` [12, 18, 19], `CHIATL` [31, 32], `ORLIND` [16, 22]:
    **SAME_DIRECTION** stacks (e.g. YES-MIA ≡ NO-DAL in a binary event).
    These bypass per-signal unit caps in aggregate but are NOT hedges.
- **No hedging action taken or proposed.** No offsetting orders, no cancels:
  disposition of the REJECT-linked resting trades is an owner decision via
  read-only reconciliation (#389), because cancelling without exchange proof
  could itself create a naked/correlated mismatch.

## 2. Review of open PRs #390–#394 (all claim the same owner ask)

| PR | Branch | What it does | Verdict |
|---|---|---|---|
| #390 | 71904ce6 (#386) | Research registry/models (`sport_expansion.py`, 602 lines), config/collectors/estimators hunks, broadest resolution-series sweep (20 evidenced series), pipeline event guard reusing `market_slate._open_position_in_event` (fail-closed) | Sound research pack; its pipeline guard + resolution list are worth harvesting. Registry duplicates #394's. |
| #391 | 0a099c18 (#387) | Research-only `sport_coverage__sh0a099c18.py` (919 lines) + evidenced categorization (incl. KXBOXING→Boxing, correcting #376's "0 boxing" note) + GEO_BLOCKED additions | Sound; categorization hunks overlap #394's identical wave. |
| #392 | 3ab8efc1 | Own 1,014-line registry + cherry-pick of #377 `position_guard_b682dfa8` | Third copy of the registry; value is the #377 guard import, which #377 itself owns. |
| #393 | df29ebb6 | Review-only report (198 lines, no code) | Useful evidence, no merge conflicts. |
| **#394** | ffb9decc | **Canonical candidate:** single-source `sport_leagues.py` registry deriving SPORT_MAP/ESPN_TIERB/GAME_SERIES_LEAGUE/CODE_FEED_SPORT/LEAGUE_PREFIXES/MARGIN_SD; NHL + 5 soccer competitions become slate-eligible (SH-STRAT-007 pre-registered); 3-way Poisson soccer incl. `-TIE` draw leg; draw-aware settlement; `position_audit.py`; pipeline event guard. Tennis/golf/MMA/cricket/boxing/rugby correctly research-tier (no invented tickers; MMA honestly NO_EVIDENCE). | **Merge first** — with the two `position_audit` defects in §3 fixed, and Tier-B ESPN segments live-verified from Actions egress before the soccer slate can emit (see §4). |

Claims still in flight that this review does not duplicate: #377 (canonical
position guard + pipeline hunk — the guard #392 cherry-picks), #388 (legacy
`cycle__sh9531e0ea.py` BET-only fix — the actual defect site for #389),
#395 (independent safety audit), #376 (original registry lane, base-lagging).

### Recommended merge order
1. **#394** (registry + NHL/soccer slate + settlement + SH-STRAT-007), after
   applying §3 fixes to `position_audit.py` classification.
2. **#377** guard semantics where they refine #394's any-open-trade block
   (integrator's call — fail-closed any-open is safe; payoff classification
   from this session's module should drive the *audit labels* either way).
3. **#390**'s broader `EXPANDED_SPORTS_RESOLUTION_SERIES` list (soccer GAME
   series beyond #394's five) into the resolution sweep.
4. **#388** cycle BET-only fix + **#389** owner disposition (authenticated
   read-only fills/positions/orders reconciliation first; no auto-cancel,
   no hedge).
5. #390/#391/#392 research registries: keep as evidence packs only — do not
   merge three registries; #394's `sport_leagues.py` is the single source.

## 3. Defects found in PR #394 `position_audit.py` (reproduced)

Extracted the module from the PR diff and ran it against synthetic DBs:

- **False hedge:** YES-MIA + NO-DAL (same-direction complements, trades
  12+18 shape) → reported as `HEDGED_EVENT`. In a binary event both pay on
  exactly one outcome; labelling this a hedge invites exactly the wrong
  remedy (an offsetting order). Fix: payoff-set classification
  (`SAME_DIRECTION` vs `OPPOSING_EXPOSURE`) — implemented in this session's
  `rules_aware_position_audit__shd62c3eb3.py` (`relate_payoffs`).
- **Missed true hedge:** YES+NO on the *same* ticker → `hedged_events=0,
  duplicates=0, ok=True`. The audit only flags "multiple tickers" per event
  and duplicates keyed by (ticker, side), so the purest hedge sails through.
  Fix: same payoff algebra (YES-X={X} vs NO-X=complement ⇒ disjoint).

Also noted (minor): #394's estimators merge stamps `MARGIN_SD` for the
research-tier Premiership Rugby spec (harmless, but contradicts its own
"no silent defaults for non-margin sports" comment); `KXEPLGAME` is
pattern-evidenced only — flagged VERIFY in the PR, keep that flag and
confirm against the live series list on the next Actions cycle (a wrong
name fetches zero rows, never wrong rows).

## 4. Recommended changes (prioritized)

1. **Adopt payoff-set audit labels** (this session's module, tests included)
   as the canonical `position_audit` classification; keep #394's
   any-open-trade placement block (fail-closed) in both order paths.
2. **#389 disposition (owner, before legacy cycle re-enabled):** pause
   `SH-9531E0EA-integrated-cycle-v1` order path; run authenticated
   READ-ONLY fills+positions+orders GETs in Actions; correlate by
   order_id *and* net quantity per ticker (local rows ≠ exchange proof);
   only then decide cancel/rest/settle per trade. Never add an offsetting
   leg to "reduce risk" — that is the hedge the owner prohibited.
3. **Live-verify Tier-B ESPN segments from Actions egress** (hockey/nhl,
   soccer eng.1/ger.1/ita.1/esp.1/sco.1 standings + scoreboards + teams
   abbrevs) before SH-STRAT-007 can emit; sandbox egress cannot reach ESPN.
   #394's `parse_espn_team_lines` candidates (goalsFor/avgGoalsFor/…)
   and its >8-goals/game plausibility guard are reasonable but unverified.
4. **Resolution ingests per sport** so calibration samples exist: NHL
  prop series already sweep; soccer/tennis/cricket/golf/rugby/boxing
   GAME/MATCH series per #390's evidenced list. Settlement for soccer
   draws then flows through #394's draw-aware `_side_won` (team legs pay
   NO on a draw; `-TIE` leg pays YES) — never the legacy binary rule.
5. **Categorization remap** (all PRs agree; take #394's wave):
   KXBOXING→Boxing, KXPGATOUR→Golf, KXPREMMATCH→Rugby, KXWODIMATCH→Cricket
   + UFC/MMA/BOXING/GOLF/RUGBY token fallbacks; pin non-sport guards
   (KXGOLD→Commodities ≠ Golf, KXWT20→Cricket, KXQUICKSETTLE→Other frozen).
   Stored rows self-heal on re-ingest; no DB rewrite needed.
6. **Canada/geo note:** `category_gates.GEO_BLOCKED_CATEGORIES` already
   lists NHL/Soccer/Tennis/Cricket; add Boxing/Golf/MMA/Rugby labels
   (fail-closed for trade mode) when the remap lands — geo status is
   runner-region dependent, so probe per-category from Actions egress
   before any order-path enablement beyond demo slate.

## 5. This session's deliverable

- `savehumanity/rules_aware_position_audit__shd62c3eb3.py` — payoff-set
  correlation audit + fail-closed `can_open_exposure` + 8-sport coverage
  audit. CLI: `python -m savehumanity.rules_aware_position_audit__shd62c3eb3
  --db data/savehumanity.db [--json out.json]` (exit 1 on critical findings;
  DB opened `mode=ro`, SHA-256 printed before/after).
- `tests/test_rules_aware_position_audit__shd62c3eb3.py` — 14 tests
  (binary same-direction vs opposing, same-ticker YES+NO regression,
  soccer 3-way partial overlap, golf field, unknown-leg fail-closed,
  REJECT-linked/side-flip, read-only invariant). All pass; adjacent
  gates/canonical/cycle/estimators suites pass.
- Explicitly untouched: canonical modules claimed by #376/#386–#388/#394,
  shared outputs (DB/reports/docs/registry/master-links), all orders.
