# Daily Operations Runbook

## Automated cadence (GitHub Actions)
- **collect_price_time** (every 15 min): Kalshi demo market snapshots → price-time
  archive (USD + seconds clocks), ≥$0.10 jump watchlist refresh.
- **refresh_and_rebuild** (hourly + manual): official schedule/standings/team
  stats (3 views)/injuries refresh → freshness+provenance gates → rebuild
  simulations/projections → dashboard data. Publishes only if gates pass;
  otherwise logs and keeps last good dashboard.
- **settle_finals** (daily after game windows): official finals feed (1 row/game:
  date, teams, final + quarter scores) → settle sealed ledger, stamps visible.
- **kalshi_demo_auth_check** (manual + daily): read-only balance check.
- **self_improve_weekly** (weekly): gate precision/lift, ROI by event type,
  estimator leaderboard, walk-forward threshold check → suggestions log.
- **deploy_dashboard** (on push to main with dashboard/data changes): GitHub Pages.

## Manual (owner, one-time)
1. Add demo secrets `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (Settings → Secrets → Actions).
2. Settings → Pages → Source: GitHub Actions.
3. Run `kalshi_demo_auth_check` workflow; confirm OK before any execute run.

## Local
```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode live          # collect+simulate (paper unless --execute-demo)
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode offline       # verified seed snapshot
python3 src/pipeline__sh49e7a8bb2f34a123.py --mode backtest       # SYNTHETIC labelled harness test
python3 src/auth_check__shd62a83eb3c927277.py                     # read-only demo auth check
```

## Failure policy
If a step cannot complete (source down, missing secret, endpoint changed):
log it to `data/processed/collection_log.json` + Limitations, keep last-good
outputs, and continue all other meaningful work. Never fabricate a value to
fill a gap; gaps are published as gaps.
