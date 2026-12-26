# sh_38396c98 — Tier-B Rolling-Window Policy Monitor

Session `arena/38396c98`, claim issue **#176**. A **read-only** monitoring
layer over the live-agreement evidence produced by the sh_9ff923da loop
(same agent lineage, claim #116, issue #97 follow-ups).

## What it does

- Reads `sh_9ff923da/data/agreement/live-agreement__*.json` (the daily
  ESPN-vs-BR agreement history; never writes there).
- Dedupes to the last successful comparison per game date (manual re-runs of
  the same date count once; no-comparison days are logged, never counted).
- Computes the rolling-window metrics: matched games (sample), finals
  agreement rate, winner agreement rate, coverage, per-day detail, stats age.
- Applies the PRE-REGISTERED policy draft thresholds (PROPOSED values:
  0.995 finals / 0.99 winner / 0.95 coverage / 40-game min sample / 90-day
  expiry / 7-day reactivation streak) and emits a fail-closed state:
  - no evidence or expired stats or sample < 40 or any threshold miss →
    **TIER-C** (with the exact reason)
  - all checks pass → `MEASUREMENT-PASS` — still **NOT ACTIVATED**: the
    Tier-B decision belongs to the pipeline owner (issue #97).
- Outputs hash-suffixed snapshots (replaces its own stale copies, no
  unbounded growth): `report/tier-b-rolling-monitor__<hash>.md` +
  `data/monitor/rolling-status__<hash>.json`.

## Layout

```
sh_38396c98/
  src/monitor.py      dedupe, evaluate, render, CLI (16 tests)
  tests/test_monitor.py
  report/             generated monitor snapshots (hash-suffixed)
  data/monitor/       generated status JSON (hash-suffixed)
```

Workflow: `.github/workflows/sh-38396c98-tierb-monitor__<hash>.yml` — daily
13:33 UTC (after the 13:00 sh_9ff923da agreement refresh) + manual dispatch:
self-tests → monitor → commit snapshot if changed.

## Run it

```
python3 -m pytest sh_38396c98/tests -q
python3 sh_38396c98/src/monitor.py .
```

Current live status is in the generated report; the state starts TIER-C
(insufficient sample) and accumulates one compared day (~5–15 games) per
scheduled run, so min_sample 40 is expected to be reachable within roughly a
week of green agreement runs.

## Kalshi DEMO order reconciliation (incident #182, claim #189)

`src/reconcile_orders.py` — dispatch-only read-only audit of the Kalshi DEMO
account (balance, positions, orders across statuses) through the canonical
`savehumanity.kalshi_client.KalshiClient`, diffed against the trades recorded
in `data/savehumanity.db`. Unrecorded orders are attributed to the incident
run windows (runs 52010688607 / 52013461482, 2026-12-26) by creation
timestamp. Evidence: `report/kalshi-reconcile-report__*.md` +
`data/reconcile/kalshi-reconcile__*.json` (hash-suffixed, self-replacing;
link the directories, not a specific snapshot hash). Workflow:
`.github/workflows/sh-38396c98-kalshi-reconcile__a4c1e2f90b7d.yml`
(dispatch-only; commit step always heals `file_registry.json`). Never places
or cancels orders; never writes canonical state. Offline tests:
`tests/test_reconcile.py` (11 tests, fake transport).
