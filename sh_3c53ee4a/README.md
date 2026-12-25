# SaveHumanity — session pack arena-3c53ee4a

Autonomous research/simulation/demo-trading system (**Kalshi DEMO only**, never real money).
Isolated non-overlapping scope per claim issue #9 (integration agent #5 owns canonical shared paths).

## Quick start
```bash
pip install -r requirements.txt          # cryptography for Kalshi signing; core is stdlib-only
python -m unittest discover -s tests     # 30 tests
python -m savehumanity run-fixture       # end-to-end on the LABELLED synthetic slate
python -m savehumanity auth-check        # READ-ONLY demo auth check (needs KALSHI_* env/secrets)
python -m savehumanity track-once        # poll demo markets -> price(t) ticks
python -m savehumanity nba-refresh       # official NBA refresh + freshness/provenance verdict
python -m savehumanity settle            # settle sealed picks from verified finals
python -m savehumanity verify-ledger     # re-verify hash-chained audit ledger
```

## What's inside
- `savehumanity/estimators.py` — two independent estimators; disagreement is the headline. Home-court pinned to measured home-win rate; luck z-score; market-anchored prior with OOS-measured weight.
- `savehumanity/simulation.py` — seeded Monte Carlo: games (+quarters, injury flow), player props (injury minutes), correlated parlays (measured ρ vs naive product, always both).
- `savehumanity/gates.py` — 10 validation gates/event; trade iff ≥75% pass **and** mandatory G1/G7/G9/G10 pass. Every accept/reject carries reasoning.
- `savehumanity/staking.py` — standardised 1-unit confidence sizing (1 unit = 1% bankroll, 0.5–2.0× ladder, Kelly-capped).
- `savehumanity/kalshi/` — DEMO-only REST client (Ed25519/RSA-PSS signing, V2 orders, idempotency) + WS tracker.
- `savehumanity/collectors/` — official-source collectors with provenance (NBA schedule/stats×3 cuts/injuries PDF/results, NWS weather, Kalshi polling, NFL/NCAA entry points). Fail closed, never fabricate.
- `savehumanity/preregistration.py` + `data/preregistrations/` — 3 strategies frozen (hash-verified) before any bet.
- `savehumanity/ledger.py` — tamper-evident hash-chained ledger; picks sealed before tip, settled only from verified official finals.
- `savehumanity/engine/` — pipeline, parlays (9-of-10 legs), sharp-move detector (≥$0.10), tracking, settlement, backtest/self-improvement, reports, dual-surface dashboard exports.
- `site/` — static dashboard: **Projection** and **Bets** are separate pages fed by separate JSON files (never mixed). Plus trade analysis, injuries (revision+retrieval banner), weather, methods.
- `.github/workflows/sh_3c53ee4a_*.yml` (repo root) — read-only auth check first; 15-min collect/track/evaluate loop; daily official refresh with gated rebuild; weekly backtest; Pages staging artifact.

## Naming
Generated artifacts carry Windows-safe unique IDs:
`<slug>__sh3c53ee4a-<sha256[:16]>.<ext>` (ASCII-only, collision-proof).
Every file's full content hash is in `data/FILE_UID_MANIFEST.json`
(`python -m savehumanity uid-manifest` to rebuild; `tools/uid_rename.py` to rename artifacts).

## Docs
`docs/METHODOLOGY.md` · `docs/LIMITATIONS_AND_FLAGGED.md` · `docs/SUGGESTIONS_LOG.md` · `docs/GITHUB_RESEARCH_LOG.md`
Master link index (branch-local): `../SUPREME_MASTER_RESEARCH_LINKS_3c53ee4a.md`
