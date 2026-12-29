# Session log — arena/04912d8c-savehumanity

## 2026-12-29 (turn 1): repo review + hardening (PR #372, commit 5a08235)
Secret hygiene (keys verified clean; `scripts/check_no_secrets.py` +
`check_large_files.py`, `SECURITY.md`, `.env.example`), workflow
pwn-request fixes (secret jobs gated off `pull_request`), ruff baseline,
dependency upper bounds + Dependabot, ROI/registry regeneration.
Full suite green (1,787 collected). See PR #372.

## 2026-12-29 (turn 2): league expansion — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby
Parallel-agent-safe, additive work on the same branch/PR:

- Evidence audit of `data/savehumanity.db` (read-only): NHL/Soccer/Tennis/
  Cricket series quantified; `KXPGATOUR` (golf) and `KXPREMMATCH`
  (Premiership Rugby) found mis-categorised as Other; `KXWODIMATCH`
  (women's ODI) likewise. Leg-structure audit: `KXNHLGAME` exactly
  2-legged, soccer `*GAME` exactly 3-legged (TIE leg), cricket/rugby
  2-legged, golf a many-leg field (KXPGATOUR), tennis player duels.
- ESPN segments fetched live: `hockey/nhl`, `soccer/eng.1`, `tennis/atp`,
  `golf/pga`, `mma/ufc` verified. Cricket/Rugby/Boxing guesses 404'd →
  registered honestly as unverified with NO SPORT_MAP entry.
- New: `savehumanity/sport_models.py` (soccer Poisson 1X2, hockey Poisson+OT,
  rugby margin+draw, cricket chase, tennis point→match recursion,
  golf Plackett-Luce field, fight Elo+draw) and
  `savehumanity/league_registry.py` (single coverage registry).
- Wiring (small additive edits only): collectors SPORT_MAP + goal-stat
  aliases; sports_data Tier-B NHL + abbrev capture from standings;
  estimators NHL sd/pyth; market_slate NHL series/code-feed +
  `espn_teams_map` real-nesting unwrap (latent bug fix);
  config Golf/Rugby/KXWODIMATCH prefixes + sport tokens;
  category_gates geo-block additions. Soccer deliberately NOT in
  Tier-B/slate until a 3-way path exists (binary estimators would
  misprice draw mass).
- Docs: `docs/LEAGUE_EXPANSION.md` (coverage matrix + next steps).
- Tests: `tests/test_league_expansion.py` (models, registry consistency,
  payload shapes, NHL slate smoke).

Demo-only unchanged; no secrets touched; Tier-B provenance still blocks
orders for every new league.
