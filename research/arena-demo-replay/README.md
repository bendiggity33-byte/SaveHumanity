# Archived Kalshi DEMO replay — research index

> READ-ONLY / PAPER-ONLY. This directory uses persisted archived DEMO quotes,
> official-final paper settlements, and labelled demo-resolution diagnostics.
> It does not authenticate, collect live data, place orders, or claim verified fills.

## Durable surfaces

- [Replay report and evidence policy](replay_report.md)
- [Frozen-strategy leaderboard](leaderboard.md)
- [Multi-dimensional research comparison](research_comparison.md)
- [Machine-readable run summary](run_summary.json)
- [Source manifest and input hashes](source_manifest.json)
- [Ticker/game join audit](join_audit.json)
- [Quote and settlement exclusions](quote_exclusions.json)
- [Resolution calibration diagnostic](resolution_calibration.json)
- [Resume checkpoint](resume_checkpoint.json)
- [Frozen strategy directories](strategies/)

The comparison keeps ROI, win rate, calibration, drawdown, risk/reward, gate
configuration, sport/category, timing, and execution evidence separate. Missing
trade samples are unranked; calibration values are post-run diagnostics over
pre-event predictions, not verified out-of-sample calibration.

## Reproduce

From the repository root:

```bash
python3 -m sh_4262360a.demo_replay \
  --session-id arena/d0bdd66f-savehumanity \
  --out-dir research/arena-demo-replay --n-sims 2000 --no-resume
python3 -m pytest -q tests/test_demo_replay.py tests/test_research_metrics.py
```

Use `--no-resume` after an input or engine fingerprint change. A normal completed
checkpoint resume is deterministic and reloads the saved result without orders.
Content-addressed historical reports are retained; `result.json` and the
non-content-addressed indexes identify the latest run.

## Coverage boundaries

The joined replay currently contains NBA, NFL, and NCAA football events. NCAAM
full-game archive tickers are retained in the audit but do not match the persisted
NCAAM finals by date; the main archive has no joinable NCAAW full-game pair.
Non-sports resolution series are retained as labelled demo diagnostics only:
without verified official settlements they are not used for paper PnL or verified
trade claims. Unknown injuries and incomplete prior team histories fail closed.
