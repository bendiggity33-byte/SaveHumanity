# SUPREME MASTER RESEARCH LINKS — sh_1191d303

**SaveHumanity Kalshi 4.0 isolated capture + reproducible ROI research — public GET capture / DEMO data only; no orders.**

| Resource | Link |
|---|---|
| Session branch | https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/1191d303-savehumanity |
| Claim / coordination | https://github.com/bendiggity33-byte/SaveHumanity/issues/313 |
| Capture and analysis module | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/savehumanity/kalshi40_1191d303.py |
| Offline regression tests | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/tests/test_kalshi40_1191d303.py |
| Dispatch/push workflow | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/.github/workflows/kalshi40-1191d303-capture.yml |
| Durable capture directory | https://github.com/bendiggity33-byte/SaveHumanity/tree/arena/1191d303-savehumanity/data/kalshi40_1191d303 |
| Latest manifest | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/data/kalshi40_1191d303/latest_manifest.json |
| Machine-readable analysis | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/data/kalshi40_1191d303/analysis.json |
| Trade Analysis & Strategy Research report | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/reports/KALSHI40_1191D303_TRADE_ANALYSIS.md |
| ROI analyzer | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/savehumanity/roi_ranking__1191d303.py |
| ROI offline tests | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/tests/test_roi_ranking__1191d303.py |
| ROI leaderboard / report | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/reports/ROI_RANKING__1191D303.md |
| ROI machine-readable payload | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/reports/roi_ranking__1191d303.json |
| ROI per-signal audit CSV | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/reports/roi_signals__1191d303.csv |
| Permanent ROI history | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/data/roi_ranking_history__1191d303.jsonl |
| Session checkpoint | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/SESSION_LOG__1191d303.md |
| Limitations / flagged review | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/LIMITATIONS_AND_FLAGGED_REVIEW__1191d303.md |
| Suggestions & improvements | https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/1191d303-savehumanity/SUGGESTIONS_AND_CHANGES__1191d303.md |

## Reproduce

```bash
python -m pytest tests/test_kalshi40_1191d303.py -q
python -m savehumanity.kalshi40_1191d303 --mode all \
  --output-dir data/kalshi40_1191d303 \
  --report reports/KALSHI40_1191D303_TRADE_ANALYSIS.md
python -m pytest tests/test_roi_ranking__1191d303.py -q
python -m savehumanity.roi_ranking__1191d303 --record-history
python -m savehumanity.roi_ranking__1191d303 --verify
```

Network collection is intended for GitHub Actions. The coding sandbox has no
Kalshi/ESPN/NWS direct egress and no credentials are used by either pack. Raw
payloads, normalized JSONL, source hashes, retrieval timestamps, errors, and
exploratory-simulation assumptions are retained for audit. ROI replay reads the
canonical DB and durable resolution/finals files read-only. No orders are placed
and no real-money endpoint is allowed.
