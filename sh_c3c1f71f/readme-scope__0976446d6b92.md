# sh_c3c1f71f — isolated end-to-end Kalshi-demo research & trading pack

**Session:** arena-c3c1f71f-savehumanity · **Claim:** [issue #35](https://github.com/bendiggity33-byte/SaveHumanity/issues/35)
· **Branch:** `arena/c3c1f71f-savehumanity` · **Integration owner:** issue #5 (arena-0ce80721)

Non-overlapping scope (see the claim): everything under `sh_c3c1f71f/`,
workflows named `sh-c3c1f71f-*`, and the branch-local master links document
`SUPREME_MASTER_RESEARCH_LINKS_c3c1f71f.md` at the repo root. No shared
paths are touched.

## What it does (end to end, autonomously)

1. **Data** — official-source collectors (ESPN/NBA stats/NWS/ESPN injuries)
   with provenance + freshness gates; deterministic labeled fixtures for
   offline runs; injury report diffing with timestamps.
2. **Models** — two independent estimators (power ratings with pinned HCA,
   rest/B2B/3-in-4/travel context; market-anchored with tempo-free stats);
   disagreement is the headline signal; log-loss-weighted blend underneath.
3. **Simulation** — Monte Carlo full games (NBA/NFL/NCAAF/NCAAM/NCAAW),
   player props (60/40 season/career, injury minutes), weather threshold
   markets (bias-corrected forecasts).
4. **Gates** — up to 10 validation gates per event; ≥ 75% pass ratio +
   critical gates required; every result carries evidence and reasoning.
5. **Sizing** — standardized 1-unit confidence value betting with
   per-event-type calibration and hard risk caps + duplicate-order guard.
6. **Execution** — Ed25519-signed Kalshi DEMO REST client (verified signing
   scheme), offline mock exchange with the identical interface for sandbox
   E2E; sealed pre-close hash-chained ledger; settlements verified against
   official results.
7. **Tracking** — price×time series, ≥ $0.10 jump detection with news
   links, time-price analytics (drift, realized vol, AR(1) half-life,
   convergence to settlement).
8. **Reporting** — TRADE ANALYSIS & STRATEGY RESEARCH report (the
   dashboard's main focus) + dual-surface static dashboard (projection vs
   bet, never mixed) + self-improvement loop with hash-chained changelog.

## Quick start

```bash
pip install -r sh_c3c1f71f/requirements__fa593c2eb43a.txt
python -m sh_c3c1f71f seed-fixtures     # deterministic sandbox universe
python -m sh_c3c1f71f cycle --backend mock     # full research cycle
python -m sh_c3c1f71f advance --hours 8        # move the mock clock
python -m sh_c3c1f71f settle --backend mock    # settle + regenerate report
python -m sh_c3c1f71f verify                   # naming + ledger + prereg integrity
python -m pytest sh_c3c1f71f/tests -q          # 69 tests incl. E2E
```

Live demo mode (secrets in env): `python -m sh_c3c1f71f auth-check --backend
live` then `cycle --backend live`. GitHub Actions workflows run the same
commands on schedule (see `.github/workflows/sh-c3c1f71f-*`).

## Safety

Kalshi DEMO only — the client refuses production hosts. No secrets are
committed. Mock-environment artifacts are stamped and never presented as
verified live data. See `research/limitations-manual-review` for the open
items and naming-rule exceptions.
